#!/usr/bin/env python3
"""Androguard analysis script for F-Droid APK."""

import sys, os

# Suppress androguard's loguru output
os.environ["LOGURU_LEVEL"] = "ERROR"

from androguard.misc import AnalyzeAPK

APK_PATH = "D:/F-Droid.apk"

sys.stdout.write("Loading APK...\n")
sys.stdout.flush()

try:
    a, d, dx = AnalyzeAPK(APK_PATH)
except Exception as e:
    print(f"ERROR: {e}")
    sys.exit(1)

out = []
out.append("=" * 60)
out.append("1. BASIC INFO")
out.append("=" * 60)
out.append(f"  Package:       {a.get_package()}")
out.append(f"  Version Name:  {a.get_androidversion_name()}")
out.append(f"  Version Code:  {a.get_androidversion_code()}")
out.append(f"  minSdkVersion: {a.get_min_sdk_version()}")
out.append(f"  targetSdk:     {a.get_target_sdk_version()}")

out.append("")
out.append("=" * 60)
out.append("2. DEX ANALYSIS")
out.append("=" * 60)
for i, dex in enumerate(d):
    out.append(f"  DEX {i}: {len(dex.get_classes())} classes")

out.append("")
out.append("=" * 60)
out.append("3. PERMISSIONS")
out.append("=" * 60)
for p in a.get_permissions():
    out.append(f"  - {p}")

out.append("")
out.append("=" * 60)
out.append("4. COMPONENTS")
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
out.append("5. STRINGS (first 20)")
out.append("=" * 60)
strings = list(dx.get_strings())
for s in strings[:20]:
    s_str = str(s)
    if len(s_str) > 80:
        s_str = s_str[:77] + "..."
    out.append(f"  - {s_str}")
out.append(f"  ... ({len(strings)} total strings)")

out.append("")
out.append("=" * 60)
out.append("6. CLASS SAMPLE (first 30 from DEX 0)")
out.append("=" * 60)
for cls in d[0].get_classes()[:30]:
    out.append(f"  {cls.get_name()}")

out.append("")
out.append("=" * 60)
out.append("7. METHOD ANALYSIS")
out.append("=" * 60)
methods = list(dx.get_methods())
out.append(f"  Total methods: {len(methods)}")
fdroid_methods = [m for m in methods if "fdroid" in m.class_name.lower()]
out.append(f"  Methods in org.fdroid.*: {len(fdroid_methods)}")
for meth in fdroid_methods[:12]:
    out.append(f"  {meth.class_name} -> {meth.name}{meth.descriptor}")

out.append("")
out.append("=" * 60)
out.append("8. CERTIFICATE INFO")
out.append("=" * 60)
for cert in a.get_certificates():
    out.append(f"  Issuer:   {cert.issuer}")
    out.append(f"  Subject:  {cert.subject}")
    out.append(f"  Serial:   {hex(cert.serial_number)}")
    out.append(f"  Hash alg: {cert.signature_hash_algorithm}")
    out.append(f"  Not before: {cert.not_valid_before}")
    out.append(f"  Not after:  {cert.not_valid_after}")

out.append("")
out.append("=" * 60)
out.append("DONE")
out.append("=" * 60)

print("\n".join(out))
