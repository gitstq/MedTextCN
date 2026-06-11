# -*- coding: utf-8 -*-
"""
MedTextCN - 中文医疗文本智能分析工具包

后处理模块

提供实体合并、结果格式化等后处理功能。
"""

from __future__ import annotations

import json
import logging
from typing import Any, Dict, List, Optional

from medtextcn.core.ner import MedicalEntity
from medtextcn.core.pii import PIIEntity

logger = logging.getLogger(__name__)


class ResultFormatter:
    """分析结果格式化器

    将NER和PII的分析结果格式化为多种输出格式。

    支持的输出格式：
    - dict: Python字典
    - json: JSON字符串
    - text: 纯文本摘要
    - markdown: Markdown格式
    - bio: BIO标注格式（用于模型训练）

    Args:
        indent: JSON输出缩进空格数
        ensure_ascii: JSON输出是否转义非ASCII字符

    Examples:
        >>> formatter = ResultFormatter()
        >>> entities = [MedicalEntity("糖尿病", "DISEASE", 0, 3, 0.95)]
        >>> print(formatter.to_text(entities))
    """

    def __init__(
        self,
        indent: int = 2,
        ensure_ascii: bool = False,
    ) -> None:
        self._indent = indent
        self._ensure_ascii = ensure_ascii

    def entities_to_dict(
        self,
        entities: List[Any],
    ) -> List[Dict[str, object]]:
        """将实体列表转换为字典列表

        Args:
            entities: MedicalEntity或PIIEntity列表

        Returns:
            字典列表
        """
        if not entities:
            return []
        return [e.to_dict() for e in entities]

    def entities_to_json(
        self,
        entities: List[Any],
    ) -> str:
        """将实体列表转换为JSON字符串

        Args:
            entities: MedicalEntity或PIIEntity列表

        Returns:
            JSON格式字符串
        """
        data = self.entities_to_dict(entities)
        return json.dumps(
            data,
            indent=self._indent,
            ensure_ascii=self._ensure_ascii,
        )

    def entities_to_text(
        self,
        entities: List[Any],
        title: str = "分析结果",
    ) -> str:
        """将实体列表转换为纯文本摘要

        Args:
            entities: MedicalEntity或PIIEntity列表
            title: 标题

        Returns:
            格式化的纯文本
        """
        if not entities:
            return f"{title}：未检测到实体"

        lines = [f"{title}（共 {len(entities)} 项）："]
        lines.append("=" * 50)

        for i, entity in enumerate(entities, 1):
            if isinstance(entity, MedicalEntity):
                lines.append(
                    f"{i}. [{entity.type}] {entity.text} "
                    f"(位置: {entity.start}-{entity.end}, "
                    f"置信度: {entity.confidence:.2f})"
                )
            elif isinstance(entity, PIIEntity):
                lines.append(
                    f"{i}. [{entity.type}] {entity.text} "
                    f"-> {entity.masked} "
                    f"(位置: {entity.start}-{entity.end}, "
                    f"置信度: {entity.confidence:.2f})"
                )
            else:
                d = entity.to_dict() if hasattr(entity, "to_dict") else str(entity)
                lines.append(f"{i}. {d}")

        return "\n".join(lines)

    def entities_to_markdown(
        self,
        entities: List[Any],
        title: str = "分析结果",
    ) -> str:
        """将实体列表转换为Markdown格式

        Args:
            entities: MedicalEntity或PIIEntity列表
            title: 标题

        Returns:
            Markdown格式文本
        """
        if not entities:
            return f"## {title}\n\n未检测到实体。"

        lines = [f"## {title}\n"]
        lines.append(f"共检测到 **{len(entities)}** 个实体。\n")

        if entities and isinstance(entities[0], MedicalEntity):
            lines.append("| 序号 | 类型 | 文本 | 位置 | 置信度 |")
            lines.append("|------|------|------|------|--------|")
            for i, entity in enumerate(entities, 1):
                lines.append(
                    f"| {i} | {entity.type} | {entity.text} | "
                    f"{entity.start}-{entity.end} | "
                    f"{entity.confidence:.2f} |"
                )
        elif entities and isinstance(entities[0], PIIEntity):
            lines.append("| 序号 | 类型 | 原文 | 脱敏 | 位置 | 置信度 |")
            lines.append("|------|------|------|------|------|--------|")
            for i, entity in enumerate(entities, 1):
                lines.append(
                    f"| {i} | {entity.type} | {entity.text} | "
                    f"{entity.masked} | {entity.start}-{entity.end} | "
                    f"{entity.confidence:.2f} |"
                )

        return "\n".join(lines)

    def entities_to_bio(
        self,
        text: str,
        entities: List[MedicalEntity],
    ) -> List[str]:
        """将实体列表转换为BIO标注格式

        BIO标注格式：
        - B-{TYPE}: 实体开始
        - I-{TYPE}: 实体内部
        - O: 非实体

        Args:
            text: 原始文本
            entities: MedicalEntity列表

        Returns:
            BIO标注列表，每个元素为 "字符 标签" 格式
        """
        if not text:
            return []

        # 初始化标签为O
        labels = ["O"] * len(text)

        # 标记实体
        for entity in entities:
            for i in range(entity.start, entity.end):
                if i >= len(text):
                    break
                if i == entity.start:
                    labels[i] = f"B-{entity.type}"
                else:
                    labels[i] = f"I-{entity.type}"

        # 生成BIO行
        bio_lines = []
        for i, char in enumerate(text):
            if char == "\n":
                bio_lines.append("")
            else:
                bio_lines.append(f"{char}\t{labels[i]}")

        return bio_lines


class EntityMerger:
    """实体合并器

    对NER和PII的检测结果进行后处理，包括：
    - 相邻同类实体合并
    - 嵌套实体处理
    - 实体边界修正

    Args:
        merge_adjacent: 是否合并相邻同类实体
        max_merge_gap: 允许合并的最大间隔字符数
    """

    def __init__(
        self,
        merge_adjacent: bool = True,
        max_merge_gap: int = 1,
    ) -> None:
        self._merge_adjacent = merge_adjacent
        self._max_merge_gap = max_merge_gap

    def merge_entities(
        self,
        entities: List[MedicalEntity],
        text: str = "",
    ) -> List[MedicalEntity]:
        """合并相邻同类实体

        将类型相同且位置相邻的实体合并为一个实体。

        Args:
            entities: 实体列表
            text: 原始文本（用于提取合并后的文本）

        Returns:
            合并后的实体列表
        """
        if not entities or not self._merge_adjacent:
            return entities

        # 按类型分组
        by_type: Dict[str, List[MedicalEntity]] = {}
        for entity in entities:
            by_type.setdefault(entity.type, []).append(entity)

        merged: List[MedicalEntity] = []
        for etype, type_entities in by_type.items():
            # 按位置排序
            type_entities.sort(key=lambda e: e.start)
            current = type_entities[0]

            for next_entity in type_entities[1:]:
                gap = next_entity.start - current.end
                if gap <= self._max_merge_gap:
                    # 合并
                    if text:
                        merged_text = text[current.start:next_entity.end]
                    else:
                        merged_text = current.text + text[current.end:next_entity.start] + next_entity.text if text else current.text + next_entity.text
                    current = MedicalEntity(
                        text=merged_text,
                        entity_type=etype,
                        start=current.start,
                        end=next_entity.end,
                        confidence=min(current.confidence, next_entity.confidence),
                    )
                else:
                    merged.append(current)
                    current = next_entity
            merged.append(current)

        merged.sort(key=lambda e: e.start)
        return merged

    def resolve_overlaps(
        self,
        ner_entities: List[MedicalEntity],
        pii_entities: List[PIIEntity],
    ) -> Dict[str, List]:
        """解决NER和PII实体之间的重叠冲突

        PII实体优先级高于NER实体，重叠部分以PII为准。

        Args:
            ner_entities: NER实体列表
            pii_entities: PII实体列表

        Returns:
            {"ner": 过滤后的NER实体, "pii": PII实体} 字典
        """
        filtered_ner: List[MedicalEntity] = []

        for ner_entity in ner_entities:
            overlap = False
            for pii_entity in pii_entities:
                if (ner_entity.start < pii_entity.end
                        and ner_entity.end > pii_entity.start):
                    overlap = True
                    break
            if not overlap:
                filtered_ner.append(ner_entity)

        return {
            "ner": filtered_ner,
            "pii": pii_entities,
        }
