#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""离线单元自测: 统一住宅订阅合并 + 三格式一致性 + 客户端类型分组。

不依赖网络与 sing-box 内核, 可在本地或 CI 快速运行:
    python scripts/test_residential_merge.py
"""
import os
import sys
import json
import base64
import shutil
import tempfile
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import main_v2 as mv
import yaml

FAIL = []


def check(cond, msg):
    if cond:
        print(f"  [OK] {msg}")
    else:
        print(f"  [FAIL] {msg}")
        FAIL.append(msg)


def make_node(net_type, proto, cc, ip, idx, confidence):
    ob = {
        "type": proto,
        "server": ip,
        "server_port": 443 + idx,
        "uuid": "b831381d-6324-4d53-ad4f-8cda48b30811",
    }
    if proto == "shadowsocks":
        ob = {"type": "shadowsocks", "server": ip,
              "server_port": 443 + idx, "method": "aes-256-gcm",
              "password": "test-password"}
    elif proto == "trojan":
        ob = {"type": "trojan", "server": ip,
              "server_port": 443 + idx, "password": "test-password"}
    return {
        "raw": f"{proto}://test@{ip}:{443 + idx}#Node{idx}",
        "server": ip,
        "port": 443 + idx,
        "proto": proto,
        "outbound": ob,
        "country": cc,
        "net_type": net_type,
        "confidence": confidence,
        "exit_ip": ip,
        "asn": 12345,
        "org": "Test ISP",
        "isp": "Test ISP",
        "latency_ms": 100 + idx,
        "speed_bps": 5_000_000,
        "mitm_risk": False,
        "is_stalled": False,
        "fraud_score": 5,
    }


def main():
    tmp = tempfile.mkdtemp(prefix="res_merge_test_")
    old = (mv.OUTPUT_DIR, mv.COUNTRY_DIR, mv.RESIDENTIAL_COUNTRY_DIR, mv.BASEDIR)
    try:
        mv.OUTPUT_DIR = os.path.join(tmp, "output")
        mv.COUNTRY_DIR = os.path.join(mv.OUTPUT_DIR, "by-country")
        mv.RESIDENTIAL_COUNTRY_DIR = os.path.join(mv.OUTPUT_DIR, "residential-by-country")
        mv.BASEDIR = tmp
        os.makedirs(mv.OUTPUT_DIR, exist_ok=True)
        os.environ["GITHUB_REPOSITORY"] = "marvin2019/residential-sub"

        print("=== 1) 构造三类住宅节点 + 机房节点, 验证合并与分组 ===")
        residential = [
            make_node("residential", "vless", "US", "16.8.9.3", 1, 82),
            make_node("mobile", "trojan", "JP", "153.203.73.29", 2, 85),
            make_node(mv.RESIDENTIAL_SOFT, "shadowsocks", "SG", "142.249.63.51", 3, 55),
            make_node("residential", "vmess", "GB", "87.82.63.102", 4, 70),
        ]
        # 模拟 classify_and_export 的排序规则
        residential.sort(key=lambda x: (mv.RES_TIER_ORDER.get(x["net_type"], 9),
                                        x["latency_ms"]))
        normal = [make_node("datacenter", "vless", "DE", "1.2.3.4", 5, 90)]
        unique = residential + normal

        total, res = mv.export_all(unique, residential, normal)
        check(total == 5 and res == 4, f"导出数量正确: 全量 {total}, 统一住宅 {res}")

        p_txt = os.path.join(mv.OUTPUT_DIR, "residential.txt")
        p_clash = os.path.join(mv.OUTPUT_DIR, "residential-clash.yaml")
        p_sb = os.path.join(mv.OUTPUT_DIR, "residential-singbox.json")
        p_sum = os.path.join(mv.OUTPUT_DIR, "residential-summary.json")
        for p in (p_txt, p_clash, p_sb, p_sum):
            check(os.path.exists(p), f"文件已生成: {os.path.basename(p)}")
        for fn in ("residential.txt", "residential-clash.yaml",
                   "residential-singbox.json", "residential-summary.json"):
            root_p = os.path.join(mv.BASEDIR, fn)
            check(os.path.exists(root_p) and
                  open(root_p, encoding="utf-8").read() ==
                  open(os.path.join(mv.OUTPUT_DIR, fn), encoding="utf-8").read(),
                  f"根路径短订阅与 output 一致: {fn}")

        links = [x for x in base64.b64decode(open(p_txt, encoding="utf-8").read()).decode().splitlines() if x.strip()]
        def link_name(uri):
            if uri.startswith("vmess://"):
                return json.loads(base64.b64decode(uri[8:]).decode())["ps"]
            return urllib.parse.unquote(uri.split("#", 1)[1]) if "#" in uri else uri
        names = [link_name(x) for x in links]
        clash = yaml.safe_load(open(p_clash, encoding="utf-8"))
        clash_names = [p["name"] for p in clash["proxies"]]
        sb = json.load(open(p_sb, encoding="utf-8"))
        sb_tags = [o["tag"] for o in sb["outbounds"] if o.get("type") in
                   ("vless", "vmess", "trojan", "shadowsocks", "hysteria2", "tuic", "anytls", "ssh")]
        check(len(links) == 4, f"Base64 住宅订阅节点数 = 4 (实际 {len(links)})")
        check(clash_names == names, "Clash 与 Base64 节点顺序/名称完全一致")
        check(sb_tags == names, "sing-box 与 Base64 节点顺序/名称完全一致")
        check(all(" - " + mv.NODE_SUFFIX in n for n in names), "节点名使用可配置后缀")

        def tier_of(name):
            if "(移动家宽)" in name:
                return "📱 移动家宽"
            if "(疑似家宽)" in name:
                return "🔍 疑似家宽"
            if "(家宽)" in name:
                return "🏠 严格家宽"
            return "?"

        tiers = [tier_of(n) for n in names]
        check(tiers == ["🏠 严格家宽", "🏠 严格家宽", "📱 移动家宽", "🔍 疑似家宽"],
              f"节点名标注住宅类型且按可信档位排序 ({tiers})")
        expected_groups = {t: [n for n, x in zip(names, tiers) if x == t]
                           for t in ("🏠 严格家宽", "📱 移动家宽", "🔍 疑似家宽")}
        groups = {g["name"]: g.get("proxies", []) for g in clash["proxy-groups"]}
        check(all(groups.get(t) == ns for t, ns in expected_groups.items()),
              "Clash 按住宅类型分组正确")
        check("🏠 严格家宽" in groups["PROXIES"] and "auto" in
              [o["tag"] for o in sb["outbounds"]], "总入口包含类型分组与自动测速")
        sg = {o["tag"]: o.get("outbounds", []) for o in sb["outbounds"]}
        check(all(sg.get(t) == ns for t, ns in expected_groups.items()),
              "sing-box 住宅类型分组正确")
        rules = clash["rules"]
        check(len(rules) > 1000 and rules[-1] == "MATCH,PROXIES",
              f"Clash 订阅末尾内嵌 ACL4SSR 去广告规则 ({len(rules)-1} 条)")
        unban = next((i for i, r in enumerate(rules)
                      if r.startswith("DOMAIN-SUFFIX,ol.epicgames.com,PROXIES")), -1)
        ad = next((i for i, r in enumerate(rules)
                   if r.startswith("DOMAIN-KEYWORD,admarvel,REJECT")), -1)
        check(unban >= 0 and ad > unban, "去广告白名单优先于广告拦截规则")
        check(clash.get("dns", {}).get("enhanced-mode") == "fake-ip" and
              clash.get("ipv6") is False and "mixed-port" in clash and
              "223.5.5.5" in clash["dns"].get("nameserver", []),
              "Clash 配置适配 iOS Stash (Fake-IP/国内DNS/关闭IPv6)")
        check("gstatic" not in clash["proxy-groups"][1]["url"],
              "健康检查 URL 改为国内 DNS 不污染的端点")

        summary = json.load(open(p_sum, encoding="utf-8"))
        check(summary["total"] == 4 and summary["all_nodes_total"] == 5, "摘要总数正确")
        check(summary["by_type"].get("residential") == 2 and
              summary["by_type"].get("mobile") == 1 and
              summary["by_type"].get(mv.RESIDENTIAL_SOFT) == 1, "摘要按住宅类型统计正确")
        check(summary["by_protocol"].get("vless") == 1 and
              summary["by_protocol"].get("shadowsocks") == 1, "摘要按协议统计正确")
        check(summary["subscription"]["v2ray_base64"].endswith("/residential.txt"),
              "摘要订阅地址正确")

        print("=== 2) 验证 README 突出统一住宅订阅与每日定时 ===")
        mv.update_readme(total, res)
        readme = open(os.path.join(tmp, "README.md"), encoding="utf-8").read()
        check("统一住宅订阅地址" in readme and "residential-clash.yaml" in readme,
              "README 包含统一住宅订阅入口")
        check("北京时间 08:13" in readme and "daily-update.yml" in readme,
              "README 说明每日定时更新")
        check("xiaohe" not in readme and "cheshi888/freesub-v2" in readme,
              "README 去除上游署名并保留致谢")
        check("ACL4SSR" in readme and "CLASH_ADBLOCK" in readme,
              "README 说明 Clash 内置去广告规则与开关")
        check("精选通用订阅" in readme and "TOP_NODES" in readme and "AI 解锁" in readme,
              "README 说明 TopN 精选与 AI 解锁评分")

        print("=== 3) 验证住宅 0 命中时保留上一版订阅 ===")
        before = open(p_txt, encoding="utf-8").read()
        mv.export_all(normal, [], normal)
        check(open(p_txt, encoding="utf-8").read() == before, "0 命中不清空上一版住宅订阅")

        print("=== 4) 倍率解析与 ipapi.is 正面 ISP 确认 ===")
        rate_cases = [
            ("vless://a@1.2.3.4:443#%E5%80%8D%E7%8E%87%3A3.5", 3.5),
            ("vless://a@1.2.3.4:443#HK%20%7C%202.5x%20%7C%20Test", 2.5),
            ("vless://a@1.2.3.4:443#rate%3D1.5", 1.5),
            ("trojan://p@1.2.3.4:443#Normal-Node", None),
        ]
        check(all(mv.extract_node_rate(u) == exp for u, exp in rate_cases),
              "倍率声明解析正确 (倍率:3.5 / 2.5x / rate=1.5 / 无声明)")
        node = {"net_type": mv.RESIDENTIAL_SOFT,
                "_audit_ipapi": {"hosting": False, "proxy": False, "mobile": False,
                                 "isp": "Chunghwa Telecom", "org": "Chunghwa Telecom Co."}}
        check(mv._isp_type_confirm(node, {"company_type": "isp", "asn_type": "isp"}),
              "company.type/asn.type 均为 isp 时直接确认")
        check(mv._isp_type_confirm(node, {"company": "Chunghwa Telecom Co., Ltd.",
                                          "asn": "AS3462 Chunghwa Telecom"}),
              "免费版双源民用运营商名称交叉确认")
        check(not mv._isp_type_confirm(node, {"company": "TakeHost OU", "asn": "AS204785"}),
              "ipapi.is 机房名称一票否决")
        check(not mv._isp_type_confirm(node, {"company_type": "hosting", "asn_type": "hosting"}),
              "hosting 类型一票否决")

        print("=== 5) 综合评分与 TopN 精选 ===")
        base = {"net_type": "datacenter", "latency_ms": 1200, "speed_bps": 300 * 1024,
                "confidence": 50, "fraud_score": 60, "ai_score": 0}
        good = dict(base, net_type="residential", latency_ms=180,
                    speed_bps=3 * 1024 * 1024, confidence=90, fraud_score=5, ai_score=3)
        check(mv.node_quality_score(good) > mv.node_quality_score(base) + 40,
              "AI解锁+高速+低延迟+家宽+低风险 综合分显著高于普通节点")
        check(mv.node_quality_score(dict(base, ai_score=2)) > mv.node_quality_score(base) + 10,
              "AI 解锁带来明确加分")
        check(mv.node_quality_score(dict(base, fraud_score=95)) <
              mv.node_quality_score(dict(base, fraud_score=5)), "低风险节点得分更高")

        pool = [dict(base, raw="r1", server="1.1.1.1", port=443, exit_ip="9.9.9.1"),
                dict(base, raw="r2", server="1.1.1.2", port=443, exit_ip="9.9.9.1"),
                dict(base, raw="r3", server="2.2.2.2", port=443, exit_ip="9.9.9.2"),
                dict(good, raw="r4", server="3.3.3.3", port=443, exit_ip="9.9.9.3"),
                dict(base, raw="r5", server="4.4.4.4", port=443, exit_ip="9.9.9.4")]
        res_only = [pool[3]]
        top, top_res, top_non = mv.select_top_nodes(pool, res_only, pool[:3] + pool[4:], limit=3)
        check(len(top) == 3 and top_res == [pool[3]], "TopN 截断且住宅节点优先保留")
        check(len({n["exit_ip"] for n in top}) == 3, "同出口 IP 去重")
        check(top[0] is pool[3], "综合分最高的住宅节点排第一")
        check(all(x in top for x in top_res + top_non), "精选池与住宅/普通分区一致")
        check(len(mv.select_top_nodes(pool, res_only, pool, limit=0)[0]) == len(pool),
              "TOP_NODES=0 时保留全部节点")
        check(mv.node_quality_score(dict(base, port=443)) >
              mv.node_quality_score(dict(base, port=19999)) + 10,
              "常规 443 端口评分显著高于非常规高位端口")
        mixed = ([dict(good, raw=f"s{i}", server=f"5.5.{i}.1", port=443, exit_ip=f"7.7.{i}.1")
                  for i in range(20)] +
                 [dict(base, raw=f"h{i}", server=f"6.6.{i}.1", port=19999, exit_ip=f"6.6.{i}.1")
                  for i in range(20)])
        mixed_top, _, _ = mv.select_top_nodes(mixed, [], mixed, limit=10)
        check(sum(1 for n in mixed_top if n["port"] == 19999) <= mv.MAX_PORT_SHARE,
              "TopN 限制单一端口占比，避免非常规高位端口占满")
        check(sum(1 for n in mixed_top if n["port"] == 443) >= 5,
              "TopN 保证常规端口节点入选")

    finally:
        mv.OUTPUT_DIR, mv.COUNTRY_DIR, mv.RESIDENTIAL_COUNTRY_DIR, mv.BASEDIR = old
        shutil.rmtree(tmp, ignore_errors=True)

    print("=" * 60)
    if FAIL:
        print(f"测试失败: {len(FAIL)} 项")
        sys.exit(1)
    print("全部离线测试通过 ✓")


if __name__ == "__main__":
    main()
