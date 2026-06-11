# -*- coding: utf-8 -*-
"""
MedTextCN - 中文医疗文本智能分析工具包

工具模块

提供校验器、正则模式库和常量定义。
"""

from medtextcn.utils.constants import (
    ENTITY_TYPE_LABELS,
    EntityType,
    MEDICAL_ABBREVIATIONS,
    PII_MASK_DEFAULTS,
    PII_TYPE_LABELS,
    PIIType,
    REPLACE_ADDRESS_POOL,
    REPLACE_NAME_POOL,
    REPLACE_PHONE_POOL,
    SECTION_KEYWORDS,
    SOAP_MAPPING,
    StructuredSectionType,
)
from medtextcn.utils.patterns import (
    ADDRESS_PATTERN,
    ADDRESS_SIMPLE_PATTERN,
    AGE_PATTERN,
    CHINESE_NAME_CONTEXT_PATTERN,
    CHINESE_NAME_PATTERN,
    DATE_PATTERN,
    DATE_PATTERN_CHINESE,
    DATE_PATTERN_SHORT,
    DATE_PATTERN_STANDARD,
    EMAIL_PATTERN,
    ID_CARD_PATTERN,
    ID_CARD_PATTERN_LOOSE,
    MEDICAL_CARD_CONTEXT_PATTERN,
    MEDICAL_CARD_PATTERN,
    PHONE_PATTERN,
    PHONE_PATTERN_LOOSE,
    RECORD_NUMBER_PATTERN,
    RECORD_NUMBER_PURE,
    VITAL_SIGN_PATTERN,
)
from medtextcn.utils.validators import (
    hash_pii,
    validate_chinese_id,
    validate_date,
    validate_email,
    validate_medical_card,
    validate_phone,
)

__all__ = [
    # constants
    "EntityType",
    "PIIType",
    "StructuredSectionType",
    "ENTITY_TYPE_LABELS",
    "PII_TYPE_LABELS",
    "SECTION_KEYWORDS",
    "SOAP_MAPPING",
    "PII_MASK_DEFAULTS",
    "REPLACE_NAME_POOL",
    "REPLACE_PHONE_POOL",
    "REPLACE_ADDRESS_POOL",
    "MEDICAL_ABBREVIATIONS",
    # patterns
    "CHINESE_NAME_PATTERN",
    "CHINESE_NAME_CONTEXT_PATTERN",
    "ID_CARD_PATTERN",
    "ID_CARD_PATTERN_LOOSE",
    "PHONE_PATTERN",
    "PHONE_PATTERN_LOOSE",
    "MEDICAL_CARD_PATTERN",
    "MEDICAL_CARD_CONTEXT_PATTERN",
    "EMAIL_PATTERN",
    "ADDRESS_PATTERN",
    "ADDRESS_SIMPLE_PATTERN",
    "DATE_PATTERN",
    "DATE_PATTERN_STANDARD",
    "DATE_PATTERN_CHINESE",
    "DATE_PATTERN_SHORT",
    "RECORD_NUMBER_PATTERN",
    "RECORD_NUMBER_PURE",
    "VITAL_SIGN_PATTERN",
    "AGE_PATTERN",
    # validators
    "validate_chinese_id",
    "validate_phone",
    "validate_medical_card",
    "validate_email",
    "validate_date",
    "hash_pii",
]
