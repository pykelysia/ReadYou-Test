"""
ReadYou — Monkey 压力测试

使用 adb shell monkey 向应用注入随机 UI 事件，检测 ANR 与崩溃。

运行方式：
    python monkey_test.py                  # 默认 5000 事件
    python monkey_test.py --events 10000   # 自定义事件数

前置条件：
    adb 已安装并在 PATH 中，设备/模拟器已连接。
"""

import subprocess
import sys
import argparse
import re

PACKAGE_NAME = "me.ash.reader"
DEFAULT_EVENTS = 5000
THROTTLE_MS = 300  # 每次事件间隔，避免触发率过高


def run_monkey(event_count: int) -> dict:
    cmd = [
        "adb", "shell", "monkey",
        "-p", PACKAGE_NAME,
        "--throttle", str(THROTTLE_MS),
        "-v",
        str(event_count),
    ]

    print(f"执行命令: {' '.join(cmd)}")
    print("-" * 50)

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=600,
        )
    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "error": "超时（600s）",
            "anr": False,
            "crash": False,
            "output": "",
        }
    except FileNotFoundError:
        return {
            "success": False,
            "error": "adb 未找到，请确认已安装并在 PATH 中",
            "anr": False,
            "crash": False,
            "output": "",
        }

    output = result.stdout + result.stderr

    has_anr = bool(re.search(r"ANR|NOT RESPONDING", output, re.IGNORECASE))
    has_crash = bool(re.search(r"CRASH|Exception|Fatal", output))
    completed = "Events injected" in output

    return {
        "success": result.returncode == 0 and not has_anr and not has_crash,
        "returncode": result.returncode,
        "anr": has_anr,
        "crash": has_crash,
        "completed": completed,
        "output": output,
        "error": None,
    }


def print_report(res: dict, event_count: int):
    print("\n===== Monkey 压力测试报告 =====")
    print(f"包名        : {PACKAGE_NAME}")
    print(f"事件数      : {event_count}")
    print(f"事件间隔    : {THROTTLE_MS} ms")
    print("-" * 35)

    if res.get("error"):
        print(f"错误        : {res['error']}")
        return

    print(f"返回码      : {res.get('returncode', 'N/A')}")
    print(f"ANR         : {'❌ 检测到' if res['anr'] else '✓ 无'}")
    print(f"崩溃        : {'❌ 检测到' if res['crash'] else '✓ 无'}")
    print(f"事件注入完成: {'✓ 是' if res.get('completed') else '✗ 否'}")
    print(f"总体结果    : {'✓ 通过' if res['success'] else '✗ 失败'}")
    print("=" * 35)


def main():
    parser = argparse.ArgumentParser(description="ReadYou Monkey 压力测试")
    parser.add_argument("--events", type=int, default=DEFAULT_EVENTS, help="随机事件总数")
    args = parser.parse_args()

    res = run_monkey(args.events)
    print_report(res, args.events)

    sys.exit(0 if res["success"] else 1)


if __name__ == "__main__":
    main()
