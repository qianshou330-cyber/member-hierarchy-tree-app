# 会员层级树状图与团队战力诊断系统 — 公开跨会话项目记忆（MEMORY.md）

> **安全声明**：本文件位于公开仓库 `qianshou330-cyber/member-hierarchy-tree-app`，严格遵守 **零客户隐私（Zero-PII）与零敏感凭证（Zero-Secret）红线**——绝不包含真实客户手机号、客户姓名、真实财务汇总、私服 IP/端口、Sheet ID、房间密钥、分享链接或任何密码/Token。
>
> **跨会话衔接指引（给未来的 AI 助手 / 智能体）**：每次接手本项目任务前，请先 `git pull` 并完整阅读本文件；每次更新、修复或发版完成后，请同步更新本文件、执行零隐私字节审计并推送至 `main`，并在回复中附上本文件的 GitHub 公开链接与 Raw 直链。

- **公开记忆浏览链接**：https://github.com/qianshou330-cyber/member-hierarchy-tree-app/blob/main/MEMORY.md
- **公开记忆 Raw 直链**：https://raw.githubusercontent.com/qianshou330-cyber/member-hierarchy-tree-app/main/MEMORY.md
- **最后更新**：2026-12-27（**v7.5.48 / 服务端与热更界面 v1.3.62 · Lane 2 免重装**）

---

## 一、项目定位与双仓库架构

本系统是一套面向多级代理/会员团队运营的 **XMind × 腾讯文档风 120Hz 零马赛克双引擎无限层级树状可视化、大清 1820 全盛秋海棠像素级县域战略沙盘/军事作战要图、战力诊断与 30 人级 50ms 实时协同系统**，支持三大运行形态：
1. **Windows 桌面端单文件 EXE（壳核分离热更架构）**（Go 1.24 + WebView2 / Edge App 模式，Per-Monitor V2 HiDPI 锐利渲染，启动自动清理历史 `127.0.0.1` Host 缩放残留；**内置 `DesktopHotUI` 零重编 UI 热更引擎 + 4.5s 防白屏自动回滚看门狗与声明式 `sync_rules.json` 热同步，日常前端与规则改动 15 秒推送、0.3 秒原地切换免重装 EXE**；内置纯 Go 本地 CDP 五阶段后台自动导出、红标「首存 / 首提」、「本月充值 + 本月实提」、「资金明细 · 当天报销餐费（会计恒等式锁列 + 严格 2 词「聚餐报销」「餐费」+ 零 2× 双算 + 所属上级归属）」与「周末/中国法定节假日 20:05 & 21:05 增值订单偷跟排查」双轨实单抓取引擎、Windows 原生 DPAPI 本机凭据加密存储、自动防残留与一键安全清理下载/缓存引擎与原生 `.xlsx`/`.csv`/`.xmind`/`.png` 伞下/多页签原生思维导图/餐费核对/偷跟/战区明细及 2× 战情与 1v1 PK 海报保存弹窗，内嵌离线大清 1820 全盛秋海棠 37 大疆域 × 395 盟市 × 3,367 真实县/苏木矢量与 960×788 真山脉地形/96 河湖地图资产及前端 `desktop_exe/assets/desktop_app.html`）；
2. **云端多人协同 Web Hub 服务端**（同一 Go 二进制 `--serve-web-hub` 模式，提供锁内零写盘 + `O(1)` `recordIdx` 与 `O(depth)` 环检 + 崩溃安全 WAL + 60ms 合并刷盘、50ms SSE 分级优先实时广播含 `radar_analytics` / `ui_updated` / `rules_updated` 快照、池化 level-5 单成员 RFC 1952 Gzip 64 槽缓存 HTML 与 BestSpeed 透明 JSON Gzip、**`/s/<token>` 原地 HTTP 200 直渲染 + 30 天滑动自动续签 Cookie + 100% 免 Cookie 双通道鉴权（`X-Share-Token` / `?shareToken=`）+ 旧书签裸根 `/` 零口令自愈的免密编辑/只读分享链接**及 **5 层分享链接 IP 白名单访问控制 + 迪拜(`AE`)/格鲁吉亚(`GE`)/马来西亚(`MY`) 3 源地理库自动加白与防误封一键放行**、后台表智能合并与三端同构「三锁」防覆盖护盾、版本归档、桌面端专属在线更新接口 `/api/app/publish-release`、**分享链接与桌面端共用的零重启热更新接口 `/api/app/publish-web-ui`（含 409 防降级拦截）+ `/api/app/web-ui-manifest` + `/api/app/web-ui-bundle`**，以及 **声明式规则热下发接口 `/api/app/sync-rules` + `/api/app/publish-sync-rules`**）；
3. **Google Sheets + Apps Script（V8）后端**（`apps_script/Code.gs` + `TreeApp.html` 5 页签联动工作簿与公式保护引擎）。

| 仓库 | 可见性 | 职责 |
|---|---|---|
| `qianshou330-cyber/member-hierarchy-tree-desktop` | Private（私有主开发仓） | 完整业务源码、内部私有三通道发布 CI（`hot-push-ui.yml` + `build-windows-exe.yml`）、完整端到端 Playwright 验证脚本、私有运维记忆 `MEMORY.md` |
| `qianshou330-cyber/member-hierarchy-tree-app` | Public（公开代码与公开记忆仓） | 公开零数据发行框架与本公开跨会话项目记忆 `MEMORY.md`（供任何智能体随时免密直读，永不失忆） |

---

## 二、核心代码与文件地图

| 路径 | 职责说明 |
|---|---|
| `assets/nevermind-num-{500,700}.woff2` & `assets/NEVERMIND_OFL_LICENSE.txt` | 源自 XMind 官方开源 `xmindltd/nevermind`（SIL OFL-1.1）的纯 ASCII 数字/符号 WOFF2 精简子集（共 `12 KB`，`U+0020–007E, ¥ · − …`，`tnum/lnum/kern`），100% 离线内嵌强化手机号、日期与精确金额锐利感，中文沿用系统 ClearType 雅黑 |
| `scripts/build_china_sandbox_map.py`、`assets/china_sandbox_map.json` & `assets/china_counties_map.json.gz` | 开源大清 1820 全盛秋海棠战略地图离线编译管线与双资产包：基于 Apache ECharts 4.9.0（现中国 34 省 / 367 地级市 / 南海诸岛九段线）+ Natural Earth 1:10m/50m + geoBoundaries + 1800 大清外兴安岭界 + `960×788` Albers 真山脉浮雕 WebP + 96 条江河湖泊 + `lyhmyd1211/GeoMapData_CN`，共编译 **37 大疆域 × 395 盟市 × 3,367 个 `0.1px` 精度县/苏木多边形**（`417 KB` + `298 KB gzip`），100% 离线 0 外网请求、0 业务数据 |
| `build_frontend.py` | 前端统一构建器（支持 `--zero-data-only` 供 Lane 1 极速直出）：输出 `apps_script/TreeApp.html`、`desktop_exe/assets/desktop_app.html`（默认 `zero_data=True`，严禁在 Git 提交中内嵌真实业务数据！）与本地预览 HTML；**v7.5.48 三端同构「三锁」防覆盖护盾**：补齐 `[#teal:锁上级]` 全部 3 处隐蔽漏口（`Tab`/`Enter` 新建、占位号转正、抽屉新增与微信批量建树 + 拖拽锁定提示），新增静默人工充值锁 `[#teal:锁充值]`（直编/抽屉/卡片/`Tab` 全 4 入口自动上锁、导入预览透明对照 `已锁 ¥X vs 后台表 ¥Y`、右侧抽屉对齐翠绿微标 `#drawer-deposit-lock-pill` 一键解锁） |
| `desktop_exe/models.go` | 版本常量（当前 `AppVersion = "v1.3.62"`）、北京时间 UTC+8 统一时区工具 `beijingCSTZone` / `beijingNowYmd()` / `beijingNowYm()`、`int64` 整分财务引擎、可选编译期默认配置变量（公开构建全空）、成员结构、`BackupEntry` / `LocalRecoveryCandidate`、`AdminSyncStatus`、`AdminSyncStorageStats` / `AdminSyncCleanupResult`、`FirstDepositSnapshot`、`FirstWithdrawSnapshot`、`MealReimburseEntry` / `MealReimburseDroppedSample` / `MealReimburseSnapshot`（`SchemaVersion=3`）、`ValueOrderEntry` / `ValueOrderSnapshot` / `ValueOrderWhitelistUpdate`、`RegionStrategicFlag`、`RegionBattlePlan`、`MonthlyCashSnapshot`、`RadarAnalyticsStore`、`PendingCloudEdit` 与字段级 CAS 撤销结构 |
| `desktop_exe/hot_ui.go` & `desktop_exe/hot_ui_test.go` | 桌面端零重编热更引擎 `DesktopHotUI`（管理 `%AppData%/MemberHierarchyTree/ui_cache/` 原子写盘 `manifest.json` / `desktop_app.html` / `bad_sha.json`）；强制校验 SHA-256 + `isValidZeroDataWebUI` 零数据守卫 + `minShellVersion <= shellVersion` 内核兼容性门禁 + 防降级 + 同版零误弹 + 手动回退 `blockSha: true` 拉黑防反弹；注入运行时元信息与 **4.5 秒防白屏自动回滚看门狗**；内置全套 Stage 1 + Stage 2 `-race` 单元测试 |
| `desktop_exe/sync_rules.go` & `rules/sync_rules.json` | 声明式后台同步规则引擎 `SyncRulesBundle` 与受控零隐私默认包 `rules/sync_rules.json`（纯 JSON 校验，0 远程代码执行），支持免编译热下发餐费关键词与排除词、增值订单目标场次（默认 `20:05`/`21:05`，支持动态增补第 3+ 场次且不混淆计数）、中国法定节假日增补与调休覆盖、以及全部 7 组 RuoYi 顶栏/侧栏菜单文字别名；内置确定性规范 SHA-256（隔离易变时间戳）、`sync_rules_cache.json` 磁盘持久化与云端自动拉取 |
| `desktop_exe/share_ip_whitelist.go` & `desktop_exe/share_ip_whitelist_test.go` | 基于 `net/netip` 的零分配 IP/CIDR/范围/通配/批量解析规则引擎 + 真实 TCP `r.RemoteAddr`（免疫 `X-Forwarded-For` / `X-Real-IP` 伪造）提取器 + 3 源交叉 GeoIP 解析器（`ip-api.com` + `ipwho.is` + `geojs.io`）+ 7 天磁盘缓存 `ip_geo_detail_cache.json` + Singleflight 并发去重 + AE/GE/MY 本土电信运营商互证（严排埃及 `Etisalat Misr`、美国佐治亚州 `US-GA` 与新加坡/文莱）+ 浏览器时区防误封线索 + 离线射线法多边形 HTTPS GPS 围栏 + 最近 15 条拦截/申请环形追踪器及全套 Go `-race` 单元测试（含 `TestShareLinkDirectRenderCookieLessAndSlidingRenewal`） |
| `desktop_exe/cdp_client.go` | 纯 Go 标准库本地回环（仅 `127.0.0.1`）RFC 6455 WebSocket + Chrome DevTools Protocol（CDP）客户端（零第三方依赖，`CGO_ENABLED=0` 跨平台可编译） |
| `desktop_exe/admin_cred_windows.go` / `admin_cred_other.go` | 后台同步本机加密凭据库：Windows 使用原生 DPAPI 加密存储账号密码至 `admin_sync_cred.dat`（绝不保存/硬编码验证码、绝不明文落盘、绝不上传云端）；非 Windows 使用本机 AES-256-GCM 便于开发与 E2E 测试 |
| `desktop_exe/admin_proc_windows.go` / `admin_proc_other.go` | 定向孤儿进程清理模块：仅在检测到单实例交接占用 `AdminSyncBrowserProfile` 且无 CDP 端口时精准清理该隔离 Profile 的残留浏览器进程（绝不触碰用户日常浏览器或 `WebView2Cache`） |
| `desktop_exe/admin_sync.go` | 桌面端专属受控 Edge/Chromium（`1440×900`）五阶段后台一键同步与安全硬盘瘦身清理引擎：支持 `buildAdminSyncHelperJS()` 动态注入 `window.__MHT_SYNC_RULES__`，全部 7 组 RuoYi 菜单寻路别名、Stage 4 餐费严格词典与 Stage 5 增值订单目标场次（跳过已 `.is-active` 顶栏菜单杜绝周末多余点击）均已接入热下发声明式规则 |
| `desktop_exe/dialogs_windows.go` / `dialogs_stub.go` | Windows 原生文件打开/保存对话框（支持 `.xlsx`/`.csv`/`.xmind`/`.png` 原生另存为与非 Windows 自动化测试桩） |
| `desktop_exe/xlsx_io.go` | 5 页签 `master.xlsx` 读写、后台用户表列映射、资金订单解析、餐费资金明细解析（`SchemaVersion=3`）与接入声明式目标场次的增值订单解析器 `parseValueOrderFile` |
| `desktop_exe/storage.go` | 配置持久化、备份与水位线、`radar_analytics.json` 读写与整分规范化：餐费匹配 `matchStrictMealReimburse`（动态热词穿透）、中国法定节假日 `isChinaValueOrderEligibleDay` 与增值订单场次判定 `isTargetValueOrderSlot`（第 3+ 场次独立计数）均已无缝接入热下发 `GetActiveSyncRules()` |
| `desktop_exe/collab_hub.go` | 30 人并发 50ms SSE 实时协同中枢：锁内零写盘零网络 I/O（`< 0.5ms`）、WAL + 60ms 合并刷盘、`compactResp`、128 槽分级优先 SSE 队列、字段级局部合并与**三锁防覆盖权威保护（`protectManualEditsOnBatchMerge` 保护 `[#teal:锁上级]`/`[#teal:锁日期]`/`[#teal:锁充值]` + `updatemember`/`restorePatch` 兜底自动打锁）**、字段级 CAS 安全撤销、管理员专属 `BroadcastAdminEvent` 与 `DisconnectUnauthorizedShareClients` |
| `desktop_exe/web_server.go` | 协同 Web Hub HTTP 路由（严格不暴露桌面端回环接口）、**`/s/<token>` 原地 HTTP 200 直渲染 + 30 天滑动续签 Cookie + 免 Cookie 双通道鉴权（含 `/auth/nickname`、`/api/server/invite-info`）+ 限流保护 `/api/share/check-access` 驱动裸根 `/` 零口令自愈**、5 层分享链接 IP 白名单与 AE/GE/MY 自动加白鉴权（375px 移动端 403 按钮无裁切，管理员入口直指 `/?admin=1`）、池化 level-5 单成员 RFC 1952 Gzip 64 槽缓存 HTML、`/health`（含 `webUiVersion`/`minShellVersion`/`rulesVersion`）、归档发布 `/api/app/publish-release`，以及 `POST /api/app/publish-web-ui`（含 HTTP 409 防降级与安全排空请求体）、`GET /api/app/web-ui-manifest`、`GET /api/app/web-ui-bundle`、`GET /api/app/sync-rules` 与管理员专属 `POST /api/app/publish-sync-rules` |
| `desktop_exe/updater_github.go` | 专属服务器优先在线更新引擎、三层 Windows 文件锁防护、云端同步快路径安心备份与版本归档 `/api/app/download` |
| `desktop_exe/main.go` | 桌面端入口、32 长连接常规代理池 + 独立 64 槽无超时无压缩 `collabSSEHTTPClient`、双池化 Gzip、挂载 `DesktopHotUI` 与启动加载 `sync_rules_cache.json`、首页 `/` 自动服务校验通过的热更 HTML（注入 4.5s 看门狗）、`/api/state` 暴露 `uiVersion`/`uiHotLoaded`/`uiHotSha`/`uiHotNotes`/`rulesVersion`/`rulesSha`，以及仅桌面回环暴露 `/api/ui-hot/sync`、`/api/ui-hot/boot-ok`、`/api/ui-hot/rollback`（支持 `blockSha: true`）、`/api/sync-rules/sync`、`/api/sync-rules/current` |
| `desktop_exe/desktop_exe_test.go` | Go 后端单元测试套件（含并发压测、会计恒等式、手绘作战线、**三锁防覆盖保护 `TestManualDepositAndParentLockProtection`**、`.xmind` 往返、Gzip 门禁与全量 `-race` 零竞态检测） |
| `apps_script/Code.gs` | Google Sheets V8 后端引擎（15 个公开 API、整分 `round2_`、循环依赖检测、公式零破坏、结构化备注与静默系统标签过滤、四端统一实提列别名、当天首存对齐与**三锁 `[#teal:锁上级]`/`[#teal:锁日期]`/`[#teal:锁充值]` 保护**、同构字段级 CAS 安全撤销） |
| `tests/test_code_gs.mjs` | GAS V8 25 项全量单元测试（T01–T25，含 T25 人工充值锁保护高/低/零值与解锁恢复） |
| `.github/workflows/hot-push-ui.yml` & `.github/workflows/build-windows-exe.yml` | 三通道 CI 发布体系（加固并发防交错组）：Lane 1 `hot-push-ui.yml`（`ui-v*` / `rules-v*` / 手动触发，~15–25s 0 Go 编译 0 服务端重启直推前端热更或声明式规则）；Lane 2 `build-windows-exe.yml`（`srv-v*` / `deploy_mode=server_only`，~50s 仅升服务端 + 热更 UI 跳过 EXE）；Lane 3 `build-windows-exe.yml`（`v*` 全量三产物构建 + GitHub Release + 加密自动三通道同步） |
| **`verify_v7_5_48_parent_and_deposit_locks.py`** | **v7.5.48 新增：100% 合成零隐私 + 真 Cloud WebHub + 双浏览器 50ms SSE + 3 张 2× Retina 视觉验收（L1–L3）**：L1 真实左键拖拽改上级 + `Tab` 新建 + 占位号转正全自动加锁，取消导入保护框仍 100% 不回退；L2 树枝直编改高（`1000→8888`）+ 抽屉改低（`5000→2222`）抵御高/低/零后台导入覆盖 + 精确重算存取差 + 预览逐人对照 + 未锁成员照常同步；L3 抽屉亮/暗微标对齐 + 一键解锁后恢复后台同步 |
| `verify_v7_5_47_share_link_no_password_prompt.py` | 100% 合成零隐私 + 真双进程 Cloud WebHub & Desktop EXE + 3 张 2× Retina 视觉验收：覆盖 T1 `/s/<token>` 原地 HTTP 200 无 302 跳转 + URL 保持 + 30 天 Cookie；T2 100% 屏蔽 Cookie 模拟微信/无痕浏览器全链路协同编辑/50ms SSE/改昵称持久/邀请码/Excel 导出/只读 403；T3 清除 Cookie 后访裸根 `/` 自动无感直进 `/s/<token>` + `/?admin=1` 绕过；T4 主动退出/管理员重置秒踢+旧链 403/免 Cookie IP 白名单 403 |
| `verify_v7_5_46_deep_bug_fixes.py` | 100% 合成零隐私 + 真双进程 Cloud WebHub & Desktop EXE + 4 张 2× Retina 视觉验收：全覆盖 36 项深度 BUG 修复（409 防降级、热规则 `宵夜报销`/`22:05` 动态场次、回滚拉黑、同版零误弹、Canvas 2D 搜索红节点深墨字、滑行短右键防冻、小地图对称裁切、滚动条边界钳位、Canvas→直编升 100%、暗色对比度、跨主题地图皮肤全隔离、1280×720 7 大 HUD 零重叠、跨省首存真归因、PK/战区卡/演习/回放互斥、只读零假提示、Share Modal Esc/遮罩及 375px 手机 403 无裁切） |
| `verify_v7_5_45_hot_ui_and_sync_rules.py` | 100% 合成零隐私 + 真双进程 Cloud WebHub & Desktop EXE + 3 张 2× Retina 视觉验收（H1–H4）：50ms SSE `ui_updated` → 0.3s 原地切换且同 EXE PID 零重启、`minShellVersion` 门禁、4.5s 看门狗回滚拉黑与 `sync_rules.json` 热同步落盘 |
| `verify_v7_5_44_share_ip_whitelist.py` | 100% 合成零隐私 + 真实多源回环 TCP Forwarder（`127.0.0.2–.6`）+ 本地 Mock GeoIP + 4 张 2× Retina 视觉验收（W1–W4）：IP 白名单默认关闭零中断、开启拦截 403/防 XFF 伪造、一键申请 50ms SSE 推管理员并免刷新自动进入、AE/GE/MY 自动加白（严排 US-GA）及移出拉黑 `<2s` SSE 踢下线 |
| `verify_v7_5_43_zero_mosaic_canvas_zoom.py` | 100% 合成零隐私 E2E + CDP + RGB 像素审计 + 4 张 2× Retina 视觉验收（Z-M1–Z-M4）：Z-M1 校验 `8%/15%/25%/35%` 均 `lod=canvas`、0 灰块/摘要 DOM、0 动态 SVG 节点、均值 `2.97–8.0ms`、`15%` RGB 审计实测纯红告警像素 + 翠绿折线像素 + 墨黑微缩字像素；Z-M2 校验 `10%→116%` 连续 `Ctrl+滚轮` `CDP LayoutDelta === 0`、`+6` 次 `1.45×` 渐进高清重绘与 `0.000px` SVG 接力；Z-M3 校验 `18%` 全景悬停速览/单击/右键/实点 `+N` 展开/搜索/双击飞镜直编全部 0 报错 |
| `verify_v7_5_42_l13_tencent_and_bugs.py` | 100% 合成零隐私全链路 E2E + 4 张 2× Retina 视觉验收（T1–T8）：T1 无限层级 `L12·原L15` 一键显露飞镜 + 远端新增 `L16` 自动展开原叶子 `L15` 并自动跟进层级 + 双轴滚动条拖拽；T2 腾讯文档 5 大基因；T3–T8 覆盖全部 11 项树状图 BUG（`BUG-01`–`BUG-11`） |
| `verify_v7_5_41_map_gamification.py` | 100% 合成零隐私全链路 E2E + 4 张 2× Retina 视觉验收（T1–T6）：T1 3 套舆图皮肤/EU4 发光边界/当日餐费微标/0 滤镜 0 Emoji/M18 空闲休眠；T2 动态封爵/12 枚功勋墙/37 省一统与蓝海探测；T3 双雄 1v1 PK 聚光/6 轴雷达/`2000×1400` 2× PK 海报导出；T4 双浏览器 HOI4 手绘作战箭头 50ms SSE/刷新持久化/清空同步；T5 What-If 沙盘演习危城解围 + `state.records` 字节级零变动；T6 编年简讯/0KB 离线音效开关/搜 `华阴` & `海参崴` 毫秒飞镜 |
| `verify_v7_5_40_manual_parent_and_date_locks.py` | 100% 合成零隐私全链路 E2E + 3 张 2× Retina 视觉验收（D1–D3, P1–P2, V1）：D1 清爽树枝多格式直编改日期（`12-08`/`12.09`/`2026-12-06`/`12月5日`）0ms 生效/搜命中/0 可见胶囊/50ms SSE/`Ctrl+Z`/非法 `02-30` 红拦；D2 今日首存不覆写人工锁日期；D3 抽屉短日期 + 单行翠绿微标 + 一键解锁；P1 抽屉+拖拽自动加 `[#teal:锁上级]`/50ms SSE/`Ctrl+Z`；P2-A/B/C 导入默认保护存量与锁定 + 取消勾选仍三端锁死 + 解锁恢复同步 |
| `verify_v7_5_39_black_font_and_xmind_native.py` | 100% 合成零隐私全链路 E2E + 4 张 2× Retina 视觉验收（T0–T6）：T0 默认全关闭门禁（5 项 XMind 层全 `False`/`0/5`/`0` 围栏/汇总/关联/页签隐藏/`0` 滤镜）；T1 亮色地区/日期/姓名/年龄（`12.0px`）/手机号全 `#000000` + 暗色全 `#f8fafc`；T2+T3 F1 彩线分团 + F2 顶层围栏 & 右侧大括号 `BigInt` 精确汇总；T4 F3 跨分支关联线 + 双浏览器 50ms SSE 同步 + 静默标签零泄漏 + 局部补丁金额保持；T5 F4 底部顶层页签（距底栏 `8px` 零重叠、一键聚焦/还原）+ 多页签原生 `.xmind` ZIP（`markers`/`summaries`/`boundaries`/`relationships`/`multi-line-colors`）；T6 `.xmind` 往返解析 + `XMindMark` 导入 + 单步 `Ctrl+Z` 撤回 + `Alt+1/Alt+0/Alt+C` |
| `verify_v7_5_38_ultra_clean_branch.py` | 100% 合成零隐私全链路 E2E + 2× Retina 视觉验收（U1–U6）：清爽树枝 2.0 无框精确金额、`NeverMindNum`、方案 A+B 共存、Snowbrush 渐细柔弧曲线、零压字顶标尺、原生 `.xmind` 导出与 `XMindMark` 大纲复制 |
| `verify_v7_5_37_zero_layout_gpu_zoom.py` | 100% 合成 420 成员零隐私 CDP E2E（Z1–Z4）：Z1 45%→81.1% 连续缩放强制校验 `CDP Performance.getMetrics LayoutCount Delta === 0`、`gpuProxyFrames >= 8`、`commits=+1`、`rebuildDelta=0`、光标锚点 `0.000px` 与 GPU→ClearType 落盘跳变 `<0.5px`；Z2 缩小与滚轮平移 `CDP LayoutDelta === 0` + 像素级验证 `overflow: visible` 过扫零白边；Z3 滑行中途左键/双击直编/右键菜单无缝同步落盘；Z4 亮/暗 2× Retina 截图逐张验收 |
| `verify_v7_5_36_silky_30user_and_meal_strict.py` | 100% 合成零隐私全链路 E2E（T1–T3）：120Hz 滚轮增量差量挂载与大清地图微触控对数缩放、真实 Go Web Hub 30 人零互扰压测、1:1 资金明细严格 2 词 + 跨轨零 2× 双算 + `所属上级` 1× 归属 + `.xlsx` 核对导出 |
| `verify_v7_5_35_clean_branch_polish.py` | 100% 合成零隐私全链路 E2E（B1–B4）：清爽树枝排版、微信重复昵称去重、0.2s 悬停速览卡全文展示与 4 状态适配 |
| `verify_v7_5_34_meal_equation_guard.py` | 100% 合成零隐私全链路 E2E（Q1–Q4）：旧版余额错读缓存琥珀告警、13 列 RuoYi 轨道 A 方程锁定 `6/6`（`SchemaVersion=3`）、无导出纯 DOM 轨道 B 无语义列方程锁定 `3/3`、前端离线 `.xlsx` 同构锁定 0 改树与零膨胀门禁 |
| `verify_v7_5_33_meal_precision_and_value_order.py` | 100% 合成零隐私全链路 E2E（P1–P4）：餐费严格防多算（13 项陷阱 0 误计）+ 旧版脏快照自净化 + 周末/法定节假日增值订单 Stage 5 跨 TopNav 寻路 `20:05`/`21:05` 锁场 + 白名单 50ms SSE 与 `.xlsx` 导出 |
| `verify_v7_5_32_meal_reimburse_accuracy.py` | 100% 合成零隐私全链路 E2E（F6-1 ~ F6-4）：轨道 A 残缺导出自动并集轨道 B、Vue 原始行直读穿透、分离式收支双列跨页保留、残留筛选重置 + Layer 3 双框日期 + 核对明细透明诊断面板与离线导入 |
| `verify_v7_5_31_meal_reimburse_leaderboard.py` | 100% 合成零隐私全链路 E2E（F1–F5）：真实 Go CDP Stage 4 轨道 A 导出 `.xlsx` + 轨道 B DOM `>300` 严格 2 词检索去重、就近顶层 `0.00` 守恒、隐藏下级归集与直达树枝、ROI 对照、逐人流水、本月已同步累计、50ms SSE、零点自消与历史回看、零侵入门禁 |
| `verify_v7_4_8_clean_branch.py` | 清爽树枝全链路 **V1–V8L**（含 V8F `0.00px` 折叠左端锚定、V8G 近 7 天充提口径与垫资豁免、V8L 人工编辑未充树枝留显不计入且 `refDate` 零漂移 + 已充下级穿透向上汇总、V8H 零漂移直编、V8I 缩放锁、V8J 自由主题合并守恒、V8K 退出聚焦精准还原） |
| `verify_v7_5_9_admin_auto_sync_e2e.py` | 1:1 高仿真 RuoYi-Vue `TopNav` + 孤儿进程交接自愈 + S5 自动防残留 & 一键「清理下载与缓存」全链路 E2E（S0–S5，含亮/暗双主题 2× 实机图与清理后 0 点击免登复用实证） |
| `verify_v7_5_22_region_map_sandbox.py` | 100% 合成零隐私全链路 E2E（**M1–M18**）：离线大清 1820 全盛 37 大疆域 × 395 盟市 × 3,367 县 + 96 河湖 + 2.5D 地形（0 外网/0 滤镜/0 Emoji）、呼吸感默认态、6 项 `/grill-me` 铁律、四级下钻（省→市→真实区县界，0 重叠与三步 `Esc` 退镜）、每日军情电报（6 类战报飞镜锁定）、史诗开疆回放 + `2000×1752` 2× 战情海报 PNG、5 战术视野、双浏览器 50ms SSE 战略插旗、迷雾归队光束、老甲板兼容、M9 高密度零重叠、M14–M17 大清全盛落县/像素 RGB 采样/军阀直推军团双视角变色，以及 M18 120Hz 地图 GPU 流畅度门禁 |
| `verify_v7_5_22_today_first_withdraw.py` | 100% 合成零隐私全链路 E2E（W1–W4）：真实 Go CDP Stage 2B 提现管理 2 页全翻页 + 固定列去重 + 严取实际到账金额、清爽树枝单 `首提`/`[首存][首提]` 并排零重叠/红标反白/0 滤镜、搜 `首提` 秒显自动展开 L3 + `#radar-fw-audit-modal` 回访核对 + 北京零点自消、双浏览器 50ms SSE 同步 |
| `verify_v7_5_21_clean_update_sync.py` | 100% 合成零隐私全链路 E2E（U1–U6B）：云端同步无感更新零误报、离线补推、存量旧备份一键永久静音与安全主按钮层级、U6A + U6B 零反向覆盖与纯本地零回归 |
| `verify_v7_5_20_monthly_top_team_cash.py` | 100% 合成零隐私全链路 E2E（**M1B + M6A + M1–M7**）：M1B DOM 全翻页回退 + M6A 困难后台压测 + M1–M6C 严格当月顶层团现金王与零新增按钮门禁 + M7 活跃 & 全盘 5 项存取差 `0` 分守恒、控制台双口径、抽屉全盘总差条与 `RAW_WITHDRAW_WITHOUT_ACTUAL` 高危红刹车 |
| `verify_v7_5_13_radar_3col_first_deposit.py` | 100% 合成零隐私全链路 E2E（**D1–D5**）：D1–D4 6 类首存漏算修复、核对明细弹窗、树枝红 `首存` 标、搜 `首存` 与北京零点自消 + D5 当天首存自动更新注册日（`12-07→12-08`）与次日防回退 |
| `verify_v7_5_15_subtree_account_export.py` | 100% 合成零隐私全链路 E2E（E1–E7）：搜索下拉右键/行内/隐藏号直导与画布置顶多选去重 `.xlsx`/`.csv` 导出及热路径性能门禁 |
| `verify_v7_5_14_branch_quick_tags.py` | 100% 合成零隐私全链路 E2E（T1–T4）：清爽树枝语义圆点标签（红块自动反白微胶囊）即时显树、红标零冲突、`0.00px` 零漂移与 SSE 同步 |
| `verify_v7_5_12_import_audit_diff.py` | 导入 7 项数据严查、体检状态条、前后总盘对照表与逐人字段级新旧对照复盘（A1–A3） |
| `verify_v7_4_9_cloud_autosave_e2e.py` | 真双进程桌面端 + 服务端 E2E（C1–C5）：在线落盘、后台表零覆盖、断网跨重启自动补推 |
| `verify_v7_4_7_fluidity_perf.py` | 120Hz 流畅度回归门禁（0 实时 SVG Filter、IME 防抖、键入 `<30ms`、对数轻惯性滚轮阻尼精准收敛、`.studio-glass-island` 交互去模糊、树↔地图瞬切 `rebuildDelta=0`、40× 拖拽 `rAF` 合并门禁；建议独占单跑避免并行 Chromium 争抢 CPU） |
| `verify_v7_studio_ui.py` | Spatial Studio 暗黑/亮色双主题、分享链接、默认收起控制台、默认 `>7天/0充` 隐藏、退出聚焦、雷达与多分辨率顶栏零重叠 |
| `verify_v6_3_internal_ux_icons_tour.py` | 极简顶栏、0 卡通 Emoji、在线同行气泡、专属服务器更新恢复（V3C/V3D 零回归）、6 步引导 |
| `verify_v6_2_share_link_and_hidpi.py` | ClearType 2× HiDPI、免密协作/只读链接 50ms 双向同步、重置踢人、在线定位与 Web UI 热同步 |
| `verify_v3_collab_and_ux.py` | 零数据欢迎页、全景 LOD、级联删+Undo、CAS 安全撤销、30 人真实并发零干扰（T6）、双重启零丢失 |

---

## 三、版本演进里程碑（v1.0 → v7.5.48 / v1.3.62）

- **v1.2.1 – v1.2.5**：3 级智能缩放 LOD（<8% 全景鸟瞰 / 8–28% 摘要卡 / >28% 精细态）；双重启零数据丢失自更新；Web Hub + 50ms SSE 多人实时协同；智能后台表导入与 `📌` 防 VPN 锁地区保护；Windows Per-Monitor V2 HiDPI 渲染 + 免密协作/只读双分享链接。
- **v1.3.0 – v1.3.6（Spatial Studio & 高对比交互）**：Obsidian 暗黑点阵与陶瓷质感卡片；三档响应式顶栏防重叠；Web/桌面后台表上传安全合并；分层卡片显示注册日期与姓名徽章；全卡片暖橙搜索聚光灯；高对比电光蓝选中/整支子树/标签过滤高亮；左键多选 + 右键批量改备注/标签/地区。
- **v1.3.7 – v1.3.10（专属更新器与零丢失护盾）**：专属服务器免 Token 在线更新与 CI 自动发布；本地 `📌` 锁地区防覆盖与启动零点击扫描历史备份；日期搜索橙色高亮、左侧当日新人 TOP 3（付费优先）、置顶代理雷达；三层 Windows 文件锁自更新防护与失败阶段保留 UX；Web 端直接下载最新版 EXE。
- **v1.3.11（v7.4.7 60fps 流畅引擎）**：两阶段索引日期搜索 + IME 组合态保护、严格视口裁剪、零高斯模糊滤镜矢量阴影、rAF 合并平移缩放、双层离屏小地图与对象池层级标尺。
- **v1.3.12（v7.4.8 清爽树枝极简态）**：默认灰白 `#f3f4f6` 画布 +「清爽树枝」极简展开态、纯黑精确金额、矢量团队长奖章、翡翠绿直角圆角折线、智能鲜红备注 + 红底白字警示块、双击树枝无弹窗直编 + 61 枚 Solar Bold Duotone 矢量图标统一。
- **v1.3.13（v7.4.9 真 XMind 框内全字段直编 + 四重防覆盖上云）**：双击树枝原地编辑全字段、内嵌一键标红圆点、打字实时撑宽自动右推；建立「在线原子上云 + 断网 `pending_cloud_edits.json` 持久化补推 + 服务端互斥锁 `protectManualEditsOnBatchMerge` + 升级前自动落盘」四重防覆盖护盾。
- **v1.3.14（v7.5.0 纯 XMind 极速建树 + 拖拽实时蓝线预览 + 滚轮人体工学）**：全 4 种视图取消顶部 `#tab-quick-bar`，按 `Tab`/`Enter` 直接在新树枝蓝框内原地打字；左键长按拖拽 1:1 XMind 实时蓝线目标预览与循环红框拦截；单独滚轮上下平移、`Ctrl/Cmd + 滚轮` 缩放（1.5%–800%）。
- **v1.3.15（v7.5.1 多人并发字段级 CAS 安全撤销/重做）**：三端同构字段级 CAS + 活子节点阻删守护 + 调用前作用域快照 diff，按 `Ctrl+Z` 只撤回本人做错的字段。
- **v1.3.16（v7.5.2 分享链接永久自动热同步 + 并发体验加固 + XMind 高频提效）**：服务端 `POST /api/app/publish-web-ui` 零重启热加载与 SSE 平滑更新条、CI 三产物自动同步、同节点 `changedFields` 局部合并、拖放与直编期间远端 SSE 零打断、抽屉/批处理离线排队与同事一键定位、自由文字占位号转正/`Ctrl+C`/`Alt+R`/内置筛选/`Ctrl+0/1/=`/整支折叠展开/Toast 合并降噪。
- **v1.3.17（v7.5.3 红标外圈亮环 + 控制台默认收起 + 微信多行备注智能补录 + XMind 明黄搜索高亮）**：红标选中纯红底白字+外圈电光蓝亮环、左侧控制台默认收起为左上角药丸、内置双引擎微信/IM 多行客户备注智能粘贴补录器、清爽树枝 XMind 明黄搜索高亮。
- **v1.3.18（v7.5.4 折叠/展开树枝视角锚定）**：全 7 入口与 4 种视图单帧相机反向补偿，任意高倍缩放点击折叠/展开均以 `0px` 屏幕漂移原地完成。
- **v1.3.19（v7.5.5 折叠药丸改显团队有充值人数 + 默认自动隐藏非活跃会员并排除所有统计）**：展开极简 `−` 圆标、折叠自适应 `+N` 翡翠绿/石板灰药丸、每次启动默认自动隐藏长期未登录成员且零计入树状图所有指标（非破坏性、底栏一键临时切换、跨失联上级虚线无损桥接与搜索一键显露）。
- **v1.3.20（v7.5.6 30 人并发丝滑零卡顿零互扰引擎 + 双击直编框紧凑留白）**：Go 锁内零写盘 + WAL 崩溃日志 + 60ms 合并刷盘 + 单成员 RFC 1952 Gzip 缓存 + `compactResp` 增量协议 + 32 长连接池；前端 Presence `<0.1ms` 原位微更新零 SVG 重建 + 远端 0.00px 视口锚定 + 交互期延后 + 0ms 乐观即时上屏；双击直编框收紧至 `8–10px` 紧凑呼吸距。
- **v1.3.21（v7.5.7 彻底修复双击编辑树枝后点空白/退出屏幕自动右移）**：将 `getLayoutNodeAnchorPoint()` 水平基准统一改为节点稳定左起点 `node.x`，100%/195% 全流程实测 `tx` 漂移 `= 0.00px`。
- **v1.3.22（v7.5.8 XMind 自由主题 + 全窗口页面缩放彻底锁定）**：双击空白原地新建薄荷绿「自由主题」独立胶囊（`[#teal:自由主题@X,Y]` 零表结构破坏持久化、统计与 `refDate` 隔离、拖近树枝整支并入）；全窗口捕获期锁定 `Ctrl+滚轮`/`Ctrl+ +/-/0` 页面缩放 + Windows 启动自愈清理 WebView2 遗留 Host 缩放。
- **v1.3.23（v7.5.9 后台一键「登录启动同步」+ 自动导出 + 树状图自动核对补齐）**：纯 Go 标准库本地 CDP 驱动受控 Edge 独立 Profile，首次人工登录通过 Windows 原生 DPAPI 加密保存账号密码至本机（绝不明文落盘/不上传云端/不保存或绕过验证码），静默拦截最新 `.xlsx` 送入智能增量合并引擎。
- **v1.3.24（v7.5.10 RuoYi-Vue `TopNav` 自动菜单寻路 + 重置刷新 + 导出 + 人工确认闭环）**：登录后全自动依次点击顶部「用户会员」→ 左侧「用户管理」→「重置」刷新 →「导出」+ 35s 异步生成保护 → 前置聚焦脉冲高亮「确认增量合并」等待人工核对确认。
- **v1.3.25（v7.5.11 Windows Edge 单实例交接 CDP 零失手接管 + 真实首页点击顺序优化）**：4 层防交接启动引擎（优雅回收旧 CDP 同步窗、预分配调试端口 + 禁用 `msEdgeStartupBoost`、定向清理 `AdminSyncBrowserProfile` 孤儿进程并重试、`browserCDP.Done()` 真实监控），首页优先直点顶部「用户会员」。
- **v1.3.26（v7.5.12 导入全链路 7 项数据准确性严查修复 + 「导入前 vs 导入后」变化对比看板与常驻复盘）**：防「实名状态」误绑姓名、别名精度优先级选列、占位符/中文日期/`元`/`USDT` 兼容、UTC+8 对齐、老会员空白累计资金防清零/旧表登录时间防倒退/空白上级防清空、绿/橙/红体检状态条与高危刹车、4 列总盘对照表、逐人字段级新旧对照与合并后常驻定位条及可重开对比报告。
- **v1.3.27（v7.5.13 代理雷达三竖排 TOP 10 极简工作室重构 + 后台红标「首存」二阶段自动实抓）**：后台一键同步升级为双阶段联动——导出用户表后复用同一受控窗口自动执行顶部「资金管理」→ 左侧「充值管理」→「今日」→「刷新」（禁点重置）→ 翻页 + Element UI 固定列克隆 DOM 去重 → 精准统计红标「首存」实额并持久化至 `radar_analytics.json` + SSE 广播全员；代理雷达重塑为 3 竖排 × TOP 10 战力墙，融合 Motion.dev / Motion UI / Design Spells 双主题极简工作室界面与弹簧滑块/微交互。
- **v1.3.28（v7.5.14 清爽树枝彩色快捷标签即时显树与零冲突升级）**：在默认「清爽树枝」中将所有快捷标签与自定义 8 色标签即时显树，右键菜单点标签 0ms 即显树枝、菜单不关、FIFO 串行防冲突自动上云，通过 `isRedAlertBlockTag` 彻底解耦 `重点盯盘` 与整条纯红警示块 `红标`。
- **v1.3.29（v7.5.15 指定账号一键导出伞下团队明细：账号 + 可选充值 / 提款 / 存取差）**：支持四入口一键打开导出窗与模糊快搜切换；必选 `账号(手机号)` + 自由勾选充提存取差及 11 项扩展列 + 三档一键预设与偏好记忆；实时呈现全量伞下 vs 活跃双口径人数与 `BigInt` 精确合计预览；纯 JS 零依赖标准 OOXML `.xlsx`（账号 `inlineStr` 文本防科学计数、金额 `#,##0.00` 数值、冻结表头与精确合计行）、UTF-8 BOM `.csv` 与一键复制，桌面端走原生保存弹窗。
- **v1.3.30（v7.5.16 搜索指定账号右键「一键导出伞下」极速闭环 + 4 项热路径性能加固）**：搜索下拉列表 `#search-results` 原生支持鼠标右键弹出自定义业务菜单（`z-index: 95` 稳居下拉上方）+ 每行右侧「导出伞下」快捷胶囊 + 隐藏账号提示条右侧「直接导出伞下」（无需关闭全局活跃过滤）；画布右键菜单将 **`一键导出伞下（共 N 人）`**（含隐藏人数标注）置顶移至快捷标签面板上方，并新增多选多位团队长右键 **`一键导出所选 K 支伞下（去重共 N 人）`**（自动裁剪嵌套上下级、零重复汇总）；修复 Web 分享链接导出走 `!IS_WEB_SERVER` 直走 Blob 下载零 404；同步完成 4 项热路径性能加固与迈向 20 万–50 万树枝的三阶段渐进架构路线。
- **v1.3.31（v7.5.17 默认隐藏 `>7 天` 未登录只显近 7 天活跃数据 + 当天首存漏算全 6 项根因修复与一键「首存核对明细」审计弹窗）**：将默认启动/刷新非活跃隐藏窗口收紧为 **`>7天`**（侧栏保留 `7天 / 30天` 切换，与 30 天雷达诊断窗口解耦）；全面修复 Go Stage 2 异步切换条数、翻页误早退、`#F56C6C` 浅红/固定列合并、上级列串号与成功单白名单误杀 6 类漏算根因，前端走全量原始树唤醒归因 + 主表当日首充双向补齐（`主表补齐`）并上线一键 **`核对明细`** 审计弹窗。
- **v1.3.32（v7.5.18 当天首存树枝红色「首存」图标 + 搜索框输入「首存」秒查今日首存 + 跨零点自动过期取消）**：在「清爽树枝」行首为当天首存会员自动渲染纯矢量红底白字 `首存` 标（纯红 `红标` 块自动反白，0 滤镜 60fps、零写入原备注、HD PNG & 50ms SSE 实时同步）；搜索框输入 `首存` 秒列今日全名单（含核对明细、行内/右键导出伞下与沉睡唤醒显露提示）并自动展开明黄高亮；前后端统一北京时间 UTC+8 自然日口径并跨零点免刷新自动过期清零；修复 `#studio-header (z-index: 46)` 与 `#studio-banner-stack (z-index: 42)` 层叠遮挡。
- **v1.3.33（v7.5.19 默认隐藏 `>7 天` 未登录且过滤 `0` 资金会员 + 「垫资」全豁免显示 + 彻底修复「退出聚焦」不会恢复原展开树枝）**：每次启动/刷新默认仅显示近 7 天有登录且有任意资金记录的活跃会员，备注/标签含 `垫资` 全豁免强制显示；修复 `computeTreeLayout()` 作用域缓存与 `expandToDepth()` 聚焦隔离，首次进聚焦保存 `preFocusSnapshot` 退出时 1:1 精确还原展折态与小地图，支持 `Esc` 退出与 0 Emoji Solar 聚焦条。
- **v1.3.34（v7.5.20「当月团队现金王」精准重构 — 仅计人工标记「顶层」代理团队 + 后台本月充提实单 + 盈亏全览与核对明细）**：仅计人工标记「顶层」代理团队全量伞下（兼容 `📌 顶层 xxx` / 备注 / 右键紫色 `+顶层`、绕开 `>7天/0充` 隐藏防漏算、嵌套顶层总计去重）+ 三阶段后台同步自动抓本月充值与实提（导出优先/DOM 全翻页回退、提现严取实际到账金额、50ms SSE 同步）+ 一键导入上月末基线（0 改树 + 双源交叉核对）+ 全部顶层团盈亏全览与逐人充提核对弹窗。
- **v1.3.35（v7.5.21 彻底根治每次程序更新误报「未自动上云 / 含未保存内容」+ 静默无缝升级体验）**：消除云端自动保存态 `isDocDirty` 虚脏、更新前等待落盘并自动补推离线队列、为 `pre_update` 备份与 `PendingRecovery` 写入云端同步印记并校准本地镜像、重启静默直连零抖动轻提示，`/api/recovery/dismiss` 升级时间截断与候选 ID 持久静音（「采用服务器版本（不再提醒旧备份）」一次点选永不复弹）。
- **v1.3.36（v7.5.22 地区雷达「真实中国地图战略沙盘游戏」+ 树状图清爽树枝「当天首提」全链路）**：内嵌 Apache ECharts 4.9.0 开源标准中国 Albers 投影 34 省 + 367 真实地级市行政边界 + 南海诸岛九段线（100% 离线 0 外网/0 滤镜/0 Emoji/双主题/全屏大屏）、6 项 `/grill-me` 军阀/未充值兵力=0/国库=树现金流/双雄 45° 斜纹/红危城禁封王都/军阀大本营/双周期粮草口径、跨省血缘飞线 + 开疆回放 + 省→市飞镜下钻 + 迷雾海域一键归队光束 + 4 枚战略战旗 50ms SSE 多人同步 + 指挥卡 3 键出征与老甲板全兼容；以及 Go CDP Stage 2B 提现管理今日红标 `首提` 实抓 + 清爽树枝 1:1 鲜红圆角 `首提` 标 + 搜 `首提` 秒出回访名单 + `#radar-fw-audit-modal` 回访核对弹窗与北京零点自消。
- **v1.3.37（v7.5.23 彻底根治旧备份回魂弹窗与反向覆盖云端 `📌顶层` + 地区地图沙盘「呼吸感大减负」与「作战路线」军事作战要图渐变阔体倒钩进攻箭头）**：Go 后端全量截断前云端已同步水位线零点击自动退休老备份、`analyzeLocalAnnotationOverlay` 保护已锁 `📌` 与 `顶层` 防回滚、安全主按钮互换；地图主舞台视野 +62%、指挥卡/老甲板/回放条默认优雅收起、204px 2 行瘦身军阀榜、`显示选项 ▾`、微缩缩放卡、贪心 2D 防重叠文字引擎实现全国与地级市 0 重叠、第 5 视野 `作战路线` 军事作战要图阔体渐变倒钩进攻箭头。
- **v1.3.38（v7.5.24 地区雷达「2.5D 大战略中国地图沙盘」全面进化）**：Natural Earth 1:50m 真山脉 Albers WebP 浮雕（矢量国界裁切双主题零灰边）+ Natural Earth 1:10m 干流水系与湖泊 + 2.5D 大陆厚边台座与悬停浮起 + 全国第 4 级 2,842 真实区县边界 + 《三国志》连片疆域 PCA 书法水印 + 2× Canvas 60° 旋转战术雷达扫描 + 右上角「每日军情电报」6 类战报飞镜锁定 + 史诗开疆回放电影日期铭牌/纯 GPU `translateY+scaleX` 动态竞速榜/攻占星爆/一键 `2000×1752` 2× 战情海报 PNG + Go 静态 SPA Level-5 池化 Gzip。
- **v1.3.39（v7.5.25 后台一键同步「自动防残留 + 一键清理下载与缓存」硬盘瘦身升级）**：同步退出与取消升级为 4 次 × 200ms 退避重试删除 `removeDirWithRetry()` + 启动/同步前自动清扫陈旧孤儿 `mht_admin_dl_*` 临时目录；新增仅桌面端回环暴露的 `GET /api/admin-sync/storage-stats` & `POST /api/admin-sync/cleanup-cache` 严格白名单清理引擎（100% 保留 `admin_sync_cred.dat`、免登 `Cookies`/`Local Storage`、`backups/` 与 `WebView2Cache`）；前端 `#admin-sync-card` 实时显示体积徽标与一键清理并加固暗色画布下暖白弹窗文字对比度。
- **v1.3.40（v7.5.26 清爽树枝「只显只算有充提 + 人工编辑未充值分支永不自动隐藏且零干扰统计」精准升级）**：严格充提显示与统计口径（保留 7 天活跃窗口，排除纯余额/底仓 0 充提空号），所有人工编辑未充值树枝（含静默防误隐标记 `[#teal:人工留显]`）免除双重自动隐藏正常显示、贡献 `0 人 / ¥0.00` 且绝不推进 `refDate`，下级已充业绩照常穿透向上汇总，全树守恒且与地图沙盘国库 1:1 对齐。
- **v1.3.41（v7.5.27 大清 1820 全盛秋海棠 × 像素级县域 HiDPI 填色引擎 × 顶层军阀直推军团两级编制）**：扩展至 37 大疆域（现中国 34 省 + 外蒙古 22 盟/341 苏木 + 唐努乌梁海 19 区 + 外东北 5 区与库页岛主岛）× 395 盟市 × 3,367 县 + 96 河湖；上线 A1 星火主城落点像素级县域 HiDPI Canvas 渲染与 O(1) 像素拾取；上线 A3 顶层军阀 → 直推军团（`第1军团`...）+ `亲卫营（直属）` 两级军事编制与军阀/军团双视角色盘。
- **v1.3.42（v7.5.28 全链路 120Hz 丝滑流畅度引擎）**：地图沙盘移除 `willReadFrequently` 释放 Direct3D/ANGLE GPU 加速 + 预烘焙 `1500×1230` 裁切山脉浮雕 + 交互期纯 GPU `translate3d/scale` 零县域重绘→停稳 `75ms` 1:1 物理像素矢量锐化 + `~100ms` 滚轮轻惯性阻尼 + 纯内存 `Uint16Array(3,280,000)` 零 `getImageData` 拾取 + 交互期毛玻璃暂停 + 静止 FX 自动休眠 `0%`；树状图交互去模糊 + 双轨轻惯性滚轮阻尼 + 拖拽/框选 `rAF` 合并与 O(delta) 差量更新；顶部 4 视图 `rebuildDelta=0` 零重建瞬切、折叠老甲板真懒渲染与空闲分片预热 3,367 县域。
- **v1.3.43（v7.5.29「当月团队现金王」严格当前自然月重算 × 标记「顶层」全链路核对加固 · 零新增按钮）**：Go 4 层 `applyMonthFilterImpl` + `clickFinanceSearchQuery()` + `goToFirstPaginationPage()` + 4 级有序 `timeCol` 严排注册/登录时间 + 无「金额」后缀实提列与佣金出款白名单 + `SchemaVersion=2` 双边完整性守卫；前端共享严格自然月内核驱动代理雷达与大清地图「本月粮草」`0.00` 对齐 + 加固 `isTopAgencyMarkedRecord` 与零冗余核对明细。
- **v1.3.44（v7.5.30 全链路「充值 − 实际提款 = 真实存取差」深度审计加固 × 「当天首存」自动将注册时间更新为当天首存日期 · 零新增按钮）**：Go/前端/GAS/Python 四端 `int64`/`BigInt` 整分与表头对齐 + 显式 `0.00` 实提守卫 + 控制台单行双口径 + 抽屉全盘总差条 + `RAW_WITHDRAW_WITHOUT_ACTUAL` 高危红刹车 + 5 项 `0` 分差守恒门禁；三端同构北京时间当天首存自动更新 `regTime` 至当天首存日期（跨零点永久保留且次日防旧注册日回退、历史老客不变、零备注污染）。
- **v1.3.45（v7.5.31 代理雷达底部「当天顶层代理伞下报销餐费排行榜」· 6 项 `/grill-me` 决策全落地 · 树状图与搜索 100% 零侵入）**：Go 后台新增独立非阻断 Stage 4「资金管理 → 资金明细」双轨全词实抓 + 60 天整分持久化 + 50ms SSE 全员同步；前端在 `#view-radar` 最底部新增全宽暖琥珀排行卡 `#radar-meal-reimburse-section`（Solar `ic-meal` 0 Emoji / 0 滤镜），仅展示有报销顶层代理、全量原始树就近顶层 `0.00` 守恒、战力 ROI 对照、原地展开伞下明细、今日/本月与顶层/逐人切换、北京时间零点自消与历史回看，以及 `#radar-meal-audit-modal` 核对明细弹窗与离线导入（0 改树）。
- **v1.3.46（v7.5.32 代理雷达「报销餐费」提取准确性 10 项全链路兜底加固 × 核对明细透明诊断面板 × 暗色陶瓷弹窗高对比度修复）**：占位/批共享单号防误去重、Stage 4 轨道 A∪B 并集补全、`70s`/`120` 页、残留清理、Layer 3 双框日期、Vue 原始行直读穿透、分离式收支双列、核对明细透明诊断面板与暗色陶瓷弹窗高对比度。
- **v1.3.47（v7.5.33 报销餐费严格防多算精准修复 O1–O6 × 代理雷达底部「周末/法定节假日增值订单偷跟排查」）**：O1–O6 四端同构严格词典（仅认 `餐费` / `聚餐` / `餐+报销`，剥离 `套餐/餐饮有限公司/餐厅`，严排非报销业务类型/负扣款/`12.09` 伪日期，分钟桶去重与旧脏缓存自净化）；新增 Stage 5 内置 2025–2028 中国法定节假日日历与周六/周日判定，工作日 0ms 跳过、跨 TopNav 发现「增值订单」严格锁抓 `20:05`/`21:05`，全宽绯红双栏排查工作台支持白名单粘贴 0ms 实时预览 + 50ms SSE 全员同步 + 全量树交叉防冤枉 + `BigInt` 整分精准差集偷跟明细/顶层汇总/导出 `.xlsx`/离线导入 0 改树。
- **v1.3.48（v7.5.34 报销餐费错读会员余额列 5 层根治引擎 · 会计恒等式三端同构锁定）**：Layer 1 全表数值列会计恒等式求解器（$B_{\text{前}} \pm \Delta = B_{\text{后}}$ 单列/分离收支双列数学锁死真实变动列并永久封杀前后两列余额 + 行级余额减少扣款方向自证 + 双余额差值兜底）+ Layer 2 修复 `reMealAmtColEx` 放行非累计 `充值金额` 且全层级封杀无「余额」二字的余额同义列与 T1/T2/T3 严格互斥 + Layer 3 多数字单元格精准提取 + Layer 4–5 `SchemaVersion=2` / 绿色「账变方程锁定」徽章 / 完整时分 / `>¥10,000` 单笔告警与旧版余额错读缓存顶部琥珀重抓预警。
- **v1.3.49（v7.5.35 清爽树枝节点排版与长备注体验全面精修 · 方案 A 温润深酒红 × 0.2s 悬停速览卡 · 0 滤镜 120Hz）**：第一行四级 `<tspan>` 排版 + 精确金额展示（不缩写成 `万`）；渲染层无损解析器 `parseBranchRemarkDisplaySpec`（零篡改原 `m.note`）抽离 `男/女`+`微信:xxx` 元数据、自动折叠重复昵称、提炼 `垫资`/`已退`/`已核对` 信号；单 DOM 零模糊 GPU `0.2s` 悬停速览卡 `#branch-hover-peek`。
- **v1.3.50（v7.5.36 120Hz 极致丝滑滚轮平移缩放引擎 × 30 人零互扰并发升级 × 报销餐费严格 2 词精准校准与防 2× 双算）**：树状图 `#tree-viewport-g` CSS GPU `translate3d/scale` + 纯 GPU `#tree-minimap-vp-rect` + 对数光标锁死 `0.000px` 漂移 + `patchTreeViewportDom` 零破坏增量差量挂载 + 大清地图 `deltaY` 成比例微滑对数缩放；Go `O(1)` `recordIdx`/`O(depth)` 环检 + 独立 `collabSSEHTTPClient` + 前端 `tryFastPathRemotePatch` 屏外静默 0 重建 & 屏内单 `<g>` 手术刀替换 + 抽屉零重置；餐费严格 2 词（「聚餐报销」「餐费」`SchemaVersion=3`）+ 跨轨零 2× 双算 + `所属上级` 1× 归属 + `.xlsx` 核对导出。
- **v1.3.51（v7.5.37 根 `<svg>` 零 Layout 纯 GPU 合成代理引擎 · 彻底根治 50% 缩放过程中卡顿）**：交互滑行期冻结 `#tree-viewport-g` 仅动画独立提升的根 `<svg id="tree-svg">` 相对矩阵，实测 `CDP LayoutCount Delta === 0`、主线程提速 `8.5×–9.5×`、`overflow: visible` 零白边过扫、静态 `#tree-viewport-box` 测量与 `pointerdown` 零篡改落盘、小地图/列标尺/缩放比 3 处 HUD 零 Layout 改造与 `<70%` 精简过扫。
- **v1.3.52（v7.5.38 吸收 XMind 官方开源精华 ×「清爽树枝 2.0」极致视觉减负 · 方案 A+B 共存）**：去金额药丸框改纯字色精确数字 + 离线 `NeverMindNum` 12KB 数字字体 + 方案 A 左引线备注 + 方案 B `单行` 开关 + 语义圆点标签 + Snowbrush 三级渐细柔弧 + 静默 `(−)` + 零压字 `24px` 顶标尺 + 零依赖原生 `.xmind` 导出与 `XMindMark` 大纲复制。
- **v1.3.53（v7.5.39 清爽树枝全字段纯黑清晰排版 × XMind 官方原生功能 F1–F5 全套接入 · 默认全关闭按需开启）**：
  - **Part A（默认生效 · 方案 1A 全字段纯黑排版）**：地区、日期、姓名（`700 / 12.8px`）、年龄（放大至 `600 / 12.0px`）、手机号与搜索激活态文字全字段统一纯黑 `#000000`（暗色纯白 `#f8fafc`），清晰锐利。
  - **Part B（严格默认全关闭 `0/5`，按需勾选持久化）**：F1 彩线分团（所有标准与自定义代理线独立分色 + L0 左侧细彩条 + 文字保持纯黑 + `.xmind` `multi-line-colors`）；F2 顶层虚线围栏（相邻顶层自动增加呼吸距防碰撞）& 右侧 XMind 大括号 `BigInt` 精确汇总卡（自适应宽度、0 滤镜、支持 HD PNG & `.xmind` `boundaries`/`summaries`）；F3 跨分支虚弧关联线（静默 `[#teal:关联@TARGET|LABEL]` 零表结构破坏、50ms SSE 全员同步、`Ctrl+Z` 撤销、Go 合并防丢去重 & GAS 排除、`.xmind` `relationships`）；F4 底部顶层画布页签（距底栏 `8px` 洁净悬浮、Toast 自动抬升至 `112px` 不遮挡、一键聚焦/恢复）& 升级多页签 `.xmind` 工作簿（Sheet 1 全盘 + 每位顶层独立页签 + 原生 `markers`）；F5 零依赖双向 `.xmind`（`DecompressionStream('deflate-raw')` + Store）与 `XMindMark` 导入器（单步 `Ctrl+Z` 整批撤回）及 `Alt+1~5/0/C` 快捷键。
  - **并发与性能加固**：修复 `tryFastPathRemotePatch` 浅拷贝丢失非枚举 `BigInt` 金额字段并在 `buildBranchMemberSpec` 增设 `toCentsBig` 兜底；滑行后毛玻璃恢复微调至 `62ms`（`tau=22ms`）坚守全链路 `CDP LayoutDelta === 0` 与 `<220ms` 空闲门禁。
- **v1.3.54（v7.5.40 彻底修复「人工修改日期不生效」×「人工调上下级更新数据后回退」· 三端同构双静默系统锁）**：
  - **Part A（全入口人工改日期 0ms 生效 + 静默永久锁 `[#teal:锁日期]`）**：新增统一自然日期解析器（支持 `MM-DD`/`MM.DD`/`MM/DD`/`M月D日`/`YYYY-MM-DD` 与严格 `Date.UTC` 日历校验，非法如 `02-30` 红提示拦截）；打通清爽树枝双击直编、`Tab`/`Enter` 新建、占位号转正、右侧抽屉及卡片原位编辑，自动保存 `regTime`、刷新日期搜索索引、50ms SSE 全员同步并支持 `Ctrl+Z`；渲染层与首存对齐逻辑优先尊重 `[#teal:锁日期]`（即使命中今日首存也 100% 保持人工改定日期），前端 + Go + GAS 三端批量合并永不覆写。
  - **Part B（全入口人工调线永久防回退 `[#teal:锁上级]` + 导入默认保护现有上下级）**：拖拽挂接、抽屉改上级、卡片编辑、剪切粘贴、自由主题归队及删除上级直推上移全部自动打上静默 `[#teal:锁上级]`，三端权威拦截即使取消导入保护勾选也不回退；导入弹窗「保护现有上下级不被后台表覆盖」默认开启并记住偏好，一并护住升级前存量已调线成员（新会员与空白上级仍自动挂接）；抽屉仅在已锁成员单行展示精致翠绿 `已锁上级`/`已锁日期` 微标与一键 `解锁`（未锁定成员完全隐藏，0 界面杂物）。
  - **跨零点即时清标稳定性修复**：`checkBeijingMidnightRollover()` 传入 `{ forceRender: true }`，确保即便顶栏 `#search-input` 处于聚焦态也能在跨北京时间零点瞬间清空过期红标 `首存`/`首提`。
- **v1.3.55（v7.5.41 大清 1820 战略沙盘 2.0 · 方案 A 全套 G1–G6 · 默认 120Hz 零杂物）**：
  - **G1 视觉质感与实时活地图**：`renderSandboxCountyCanvasTo()` 叠加 EU4/HOI4 1.6px 领土发光边界（0 `<filter>`）；新增 3 套持久化舆图皮肤（`现代工作室` / `羊皮古舆图` / `暗夜赛博`）；大本营与军阀榜实时接入当日报销餐费 `犒赏` 徽章与周末增值订单异常警示；可选动态粮草补给光流（默认关闭守住静态全景 0% 空闲 CPU）。
  - **G2 大清动态封爵 × 12 枚功勋墙 × 37 省一统与蓝海探测**：军阀榜自动授爵（`摄政王`/`镇国公`/`辅国公`/`塞外先锋`/`闪击猛将`/`九州总督`/`慷慨大帅`/`铁血统帅`）；暖陶瓷 `#sandbox-empire-modal` 展示 12 枚纯矢量 Solar 勋章进度及未征服经济蓝海省清单（一键翡翠虚线高亮 + 直插 `开荒` 战旗）。
  - **G3 双雄争霸 1v1 PK + `2000×1400` 2× PK 海报 PNG**：支持任意两位军阀或两支直推军团 1v1 对决，地图暗化中立势力并点亮红/蓝疆域 + 45° 双色争夺斜纹 + 跨省兵锋箭头，纯矢量 6 轴雷达 + 6 项能量对比条，一键导出 `2000×1400` 2× Retina PK 战报海报。
  - **G4 HOI4 手绘协同作战箭头（30 人 50ms SSE 实时同步）**：左键拖拽实绘弯曲渐宽进攻箭头 + 战令气泡（红/蓝/绿/金 4 色），经 Go 后端 `setmapplan` 持久化 `radar_analytics.json`（`MapBattlePlans`，0 改 Excel 表结构）并 50ms SSE 全员实时同步，支持点击/右键单条撤除、一键清空与 2× 海报合入。
  - **G5 What-If 沙盘演习模拟器（100% 零篡改真实数据）**：纯内存 `simOverlay` 模拟增兵/加粮草或招安省内独立散兵，0ms 预览危城解围、疆域易主与排名跃升（`↑N`），退出即清零还原，`state.records` 字节级零改动。
  - **G6 《大清编年简讯》演义字幕 + 0KB 离线战鼓音效 + 搜地名毫秒飞镜**：回放/PK/演习/下令自动浮现演义简讯并智能避让右侧面板与底栏；纯 Web Audio 0KB 离线战鼓/玉磬/铜锣/竹简合成音效（默认静音）；内置搜索 37 省/395 市/3,367 县（含 `华阴`/`海参崴`/`库伦` 历史别名）与军阀，回车毫秒飞镜雷达锁定。
- **v1.3.56（v7.5.42 无限层级 `L13+` 根治 × 腾讯文档风 5 大「清爽 × 丝滑」基因方案 A × 11 项树状图深度 BUG 全清）**：
  - **无限层级 `L13` / `L15` / `L20+` 彻底根治（`BUG-D1/D2/D3`）**：重算保留期检测旧直推 `0` → 新直推 `>0` 原叶子自动加入 `expandedSet`；`state.currentLevel` 随新 `maxDepth` 自动向上跟进；合并新增与桥接断代祖先全自动展开；`summary.rawMaxDepth`/`deepestPhones`/`rawDeepestPhones` 驱动底栏可点 `最深L16` / `L12·原L15` 一键飞镜直达（遇隐藏深层自动显露并定位）。
  - **腾讯文档思维导图 5 大清爽丝滑基因（坚守 `CDP LayoutDelta === 0`）**：① 默认 1.25px 翠绿圆角直角共干折线（底栏 `#btn-branch-line-style` 与侧栏一键切换「折线 / 曲线」并持久化）；② 清爽树枝零点阵纯纸底（亮 `#f5f6f8` / 暗 `#111318`，卡片/分层保留原工作室点阵）；③ 画布双轴极细纯 GPU 滚动条（`#canvas-scroll-x` / `#canvas-scroll-y` 滑行期零 Layout，支持拖拽滑块/点击轨道）+ `Space + 左键` 拖拽平移（轻点仍折叠且不清空选中）；④ 小地图默认收起为底栏「导航」按钮（`minimapOpen: false` 持久化，停掉后台常驻重绘）；⑤ 清爽树枝顶栏/底栏去除重型 `backdrop-filter: blur(18px)` 停滚顿挫、`95ms` GPU 锐化（1,132 全展 `avgFrame 15.7ms` 反超上版）。
  - **11 项树状图深度 BUG 全清（`BUG-01`–`BUG-11`）**：修复 F3 定位对端 `ReferenceError`、F3 选点模式防误拖、30 人快通道 `tryFastPathRemotePatch` 同步搜索索引/自由主题坐标/F2 围栏外扩、F5 XMindMark 保留 `省·市` 中点与标准 `待补号_NNN`、1280px–1580px 底栏/小地图/脚标/F4 页签零重叠、`#studio-banner-stack`/`#multi-select-bar` 移至 `#tree-view-wrap` 标尺下方 0 裁切、F2 同代理线相邻围栏/汇总防撞及导出 SVG/PNG 补全 `待归属异常根` 分隔栏、F3 外侧清道走廊零压字、悬停浮卡叶子充/提双行精确彩字零省略号 & 已充自由主题告别 `提现0`、65% 低缩放原位直编 `0.15px` 对齐与零漂移、47% 紧凑标尺（`L0`/`L1`/`L2` 并显）与 `Alt+C` / `Alt+1~5` 修正。
- **v1.3.57（v7.5.43 腾讯文档级「零马赛克 HiDPI Canvas 2D 引擎 + ClearType SVG 无缝接力」· 方案 A · 彻底消灭 `< 28%` 灰黑砖块马赛克 × 全跨度 `10%→120%` `CDP LayoutDelta === 0`）**：
  - **HiDPI 零马赛克 Canvas 2D 引擎（`#tree-clean-canvas`）**：清爽树枝 `< 42%`（进 `<40%` / 退 `>=44%` 双向滞回，卡片/分层保留原逻辑）全面接入独立 GPU 提升的 `<canvas id="tree-clean-canvas">`（`200×140px` 过扫缓冲、严禁 `willReadFrequently`），彻底消灭 `< 28%` `overview` 灰黑砖块与 `summary` 大字白卡；100% 复用 `layout.nodes` / `node.branchSpec` / `layout.links` / F1–F3 零重复排版，采用颜色分桶批量绘线 + `>= 8.3%` 单调用 `_ccFlatIdText` 真绘抗锯齿微缩字形（8× 减少 Skia 字体切换，`< 8.3%` 极大全景呈精致蓝图微缩笔触），同步完整绘制纯红警示块、`首存`/`首提` 红标、团队长金点、深酒红备注、同事在线气泡与 `+N` 折叠药丸；实测 `8%–35%` 单帧仅 `1.6–8.0ms`、动态 SVG DOM 恒为 `0`。
  - **120Hz 零 Layout GPU 滑行 + 跨 `1.45× / 0.68×` 渐进高清重绘 + `0.000px` SVG 接力**：滚轮缩放与平移期仅动画 Canvas 的纯 GPU `translate3d + scale` 合成矩阵（0 白边、**LITERAL `CDP LayoutDelta === 0`**），跨越 `1.45× / 0.68×` 清晰度边界或 4 边过扫边缘时在 `rAF` 静默执行 `~2–4ms` 零 Layout 高清重绘（`10%→116%` 连续缩放自动 `+6` 次渐进锐化，永不发虚）；停稳 `>= 44%` 单帧静默挂载视口内轻量 ClearType SVG 并同帧隐藏 Canvas，实测 `dx = 0.000px, dy = 0.000px` 零闪烁接力。
  - **全景全套零阻塞数学拾取（`hitTestCleanBranchCanvas`）**：透明 `#tree-svg` 继续承接全部指针与滚轮事件，全景 Canvas 态无需 DOM 即可直接支持悬停 `0.2s` `#branch-hover-peek` 高清速览卡、单击选中与电光蓝血缘环、左键多选/框选实时重绘、右键业务菜单、实点 `+N` 药丸展开/收拢、点击 F3 关联药丸、搜索明黄高亮，以及双击成员自动飞镜 `100%` ClearType SVG 并开启原位直编（`lastRapidDblClickTs` 护盾阻断尾随原生 `dblclick` 误建自由主题）。
- **v1.3.58（v7.5.44 分享链接 IP 白名单访问控制 × 迪拜(`AE`) / 格鲁吉亚(`GE`) / 马来西亚(`MY`) 自动加白 × 3 级自动读取地址位置防误封）**：
  - **5 层全链路 IP 白名单访问控制（默认关闭零中断 + 管理员永久豁免）**：新增 `desktop_exe/share_ip_whitelist.go` 基于 `net/netip` 实现单 IP / CIDR 网段 / IP 范围 / 通配符 / 批量粘贴零分配规则引擎，严格读取真实 TCP `r.RemoteAddr`（免疫 `X-Forwarded-For` / `X-Real-IP` 伪造），覆盖 `/s/<token>`、`/`、`/api/share/redeem`、`verifySessionCookieEx`、`resolveRequestAuth`（`/api/*`、`/collab/events`、`/collab/op`）全 5 层；非白名单一律返回暖陶瓷 **HTTP 403「未授权访问」**，管理员 `role == "admin"` 永久豁免绝不自锁；`/collab/events` 与 `/collab/op` 在 `CollabHub.mu` 外执行 Geo 预解析，30 人并发 0 阻塞；移除自动加白 IP 自动写入 `DeniedEntries` 防重刷反弹并通过 `DisconnectUnauthorizedShareClients` 在 `<2s` 内 SSE 踢下线。
  - **迪拜（`AE`）/ 格鲁吉亚（`GE`）/ 马来西亚（`MY`）默认自动打开并持久化加白**：默认开启地区自动加白并预选 `AE`（默认阿联酋全境防运营商漂移，可选仅限迪拜市）、`GE`（严格 ISO `GE`，严排美国佐治亚州 `US-GA`）、`MY`（严格 ISO `MY`，严排新加坡/文莱）且支持扩展国家码；授权地区同事首次点击有效分享链接即直接打开并持久化入 `share_links.json`（`source: "auto_geo"` + 自动标注中文城市与运营商）。
  - **3 级自动读取地址位置防误封闭环**：① Tier 1（HTTP/HTTPS）：3 源 GeoIP 交叉核验（`ip-api.com` + `ipwho.is` + `geojs.io`）+ 7 天磁盘缓存 `ip_geo_detail_cache.json` + Singleflight 去重 + 本土运营商互证（Etisalat/du、MagtiCom/Silknet、Telekom Malaysia/Maxis/CelcomDigi/TIME/U Mobile，严排埃及 `Etisalat Misr`）；② Tier 2（HTTP/HTTPS 专治开 VPN 误封）：403 页展示真实 IP + 一键复制 + 自动识别中文位置/运营商 + 浏览器时区 + 「向管理员申请放行」→ 经 `BroadcastAdminEvent` 严格仅推管理员 50ms SSE 暖琥珀审批条 → 管理员点击「一键放行」→ 被拦截页每 2.5s 自动轮询免刷新直接进入实时工作台；③ Tier 3（HTTPS 可选）：浏览器物理 GPS + 服务端离线射线法多边形围栏（`POST /api/share/verify-location`），纯 HTTP 自动优雅隐藏。
- **v1.3.59（v7.5.45 桌面端壳核分离零重编 UI 热更新 × 4.5s 防白屏自动回滚 × 声明式后台同步规则热下发 × CI 三通道极速发布）**：
  - **阶段一 · 桌面端 EXE 壳核分离零重编热更与四重防变砖安全护盾**：新增 `desktop_exe/hot_ui.go`（`DesktopHotUI` 管理 `%AppData%/MemberHierarchyTree/ui_cache/` 原子落盘 `manifest.json`/`desktop_app.html`/`bad_sha.json`）与服务端 `GET /api/app/web-ui-manifest`、`GET /api/app/web-ui-bundle`（预压缩单成员 ~550KB Gzip），扩展 `POST /api/app/publish-web-ui` 支持 `X-Min-Shell-Version` 与 `X-Release-Notes-B64`；连云后及收到 50ms SSE `ui_updated` 时后台静默拉包并强制校验 SHA-256 + `isValidZeroDataWebUI` 零数据校验 + `minShellVersion <= shellVersion` 内核门禁 + 防降级 + 坏 SHA 黑名单；顶栏单行 `#web-ui-update-banner` 一键 **0.3 秒原地无感切换新版**（同一 EXE PID 零重启、免下载十几 MB、0 Windows 文件锁）；注入 4.5 秒防白屏启动看门狗（`window.__UI_BOOT_OK__` 在 `resetViewportToOrigin()` 后、联网前即刻确认避免离线误回滚，异常自动 `POST /api/ui-hot/rollback` 拉黑坏 SHA 并回退 EXE 内置原版），`...` 菜单仅热更态展示单行「回退内置原版界面」。
  - **阶段二 · 声明式后台同步规则 `sync_rules.json` 热下发（0 远程代码执行）**：新增 `desktop_exe/sync_rules.go` 与受控默认包 `rules/sync_rules.json`，纯数据 JSON 热分发餐费关键词与排除词、增值订单目标场次（`20:05`/`21:05`）、中国法定节假日增补与调休覆盖及 7 组 RuoYi 顶栏/侧栏菜单文字别名；服务端提供 `GET /api/app/sync-rules` 与管理员专属 `POST /api/app/publish-sync-rules`（落盘 `data/sync_rules.json` + 广播 50ms SSE `rules_updated`），桌面端自动拉取校验确定性规范 SHA-256 并持久化 `sync_rules_cache.json`，全链路接入 `storage.go`、`xlsx_io.go` 与 `admin_sync.go`（CDP 注入 `window.__MHT_SYNC_RULES__`）。
  - **GitHub Actions 三通道极速发布**：新增 Lane 1 `.github/workflows/hot-push-ui.yml`（`ui-v*` / `rules-v*` / 手动触发，~15–25s 0 Go 编译 0 服务端重启），升级 `.github/workflows/build-windows-exe.yml` 支持 Lane 2（`srv-v*` / `deploy_mode=server_only` ~50s 跳过 EXE）与 Lane 3（`v*` 全量），今后 >85% 日常改动免重编免重装。
- **v1.3.60（v7.5.46 全仓深度自查 37 项 BUG 全量清零 · 四大模块全面加固）**：
  - **模块 A（热更 UI / 声明式规则 / CI · 9 项）**：热下发 `sync_rules.json` 动态餐费词与第 3+ 增值场次（如 `22:05`）前后端全链路生效且防误归 `slot2105Orders`；手动回退携带 `blockSha: true` 拉黑防反弹；同版热更零误弹横幅；「检查更新」同步触发热更 UI 与热规则检查；`POST /api/app/publish-web-ui` 防降级安全排空请求体返回 HTTP `409 Conflict`；`bad_sha.json` 原子并发写入与三通道 CI 并发防交错加固。
  - **模块 B（树状图 / Canvas 2D / XMind / 小地图 / 滚动条 / 暗色 · 12 项）**：Canvas 2D 搜索命中标红节点切深墨字 `#141416`；滑行中途短右键即时清退 `viewport-interacting` 不冻屏；Canvas 态触发草稿自动升 100% Detail SVG；`mouseleave` 重置光标与悬停键；折线↔曲线即时刷新 `#level-ruler`；F4 页签切雷达隐藏且快路径切回树恢复；F3 关联线开关触发布局重算；小地图蓝框四边对称裁切；滚动条拖拽严格钳位世界边界；暗色 `color-scheme: dark` 与高对比紫/粉标签；裁剪不误清 `treeLayoutDirty` 与环路深度保护。
  - **模块 C（分享 IP 白名单 / GeoIP / 403 / 代理 · 7 项）**：规则规范化去重与移除自动加白即时防反弹踢线、GeoIP 3 源超时避抖与无锁预解析、375px 手机竖屏 403 按钮自适应折行 0 裁切、桌面代理收到 `401/403` 立刻止损不僵尸重连、暗色审批条高对比按钮与 `#share-link-modal` `Esc`/遮罩关闭。
  - **模块 D（代理雷达 / 大清地图 2.0 / 周末同步 · 9 项）**：大清地图 3 套皮肤（含天下军阀榜卡片/徽章/菜单）与亮/暗外壳 100% 隔离；1280×720 7 大 HUD（含紧凑单行 Sim Dock 与动态避让 Sim+Zoom 的 Chronicle Box）0 像素重叠；补齐离线 `w-64`/`h-2` 工具类与餐费核对弹窗 `.radar-audit-table` 实色表头 + `--surface-alt: #f3f2ec`；修复跨省今日首存错归因（直归实际所属军阀/军团）；演习同步镜像更新 `legionStats`、PK↔战区卡与演习↔回放严格互斥；只读访客零假保存绿条；PK 选人缓存与 2× 海报 `paint-order: stroke`；周末 Stage 5 跳过已 `.is-active` 顶栏菜单杜绝多余点击。
- **v1.3.61（v7.5.47 彻底根治「分享链接偶尔弹出输入团队访问口令」全 4 大根因 · Lane 2 `srv-v1.3.61` 热升免重装 EXE）**：
  - **`/s/<token>` 原地 HTTP `200 OK` 直接渲染工作台（彻底取消 `302` 跳转 `/`）**：地址栏、书签、历史记录、复制链接与日后任意时间刷新永久停留在 `/s/<token>`，彻底杜绝因 Cookie 到期刷新 `/` 而误入管理员口令页。
  - **30 天滑动自动续签 `mht_session` Cookie**：将原固定 7 天不续签会话升级为 30 天有效期（自动受链接 `ExpiresAt` 上限约束），在 `/`、`/collab/op`、`/api/share/info` 剩余 `<20 天` 时静默续期，日常使用者永不因 Cookie 过期掉线。
  - **100% 免 Cookie 双通道鉴权（专治微信 / 钉钉 / Telegram 内置浏览器、无痕模式与严格 Cookie 拦截）**：分享页注入 `window.__WEB_SHARE_TOKEN__`（管理员恒空），前端 `desktopApi` 自动带 `X-Share-Token` 头，SSE `/collab/events`、Excel `/api/export-xlsx` 与 EXE 下载 `/api/app/download` 自动附带 `?shareToken=`；`/auth/nickname` 与 `/api/server/invite-info` 补全双通道鉴权，Cookie 被彻底屏蔽时自动从 `localStorage['mht_web_nick']` 还原自定义昵称。
  - **旧书签裸根 `/` 零口令自愈 + 401 智能原地续签 + 全部安全红线 100% 保留**：有效分享访客持久化 `localStorage['mht_last_share_token']`，后续 Cookie 过期访问旧书签裸根 `/` 时 `renderLoginHTML()` 经限流保护 `/api/share/check-access` 校验 `tokenValid` 自动直进 `/s/<token>`（带 8s 防循环守卫；`/?admin=1` 与主动退出 `/?logged_out=1` 严格跳过）；主动退出、管理员重置与 IP 拦截自动清退记忆 Token，403 未授权页与链接失效页管理员入口统一指向 `/?admin=1`；IP 白名单 403、防反弹、管理员重置秒踢与只读权限 100% 严守。
- **v1.3.62（v7.5.48 人工拖动上下级关系 & 人工手动修改充值金额「更新永不覆盖」· 方案 A 三端同构静默「三锁」防覆盖护盾 · Lane 2 `srv-v1.3.62` 热升免重装 EXE）**：
  - **人工上下级锁 `[#teal:锁上级]` 堵死全部 3 处隐蔽漏口**：在原有左键拖拽（`reparentBranches`，成功提示语升级明确告知「已自动锁定上级，更新不覆盖」）、抽屉改上级、卡片编辑与自由主题归队基础上，补齐 `Tab`/`Enter` 指定上级新建实号成员（`commitInBranchDraft`）、占位号 `待补号_NNN` 转正实号（抽屉/直编双入口）、抽屉新增指定上级与微信多行批量建树指定推荐人全自动打锁，并在 Go 服务端 `restorePatch` 非撤回路径增加服务端兜底打锁；即使导入时取消勾选「保护现有上下级」，前端 + Go + GAS 三端依然 100% 锁定不回退。
  - **新增三端同构人工充值金额静默锁 `[#teal:锁充值]`（方案 A 严格保护）**：清爽树枝双击直编改 `充XXX`、右侧抽屉改 `field-deposit` / 新增填充值、卡片原位编辑改 `ie-deposit`、`Tab`/`Enter` 新建树枝带 `充XXX` 全 4 入口自动打上静默 `[#teal:锁充值]`（画布 0 多余标签、原备注 0 污染，Go 服务端 `updatemember` 同步兜底）；前端 `simulateMerge()` + Go 服务端 `protectManualEditsOnBatchMerge()` + GAS `Code.gs` 三端权威拦截后台表更大值、更小值与 `0` 值覆盖，并按锁定充值精确重算真实存取差。
  - **导入对比透明呈现 + 右侧抽屉一键解锁闭环**：导入预览汇总栏新增 `data-manual-deposit-protected` 与翠绿保护提示及逐人对照（`已锁 ¥X（后台表 ¥Y）`）；右侧抽屉在「充值金额」旁对齐呈现精致翠绿 `#drawer-deposit-lock-pill`（`已锁充值 · 解锁`，未锁成员完全隐藏零杂物），一键解锁后经 50ms SSE 同步全员（`tryFastPathRemotePatch` 同步刷新抽屉徽标）并支持 `Ctrl+Z`，下次导入即刻恢复跟随后台表。

---

## 四、不可违背的工程红线与设计规范

1. **零隐私与零凭证提交红线**：
   - `desktop_exe/assets/desktop_app.html` 在 Git 提交中必须保持 **零数据态**（`python3 build_frontend.py` 默认 `zero_data=True`，即 `window.__INITIAL_COMPACT__ = [];`）；仅在私有 Win64 CI 发布流程中显式传 `zero_data_desktop=False`；通过 `/api/app/publish-web-ui` 发布的 Web UI 同样强制校验 `window.__INITIAL_COMPACT__ = [];`。
   - 公开仓库 `member-hierarchy-tree-app` 及其 `MEMORY.md` 严禁出现任何客户真实数据、私服/后台 IP 或端口、Sheet ID、房间密钥或 Token；后台同步默认网址仅通过私有 CI 加密 Secrets 注入或用户本机 `config.json` 配置，账号密码仅用 Windows DPAPI 加密存本机，绝不落盘明文、绝不回传前端、绝不上传云端。
   - **桌面端热更 UI 与声明式规则安全红线**：桌面端热更 HTML 必须强制校验 SHA-256、`isValidZeroDataWebUI`（必须含 `window.__INITIAL_COMPACT__ = [];` 且 0 外链 `<script>`）、`minShellVersion <= shellVersion`、防降级及 `bad_sha.json` 黑名单；前端确认 `window.__UI_BOOT_OK__ = true` 必须在 `resetViewportToOrigin()` 后且**联网之前**执行（防止离线/慢网误触发 4.5s 防白屏看门狗回滚）；`/api/ui-hot/*` 与 `/api/sync-rules/*` 严禁暴露在 `web_server.go`，`POST /api/app/publish-sync-rules` 严格仅限管理员密钥且只接受纯声明式 JSON 数据（严禁下发可执行脚本、正则表达式执行代码或绕过验证码规则），`computeSyncRulesCanonicalSHA` 必须剥离易变 `UpdatedAt` 保证跨端确定性一致。
   - **分享链接免密持久体验与防欺骗安全红线**：`/s/<token>` 必须原地 HTTP `200 OK` 渲染（禁止 `302` 跳转回 `/` 导致书签与刷新丢失 Token），管理员会话 `window.__WEB_SHARE_TOKEN__` 必须恒为 `""`；`/api/share/check-access` 必须接入 `ws.limiter` 防暴力探测；主动退出（`/?logged_out=1`）、管理员重置链接与 IP 拦截必须立即清除 `localStorage['mht_last_share_token']`，`/?admin=1` 必须严格跳过裸根 `/` 自动恢复以便管理员随时登录；IP 白名单鉴权必须严格提取真实 TCP `r.RemoteAddr`（经 `netip.ParseAddr().Unmap()`），绝不可信任 `X-Forwarded-For` / `X-Real-IP`；管理员 `role == "admin"` 必须永久豁免防锁死；`BroadcastAdminEvent` 与 `buildShareInfoResponse` 返回的白名单规则/访客 IP/放行申请信息必须严格隔离仅限 `role == "admin"`（普通分享访客 0 泄漏）；`/collab/events` 与 `/collab/op` 的 GeoIP 网络预解析必须在 `CollabHub.mu` 外执行严守锁序（`CollabHub.mu` → `WebHubServer.shareMu`）；地区自动加白必须严格比对 ISO 国家码并排除美国佐治亚州 `US-GA`、新加坡 `SG`、文莱 `BN` 及埃及 `Etisalat Misr`；升级后主开关默认关闭（`Enabled: false`）零中断。
   - 验证码合规红线：后台登录页若存在验证码/动态口令，严禁自动填码、识别或绕过验证码；仅自动填充已保存账密并将焦点移至验证码框由用户人工完成。
   - 孤儿进程清理与缓存清理安全红线：`terminateOrphanAdminSyncBrowsers` 必须严格校验目标进程命令行包含完整隔离路径 `AdminSyncBrowserProfile`，绝不可终止用户的个人 Edge/Chrome 浏览器或主程序 `WebView2Cache`；`/api/admin-sync/storage-stats` 与 `/api/admin-sync/cleanup-cache` 严禁暴露在 `web_server.go`，路径清理必须做严格父目录边界校验与硬编码缓存白名单（只删 `mht_admin_dl_*` 非活跃临时目录与白名单浏览器缓存，绝不触碰 `admin_sync_cred.dat`、`Cookies`/`Local Storage`、`backups/` 安全备份或 `WebView2Cache`），且同步运行中（`m.active == true`）必须拒绝清理。
    - 导入数据防错、真实存取差（充值 − 实际提款）与当天首存对齐注册日红线：表头映射必须排除「实名状态/是否实名/实名认证/实名时间」等非姓名列、按别名精度优先级选列并保持四端统一 `实际提款金额`/`实际提款`/`实到金额`/`实出金额`/`个人实提`/`本人实提` 列映射（严禁使用宽泛裸 `实际` 或单字 `人`/`员` 排除规则以免误伤 `人民币`/`个人实提`/`本人实提`/`会员提现金额`）；源表仅含原始提现列缺实际提款列必须触发 `RAW_WITHDRAW_WITHOUT_ACTUAL` 红色高危刹车、绝不静默用原始提现代替实际提款；Go 后端与前端全程采用 `int64` / `BigInt` 整分计算确保 5 项存取差守恒差 `= 0` 分，提现订单显式实到 `0.00` 绝不回退成原始申请金额；老会员累计金额绝不可因空白或全零行清零、老会员 `lastLoginTime` 绝不可因旧表倒退、已有上级绝不可被空白上级列清空；**北京时间当天首存自动对齐 `regTime` 仅限当天首存（绝不溯及历史老客、绝不写入备注），对齐后跨零点永久保留且前端 + Go `protectManualEditsOnBatchMerge` + GAS `Code.gs` 三端严防次日旧注册日反向回退**；Stage 2 充值管理与 Stage 2B 提现管理当日红标抓取必须只点击「今日」+「刷新」（严禁误点「重置」）、单遍合并 Element UI 固定列去重、排除上级/代理列、提现严取实际到账金额（无任意列兜底）、成功白名单优先、按北京时间自然日口径计算并严格非阻断；Stage 3 本月充提采集必须严格非阻断、使用 4 层 `applyMonthFilterImpl` 并通过 `clickFinanceSearchQuery()` 优先点「搜索/查询」复位第 1 页（禁点重置）及 `goToFirstPaginationPage()` 防页码残留，4 级有序 `timeCol` 严格排除 `更新|注册|登录|登陆|首存|首提|绑定|修改|生日`、佣金出款白名单齐全、账号先经 `cleanPhoneKey` 还原科学计数法、`SchemaVersion=2` 双边完整性守卫防单边残缺覆写完整快照；前端「当月团队现金王」与地图沙盘「本月粮草」共用唯一严格当月内核（`resolveStrictMonthlyCashContext` + `computeStrictMemberMonthlyPoint`），地图沙盘严格 1:1 同步清爽树枝可见集合与 `paidOnlyCalc` 充提口径，天下总国库 === 清爽树枝总净现金流（`BigInt` 0.00 误差，贯穿全国/省/市/区县四级），伞下/战区明细导出 `.xlsx` 手机号强制 `t="inlineStr"` 文本、金额 `t="n"` 数值；桌面回环接口 `/api/save-export-file` 与 `/api/admin-sync/*` 绝不暴露在 `web_server.go`，前端必须以 `state.mode === 'desktop_exe' && !IS_WEB_SERVER` 严守。
2. **视觉与性能硬规范**：
   - 顶部工具栏、侧栏、底栏、小地图、聚焦条、代理雷达、地区地图沙盘（含军情电报/竞速榜/1v1 PK/功勋墙/演习底栏/战情海报）、首存/首提核对弹窗、当月充提核对弹窗、引导、撤销提示与协同 Toast 等 UI Chrome 保持 **Solar Bold Duotone SVG 矢量图标，0 卡通 Emoji**（仅保留语义地区锁图标 `📌`）。
   - 所有弹窗 `.modal-card`（含其内的 `#admin-sync-card`、`#sandbox-empire-modal`）与 `#canvas-context-menu`（`z-index: 95`）遵循统一暖陶瓷浅色纸面令牌域（`#faf9f5 → #efeee8` + `#141416` 深墨字），在亮/暗双画布主题下均须保证高对比度无暗底黑字或白底浅字冲突；`#studio-header` 保持 `z-index: 46`（严格高于画布与 `#studio-banner-stack: 42` 及 `#multi-select-bar: 44`，严格低于 `#edit-drawer: 48`、`.modal-backdrop: 65`、`#app-toast: 88` 与 `#canvas-context-menu: 95`）。
   - **120Hz 全链路渲染与 GPU 合成硬规范**：
     - 实时画布与地图沙盘 SVG 保持 **0 个 `[filter]` 高斯模糊元素**；`#region-sandbox-county-canvas` 严禁开启 `{ willReadFrequently: true }`（必须保持 Direct3D/ANGLE GPU 硬件加速），地形浮雕通过预烘焙 `_sandboxClippedReliefCanvas` 避免每帧国界 `clip()`，拖拽/滚轮/飞镜交互期严格走纯 GPU `translate3d + scale` 零县域重绘并在停稳 `75ms` 后自动 1:1 物理像素矢量锐化；县域拾取必须走纯内存 `Uint16Array(3,280,000)` 严禁在 `mousemove` 中调用 `getImageData()`，视口 rect 缓存必须监听 `ResizeObserver` / `scroll` / `mouseenter` / 全屏切换自动失效；悬浮简报卡走 `rAF` 合并 + 差量 `innerHTML` + GPU `translate3d`（零 `backdrop-filter`）；静态全景下 FX Canvas 必须按需休眠（`sb.fxRaf = 0`，`showSupplyFlow`/`pkMode`/`drawPlanMode` 全部默认关闭）并在交互/悬停/回放/告警/PK/手绘作战线时即时唤醒；
     - 树状图 `body.viewport-interacting` 与地图 `#region-sandbox-stage.sb-interacting` 交互期必须暂停全部顶栏/侧栏/底栏/悬浮面板的 `backdrop-filter`（含 `.studio-glass-island`、`#studio-inspector-card`、`#btn-inspector-expand`、`#tree-minimap-toggle-btn`）并配不透明磨砂底色防闪烁；树状图滚轮轻惯性采用「目标 `state.viewport` 即时落定 + 渲染视口 `_treeVisualVp` `τ=20ms` 指数追随」双轨设计（拖拽/折叠/直编/`prefers-reduced-motion` `0.00px` 直达），节点拖拽与框选均须 `rAF` 合并（松手前强制刷平）+ O(delta) 差量框选；滚动中视口裁剪迟滞放宽至 `Math.min(340, 42% vh) / 26%` 并在停稳 `140ms` 精确补齐；小地图纯标量比对零分配；
     - **清爽树枝零马赛克 HiDPI Canvas 2D 引擎红线（`#tree-clean-canvas`）**：清爽树枝 `< 42%`（进 `<40%` / 退 `>=44%` 双向滞回）强制由 GPU 硬件加速的 `#tree-clean-canvas`（`200×140px` 过扫缓冲、严禁 `{ willReadFrequently: true }`）直接绘制真实折线/文字/红块与红标，严禁退回 `< 28%` 灰黑 `overview` 砖块或 `summary` 摘要白卡；`38%` 以下第一行身份字串必须经单调用 `sp._ccFlatIdText` 批绘降低 Skia 字体切换，`>= 8.3%` 持续保持真绘抗锯齿微缩字形；跨 `1.45× / 0.68×` 或四边过扫边缘时仅以零 Layout Canvas 重绘维持锐利；进入 Canvas 态及 `commitTreeGpuProxyNow()` 在 `!_treeGlideRaf` 时必须同步 `_treeVisualVp` 确保数学拾取 `hitTestCleanBranchCanvas` 与视觉画面 `0.000px` 严格对齐；全景双击自动飞镜 `100%` 直编时必须写入 `lastRapidDblClickTs` 阻断尾随原生 `dblclick` 误建自由主题；
     - `switchView('tree')` 必须通过 `state.treeDomDirty` / `state.treeLayoutDirty` 在干净态跳过整树 SVG 重建（`rebuildDelta=0`）；地区雷达老甲板在折叠态必须真懒渲染，首屏闲置 `1.2s` 经 `requestIdleCallback` 分片预热 3,367 县域 `Path2D`；`recomputeAndRenderAll()` 热路径严禁全量重建 `#parent-options-datalist` 与 `#known-regions-datalist`（均须聚焦/右键懒刷新），折叠态侧栏延后/合并内部榜单与下拉刷新；
     - 地图堡垒/战旗/大本营缩放下限须允许低至 `0.05` 以适配四级区县 `k=10..22` 高倍视角；清爽树枝红 `首存` / `首提` 标与彩色胶囊均须纯矢量 `<rect>` + `<text>`（0 滤镜）并完整计入 `textStartX`/`line1EndX`/`contentRightX`/`w` 保证并排零重叠；字体保持 `text-rendering: auto` 以适配 Windows ClearType HiDPI 锐度；`renderTreeSvg(false)` 视口裁剪严禁置脏 `minimapBaseDirty`，但一旦 `isLastLayoutScopeStale()` 检测到聚焦/代理线作用域切换必须强制重算布局并置脏 `minimapBaseDirty = true`；超过 3,000 节点全景 `overview` LOD 必须启用裁剪与采样防 SVG DOM 爆炸；雷达进度条、滑块与地图 Bar Chart Race 竞速榜动画严格使用纯 GPU `transform`/`opacity`（`translateY` + `scaleX`，严禁动画 `width`/`height`），并完整遵循 `prefers-reduced-motion`；合并后树状图顶部 `#new-branch-nav-bar` 必须严格限定在 `activeView === 'tree'` 显示，切到代理雷达/地区雷达/大纲时自动隐藏绝不遮挡顶栏控制台；**`openEditDrawer()` 打开时必须自动将抽屉内容区复位至 `scrollTop = 0` 并折叠高级时间栏**。
   - 整条纯红警示块判定必须严格使用 `isRedAlertBlockTag(t)`（仅命中 `[#red:红标]`），绝不可将 `[#red:重点盯盘]` 或自定义红色业务标签误判为整条红块或在取消红标/双击直编时误删；**静默防误隐系统标记 `[#teal:人工留显]` 必须由 `getNonRegionTags()` 过滤绝不渲染为可见标签胶囊，同时在 `preserveOrStripFloatingTag()`、`mergeNoteWithIpRegionJs()` 与 Go `collab_hub.go` 合并中自动保留，绝不污染人工备注**。
   - HTTP Gzip 响应必须输出 **单成员 RFC 1952 Gzip 流**（缓存态静态 SPA HTML 使用池化 level-5 `gzipChunksHTML` 保障 `<35%` 压缩比与移动端轻快加载，热路径 JSON API 使用 `BestSpeed`；严禁拼接多成员 gzip 块避免 Chromium/Edge 截断 `<body>`）。
   - 视口锚点 `getLayoutNodeAnchorPoint()` 水平坐标必须锁定在节点稳定**左起点 `node.x`**，确保进出直编、实时增删彩色标签撑宽/缩窄与折叠展开全程 `0.00px` 横向零漂移；**自由主题拖拽停放**（`moveFloatingTopicPosition`）必须传 `{ skipAnchor: true }`。
   - 必须保持 `window` 捕获阶段全局 `wheel`/`gesture`/`keydown(Ctrl+ +/-/0)` 浏览器页面缩放拦截，以及 Windows 启动前 `resetStaleWebView2HostZoom()` 自愈清理，永久杜绝任何状态下顶栏/侧栏/底栏跟随放大。
3. **四重数据安全、零覆盖护盾、无感更新与 30 人级零互扰协作**：
   - 所有人工编辑在线必须原子落盘服务端（WAL + 合并刷盘，更新走 `changedFields` 字段级局部合并），断网必须写入 `pending_cloud_edits.json`（含 `isNew` / `regTime`），联网或软件升级重启后在 Pass 0 自动字段级合并补推；右键快捷标签快速连点必须通过 FIFO 串行链 `ctxTagCommitChain` 逐一安全落盘绝不吞点击；红标首存、红标首提、本月充提实单、月基线快照、地图省/市/县三级战略战旗与 HOI4 手绘协同作战箭头同步均必须通过 `collabDispatchMutation('syncfirstdeposits' | 'syncfirstwithdraws' | 'syncmonthlycash' | 'synccashbaseline' | 'setmapflag' | 'setmapplan', ...)` 同时兼容桌面代理模式与 Web 服务端模式。
   - **在线更新防误报 & 零旧备份回魂与反向覆盖护盾**：云端已实时同步态下 `saveArtifactLocalStorage()`/`markDocDirty()`/`flushPendingCloudEdits()` 严禁将 `isDocDirty` 置为 `true`；`pre_update` 备份与 `PendingRecovery` 必须携带 `CloudSynced/CloudUrl/CloudVersion`，同时在 `config.json` 持久化 `LastCloudSyncedUpdateAt`；`computeLatestCloudSyncedCutoff()` 必须在 12 条列表截断前扫描全量备份取最高云端同步水位线，Pass 2 自动以 `max(dismissedBackupCutoffAt, latestCloudSyncedAt)` 零点击永久退休早于最近云端更新的旧备份；`analyzeLocalAnnotationOverlay()` 历史扫描绝不覆盖云端已锁定 `📌` 地区或抹除 `顶层` 标记，命中云端更新记录（`cloudProvablyNewerOnRecord`）直接跳过绝不回滚旧姓名/旧标签/旧备注；历史弹窗主按钮永远突出最安全的「采用服务器版本（不再提醒旧备份）」，并支持单调推进 `dismissBeforeSavedAt`。
   - 后台表导入与服务端并发合并绝不可覆盖人工 `📌` 锁地区、姓名、红标/彩色标签、人工备注、自由文字分支、自由主题定位标签 `[#teal:自由主题@X,Y]`、跨分支关联 `[#teal:关联@TARGET|LABEL]`、静默防误隐标记 `[#teal:人工留显]`、静默人工上级锁 `[#teal:锁上级]`、静默人工日期锁 `[#teal:锁日期]` 及静默人工充值锁 `[#teal:锁充值]`，并在云端合并后用服务端权威保护结果校准本地状态与镜像。
   - 多人协同下的撤销/重做必须严格遵循 **字段级 CAS + 活子节点守护 + 服务端原子终裁**；Presence 变更必须原位微更新绝不重建整树 SVG；远端更新必须携带视口锚点补偿确保 `0px` 跳屏。
   - **清爽树枝默认「近 7 天有登录 + 只显/只算充提 + 人工编辑未充值树枝永不自动隐藏且零统计贡献」必须严格保持纯视图投影（非破坏性）**：`DEFAULT_HIDE_INACTIVE_DAYS = 7`、`DEFAULT_HIDE_REQUIRE_FUND = true` 与 30 天雷达诊断窗口 `LOGIN_ACTIVE_WINDOW = 30` 必须保持彻底解耦；`computeThreeLens()` 必须同步暴露 `_hiddenInactiveSet`、`hiddenInactive30dSet`、`visibleAttachedCount`、`manualUnpaidKeptCount` 与 `paidOnlyCalc`，其内读取今日首存/今日首提手机号必须直接读 `state.radarAnalytics` 严禁递归调用缓存函数；**未并入的自由主题、自动占位分支以及人工编辑的未充值树枝均严禁推进统计基准日 `refDate`**，且全树始终满足 `totalMembers + manualUnpaidKeptCount + hiddenInactiveCount === totalRawMembers`。
4. **跨会话记忆强制规范**：
   - 每次任务开始前读取 `MEMORY.md`；每次更新发版后同步刷新私有与公开 `MEMORY.md`、执行零隐私扫描并推送至公开仓库，同时向用户提供公开记忆链接。

---

## 五、常用构建、测试与发版命令

```bash
# 1. 编译离线大清 1820 全盛秋海棠 37 大疆域 × 3,367 县地图双资产并重建前端三件套（desktop_app.html 保持 zero_data=True；纯 UI 热推可用 --zero-data-only）
python3 scripts/build_china_sandbox_map.py && python3 build_frontend.py

# 2. Go 桌面端与协同服务端单元测试（含 Win64 交叉编译、热更 UI 与声明式规则、IP 白名单、手绘作战线、三锁防覆盖护盾、会计恒等式、清理安全、Gzip 压测门禁与全量 -race 竞态检测）
(cd desktop_exe && GOOS=windows GOARCH=amd64 CGO_ENABLED=0 go build -o /dev/null . && go test -count=1 ./... && go test -race -count=1 ./...)

# 3. Google Apps Script V8 25 项引擎测试
node tests/test_code_gs.mjs

# 4. 全套 Playwright 端到端 & 2x Retina 视觉/人工拖拽上级与手改充值锁/分享链接零口令根治/37项深查修复/零重编热更UI与声明式规则/IP白名单/零马赛克Canvas/无限层级L13+/地图2.0/人工双锁/XMind F1-F5/清爽树枝2.0/零Layout GPU/30人并发/餐费严格2词/增值订单/真实存取差/当天首存/当月现金王/像素县级/安全清理回归门禁（34 套）
python3 verify_v7_5_48_parent_and_deposit_locks.py
python3 verify_v7_5_47_share_link_no_password_prompt.py
python3 verify_v7_5_46_deep_bug_fixes.py
python3 verify_v7_5_45_hot_ui_and_sync_rules.py
python3 verify_v7_5_44_share_ip_whitelist.py
python3 verify_v7_5_43_zero_mosaic_canvas_zoom.py
python3 verify_v7_5_42_l13_tencent_and_bugs.py
python3 verify_v7_5_41_map_gamification.py
python3 verify_v7_5_40_manual_parent_and_date_locks.py
python3 verify_v7_5_39_black_font_and_xmind_native.py
python3 verify_v7_5_38_ultra_clean_branch.py
python3 verify_v7_5_37_zero_layout_gpu_zoom.py
python3 verify_v7_5_36_silky_30user_and_meal_strict.py
python3 verify_v7_5_35_clean_branch_polish.py
python3 verify_v7_5_34_meal_equation_guard.py
python3 verify_v7_5_33_meal_precision_and_value_order.py
python3 verify_v7_5_32_meal_reimburse_accuracy.py
python3 verify_v7_5_31_meal_reimburse_leaderboard.py
python3 verify_v7_4_8_clean_branch.py
python3 verify_v7_4_7_fluidity_perf.py   # 120Hz 性能门禁建议独占单跑
python3 verify_v7_5_9_admin_auto_sync_e2e.py
python3 verify_v7_5_22_region_map_sandbox.py
python3 verify_v7_5_22_today_first_withdraw.py
python3 verify_v7_5_21_clean_update_sync.py
python3 verify_v7_5_20_monthly_top_team_cash.py
python3 verify_v7_studio_ui.py
python3 verify_v7_5_13_radar_3col_first_deposit.py
python3 verify_v7_5_15_subtree_account_export.py
python3 verify_v7_5_14_branch_quick_tags.py
python3 verify_v7_5_12_import_audit_diff.py
python3 verify_v6_3_internal_ux_icons_tour.py
python3 verify_v6_2_share_link_and_hidpi.py
python3 verify_v3_collab_and_ux.py
python3 verify_v7_4_9_cloud_autosave_e2e.py

# 5. 三通道极速发布（按改动类型选最小通道，告别「改一行就全量重编重装 EXE」）
# Lane 1A（~15-25s，0 Go编译 / 0 服务端重启 / 0 EXE弹窗）：纯前端 UI/CSS/JS 热更新
git tag ui-v1.3.63 && git push origin ui-v1.3.63
# Lane 1B（~15s，0 Go编译 / 0 服务端重启）：声明式后台同步规则 rules/sync_rules.json 热下发
git tag rules-v2026.12.27 && git push origin rules-v2026.12.27
# Lane 2（~50s，跳过 EXE 编译）：仅服务端 Go 逻辑热升 + 同步前端 UI
git tag -a srv-v1.3.62 -m "Server + Hot UI v1.3.62 (v7.5.48)" && git push origin main --follow-tags
# Lane 3（完整 3 通道：Win64 EXE + Linux 服务端 + 热更 UI）：仅底层 Windows 原生壳改动
git tag -a v1.3.60 -m "Release v1.3.60 (v7.5.46)" && git push origin main --follow-tags
```

---

## 六、已验证用户核心交互偏好与中长期扩展规划

- **人工拖动上下级关系 & 人工手动修改充值金额「更新永不覆盖」（方案 A 严格静默锁 + 抽屉一键解锁）**：无论是左键拖拽换上级、`Tab`/`Enter` 新建、占位号转正、抽屉新增还是微信批量建树，全部自动写入静默 `[#teal:锁上级]` 并在前端/Go/GAS 三端免疫后台表覆盖（即使取消勾选导入保护框）；无论在清爽树枝双击直编、右侧抽屉、卡片原位编辑还是 `Tab` 新建中手动修改充值金额（调高、调低或改零），全部自动写入静默 `[#teal:锁充值]`（画布 0 多余胶囊、原备注 0 污染），后续导入后台表绝不覆盖人工值（免疫更大/更小/零值），同时在导入对比预览透明列出 `已锁 ¥X（后台表 ¥Y）`；右侧抽屉在「所属上级」「充值金额」「注册日期」旁仅对已锁成员呈现精致翠绿「已锁 · 解锁」微标，点击一键解锁即可随时恢复跟随后台表并 50ms SSE 同步全员。

- **分享链接永久免弹团队访问口令（原地 `/s/<token>` + 30 天滑动续签 + 免 Cookie 双通道 + 旧书签裸根自愈）**：同事打开有效分享链接绝不允许因为 7 天 Cookie 过期、收藏/历史记录保存了裸根 `/`、或微信/钉钉/无痕浏览器拦截 Cookie 而突然弹出要求输入管理员「团队访问口令」；`/s/<token>` 原地返回 HTTP 200 保持完整链接不跳转、30 天 Cookie 活跃自动无感续签、彻底屏蔽 Cookie 时自动走 `X-Share-Token` / `?shareToken=` 完整支持协同编辑/改昵称/SSE/导出表/下桌面端，旧书签打开裸根 `/` 自动无缝跳回 `/s/<token>` 直进工作台；同时 100% 严守 IP 白名单（403 未授权）、管理员重置秒踢、只读只看权限与主动退出（`/?logged_out=1`）隔离，管理员访问 `/?admin=1` 随时可口令登录。

- **桌面端壳核分离零重编热更新 × 声明式规则热下发 × CI 三通道极速发布（默认优先免重编免重启）**：装完 `v1.3.59` 底座壳后，所有纯界面/排版/配色/搜索/地图/雷达/快捷键更新走 **Lane 1 (`ui-v*`)** 15–25 秒推送，桌面端 EXE 与分享链接经 50ms SSE 静默拉取校验，点击顶栏单行提示 **0.3 秒免重启原地切换新版**（0 文件锁、4.5 秒防白屏看门狗自动回退保底、更多菜单热更态提供单行「回退内置原版界面」）；所有餐费关键词/排除词、增值订单场次、中国法定节假日增补/调休、7 组 RuoYi 菜单文字别名调整直接改 `rules/sync_rules.json` 走 **Lane 1 (`rules-v*`)** 15 秒推送静默生效；仅服务端改动走 **Lane 2 (`srv-v*`)** 50 秒不打扰桌面端重装；仅底层 Windows 原生壳改动才走 **Lane 3 (`v*`)** 重编 EXE。

- **分享链接 IP 白名单 × 迪拜 / 格鲁吉亚 / 马来西亚自动加白 × 3 级自动读取位置防误封**：支持管理员在「分享链接」弹窗内一键启用 IP 白名单（升级默认关闭零中断，管理员永久豁免防锁死）；开启后仅白名单 IP 持有效分享链接可访问，非白名单一律提示 **HTTP 403「未授权访问」**；迪拜/阿联酋（`AE`）、格鲁吉亚（`GE`，严排美国佐治亚州 `US-GA`）、马来西亚（`MY`，严排新加坡/文莱）网络访问自动打开并持久化加入白名单；为彻底防止误封，内置 3 源地理库交叉核验 + 本土运营商互证 + 列表/403 页自动显示中文归属地址与运营商 + 403 页展示浏览器时区并提供「向管理员申请放行」50ms SSE 专属审批条（管理员点「一键放行」后被拦截同事页免刷新自动进入），并预留 HTTPS 离线多边形物理 GPS 围栏可选增强；移除自动加白 IP 自动防反弹并 `<2s` 实时踢下线。

- **腾讯文档级「零马赛克全景放大缩小丝滑体验」（清爽树枝方案 A · 彻底告别 `< 28%` 灰块马赛克）**：清爽树枝在 `< 42%` 全景视图中严禁退化为黑灰马赛克砖块或大字摘要白卡，统一由硬件加速 HiDPI Canvas 2D 引擎直接渲染真实的翠绿直角折线、抗锯齿微缩文字（直降 `8.3%`）、鲜红告警块、`首存`/`首提` 红标与 F1–F3 辅助层；连续 `Ctrl+滚轮` 从 `10%` 丝滑放大至 `120%` 全程保持 `CDP LayoutDelta === 0`，跨 `1.45× / 0.68×` 自动零 Layout 无感高清重绘不发虚，停稳 `>= 44%` 以 `0.000px` 零闪烁接力高清 ClearType SVG；全景态直接支持悬停 `0.2s` 速览卡、单击、多选框选、右键菜单、点击 `+N` 药丸、搜索明黄高亮与双击自动飞镜 `100%` 直编。

- **无限层级 `L13` / `L15` / `L20+` 无上限显露 × 腾讯文档风清爽丝滑树状图（方案 A 默认）**：严禁存在任何 `L12` 硬上限或叶子变父节点后漏展开/层数不跟进盲区；底栏常驻可点 **`最深L16` / `L12·原L15`** 一键飞镜直达徽章（若更深层因 `隐>7天/0充` 被隐藏，点击即显露并定位）；清爽树枝默认采用 **腾讯文档风 1.25px 翠绿圆角直角共干折线**（底栏与侧栏支持一键切回「柔和曲线」并持久化）+ **零点阵纯纸底画布**（亮 `#f5f6f8` / 暗 `#111318`，卡片/分层模式保留原工作室点阵）+ **画布双轴极细纯 GPU 滚动条**（底部水平 + 右侧垂直，坚守 `CDP LayoutDelta === 0`）& **`Space + 左键` 拖拽平移**（轻点 Space 仍折叠/展开且松手不清空选中）+ **小地图默认收起为底栏「导航」按钮**（0 遮挡右下视野、停掉后台重绘，点击随时开合持久化）+ 去除清爽树枝顶栏/底栏重型 `backdrop-filter: blur(18px)` 停滚顿挫。

- **大清 1820 战略沙盘 2.0（默认 120Hz 零杂物 · 一键进出 6 大战略互动玩法）**：全景默认保持呼吸感零杂物与 FX 空闲休眠（`fxRafActive=false`），支持一键切换 3 套持久化舆图皮肤（`现代工作室` / `羊皮古舆图` / `暗夜赛博`）与 EU4 势力轮廓增强、大本营实时显示当日报销餐费 `犒赏` 微标与周末偷跟警示；军阀榜自动授爵（`摄政王`/`镇国公`/`辅国公`/`塞外先锋`/`闪击猛将`/`九州总督`/`慷慨大帅`/`铁血统帅`）并可打开暖陶瓷功勋墙查看 12 枚纯矢量成就勋章与 37 省一统/蓝海拓荒雷达；支持 **双雄争霸 1v1 PK**（聚光蓝/红疆域 + 6 轴纯矢量雷达 + 一键导出 `2000×1400` 2× PK 海报 PNG）、**HOI4 手绘协同作战箭头**（左键拖拽画箭头 + 战令 50ms SSE 全员同步，0 改 Excel）、**What-If 沙盘演习模拟器**（危城解围/排名跃升推演，退出 100% 还原零改真实树数据），以及 **《大清编年简讯》演义字幕 + 0KB 离线战鼓音效 + 搜 37 省/395 市/3,367 县（含 `华阴`/`海参崴`/`库伦` 别名）毫秒飞镜**。

- **人工修改日期立刻生效并永久防覆盖 × 人工调整上下级更新数据永不回退（双静默系统锁 · 随时可一键解锁）**：在清爽树枝双击直编、`Tab`/`Enter` 新建、右侧编辑抽屉或卡片原位编辑中，直接把日期改为 `12-08`、`12.08`、`12/08`、`12月8日`、`2026-12-08` 必须 **0ms 立刻生效**、保留原时分秒、搜新日期秒命中、50ms 同步全员并自动打上静默 `[#teal:锁日期]`（画布 0 多余胶囊、原备注 0 污染；**即使命中当天首存也 100% 优先显示并保持人工改定日期**，输错如 `02-30` 红提示拦截绝不静默丢弃）；任意入口人工调整上下级（拖拽/抽屉/卡片/剪切粘贴/自由主题归队/删上级上移）自动打上静默 `[#teal:锁上级]` 三端权威拦截，同时导入后台表「保护现有上下级不被后台表覆盖」默认勾选并记住偏好，升级前存量已调线老成员亦 100% 纹丝不动（仅新会员与空白上级按后台表自动挂接）；右侧抽屉仅对已锁成员单行展示翠绿 `已锁上级`/`已锁日期` 微标与一键 `解锁` 按钮，未锁定成员 0 界面杂物。
- **清爽树枝全字段纯黑清晰排版（默认生效）× XMind 官方原生功能 F1–F5（严格默认全关闭 · 按需开启）**：清爽树枝第一行地区、日期、姓名（`700 / 12.8px`）、年龄（`600 / 12.0px`）、手机号必须全部采用纯黑 `#000000`（暗色画布纯白 `#f8fafc`），杜绝浅灰模糊感；所有 XMind 高级视觉增强层（F1 彩线分团、F2 顶层虚线围栏与右侧大括号 `BigInt` 精确汇总、F3 跨分支关联线 50ms SSE 全员同步、F4 底部顶层画布页签）在全新启动时必须严格默认关闭（`0/5` 零画面杂物），由用户在左侧控制台按需勾选启用并本地记住偏好；同时默认享有多页签原生 `.xmind` 工作簿导出（含 `markers`/`summaries`/`boundaries`/`relationships`/`multi-line-colors`）、右键双向 `.xmind`/`XMindMark` 导入（支持单步 `Ctrl+Z` 撤回）及 `Alt+1~5/0/C` 高频快捷键。
- **「清爽树枝 2.0」极净无框呼吸排版（方案 A 默认 + 方案 B 单行共存）× 原生 `.xmind` / `XMindMark` / `NeverMindNum` 生态互通**：彻底去除金额描边药丸盒与无信息量的 `提现0`，仅用紧凑高辨识纯字色精确数字（`充5000` 翠绿 / `提6160` 深酒红 / `提800` 石板灰，绝不缩写成 `万`、保留完整小数）配离线内嵌 `NeverMindNum`（SIL OFL-1.1 12KB）锐利数字子集字体；方案 A（默认）彻底去除长备注大红卡片底框与内嵌子胶囊，改为左侧 `1.7px` 柔细引线 + 浅色行内元数据（`女 · 微信:兰姐 · 垫资`）+ 深酒红正文（`#881337`/`#fda4af`，上限 2 行，节点高度立省 ~33%，原 `m.note` 零篡改）；底栏 **`单行`** 按钮与侧栏复选框一键切换方案 B（全树 `23.9px` 等高单行，长备注收为尾部 `备注` 微标，单击 `0.00px` 原位直编、悬停 `0.2s` 浮卡阅 100% 全文，`localStorage` 持久化）；非红标行快捷标签与 `顶层` 采用 `6px` 语义圆点 + 彩字（纯红 `红标` 块自动反白高对比微胶囊）；Snowbrush 三级渐细柔弧贝塞尔曲线（`1.65→1.2→1.05px`）+ 跨分支呼吸距 + 静默隐藏展开态 `(−)`（悬停/选中浮现，`0.00px` 左端锚定）+ `24px` 零压字顶标尺与暖白 `#fafaf9` / 暗色 `#121418` 纸感底纹；并支持侧栏与右键一键导出标准 `.xmind` 文件（正版 XMind 直接打开，含标签/备注/红标/自由主题）与一键复制 `XMindMark` 缩进大纲发微信群。
- **120Hz 零 Layout 根 `<svg>` 纯 GPU 滚轮缩放与 30 人同时在线零卡顿零互扰**：树状图交互滑行期冻结内层 `<g id="tree-viewport-g">`，仅动画独立提升的根 `<svg id="tree-svg">` 相对合成矩阵（`CDP LayoutCount Delta === 0`、主线程提速 8.5×–9.5×、零 DirectWrite 中文字形缓存穿透）并配合 `overflow: visible` 零白边过扫、解耦 `62ms` 毛玻璃恢复（有齿滚轮 `tau=22ms`）/ `150ms` 跨滚轮齿隙持有与同帧 `0.012px` 1:1 ClearType 锐化落盘、`0.000px` 对数光标锁死、小地图/列标尺/缩放比 3 处 HUD 零 Layout 改造、`<70%` 自适应精简过扫与零破坏增量差量挂载（放大 `rebuildDelta=0`、深度平移保留屏内节点 DOM 身份）；大清 1820 地图沙盘滚轮按 `deltaY` 成比例微滑对数缩放并在停稳 `32ms` 锐化；30 人并发下 Go 服务端走 `O(1)` 索引与独立 SSE 连接池，前端走 `tryFastPathRemotePatch` 屏外静默 0 重建 + 屏内单 `<g>` 手术刀替换（含完整非枚举 `BigInt` 金融字段拷贝防丢金额）、同事改他人绝不重置已打开右侧抽屉的滚动位置与折叠高级栏、右键菜单与搜索聚焦期间自动暂存远端结构变更并在关闭后无缝合入。

- **代理雷达底部「周末 / 法定节假日增值订单偷跟排查」（周六/周日/中国法定节假日 · 20:05 & 21:05 锁场 · 粘贴白名单秒算偷跟）**：仅在周六、周日及中国国务院法定节假日自动开启 Stage 5 采集（工作日 0ms 自动跳过，亦支持勾选「今日工作日临时加场强制采集」）；后台跨 TopNav 全菜单动态定位「增值订单」，严格只抓目标日结束时间为 **`20:05:xx`** 与 **`21:05:xx`** 的有效订单；在代理雷达最底部（餐费榜下方）全宽绯红陶瓷双栏工作台中，左侧直接整段粘贴微信/Excel 符合条件可跟单手机号自动提取去重并 0ms 零失焦实时预览，保存后 50ms SSE 全员同步（重抓订单绝不清空已存白名单，更新白名单绝不覆盖已抓订单）；右侧 `BigInt` 整分精准算出未在白名单内的偷跟账号与偷跟金额（通过全量树交叉识别 `phone/account/userId/脱敏号` 绝不冤枉合规用户），支持 `全部 / 20:05 / 21:05` 场次切换、`偷跟明细 / 顶层汇总` 展开、点击直达树枝、一键复制、标准防科学计数 `.xlsx` 导出、核对明细弹窗、工作日自动回显最近周末快照及离线 `.xlsx/.csv` 导入（0 改树）。
- **代理雷达底部「当天顶层代理伞下报销餐费排行榜」（严格 2 词「聚餐报销」「餐费」× 仅认「金额」列 × 跨轨零 2× 双算 × 所属上级归属 × 一键导出 `.xlsx` · 树状图与搜索 100% 原样不动）**：后台一键同步自动进入 `资金管理 → 资金明细`（独立 `70s` / `120` 页 100% 非阻断，`SchemaVersion=3`），三端同构严格锁定仅识别 **`备注`** 列精确命中 **`聚餐报销`** 与 **`餐费`** 两词（严拒裸 `聚餐` 如 `首次聚餐分享奖励`、严拒松散 `餐+报销`、严拒关键词仅在变动类型列），通过 Tier 0 精准 `^金额$` + `+600` 会计恒等式（$B_{\text{前}} \pm \Delta = B_{\text{后}}$）数学锁死真实「金额」列并永久封杀前后余额列，严禁将任何负额/余额减少/扣费/红冲/退单翻正；跨轨单号键与分钟指纹键交叉去重彻底消除轨道 A∪B 2× 重复统计；以 **`用户名`** 作为申请报销人、**`所属上级`** 作为推荐人（申请人不在树时自动经 `所属上级` 1× 归属最近顶层代理并标注 **`经所属上级归属`**），排行榜仅展示当天有报销顶层代理且严格 `0.00` 守恒（零双算、隐藏下级不漏算），支持原地展开 **`伞下明细`**（展示 `所属上级` 并支持点击直达树枝/定位上级）、核对明细透明诊断弹窗（完整 `YYYY-MM-DD HH:MM`、`用户名`/`所属上级` 列、绿色「账变方程锁定」徽章与 **`一键导出核对 (.xlsx)`**）及离线导入 `.xlsx/.csv`（0 改树）；清爽树枝画布与顶栏搜索框 100% 零侵入。
- **全链路「充值 − 实际提款 = 真实存取差」零偏差（绝不用含手续费原始提现冒充实提 · 活跃/全盘双口径透明对照）**：Go 后端与前端全程以 `int64` / `BigInt` 整分计算真实存取差，确保 5 项守恒不变量分文不差；提现采集严禁裸 `实际` 误匹配或显式 `0.00` 实提误回退成原始申请金额，导表缺少实际提款列时直接亮红刹车阻断；控制台主值保持与清爽树枝 & 地图国库 1:1 同步（`活跃存取差(实提)`）并在副行单行清晰对照 `全盘 ±¥XXX`（全量态切 `全盘存取差(实提)`），右侧抽屉同步呈现个人 `真实存取差（充值 − 实际提款）`、手续费差额提示与全盘真实团队汇总。
- **「当天首存」自动将注册时间更新为当天首存日期（方便复盘查看 · 仅限北京时间当天首存 · 跨零点永久保留 · 次日防回退）**：凡昨天或更早注册但**今天（北京时间）完成首存充值**的成员（例如 `12-07` 注册、`12-08` 首存），在后台表导入合并、右侧抽屉或框内直编 `0 → >0` 时，系统自动将其注册时间同步更新为当天首存日期，清爽树枝即时由 `12-07` 刷新为 `12-08` 且搜 `12-08` 即可命中；零备注污染、零新增按钮、不追溯改动历史老会员、支持 `Ctrl+Z` 一键还原与 50ms SSE 全员同步；跨零点红标 `首存` 照常过期取消但对齐后的 `12-08` 永久保留，次日导入后台表仍显示旧注册日 `12-07` 时前后端三端严防回退。
- **「当月团队现金王」严格当前自然月精确统计 × 标记「顶层」全链路核对（零新增按钮）**：严格只统计当前北京时间自然月（本月 1 号至今日）的真实充值与实际提现（包含 `0` 充高提佣金团长及老会员当月复充与提现），绝不允许历史累计、月中旧快照或跨月订单混入，也绝不允许单边残缺抓取覆写已有完整双边实单；后台自动抓取通过 4 层本月筛选 + 优先点「搜索/查询」复位第 1 页 + 4 级有序时间列严排 `注册时间`/`登录时间` + 无「金额」后缀实提列与佣金出款白名单实现零漏抓；与地区雷达地图沙盘「本月粮草」共享唯一当月内核 `0.00` 对齐；保持现有界面清爽简洁零新增按钮，点开既有「核对明细」即可复核全部标记「顶层」团长的层级与标记来源，并聚焦当月真实动账成员（含 `团长` / `0充提佣` / `隐>7天/0充` 标识，自动滤除 `¥0` 历史冗余行）。
- **全链路 120Hz 丝滑流畅体验（「极速轻惯性阻尼」手感，零画质妥协、零精度漂移）**：地区雷达大清像素地图在拖拽、滚轮缩放、飞镜与滑过区县时必须像 Apple/Google 地图般纯 GPU 满帧跟手，停稳 `75ms` 内自动 1:1 矢量锐化（支持 `22×` 县界特写），静态全景时后台零空转；树状图滚轮平移与 `Ctrl+滚轮` 缩放配备 `~100ms` 极速轻惯性阻尼平滑停靠，同时左键拖拽、折叠/展开与双击直编严守 `0.00px` 即时精准锚定（开启 `prefers-reduced-motion` 自动切零惯性直达）；顶部 4 视图来回切换必须零重建瞬切无停顿。
- **地区雷达「大清 1820 全盛秋海棠 × 像素级县域填色 × 顶层代理直推军团」**：版图包含现中国 34 省 + 外蒙古（22 盟/341 苏木）+ 唐努乌梁海 + 外东北（海参崴/海兰泡/毕罗比詹/伯力/庙街与库页岛主岛）无缝山河水系；默认以 **县级像素级 HiDPI 光栅填色（A1 星火主城落点）** 取代粗放整省铺色——精确到县直染该县、仅到省/市精确落点核心主城区绝不涂满整省（`显示选项 ▾` 可选切 `省市浅染全辖区`），支持最高 `22×` 县界特写与 O(1) 单像素县域拾取；顶层代理旗下**带团队直推**自动建制为独立**直推军团**（`第1军团`、`第2军团`...，单人直推与主帅归入 `亲卫营（直属）`），默认全国全景按「军阀主色系 + 军团深浅梯度」填色，点击军阀展开旗下军团或切 **`军团视角`** 瞬间切换各军团高对比宝石独立战色与县对县军团进攻箭头、军团电报及军团动态竞速榜。

- **清爽树枝「只显示、只计算有充值/实提的数据 + 人工编辑的未充值树枝永不自动隐藏仍正常显示」**：默认保留近 7 天活跃登录过滤（侧栏可切 `7天 / 30天`、底栏 `隐>7天/0充 (N)` 一键临时看全量），但显示与全部统计（L0 总人数、`teamSize`、净现金流/存取差、余额、底仓、总资产、地图沙盘国库）严格只计入**有真实充值或实际提现（`deposit > 0` 或 `actualWithdraw > 0` 或今日红标首存/首提）**的成员，自动滤除未动账的纯余额/底仓空号；**凡人工编辑过的未充值树枝（真实姓名、`📌` 人工锁地区、业务/红标/顶层标签、备注/年龄/`垫资`、`待补号_*`、自由主题及人工 `Tab`/抽屉新建或拖放的纯 11 位未充手机号）均免受 `0充提` 与 `>N天未登录` 双重自动隐藏，始终正常显示在树上，但贡献 `0 人 / ¥0.00` 且绝不拉偏数据集基准日 `refDate`，其伞下已充下级业绩照常穿透向上汇总**。
- **后台一键同步杜绝硬盘越用越满、提供可视化的「清理下载与缓存」且保留免登状态**：导出临时表格同步后自动带重试回收并定期自动清扫孤儿目录；「一键登录后台并自动导出核对补齐」卡片常驻 **`清理下载与缓存`** 按钮与实时占用体积徽标（`2.4 MB` → `已清空`），点击一键清空残留导出表与专属同步浏览器网页/JS/GPU 缓存，**100% 保留已保存加密账密与免登 Cookie**，绝不误删安全备份与个人日常浏览器数据。
- **地区雷达地图沙盘兼具「2.5D 真山脉地形与四级区县精致度」+「军事战略游戏趣味感」+「呼吸感零重叠」**：100% 离线呈现 Natural Earth 真山脉高程浮雕（亮/暗双主题矢量国界裁切无灰边）、85 处江河湖泊与 2.5D 大陆厚边台座；支持全国 → 34 省 → 367 地级市 → 2,842 真实区县/县级市四级飞镜下钻（四级智能归属 `陕西·华阴→渭南·华阴市`、`0.00` 国库一致、三步 `Esc` 平滑退镜、区县级 0 重叠避让与县级 50ms SSE 战旗）；叠加《三国志》风格连片疆域 PCA 倾斜书法水印、2× Canvas 60° 旋转战术雷达扫描、右上角可收折「每日军情电报」6 类战报点击飞镜锁定、史诗开疆回放（电影日期铭牌 + 纯 GPU `translateY+scaleX` 动态竞速榜 + 攻占星爆）与一键 `2000×1752` 2× 战情海报 PNG 导出；同时保持呼吸感大视野、5 视野（含 `作战路线` 渐变阔体倒钩进攻箭头）与全层级 0 文字重叠。
- **地区雷达升级「真实中国地图战略沙盘游戏」（清爽树枝为准 + 顶层军阀 + 未充值不计兵力 + 现金流即国库粮草）**：真实开源中国地图（34 省 + 367 真实地级市下钻 + 南海诸岛九段线，100% 离线 0 滤镜双主题 + 右上一键全屏战情大屏）；树状图备注/标签含 `顶层` 即独立成一支军阀（无顶层归中性石板灰「独立散兵」）；全部统计以清爽树枝可见数据为唯一基准，未充值人员不计入战斗兵力，净现金流即国库金额/粮草且天下总国库与清爽树枝总净现金流零误差；双雄争夺省显 45° 双色斜纹 + `争夺`，亏空省自动挂红 `危城` 且禁封王都，军阀核心城自动插 `大本营`；支持总国库 ↔ 本月粮草双周期、5 套战术视野、跨省血缘阔体箭头 + 「开疆拓土」时间轴回放、左下迷雾海域一键同上级归队发射翡翠金光束、4 枚战略战旗 50ms 多人同步与战区指挥卡 3 键出征（树上高亮/聚焦主帅/导出明细）。
- **树状图清爽树枝同步显当天「首提」红标 + 搜「首提」秒出回访名单**：与「首存」同级对称——后台一键同步进入提现管理自动顺手抓完今日全部红标 `首提`（全翻页、固定列去重、严取实际到账金额），树枝行首挂 1:1 鲜红圆角 `首提` 标（与 `首存` 并排零重叠，红标块自动反白），顶栏搜 `首提`/`今日首提` 秒列名单并明黄高亮展开，支持回访核对弹窗、50ms SSE 全员同步与北京时间零点自动清零。
- **在线更新无感静默、彻底根治老旧备份回魂弹窗与反向覆盖云端 `📌顶层` 标注（同时 100% 零丢数）**：日常云端同步态更新后重启静默直连服务器并仅给单条轻提示；全量截断前云端已同步水位线自动零点击永久退休早于最近一次云端同步升级的存量老备份，绝不再出现升级后翻出旧备份打扰；即便旧版直升触发历史恢复，对比引擎也严守绝不拿旧普通 `📌` 反向覆盖云端已升级的 `📌顶层` 或回滚已清姓名/已删标签，且默认高亮最安全的「采用服务器版本（不再提醒旧备份）」；真正断网离线编辑与纯本地模式仍 100% 自动保护与无损补传。
- **「退出聚焦」必须精确恢复进入聚焦前的展开/折叠状态（绝不卡死残枝、也不强行炸开手动折叠分支）**：默认全展开状态进入任意团队长聚焦后，点击「退出聚焦」/ 面包屑「全表」/ 按 `Esc` 必须瞬间 100% 恢复全树所有分支与完整小地图；若进入前手动折叠了某些分支，退出后精准保持原折叠态，且在聚焦内切 L2 层级绝不破坏外部树枝状态。
- **当天首存树枝挂鲜红「首存」图标 + 搜「首存」秒出全员 + 过今天零点自动取消**：树状图上一眼就能看到今天哪些树枝是首存客户（行首醒目红底白字 `首存` 图标，红标警示块自动反白不撞色，不污染原始备注），在搜索框里直接输入 `首存` 立即弹出今天所有首存账号并自动展开明黄高亮树枝（附一键 `核对明细` 与 `导出伞下`）；严格按北京时间自然日生效，过了今天零点即使软件通宵开着也自动取消全部红标与搜索结果，绝不残留昨日数据。
- **当天首存统计必须 100% 精准零漏算且可一键对账**：后台二阶段抓取必须完整翻完当日全部页、识别含浅红 `#F56C6C` 与 Element UI 固定列在内的所有红标「首存」单、防上级号串号与「超时补单成功」误杀；前端必须走全量原始树归因防沉睡唤醒漏算，并通过 `主表补齐` 双向兜底；随时可点 **`核对明细`** 查看完整逐人首存清单、翻页完整度、跳过非成功单原因、切换对比「红标 + 主表补齐 / 仅看后台红标」口径，并点击任意人员自动显露直达树枝。
- **搜索指定账号 → 右键「一键导出伞下」（支持可选充提存取差与多选合并去重）**：在顶栏搜索任意账号或姓名，支持在 **搜索下拉结果行直接右键**、点击行内 **「导出伞下」** 胶囊、命中隐藏账号时免切全局过滤直接点 **「直接导出伞下」**，以及在画布右键任意账号/只读节点/L0 代理线顶部置顶点击 **`一键导出伞下（共 N 人）`**；框选多位团队长右键支持 **`一键导出所选 K 支伞下（去重共 N 人）`**。必选账号并自由勾选充值/提款/存取差与 11 项扩展列，自动记住勾选偏好，`.xlsx` 强制文本手机号防科学计数法 + 原生数值金额 + 精确合计行。
- **几十万树枝规模化架构路线（待成员量破万前立项）**：当前单文件 `.xlsx` + 全量 JSON + SVG 架构经 `v7.5.16` 阶段 1 热路径加固后可轻松支撑至 `1.5~2 万` 树枝；后期突破万级迈向 `20~50 万` 树枝时，按「阶段 2（SQLite WAL 主库 + Y-区间空间索引 + Canvas 2D/SVG 混合渲染 + 默认智能折叠）→ 阶段 3（L0–L2 骨架按需同步 + IndexedDB 版本增量 + 服务端 SQLite FTS5 搜索 + Web Worker 脏祖先增量计算 + Go `io.Pipe` 流式 `.xlsx` 导出）」平滑升级，同样保持 60fps 丝滑手感。
- **清爽树枝打快捷标签必须所见即所得、点击即显树枝**：右键任意节点点击 `+核心团队长` / `+顶层` / `+重点盯盘` / `+待跟进` / `+已核对` 或回车新增自定义 8 色标签，必须 **0ms 直接在清爽树枝上弹出醒目高对比彩色圆角胶囊**并立即上云保存、菜单不关方便连点多选、直接点空白关菜单绝不丢弃；`重点盯盘` 与整条纯红警示块（`红标`）彻底解耦互不冲突、取消红标或双击直编绝不误删彩色标签，且纯红块上彩色标签自动切为高反差白底胶囊清晰可读。
- **代理战力雷达三竖排 + 极简工作室高级质感**：代理雷达必须优先展示「当天拉新冠军」（充值/首存人数绝对优先 + 首存实额），并以 3 竖排呈现「当天拉新冠军 / 当月团队现金王（全量人工标记顶层团盈亏全览）/ 最近 30 天团队现金增长非常慢的团队」；后台同步导出用户表后自动进入资金管理完成「今日红标首存」与「本月充值/本月实提」三阶段实抓并全员实时共享；界面风格参考 Motion.dev / Motion UI / Design Spells 的暗/亮双主题极简工作室质感与丝滑微交互（弹簧滑块、聚光边框微光、滚动数字、复制秒变对勾），同时 100% 保持「清爽树枝」画布与框内直编手感不变。
- **导入数据必须严谨准确且前后变化一目了然**：导入合并前优先呈现绿/橙/红「数据体检状态条 + 列映射核对 + 导入前后总盘对照表 + 逐人字段级新旧对照标签页与秒搜」；遇累计金额下降或旧表倒灌等高危异常自动刹车暂停免确认合并；合并后无论有无新增分支都在树状图画布顶部常驻本次变化汇总定位条（切至雷达/大纲视图时自动隐藏绝不遮挡），并支持随时点「查看变化对比」复盘完整报告与点击直达树枝。
- **后台一键「登录启动同步」省心安全**：入口放在顶栏「导入后台表」弹窗最顶部、更多菜单第一项与左侧控制台；4 层防交接 CDP 通道自动处理残留同步窗绝不干扰个人日常浏览器；首次人工登录成功后本机 DPAPI 加密记住账号密码并持久保留登录态，遇验证码框自动填账密直指验证码框人机接力；登录就绪后全自动依次执行「用户会员 → 用户管理 → 重置 → 导出」、「资金管理 → 充值管理 → 今日 → 刷新 → 红标首存抓取」及「充值管理(本月) + 提现管理(本月) 实单汇总」，完成后回传树状图弹窗前置聚焦高亮等待人工点「确认增量合并」。
- **自由主题随手记录、随时并入**：双击画布空白区域原地新建柔和薄荷绿「自由主题」独立胶囊，不属于任何人也不干扰任何统计；可挂下级、可左键拖到任意空白处停放（主树画面不动），需要归队时直接左键拖到任意树枝/代理线松开即可整支并入并滚算团队，且 `Ctrl+Z` 可一键还原。
- **永不意外放大工具栏**：任何时候（包括双击正在编辑树枝时）按 `Ctrl + 滚轮` 或 `Ctrl + +/-/0` 都只缩放画布与当前编辑框本身，顶部工具栏、底栏与侧栏永远固定 100% 大小绝不跟随放大。
- **30 人同时在线依然丝滑流畅、互不打扰**：同事点选绝不引发自己的画布卡顿或重建；同事在上方增删分支绝不让眼前树枝跳屏；打字、滚轮、拖拽、框选绝不被远端消息打断；按 `Enter` 编辑瞬间生效零等待感。
- **双击框内直编紧凑清爽且全程零漂移**：树枝框内直编时文字末尾与右侧标红圆点 `🔴` 保持约 `8–10px` 紧凑呼吸距；双击打开、点击空白退出、按 `Esc` 取消或改长/改短文字保存，屏幕均 `0.00px` 原地纹丝不动绝不右移/左移。
- **折叠一眼看清团队有充值人数**：分支展开态仅留克制极简的 `−` 圆标，折叠收拢态药丸直观显示整个下级团队（不含本人）的有充值记录人数 `+N`（翡翠绿有充值 / 石板灰 `+0`），且点击 `− ↔ +N` 时以左端锚定锁死原地收拢展开、任意高倍缩放均零跳屏零抖动。
- **清爽树枝极简默认 + 控制台默认收起**：默认亮灰白 `#f3f4f6` 画布 + 全展开树枝态 + 左侧控制台默认收起为左上角小药丸，精确金额展示（不缩写成 `万`），无多余花哨卡片外壳。
- **清晰克制的视觉高亮**：红标警示节点在全选/选中/筛选时保持纯红底白字，仅在外圈绘制电光蓝发光轮廓环；清爽树枝搜索命中采用 XMind 风格明黄底 `#fef08a` + 粗金橙边框 `#f59e0b` + 纯黑清晰文字。
- **纯 XMind 零打断直编体验**：双击树枝原地编辑、按 `Tab`（下级）/ `Enter`（同级）在新建树枝蓝框内原地打字、绝不弹出独立的 `#tab-quick-bar` 表单卡片或黑色浮动提示条，一键标红圆点精致缩在框内最右端；自由文字分支补录手机号时自动转正并保留全部下级。
- **一键粘贴微信备注智能补录**：在软件内直接整段粘贴微信/IM 多行客户备注（前号=本人、后号=推荐人），默认智能精简备注、含「退」自动标红、微信姓名与真实地区优先、自动拦截同号与残缺号、支持 ≥7 位截断号唯一匹配与单步 `Ctrl+Z` 整批撤销。
- **拖拽所见即所得 & 滚轮快捷键习惯**：左键长按树枝拖动时有清晰 XMind 实线蓝色直角折线与目标父框高亮；单独鼠标滚轮上下平移，`Ctrl + 滚轮` 缩放画布；支持 `Ctrl+C`/`Alt+R`/`Ctrl+0/1/=/−`/`Ctrl+Z`/`Ctrl+Y`/`Esc`。
- **防覆盖、自动保存、多人安全撤回与分享链接同步**：编辑完/新建完/拖放完/批量补录完必须自动保存到服务器，下次更新软件或导入后台表绝不覆盖已改内容；按 `Ctrl+Z` 撤回只撤回本人错误字段绝不伤及同事数据；EXE 发版更新后服务端与分享链接网页端均由 CI 全自动同步。
- **公开记忆持续同步**：每次更新完毕后，将最新脱敏记忆上传到公开仓库 `qianshou330-cyber/member-hierarchy-tree-app/blob/main/MEMORY.md` 并向用户附上链接地址。
