#!/usr/bin/env python3
"""
ReadYou APK 静态分析脚本

使用 Androguard 对 ReadYou 的 app.apks 进行权限与组件分析。

前置条件：
    pip install androguard
    将 app.apks 放置在与本脚本同级目录，或通过 --apk 参数指定路径。

用法：
    python androguard_analysis_readyou.py
    python androguard_analysis_readyou.py --apk /path/to/app.apks
"""

import sys
import os
import argparse
import zipfile
import tempfile

os.environ["LOGURU_LEVEL"] = "ERROR"


def find_base_apk(apks_path: str) -> str:
    """从 .apks（zip）中提取 base.apk 到临时目录。"""
    with zipfile.ZipFile(apks_path, "r") as z:
        names = z.namelist()
        base = next((n for n in names if n == "base.apk"), None)
        if base is None:
            base = next((n for n in names if n.endswith(".apk")), None)
        if base is None:
            raise FileNotFoundError(f"未在 {apks_path} 中找到 .apk 文件")
        tmp_dir = tempfile.mkdtemp()
        z.extract(base, tmp_dir)
        return os.path.join(tmp_dir, base)


def analyze(apk_path: str):
    try:
        from androguard.misc import AnalyzeAPK
    except ImportError:
        print("ERROR: androguard 未安装，请执行 pip install androguard")
        sys.exit(1)

    # .apks 是 zip，需要先提取 base.apk
    if apk_path.endswith(".apks"):
        print(f"检测到 .apks 文件，提取 base.apk 中...")
        apk_path = find_base_apk(apk_path)

    print(f"加载 APK: {apk_path}")
    print("-" * 60)

    try:
        a, d, dx = AnalyzeAPK(apk_path)
    except Exception as e:
        print(f"ERROR: {e}")
        sys.exit(1)

    out = []

    out.append("=" * 60)
    out.append("1. 基本信息")
    out.append("=" * 60)
    out.append(f"  包名          : {a.get_package()}")
    out.append(f"  版本名称      : {a.get_androidversion_name()}")
    out.append(f"  版本代码      : {a.get_androidversion_code()}")
    out.append(f"  minSdkVersion : {a.get_min_sdk_version()}")
    out.append(f"  targetSdk     : {a.get_target_sdk_version()}")

    out.append("")
    out.append("=" * 60)
    out.append("2. 权限声明")
    out.append("=" * 60)
    perms = a.get_permissions()
    if perms:
        for p in perms:
            short = p.replace("android.permission.", "")
            out.append(f"  - {short}")
    else:
        out.append("  （无声明权限）")

    out.append("")
    out.append("=" * 60)
    out.append("3. 组件清单")
    out.append("=" * 60)
    out.append("  Activities:")
    for c in a.get_activities():
        out.append(f"    - {c}")
    out.append("  Services:")
    for c in a.get_services():
        out.append(f"    - {c}")
    out.append("  Receivers:")
    for c in a.get_receivers():
        out.append(f"    - {c}")
    out.append("  Providers:")
    for c in a.get_providers():
        out.append(f"    - {c}")

    out.append("")
    out.append("=" * 60)
    out.append("4. DEX 分析")
    out.append("=" * 60)
    for i, dex in enumerate(d):
        out.append(f"  DEX {i}: {len(dex.get_classes())} 个类")

    out.append("")
    out.append("=" * 60)
    out.append("5. 证书信息")
    out.append("=" * 60)
    for cert in a.get_certificates():
        out.append(f"  Issuer    : {cert.issuer}")
        out.append(f"  Subject   : {cert.subject}")
        out.append(f"  Serial    : {hex(cert.serial_number)}")
        out.append(f"  Hash alg  : {cert.signature_hash_algorithm}")
        out.append(f"  Valid from: {cert.not_valid_before}")
        out.append(f"  Valid to  : {cert.not_valid_after}")

    out.append("")
    out.append("=" * 60)
    out.append("6. 风险识别")
    out.append("=" * 60)
    HIGH_RISK = {
        "READ_CONTACTS", "WRITE_CONTACTS",
        "ACCESS_FINE_LOCATION", "ACCESS_COARSE_LOCATION",
        "RECORD_AUDIO", "CAMERA",
        "READ_SMS", "SEND_SMS",
        "PROCESS_OUTGOING_CALLS", "READ_CALL_LOG",
    }
    MED_RISK = {
        "WRITE_EXTERNAL_STORAGE", "READ_EXTERNAL_STORAGE",
        "GET_ACCOUNTS", "USE_BIOMETRIC",
    }
    found_high = [p for p in perms if p.replace("android.permission.", "") in HIGH_RISK]
    found_med  = [p for p in perms if p.replace("android.permission.", "") in MED_RISK]

    if found_high:
        out.append("  [高风险]")
        for p in found_high:
            out.append(f"    ⚠ {p}")
    else:
        out.append("  高风险权限 : 无")

    if found_med:
        out.append("  [中风险]")
        for p in found_med:
            out.append(f"    △ {p}")
    else:
        out.append("  中风险权限 : 无")

    out.append("")
    out.append("=" * 60)
    out.append("分析完成")
    out.append("=" * 60)

    print("\n".join(out))


def main():
    parser = argparse.ArgumentParser(description="ReadYou APK 静态分析")
    default_apk = os.path.join(
        os.path.dirname(__file__), "..", "..", "ReadYou", "app.apks"
    )
    parser.add_argument(
        "--apk",
        default=default_apk,
        help="APK 或 .apks 文件路径（默认指向 ../ReadYou/app.apks）",
    )
    args = parser.parse_args()
    analyze(os.path.abspath(args.apk))


if __name__ == "__main__":
    main()
