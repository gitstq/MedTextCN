# -*- coding: utf-8 -*-
"""
MedTextCN - 中文医疗文本智能分析工具包

请求/响应数据模型模块

定义FastAPI服务的Pydantic数据模型。
"""

from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


# ============================================================
# 通用数据模型
# ============================================================

class Entity(BaseModel):
    """医学实体数据模型"""
    text: str = Field(..., description="实体原文文本")
    type: str = Field(..., description="实体类型")
    start: int = Field(..., description="起始位置（字符偏移）")
    end: int = Field(..., description="结束位置（字符偏移）")
    confidence: float = Field(..., description="置信度 (0.0-1.0)")
    normalized: Optional[str] = Field(None, description="标准化名称")

    class Config:
        json_schema_extra = {
            "example": {
                "text": "糖尿病",
                "type": "DISEASE",
                "start": 0,
                "end": 3,
                "confidence": 0.95,
                "normalized": "糖尿病",
            }
        }


class PIIEntityModel(BaseModel):
    """PII实体数据模型"""
    text: str = Field(..., description="PII原文文本")
    type: str = Field(..., description="PII类型")
    start: int = Field(..., description="起始位置")
    end: int = Field(..., description="结束位置")
    masked: str = Field(..., description="脱敏后文本")
    confidence: float = Field(..., description="置信度")
    validated: bool = Field(False, description="是否通过格式校验")

    class Config:
        json_schema_extra = {
            "example": {
                "text": "张三",
                "type": "NAME",
                "start": 0,
                "end": 2,
                "masked": "[姓名]",
                "confidence": 0.95,
                "validated": True,
            }
        }


class StructuredSection(BaseModel):
    """结构化段落数据模型"""
    section_type: str = Field(..., description="段落类型")
    title: str = Field(..., description="段落标题")
    content: str = Field(..., description="段落内容")
    soap_category: str = Field("", description="SOAP分类")
    start: int = Field(-1, description="起始位置")
    end: int = Field(-1, description="结束位置")

    class Config:
        json_schema_extra = {
            "example": {
                "section_type": "chief_complaint",
                "title": "主诉",
                "content": "反复咳嗽3天",
                "soap_category": "S",
                "start": 0,
                "end": 20,
            }
        }


# ============================================================
# NER请求/响应
# ============================================================

class NERRequest(BaseModel):
    """NER提取请求"""
    text: str = Field(..., description="待分析的中文医疗文本")
    entity_types: Optional[List[str]] = Field(
        None, description="指定提取的实体类型，None表示全部"
    )
    confidence_threshold: Optional[float] = Field(
        None, description="置信度阈值 (0.0-1.0)"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "text": "患者因糖尿病入院，伴有头痛、恶心症状",
                "entity_types": ["DISEASE", "SYMPTOM"],
                "confidence_threshold": 0.5,
            }
        }


class NERResponse(BaseModel):
    """NER提取响应"""
    success: bool = Field(True, description="是否成功")
    entities: List[Entity] = Field(default_factory=list, description="实体列表")
    total: int = Field(0, description="实体总数")
    message: Optional[str] = Field(None, description="消息")


# ============================================================
# PII检测请求/响应
# ============================================================

class PIIDetectRequest(BaseModel):
    """PII检测请求"""
    text: str = Field(..., description="待检测的文本")
    pii_types: Optional[List[str]] = Field(
        None, description="指定检测的PII类型，None表示全部"
    )
    confidence_threshold: Optional[float] = Field(
        None, description="置信度阈值"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "text": "患者张三，身份证号110101199003076039",
                "pii_types": ["NAME", "ID_CARD"],
            }
        }


class PIIDetectResponse(BaseModel):
    """PII检测响应"""
    success: bool = Field(True, description="是否成功")
    pii_entities: List[PIIEntityModel] = Field(
        default_factory=list, description="PII实体列表"
    )
    total: int = Field(0, description="PII实体总数")
    message: Optional[str] = Field(None, description="消息")


# ============================================================
# 脱敏请求/响应
# ============================================================

class DeidentifyRequest(BaseModel):
    """文本脱敏请求"""
    text: str = Field(..., description="待脱敏的文本")
    mode: Optional[str] = Field(
        "mask", description="脱敏模式: mask/replace/hash/remove"
    )
    pii_types: Optional[List[str]] = Field(
        None, description="指定脱敏的PII类型"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "text": "患者张三，手机号13800138000",
                "mode": "mask",
            }
        }


class DeidentifyResponse(BaseModel):
    """文本脱敏响应"""
    success: bool = Field(True, description="是否成功")
    deidentified_text: str = Field("", description="脱敏后文本")
    pii_entities: List[PIIEntityModel] = Field(
        default_factory=list, description="检测到的PII实体"
    )
    total: int = Field(0, description="PII实体总数")
    message: Optional[str] = Field(None, description="消息")


# ============================================================
# 结构化请求/响应
# ============================================================

class StructureRequest(BaseModel):
    """文本结构化请求"""
    text: str = Field(..., description="待结构化的病历文本")

    class Config:
        json_schema_extra = {
            "example": {
                "text": "主诉：反复咳嗽3天。\n现病史：3天前受凉后出现咳嗽..."
            }
        }


class StructureResponse(BaseModel):
    """文本结构化响应"""
    success: bool = Field(True, description="是否成功")
    sections: List[StructuredSection] = Field(
        default_factory=list, description="结构化段落列表"
    )
    soap: Optional[dict] = Field(None, description="SOAP格式数据")
    metadata: Optional[dict] = Field(None, description="元数据")
    message: Optional[str] = Field(None, description="消息")


# ============================================================
# 综合分析请求/响应
# ============================================================

class AnalyzeRequest(BaseModel):
    """综合分析请求"""
    text: str = Field(..., description="待分析的文本")
    tasks: Optional[List[str]] = Field(
        None, description="分析任务列表: ner/pii/structure"
    )
    pii_mode: Optional[str] = Field(
        "mask", description="PII脱敏模式"
    )
    entity_types: Optional[List[str]] = Field(
        None, description="指定实体类型"
    )
    pii_types: Optional[List[str]] = Field(
        None, description="指定PII类型"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "text": "患者张三，男，65岁，因糖尿病入院",
                "tasks": ["ner", "pii", "structure"],
                "pii_mode": "mask",
            }
        }


class AnalyzeResponse(BaseModel):
    """综合分析响应"""
    success: bool = Field(True, description="是否成功")
    entities: Optional[List[Entity]] = Field(
        None, description="NER实体列表"
    )
    pii_entities: Optional[List[PIIEntityModel]] = Field(
        None, description="PII实体列表"
    )
    deidentified_text: Optional[str] = Field(
        None, description="脱敏后文本"
    )
    sections: Optional[List[StructuredSection]] = Field(
        None, description="结构化段落"
    )
    soap: Optional[dict] = Field(None, description="SOAP数据")
    metadata: Optional[dict] = Field(None, description="元数据")
    message: Optional[str] = Field(None, description="消息")


# ============================================================
# 健康检查响应
# ============================================================

class HealthResponse(BaseModel):
    """健康检查响应"""
    status: str = Field("ok", description="服务状态")
    version: str = Field(..., description="版本号")
    components: dict = Field(default_factory=dict, description="组件状态")


class SupportedEntitiesResponse(BaseModel):
    """支持的实体类型响应"""
    entity_types: List[dict] = Field(
        default_factory=list, description="实体类型列表"
    )
    pii_types: List[dict] = Field(
        default_factory=list, description="PII类型列表"
    )
    section_types: List[dict] = Field(
        default_factory=list, description="段落类型列表"
    )
