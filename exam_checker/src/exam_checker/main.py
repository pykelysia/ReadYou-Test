import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box

from .extractor import extract_from_image
from .models import ExamResult

app = typer.Typer(help="从试卷图片中提取学生信息并电子化呈现")
console = Console()


def _render(result: ExamResult) -> None:
    # 学生信息面板
    info_lines = []
    s = result.student
    for label, val in [
        ("姓名", s.name), ("学号", s.student_id), ("班级", s.class_name),
        ("学校", s.school), ("日期", s.date), ("科目", s.subject),
    ]:
        if val:
            info_lines.append(f"[bold]{label}：[/bold]{val}")
    for k, v in s.extra.items():
        info_lines.append(f"[bold]{k}：[/bold]{v}")

    score_str = ""
    if result.total_score or result.max_total_score:
        score_str = f"  总分：[bold yellow]{result.total_score or '?'} / {result.max_total_score or '?'}[/bold yellow]"

    console.print(Panel("\n".join(info_lines) + score_str, title="[cyan]学生信息[/cyan]", box=box.ROUNDED))

    # 题目表格
    table = Table(box=box.SIMPLE_HEAD, show_lines=True, highlight=True)
    table.add_column("题号", style="bold cyan", no_wrap=True, width=6)
    table.add_column("题型", width=8)
    table.add_column("题目", overflow="fold")
    table.add_column("作答", overflow="fold")
    table.add_column("得分", justify="center", width=8)
    table.add_column("批注", overflow="fold")

    for q in result.questions:
        score_cell = ""
        if q.score or q.max_score:
            score_cell = f"{q.score or '?'}/{q.max_score or '?'}"
        table.add_row(q.number, q.type, q.content, q.answer, score_cell, q.remarks)

    console.print(Panel(table, title="[cyan]题目详情[/cyan]", box=box.ROUNDED))

    if result.overall_remarks:
        console.print(Panel(result.overall_remarks, title="[cyan]整体评语[/cyan]", box=box.ROUNDED))


@app.command()
def check(
    image: str = typer.Argument(..., help="试卷图片路径（支持 jpg/png/webp/gif）"),
    json_out: bool = typer.Option(False, "--json", help="以 JSON 格式输出原始数据"),
):
    """分析试卷图片，提取学生信息和答题内容并结构化展示。"""
    with console.status("[bold green]正在识别试卷图片…[/bold green]"):
        try:
            result = extract_from_image(image)
        except FileNotFoundError as e:
            console.print(f"[red]错误：{e}[/red]")
            raise typer.Exit(1)
        except ValueError as e:
            console.print(f"[red]配置错误：{e}[/red]")
            raise typer.Exit(1)

    if json_out:
        console.print_json(result.model_dump_json(indent=2))
    else:
        _render(result)
