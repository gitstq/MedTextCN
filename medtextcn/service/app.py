# -*- coding: utf-8 -*-
"""
MedTextCN - 中文医疗文本智能分析工具包

FastAPI REST服务模块

提供中文医疗文本分析的REST API服务。
"""

from __future__ import annotations

import logging
from typing import List, Optional

from medtextcn.__about__ import __version__
from medtextcn.config import MedTextCNConfig
from medtextcn.core.models import ModelManager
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
from medtextcn.utils.constants import (
    ENTITY_TYPE_LABELS,
    PII_TYPE_LABELS,
    SECTION_KEYWORDS,
    EntityType,
    PIIType,
    StructuredSectionType,
)

logger = logging.getLogger(__name__)

# 尝试导入FastAPI和UVICORN
try:
    from fastapi import FastAPI, HTTPException
    FASTAPI_AVAILABLE = True
except ImportError:
    FASTAPI_AVAILABLE = False
    logger.warning(
        "FastAPI未安装，REST服务不可用。"
        "请运行 pip install fastapi uvicorn 安装。"
    )


def create_app(
    config: Optional[MedTextCNConfig] = None,
) -> "FastAPI":
    """创建FastAPI应用实例

    Args:
        config: MedTextCNConfig配置实例，可选

    Returns:
        FastAPI应用实例

    Raises:
        RuntimeError: 当FastAPI未安装时
    """
    if not FASTAPI_AVAILABLE:
        raise RuntimeError(
            "FastAPI未安装，无法创建REST服务。"
            "请运行 pip install fastapi uvicorn 安装。"
        )

    app_config = config or MedTextCNConfig()
    model_manager = ModelManager(config=app_config)

    app = FastAPI(
        title="MedTextCN API",
        description="中文医疗文本智能分析工具包 REST API",
        version=__version__,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    @app.get(
        "/api/v1/health",
        response_model=HealthResponse,
        tags=["系统"],
        summary="健康检查",
        description="检查服务运行状态和各组件加载情况",
    )
    async def health_check() -> HealthResponse:
        """健康检查接口"""
        return HealthResponse(
            status="ok",
            version=__version__,
            components={
                "ner": "loaded" if model_manager.get_ner() else "not_loaded",
                "pii_detector": "loaded" if model_manager.get_pii_detector() else "not_loaded",
                "structurer": "loaded" if model_manager.get_structurer() else "not_loaded",
            },
        )

    @app.get(
        "/api/v1/supported-entities",
        response_model=SupportedEntitiesResponse,
        tags=["元数据"],
        summary="支持的实体类型",
        description="获取NER、PII和结构化分析支持的所有类型",
    )
    async def get_supported_entities() -> SupportedEntitiesResponse:
        """获取支持的实体类型"""
        entity_types = [
            {"type": et.value, "label": ENTITY_TYPE_LABELS.get(et.value, et.value)}
            for et in EntityType
        ]
        pii_types = [
            {"type": pt.value, "label": PII_TYPE_LABELS.get(pt.value, pt.value)}
            for pt in PIIType
        ]
        section_types = [
            {"type": st.value, "keywords": SECTION_KEYWORDS.get(st.value, [])}
            for st in StructuredSectionType
        ]
        return SupportedEntitiesResponse(
            entity_types=entity_types,
            pii_types=pii_types,
            section_types=section_types,
        )

    @app.post(
        "/api/v1/analyze",
        response_model=AnalyzeResponse,
        tags=["分析"],
        summary="综合分析",
        description="对文本执行NER、PII检测和结构化分析",
    )
    async def analyze_text(request: AnalyzeRequest) -> AnalyzeResponse:
        """综合分析接口"""
        try:
            tasks = request.tasks or ["ner", "pii", "structure"]
            result = AnalyzeResponse(success=True)

            if "ner" in tasks:
                ner = model_manager.get_ner()
                entities = ner.extract(
                    request.text,
                    entity_types=request.entity_types,
                )
                result.entities = [
                    Entity(**e.to_dict()) for e in entities
                ]

            if "pii" in tasks:
                pii_detector = model_manager.get_pii_detector()
                pii_entities = pii_detector.detect(
                    request.text,
                    pii_types=request.pii_types,
                )
                result.pii_entities = [
                    PIIEntityModel(**e.to_dict()) for e in pii_entities
                ]
                # 自动脱敏
                _, masked_entities = pii_detector.deidentify(
                    request.text,
                    mode=request.pii_mode or "mask",
                    pii_types=request.pii_types,
                )
                result.deidentified_text, _ = pii_detector.deidentify(
                    request.text,
                    mode=request.pii_mode or "mask",
                    pii_types=request.pii_types,
                )

            if "structure" in tasks:
                structurer = model_manager.get_structurer()
                structured = structurer.structure(request.text)
                result.sections = [
                    StructuredSection(**s.to_dict()) for s in structured.sections
                ]
                result.soap = structured.soap
                result.metadata = structured.metadata

            return result

        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            logger.error(f"综合分析失败: {e}", exc_info=True)
            raise HTTPException(status_code=500, detail=f"分析失败: {str(e)}")

    @app.post(
        "/api/v1/ner",
        response_model=NERResponse,
        tags=["NER"],
        summary="NER实体提取",
        description="从中文医疗文本中提取医学实体",
    )
    async def extract_ner(request: NERRequest) -> NERResponse:
        """NER实体提取接口"""
        try:
            ner = model_manager.get_ner()
            entities = ner.extract(
                request.text,
                entity_types=request.entity_types,
                confidence_threshold=request.confidence_threshold,
            )
            return NERResponse(
                success=True,
                entities=[Entity(**e.to_dict()) for e in entities],
                total=len(entities),
            )
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            logger.error(f"NER提取失败: {e}", exc_info=True)
            raise HTTPException(status_code=500, detail=f"NER提取失败: {str(e)}")

    @app.post(
        "/api/v1/pii/detect",
        response_model=PIIDetectResponse,
        tags=["PII"],
        summary="PII检测",
        description="检测文本中的个人可识别信息",
    )
    async def detect_pii(request: PIIDetectRequest) -> PIIDetectResponse:
        """PII检测接口"""
        try:
            detector = model_manager.get_pii_detector()
            pii_entities = detector.detect(
                request.text,
                pii_types=request.pii_types,
                confidence_threshold=request.confidence_threshold,
            )
            return PIIDetectResponse(
                success=True,
                pii_entities=[
                    PIIEntityModel(**e.to_dict()) for e in pii_entities
                ],
                total=len(pii_entities),
            )
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            logger.error(f"PII检测失败: {e}", exc_info=True)
            raise HTTPException(status_code=500, detail=f"PII检测失败: {str(e)}")

    @app.post(
        "/api/v1/pii/deidentify",
        response_model=DeidentifyResponse,
        tags=["PII"],
        summary="文本脱敏",
        description="对文本中的PII信息进行脱敏处理",
    )
    async def deidentify_text(request: DeidentifyRequest) -> DeidentifyResponse:
        """文本脱敏接口"""
        try:
            detector = model_manager.get_pii_detector()
            deidentified_text, pii_entities = detector.deidentify(
                request.text,
                mode=request.mode,
                pii_types=request.pii_types,
            )
            return DeidentifyResponse(
                success=True,
                deidentified_text=deidentified_text,
                pii_entities=[
                    PIIEntityModel(**e.to_dict()) for e in pii_entities
                ],
                total=len(pii_entities),
            )
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            logger.error(f"文本脱敏失败: {e}", exc_info=True)
            raise HTTPException(status_code=500, detail=f"文本脱敏失败: {str(e)}")

    @app.post(
        "/api/v1/structure",
        response_model=StructureResponse,
        tags=["结构化"],
        summary="文本结构化",
        description="将病历文本解析为结构化格式",
    )
    async def structure_text(request: StructureRequest) -> StructureResponse:
        """文本结构化接口"""
        try:
            structurer = model_manager.get_structurer()
            result = structurer.structure(request.text)
            return StructureResponse(
                success=True,
                sections=[
                    StructuredSection(**s.to_dict()) for s in result.sections
                ],
                soap=result.soap,
                metadata=result.metadata,
            )
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            logger.error(f"文本结构化失败: {e}", exc_info=True)
            raise HTTPException(
                status_code=500, detail=f"文本结构化失败: {str(e)}"
            )

    return app


def run_server(
    host: str = "0.0.0.0",
    port: int = 8000,
    config: Optional[MedTextCNConfig] = None,
    reload: bool = False,
) -> None:
    """启动MedTextCN REST服务

    Args:
        host: 监听地址
        port: 监听端口
        config: MedTextCNConfig配置实例
        reload: 是否启用热重载

    Raises:
        RuntimeError: 当FastAPI或uvicorn未安装时
    """
    if not FASTAPI_AVAILABLE:
        raise RuntimeError(
            "FastAPI未安装，无法启动REST服务。"
            "请运行 pip install fastapi uvicorn 安装。"
        )

    try:
        import uvicorn
    except ImportError:
        raise RuntimeError(
            "uvicorn未安装，无法启动REST服务。"
            "请运行 pip install uvicorn 安装。"
        )

    app = create_app(config=config)
    logger.info(f"启动MedTextCN REST服务: http://{host}:{port}")
    uvicorn.run(app, host=host, port=port, reload=reload)
