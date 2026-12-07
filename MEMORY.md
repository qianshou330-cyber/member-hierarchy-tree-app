# 会员层级树状图与团队战力诊断系统 — 公开跨会话项目记忆（MEMORY.md）

> **安全声明**：本文件位于公开仓库 `qianshou330-cyber/member-hierarchy-tree-app`，严格遵守 **零客户隐私（Zero-PII）与零敏感凭证（Zero-Secret）红线**——绝不包含真实客户手机号、客户姓名、真实财务汇总、私服 IP/端口、Sheet ID、房间密钥、分享链接或任何密码/Token。
>
> **跨会话衔接指引（给未来的 AI 助手 / 智能体）**：每次接手本项目任务前，请先 `git pull` 并完整阅读本文件；每次更新、修复或发版完成后，请同步更新本文件、执行零隐私字节审计并推送至 `main`，并在回复中附上本文件的 GitHub 公开链接与 Raw 直链。

- **公开记忆浏览链接**：https://github.com/qianshou330-cyber/member-hierarchy-tree-app/blob/main/MEMORY.md
- **公开记忆 Raw 直链**：https://raw.githubusercontent.com/qianshou330-cyber/member-hierarchy-tree-app/main/MEMORY.md
- **最后更新**：2026-12-07（**v7.5.22 / 桌面端 v1.3.36**）

---

## 一、项目定位与双仓库架构

本系统是一套面向多级代理/会员团队运营的 **XMind 级树状层级可视化、真实中国地图战略沙盘、战力诊断与 30 人级 50ms 实时协同系统**，支持三大运行形态：
1. **Windows 桌面端单文件 EXE**（Go 1.24 + WebView2 / Edge App 模式，Per-Monitor V2 HiDPI 锐利渲染，启动自动清理历史 `127.0.0.1` Host 缩放残留，内置纯 Go 本地 CDP 三阶段后台自动导出、红标「首存 / 首提」与「本月充值 + 本月实提」双轨实单抓取引擎、Windows 原生 DPAPI 本机凭据加密存储与原生 `.xlsx`/`.csv` 伞下/战区明细保存弹窗，内嵌离线 Apache ECharts 4.9.0 中国 Albers 34 省 + 367 真实地级市矢量地图与前端静态资产 `desktop_exe/assets/desktop_app.html`）；
2. **云端多人协同 Web Hub 服务端**（同一 Go 二进制 `--serve-web-hub` 模式，提供锁内零写盘 + 崩溃安全 WAL + 60ms 合并刷盘、50ms SSE 分级优先实时广播含 `radar_analytics` 今日首存/今日首提/本月充提实单/历史月基线/地图战略战旗快照、单成员 RFC 1952 Gzip 缓存与 JSON 透明 Gzip、免密编辑/只读分享链接 `/s/<token>`、后台表智能合并、版本归档、桌面端专属在线更新接口 `/api/app/publish-release` 以及 **分享链接 Web UI 零重启热更新接口 `/api/app/publish-web-ui`**）；
3. **Google Sheets + Apps Script（V8）后端**（`apps_script/Code.gs` + `TreeApp.html` 5 页签联动工作簿与公式保护引擎）。

| 仓库 | 可见性 | 职责 |
|---|---|---|
| `qianshou330-cyber/member-hierarchy-tree-desktop` | Private（私有主开发仓） | 完整业务源码、内部私有发布 CI（`.github/workflows/build-windows-exe.yml`）、完整端到端 Playwright 验证脚本、私有运维记忆 `MEMORY.md` |
| `qianshou330-cyber/member-hierarchy-tree-app` | Public（公开代码与公开记忆仓） | 公开零数据发行框架与本公开跨会话项目记忆 `MEMORY.md`（供任何智能体随时免密直读，永不失忆） |

---

## 二、核心代码与文件地图

| 路径 | 职责说明 |
|---|---|
| `scripts/build_china_sandbox_map.py` & `assets/china_sandbox_map.json` | 开源中国地图离线编译管线与矢量资产：基于 Apache ECharts 4.9.0 官方开源 `china.json`（34 省）+ `china-cities.json`（367 真实地级市行政边界与坐标）+ `nanhai.js`（官方标准南海诸岛九段线），以中国标准 Albers 等积圆锥投影编译为 114 KB 离线静态 JSON（0 业务数据、0 外网请求） |
| `build_frontend.py` | 前端统一构建器（CSS + HTML + JS 单源生成）：输出 `apps_script/TreeApp.html`、`desktop_exe/assets/desktop_app.html`（默认 `zero_data=True`，严禁在 Git 提交中内嵌真实业务数据！）与本地预览 HTML；**v7.5.22 新增两大核心体验**：① 地区雷达重塑为 **真实中国地图战略沙盘游戏**（34 省 + 367 真实地级市下钻、6 项 `/grill-me` 军阀/未充值兵力=0/国库=树现金流 0.00 误差/双雄 45° 斜纹/红危城禁封王都/军阀大本营/总国库↔本月粮草双轨口径、2× 60fps Canvas 血缘流光飞线与开疆时间轴回放、左下迷雾海域一键归队翡翠金光束、4 枚战略战旗 50ms SSE 多人同步、全屏战情大屏与原老甲板全兼容）；② 树状图清爽树枝 **「当天首提」全链路**（1:1 鲜红圆角 `首提` 矢量标、与 `首存` 并排零重叠、红标警示块自动反白、搜 `首提`/`今日首提` 秒显自动展开、`#radar-fw-audit-modal` 回访核对弹窗、侧栏筛选与北京时间零点自消）；同时完整延续无感静默在线更新零误报、「当月团队现金王」顶层代理全览、近 7 天有资金 + 「垫资」全豁免、退出聚焦精准还原、搜索右键一键导出伞下与清爽树枝彩色胶囊 |
| `desktop_exe/models.go` | 版本常量（当前 `AppVersion = "v1.3.36"`）、北京时间 UTC+8 统一时区工具 `beijingCSTZone` / `beijingNowYmd()` / `beijingNowYm()`、可选编译期默认配置变量（公开构建全空）、成员结构、`BackupEntry` / `LocalRecoveryCandidate`（含云端同步印记）、`AdminSyncStatus`（含 `FirstDeposit*` / `FirstWithdraw*` / `MonthlyCash*` 进度）、`FirstDepositSnapshot`、`FirstWithdrawEntry` / `FirstWithdrawSnapshot`、`RegionStrategicFlag`、`MonthlyCashSnapshot`、`RadarAnalyticsStore`（含 `FirstWithdraws` 与 `MapFlags`）、`PendingCloudEdit` 与字段级 CAS 撤销结构 |
| `desktop_exe/cdp_client.go` | 纯 Go 标准库本地回环（仅 `127.0.0.1`）RFC 6455 WebSocket + Chrome DevTools Protocol（CDP）客户端（零第三方依赖，`CGO_ENABLED=0` 跨平台可编译） |
| `desktop_exe/admin_cred_windows.go` / `admin_cred_other.go` | 后台同步本机加密凭据库：Windows 使用原生 DPAPI（`CryptProtectData` / `CryptUnprotectData`）加密存储账号密码至 `admin_sync_cred.dat`（绝不保存/硬编码验证码、绝不明文落盘、绝不上传云端）；非 Windows 使用本机 AES-256-GCM 便于开发与 E2E 测试 |
| `desktop_exe/admin_proc_windows.go` / `admin_proc_other.go` | 定向孤儿进程清理模块：仅在检测到单实例交接占用 `AdminSyncBrowserProfile` 且无 CDP 端口时，精准清理命令行含该独立 Profile 的残留 `msedge.exe/chrome.exe`（隐藏窗口无黑框闪烁，绝不触碰用户个人日常浏览器或主程序 `WebView2Cache`） |
| `desktop_exe/admin_sync.go` | 桌面端专属受控 Edge/Chromium（`1440×900`）三阶段后台一键同步状态机：4 层防交接 CDP 启动、独立 Profile 持久化免登、`Runtime.addBinding` `<1ms` 捕获账密、**严格遵守验证码合规边界**；**Stage 1** 导出用户表；**Stage 2** 同窗进入「资金管理 → 充值管理 → 今日 → 刷新（禁点重置）」全翻页抓红标「首存」；**Stage 3 + Stage 2B** 严格非阻断衔接——在「充值管理」切 `本月` 采集后进入「提现管理」，**先于切换 `本月` 之前自动完成 Stage 2B `今日 + 刷新` 全翻页固定列去重抓取红标「首提」（严取实际到账金额、成功白名单、零额外菜单跳转）**，再切 `本月` 采集月度实提单 |
| `desktop_exe/dialogs_windows.go` / `dialogs_stub.go` | Windows 原生文件打开/保存对话框（含 `showSaveExportFileDialog` 支持伞下/战区明细 `.xlsx`/`.csv` 原生另存为与非 Windows 自动化测试桩） |
| `desktop_exe/xlsx_io.go` | 5 页签 `master.xlsx` 读写、后台用户表列映射（精度优先级 + 排除「实名状态」伪姓名列）以及通用资金订单表解析器 `parseFinanceOrdersFile(raw, kind, targetMonth)` |
| `desktop_exe/storage.go` | 配置持久化（含 `DismissedBackupCutoffAt`、`DismissedBackupIDs`）、`saveAutoBackupWithMeta()`、`PendingRecovery` 云端印记、本地历史备份扫描、`pending_cloud_edits.json` 断网队列、`radar_analytics.json` 读写与规范化（新增 `normalizeFirstWithdrawSnapshot` / `upsertFirstWithdrawSnapshot` / `normalizeRegionStrategicFlag` / `upsertMapFlag`），以及 `resetStaleWebView2HostZoom()` |
| `desktop_exe/collab_hub.go` | 30 人并发 50ms SSE 实时协同中枢：锁内零写盘零网络 I/O（`< 0.5ms`）、WAL + 60ms 合并刷盘、`compactResp` 增量响应、Presence 去重 + 128 槽分级优先 SSE 队列、字段级局部合并、防覆盖锁、字段级 CAS 安全撤销、`/collab/op` 新增 **`syncfirstwithdraws` 与 `setmapflag`**（连同 `syncfirstdeposits` / `syncmonthlycash` / `synccashbaseline` 通过 SSE `"radar_analytics"` 50ms 全员实时同步）以及免密分享链接 `/s/<token>` |
| `desktop_exe/web_server.go` | 协同 Web Hub HTTP 路由（严格不暴露桌面端 `/api/admin-sync/*` 与 `/api/save-export-file`）、单成员 RFC 1952 Gzip 64 槽缓存 HTML、`/health`、归档发布 `/api/app/publish-release` 与 Web UI 零重启热更新 `/api/app/publish-web-ui` |
| `desktop_exe/updater_github.go` | 专属服务器优先在线更新引擎、三层 Windows 文件锁防护、云端同步快路径安心备份与版本归档 `/api/app/download` |
| `desktop_exe/main.go` | 桌面端入口、32 长连接代理池、透明 JSON Gzip、云端同步更新静默恢复清理、`/api/doc/mirror-cloud`、`/api/recovery/dismiss`、`/api/admin-sync/consume-first-withdraws`、`/api/radar/analytics`（支持 `firstWithdraw` 与 `mapFlag`）、SIGTERM 优雅停机与 Per-Monitor V2 DPI 声明 |
| `desktop_exe/desktop_exe_test.go` | Go 后端单元测试套件（含新增 `TestFirstWithdrawSnapshotNormalizeAndCollabSync` 与 `TestMapFlagsSyncAndPersistence` 及全量 `-race` 零竞态检测） |
| `apps_script/Code.gs` | Google Sheets V8 后端引擎（15 个公开 API、整分 `round2_`、循环依赖检测、公式零破坏、结构化备注保护、同构字段级 CAS 安全撤销与 `changedFields` 局部合并） |
| `tests/test_code_gs.mjs` | GAS V8 22 项全量单元测试（T01–T22） |
| `.github/workflows/build-windows-exe.yml` | 打 `v*` Tag 自动编译三产物（Win64 EXE、Linux 64 位服务端二进制、零数据 `web_ui_desktop_app.html`）、生成 `SHA256SUMS.txt`、发布 GitHub Release 并通过仓库加密 Secrets 自动完成三通道同步 |
| `verify_v7_5_22_region_map_sandbox.py` | 100% 合成零隐私全链路 E2E（M1–M8）：真实 34 省 + 367 地级市 + 南海诸岛离线 0 外网/0 滤镜/0 Emoji、6 项 `/grill-me` 铁律精确校验（未充值兵力=0、总国库===树现金流 0.00 差、隐藏顶层归队、散兵石板灰、45° 双雄斜纹、红危城禁封王都、大本营、清爽树枝 1:1 切换同步）、江苏 13 真实市界下钻与 `Esc`、血缘飞线与开疆时间轴回放、4 战术视野与双周期/全屏大屏、双浏览器 50ms SSE 战略插旗与迷雾海域一键归队光束、指挥卡 3 键导出与老甲板兼容 |
| `verify_v7_5_22_today_first_withdraw.py` | 100% 合成零隐私全链路 E2E（W1–W4）：真实 Go CDP Stage 2B 提现管理 2 页全翻页 + Element UI 固定列去重 + 严取实际到账金额 + 驳回/复提跳过 + Stage 3B 零受影响、清爽树枝单 `首提`/`[首存][首提]` 并排零重叠/红标反白/0 滤镜、搜 `首提` 秒显自动展开 L3 + `#radar-fw-audit-modal` 回访核对 + 北京零点自消、双浏览器 50ms SSE 实时同步 |
| `verify_v7_5_21_clean_update_sync.py` | 100% 合成零隐私全链路 E2E（U1–U5）：云端同步更新零误报未上云、离线补推、存量旧备份一键永久静音与纯本地零回归 |
| `verify_v7_5_20_monthly_top_team_cash.py` | 100% 合成零隐私全链路 E2E（M1B + M1–M5）：真实三阶段 Go CDP 后台同步（含 Stage 2B 无缝兼容）、12 支顶层团盈亏全览、右键 `+顶层` 与月基线交叉核对 |
| `verify_v7_5_13_radar_3col_first_deposit.py` | 100% 合成零隐私全链路 E2E（D1–D4）：6 类首存漏算修复、核对明细弹窗、树枝红 `首存` 标、搜 `首存` 与北京零点自消 |
| `verify_v7_5_15_subtree_account_export.py` | 100% 合成零隐私全链路 E2E（E1–E7）：搜索下拉右键/行内/隐藏号直导与画布置顶多选去重 `.xlsx`/`.csv` 导出及热路径性能门禁 |
| `verify_v7_5_14_branch_quick_tags.py` | 100% 合成零隐私全链路 E2E（T1–T4）：清爽树枝彩色圆角胶囊标签即时显树、红标零冲突、`0.00px` 零漂移与 SSE 同步 |
| `verify_v7_5_12_import_audit_diff.py` | 导入 7 项数据严查、体检状态条、前后总盘对照表与逐人字段级新旧对照复盘（A1–A3） |
| `verify_v7_5_9_admin_auto_sync_e2e.py` | 1:1 高仿真 RuoYi-Vue `TopNav` + 孤儿进程交接自愈全链路 E2E（S0–S4） |
| `verify_v7_4_8_clean_branch.py` | 清爽树枝全链路 V1–V8K（含 V8G 近 7 天有资金/垫资全豁免、V8H 零漂移直编、V8I 缩放锁、V8J 自由主题、V8K 退出聚焦精准还原） |
| `verify_v7_4_9_cloud_autosave_e2e.py` | 真双进程桌面端 + 服务端 E2E（C1–C5）：在线落盘、后台表零覆盖、断网跨重启自动补推 |
| `verify_v7_4_7_fluidity_perf.py` | 60fps 流畅度回归门禁（0 实时 SVG Filter、IME 防抖、平移缩放 JS 耗时门禁） |
| `verify_v7_studio_ui.py` | Spatial Studio 暗黑/亮色双主题、分享链接、默认收起控制台、默认 `>7天/0充` 隐藏、退出聚焦、雷达与多分辨率顶栏零重叠 |
| `verify_v6_3_internal_ux_icons_tour.py` | 极简顶栏、0 卡通 Emoji、在线同行气泡、专属服务器更新恢复（V3C/V3D 零回归）、6 步引导 |
| `verify_v6_2_share_link_and_hidpi.py` | ClearType 2× HiDPI、免密协作/只读链接 50ms 双向同步、重置踢人、在线定位与 Web UI 热同步 |
| `verify_v3_collab_and_ux.py` | 零数据欢迎页、全景 LOD、级联删+Undo、CAS 安全撤销、30 人真实并发零干扰（T6）、双重启零丢失 |

---

## 三、版本演进里程碑（v1.0 → v7.5.22 / v1.3.36）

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
- **v1.3.28（v7.5.14 清爽树枝彩色快捷标签即时显树与零冲突升级）**：在默认「清爽树枝」中将所有快捷标签与自定义 8 色标签升级为高对比饱和实心圆角 SVG 胶囊（`18px` 高、`rx=9`、`10.6px` 纯白粗体字，0 滤镜 60fps & HD PNG 同源支持），排在主信息右侧、备注之前，支持最多 5 枚 + `+N` 溢出与纯红警示块白底高反差适配；右键菜单点标签 0ms 即显树枝、菜单不关、FIFO 串行防冲突自动上云，通过 `isRedAlertBlockTag` 彻底解耦 `重点盯盘` 与整条纯红警示块 `红标`。
- **v1.3.29（v7.5.15 指定账号一键导出伞下团队明细：账号 + 可选充值 / 提款 / 存取差）**：支持四入口一键打开导出窗与模糊快搜切换；必选 `账号(手机号)` + 自由勾选充提存取差及 11 项扩展列 + 三档一键预设与偏好记忆；实时呈现全量伞下 vs 活跃双口径人数与 `BigInt` 精确合计预览；纯 JS 零依赖标准 OOXML `.xlsx`（账号 `inlineStr` 文本防科学计数、金额 `#,##0.00` 数值、冻结表头与精确合计行）、UTF-8 BOM `.csv` 与一键复制，桌面端走原生保存弹窗。
- **v1.3.30（v7.5.16 搜索指定账号右键「一键导出伞下」极速闭环 + 4 项热路径性能加固）**：搜索下拉列表 `#search-results` 原生支持鼠标右键弹出自定义业务菜单（`z-index: 95` 稳居下拉上方）+ 每行右侧「导出伞下」快捷胶囊 + 隐藏账号提示条右侧「直接导出伞下」（无需关闭全局活跃过滤）；画布右键菜单将 **`一键导出伞下（共 N 人）`**（含隐藏人数标注）置顶移至快捷标签面板上方，并新增多选多位团队长右键 **`一键导出所选 K 支伞下（去重共 N 人）`**（自动裁剪嵌套上下级、零重复汇总）；修复 Web 分享链接导出走 `!IS_WEB_SERVER` 直走 Blob 下载零 404；同步完成 4 项热路径性能加固与迈向 20 万–50 万树枝的三阶段渐进架构路线。
- **v1.3.31（v7.5.17 默认隐藏 `>7 天` 未登录只显近 7 天活跃数据 + 当天首存漏算全 6 项根因修复与一键「首存核对明细」审计弹窗）**：将默认启动/刷新非活跃隐藏窗口收紧为 **`>7天`**（侧栏保留 `7天 / 30天` 切换，与 30 天雷达诊断窗口解耦）；全面修复 Go Stage 2 异步切换条数、翻页误早退、`#F56C6C` 浅红/固定列合并、上级列串号与成功单白名单误杀 6 类漏算根因，前端走全量原始树唤醒归因 + 主表当日首充双向补齐（`主表补齐`）并上线一键 **`核对明细`** 审计弹窗。
- **v1.3.32（v7.5.18 当天首存树枝红色「首存」图标 + 搜索框输入「首存」秒查今日首存 + 跨零点自动过期取消）**：在「清爽树枝」行首为当天首存会员自动渲染纯矢量红底白字 `首存` 标（纯红 `红标` 块自动反白，0 滤镜 60fps、零写入原备注、HD PNG & 50ms SSE 实时同步）；搜索框输入 `首存` 秒列今日全名单（含核对明细、行内/右键导出伞下与沉睡唤醒显露提示）并自动展开明黄高亮；前后端统一北京时间 UTC+8 自然日口径并跨零点免刷新自动过期清零；修复 `#studio-header (z-index: 46)` 与 `#studio-banner-stack (z-index: 42)` 层叠遮挡。
- **v1.3.33（v7.5.19 默认隐藏 `>7 天` 未登录且过滤 `0` 资金会员 + 「垫资」全豁免显示 + 彻底修复「退出聚焦」不会恢复原展开树枝）**：每次启动/刷新默认仅显示近 7 天有登录且有任意资金记录的活跃会员，备注/标签含 `垫资` 全豁免强制显示；修复 `computeTreeLayout()` 作用域缓存与 `expandToDepth()` 聚焦隔离，首次进聚焦保存 `preFocusSnapshot` 退出时 1:1 精确还原展折态与小地图，支持 `Esc` 退出与 0 Emoji Solar 聚焦条。
- **v1.3.34（v7.5.20「当月团队现金王」精准重构 — 仅计人工标记「顶层」代理团队 + 后台本月充提实单 + 盈亏全览与核对明细）**：仅计人工标记「顶层」代理团队全量伞下（兼容 `📌 顶层 xxx` / 备注 / 右键紫色 `+顶层`、绕开 `>7天/0充` 隐藏防漏算、嵌套顶层总计去重）+ 三阶段后台同步自动抓本月充值与实提（导出优先/DOM 全翻页回退、提现严取实际到账金额、50ms SSE 同步）+ 一键导入上月末基线（0 改树 + 双源交叉核对）+ 全部顶层团盈亏全览与逐人充提核对弹窗。
- **v1.3.35（v7.5.21 彻底根治每次程序更新误报「未自动上云 / 含未保存内容」+ 静默无缝升级体验）**：消除云端自动保存态 `isDocDirty` 虚脏、更新前等待落盘并自动补推离线队列、为 `pre_update` 备份与 `PendingRecovery` 写入云端同步印记并校准本地镜像、重启静默直连零抖动轻提示，`/api/recovery/dismiss` 升级时间截断与候选 ID 持久静音（「采用服务器版本（不再提醒旧备份）」一次点选永不复弹）。
- **v1.3.36（v7.5.22 地区雷达「真实中国地图战略沙盘游戏」+ 树状图清爽树枝「当天首提」全链路）**：
  - **真实中国地图战略沙盘游戏**：内嵌 Apache ECharts 4.9.0 官方开源标准中国 Albers 投影 34 省 + **367 座真实地级市行政边界** + 南海诸岛九段线（100% 离线 0 外网、0 SVG `<filter>`、0 卡通 Emoji、Obsidian 暗夜 / Warm Ceramic 亮色双主题 + 一键 **全屏战情大屏**）；严格落实 6 项 `/grill-me` 铁律（备注 `顶层` = 独立军阀 / 无顶层 = 中性石板灰「独立散兵」、1:1 同步清爽树枝可见集合、**未充值人员战斗兵力严格计 0**、**天下总国库 === 清爽树枝总净现金流（0.00 误差）**、Top-1 `<55%` & Top-2 `≥22%` 渲染 45° 双雄争夺斜纹 + `争夺`、5 阶城池 + 亏空省挂红 **`危城`** 且禁封王都 + 军阀核心城自动插 **`大本营`**、总国库 ↔ 本月粮草双周期切换）；完整实现天下军阀榜透视、2× HiDPI 60fps Canvas 跨省/跨市血缘流光飞线与「开疆拓土」时间轴战役回放、点击省份平滑飞镜下钻渲染真实地级市边界（`Esc` 逐级退回）、左下「迷雾海域 / 海外哨站」一键同上级归队发射翡翠金归队光束、4 套战术视野 + 4 枚指挥官战略战旗（支持地图右键、50ms SSE 多人同步持久化）、战区指挥卡 3 键（`树上高亮 / 聚焦主帅 / 导出该区明细 .xlsx`）与下方可折叠老甲板 100% 双向兼容；
  - **树状图清爽树枝「当天首提」全链路**：Go CDP Stage 2B 切入 `提现管理` 后自动先抓当日红标 **`首提`**（全翻页 + Element UI 固定列去重 + `#F56C6C` 浅红识别 + 严取实际到账金额 + 成功白名单，零额外跳转无缝衔接本月提现）；清爽树枝行首渲染 1:1 鲜红圆角 **`首提`** 矢量标（`32×17px`、0 滤镜、与 `首存` 并排零重叠、红标警示块自动反白、卡片肩标与 HD PNG 同源）；顶栏搜索 `首提` / `今日首提` / `当天首提` 秒出全名单并明黄高亮自动展开，内置 **`#radar-fw-audit-modal`** 今日首提回访核对弹窗、侧栏 `今日首提` 筛选、50ms SSE 全员同步与北京时间零点免刷新自动清零。

---

## 四、不可违背的工程红线与设计规范

1. **零隐私与零凭证提交红线**：
   - `desktop_exe/assets/desktop_app.html` 在 Git 提交中必须保持 **零数据态**（`python3 build_frontend.py` 默认 `zero_data=True`，即 `window.__INITIAL_COMPACT__ = [];`）；仅在私有 Win64 CI 发布流程中显式传 `zero_data_desktop=False`；通过 `/api/app/publish-web-ui` 发布的 Web UI 同样强制校验 `window.__INITIAL_COMPACT__ = [];`。
   - 公开仓库 `member-hierarchy-tree-app` 及其 `MEMORY.md` 严禁出现任何客户真实数据、私服/后台 IP 或端口、Sheet ID、房间密钥或 Token；后台同步默认网址仅通过私有 CI 加密 Secrets 注入或用户本机 `config.json` 配置，账号密码仅用 Windows DPAPI 加密存本机，绝不落盘明文、绝不回传前端、绝不上传云端。
   - 验证码合规红线：后台登录页若存在验证码/动态口令，严禁自动填码、识别或绕过验证码；仅自动填充已保存账密并将焦点移至验证码框由用户人工完成。
   - 孤儿进程清理红线：`terminateOrphanAdminSyncBrowsers` 必须严格校验目标进程命令行包含完整隔离路径 `AdminSyncBrowserProfile`，绝不可终止用户的个人 Edge/Chrome 浏览器或主程序 `WebView2Cache`。
   - 导入数据防错、导出账号防变形、红标首存/首提与本月充提精准抓取红线：表头映射必须排除「实名状态/是否实名/实名认证/实名时间」等非姓名列并按别名精度优先级选列；老会员累计金额绝不可因空白单元格清零、老会员 `lastLoginTime` 绝不可因旧表倒退、已有上级绝不可被空白上级列清空；触发高危异常时全自动合并必须自动刹车转人工确认；**Stage 2 充值管理与 Stage 2B 提现管理当日红标抓取必须只点击「今日」+「刷新」（严禁误点「重置」）、单遍合并 Element UI 固定列去重、排除上级/代理列、提现严取 `实际到账金额/实际出款金额` 而非申请金额、成功白名单优先、按北京时间自然日口径计算并严格非阻断**；**Stage 3 本月充提采集必须严格非阻断、仅在页面存在「本月」按钮或日期范围选择器时才执行、订单号去重且过滤非本月单，分页器与页大小下拉必须按 `isVisible` 选取可见节点以兼容 RuoYi `<keep-alive>`；前端「当月团队现金王」在存在人工标记「顶层」团队时默认锁为 `marked_top`、走全量原始树 `getRawSubtreeIndex()` 防 `>7天/0充` 隐藏漏算、全量展示绝不截断前 10、总盘按成员去重防嵌套顶层双算，且一键导入上月末基线绝不改动当前树任何成员记录**；**地图沙盘严格 1:1 同步清爽树枝可见集合，未充值成员战斗兵力严格计 `0`，天下总国库 === 清爽树枝总净现金流（`BigInt` 0.00 误差），亏空省/市自动挂 `危城` 且禁止封 `帝国王都`，地图矢量资产 100% 离线内嵌 0 外网请求**；**伞下/战区明细导出 `.xlsx` 必须对手机号列强制使用 `t="inlineStr"` 文本单元格（杜绝科学计数法）、金额列使用 `t="n"` 数值单元格且汇总全程采用 `BigInt` 整分防浮点误差**；桌面回环接口 `/api/save-export-file` 与 `/api/admin-sync/*` 绝不暴露在 `web_server.go`，前端必须以 `state.mode === 'desktop_exe' && !IS_WEB_SERVER` 严守。
2. **视觉与性能硬规范**：
   - 顶部工具栏、侧栏、底栏、小地图、聚焦条、代理雷达、地区地图沙盘、首存/首提核对弹窗、当月充提核对弹窗、引导、撤销提示与协同 Toast 等 UI Chrome 保持 **Solar Bold Duotone SVG 矢量图标，0 卡通 Emoji**（仅保留语义地区锁图标 `📌`）。
   - 所有弹窗 `.modal-card` 与 `#canvas-context-menu`（`z-index: 95`）遵循统一暖陶瓷浅色纸面令牌域（`#faf9f5 → #efeee8` + `#141416` 深墨字），在亮/暗双画布主题下均须保证高对比度无暗底黑字或白底浅字冲突；**`#studio-header` 保持 `z-index: 46`（严格高于画布与 `#studio-banner-stack: 42` 及 `#multi-select-bar: 44`，严格低于 `#edit-drawer: 48`、`.modal-backdrop: 65`、`#app-toast: 88` 与 `#canvas-context-menu: 95`）**。
   - 实时画布与地图沙盘 SVG 保持 **0 个 `[filter]` 高斯模糊元素**（60fps 流畅缩放/平移保障；沙盘动效飞线/烽火/归队光束走独立 2× HiDPI `<canvas>` 并在切离地区雷达或命中 `prefers-reduced-motion` 时自动休眠 `rAF`）；清爽树枝红 `首存` / `首提` 标与彩色胶囊均须纯矢量 `<rect>` + `<text>`（0 滤镜）并完整计入 `textStartX`/`line1EndX`/`contentRightX`/`w` 保证并排零重叠；字体保持 `text-rendering: auto` 以适配 Windows ClearType HiDPI 锐度；`recomputeAndRenderAll()` 热路径严禁全量重建 `#parent-options-datalist`（必须走脏标记聚焦懒刷新），`renderTreeSvg(false)` 视口裁剪严禁置脏 `minimapBaseDirty`，但一旦 `isLastLayoutScopeStale()` 检测到聚焦/代理线作用域切换必须强制重算布局并置脏 `minimapBaseDirty = true`；超过 3,000 节点全景 `overview` LOD 必须启用裁剪与采样防 SVG DOM 爆炸；雷达进度条与滑块动画严格使用纯 GPU `transform`/`opacity`（`scaleX` 进度条，严禁动画 `width`/`height`），并完整遵循 `prefers-reduced-motion`；合并后树状图顶部 `#new-branch-nav-bar` 必须严格限定在 `activeView === 'tree'` 显示，切到代理雷达/地区雷达/大纲时自动隐藏绝不遮挡顶栏控制台。
   - 整条纯红警示块判定必须严格使用 `isRedAlertBlockTag(t)`（仅命中 `[#red:红标]`），绝不可将 `[#red:重点盯盘]` 或自定义红色业务标签误判为整条红块或在取消红标/双击直编时误删。
   - HTTP Gzip 响应必须输出 **单成员 RFC 1952 Gzip 流**（严禁拼接多成员 gzip 块，避免 Chromium/Edge 截断 `<body>`）。
   - 视口锚点 `getLayoutNodeAnchorPoint()` 水平坐标必须锁定在节点稳定**左起点 `node.x`**，确保进出直编、实时增删彩色标签撑宽/缩窄与折叠展开全程 `0.00px` 横向零漂移；**自由主题拖拽停放**（`moveFloatingTopicPosition`）必须传 `{ skipAnchor: true }`。
   - 必须保持 `window` 捕获阶段全局 `wheel`/`gesture`/`keydown(Ctrl+ +/-/0)` 浏览器页面缩放拦截，以及 Windows 启动前 `resetStaleWebView2HostZoom()` 自愈清理，永久杜绝任何状态下顶栏/侧栏/底栏跟随放大。
3. **四重数据安全、零覆盖护盾、无感更新与 30 人级零互扰协作**：
   - 所有人工编辑在线必须原子落盘服务端（WAL + 合并刷盘，更新走 `changedFields` 字段级局部合并），断网必须写入 `pending_cloud_edits.json`（含 `isNew` / `regTime`），联网或软件升级重启后在 Pass 0 自动字段级合并补推；右键快捷标签快速连点必须通过 FIFO 串行链 `ctxTagCommitChain` 逐一安全落盘绝不吞点击；红标首存、红标首提、本月充提实单、月基线快照与地图战略战旗同步均必须通过 `collabDispatchMutation('syncfirstdeposits' | 'syncfirstwithdraws' | 'syncmonthlycash' | 'synccashbaseline' | 'setmapflag', ...)` 同时兼容桌面代理模式与 Web 服务端模式。
   - **在线更新防误报护盾**：云端已实时同步态下 `saveArtifactLocalStorage()`/`markDocDirty()`/`flushPendingCloudEdits()` 严禁将 `isDocDirty` 置为 `true`；`pre_update` 备份与 `PendingRecovery` 必须携带 `CloudSynced/CloudUrl/CloudVersion`；`confirmLocalCloudMergePush()` 仅按候选 ID 忽略已合并项（严禁设置全局 `dismissAllBeforeNow` 以免遮蔽其他未合并孤本），仅用户点击「采用服务器版本（不再提醒旧备份）」时设置 `DismissedBackupCutoffAt` 截断时间戳静音存量旧备份。
   - 后台表导入与服务端并发合并绝不可覆盖人工 `📌` 锁地区、姓名、红标/彩色标签、人工备注、自由文字分支及自由主题定位标签 `[#teal:自由主题@X,Y]`，并在云端合并后用服务端权威保护结果校准本地状态与镜像。
   - 多人协同下的撤销/重做必须严格遵循 **字段级 CAS + 活子节点守护 + 服务端原子终裁**；Presence 变更必须原位微更新绝不重建整树 SVG；远端更新必须携带视口锚点补偿确保 `0px` 跳屏。
   - **默认自动隐藏 `>7 天` 未登录且过滤 `0` 资金会员（含「垫资」全豁免与侧栏 `7天 / 30天` + `仅显有资金` 独立切换）必须严格保持纯视图投影（非破坏性）**，且 `DEFAULT_HIDE_INACTIVE_DAYS = 7`、`DEFAULT_HIDE_REQUIRE_FUND = true` 与 30 天雷达诊断窗口 `LOGIN_ACTIVE_WINDOW = 30` 必须保持彻底解耦；`computeThreeLens()` 必须同步暴露 `_hiddenInactiveSet` 与 `hiddenInactive30dSet` 且其内读取今日首存/今日首提手机号必须直接读 `state.radarAnalytics` 严禁递归调用缓存函数；**未并入的自由主题与自动占位分支严禁推进统计基准日 `refDate`**。
4. **跨会话记忆强制规范**：
   - 每次任务开始前读取 `MEMORY.md`；每次更新发版后同步刷新私有与公开 `MEMORY.md`、执行零隐私扫描并推送至公开仓库，同时向用户提供公开记忆链接。

---

## 五、常用构建、测试与发版命令

```bash
# 1. 重建前端三件套（保持 desktop_app.html 为 zero_data=True，自动内嵌离线中国地图资产）
python3 build_frontend.py

# 2. Go 桌面端与协同服务端单元测试（含 Win64 交叉编译、首提/战旗 SSE 同步与全量 -race 竞态检测）
(cd desktop_exe && GOOS=windows GOARCH=amd64 CGO_ENABLED=0 go build -o /dev/null . && go test -count=1 ./... && go test -race -count=1 ./...)

# 3. Google Apps Script V8 22 项引擎测试
node tests/test_code_gs.mjs

# 4. 全套 Playwright 端到端 & 2x Retina 视觉/性能/30人并发回归门禁（16 套）
python3 verify_v7_5_22_region_map_sandbox.py
python3 verify_v7_5_22_today_first_withdraw.py
python3 verify_v7_5_21_clean_update_sync.py
python3 verify_v7_5_20_monthly_top_team_cash.py
python3 verify_v7_4_8_clean_branch.py
python3 verify_v7_studio_ui.py
python3 verify_v7_4_7_fluidity_perf.py
python3 verify_v7_5_13_radar_3col_first_deposit.py
python3 verify_v7_5_15_subtree_account_export.py
python3 verify_v7_5_14_branch_quick_tags.py
python3 verify_v7_5_12_import_audit_diff.py
python3 verify_v7_5_9_admin_auto_sync_e2e.py
python3 verify_v6_3_internal_ux_icons_tour.py
python3 verify_v6_2_share_link_and_hidpi.py
python3 verify_v3_collab_and_ux.py
python3 verify_v7_4_9_cloud_autosave_e2e.py

# 5. 可选交叉编译 Linux 服务端二进制
(cd desktop_exe && GOOS=linux GOARCH=amd64 CGO_ENABLED=0 go build -trimpath -ldflags="-s -w -X main.AppVersion=v1.3.36" -o /tmp/member-hierarchy-server-v1336 .)

# 6. 私有主仓打 Tag 触发 GitHub Actions 三产物构建与自动三通道同步
git tag -a v1.3.36 -m "Release v1.3.36 (v7.5.22)"
git push origin main --follow-tags
```

---

## 六、已验证用户核心交互偏好与中长期扩展规划

- **地区雷达升级「真实中国地图战略沙盘游戏」（清爽树枝为准 + 顶层军阀 + 未充值不计兵力 + 现金流即国库粮草）**：真实开源中国地图（34 省 + 367 真实地级市下钻 + 南海诸岛九段线，100% 离线 0 滤镜双主题 + 右上一键全屏战情大屏）；树状图备注/标签含 `顶层` 即独立成一支军阀（无顶层归中性石板灰「独立散兵」）；全部统计以清爽树枝可见数据为唯一基准，未充值人员不计入战斗兵力，净现金流即国库金额/粮草且天下总国库与清爽树枝总净现金流零误差；双雄争夺省显 45° 双色斜纹 + `争夺`，亏空省自动挂红 `危城` 且禁封王都，军阀核心城自动插 `大本营`；支持总国库 ↔ 本月粮草双周期、4 套战术视野、跨省血缘飞线 + 「开疆拓土」时间轴回放、左下迷雾海域一键同上级归队发射翡翠金光束、4 枚战略战旗 50ms 多人同步与战区指挥卡 3 键出征（树上高亮/聚焦主帅/导出明细）。
- **树状图清爽树枝同步显当天「首提」红标 + 搜「首提」秒出回访名单**：与「首存」同级对称——后台一键同步进入提现管理自动顺手抓完今日全部红标 `首提`（全翻页、固定列去重、严取实际到账金额），树枝行首挂 1:1 鲜红圆角 `首提` 标（与 `首存` 并排零重叠，红标块自动反白），顶栏搜 `首提`/`今日首提` 秒列名单并明黄高亮展开，支持回访核对弹窗、50ms SSE 全员同步与北京时间零点自动清零。
- **在线更新无感静默、零误报「未自动上云 / 含未保存内容」（同时 100% 零丢数）**：日常在公司服务器实时同步态下改备注、打标签、删标签后点击一键在线更新，重启后必须静默直连公司服务器并仅给单条「软件已自动更新至最新版，云端数据已实时同步！」轻提示，绝不再误弹「含未保存修改」横幅或「发现本机未上云人工标注」弹窗；存量老版本旧备份点一次「采用服务器版本（不再提醒旧备份）」即可永久静音不再打扰（文件仍安全保存在历史备份列表随时可手动恢复），真正断网离线编辑与纯本地模式仍 100% 自动保护与无损补传。
- **「当月团队现金王」只计人工标记「顶层」代理团队整体现金、全量展示盈亏并支持一键核对明细**：备注、地区或标签含 `顶层`（或右键一键点紫色 `+顶层`）的代理团长即为统计对象，绝不混入非顶层下级子团长；统计走全量原始伞下（包含已隐藏的 `>7天/0充` 成员与隐藏团长）绝不漏算老会员当月复充与大额提现；后台一键同步自动抓取本月充值与本月实际提现单（优先导出 `.xlsx`、兜底 DOM 全翻页、50ms SSE 推全员），也可一键导入上月末旧表作为月基线交叉核对；中列完整展示全部顶层团队不截断前 10，支持 `全部 / 盈利 / 亏钱` 与 `贡献最多 ↓ ↔ 亏钱最多 ↑` 秒看谁贡献最多、谁当月还在亏钱，点 `充提明细` 逐人核对并点击直达树枝。
- **默认只展示近 7 天有登录且有充值/资金数据的活跃会员 + 「垫资」全豁免显示 + 零数据破坏**：每次启动/刷新默认自动隐藏超过 7 天未登录的会员与 0 资金空号，仅显示近 7 天有登录且有任意资金记录（充值/余额/底仓/提现/总资产任一 `>0` 或首充/今日首存/今日首提）的会员；**凡备注或标签含「垫资」的会员无论是否超 7 天未登录或 0 资金均强制豁免显示**；底部常驻 **`隐>7天/0充 (N)`** 一键可随时临时切换全量历史（刷新恢复精简默认态），左侧控制台支持 **`7天`（默认）/ `30天`** 与独立 **`仅显有资金（垫资豁免）`** 自由组合；跨隐藏上级的活跃下级虚线无损桥接不断链；搜索命中隐藏人员精准提示原因并支持一键显露直达或直接导出伞下。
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
