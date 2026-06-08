"""Hook 目标配置 — 指定要拦截的包名、类前缀和方法过滤器。"""

from dataclasses import dataclass, field
from typing import Optional

PACKAGE_NAME = "me.ash.reader"

# 要 hook 的类名前缀列表（支持通配，交给 JS 端匹配）
DEFAULT_CLASS_PATTERNS = [
    "me.ash.reader.domain.service.*",
    "me.ash.reader.domain.data.*",
    "me.ash.reader.ui.page.home.feeds.FeedsViewModel",
    "me.ash.reader.ui.page.home.flow.*ViewModel",
    "me.ash.reader.ui.page.adaptive.*ViewModel",
]

# 方法黑名单：跳过噪声大的方法（Compose recomposition、toString 等）
DEFAULT_METHOD_EXCLUDES = [
    "toString",
    "hashCode",
    "equals",
    "copy",
    "component",
    "<init>",
    "<clinit>",
    "access$",
]


@dataclass
class HookConfig:
    package: str = PACKAGE_NAME
    class_patterns: list[str] = field(default_factory=lambda: list(DEFAULT_CLASS_PATTERNS))
    method_excludes: list[str] = field(default_factory=lambda: list(DEFAULT_METHOD_EXCLUDES))
    max_depth: int = 20          # 调用栈最大深度，超出截断
    capture_args: bool = False   # 是否捕获方法参数（开启后日志量大增）
    capture_retval: bool = False # 是否捕获返回值
    timeout_sec: int = 60        # 采集超时（秒），0 表示手动停止
    output_dir: str = "callgraph_out"
    device_serial: Optional[str] = None  # None 表示使用第一个设备
