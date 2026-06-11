# -*- coding: utf-8 -*-
"""
MedTextCN - 中文医疗文本智能分析工具包

文本结构化分析模块

解析中文病历文本结构，识别主诉、现病史、既往史、个人史、家族史、
体格检查、辅助检查、诊断、处理意见等段落，并输出SOAP格式结构化数据。
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from medtextcn.config import MedTextCNConfig
from medtextcn.utils.constants import (
    SECTION_KEYWORDS,
    SOAP_MAPPING,
    StructuredSectionType,
)

logger = logging.getLogger(__name__)


class StructuredSection:
    """结构化段落数据类

    Attributes:
        section_type: 段落类型（如 chief_complaint, present_illness 等）
        title: 段落标题
        content: 段落内容
        soap_category: SOAP分类（S/A/O/P）
        start: 段落在原文中的起始位置
        end: 段落在原文中的结束位置
    """

    __slots__ = ("section_type", "title", "content", "soap_category", "start", "end")

    def __init__(
        self,
        section_type: str,
        title: str,
        content: str,
        soap_category: str = "",
        start: int = -1,
        end: int = -1,
    ) -> None:
        self.section_type = section_type
        self.title = title
        self.content = content
        self.soap_category = soap_category or SOAP_MAPPING.get(section_type, "")
        self.start = start
        self.end = end

    def to_dict(self) -> Dict[str, object]:
        """转换为字典格式"""
        return {
            "section_type": self.section_type,
            "title": self.title,
            "content": self.content,
            "soap_category": self.soap_category,
            "start": self.start,
            "end": self.end,
        }

    def __repr__(self) -> str:
        return (
            f"StructuredSection(type={self.section_type}, "
            f"title={self.title!r}, content_len={len(self.content)})"
        )


@dataclass
class StructuredResult:
    """文本结构化分析结果

    Attributes:
        raw_text: 原始文本
        sections: 识别到的结构化段落列表
        soap: SOAP格式数据
        metadata: 元数据信息
    """
    raw_text: str = ""
    sections: List[StructuredSection] = field(default_factory=list)
    soap: Dict[str, List[Dict[str, object]]] = field(default_factory=dict)
    metadata: Dict[str, object] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, object]:
        """转换为字典格式"""
        return {
            "raw_text": self.raw_text,
            "sections": [s.to_dict() for s in self.sections],
            "soap": self.soap,
            "metadata": self.metadata,
        }


class TextStructurer:
    """中文医疗文本结构化分析引擎

    解析病历结构，基于关键词匹配和段落结构识别，将自由文本
    转换为结构化字段，并支持SOAP格式输出。

    支持的段落类型：
    - chief_complaint: 主诉
    - present_illness: 现病史
    - past_history: 既往史
    - personal_history: 个人史
    - family_history: 家族史
    - physical_exam: 体格检查
    - auxiliary_exam: 辅助检查
    - diagnosis: 诊断
    - treatment_plan: 处理意见

    Args:
        config: MedTextCNConfig配置实例，可选

    Examples:
        >>> structurer = TextStructurer()
        >>> result = structurer.structure("主诉：反复咳嗽3天。现病史：3天前...")
        >>> for section in result.sections:
        ...     print(f"[{section.title}] {section.content[:50]}")
    """

    def __init__(self, config: Optional[MedTextCNConfig] = None) -> None:
        self._config = config or MedTextCNConfig()
        self._section_patterns: Dict[str, List[re.Pattern]] = {}
        self._compile_section_patterns()
        logger.info("TextStructurer 初始化完成")

    def _compile_section_patterns(self) -> None:
        """编译段落关键词匹配模式

        为每个段落类型编译正则表达式，支持多种关键词变体。
        """
        for section_type, keywords in SECTION_KEYWORDS.items():
            patterns = []
            for keyword in keywords:
                # 匹配 "关键词" 后跟分隔符（冒号、空格等）
                # 不使用DOTALL，避免跨行匹配
                pattern = re.compile(
                    rf'(?:^|\n\s*)'
                    rf'({re.escape(keyword)})'
                    rf'[：:\s]*'
                )
                patterns.append(pattern)
            self._section_patterns[section_type] = patterns

    def structure(self, text: str) -> StructuredResult:
        """对文本进行结构化分析

        Args:
            text: 待分析的中文医疗文本

        Returns:
            StructuredResult 结构化分析结果

        Raises:
            ValueError: 当输入文本为空时
        """
        if not text or not text.strip():
            raise ValueError("输入文本不能为空")

        # 第一步：识别段落
        sections = self._extract_sections(text)

        # 第二步：构建SOAP格式
        soap = self._build_soap(sections)

        # 第三步：提取元数据
        metadata = self._extract_metadata(text, sections)

        result = StructuredResult(
            raw_text=text,
            sections=sections,
            soap=soap,
            metadata=metadata,
        )

        logger.info(
            f"文本结构化完成: 识别到 {len(sections)} 个段落"
        )
        return result

    def _extract_sections(self, text: str) -> List[StructuredSection]:
        """从文本中提取结构化段落

        使用关键词匹配识别各段落，并确定段落边界。

        Args:
            text: 输入文本

        Returns:
            StructuredSection列表
        """
        # 第一步：找到所有段落标题的位置
        section_starts: List[tuple] = []  # (char_offset, section_type, title, content_start)

        for section_type, patterns in self._section_patterns.items():
            for pattern in patterns:
                for match in pattern.finditer(text):
                    # group(1) 是关键词本身
                    keyword = match.group(1)
                    clean_title = keyword.strip("：:\s\n")
                    # match.end() 是分隔符之后的位置，即内容起始
                    section_starts.append((
                        match.start(),
                        section_type,
                        clean_title,
                        match.end(),
                    ))

        # 按位置排序并去重（同一位置只保留第一个匹配）
        section_starts.sort(key=lambda x: x[0])
        seen_positions = set()
        unique_starts = []
        for item in section_starts:
            if item[0] not in seen_positions:
                seen_positions.add(item[0])
                unique_starts.append(item)
        section_starts = unique_starts

        if not section_starts:
            return [
                StructuredSection(
                    section_type="unknown",
                    title="未分类",
                    content=text.strip(),
                    start=0,
                    end=len(text),
                )
            ]

        # 第二步：根据标题位置确定每个段落的内容边界
        final_sections: List[StructuredSection] = []
        for i, (start, stype, title, content_start) in enumerate(section_starts):
            # 确定内容结束位置
            if i + 1 < len(section_starts):
                content_end = section_starts[i + 1][0]
            else:
                content_end = len(text)

            # 提取内容
            content = text[content_start:content_end].strip()

            section = StructuredSection(
                section_type=stype,
                title=title,
                content=content,
                start=start,
                end=content_end,
            )
            final_sections.append(section)

        # 如果没有匹配到任何段落，将整个文本作为未分类内容
        if not final_sections:
            section = StructuredSection(
                section_type="unknown",
                title="未分类",
                content=text.strip(),
                start=0,
                end=len(text),
            )
            final_sections.append(section)

        return final_sections

    def _build_soap(
        self, sections: List[StructuredSection]
    ) -> Dict[str, List[Dict[str, object]]]:
        """构建SOAP格式数据

        将段落按SOAP分类（Subjective/Objective/Assessment/Plan）组织。

        Args:
            sections: 结构化段落列表

        Returns:
            SOAP格式字典
        """
        soap: Dict[str, List[Dict[str, object]]] = {
            "S": [],  # Subjective - 主观信息
            "O": [],  # Objective - 客观信息
            "A": [],  # Assessment - 评估
            "P": [],  # Plan - 计划
        }

        for section in sections:
            category = section.soap_category
            if category in soap:
                soap[category].append(section.to_dict())

        return soap

    def _extract_metadata(
        self,
        text: str,
        sections: List[StructuredSection],
    ) -> Dict[str, object]:
        """提取文本元数据

        从文本中提取年龄、性别等基本信息。

        Args:
            text: 输入文本
            sections: 结构化段落列表

        Returns:
            元数据字典
        """
        metadata: Dict[str, object] = {
            "total_length": len(text),
            "section_count": len(sections),
            "identified_sections": [s.section_type for s in sections],
        }

        # 提取年龄
        age_match = re.search(r'(\d+)\s*岁', text)
        if age_match:
            metadata["age"] = int(age_match.group(1))

        # 提取性别
        if "男" in text and "女" not in text:
            metadata["gender"] = "男"
        elif "女" in text and "男" not in text:
            metadata["gender"] = "女"

        # 提取入院日期
        date_match = re.search(
            r'(\d{4})年(\d{1,2})月(\d{1,2})日', text
        )
        if date_match:
            metadata["date"] = (
                f"{date_match.group(1)}-"
                f"{date_match.group(2).zfill(2)}-"
                f"{date_match.group(3).zfill(2)}"
            )

        return metadata

    def get_supported_sections(self) -> List[str]:
        """获取支持的段落类型列表

        Returns:
            段落类型字符串列表
        """
        return list(StructuredSectionType)

    def format_soap_text(self, result: StructuredResult) -> str:
        """将结构化结果格式化为SOAP文本

        Args:
            result: 结构化分析结果

        Returns:
            格式化的SOAP文本
        """
        lines = []
        soap_labels = {
            "S": "【主观资料 Subjective】",
            "O": "【客观资料 Objective】",
            "A": "【评估 Assessment】",
            "P": "【计划 Plan】",
        }

        for category, label in soap_labels.items():
            sections = result.soap.get(category, [])
            if sections:
                lines.append(label)
                lines.append("-" * 40)
                for section in sections:
                    title = section.get("title", "")
                    content = section.get("content", "")
                    lines.append(f"{title}：{content}")
                lines.append("")

        return "\n".join(lines)
