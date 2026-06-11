# -*- coding: utf-8 -*-
"""
MedTextCN - 中文医疗文本智能分析工具包

批量处理引擎模块

提供高效的批量文本处理能力，支持进度回调和并发控制。
"""

from __future__ import annotations

import logging
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Callable, List, Optional

from medtextcn.config import MedTextCNConfig

logger = logging.getLogger(__name__)


class BatchResult:
    """批量处理结果

    Attributes:
        results: 各文本的处理结果列表
        total: 总处理数量
        success_count: 成功数量
        error_count: 失败数量
        elapsed_time: 总耗时（秒）
        errors: 错误信息列表
    """

    __slots__ = ("results", "total", "success_count", "error_count", "elapsed_time", "errors")

    def __init__(
        self,
        results: List[Any],
        total: int,
        success_count: int,
        error_count: int,
        elapsed_time: float,
        errors: List[dict],
    ) -> None:
        self.results = results
        self.total = total
        self.success_count = success_count
        self.error_count = error_count
        self.elapsed_time = elapsed_time
        self.errors = errors

    def to_dict(self) -> dict:
        """转换为字典格式"""
        return {
            "total": self.total,
            "success_count": self.success_count,
            "error_count": self.error_count,
            "elapsed_time": round(self.elapsed_time, 3),
            "errors": self.errors,
        }

    def summary(self) -> str:
        """生成处理摘要文本"""
        return (
            f"批量处理完成: 总计 {self.total} 条, "
            f"成功 {self.success_count} 条, "
            f"失败 {self.error_count} 条, "
            f"耗时 {self.elapsed_time:.3f} 秒"
        )


class BatchProcessor:
    """批量处理引擎

    支持对大量文本进行批量NER、PII检测、结构化分析等操作。

    特性：
    - 分批处理，避免内存溢出
    - 进度回调，实时反馈处理进度
    - 并发控制，可配置工作线程数
    - 错误隔离，单条失败不影响整体处理

    Args:
        config: MedTextCNConfig配置实例，可选
        max_workers: 最大并发工作线程数，默认为1（串行）
        batch_size: 每批处理的文本数量

    Examples:
        >>> from medtextcn.core.ner import ChineseMedicalNER
        >>> ner = ChineseMedicalNER()
        >>> processor = BatchProcessor(batch_size=4)
        >>> texts = ["患者因糖尿病入院", "高血压病史10年", ...]
        >>> result = processor.process(
        ...     texts,
        ...     process_fn=lambda text: ner.extract(text),
        ... )
        >>> print(result.summary())
    """

    def __init__(
        self,
        config: Optional[MedTextCNConfig] = None,
        max_workers: int = 1,
        batch_size: Optional[int] = None,
    ) -> None:
        self._config = config or MedTextCNConfig()
        self._max_workers = max(1, max_workers)
        self._batch_size = batch_size or self._config.batch_size
        logger.info(
            f"BatchProcessor 初始化完成 "
            f"(workers={self._max_workers}, batch_size={self._batch_size})"
        )

    def process(
        self,
        texts: List[str],
        process_fn: Callable[[str], Any],
        progress_callback: Optional[Callable[[int, int, float], None]] = None,
    ) -> BatchResult:
        """批量处理文本列表

        Args:
            texts: 待处理的文本列表
            process_fn: 单条文本处理函数，接收文本字符串，返回处理结果
            progress_callback: 进度回调函数
                参数: (已处理数量, 总数量, 已用时间秒)

        Returns:
            BatchResult 批量处理结果
        """
        if not texts:
            return BatchResult(
                results=[], total=0, success_count=0,
                error_count=0, elapsed_time=0.0, errors=[],
            )

        results: List[Any] = [None] * len(texts)
        errors: List[dict] = []
        success_count = 0
        start_time = time.time()

        if self._max_workers <= 1:
            # 串行处理
            for i, text in enumerate(texts):
                try:
                    results[i] = process_fn(text)
                    success_count += 1
                except Exception as e:
                    errors.append({
                        "index": i,
                        "text": text[:100],
                        "error": str(e),
                    })
                    logger.error(f"处理第 {i} 条文本失败: {e}")

                # 进度回调
                if progress_callback:
                    elapsed = time.time() - start_time
                    progress_callback(i + 1, len(texts), elapsed)
        else:
            # 并行处理
            with ThreadPoolExecutor(max_workers=self._max_workers) as executor:
                future_to_index = {
                    executor.submit(process_fn, text): i
                    for i, text in enumerate(texts)
                }

                completed = 0
                for future in as_completed(future_to_index):
                    idx = future_to_index[future]
                    try:
                        results[idx] = future.result()
                        success_count += 1
                    except Exception as e:
                        errors.append({
                            "index": idx,
                            "text": texts[idx][:100],
                            "error": str(e),
                        })
                        logger.error(f"处理第 {idx} 条文本失败: {e}")

                    completed += 1
                    if progress_callback:
                        elapsed = time.time() - start_time
                        progress_callback(completed, len(texts), elapsed)

        elapsed_time = time.time() - start_time

        logger.info(
            f"批量处理完成: {success_count}/{len(texts)} 成功, "
            f"耗时 {elapsed_time:.3f}s"
        )

        return BatchResult(
            results=results,
            total=len(texts),
            success_count=success_count,
            error_count=len(errors),
            elapsed_time=elapsed_time,
            errors=errors,
        )

    def process_batched(
        self,
        texts: List[str],
        process_fn: Callable[[List[str]], List[Any]],
        progress_callback: Optional[Callable[[int, int, float], None]] = None,
    ) -> BatchResult:
        """分批处理文本列表

        与process不同，此方法将文本分成多个批次，每批调用一次process_fn。
        适用于支持批量输入的处理函数。

        Args:
            texts: 待处理的文本列表
            process_fn: 批量处理函数，接收文本列表，返回结果列表
            progress_callback: 进度回调函数

        Returns:
            BatchResult 批量处理结果
        """
        if not texts:
            return BatchResult(
                results=[], total=0, success_count=0,
                error_count=0, elapsed_time=0.0, errors=[],
            )

        all_results: List[Any] = []
        errors: List[dict] = []
        success_count = 0
        total = len(texts)
        start_time = time.time()

        # 分批
        batches = [
            texts[i:i + self._batch_size]
            for i in range(0, len(texts), self._batch_size)
        ]

        processed = 0
        for batch_idx, batch in enumerate(batches):
            try:
                batch_results = process_fn(batch)
                if len(batch_results) != len(batch):
                    logger.warning(
                        f"批次 {batch_idx} 返回结果数量 "
                        f"({len(batch_results)}) 与输入数量 "
                        f"({len(batch)}) 不匹配"
                    )
                all_results.extend(batch_results)
                success_count += len(batch)
            except Exception as e:
                errors.append({
                    "batch_index": batch_idx,
                    "batch_size": len(batch),
                    "error": str(e),
                })
                all_results.extend([None] * len(batch))
                logger.error(f"批次 {batch_idx} 处理失败: {e}")

            processed += len(batch)
            if progress_callback:
                elapsed = time.time() - start_time
                progress_callback(processed, total, elapsed)

        elapsed_time = time.time() - start_time

        return BatchResult(
            results=all_results,
            total=total,
            success_count=success_count,
            error_count=total - success_count,
            elapsed_time=elapsed_time,
            errors=errors,
        )
