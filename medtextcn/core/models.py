# -*- coding: utf-8 -*-
"""
MedTextCN - 中文医疗文本智能分析工具包

模型加载与管理模块

管理NER、PII等引擎的初始化和资源管理。
当前版本基于规则+词典引擎，不依赖深度学习模型。
"""

from __future__ import annotations

import logging
from typing import Optional

from medtextcn.config import MedTextCNConfig
from medtextcn.core.ner import ChineseMedicalNER
from medtextcn.core.pii import ChinesePIIDetector
from medtextcn.core.structure import TextStructurer

logger = logging.getLogger(__name__)


class ModelManager:
    """模型管理器

    统一管理NER引擎、PII检测器和文本结构化引擎的初始化和生命周期。
    当前版本使用规则+词典引擎，未来可扩展支持深度学习模型。

    Args:
        config: MedTextCNConfig配置实例，可选

    Examples:
        >>> manager = ModelManager()
        >>> ner = manager.get_ner()
        >>> entities = ner.extract("患者因糖尿病入院")
    """

    def __init__(self, config: Optional[MedTextCNConfig] = None) -> None:
        self._config = config or MedTextCNConfig()
        self._ner: Optional[ChineseMedicalNER] = None
        self._pii_detector: Optional[ChinesePIIDetector] = None
        self._structurer: Optional[TextStructurer] = None
        logger.info("ModelManager 初始化完成")

    def get_ner(self) -> ChineseMedicalNER:
        """获取或创建NER引擎实例

        采用懒加载模式，首次调用时创建实例。

        Returns:
            ChineseMedicalNER实例
        """
        if self._ner is None:
            self._ner = ChineseMedicalNER(config=self._config)
            logger.info("NER引擎已加载")
        return self._ner

    def get_pii_detector(self) -> ChinesePIIDetector:
        """获取或创建PII检测器实例

        采用懒加载模式，首次调用时创建实例。

        Returns:
            ChinesePIIDetector实例
        """
        if self._pii_detector is None:
            self._pii_detector = ChinesePIIDetector(config=self._config)
            logger.info("PII检测器已加载")
        return self._pii_detector

    def get_structurer(self) -> TextStructurer:
        """获取或创建文本结构化引擎实例

        采用懒加载模式，首次调用时创建实例。

        Returns:
            TextStructurer实例
        """
        if self._structurer is None:
            self._structurer = TextStructurer(config=self._config)
            logger.info("文本结构化引擎已加载")
        return self._structurer

    def release(self) -> None:
        """释放所有已加载的引擎资源"""
        self._ner = None
        self._pii_detector = None
        self._structurer = None
        logger.info("所有引擎资源已释放")

    def is_loaded(self) -> dict:
        """检查各引擎的加载状态

        Returns:
            {引擎名称: 是否已加载} 字典
        """
        return {
            "ner": self._ner is not None,
            "pii_detector": self._pii_detector is not None,
            "structurer": self._structurer is not None,
        }

    def preload_all(self) -> None:
        """预加载所有引擎

        在批量处理前调用，避免首次请求的延迟。
        """
        self.get_ner()
        self.get_pii_detector()
        self.get_structurer()
        logger.info("所有引擎预加载完成")
