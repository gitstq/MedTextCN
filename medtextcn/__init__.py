# -*- coding: utf-8 -*-
"""
MedTextCN - 中文医疗文本智能分析工具包

一个纯Python实现的中文医疗NLP工具包，提供以下核心功能：
- NER实体识别：疾病、症状、药物、检查项目、解剖部位、治疗方案
- PII隐私信息检测与脱敏：姓名、身份证、手机号、医保卡号等
- 文本结构化分析：病历结构解析、SOAP格式识别

灵感来源于openmed但完全独立自研，聚焦中文医疗NLP和PIPL合规。

快速开始:
    >>> from medtextcn import analyze_text, extract_entities, detect_pii, deidentify_text
    >>>
    >>> # 一行代码综合分析
    >>> result = analyze_text("患者因糖尿病入院，伴有头痛症状")
    >>>
    >>> # NER实体提取
    >>> entities = extract_entities("患者因糖尿病入院，伴有头痛症状")
    >>> for e in entities:
    ...     print(f"{e['text']} -> {e['type']}")
    >>>
    >>> # PII检测
    >>> pii_list = detect_pii("患者张三，身份证号110101199003076039")
    >>>
    >>> # 文本脱敏
    >>> safe_text = deidentify_text("患者张三，手机号13800138000")
"""

from medtextcn.__about__ import __author__, __description__, __license__, __url__, __version__

__all__ = [
    "__version__",
    "__author__",
    "__description__",
    "__license__",
    "__url__",
    "analyze_text",
    "extract_entities",
    "detect_pii",
    "deidentify_text",
    "structure_text",
    "MedTextCNConfig",
]

# ============================================================
# 延迟导入，避免不必要的模块加载开销
# ============================================================

def _get_model_manager():
    """获取全局模型管理器（懒加载单例）"""
    from medtextcn.core.models import ModelManager
    global _model_manager
    if _model_manager is None:
        _model_manager = ModelManager()
    return _model_manager


_model_manager = None


def analyze_text(
    text: str,
    tasks: list = None,
    config: object = None,
) -> dict:
    """一行代码综合分析中文医疗文本

    对文本同时执行NER实体提取、PII检测和文本结构化分析。

    Args:
        text: 待分析的中文医疗文本
        tasks: 分析任务列表，可选值: ["ner", "pii", "structure"]。
               默认为全部任务。
        config: MedTextCNConfig配置实例，可选。

    Returns:
        分析结果字典，包含以下字段：
        - entities: NER实体列表
        - pii_entities: PII实体列表
        - deidentified_text: 脱敏后文本
        - sections: 结构化段落列表
        - soap: SOAP格式数据
        - metadata: 元数据

    Raises:
        ValueError: 当输入文本为空时

    Examples:
        >>> result = analyze_text("患者张三，男，65岁，因糖尿病入院")
        >>> print(f"发现 {len(result['entities'])} 个医学实体")
        >>> print(f"发现 {len(result['pii_entities'])} 个PII")
        >>> print(f"脱敏文本: {result['deidentified_text']}")
    """
    if not text or not text.strip():
        raise ValueError("输入文本不能为空")

    from medtextcn.config import MedTextCNConfig
    effective_config = config or MedTextCNConfig()
    manager = _get_model_manager()

    effective_tasks = tasks or ["ner", "pii", "structure"]
    result: dict = {}

    if "ner" in effective_tasks:
        ner = manager.get_ner()
        entities = ner.extract(text)
        result["entities"] = [e.to_dict() for e in entities]

    if "pii" in effective_tasks:
        pii_detector = manager.get_pii_detector()
        pii_entities = pii_detector.detect(text)
        result["pii_entities"] = [e.to_dict() for e in pii_entities]
        deidentified_text, _ = pii_detector.deidentify(
            text, mode=effective_config.pii_mode
        )
        result["deidentified_text"] = deidentified_text

    if "structure" in effective_tasks:
        structurer = manager.get_structurer()
        structured = structurer.structure(text)
        result["sections"] = [s.to_dict() for s in structured.sections]
        result["soap"] = structured.soap
        result["metadata"] = structured.metadata

    return result


def extract_entities(
    text: str,
    entity_types: list = None,
) -> list:
    """提取中文医疗文本中的医学实体

    Args:
        text: 待分析的中文医疗文本
        entity_types: 指定提取的实体类型列表，可选值:
            ["DISEASE", "SYMPTOM", "DRUG", "TEST", "ANATOMY", "TREATMENT"]
            默认为全部类型。

    Returns:
        实体字典列表，每个字典包含:
        - text: 实体原文
        - type: 实体类型
        - start: 起始位置
        - end: 结束位置
        - confidence: 置信度

    Raises:
        ValueError: 当输入文本为空时

    Examples:
        >>> entities = extract_entities("患者因糖尿病入院，伴有头痛、恶心症状")
        >>> for e in entities:
        ...     print(f"{e['text']} -> {e['type']} ({e['confidence']:.2f})")
        糖尿病 -> DISEASE (0.95)
        头痛 -> SYMPTOM (0.95)
        恶心 -> SYMPTOM (0.95)
    """
    if not text or not text.strip():
        raise ValueError("输入文本不能为空")

    ner = _get_model_manager().get_ner()
    entities = ner.extract(text, entity_types=entity_types)
    return [e.to_dict() for e in entities]


def detect_pii(text: str) -> list:
    """检测文本中的个人可识别信息（PII）

    支持检测：姓名、身份证号、手机号、医保卡号、邮箱、地址、日期、病历号。

    Args:
        text: 待检测的文本

    Returns:
        PII实体字典列表，每个字典包含:
        - text: PII原文
        - type: PII类型
        - start: 起始位置
        - end: 结束位置
        - masked: 脱敏后文本
        - confidence: 置信度
        - validated: 是否通过格式校验

    Raises:
        ValueError: 当输入文本为空时

    Examples:
        >>> pii_list = detect_pii("患者张三，身份证号110101199003076039")
        >>> for p in pii_list:
        ...     print(f"{p['text']} -> {p['type']} ({p['masked']})")
    """
    if not text or not text.strip():
        raise ValueError("输入文本不能为空")

    detector = _get_model_manager().get_pii_detector()
    entities = detector.detect(text)
    return [e.to_dict() for e in entities]


def deidentify_text(
    text: str,
    mode: str = "mask",
) -> str:
    """对文本中的PII信息进行脱敏处理

    支持以下脱敏模式：
    - mask: 遮蔽替换，如 [姓名]、[身份证号]
    - replace: 同类替换，如 张三 -> 李四
    - hash: SHA256哈希替换
    - remove: 直接删除PII信息

    Args:
        text: 待脱敏的文本
        mode: 脱敏模式，默认为 "mask"

    Returns:
        脱敏后的文本

    Raises:
        ValueError: 当输入文本为空或脱敏模式无效时

    Examples:
        >>> safe = deidentify_text("患者张三，手机号13800138000", mode="mask")
        >>> print(safe)
        '患者[姓名]，手机号[手机号]'
    """
    if not text or not text.strip():
        raise ValueError("输入文本不能为空")

    detector = _get_model_manager().get_pii_detector()
    deidentified_text, _ = detector.deidentify(text, mode=mode)
    return deidentified_text


def structure_text(text: str) -> dict:
    """将病历文本解析为结构化格式

    识别病历中的主诉、现病史、既往史、个人史、家族史、
    体格检查、辅助检查、诊断、处理意见等段落，
    并输出SOAP格式数据。

    Args:
        text: 待结构化的病历文本

    Returns:
        结构化分析结果字典，包含:
        - sections: 结构化段落列表
        - soap: SOAP格式数据
        - metadata: 元数据（年龄、性别等）

    Raises:
        ValueError: 当输入文本为空时

    Examples:
        >>> result = structure_text("主诉：反复咳嗽3天。\\n现病史：3天前受凉后出现咳嗽")
        >>> for s in result['sections']:
        ...     print(f"[{s['title']}] {s['content']}")
    """
    if not text or not text.strip():
        raise ValueError("输入文本不能为空")

    structurer = _get_model_manager().get_structurer()
    result = structurer.structure(text)
    return result.to_dict()


# 导出配置类
from medtextcn.config import MedTextCNConfig  # noqa: E402
