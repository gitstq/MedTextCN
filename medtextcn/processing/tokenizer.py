# -*- coding: utf-8 -*-
"""
MedTextCN - 中文医疗文本智能分析工具包

中文医疗分词器模块

基于jieba的医学增强分词器，内置医学领域自定义词典，
支持添加自定义词汇。
"""

from __future__ import annotations

import logging
from typing import Dict, Generator, List, Optional, Set, Tuple

logger = logging.getLogger(__name__)

# 尝试导入jieba，不可用时提供降级方案
try:
    import jieba
    import jieba.posseg as pseg
    JIEBA_AVAILABLE = True
except ImportError:
    JIEBA_AVAILABLE = False
    logger.warning(
        "jieba未安装，分词功能将使用降级方案。"
        "请运行 pip install jieba 安装jieba以获得最佳效果。"
    )


# 内置医学领域自定义词典（jieba格式：词语 词频 词性）
BUILTIN_MEDICAL_DICT: List[Tuple[str, int, str]] = [
    # 疾病
    ("糖尿病", 1000, "n"),
    ("高血压", 1000, "n"),
    ("冠心病", 1000, "n"),
    ("心肌梗死", 1000, "n"),
    ("脑梗死", 1000, "n"),
    ("肺炎", 800, "n"),
    ("慢性阻塞性肺疾病", 1000, "n"),
    ("支气管哮喘", 1000, "n"),
    ("肝硬化", 1000, "n"),
    ("肾功能不全", 1000, "n"),
    ("类风湿关节炎", 1000, "n"),
    ("系统性红斑狼疮", 1000, "n"),
    ("甲状腺功能亢进", 1000, "n"),
    ("骨质疏松", 800, "n"),
    ("痛风", 800, "n"),
    ("帕金森病", 1000, "n"),
    ("阿尔茨海默病", 1000, "n"),
    ("癫痫", 800, "n"),
    ("白血病", 1000, "n"),
    ("淋巴瘤", 1000, "n"),
    ("肺癌", 1000, "n"),
    ("胃癌", 1000, "n"),
    ("肝癌", 1000, "n"),
    ("乳腺癌", 1000, "n"),
    ("结直肠癌", 1000, "n"),
    ("宫颈癌", 1000, "n"),
    ("子宫内膜异位症", 1000, "n"),
    ("子宫肌瘤", 800, "n"),
    ("卵巢囊肿", 800, "n"),
    # 症状
    ("头痛", 800, "n"),
    ("头晕", 800, "n"),
    ("胸闷", 800, "n"),
    ("心悸", 800, "n"),
    ("恶心", 800, "n"),
    ("呕吐", 800, "n"),
    ("腹泻", 800, "n"),
    ("便秘", 800, "n"),
    ("水肿", 800, "n"),
    ("呼吸困难", 1000, "n"),
    ("咳嗽", 800, "n"),
    ("咳痰", 800, "n"),
    ("咯血", 800, "n"),
    ("腹痛", 800, "n"),
    ("发热", 800, "n"),
    ("乏力", 800, "n"),
    ("盗汗", 800, "n"),
    ("皮疹", 800, "n"),
    ("瘙痒", 800, "n"),
    ("尿频", 800, "n"),
    ("尿急", 800, "n"),
    ("尿痛", 800, "n"),
    ("血尿", 800, "n"),
    ("黄疸", 800, "n"),
    ("贫血", 800, "n"),
    ("失眠", 800, "n"),
    ("焦虑", 800, "n"),
    # 药物
    ("阿司匹林", 1000, "n"),
    ("布洛芬", 1000, "n"),
    ("二甲双胍", 1000, "n"),
    ("阿莫西林", 1000, "n"),
    ("头孢曲松", 1000, "n"),
    ("左氧氟沙星", 1000, "n"),
    ("奥美拉唑", 1000, "n"),
    ("氨氯地平", 1000, "n"),
    ("硝苯地平", 1000, "n"),
    ("美托洛尔", 1000, "n"),
    ("阿托伐他汀", 1000, "n"),
    ("地塞米松", 1000, "n"),
    ("地高辛", 1000, "n"),
    ("华法林", 1000, "n"),
    ("胰岛素", 1000, "n"),
    ("氯化钠", 800, "n"),
    ("葡萄糖", 800, "n"),
    # 检查
    ("血常规", 1000, "n"),
    ("尿常规", 1000, "n"),
    ("肝功能", 1000, "n"),
    ("肾功能", 1000, "n"),
    ("血糖", 800, "n"),
    ("血脂", 800, "n"),
    ("心电图", 1000, "n"),
    ("CT", 800, "n"),
    ("MRI", 800, "n"),
    ("B超", 800, "n"),
    ("胃镜", 1000, "n"),
    ("肠镜", 1000, "n"),
    ("病理检查", 1000, "n"),
    ("X线", 800, "n"),
    ("超声心动图", 1000, "n"),
    ("肺功能检查", 1000, "n"),
    ("冠脉造影", 1000, "n"),
    # 解剖部位
    ("左心室", 1000, "n"),
    ("冠状动脉", 1000, "n"),
    ("二尖瓣", 1000, "n"),
    ("主动脉", 1000, "n"),
    ("甲状腺", 1000, "n"),
    ("肝脏", 800, "n"),
    ("胆囊", 800, "n"),
    ("胰腺", 800, "n"),
    ("脾脏", 800, "n"),
    ("肾脏", 800, "n"),
    ("膀胱", 800, "n"),
    ("前列腺", 1000, "n"),
    ("子宫", 800, "n"),
    ("卵巢", 800, "n"),
    ("乳腺", 800, "n"),
    # 治疗
    ("化疗", 1000, "n"),
    ("放疗", 1000, "n"),
    ("靶向治疗", 1000, "n"),
    ("免疫治疗", 1000, "n"),
    ("介入治疗", 1000, "n"),
    ("手术切除", 1000, "n"),
    ("抗感染治疗", 1000, "n"),
    ("降压治疗", 1000, "n"),
    ("降糖治疗", 1000, "n"),
    ("透析", 800, "n"),
    ("心肺复苏", 1000, "n"),
]


class MedicalTokenizer:
    """中文医疗分词器

    基于jieba分词引擎，增强医学领域词汇识别能力。
    内置医学自定义词典，支持用户自定义词汇添加。

    当jieba不可用时，自动降级为基于字符的简单分词。

    Args:
        enable_medical_dict: 是否启用医学增强词典

    Examples:
        >>> tokenizer = MedicalTokenizer()
        >>> tokens = tokenizer.tokenize("患者因糖尿病入院，伴有头痛症状")
        >>> print(tokens[:5])
        ['患者', '因', '糖尿病', '入院', '，']
    """

    def __init__(self, enable_medical_dict: bool = True) -> None:
        self._enable_medical_dict = enable_medical_dict
        self._custom_words: Set[str] = set()
        self._initialized = False

        if JIEBA_AVAILABLE:
            self._init_jieba()

    def _init_jieba(self) -> None:
        """初始化jieba分词器，加载医学词典"""
        if self._initialized:
            return

        # 设置jieba日志级别
        jieba.setLogLevel(logging.WARNING)

        # 加载内置医学词典
        if self._enable_medical_dict:
            for word, freq, pos in BUILTIN_MEDICAL_DICT:
                jieba.add_word(word, freq=freq, tag=pos)

        self._initialized = True
        logger.info(
            f"MedicalTokenizer 初始化完成 "
            f"(jieba={'可用' if JIEBA_AVAILABLE else '不可用'})"
        )

    def tokenize(
        self,
        text: str,
        cut_all: bool = False,
        HMM: bool = True,
    ) -> List[str]:
        """对文本进行分词

        Args:
            text: 待分词的中文文本
            cut_all: 是否使用全模式分词
            HMM: 是否使用HMM模型识别新词

        Returns:
            分词结果列表

        Raises:
            ValueError: 当输入文本为空时
        """
        if not text or not text.strip():
            raise ValueError("输入文本不能为空")

        if JIEBA_AVAILABLE:
            self._init_jieba()
            tokens = list(jieba.cut(text, cut_all=cut_all, HMM=HMM))
        else:
            # 降级方案：逐字符分词
            tokens = self._fallback_tokenize(text)

        return tokens

    def tokenize_with_pos(
        self,
        text: str,
    ) -> List[Tuple[str, str]]:
        """带词性标注的分词

        Args:
            text: 待分词的中文文本

        Returns:
            [(词语, 词性)] 列表
        """
        if not text or not text.strip():
            raise ValueError("输入文本不能为空")

        if JIEBA_AVAILABLE:
            self._init_jieba()
            words = pseg.cut(text)
            return [(w.word, w.flag) for w in words]
        else:
            tokens = self._fallback_tokenize(text)
            return [(t, "x") for t in tokens]

    def tokenize_for_search(self, text: str) -> List[str]:
        """搜索引擎模式分词

        在精确模式的基础上，对长词再次切分，提高召回率。

        Args:
            text: 待分词的中文文本

        Returns:
            分词结果列表
        """
        if not text or not text.strip():
            raise ValueError("输入文本不能为空")

        if JIEBA_AVAILABLE:
            self._init_jieba()
            return list(jieba.cut_for_search(text))
        else:
            return self._fallback_tokenize(text)

    def add_word(
        self,
        word: str,
        freq: Optional[int] = None,
        tag: Optional[str] = None,
    ) -> None:
        """添加自定义词汇

        Args:
            word: 要添加的词汇
            freq: 词频，None表示自动计算
            tag: 词性标注
        """
        self._custom_words.add(word)

        if JIEBA_AVAILABLE:
            self._init_jieba()
            if freq is not None and tag is not None:
                jieba.add_word(word, freq=freq, tag=tag)
            elif freq is not None:
                jieba.add_word(word, freq=freq)
            else:
                jieba.add_word(word)

        logger.debug(f"添加自定义词汇: {word}")

    def add_words(
        self,
        words: List[Tuple[str, int, str]],
    ) -> None:
        """批量添加自定义词汇

        Args:
            words: [(词汇, 词频, 词性)] 列表
        """
        for word, freq, tag in words:
            self.add_word(word, freq=freq, tag=tag)

    def load_dict(self, dict_path: str) -> None:
        """加载外部词典文件

        词典文件格式与jieba词典格式一致：词语 词频 词性（空格分隔）

        Args:
            dict_path: 词典文件路径
        """
        if JIEBA_AVAILABLE:
            self._init_jieba()
            jieba.load_userdict(dict_path)
            logger.info(f"已加载外部词典: {dict_path}")
        else:
            logger.warning("jieba不可用，无法加载外部词典")

    def _fallback_tokenize(self, text: str) -> List[str]:
        """降级分词方案

        当jieba不可用时，使用简单的逐字符分词，
        但会合并连续的中文字符为2字词。

        Args:
            text: 输入文本

        Returns:
            分词结果列表
        """
        tokens: List[str] = []
        i = 0
        while i < len(text):
            char = text[i]
            if '\u4e00' <= char <= '\u9fa5':
                # 中文字符：尝试组成2字词
                if i + 1 < len(text) and '\u4e00' <= text[i + 1] <= '\u9fa5':
                    tokens.append(text[i:i + 2])
                    i += 2
                else:
                    tokens.append(char)
                    i += 1
            else:
                tokens.append(char)
                i += 1
        return tokens

    def get_custom_words(self) -> Set[str]:
        """获取已添加的自定义词汇集合

        Returns:
            自定义词汇集合
        """
        return self._custom_words.copy()
