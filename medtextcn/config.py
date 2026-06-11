# -*- coding: utf-8 -*-
"""
MedTextCN - 中文医疗文本智能分析工具包

配置管理模块
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional


class PIIMode(str, Enum):
    """PII脱敏模式枚举"""
    MASK = "mask"          # 遮蔽替换，如 [姓名]
    REPLACE = "replace"     # 同类替换，如 张三→李四
    HASH = "hash"          # 哈希替换，如 SHA256
    REMOVE = "remove"       # 直接删除


class DeviceType(str, Enum):
    """计算设备类型枚举"""
    CPU = "cpu"
    CUDA = "cuda"
    MPS = "mps"


class Language(str, Enum):
    """支持的语言枚举"""
    ZH_CN = "zh-CN"
    ZH_TW = "zh-TW"
    EN = "en"


@dataclass
class MedTextCNConfig:
    """MedTextCN全局配置类

    Attributes:
        device: 计算设备，支持 'cpu'、'cuda'、'mps'
        batch_size: 批量处理时的批次大小
        pii_mode: PII脱敏模式，支持 'mask'、'replace'、'hash'、'remove'
        language: 语言设置，支持 'zh-CN'、'zh-TW'、'en'
        enable_medical_dict: 是否启用医学增强词典
        log_level: 日志级别
        ner_confidence_threshold: NER识别置信度阈值
        pii_confidence_threshold: PII检测置信度阈值
        enable_fuzzy_matching: 是否启用模糊匹配
        custom_entity_types: 自定义实体类型列表
        custom_pii_types: 自定义PII类型列表
        max_text_length: 单次处理最大文本长度
    """

    device: str = "cpu"
    batch_size: int = 8
    pii_mode: str = "mask"
    language: str = "zh-CN"
    enable_medical_dict: bool = True
    log_level: str = "INFO"
    ner_confidence_threshold: float = 0.5
    pii_confidence_threshold: float = 0.5
    enable_fuzzy_matching: bool = True
    custom_entity_types: List[str] = field(default_factory=list)
    custom_pii_types: List[str] = field(default_factory=list)
    max_text_length: int = 10000

    def __post_init__(self) -> None:
        """配置初始化后校验"""
        self._validate()

    def _validate(self) -> None:
        """校验配置参数合法性"""
        if self.device not in ("cpu", "cuda", "mps"):
            raise ValueError(
                f"不支持的设备类型: {self.device}，"
                f"请选择 'cpu'、'cuda' 或 'mps'"
            )
        if self.batch_size < 1:
            raise ValueError(f"batch_size 必须 >= 1，当前值: {self.batch_size}")
        if self.pii_mode not in ("mask", "replace", "hash", "remove"):
            raise ValueError(
                f"不支持的PII脱敏模式: {self.pii_mode}，"
                f"请选择 'mask'、'replace'、'hash' 或 'remove'"
            )
        if self.language not in ("zh-CN", "zh-TW", "en"):
            raise ValueError(
                f"不支持的语言: {self.language}，"
                f"请选择 'zh-CN'、'zh-TW' 或 'en'"
            )
        if not (0.0 <= self.ner_confidence_threshold <= 1.0):
            raise ValueError(
                f"NER置信度阈值必须在 [0, 1] 之间，"
                f"当前值: {self.ner_confidence_threshold}"
            )
        if not (0.0 <= self.pii_confidence_threshold <= 1.0):
            raise ValueError(
                f"PII置信度阈值必须在 [0, 1] 之间，"
                f"当前值: {self.pii_confidence_threshold}"
            )
        if self.max_text_length < 1:
            raise ValueError(
                f"max_text_length 必须 >= 1，当前值: {self.max_text_length}"
            )

    def get_logger(self, name: str) -> logging.Logger:
        """获取指定名称的Logger实例

        Args:
            name: Logger名称

        Returns:
            配置好日志级别的Logger实例
        """
        logger = logging.getLogger(name)
        logger.setLevel(getattr(logging, self.log_level.upper(), logging.INFO))
        return logger

    def to_dict(self) -> Dict[str, object]:
        """将配置转换为字典

        Returns:
            包含所有配置项的字典
        """
        return {
            "device": self.device,
            "batch_size": self.batch_size,
            "pii_mode": self.pii_mode,
            "language": self.language,
            "enable_medical_dict": self.enable_medical_dict,
            "log_level": self.log_level,
            "ner_confidence_threshold": self.ner_confidence_threshold,
            "pii_confidence_threshold": self.pii_confidence_threshold,
            "enable_fuzzy_matching": self.enable_fuzzy_matching,
            "custom_entity_types": self.custom_entity_types,
            "custom_pii_types": self.custom_pii_types,
            "max_text_length": self.max_text_length,
        }

    @classmethod
    def from_dict(cls, config_dict: Dict[str, object]) -> "MedTextCNConfig":
        """从字典创建配置实例

        Args:
            config_dict: 配置字典

        Returns:
            MedTextCNConfig实例
        """
        valid_keys = {
            "device", "batch_size", "pii_mode", "language",
            "enable_medical_dict", "log_level",
            "ner_confidence_threshold", "pii_confidence_threshold",
            "enable_fuzzy_matching", "custom_entity_types",
            "custom_pii_types", "max_text_length",
        }
        filtered = {k: v for k, v in config_dict.items() if k in valid_keys}
        return cls(**filtered)
