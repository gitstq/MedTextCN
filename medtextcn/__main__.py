# -*- coding: utf-8 -*-
"""
MedTextCN - 中文医疗文本智能分析工具包
CLI 命令行入口
"""

import json
import sys

import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

__version__ = "1.0.0"

console = Console()


@click.group()
@click.version_option(version=__version__, prog_name="medtextcn")
def cli():
    """MedTextCN - 中文医疗文本智能分析工具包

    Chinese Medical Text Intelligence Toolkit
    """
    pass


@cli.command()
@click.argument("text", required=False)
@click.option("--file", "-f", "file_path", type=click.Path(exists=True), help="从文件读取文本")
@click.option(
    "--tasks", "-t",
    type=click.STRING,
    default="ner,pii",
    help="分析任务，逗号分隔: ner, pii",
    show_default=True,
)
@click.option(
    "--output", "-o",
    type=click.Choice(["json", "table", "text"]),
    default="json",
    help="输出格式",
    show_default=True,
)
def analyze(text, file_path, tasks, output):
    """分析医疗文本

    示例: medtextcn analyze "患者因糖尿病入院" --tasks ner,pii --output json
    """
    # 获取输入文本
    if file_path:
        with open(file_path, "r", encoding="utf-8") as f:
            text = f.read()
    elif not text:
        console.print("[red]错误: 请提供文本或使用 --file 指定文件[/red]")
        sys.exit(1)

    task_list = [t.strip() for t in tasks.split(",")]
    results = {}

    for task in task_list:
        if task == "ner":
            results["ner"] = _run_ner(text)
        elif task == "pii":
            results["pii"] = _run_pii(text)
        else:
            console.print(f"[yellow]警告: 未知任务 '{task}'，已跳过[/yellow]")

    # 格式化输出
    if output == "json":
        console.print_json(json.dumps(results, ensure_ascii=False, indent=2))
    elif output == "table":
        _print_table(results)
    elif output == "text":
        _print_text(results)


@cli.command()
@click.option("--host", "-h", default="0.0.0.0", help="监听地址", show_default=True)
@click.option("--port", "-p", default=8080, type=int, help="监听端口", show_default=True)
@click.option("--workers", "-w", default=1, type=int, help="工作进程数", show_default=True)
@click.option("--reload", is_flag=True, help="开发模式热重载")
def serve(host, port, workers, reload):
    """启动API服务

    示例: medtextcn serve --host 0.0.0.0 --port 8080
    """
    try:
        import uvicorn
    except ImportError:
        console.print("[red]错误: 请先安装 uvicorn: pip install uvicorn[/red]")
        sys.exit(1)

    console.print(
        Panel(
            f"[bold green]MedTextCN API 服务启动中...[/bold green]\n"
            f"地址: http://{host}:{port}\n"
            f"文档: http://{host}:{port}/docs\n"
            f"工作进程: {workers}",
            title="MedTextCN Server",
            border_style="green",
        )
    )

    uvicorn.run(
        "medtextcn.service.app:app",
        host=host,
        port=port,
        workers=workers if not reload else 1,
        reload=reload,
    )


@cli.command()
def demo():
    """运行演示示例"""
    console.print(
        Panel(
            "[bold]MedTextCN 演示[/bold]\n\n"
            "本演示展示中文医疗文本分析的核心功能:\n"
            "  1. 命名实体识别 (NER)\n"
            "  2. 个人信息检测 (PII)\n"
            "  3. 文本脱敏处理\n",
            title="MedTextCN Demo",
            border_style="cyan",
        )
    )

    demo_texts = [
        "患者张三，男，45岁，因2型糖尿病合并高血压入院治疗。",
        "身份证号110101199001011234，联系电话13800138000。",
        "处方：二甲双胍片0.5g，每日三次，餐后服用。阿司匹林肠溶片100mg，每日一次。",
    ]

    for i, text in enumerate(demo_texts, 1):
        console.print(f"\n[bold cyan]--- 示例 {i} ---[/bold cyan]")
        console.print(f"[dim]输入:[/dim] {text}")

        ner_result = _run_ner(text)
        pii_result = _run_pii(text)

        if ner_result.get("entities"):
            console.print("[dim]NER结果:[/dim]")
            for ent in ner_result["entities"]:
                console.print(f"  [{ent['type']}] {ent['text']} (位置: {ent['start']}-{ent['end']})")

        if pii_result.get("entities"):
            console.print("[dim]PII结果:[/dim]")
            for ent in pii_result["entities"]:
                console.print(f"  [{ent['type']}] {ent['text']} -> {ent.get('masked', '***')}")

    console.print("\n[bold green]演示完成![/bold green]")


@cli.command()
def version():
    """显示版本信息"""
    console.print(
        Panel(
            f"[bold]MedTextCN[/bold] v{__version__}\n"
            f"中文医疗文本智能分析工具包\n"
            f"Python >= 3.9",
            title="版本信息",
            border_style="blue",
        )
    )


def _run_ner(text):
    """执行命名实体识别"""
    try:
        from medtextcn.ner import extract_entities
        return extract_entities(text)
    except (ImportError, Exception):
        # 回退到简单规则匹配
        return _simple_ner(text)


def _run_pii(text):
    """执行个人信息检测"""
    try:
        from medtextcn.pii import detect_pii
        return detect_pii(text)
    except (ImportError, Exception):
        # 回退到简单规则匹配
        return _simple_pii(text)


def _simple_ner(text):
    """简单的基于规则的NER（回退方案）"""
    entities = []

    # 常见疾病关键词
    diseases = [
        "糖尿病", "高血压", "冠心病", "肺炎", "肺癌", "胃癌",
        "肝炎", "肾炎", "心脏病", "脑梗塞", "脑卒中", "哮喘",
        "支气管炎", "关节炎", "骨质疏松", "甲状腺功能亢进",
        "2型糖尿病", "1型糖尿病",
    ]
    for disease in diseases:
        idx = text.find(disease)
        while idx != -1:
            entities.append({
                "text": disease,
                "type": "DISEASE",
                "start": idx,
                "end": idx + len(disease),
            })
            idx = text.find(disease, idx + 1)

    # 常见药物关键词
    medicines = [
        "二甲双胍", "阿司匹林", "布洛芬", "头孢", "阿莫西林",
        "甲硝唑", "奥美拉唑", "硝苯地平", "氨氯地平", "辛伐他汀",
        "氯吡格雷", "华法林", "胰岛素", "格列美脲",
    ]
    for med in medicines:
        idx = text.find(med)
        while idx != -1:
            entities.append({
                "text": med,
                "type": "MEDICINE",
                "start": idx,
                "end": idx + len(med),
            })
            idx = text.find(med, idx + 1)

    # 常见症状关键词
    symptoms = [
        "头痛", "发热", "咳嗽", "干咳", "腹痛", "恶心", "呕吐",
        "头晕", "乏力", "胸闷", "气短", "水肿", "贫血",
    ]
    for symptom in symptoms:
        idx = text.find(symptom)
        while idx != -1:
            entities.append({
                "text": symptom,
                "type": "SYMPTOM",
                "start": idx,
                "end": idx + len(symptom),
            })
            idx = text.find(symptom, idx + 1)

    entities.sort(key=lambda x: x["start"])
    return {"entities": entities, "text": text}


def _simple_pii(text):
    """简单的基于规则的PII检测（回退方案）"""
    import re

    entities = []

    # 身份证号检测 (18位)
    id_pattern = r'[1-9]\d{5}(?:19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{3}[\dXx]'
    for m in re.finditer(id_pattern, text):
        raw = m.group()
        masked = raw[:6] + "********" + raw[-4:]
        entities.append({
            "text": raw,
            "type": "ID_CARD",
            "start": m.start(),
            "end": m.end(),
            "masked": masked,
        })

    # 手机号检测
    phone_pattern = r'(?<!\d)1[3-9]\d{9}(?!\d)'
    for m in re.finditer(phone_pattern, text):
        raw = m.group()
        masked = raw[:3] + "****" + raw[-4:]
        entities.append({
            "text": raw,
            "type": "PHONE",
            "start": m.start(),
            "end": m.end(),
            "masked": masked,
        })

    # 姓名检测（简单模式：X先生/女士/女士）
    name_pattern = r'([\u4e00-\u9fa5]{2,4})(?:先生|女士|女士)'
    for m in re.finditer(name_pattern, text):
        entities.append({
            "text": m.group(1),
            "type": "NAME",
            "start": m.start(1),
            "end": m.end(1),
            "masked": m.group(1)[0] + "*" * (len(m.group(1)) - 1),
        })

    entities.sort(key=lambda x: x["start"])
    return {"entities": entities, "text": text}


def _print_table(results):
    """以表格形式输出结果"""
    for task_name, task_result in results.items():
        table = Table(title=f"分析结果 - {task_name.upper()}")
        table.add_column("类型", style="cyan")
        table.add_column("文本", style="green")
        table.add_column("位置", style="yellow")

        for entity in task_result.get("entities", []):
            table.add_row(
                entity.get("type", "UNKNOWN"),
                entity.get("text", ""),
                f"{entity.get('start', '')}-{entity.get('end', '')}",
            )

        console.print(table)


def _print_text(results):
    """以纯文本形式输出结果"""
    for task_name, task_result in results.items():
        console.print(f"\n[bold]{task_name.upper()} 结果:[/bold]")
        for entity in task_result.get("entities", []):
            masked_info = ""
            if "masked" in entity:
                masked_info = f" (脱敏: {entity['masked']})"
            console.print(
                f"  [{entity.get('type', 'UNKNOWN')}] "
                f"{entity.get('text', '')} "
                f"@{entity.get('start', '')}-{entity.get('end', '')}"
                f"{masked_info}"
            )


if __name__ == "__main__":
    cli()
