#!/usr/bin/env python3
"""生成 PTCGP.yaml：Pokémon TCG Pocket 对战服务器（Google Cloud us-central1）直连 IP 列表。

数据源：https://www.gstatic.com/ipranges/cloud.json
- 新版结构按 scope 字段过滤（旧版曾用 region）
- 输出 Clash ipcidr behavior 的 payload 格式，供 mihomo rule-provider 拉取
"""
import json
import sys
import urllib.request

URL = "https://www.gstatic.com/ipranges/cloud.json"
OUT = "Clash/Ruleset/PTCGP.yaml"
REGION = "us-central1"


def main():
    with urllib.request.urlopen(URL, timeout=30) as r:
        data = json.load(r)
    prefixes = sorted(
        p["ipv4Prefix"]
        for p in data["prefixes"]
        if p.get("scope") == REGION and "ipv4Prefix" in p
    )
    if not prefixes:
        print("ERROR: no us-central1 prefixes found, keep old file", file=sys.stderr)
        sys.exit(1)
    lines = [
        "# PTCGP 对战服务器（Google Cloud us-central1 裸 IP，无域名/SNI）：直连，避免命中 MATCH -> Final 走代理",
        "# 由 GitHub Actions (scripts/generate_ptcgp.py) 自动生成，勿手改",
        f"# 数据源 cloud.json syncToken={data.get('syncToken')} creationTime={data.get('creationTime')}",
        "payload:",
    ]
    lines += [f"  - {p}" for p in prefixes]
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"PTCGP.yaml written: {len(prefixes)} prefixes")


if __name__ == "__main__":
    main()
