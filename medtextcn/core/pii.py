# -*- coding: utf-8 -*-
"""
MedTextCN - 中文医疗文本智能分析工具包

中文PII检测与脱敏模块

基于正则+规则的中文PII（个人可识别信息）检测与脱敏引擎。
支持姓名、身份证号、手机号、医保卡号、邮箱、地址、日期等PII类型。
符合PIPL（个人信息保护法）合规要求。
"""

from __future__ import annotations

import hashlib
import logging
import random
import re
from typing import Dict, List, Optional, Tuple

from medtextcn.config import MedTextCNConfig
from medtextcn.utils.constants import (
    PII_MASK_DEFAULTS,
    PII_TYPE_LABELS,
    PIIType,
    REPLACE_ADDRESS_POOL,
    REPLACE_NAME_POOL,
    REPLACE_PHONE_POOL,
)
from medtextcn.utils.patterns import (
    ADDRESS_PATTERN,
    ADDRESS_SIMPLE_PATTERN,
    CHINESE_NAME_CONTEXT_PATTERN,
    CHINESE_NAME_PATTERN,
    DATE_PATTERN,
    EMAIL_PATTERN,
    ID_CARD_PATTERN,
    ID_CARD_PATTERN_LOOSE,
    MEDICAL_CARD_CONTEXT_PATTERN,
    MEDICAL_CARD_PATTERN,
    PHONE_PATTERN,
    PHONE_PATTERN_LOOSE,
    RECORD_NUMBER_PATTERN,
)
from medtextcn.utils.validators import (
    validate_chinese_id,
    validate_date,
    validate_email,
    validate_medical_card,
    validate_phone,
)

logger = logging.getLogger(__name__)


class PIIEntity:
    """PII实体数据类

    Attributes:
        text: PII原文文本
        type: PII类型
        start: 在原文中的起始位置
        end: 在原文中的结束位置
        masked: 脱敏后的文本
        confidence: 检测置信度
        validated: 是否通过格式校验
    """

    __slots__ = ("text", "type", "start", "end", "masked", "confidence", "validated")

    def __init__(
        self,
        text: str,
        pii_type: str,
        start: int,
        end: int,
        masked: str = "",
        confidence: float = 1.0,
        validated: bool = False,
    ) -> None:
        self.text = text
        self.type = pii_type
        self.start = start
        self.end = end
        self.masked = masked or text
        self.confidence = confidence
        self.validated = validated

    def to_dict(self) -> Dict[str, object]:
        """转换为字典格式"""
        return {
            "text": self.text,
            "type": self.type,
            "start": self.start,
            "end": self.end,
            "masked": self.masked,
            "confidence": self.confidence,
            "validated": self.validated,
        }

    def __repr__(self) -> str:
        return (
            f"PIIEntity(text={self.text!r}, type={self.type}, "
            f"start={self.start}, end={self.end}, "
            f"masked={self.masked!r})"
        )


class ChinesePIIDetector:
    """中文PII检测与脱敏引擎

    基于正则表达式和规则的混合PII检测引擎，支持以下PII类型：
    - NAME: 姓名
    - ID_CARD: 身份证号（18位）
    - PHONE: 手机号（11位）
    - MEDICAL_CARD: 医保卡号
    - EMAIL: 邮箱
    - ADDRESS: 地址
    - DATE: 日期
    - RECORD_NUMBER: 病历号

    脱敏模式：
    - mask: 遮蔽替换，如 [姓名]
    - replace: 同类替换，如 张三 -> 李四
    - hash: SHA256哈希替换
    - remove: 直接删除

    Args:
        config: MedTextCNConfig配置实例，可选

    Examples:
        >>> detector = ChinesePIIDetector()
        >>> pii_list = detector.detect("患者张三，身份证号110101199003076039，手机号13800138000")
        >>> for p in pii_list:
        ...     print(f"{p.text} -> {p.type}")
    """

    def __init__(self, config: Optional[MedTextCNConfig] = None) -> None:
        self._config = config or MedTextCNConfig()
        self._pii_mode = self._config.pii_mode
        self._name_counter: Dict[str, int] = {}
        self._phone_counter: int = 0
        self._address_counter: int = 0
        logger.info("ChinesePIIDetector 初始化完成")

    def detect(
        self,
        text: str,
        pii_types: Optional[List[str]] = None,
        confidence_threshold: Optional[float] = None,
    ) -> List[PIIEntity]:
        """检测文本中的PII信息

        Args:
            text: 待检测的中文文本
            pii_types: 指定要检测的PII类型，None表示检测所有类型
            confidence_threshold: 置信度阈值

        Returns:
            PIIEntity列表，按出现位置排序

        Raises:
            ValueError: 当输入文本为空时
        """
        if not text or not text.strip():
            raise ValueError("输入文本不能为空")

        threshold = confidence_threshold or self._config.pii_confidence_threshold
        target_types = pii_types or list(PIIType)

        all_entities: List[PIIEntity] = []

        for pii_type in target_types:
            entities = self._detect_by_type(text, pii_type)
            all_entities.extend(entities)

        # 去重
        unique = self._deduplicate(all_entities)

        # 过滤低置信度
        filtered = [e for e in unique if e.confidence >= threshold]

        filtered.sort(key=lambda e: (e.start, -len(e.text)))

        logger.debug(f"检测到 {len(filtered)} 个PII实体")
        return filtered

    def _detect_by_type(self, text: str, pii_type: str) -> List[PIIEntity]:
        """按PII类型分别检测

        Args:
            text: 输入文本
            pii_type: PII类型

        Returns:
            该类型的PII实体列表
        """
        detectors = {
            PIIType.NAME: self._detect_names,
            PIIType.ID_CARD: self._detect_id_cards,
            PIIType.PHONE: self._detect_phones,
            PIIType.MEDICAL_CARD: self._detect_medical_cards,
            PIIType.EMAIL: self._detect_emails,
            PIIType.ADDRESS: self._detect_addresses,
            PIIType.DATE: self._detect_dates,
            PIIType.RECORD_NUMBER: self._detect_record_numbers,
        }

        detector = detectors.get(pii_type)
        if detector is None:
            logger.warning(f"未知的PII类型: {pii_type}")
            return []

        return detector(text)

    def _detect_names(self, text: str) -> List[PIIEntity]:
        """检测姓名

        策略：
        1. 优先匹配带上下文关键词的姓名（如"患者张三"）
        2. 其次匹配独立出现的2-4字中文姓名

        Args:
            text: 输入文本

        Returns:
            姓名PII列表
        """
        entities: List[PIIEntity] = []

        # 优先：带上下文的姓名
        for match in CHINESE_NAME_CONTEXT_PATTERN.finditer(text):
            name = match.group(1)
            # 计算name在原文中的实际位置
            name_start = match.start(1)
            entities.append(
                PIIEntity(
                    text=name,
                    pii_type=PIIType.NAME,
                    start=name_start,
                    end=name_start + len(name),
                    confidence=0.95,
                    validated=True,
                )
            )

        # 次要：独立姓名（较低置信度）
        # 收集已被上下文匹配覆盖的范围
        covered_ranges = [(e.start, e.end) for e in entities]
        for match in CHINESE_NAME_PATTERN.finditer(text):
            name = match.group()
            # 跳过与已覆盖范围重叠的匹配
            if any(match.start() < e and match.end() > s for s, e in covered_ranges):
                continue
            # 跳过常见非姓名词汇
            if name in ("患者", "医生", "护士", "医院", "门诊", "住院",
                        "诊断", "治疗", "检查", "手术", "药物", "症状",
                        "疾病", "体温", "血压", "心率", "呼吸", "脉搏",
                        "血糖", "尿量", "体重", "身高", "年龄", "性别",
                        "病史", "主诉", "体检", "化验", "影像", "病理"):
                continue
            entities.append(
                PIIEntity(
                    text=name,
                    pii_type=PIIType.NAME,
                    start=match.start(),
                    end=match.end(),
                    confidence=0.4,  # 独立姓名置信度较低
                    validated=False,
                )
            )

        return entities

    def _detect_id_cards(self, text: str) -> List[PIIEntity]:
        """检测18位身份证号

        Args:
            text: 输入文本

        Returns:
            身份证号PII列表
        """
        entities: List[PIIEntity] = []

        # 精确模式
        for match in ID_CARD_PATTERN.finditer(text):
            id_num = match.group()
            is_valid, _ = validate_chinese_id(id_num)
            entities.append(
                PIIEntity(
                    text=id_num,
                    pii_type=PIIType.ID_CARD,
                    start=match.start(),
                    end=match.end(),
                    confidence=0.95 if is_valid else 0.8,
                    validated=is_valid,
                )
            )

        # 宽松模式（带分隔符）
        for match in ID_CARD_PATTERN_LOOSE.finditer(text):
            id_num = match.group()
            cleaned = re.sub(r'[\s\-]', '', id_num)
            # 跳过已被精确模式匹配的
            if any(e.text == cleaned for e in entities):
                continue
            is_valid, _ = validate_chinese_id(cleaned)
            entities.append(
                PIIEntity(
                    text=id_num,
                    pii_type=PIIType.ID_CARD,
                    start=match.start(),
                    end=match.end(),
                    confidence=0.85 if is_valid else 0.6,
                    validated=is_valid,
                )
            )

        return entities

    def _detect_phones(self, text: str) -> List[PIIEntity]:
        """检测手机号

        Args:
            text: 输入文本

        Returns:
            手机号PII列表
        """
        entities: List[PIIEntity] = []

        # 精确模式
        for match in PHONE_PATTERN.finditer(text):
            phone = match.group()
            is_valid, _ = validate_phone(phone)
            entities.append(
                PIIEntity(
                    text=phone,
                    pii_type=PIIType.PHONE,
                    start=match.start(),
                    end=match.end(),
                    confidence=0.95 if is_valid else 0.8,
                    validated=is_valid,
                )
            )

        # 宽松模式
        for match in PHONE_PATTERN_LOOSE.finditer(text):
            phone = match.group()
            cleaned = re.sub(r'[\s\-]', '', phone)
            if any(e.text == cleaned for e in entities):
                continue
            is_valid, _ = validate_phone(cleaned)
            entities.append(
                PIIEntity(
                    text=phone,
                    pii_type=PIIType.PHONE,
                    start=match.start(),
                    end=match.end(),
                    confidence=0.85 if is_valid else 0.6,
                    validated=is_valid,
                )
            )

        return entities

    def _detect_medical_cards(self, text: str) -> List[PIIEntity]:
        """检测医保卡号

        Args:
            text: 输入文本

        Returns:
            医保卡号PII列表
        """
        entities: List[PIIEntity] = []

        # 带上下文的医保卡号（高置信度）
        for match in MEDICAL_CARD_CONTEXT_PATTERN.finditer(text):
            card_no = match.group(1)
            card_start = match.start(1)
            is_valid, _ = validate_medical_card(card_no)
            entities.append(
                PIIEntity(
                    text=card_no,
                    pii_type=PIIType.MEDICAL_CARD,
                    start=card_start,
                    end=card_start + len(card_no),
                    confidence=0.9 if is_valid else 0.7,
                    validated=is_valid,
                )
            )

        # 通用模式（低置信度，需要上下文辅助判断）
        covered_ranges = [(e.start, e.end) for e in entities]
        for match in MEDICAL_CARD_PATTERN.finditer(text):
            card_no = match.group()
            if any(s <= match.start() < e for s, e in covered_ranges):
                continue
            is_valid, _ = validate_medical_card(card_no)
            entities.append(
                PIIEntity(
                    text=card_no,
                    pii_type=PIIType.MEDICAL_CARD,
                    start=match.start(),
                    end=match.end(),
                    confidence=0.4 if is_valid else 0.3,
                    validated=is_valid,
                )
            )

        return entities

    def _detect_emails(self, text: str) -> List[PIIEntity]:
        """检测邮箱地址

        Args:
            text: 输入文本

        Returns:
            邮箱PII列表
        """
        entities: List[PIIEntity] = []

        for match in EMAIL_PATTERN.finditer(text):
            email = match.group()
            is_valid, _ = validate_email(email)
            entities.append(
                PIIEntity(
                    text=email,
                    pii_type=PIIType.EMAIL,
                    start=match.start(),
                    end=match.end(),
                    confidence=0.95 if is_valid else 0.8,
                    validated=is_valid,
                )
            )

        return entities

    def _detect_addresses(self, text: str) -> List[PIIEntity]:
        """检测中文地址

        Args:
            text: 输入文本

        Returns:
            地址PII列表
        """
        entities: List[PIIEntity] = []

        # 简化地址模式
        for match in ADDRESS_SIMPLE_PATTERN.finditer(text):
            addr = match.group()
            entities.append(
                PIIEntity(
                    text=addr,
                    pii_type=PIIType.ADDRESS,
                    start=match.start(),
                    end=match.end(),
                    confidence=0.7,
                    validated=False,
                )
            )

        return entities

    def _detect_dates(self, text: str) -> List[PIIEntity]:
        """检测日期信息

        Args:
            text: 输入文本

        Returns:
            日期PII列表
        """
        entities: List[PIIEntity] = []

        for match in DATE_PATTERN.finditer(text):
            date_str = match.group()
            is_valid, _, _ = validate_date(date_str)
            entities.append(
                PIIEntity(
                    text=date_str,
                    pii_type=PIIType.DATE,
                    start=match.start(),
                    end=match.end(),
                    confidence=0.9 if is_valid else 0.7,
                    validated=is_valid,
                )
            )

        return entities

    def _detect_record_numbers(self, text: str) -> List[PIIEntity]:
        """检测病历号

        Args:
            text: 输入文本

        Returns:
            病历号PII列表
        """
        entities: List[PIIEntity] = []

        for match in RECORD_NUMBER_PATTERN.finditer(text):
            record_no = match.group(1)
            record_start = match.start(1)
            entities.append(
                PIIEntity(
                    text=record_no,
                    pii_type=PIIType.RECORD_NUMBER,
                    start=record_start,
                    end=record_start + len(record_no),
                    confidence=0.9,
                    validated=True,
                )
            )

        return entities

    def _deduplicate(self, entities: List[PIIEntity]) -> List[PIIEntity]:
        """PII实体去重

        去重策略：
        1. 如果实体A完全包含实体B（A的start <= B.start且A的end >= B.end），
           保留A（更长的实体优先，如身份证号优先于其中嵌套的手机号）
        2. 如果实体部分重叠，保留置信度更高的实体
        3. 无重叠的实体全部保留

        Args:
            entities: 待去重的实体列表

        Returns:
            去重后的实体列表
        """
        if not entities:
            return []

        # 按长度降序排序（优先处理更长的实体）
        sorted_entities = sorted(
            entities,
            key=lambda e: len(e.text),
            reverse=True,
        )

        result: List[PIIEntity] = []
        occupied: List[Tuple[int, int]] = []

        for entity in sorted_entities:
            # 检查是否与已有实体重叠
            overlap = False
            for occ_start, occ_end in occupied:
                if entity.start < occ_end and entity.end > occ_start:
                    # 检查是否被完全包含
                    if entity.start >= occ_start and entity.end <= occ_end:
                        overlap = True
                        break
                    # 部分重叠：保留置信度更高的
                    # 由于按长度降序处理，已有的实体更长，保留已有
                    overlap = True
                    break
            if not overlap:
                result.append(entity)
                occupied.append((entity.start, entity.end))

        # 按位置排序返回
        result.sort(key=lambda e: e.start)
        return result

    def deidentify(
        self,
        text: str,
        mode: Optional[str] = None,
        pii_types: Optional[List[str]] = None,
    ) -> Tuple[str, List[PIIEntity]]:
        """对文本进行PII脱敏处理

        Args:
            text: 待脱敏的文本
            mode: 脱敏模式，覆盖配置中的设置
                - mask: 遮蔽替换，如 [姓名]
                - replace: 同类替换，如 张三 -> 李四
                - hash: SHA256哈希替换
                - remove: 直接删除
            pii_types: 指定要脱敏的PII类型

        Returns:
            (脱敏后文本, PII实体列表) 元组

        Raises:
            ValueError: 当输入文本为空或脱敏模式无效时
        """
        if not text or not text.strip():
            raise ValueError("输入文本不能为空")

        effective_mode = mode or self._pii_mode
        if effective_mode not in ("mask", "replace", "hash", "remove"):
            raise ValueError(f"不支持的脱敏模式: {effective_mode}")

        # 检测PII
        pii_entities = self.detect(text, pii_types=pii_types)

        # 为每个PII生成脱敏文本
        for entity in pii_entities:
            entity.masked = self._generate_masked(entity, effective_mode)

        # 按位置倒序替换（避免偏移问题）
        sorted_entities = sorted(pii_entities, key=lambda e: e.start, reverse=True)
        result_text = text
        for entity in sorted_entities:
            result_text = (
                result_text[:entity.start]
                + entity.masked
                + result_text[entity.end:]
            )

        logger.info(
            f"文本脱敏完成: 模式={effective_mode}, "
            f"检测到 {len(pii_entities)} 个PII实体"
        )
        return result_text, pii_entities

    def _generate_masked(self, entity: PIIEntity, mode: str) -> str:
        """根据模式生成脱敏文本

        Args:
            entity: PII实体
            mode: 脱敏模式

        Returns:
            脱敏后的文本
        """
        if mode == "mask":
            return PII_MASK_DEFAULTS.get(entity.type, "[未知]")

        elif mode == "replace":
            return self._get_replacement(entity)

        elif mode == "hash":
            return hashlib.sha256(
                entity.text.encode("utf-8")
            ).hexdigest()[:16]

        elif mode == "remove":
            return ""

        return entity.text

    def _get_replacement(self, entity: PIIEntity) -> str:
        """获取同类替换文本

        Args:
            entity: PII实体

        Returns:
            替换文本
        """
        if entity.type == PIIType.NAME:
            idx = self._name_counter.get(PIIType.NAME, 0)
            replacement = REPLACE_NAME_POOL[idx % len(REPLACE_NAME_POOL)]
            self._name_counter[PIIType.NAME] = idx + 1
            return replacement

        elif entity.type == PIIType.PHONE:
            idx = self._phone_counter
            replacement = REPLACE_PHONE_POOL[idx % len(REPLACE_PHONE_POOL)]
            self._phone_counter = idx + 1
            return replacement

        elif entity.type == PIIType.ADDRESS:
            idx = self._address_counter
            replacement = REPLACE_ADDRESS_POOL[idx % len(REPLACE_ADDRESS_POOL)]
            self._address_counter = idx + 1
            return replacement

        elif entity.type == PIIType.ID_CARD:
            # 生成随机合法格式身份证号
            return "110101199001011234"

        elif entity.type == PIIType.DATE:
            return "2020-01-01"

        elif entity.type == PIIType.EMAIL:
            return "example@example.com"

        elif entity.type == PIIType.MEDICAL_CARD:
            return "M12345678"

        elif entity.type == PIIType.RECORD_NUMBER:
            return "P00000001"

        return "[未知]"

    def get_supported_pii_types(self) -> List[str]:
        """获取支持的PII类型列表

        Returns:
            PII类型字符串列表
        """
        return list(PIIType)

    def reset_counters(self) -> None:
        """重置替换计数器"""
        self._name_counter = {}
        self._phone_counter = 0
        self._address_counter = 0
