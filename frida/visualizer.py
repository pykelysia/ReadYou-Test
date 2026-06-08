"""可视化：将 NetworkX 调用图导出为 DOT / Mermaid / HTML 三种格式。"""

import json
import os
import textwrap
from pathlib import Path

import networkx as nx


# ─── DOT (Graphviz) ──────────────────────────────────────────────────────────

def to_dot(G: nx.DiGraph, title: str = "CallGraph") -> str:
    """输出 Graphviz DOT 格式字符串。节点按调用次数着色，边宽度反映调用频率。"""
    if G.number_of_nodes() == 0:
        return 'digraph CallGraph { label="(empty)"; }'

    max_calls = max((d.get("call_count", 1) for _, d in G.nodes(data=True)), default=1)
    max_weight = max((d.get("weight", 1) for _, _, d in G.edges(data=True)), default=1)

    lines = [
        f'digraph "{title}" {{',
        '  graph [rankdir=LR fontname="Helvetica" label="%s" labelloc=t];' % title,
        '  node [shape=box style="rounded,filled" fontname="Helvetica" fontsize=10];',
        '  edge [fontname="Helvetica" fontsize=8];',
        "",
    ]

    for node, data in G.nodes(data=True):
        calls = data.get("call_count", 1)
        intensity = int(255 - 200 * (calls / max_calls))
        color = f"#{intensity:02x}ccff"
        label = data.get("short_name", node.split(".")[-1])
        avg_ms = data.get("avg_duration_ms", 0)
        tooltip = f"{node}\\ncalls={calls} avg={avg_ms:.1f}ms"
        safe_id = _dot_id(node)
        lines.append(
            f'  {safe_id} [label="{label}" fillcolor="{color}" tooltip="{tooltip}"];'
        )

    lines.append("")

    for src, dst, data in G.edges(data=True):
        weight = data.get("weight", 1)
        penwidth = 1.0 + 3.0 * (weight / max_weight)
        label = str(weight) if weight > 1 else ""
        lines.append(
            f'  {_dot_id(src)} -> {_dot_id(dst)} '
            f'[label="{label}" penwidth="{penwidth:.1f}"];'
        )

    lines.append("}")
    return "\n".join(lines)


def _dot_id(name: str) -> str:
    """把全限定类名转为合法 DOT 节点 ID。"""
    return '"' + name.replace('"', '\\"') + '"'


# ─── Mermaid ─────────────────────────────────────────────────────────────────

def to_mermaid(G: nx.DiGraph, direction: str = "LR") -> str:
    """输出 Mermaid flowchart 格式字符串。"""
    if G.number_of_nodes() == 0:
        return f"flowchart {direction}\n  empty[\"(empty)\"]"

    # 为每个节点分配短 ID
    node_ids: dict[str, str] = {}
    for i, node in enumerate(G.nodes()):
        node_ids[node] = f"n{i}"

    lines = [f"flowchart {direction}"]

    for node, data in G.nodes(data=True):
        nid = node_ids[node]
        label = data.get("short_name", node.split(".")[-1])
        calls = data.get("call_count", 0)
        display = f"{label}\\n×{calls}" if calls else label
        lines.append(f'  {nid}["{display}"]')

    lines.append("")

    for src, dst, data in G.edges(data=True):
        weight = data.get("weight", 1)
        arrow = f"-- {weight} -->" if weight > 1 else "-->"
        lines.append(f"  {node_ids[src]} {arrow} {node_ids[dst]}")

    return "\n".join(lines)


# ─── HTML（内嵌 vis-network 交互图）────────────────────────────────────────

_HTML_TEMPLATE = """\
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="UTF-8">
<title>{title}</title>
<script src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
<style>
  body {{ margin: 0; font-family: sans-serif; background: #1e1e2e; color: #cdd6f4; }}
  #graph {{ width: 100vw; height: 90vh; border: none; }}
  #info {{ padding: 8px 16px; font-size: 12px; background: #313244; }}
</style>
</head>
<body>
<div id="info">{title} — {n_nodes} 个节点，{n_edges} 条边 | 拖拽/滚轮缩放，点击节点查看详情</div>
<div id="graph"></div>
<script>
const nodesData = {nodes_json};
const edgesData = {edges_json};
const container = document.getElementById('graph');
const data = {{
  nodes: new vis.DataSet(nodesData),
  edges: new vis.DataSet(edgesData),
}};
const options = {{
  layout: {{ improvedLayout: true }},
  physics: {{ solver: 'forceAtlas2Based', stabilization: {{ iterations: 200 }} }},
  nodes: {{
    shape: 'box', borderWidth: 1,
    color: {{ border: '#89b4fa', background: '#313244', highlight: {{ background: '#89b4fa' }} }},
    font: {{ color: '#cdd6f4', size: 12 }},
  }},
  edges: {{
    arrows: 'to', color: {{ color: '#6c7086', highlight: '#89b4fa' }},
    smooth: {{ type: 'cubicBezier' }},
  }},
}};
const network = new vis.Network(container, data, options);
network.on('click', function(params) {{
  if (params.nodes.length > 0) {{
    const node = nodesData.find(n => n.id === params.nodes[0]);
    if (node) alert(node.title);
  }}
}});
</script>
</body>
</html>
"""


def to_html(G: nx.DiGraph, title: str = "CallGraph") -> str:
    """输出内嵌 vis-network 的交互式 HTML 调用图。"""
    max_calls = max((d.get("call_count", 1) for _, d in G.nodes(data=True)), default=1)
    max_weight = max((d.get("weight", 1) for _, _, d in G.edges(data=True)), default=1)

    nodes_list = []
    for i, (node, data) in enumerate(G.nodes(data=True)):
        calls = data.get("call_count", 1)
        avg_ms = data.get("avg_duration_ms", 0.0)
        size = 12 + 20 * (calls / max_calls)
        label = data.get("short_name", node.split(".")[-1])
        title_str = f"{node}\\ncalls={calls}  avg={avg_ms:.1f}ms"
        nodes_list.append({
            "id": i,
            "label": label,
            "title": title_str,
            "value": size,
            "_name": node,
        })

    name_to_id = {n["_name"]: n["id"] for n in nodes_list}
    for n in nodes_list:
        del n["_name"]

    edges_list = []
    for eid, (src, dst, data) in enumerate(G.edges(data=True)):
        weight = data.get("weight", 1)
        width = 1 + 4 * (weight / max_weight)
        edges_list.append({
            "id": eid,
            "from": name_to_id[src],
            "to": name_to_id[dst],
            "label": str(weight) if weight > 1 else "",
            "width": round(width, 1),
        })

    return _HTML_TEMPLATE.format(
        title=title,
        n_nodes=G.number_of_nodes(),
        n_edges=G.number_of_edges(),
        nodes_json=json.dumps(nodes_list, ensure_ascii=False),
        edges_json=json.dumps(edges_list, ensure_ascii=False),
    )


# ─── 统一保存接口 ─────────────────────────────────────────────────────────────

def save_all(G: nx.DiGraph, out_dir: str, title: str = "CallGraph") -> dict[str, Path]:
    """将三种格式全部保存到 out_dir，返回各格式的文件路径。"""
    os.makedirs(out_dir, exist_ok=True)
    base = Path(out_dir)
    paths: dict[str, Path] = {}

    dot_path = base / "callgraph.dot"
    dot_path.write_text(to_dot(G, title), encoding="utf-8")
    paths["dot"] = dot_path

    mermaid_path = base / "callgraph.md"
    mermaid_path.write_text(
        "```mermaid\n" + to_mermaid(G) + "\n```\n", encoding="utf-8"
    )
    paths["mermaid"] = mermaid_path

    html_path = base / "callgraph.html"
    html_path.write_text(to_html(G, title), encoding="utf-8")
    paths["html"] = html_path

    return paths
