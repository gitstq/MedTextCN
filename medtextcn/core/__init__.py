# -*- coding: utf-8 -*-
"""
MedTextCN - 中文医疗文本智能分析工具包

核心模块

提供NER实体识别、PII检测与脱敏、文本结构化分析等核心功能。
"""

from medtextcn.core.models import ModelManager
from medtextcn.core.ner import ChineseMedicalNER, MedicalEntity
from medtextcn.core.pii import ChinesePIIDetector, PIIEntity
from medtextcn.core.structure import StructuredResult, StructuredSection, TextStructurer

__all__ = [
    "ChineseMedicalNER",
    "MedicalEntity",
    "ChinesePIIDetector",
    "PIIEntity",
    "TextStructurer",
    "StructuredSection",
    "StructuredResult",
    "ModelManager",
]
