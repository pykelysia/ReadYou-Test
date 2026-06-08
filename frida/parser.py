"""解析器：将 CallEvent 事件流重建为调用树节点列表。"""

from dataclasses import dataclass, field
from typing import Optional

from .collector import CallEvent


@dataclass
class CallNode:
    cls: str
    method: str
    tid: int
    depth: int
    ts_enter: int
    ts_exit: int = 0
    duration_ms: float = 0.0
    args: list[str] = field(default_factory=list)
    retval: Optional[str] = None
    children: list["CallNode"] = field(default_factory=list)
    parent: Optional["CallNode"] = field(default=None, repr=False, compare=False)

    @property
    def full_name(self) -> str:
        return f"{self.cls}.{self.method}"

    @property
    def short_name(self) -> str:
        short_cls = self.cls.split(".")[-1]
        return f"{short_cls}.{self.method}"


def parse_events(events: list[CallEvent]) -> list[CallNode]:
    """
    将扁平事件流按线程重建为调用树，返回所有根节点列表。

    策略：
    - 按线程 ID 维护独立的调用栈
    - 遇到 'call' 事件：压栈，建立 parent-child 关系
    - 遇到 'ret' 事件：弹栈，填写 ts_exit/duration
    - 采集结束时仍在栈中的节点视为未完成，ts_exit=0
    """
    # tid -> [CallNode, ...]  当前活跃调用栈
    stacks: dict[int, list[CallNode]] = {}
    roots: list[CallNode] = []

    for ev in events:
        tid = ev.tid
        if tid not in stacks:
            stacks[tid] = []
        stack = stacks[tid]

        if ev.kind == "call":
            parent = stack[-1] if stack else None
            node = CallNode(
                cls=ev.cls,
                method=ev.method,
                tid=tid,
                depth=ev.depth,
                ts_enter=ev.ts,
                args=ev.args,
                parent=parent,
            )
            if parent is not None:
                parent.children.append(node)
            else:
                roots.append(node)
            stack.append(node)

        elif ev.kind == "ret":
            # 找到匹配的栈帧（防御性：匹配最近的同名调用）
            matched_idx = None
            for i in range(len(stack) - 1, -1, -1):
                if stack[i].cls == ev.cls and stack[i].method == ev.method:
                    matched_idx = i
                    break
            if matched_idx is not None:
                node = stack.pop(matched_idx)
                node.ts_exit = ev.ts
                node.duration_ms = (ev.ts - node.ts_enter)
                node.retval = ev.retval

    return roots


def flatten(roots: list[CallNode]) -> list[CallNode]:
    """将调用树展平为 DFS 序节点列表（含所有子节点）。"""
    result: list[CallNode] = []
    def _dfs(node: CallNode):
        result.append(node)
        for child in node.children:
            _dfs(child)
    for root in roots:
        _dfs(root)
    return result


def extract_edges(nodes: list[CallNode]) -> list[tuple[str, str, float]]:
    """
    从节点列表提取调用边 (caller, callee, duration_ms)。
    返回格式：[(caller_full_name, callee_full_name, duration_ms), ...]
    """
    edges = []
    for node in nodes:
        for child in node.children:
            edges.append((node.full_name, child.full_name, child.duration_ms))
    return edges
