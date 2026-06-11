# -*- coding: utf-8 -*-
"""
MedTextCN - 中文医疗文本智能分析工具包

常量定义模块

定义实体类型、标签映射、医学领域相关常量等。
"""

from __future__ import annotations

from enum import Enum
from typing import Dict, List


class EntityType(str, Enum):
    """医学实体类型枚举"""
    DISEASE = "DISEASE"           # 疾病
    SYMPTOM = "SYMPTOM"           # 症状
    DRUG = "DRUG"                 # 药物
    TEST = "TEST"                 # 检查项目
    ANATOMY = "ANATOMY"           # 解剖部位
    TREATMENT = "TREATMENT"       # 治疗方案


class PIIType(str, Enum):
    """PII类型枚举"""
    NAME = "NAME"                 # 姓名
    ID_CARD = "ID_CARD"           # 身份证号
    PHONE = "PHONE"               # 手机号
    MEDICAL_CARD = "MEDICAL_CARD" # 医保卡号
    EMAIL = "EMAIL"               # 邮箱
    ADDRESS = "ADDRESS"           # 地址
    DATE = "DATE"                 # 日期
    RECORD_NUMBER = "RECORD_NUMBER"  # 病历号


class StructuredSectionType(str, Enum):
    """病历结构化段落类型枚举"""
    CHIEF_COMPLAINT = "chief_complaint"           # 主诉
    PRESENT_ILLNESS = "present_illness"           # 现病史
    PAST_HISTORY = "past_history"                 # 既往史
    PERSONAL_HISTORY = "personal_history"        # 个人史
    FAMILY_HISTORY = "family_history"            # 家族史
    PHYSICAL_EXAM = "physical_exam"              # 体格检查
    AUXILIARY_EXAM = "auxiliary_exam"            # 辅助检查
    DIAGNOSIS = "diagnosis"                      # 诊断
    TREATMENT_PLAN = "treatment_plan"            # 处理意见


# 实体类型中文标签映射
ENTITY_TYPE_LABELS: Dict[str, str] = {
    EntityType.DISEASE: "疾病",
    EntityType.SYMPTOM: "症状",
    EntityType.DRUG: "药物",
    EntityType.TEST: "检查项目",
    EntityType.ANATOMY: "解剖部位",
    EntityType.TREATMENT: "治疗方案",
}

# PII类型中文标签映射
PII_TYPE_LABELS: Dict[str, str] = {
    PIIType.NAME: "姓名",
    PIIType.ID_CARD: "身份证号",
    PIIType.PHONE: "手机号",
    PIIType.MEDICAL_CARD: "医保卡号",
    PIIType.EMAIL: "邮箱",
    PIIType.ADDRESS: "地址",
    PIIType.DATE: "日期",
    PIIType.RECORD_NUMBER: "病历号",
}

# 病历段落关键词映射
SECTION_KEYWORDS: Dict[str, List[str]] = {
    StructuredSectionType.CHIEF_COMPLAINT: [
        "主诉", "主 诉",
    ],
    StructuredSectionType.PRESENT_ILLNESS: [
        "现病史", "现 病 史", "病史",
    ],
    StructuredSectionType.PAST_HISTORY: [
        "既往史", "既 往 史",
    ],
    StructuredSectionType.PERSONAL_HISTORY: [
        "个人史", "个 人 史",
    ],
    StructuredSectionType.FAMILY_HISTORY: [
        "家族史", "家 族 史",
    ],
    StructuredSectionType.PHYSICAL_EXAM: [
        "体格检查", "体 格 检 查", "查体",
    ],
    StructuredSectionType.AUXILIARY_EXAM: [
        "辅助检查", "辅 助 检 查", "实验室检查",
    ],
    StructuredSectionType.DIAGNOSIS: [
        "诊断", "初步诊断", "最终诊断", "入院诊断", "出院诊断",
    ],
    StructuredSectionType.TREATMENT_PLAN: [
        "处理意见", "处理", "治疗方案", "医嘱", "治疗",
    ],
}

# SOAP格式映射
SOAP_MAPPING: Dict[str, str] = {
    StructuredSectionType.CHIEF_COMPLAINT: "S",     # Subjective
    StructuredSectionType.PRESENT_ILLNESS: "S",
    StructuredSectionType.PAST_HISTORY: "S",
    StructuredSectionType.PERSONAL_HISTORY: "S",
    StructuredSectionType.FAMILY_HISTORY: "S",
    StructuredSectionType.PHYSICAL_EXAM: "O",      # Objective
    StructuredSectionType.AUXILIARY_EXAM: "O",
    StructuredSectionType.DIAGNOSIS: "A",           # Assessment
    StructuredSectionType.TREATMENT_PLAN: "P",      # Plan
}

# 脱敏默认替换文本
PII_MASK_DEFAULTS: Dict[str, str] = {
    PIIType.NAME: "[姓名]",
    PIIType.ID_CARD: "[身份证号]",
    PIIType.PHONE: "[手机号]",
    PIIType.MEDICAL_CARD: "[医保卡号]",
    PIIType.EMAIL: "[邮箱]",
    PIIType.ADDRESS: "[地址]",
    PIIType.DATE: "[日期]",
    PIIType.RECORD_NUMBER: "[病历号]",
}

# 替换模式下的常用中文姓名
REPLACE_NAME_POOL: List[str] = [
    "张三", "李四", "王五", "赵六", "孙七",
    "周八", "吴九", "郑十", "钱一", "陈二",
]

# 替换模式下的常用手机号
REPLACE_PHONE_POOL: List[str] = [
    "13800138000", "13900139000", "15012345678",
]

# 替换模式下的常用地址
REPLACE_ADDRESS_POOL: List[str] = [
    "北京市朝阳区XX路XX号",
    "上海市浦东新区XX路XX号",
    "广州市天河区XX路XX号",
]

# 医学缩写展开映射
MEDICAL_ABBREVIATIONS: Dict[str, str] = {
    "BP": "血压",
    "HR": "心率",
    "RR": "呼吸频率",
    "T": "体温",
    "SpO2": "血氧饱和度",
    "WBC": "白细胞",
    "RBC": "红细胞",
    "HGB": "血红蛋白",
    "PLT": "血小板",
    "ALT": "谷丙转氨酶",
    "AST": "谷草转氨酶",
    "BUN": "尿素氮",
    "Cr": "肌酐",
    "GLU": "血糖",
    "TC": "总胆固醇",
    "TG": "甘油三酯",
    "HDL": "高密度脂蛋白",
    "LDL": "低密度脂蛋白",
    "ECG": "心电图",
    "CT": "计算机断层扫描",
    "MRI": "磁共振成像",
    "B超": "B型超声检查",
    "X光": "X线检查",
    "PET": "正电子发射断层扫描",
    "ICU": "重症监护室",
    "OR": "手术室",
    "OPD": "门诊",
    "IPD": "住院",
    "Rx": "处方",
    "qd": "每日一次",
    "bid": "每日两次",
    "tid": "每日三次",
    "qid": "每日四次",
    "q8h": "每8小时一次",
    "q12h": "每12小时一次",
    "qn": "每晚一次",
    "prn": "必要时",
    "sos": "需要时",
    "iv": "静脉注射",
    "im": "肌肉注射",
    "sc": "皮下注射",
    "po": "口服",
    "ig": "静脉滴注",
}
