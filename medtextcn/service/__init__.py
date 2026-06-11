# -*- coding: utf-8 -*-
"""
MedTextCN - 中文医疗文本智能分析工具包

服务模块

提供FastAPI REST服务和数据模型定义。
"""

from medtextcn.service.app import create_app, run_server
from medtextcn.service.schemas import (
    AnalyzeRequest,
    AnalyzeResponse,
    DeidentifyRequest,
    DeidentifyResponse,
    Entity,
    HealthResponse,
    NERRequest,
    NERResponse,
    PIIDetectRequest,
    PIIDetectResponse,
    PIIEntityModel,
    SupportedEntitiesResponse,
    StructureRequest,
    StructureResponse,
    StructuredSection,
)

__all__ = [
    "create_app",
    "run_server",
    "AnalyzeRequest",
    "AnalyzeResponse",
    "NERRequest",
    "NERResponse",
    "PIIDetectRequest",
    "PIIDetectResponse",
    "DeidentifyRequest",
    "DeidentifyResponse",
    "StructureRequest",
    "StructureResponse",
    "Entity",
    "PIIEntityModel",
    "StructuredSection",
    "HealthResponse",
    "SupportedEntitiesResponse",
]
