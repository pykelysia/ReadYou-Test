"""调用图构建：基于 NetworkX 有向图，统计边权重和节点热度。"""

from collections import defaultdict
from typing import Optional

import networkx as nx

from .parser import CallNode, extract_edges, flatten


def build_graph(
    roots: list[CallNode],
    min_calls: int = 1,
    exclude_patterns: Optional[list[str]] = None,
) -> nx.DiGraph:
    """
    从调用树根节点列表构建有向调用图。

    节点属性：
      - call_count: 该方法被调用的总次数
      - total_duration_ms: 累计耗时
      - avg_duration_ms: 平均耗时
      - short_name: 简短类名.方法名

    边属性：
      - weight: 调用次数
      - total_duration_ms: 累计耗时
    """
    all_nodes = flatten(roots)
    raw_edges = extract_edges(all_nodes)

    # 节点统计
    node_calls: dict[str, int] = defaultdict(int)
    node_duration: dict[str, float] = defaultdict(float)
    node_short: dict[str, str] = {}

    for node in all_nodes:
        fn = node.full_name
        node_calls[fn] += 1
        node_duration[fn] += node.duration_ms
        node_short[fn] = node.short_name

    # 边统计
    edge_weight: dict[tuple[str, str], int] = defaultdict(int)
    edge_duration: dict[tuple[str, str], float] = defaultdict(float)

    for caller, callee, dur in raw_edges:
        edge_weight[(caller, callee)] += 1
        edge_duration[(caller, callee)] += dur

    # 过滤低频边
    G = nx.DiGraph()

    for (caller, callee), weight in edge_weight.items():
        if weight < min_calls:
            continue
        if exclude_patterns and _matches_any(caller, exclude_patterns):
            continue
        if exclude_patterns and _matches_any(callee, exclude_patterns):
            continue

        # 确保节点存在
        for fn in (caller, callee):
            if fn not in G:
                G.add_node(
                    fn,
                    call_count=node_calls[fn],
                    total_duration_ms=node_duration[fn],
                    avg_duration_ms=node_duration[fn] / max(node_calls[fn], 1),
                    short_name=node_short.get(fn, fn.split(".")[-1]),
                )

        G.add_edge(
            caller,
            callee,
            weight=weight,
            total_duration_ms=edge_duration[(caller, callee)],
        )

    return G


def _matches_any(name: str, patterns: list[str]) -> bool:
    for p in patterns:
        if p.endswith("*"):
            if name.startswith(p[:-1]):
                return True
        elif p in name:
            return True
    return False


def top_nodes(G: nx.DiGraph, n: int = 20, by: str = "call_count") -> list[tuple[str, dict]]:
    """返回按指定属性排序的前 N 个节点。"""
    nodes = [(node, data) for node, data in G.nodes(data=True)]
    nodes.sort(key=lambda x: x[1].get(by, 0), reverse=True)
    return nodes[:n]


def subgraph_around(G: nx.DiGraph, center: str, radius: int = 2) -> nx.DiGraph:
    """提取以 center 节点为中心、半径为 radius 的子图。"""
    nodes = {center}
    frontier = {center}
    for _ in range(radius):
        next_frontier: set[str] = set()
        for n in frontier:
            next_frontier |= set(G.predecessors(n))
            next_frontier |= set(G.successors(n))
        nodes |= next_frontier
        frontier = next_frontier - nodes
    return G.subgraph(nodes).copy()


def stats(G: nx.DiGraph) -> dict:
    """返回图的统计摘要。"""
    if G.number_of_nodes() == 0:
        return {"nodes": 0, "edges": 0}
    return {
        "nodes": G.number_of_nodes(),
        "edges": G.number_of_edges(),
        "avg_degree": sum(d for _, d in G.degree()) / G.number_of_nodes(),
        "weakly_connected_components": nx.number_weakly_connected_components(G),
        "top_callers": [
            n for n, _ in sorted(G.out_degree(), key=lambda x: x[1], reverse=True)[:5]
        ],
        "top_callees": [
            n for n, _ in sorted(G.in_degree(), key=lambda x: x[1], reverse=True)[:5]
        ],
    }
