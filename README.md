# 🏠 统一住宅节点订阅 (Residential Subscription)

> **所有住宅节点已合并到一个订阅地址**：严格家宽、移动家宽、疑似家宽统一入库，按可信档位排序，并在 Clash / sing-box 客户端内按住宅类型分组。
> **支持不同类型**：VLESS (Reality/Vision) · VMess · Trojan · Shadowsocks · Hysteria2 · TUIC · AnyTLS 全协议，同一批节点同时提供 Base64 / Clash YAML / sing-box JSON 三种订阅格式。
> **真实测活**：由 `sing-box v1.14.2` 内核逐节点建立真实代理隧道，验证出口 IP、下载吞吐与 TLS 证书，排除断流 / MITM / 高危节点。
> **定时更新**：每天 **北京时间 08:13（UTC 00:13）** 自动更新一次，也可在 Actions 页面手动触发。
> **短订阅地址**：统一住宅订阅放在仓库根目录，`.../main/residential.txt` 即最短直链，`output/` 保留等价副本。

---

## ⭐ 统一住宅订阅地址（选一个适合你客户端的格式即可）

以下三个链接来自**同一批合并后的住宅节点**（当前 `7` 个），节点顺序与数量完全一致：

| 客户端 / 格式 | 节点数 | Raw 直链（官方） | CDN 直链（国内加速） |
| :--- | :---: | :--- | :--- |
| ⚡ **V2RayN / Shadowrocket / Stash（Base64）** | `7` | [residential.txt](https://raw.githubusercontent.com/marvin2019/residential-sub/main/residential.txt) | [CDN 直链](https://cdn.jsdelivr.net/gh/marvin2019/residential-sub@main/residential.txt) |
| 🚀 **Clash / Mihomo（YAML）** | `7` | [residential-clash.yaml](https://raw.githubusercontent.com/marvin2019/residential-sub/main/residential-clash.yaml) | [CDN 直链](https://cdn.jsdelivr.net/gh/marvin2019/residential-sub@main/residential-clash.yaml) |
| 📦 **sing-box（JSON）** | `7` | [residential-singbox.json](https://raw.githubusercontent.com/marvin2019/residential-sub/main/residential-singbox.json) | [CDN 直链](https://cdn.jsdelivr.net/gh/marvin2019/residential-sub@main/residential-singbox.json) |

**客户端内住宅类型分组**（Clash / sing-box 已内置）：
- `🏠 严格家宽`：ASN 白名单 / rDNS / 强家宽指纹命中的民用宽带
- `📱 移动家宽`：ip-api 判定为移动网络的民用出口
- `🔍 疑似家宽`：hosting=false 且 proxy=false 且具备弱阳性运营商信号的次级档位
- `AUTO` / `PROXIES`：全部住宅节点自动测速与手动选择

> **Clash 订阅自带去广告**：在 `rules:` 末尾内嵌 [ACL4SSR](https://github.com/ACL4SSR/ACL4SSR) 的 `UnBan` 白名单 + `BanAD` 广告拦截 + `BanProgramAD` 应用净化共 1630 条规则（离线内置，导入即用，无需额外订阅去广告规则或外链 rule-provider），最后以 `MATCH,PROXIES` 兜底。可用 `CLASH_ADBLOCK=0` 关闭。
> **适配 iOS Stash**：内置 `dns`（国内 DNS 223.5.5.5/119.29.29.29 + Fake-IP）、`ipv6: false`（避免蜂窝 IPv6 绕过代理）、LAN 直连规则与 `mixed-port`，健康检查地址采用国内 DNS 不污染的端点；如仍超时可在 Stash 覆写中关闭「自动测速」直接手动选节点。

### 本轮住宅池统计（更新时间 `2026-12-24 13:00:32 UTC`）

- 住宅类型：`🏠 严格家宽` 7 个
- 协议分布：`vless` 3 · `shadowsocks` 3 · `trojan` 1
- 地区 Top： 🇺🇸 美国 (United States) 2 · 🇬🇧 英国 (United Kingdom) 1 · 🇯🇵 日本 (Japan) 1 · 🇸🇬 新加坡 (Singapore) 1 · 🇻🇳 越南 (Vietnam) 1 · 🇹🇼 中国台湾 (Taiwan) 1

> 机器可读摘要：[residential-summary.json](https://raw.githubusercontent.com/marvin2019/residential-sub/main/output/residential-summary.json) · 判定证据：[residential-audit.txt](https://raw.githubusercontent.com/marvin2019/residential-sub/main/output/residential-audit.txt)
>
> **关于家宽数量**：免费公开池里真正的住宅 IP 非常稀少，判定依据是 sing-box 实测穿透后的**真实出口 IP**（而非 URI 中可能是 CDN 反代的入口地址）。所有节点均经 ipapi.is 交叉核验、Scamalytics 风控分与链式双跳复测把关；`疑似家宽` 仅基于弱信号，可能混入小型 IDC。需要稳定且大量的真家宽请接入付费住宅代理上游。

---

## 📌 精选通用订阅（Top50，含家宽/高速机房节点）

> 不做海量节点堆砌：从全部通过测活的节点中按**综合质量分**自动精选最多 `50` 个好用节点，住宅节点全部优先入选，同出口 IP 去重；并优先 `443 / 8443 / 80 / 2053` 等常规端口、限制同端口与同 `/24` 网段占比，规避联通/移动 Wi-Fi 对 `19999` 等非常规高位端口的阻断。
> 评分维度：`ChatGPT / Claude / Gemini AI 解锁`（并发实测 API 可达性）+ `下载速率` + `实测延迟` + `家宽/移动网络加成` + `Scamalytics 低风险` + `判定置信度`；MITM、断流、WARP 套壳均扣分/剔除。

| 客户端 / 格式 | Raw 直链 | CDN 直链 |
| :--- | :--- | :--- |
| V2RayN（Base64） | [v2ray.txt](https://raw.githubusercontent.com/marvin2019/residential-sub/main/output/v2ray.txt) | [CDN 直链](https://cdn.jsdelivr.net/gh/marvin2019/residential-sub@main/output/v2ray.txt) |
| Clash（YAML，含去广告） | [clash.yaml](https://raw.githubusercontent.com/marvin2019/residential-sub/main/output/clash.yaml) | [CDN 直链](https://cdn.jsdelivr.net/gh/marvin2019/residential-sub@main/output/clash.yaml) |
| sing-box（JSON） | [singbox.json](https://raw.githubusercontent.com/marvin2019/residential-sub/main/output/singbox.json) | [CDN 直链](https://cdn.jsdelivr.net/gh/marvin2019/residential-sub@main/output/singbox.json) |

默认聚焦统一住宅订阅，不展开按国家细分文件；如需按国家订阅可设置 `EXPORT_BY_COUNTRY=1` 开启，如需保留全部测活节点可设 `TOP_NODES=0`。

---

## 📶 联通 / 移动 Wi-Fi 专线订阅（Cloudflare 443 + TLS + WebSocket）

> **分层诊断结论**：联通 Wi-Fi 下 TCP 三次握手到 Cloudflare 边缘能成功，但代理 CONNECT / WS Upgrade 阶段超时。原因是非标准端口（`2052` 明文 WS、`8443`）上的 HTTP Upgrade / 代理握手被静默丢包，且原 `8443` 的 4 个 VMess 节点后端已失效（实测返回 `404`）。节点本身在清白网络下实测正常（2052 出口德国住宅 IP）。
>
> **修正方案**：本订阅改为**标准 `443` 端口 + TLS + WebSocket** 形态（与普通 HTTPS 流量完全一致），从 43794 个原始节点中筛出 1931 个 Cloudflare 443 TLS WS 候选 → 798 组去重 → 27 组 TLS/WS `101` 握手通过 → 5 个真实隧道出网验证通过，VLESS / VMess / Trojan 三种协议均覆盖，证书有效。Clash 版内嵌 ACL4SSR 去广告与 Stash 适配 DNS。联通 / 移动网络下请优先导入这一组（此为补充快照，上方主订阅每日自动更新）。

| 客户端 / 格式 | Raw 直链 | CDN 直链 |
| :--- | :--- | :--- |
| V2RayN / 小火箭（Base64） | [unicom.txt](https://raw.githubusercontent.com/marvin2019/residential-sub/main/unicom.txt) | [CDN 直链](https://cdn.jsdelivr.net/gh/marvin2019/residential-sub@main/unicom.txt) |
| Clash / Stash（YAML，含去广告） | [unicom-clash.yaml](https://raw.githubusercontent.com/marvin2019/residential-sub/main/unicom-clash.yaml) | [CDN 直链](https://cdn.jsdelivr.net/gh/marvin2019/residential-sub@main/unicom-clash.yaml) |
| sing-box（JSON） | [unicom-singbox.json](https://raw.githubusercontent.com/marvin2019/residential-sub/main/unicom-singbox.json) | [CDN 直链](https://cdn.jsdelivr.net/gh/marvin2019/residential-sub@main/unicom-singbox.json) |

---

## 🛠️ 运行机制与自定义

1. **每日定时**：`.github/workflows/daily-update.yml` 每天 UTC 00:13（北京时间 08:13）执行，单轮约 25~45 分钟；支持 `workflow_dispatch` 手动运行。
2. **抓源规模**：接入 57 个公开订阅源，单源失效自动跳过；全部测活失败时保留上一版订阅不清空。
3. **测活流程**：端口预检 → sing-box 真实隧道 204 探测 → 出口 IP 穿透 → 限时下载测速（≥70KB/s）→ MITM 证书校验 → 三大 AI API 解锁探测 → 倍率/延迟门槛 → 住宅分类与风控复核（含 ipapi.is 双源正面 ISP 确认）→ 综合评分精选 Top50。
4. **可调环境变量**（在 workflow `env` 中配置）：
   - `RES_INCLUDE_STRICT` / `RES_INCLUDE_MOBILE` / `RES_INCLUDE_SOFT`：是否把严格家宽 / 移动家宽 / 疑似家宽并入统一住宅订阅（默认全开 `1`）
   - `RES_MIN_CONFIDENCE`：住宅入库最低置信度（默认 `50`）
   - `MAX_RES_PER_IP`：同一出口 IP 最多保留节点数（默认 `3`）
   - `NODE_SUFFIX`：节点名后缀（默认 `Residential`）
   - `EXPORT_BY_COUNTRY`：是否额外生成按国家细分订阅（默认 `0` 关闭）
   - `CLASH_ADBLOCK`：Clash 订阅是否内嵌 ACL4SSR 去广告规则（默认 `1` 开启，`0` 关闭）
   - `CLASH_STASH_DNS` / `CLASH_HEALTHCHECK_URL`：iOS Stash 友好的 DNS / Fake-IP / 关闭 IPv6 配置与 url-test 健康检查地址
   - `MAX_NODE_RATE`：节点备注声明倍率上限（默认 `3.0`，`0` 关闭）
   - `MAX_NODE_DELAY_MS`：实测延迟上限（默认 `5000` ms，`0` 关闭）
   - `MAX_TEST_NODES`：单轮测活上限（默认 `14000`）
   - `TOP_NODES`：全量订阅精选节点数（默认 `50`，`0` 保留全部）
   - `AI_UNLOCK_PROBE` / `AI_PROBE_TIMEOUT`：是否探测 ChatGPT/Claude/Gemini 解锁并计入评分（默认 `1` / `4.0` 秒）
   - `STANDARD_PORT_BONUS` / `MAX_PORT_SHARE` / `MAX_SUBNET_SHARE`：常规端口加分与同端口/同 `/24` 占比上限（默认 `12` / `12` / `5`）

---

## 🙏 致谢

基于 [cheshi888/freesub-v2](https://github.com/cheshi888/freesub-v2) 的测活与住宅甄选引擎优化，新增统一住宅合并订阅、客户端按类型分组、订阅摘要与每日定时调度；Clash 去广告规则来自 [ACL4SSR](https://github.com/ACL4SSR/ACL4SSR)。
