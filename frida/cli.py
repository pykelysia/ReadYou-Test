"""CLI 入口：frida_callgraph 命令行工具。"""

import sys
from pathlib import Path

import click

from .collector import Collector
from .config import HookConfig
from .graph import build_graph, stats, subgraph_around, top_nodes
from .parser import parse_events
from .visualizer import save_all


@click.group()
def cli():
    """基于 Frida Python API 的 Android 应用调用图生成工具。"""


# ─── record 子命令 ────────────────────────────────────────────────────────────

@cli.command()
@click.option("--package", "-p", default="me.ash.reader", show_default=True,
              help="目标应用包名")
@click.option("--classes", "-c", multiple=True,
              help="要 hook 的类名前缀（可多次指定），默认使用 config.py 中的预设")
@click.option("--duration", "-d", default=0, type=int, show_default=True,
              help="采集时长（秒），0 表示手动 Ctrl-C 停止")
@click.option("--out", "-o", default="callgraph_out", show_default=True,
              help="输出目录")
@click.option("--serial", "-s", default=None,
              help="设备序列号（多设备时指定）")
@click.option("--capture-args", is_flag=True, default=False,
              help="同时捕获方法参数（日志量大增）")
@click.option("--min-calls", default=1, type=int, show_default=True,
              help="边的最小调用次数过滤阈值")
@click.option("--max-depth", default=20, type=int, show_default=True,
              help="调用栈最大深度")
def record(package, classes, duration, out, serial, capture_args, min_calls, max_depth):
    """在设备上 attach 目标应用，采集调用事件，生成调用图。"""
    from .config import DEFAULT_CLASS_PATTERNS

    cfg = HookConfig(
        package=package,
        class_patterns=list(classes) if classes else DEFAULT_CLASS_PATTERNS,
        max_depth=max_depth,
        capture_args=capture_args,
        timeout_sec=duration,
        output_dir=out,
        device_serial=serial,
    )

    collector = Collector(cfg)

    click.echo(f"[+] attach → {package}")
    try:
        hooked = collector.start()
    except Exception as e:
        click.secho(f"[!] attach 失败: {e}", fg="red")
        sys.exit(1)

    click.echo(f"[+] 已 hook {hooked} 个方法")

    if duration > 0:
        click.echo(f"[+] 采集 {duration} 秒…")
    else:
        click.echo("[+] 采集中，按 Ctrl-C 停止…")

    events = collector.collect(duration_sec=duration)
    click.echo(f"[+] 收集到 {len(events)} 个事件")

    # 保存原始事件
    raw_path = collector.save_raw(events, out)
    click.echo(f"[+] 原始事件 → {raw_path}")

    _build_and_save(events, out, package, min_calls)


# ─── analyze 子命令（离线分析已有 JSONL）────────────────────────────────────

@cli.command()
@click.argument("jsonl_path", type=click.Path(exists=True))
@click.option("--out", "-o", default="callgraph_out", show_default=True,
              help="输出目录")
@click.option("--min-calls", default=1, type=int, show_default=True,
              help="边的最小调用次数过滤阈值")
@click.option("--center", default=None,
              help="以指定方法全名为中心提取子图（如 me.ash.reader.domain.service.LocalRssService.sync）")
@click.option("--radius", default=2, type=int, show_default=True,
              help="子图半径（与 --center 配合使用）")
def analyze(jsonl_path, out, min_calls, center, radius):
    """从已有的 raw_events.jsonl 离线分析并生成调用图。"""
    from .collector import Collector as C
    events = C.load_raw(jsonl_path)
    click.echo(f"[+] 加载 {len(events)} 个事件 ← {jsonl_path}")
    _build_and_save(events, out, Path(jsonl_path).stem, min_calls, center, radius)


# ─── stats 子命令 ─────────────────────────────────────────────────────────────

@cli.command("stats")
@click.argument("jsonl_path", type=click.Path(exists=True))
@click.option("--min-calls", default=1, type=int, show_default=True)
@click.option("--top", default=10, type=int, show_default=True,
              help="显示调用次数最多的前 N 个方法")
def show_stats(jsonl_path, min_calls, top):
    """打印调用图统计信息（不生成文件）。"""
    from .collector import Collector as C
    events = C.load_raw(jsonl_path)
    roots = parse_events(events)
    G = build_graph(roots, min_calls=min_calls)
    s = stats(G)

    click.echo(f"\n节点数:    {s['nodes']}")
    click.echo(f"边数:      {s['edges']}")
    click.echo(f"平均度:    {s.get('avg_degree', 0):.2f}")
    click.echo(f"弱连通分量: {s.get('weakly_connected_components', 0)}")

    click.echo(f"\n── 调用次数 Top {top} ──")
    for name, data in top_nodes(G, n=top, by="call_count"):
        calls = data.get("call_count", 0)
        avg = data.get("avg_duration_ms", 0.0)
        short = data.get("short_name", name)
        click.echo(f"  {calls:>6}×  {avg:>8.1f}ms  {short}")


# ─── 公共构建逻辑 ─────────────────────────────────────────────────────────────

def _build_and_save(events, out, title, min_calls, center=None, radius=2):
    roots = parse_events(events)
    G = build_graph(roots, min_calls=min_calls)

    if center:
        if center not in G:
            click.secho(f"[!] center 节点 '{center}' 不在图中", fg="yellow")
        else:
            G = subgraph_around(G, center, radius=radius)
            click.echo(f"[+] 子图（center={center}, radius={radius}）: "
                       f"{G.number_of_nodes()} 节点, {G.number_of_edges()} 边")

    s = stats(G)
    click.echo(f"[+] 调用图: {s['nodes']} 节点, {s['edges']} 边")

    paths = save_all(G, out, title=title)
    for fmt, path in paths.items():
        click.echo(f"[+] {fmt:8s} → {path}")

    click.secho("[✓] 完成", fg="green")


if __name__ == "__main__":
    cli()
