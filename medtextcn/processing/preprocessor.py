# -*- coding: utf-8 -*-
"""
MedTextCN - 中文医疗文本智能分析工具包

文本预处理模块

提供文本清洗、医学文本标准化、繁简转换等功能。
"""

from __future__ import annotations

import logging
import re
import unicodedata
from typing import Dict, List, Optional, Tuple

from medtextcn.utils.constants import MEDICAL_ABBREVIATIONS

logger = logging.getLogger(__name__)

# 尝试导入繁简转换库
try:
    import opencc
    OPENCC_AVAILABLE = True
except ImportError:
    OPENCC_AVAILABLE = False
    logger.debug(
        "opencc-py未安装，繁简转换功能不可用。"
        "请运行 pip install opencc-py 以启用繁简转换。"
    )


class TextPreprocessor:
    """中文医疗文本预处理器

    提供文本清洗、标准化和繁简转换等功能。

    功能：
    - 文本清洗：去除特殊字符、多余空格、控制字符
    - 医学文本标准化：缩写展开、单位统一、数字格式化
    - 繁简转换：简体/繁体互转（需要opencc-py）

    Args:
        normalize_abbreviations: 是否自动展开医学缩写
        normalize_units: 是否统一计量单位
        remove_control_chars: 是否去除控制字符
        collapse_whitespace: 是否合并多余空白

    Examples:
        >>> preprocessor = TextPreprocessor()
        >>> cleaned = preprocessor.clean("患者  因  糖尿病\\n\\n入院")
        >>> print(cleaned)
        '患者因糖尿病入院'
    """

    def __init__(
        self,
        normalize_abbreviations: bool = True,
        normalize_units: bool = True,
        remove_control_chars: bool = True,
        collapse_whitespace: bool = True,
    ) -> None:
        self._normalize_abbreviations = normalize_abbreviations
        self._normalize_units = normalize_units
        self._remove_control_chars = remove_control_chars
        self._collapse_whitespace = collapse_whitespace
        self._custom_replacements: Dict[str, str] = {}
        logger.info("TextPreprocessor 初始化完成")

    def clean(self, text: str) -> str:
        """清洗文本

        执行以下清洗操作：
        1. 去除控制字符
        2. 统一换行符
        3. 去除多余空格
        4. 去除特殊标记字符

        Args:
            text: 待清洗的文本

        Returns:
            清洗后的文本

        Raises:
            ValueError: 当输入文本为空时
        """
        if not text:
            raise ValueError("输入文本不能为空")

        result = text

        # 去除控制字符（保留换行和制表符）
        if self._remove_control_chars:
            result = self._remove_control_characters(result)

        # 统一换行符为 \\n
        result = result.replace("\r\n", "\n").replace("\r", "\n")

        # 合并多余空白
        if self._collapse_whitespace:
            result = self._collapse_extra_whitespace(result)

        # 应用自定义替换
        if self._custom_replacements:
            for old, new in self._custom_replacements.items():
                result = result.replace(old, new)

        return result.strip()

    def normalize(self, text: str) -> str:
        """标准化文本

        执行医学文本标准化处理：
        1. 全角数字/字母转半角
        2. 展开医学缩写
        3. 统一计量单位

        Args:
            text: 待标准化的文本

        Returns:
            标准化后的文本
        """
        if not text:
            raise ValueError("输入文本不能为空")

        result = text

        # 全角转半角
        result = self._fullwidth_to_halfwidth(result)

        # 展开医学缩写
        if self._normalize_abbreviations:
            result = self._expand_abbreviations(result)

        # 统一计量单位
        if self._normalize_units:
            result = self._normalize_measurement_units(result)

        return result

    def preprocess(self, text: str) -> str:
        """完整的预处理流程

        依次执行清洗和标准化。

        Args:
            text: 待预处理的文本

        Returns:
            预处理后的文本
        """
        cleaned = self.clean(text)
        normalized = self.normalize(cleaned)
        return normalized

    def convert_simplified_to_traditional(self, text: str) -> str:
        """简体转繁体

        Args:
            text: 简体中文文本

        Returns:
            繁体中文文本

        Raises:
            RuntimeError: 当opencc-py未安装时
        """
        if not OPENCC_AVAILABLE:
            raise RuntimeError(
                "繁简转换需要 opencc-py 库。"
                "请运行 pip install opencc-py 安装。"
            )
        converter = opencc.OpenCC("s2t.json")
        return converter.convert(text)

    def convert_traditional_to_simplified(self, text: str) -> str:
        """繁体转简体

        Args:
            text: 繁体中文文本

        Returns:
            简体中文文本

        Raises:
            RuntimeError: 当opencc-py未安装时
        """
        if not OPENCC_AVAILABLE:
            raise RuntimeError(
                "繁简转换需要 opencc-py 库。"
                "请运行 pip install opencc-py 安装。"
            )
        converter = opencc.OpenCC("t2s.json")
        return converter.convert(text)

    def add_replacement(self, old: str, new: str) -> None:
        """添加自定义文本替换规则

        Args:
            old: 要替换的文本
            new: 替换后的文本
        """
        self._custom_replacements[old] = new

    def add_replacements(self, replacements: Dict[str, str]) -> None:
        """批量添加自定义文本替换规则

        Args:
            replacements: {原文: 替换文本} 字典
        """
        self._custom_replacements.update(replacements)

    def _remove_control_characters(self, text: str) -> str:
        """去除控制字符

        保留换行符(\\n)和制表符(\\t)。

        Args:
            text: 输入文本

        Returns:
            去除控制字符后的文本
        """
        result = []
        for char in text:
            if char in ("\n", "\t"):
                result.append(char)
            elif unicodedata.category(char)[0] != "C":
                result.append(char)
        return "".join(result)

    def _collapse_extra_whitespace(self, text: str) -> str:
        """合并多余空白字符

        Args:
            text: 输入文本

        Returns:
            合并空白后的文本
        """
        # 合并行内多余空格（保留换行）
        lines = text.split("\n")
        collapsed_lines = []
        for line in lines:
            collapsed = re.sub(r'[ \t]+', ' ', line).strip()
            collapsed_lines.append(collapsed)
        return "\n".join(collapsed_lines)

    def _fullwidth_to_halfwidth(self, text: str) -> str:
        """全角数字/字母转半角

        Args:
            text: 输入文本

        Returns:
            转换后的文本
        """
        result = []
        for char in text:
            code = ord(char)
            # 全角空格
            if code == 0x3000:
                result.append(" ")
            # 全角数字/字母范围
            elif 0xFF01 <= code <= 0xFF5E:
                result.append(chr(code - 0xFEE0))
            else:
                result.append(char)
        return "".join(result)

    def _expand_abbreviations(self, text: str) -> str:
        """展开医学缩写

        Args:
            text: 输入文本

        Returns:
            展开缩写后的文本
        """
        result = text
        for abbr, full in MEDICAL_ABBREVIATIONS.items():
            # 使用词边界匹配，避免部分替换
            result = re.sub(
                rf'\b{re.escape(abbr)}\b',
                full,
                result
            )
        return result

    def _normalize_measurement_units(self, text: str) -> str:
        """统一计量单位

        Args:
            text: 输入文本

        Returns:
            统一单位后的文本
        """
        # 统一温度单位
        result = re.sub(r'(\d+(?:\.\d+)?)\s*°C', r'\1℃', text)
        result = re.sub(r'(\d+(?:\.\d+)?)\s*度', r'\1℃', text)

        # 统一血压单位
        result = re.sub(
            r'(\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)\s*mmhg',
            r'\1/\2mmHg',
            result,
            flags=re.IGNORECASE,
        )

        # 统一体重单位
        result = re.sub(
            r'(\d+(?:\.\d+)?)\s*千克',
            r'\1kg',
            result,
        )
        result = re.sub(
            r'(\d+(?:\.\d+)?)\s*公斤',
            r'\1kg',
            result,
        )

        # 统一长度单位
        result = re.sub(
            r'(\d+(?:\.\d+)?)\s*厘米',
            r'\1cm',
            result,
        )
        result = re.sub(
            r'(\d+(?:\.\d+)?)\s*毫米',
            r'\1mm',
            result,
        )

        return result
