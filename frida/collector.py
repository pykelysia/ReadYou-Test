"""采集器：attach 到目标进程，注入 hook.js，实时收集调用事件。"""

import json
import os
import signal
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import frida

from .config import HookConfig


@dataclass
class CallEvent:
    kind: str        # 'call' | 'ret'
    tid: int
    depth: int
    cls: str
    method: str
    ts: int
    args: list[str] = field(default_factory=list)
    retval: Optional[str] = None


class Collector:
    def __init__(self, cfg: HookConfig):
        self.cfg = cfg
        self._events: list[CallEvent] = []
        self._lock = threading.Lock()
        self._ready = threading.Event()
        self._stop = threading.Event()
        self._hooked_count = 0
        self._session: Optional[frida.core.Session] = None
        self._script: Optional[frida.core.Script] = None

    # ------------------------------------------------------------------
    def _get_device(self) -> frida.core.Device:
        mgr = frida.get_device_manager()
        if self.cfg.device_serial:
            return mgr.get_device(self.cfg.device_serial, timeout=10)
        # 优先 USB/模拟器设备，跳过本地 host
        for dev in mgr.enumerate_devices():
            if dev.type in ("usb", "remote"):
                return dev
        return frida.get_usb_device(timeout=10)

    def _load_hook_js(self) -> str:
        js_path = Path(__file__).parent / "hook.js"
        return js_path.read_text(encoding="utf-8")

    def _on_message(self, message: dict, _data):
        if message.get("type") != "send":
            return
        payload = message.get("payload", {})
        kind = payload.get("type")

        if kind == "ready":
            self._hooked_count = payload.get("hookedCount", 0)
            self._ready.set()
            return

        if kind == "error":
            print(f"[hook error] {payload.get('message', '')}")
            return

        if kind not in ("call", "ret"):
            return

        event = CallEvent(
            kind=kind,
            tid=payload["tid"],
            depth=payload["depth"],
            cls=payload["cls"],
            method=payload["method"],
            ts=payload["ts"],
            args=payload.get("args", []),
            retval=payload.get("retval"),
        )
        with self._lock:
            self._events.append(event)

    # ------------------------------------------------------------------
    def _am_start(self, serial: str | None):
        """通过 adb am start 启动目标应用，再等进程出现。"""
        import subprocess
        cmd = ["adb"]
        if serial:
            cmd += ["-s", serial]
        cmd += ["shell", "am", "start", "-n",
                f"{self.cfg.package}/.infrastructure.android.MainActivity"]
        env = dict(os.environ, MSYS_NO_PATHCONV="1")
        subprocess.run(cmd, capture_output=True, env=env)

    def _wait_for_process(self, device: frida.core.Device, timeout: int = 15) -> int:
        """轮询直到目标进程出现，返回 PID。"""
        deadline = time.time() + timeout
        while time.time() < deadline:
            try:
                return device.get_process(self.cfg.package).pid
            except frida.ProcessNotFoundError:
                time.sleep(0.5)
        raise TimeoutError(f"等待进程 {self.cfg.package} 超时 ({timeout}s)")

    def start(self) -> int:
        """attach 并注入 hook，返回 hooked 方法数量。"""
        device = self._get_device()

        # 先尝试 attach 已运行进程；不存在则 am start 后等待
        try:
            pid = device.get_process(self.cfg.package).pid
        except frida.ProcessNotFoundError:
            print(f"[+] 进程未找到，使用 am start 启动 {self.cfg.package}")
            self._am_start(self.cfg.device_serial)
            pid = self._wait_for_process(device)

        print(f"[+] attach PID {pid}")
        self._session = device.attach(pid)

        self._script = self._session.create_script(self._load_hook_js())
        self._script.on("message", self._on_message)
        self._script.load()

        # 将配置传给 JS 端
        cfg_dict = {
            "class_patterns": self.cfg.class_patterns,
            "method_excludes": self.cfg.method_excludes,
            "max_depth": self.cfg.max_depth,
            "capture_args": self.cfg.capture_args,
            "capture_retval": self.cfg.capture_retval,
        }
        self._script.exports.init(cfg_dict)

        # 等待 JS 端枚举完所有类
        if not self._ready.wait(timeout=30):
            raise TimeoutError("hook.js 初始化超时，可能应用未完全启动或类尚未加载")

        return self._hooked_count

    def collect(self, duration_sec: int = 0) -> list[CallEvent]:
        """
        采集事件。
        duration_sec > 0：采集指定秒数后自动停止。
        duration_sec == 0：阻塞直到收到 SIGINT（Ctrl-C）。
        """
        if duration_sec > 0:
            time.sleep(duration_sec)
        else:
            print("按 Ctrl-C 停止采集…")
            try:
                signal.pause()
            except (AttributeError, KeyboardInterrupt):
                # Windows 没有 signal.pause
                try:
                    while True:
                        time.sleep(0.5)
                except KeyboardInterrupt:
                    pass

        return self.stop()

    def stop(self) -> list[CallEvent]:
        if self._script:
            try:
                self._script.unload()
            except Exception:
                pass
        if self._session:
            try:
                self._session.detach()
            except Exception:
                pass
        with self._lock:
            return list(self._events)

    # ------------------------------------------------------------------
    def save_raw(self, events: list[CallEvent], out_dir: str) -> Path:
        """将原始事件列表保存为 JSONL 文件。"""
        os.makedirs(out_dir, exist_ok=True)
        out_path = Path(out_dir) / "raw_events.jsonl"
        with out_path.open("w", encoding="utf-8") as f:
            for e in events:
                f.write(json.dumps(e.__dict__) + "\n")
        return out_path

    @staticmethod
    def load_raw(path: str) -> list[CallEvent]:
        """从 JSONL 文件恢复事件列表（离线分析用）。"""
        events = []
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    d = json.loads(line)
                    events.append(CallEvent(**d))
        return events
