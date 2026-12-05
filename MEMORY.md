# 会员层级树状图与团队战力诊断系统 — 公开跨会话项目记忆（MEMORY.md）

> **安全声明**：本文件位于公开仓库 `qianshou330-cyber/member-hierarchy-tree-app`，严格遵守 **零客户隐私（Zero-PII）与零敏感凭证（Zero-Secret）红线**——绝不包含真实客户手机号、客户姓名、真实财务汇总、私服 IP/端口、Sheet ID、房间密钥、分享链接或任何密码/Token。
>
> **跨会话衔接指引（给未来的 AI 助手 / 智能体）**：每次接手本项目任务前，请先 `git pull` 并完整阅读本文件；每次更新、修复或发版完成后，请同步更新本文件、执行零隐私字节审计并推送至 `main`，并在回复中附上本文件的 GitHub 公开链接与 Raw 直链。

- **公开记忆浏览链接**：https://github.com/qianshou330-cyber/member-hierarchy-tree-app/blob/main/MEMORY.md
- **公开记忆 Raw 直链**：https://raw.githubusercontent.com/qianshou330-cyber/member-hierarchy-tree-app/main/MEMORY.md
- **最后更新**：2026-12-05（**v7.5.12 / 桌面端 v1.3.26**）

---

## 一、项目定位与双仓库架构

本系统是一套面向多级代理/会员团队运营的 **XMind 级树状层级可视化、战力诊断与 30 人级 50ms 实时协同系统**，支持三大运行形态：
1. **Windows 桌面端单文件 EXE**（Go 1.24 + WebView2 / Edge App 模式，Per-Monitor V2 HiDPI 锐利渲染，启动自动清理历史 `127.0.0.1` Host 缩放残留，内置纯 Go 本地 CDP 后台自动导出同步引擎与 Windows 原生 DPAPI 本机凭据加密存储，内嵌前端静态资产 `desktop_exe/assets/desktop_app.html`）；
2. **云端多人协同 Web Hub 服务端**（同一 Go 二进制 `--serve-web-hub` 模式，提供锁内零写盘 + 崩溃安全 WAL + 60ms 合并刷盘、50ms SSE 分级优先实时广播、单成员 RFC 1952 Gzip 缓存与 JSON 透明 Gzip、免密编辑/只读分享链接 `/s/<token>`、后台表智能合并、版本归档、桌面端专属在线更新接口 `/api/app/publish-release` 以及 **分享链接 Web UI 零重启热更新接口 `/api/app/publish-web-ui`**）；
3. **Google Sheets + Apps Script（V8）后端**（`apps_script/Code.gs` + `TreeApp.html` 5 页签联动工作簿与公式保护引擎）。

| 仓库 | 可见性 | 职责 |
|---|---|---|
| `qianshou330-cyber/member-hierarchy-tree-desktop` | Private（私有主开发仓） | 完整业务源码、内部私有发布 CI（`.github/workflows/build-windows-exe.yml`）、完整端到端 Playwright 验证脚本、私有运维记忆 `MEMORY.md` |
| `qianshou330-cyber/member-hierarchy-tree-app` | Public（公开代码与公开记忆仓） | 公开零数据发行框架与本公开跨会话项目记忆 `MEMORY.md`（供任何智能体随时免密直读，永不失忆） |

---

## 二、核心代码与文件地图

| 路径 | 职责说明 |
|---|---|
| `build_frontend.py` | 前端统一构建器（CSS + HTML + JS 单源生成）：输出 `apps_script/TreeApp.html`、`desktop_exe/assets/desktop_app.html`（默认 `zero_data=True`，严禁在 Git 提交中内嵌真实业务数据！）与本地预览 HTML；内置严谨导入解析与「导入前 vs 导入后」对比体检看板 |
| `desktop_exe/models.go` | 版本常量（当前 `AppVersion = "v1.3.26"`）、可选编译期默认配置变量（公开构建全空）、成员结构、`AdminSyncStatus`、`PendingCloudEdit`、`SafeFieldChange` / `SafeUndoOp` / `UndoConflict` 字段级 CAS 撤销结构 |
| `desktop_exe/cdp_client.go` | 纯 Go 标准库本地回环（仅 `127.0.0.1`）RFC 6455 WebSocket + Chrome DevTools Protocol（CDP）客户端（零第三方依赖，`CGO_ENABLED=0` 跨平台可编译） |
| `desktop_exe/admin_cred_windows.go` / `admin_cred_other.go` | 后台同步本机加密凭据库：Windows 使用原生 DPAPI（`CryptProtectData` / `CryptUnprotectData`）加密存储账号密码至 `admin_sync_cred.dat`（绝不保存/硬编码验证码、绝不明文落盘、绝不上传云端）；非 Windows 使用本机 AES-256-GCM 便于开发与 E2E 测试 |
| `desktop_exe/admin_proc_windows.go` / `admin_proc_other.go` | 定向孤儿进程清理模块：仅在检测到单实例交接占用 `AdminSyncBrowserProfile` 且无 CDP 端口时，精准清理命令行含该独立 Profile 的残留 `msedge.exe/chrome.exe`（隐藏窗口无黑框闪烁，绝不触碰用户个人日常浏览器或主程序 `WebView2Cache`） |
| `desktop_exe/admin_sync.go` | 桌面端专属受控 Edge/Chromium（`1440×900`）后台一键登录启动与自动导出状态机：4 层防交接 CDP 启动（优雅关闭旧同步窗 + 预分配空闲回环端口 + 禁用 `msEdgeStartupBoost` + 孤儿进程定向自愈重试 + `browserCDP.Done()` 真实生命周期监控）、独立 Profile 持久化免登、`Runtime.addBinding` `<1ms` 同步捕获人工登录账密、Vue 2 / Element UI 表单兼容填充、**严格遵守验证码合规边界（遇验证码框仅自动填好账密并聚焦验证码框由人工输码回车，绝不绕过）**、RuoYi-Vue `TopNav` 全自动 SPA 寻路（优先直点顶部「用户会员」→ 自动展开折叠侧栏点击「用户管理」→ 点击「重置」刷新全量列表并等加载完成 → 点击「导出」与确认弹窗 + 35s 长耗时生成保护）、CDP `Browser.setDownloadBehavior` 静默拦截 `.xlsx/.csv` 与 `Browser.close` 优雅落盘登录态 |
| `desktop_exe/xlsx_io.go` | 5 页签 `master.xlsx` 读写与后台表导入列映射（确定性别名精度优先级匹配，自动排除「实名状态/是否实名」伪姓名列，兼容「最近登录时间」与「最后登录时间」等双表头） |
| `desktop_exe/storage.go` | 配置持久化（含非敏感后台同步网址与开关配置，绝不存密码）、本地历史备份扫描、`pending_cloud_edits.json` 断网待上云队列读写，以及 `resetStaleWebView2HostZoom()` 启动清理遗留 WebView2 Host 缩放 |
| `desktop_exe/collab_hub.go` | 30 人并发 50ms SSE 实时协同中枢：锁内零写盘零网络 I/O（`< 0.5ms`）、毫秒级崩溃安全 WAL（`collab_wal.jsonl`）与启动重放、60ms 后台合并落盘 + 优雅停机 `FlushPersist()`、协商式 `compactResp` 增量响应（`< 1KB`）、Presence 去重 + 120ms 防抖合批 + 128 槽分级优先 SSE 队列与 `sinceVersion`、字段级局部合并、并发防覆盖锁 `protectManualEditsOnBatchMerge()`（保护人工姓名/备注/标签/📌锁地区/自由主题去重 + 空白上级防清空 + `FirstDepositTime` 非空保护 + `LastLoginTime` 防倒退）、多人安全撤销原子引擎 `applySafeUndoOpsLocked()` 与免密分享链接 `/s/<token>` |
| `desktop_exe/web_server.go` | 协同 Web Hub HTTP 路由（严格不暴露桌面端 `/api/admin-sync/*`）、单成员 RFC 1952 Gzip 64 槽缓存 HTML（`precompressedHTML`）、`/health`（`version`/`serverVersion`/`webUiVersion`）、桌面端归档发布 `/api/app/publish-release` 与 **分享链接 Web UI 零重启热更新 `/api/app/publish-web-ui`** |
| `desktop_exe/updater.go` | 专属服务器优先在线更新引擎、三层 Windows 文件锁防护（AV 重试 + RAM 直写回退 + 原生 Go 分阶段替换）与版本归档 `/api/app/download` |
| `desktop_exe/main.go` | 桌面端入口、共享 32 长连接代理池 `collabProxyHTTPClient`、透明 JSON Gzip (`writeJSONForRequest`)、异步合并本地镜像 `/api/doc/mirror-cloud`、`/api/collab/pending-edits`、桌面端本地回环 `/api/admin-sync/*` 接口、SIGTERM 优雅停机与 Per-Monitor V2 DPI 声明 |
| `desktop_exe/desktop_exe_test.go` | Go 后端单元测试套件（含 `TestReadXlsxRecordsHeaderPriorityAndNoFakeName`、`TestProtectManualEditsBatchMergeTimestampsAndParent`、`TestAdminCredEncryptDecryptAndClear`、`TestCDPClientWebSocketFraming`、`TestAdminSyncConfigAPIAndSecurity`、`TestResetStaleWebView2HostZoom`、`TestProtectManualEditsFloatingTopicTagDedup`、30 人压测、WAL 恢复、CAS 安全撤销等，全部通过 `-race` 零竞态检测） |
| `apps_script/Code.gs` | Google Sheets V8 后端引擎（15 个公开 API、整分 `round2_`、循环依赖检测、公式零破坏、结构化备注保护、同构字段级 CAS 安全撤销与 `changedFields` 字段级局部合并） |
| `tests/test_code_gs.mjs` | GAS V8 22 项全量单元测试（T01–T22，含 T21 字段级 CAS 安全撤销与 T22 `changedFields` 局部合并） |
| `.github/workflows/build-windows-exe.yml` | 打 `v*` Tag 自动编译三产物（Win64 EXE、Linux 64 位服务端二进制、零数据 `web_ui_desktop_app.html`）、生成 `SHA256SUMS.txt`、发布 GitHub Release，并通过仓库加密 Secrets 自动完成内部默认配置注入、EXE 推送、Linux 服务端原子升级及分享链接 Web UI 热同步 |
| `verify_v7_5_12_import_audit_diff.py` | 导入全链路 7 项数据准确性严查 + 「导入前 vs 导入后」对比看板与合并后常驻复盘报告端到端验证（A1–A3，0 Emoji，0 报错） |
| `verify_v7_5_9_admin_auto_sync_e2e.py` | 1:1 高仿真 RuoYi-Vue `TopNav` + 孤儿进程交接自愈全链路 E2E（S0–S4）：S0 预先拉起真实无 CDP 孤儿进程占住 `AdminSyncBrowserProfile` 验证自动回收重连；模拟收起侧栏首页与硬跳 `/member/user` 弹回 `/index`、优先直点顶部「用户会员」（`hamburger_clicks=0` / `home_reset_clicks=0`）→ 展开侧栏「用户管理」→ 必须先「重置」刷新 → 延迟加载 Blob「导出」+ 确认弹窗，默认停在核对预览等待人工确认；S2 免登直合；S3 过期验证码人机接力（0 绕过）；S4 清密与分享端隔离 |
| `verify_v7_4_8_clean_branch.py` | 清爽树枝默认态、XMind 明黄搜索高亮（V5A）、框内直编、Tab/Enter 框内新建（V6）、拖拽蓝线预览与滚轮人体工学（V7）、占位号补号转正/`Ctrl+C`/`Alt+R`/缩放与整支折叠（V8A–C）、红标外圈电光蓝亮环（V8D）、微信多行备注智能补录（V8E）、高倍缩放 `− ↔ +N` 左端锚定零跳屏（V8F）、默认隐>30天与 `+N` 团队有充值药丸（V8G）、双击直编紧凑留白与 `0.00px` 零漂移（V8H）、全窗口页面缩放锁定（V8I）、XMind 自由主题全流程（V8J）与 Solar 图标审计门禁 |
| `verify_v7_4_9_cloud_autosave_e2e.py` | 真双进程桌面端 + 服务端 E2E（C1–C5）：在线直编/新建/拖放自动落盘、后台表更新零覆盖、断网编辑/断网新建/断网 F2 抽屉跨重启零点击自动补推 |
| `verify_v7_4_7_fluidity_perf.py` | 60fps 流畅度回归门禁（0 实时 SVG Filter、IME 防抖、纯滚轮上下平移 + `Ctrl+滚轮` 缩放平均 JS < 3ms） |
| `verify_v7_studio_ui.py` | Spatial Studio 暗黑/亮色双主题、单成员 gzip 分享链接实时加载与同行气泡、默认收起控制台、默认自动隐藏 >30 天、分层卡片、多选批处理、搜索定位、代理/地区雷达、多分辨率顶栏零重叠回归门禁 |
| `verify_v6_3_internal_ux_icons_tour.py` | 内部极简顶栏、0 卡通 Emoji、在线同行气泡、专属服务器更新与错误恢复、历史备份零点击扫描、6 步交互引导门禁 |
| `verify_v6_2_share_link_and_hidpi.py` | ClearType 2× HiDPI、免密协作/只读链接 50ms 双向同步、管理员一键重置踢人、在线同事点击定位（S5A）与 `POST /api/app/publish-web-ui` 分享链接 Web UI 零重启热同步（S5B）门禁 |
| `verify_v3_collab_and_ux.py` | 零数据欢迎页、默认自动隐藏 >30 天校验、纯滚轮平移 + `Ctrl+滚轮` 1.5%–800% 全景 LOD、Backspace 级联删+Undo、双窗口字段级 CAS 安全撤销（T4E）、F2 抽屉并发异字段合并与拖放中 SSE 延后渲染（T4F）、30 人真实并发零干扰门禁（T6）、跨重启零丢失门禁 |

---

## 三、版本演进里程碑（v1.0 → v7.5.12 / v1.3.26）

- **v1.2.1 – v1.2.5**：3 级智能缩放 LOD（<8% 全景鸟瞰 / 8–28% 摘要卡 / >28% 精细态）；双重启零数据丢失自更新；Web Hub + 50ms SSE 多人实时协同；智能后台表导入与 `📌` 防 VPN 锁地区保护；Windows Per-Monitor V2 HiDPI 渲染 + 免密协作/只读双分享链接。
- **v1.3.0 – v1.3.6（Spatial Studio & 高对比交互）**：Obsidian 暗黑点阵与陶瓷质感卡片；三档响应式顶栏防重叠；Web/桌面后台表上传安全合并（备注去重追加、预合并备份、并发预拉取、IP 重试）；分层卡片显示注册日期（7 天翠绿高亮）与姓名徽章；全卡片暖橙搜索聚光灯；高对比电光蓝选中/整支子树/标签过滤高亮；左键多选 + 右键批量改备注/标签/地区。
- **v1.3.7 – v1.3.10（专属更新器与零丢失护盾）**：专属服务器免 Token 在线更新与 CI 自动发布；本地 `📌` 锁地区防覆盖与启动零点击扫描历史备份；日期搜索橙色高亮、左侧当日新人 TOP 3（付费优先）、置顶代理雷达；三层 Windows 文件锁自更新防护与失败阶段保留 UX；Web 端直接下载最新版 EXE。
- **v1.3.11（v7.4.7 60fps 流畅引擎）**：两阶段索引日期搜索 + IME 组合态保护、严格视口裁剪、零高斯模糊滤镜矢量阴影、rAF 合并平移缩放、双层离屏小地图与对象池层级标尺。
- **v1.3.12（v7.4.8 清爽树枝极简态）**：默认灰白 `#f3f4f6` 画布 +「清爽树枝」极简展开态、纯黑精确金额、矢量团队长奖章、翡翠绿直角圆角折线、智能鲜红备注（短备注同行 / >12 字自动折 2 行）+ 红底白字警示块、双击树枝无弹窗直编 + 61 枚 Solar Bold Duotone 矢量图标统一。
- **v1.3.13（v7.4.9 真 XMind 框内全字段直编 + 四重防覆盖上云）**：双击树枝在蓝框/红框内部原地编辑全字段（彻底去除外飘白框与黑色提示条）、内嵌一键标红圆点、打字实时撑宽自动右推 `-N` 圆标与右侧下级零重叠；建立「在线原子上云 + 断网 `pending_cloud_edits.json` 持久化补推 + 服务端互斥锁 `protectManualEditsOnBatchMerge` + 升级前自动落盘」四重防覆盖护盾。
- **v1.3.14（v7.5.0 纯 XMind 极速建树 + 拖拽实时蓝线预览 + 滚轮人体工学）**：全 4 种视图统一取消顶部 `#tab-quick-bar`，按 `Tab`/`Enter` 直接在新树枝蓝框内原地打字并双栖解析纯文字/标准会员；左键长按拖拽 1:1 XMind 实时蓝线目标预览与循环红框拦截；单独鼠标滚轮上下平移、`Ctrl/Cmd + 滚轮` 缩放（1.5%–800%）。
- **v1.3.15（v7.5.1 多人并发字段级 CAS 安全撤销/重做）**：三端同构字段级 CAS + 活子节点阻删守护 + 调用前作用域快照 diff，按 `Ctrl+Z` 只撤回本人做错的字段，绝不误伤或覆盖同事数据。
- **v1.3.16（v7.5.2 分享链接永久自动热同步 + 并发体验加固 + XMind 高频提效）**：服务端 `POST /api/app/publish-web-ui` 零重启热加载与 SSE 平滑更新条、CI 三产物自动同步、同节点 `changedFields` 局部合并（A1）、拖放与直编期间远端 SSE 零打断（A2）、抽屉/批处理离线排队与同事一键定位（A3）、自由文字占位号转正/`Ctrl+C`/`Alt+R`/内置筛选/`Ctrl+0/1/=`/整支折叠展开/Toast 合并降噪（B1–B5）。
- **v1.3.17（v7.5.3 红标外圈亮环 + 控制台默认收起 + 微信多行备注智能补录 + XMind 明黄搜索高亮）**：红标选中纯红底白字+外圈电光蓝亮环、左侧控制台默认收起为左上角药丸、内置双引擎微信/IM 多行客户备注智能粘贴补录器、清爽树枝 XMind 明黄搜索高亮。
- **v1.3.18（v7.5.4 折叠/展开树枝视角锚定）**：全 7 入口与 4 种视图单帧相机反向补偿，任意高倍缩放点击折叠/展开均以 `0px` 屏幕漂移原地完成、绝不跳往无关树枝。
- **v1.3.19（v7.5.5 折叠药丸改显团队有充值人数 + 默认自动隐藏 >30 天未登录会员并排除所有统计）**：展开极简 `−` 圆标、折叠自适应 `+N` 翡翠绿/石板灰药丸（统计整个下级团队不含本人有充值人数，左基准零抖动）、每次启动默认自动隐藏最后登录 >30 天成员且零计入树状图所有指标（非破坏性、底栏一键临时切换、跨失联上级虚线无损桥接与搜索一键显露）。
- **v1.3.20（v7.5.6 30 人并发丝滑零卡顿零互扰引擎 + 双击直编框紧凑留白）**：Go 锁内零写盘 + WAL 崩溃日志 + 60ms 合并刷盘 + 单成员 RFC 1952 Gzip 缓存 + `compactResp` 增量协议 + 32 长连接池；前端 Presence `<0.1ms` 原位微更新零 SVG 重建 + 远端 0.00px 视口锚定 + 交互期延后 + Leading-Edge/120ms 合批 + 0ms 乐观即时上屏；双击直编框收紧至 `8–10px` 紧凑呼吸距并内置真实 DOM 防裁字兜底。
- **v1.3.21（v7.5.7 彻底修复双击编辑树枝后点空白/退出屏幕自动右移）**：将 `getLayoutNodeAnchorPoint()` 水平基准统一改为节点稳定左起点 `node.x`（同步覆盖进入直编与实时打字扩缩重排），消除因退出直编框 `🔴` 消失或改长/改短文字引起的画布右移/左移（100%/195% 全流程实测 `tx` 漂移 `= 0.00px`），同时保持折叠 `− ↔ +N` 与 30 人并发 `0.00px` 零跳屏。
- **v1.3.22（v7.5.8 XMind 自由主题 + 全窗口页面缩放彻底锁定）**：双击空白原地新建柔和薄荷绿「自由主题」独立胶囊（`[#teal:自由主题@X,Y]` 零表结构破坏持久化、严格隔离 `(无上级)`/雷达/总人数/`refDate` 统计、支持 `Tab` 建子枝/左键拖放停放主树不动/拖近任意树枝或代理线蓝线整支并入与 `Ctrl+Z` 还原）；全窗口捕获期锁定 `Ctrl+滚轮`/`Ctrl+ +/-/0` 永久杜绝顶栏与浏览器 UI 缩放、直编态 1:1 画布无缝缩放 + Windows 启动自愈清理 WebView2 遗留 Host 缩放。
- **v1.3.23（v7.5.9 后台一键「登录启动同步」+ 自动导出 + 树状图自动核对补齐）**：纯 Go 标准库本地 CDP 驱动受控 Edge 独立 Profile，首次人工登录通过 Windows 原生 DPAPI 加密保存账号密码至本机（绝不明文落盘/不上传云端/不保存或绕过验证码），下次免登或过期自动填账密并聚焦验证码框人工接力，静默拦截最新 `.xlsx` 并送入智能增量合并引擎。
- **v1.3.24（v7.5.10 RuoYi-Vue `TopNav` 自动菜单寻路 + 重置刷新 + 导出 + 人工确认闭环）**：登录后全自动依次点击顶部「用户会员」→ 自动展开折叠侧栏点击「用户管理」→ 自动点击「重置」刷新全量列表并等待 Loading 结束 → 点击「导出」与确认弹窗（35s 异步大表生成等待），导出完成后自动回传树状图前置聚焦并脉冲高亮「确认增量合并」等待人工核对确认。
- **v1.3.25（v7.5.11 Windows Edge 单实例交接 CDP 零失手接管 + 真实首页点击顺序优化）**：新增 4 层防交接启动引擎（优雅回收旧 CDP 同步窗、预分配显式调试端口 + 禁用 `msEdgeStartupBoost`、定向清理 `AdminSyncBrowserProfile` 无 CDP 孤儿窗口并无缝重试、建连后全程监控 `browserCDP.Done()`），彻底根治 Windows Edge 启动器交接秒退引发的「等待后台浏览器就绪超时：浏览器启动中止或已关闭」，同时在默认收起侧栏的首页优先直点顶部「用户会员」（`hamburger_clicks=0` / `home_reset_clicks=0`）并补齐零隐私诊断摘要。
- **v1.3.26（v7.5.12 导入全链路 7 项数据准确性严查修复 + 「导入前 vs 导入后」变化对比看板与常驻复盘）**：彻底根治「实名状态」误绑姓名、低优先别名列抢绑、占位符变假上级或静默丢行、带时区 ISO 时间慢 8 小时、空白累计资金清零/旧表登录时间倒退/空白上级清空、云端回写不一致与选项残留 7 项隐患；新增顶部绿/橙/红数据体检状态条（遇累计金额下降等高危异常自动刹车暂停全自动合并）、可展开列映射核对、4 列「导入前 vs 导入后」总盘对照表、逐人字段级新旧对照标签页与实时搜索，以及合并后 0 新增亦常驻的顶部变化定位条与可重开「本次导入前后变化对比报告」（点击任意条目直达画布节点）。

---

## 四、不可违背的工程红线与设计规范

1. **零隐私与零凭证提交红线**：
   - `desktop_exe/assets/desktop_app.html` 在 Git 提交中必须保持 **零数据态**（`python3 build_frontend.py` 默认 `zero_data=True`，即 `window.__INITIAL_COMPACT__ = [];`）；仅在私有 Win64 CI 发布流程中显式传 `zero_data_desktop=False`；通过 `/api/app/publish-web-ui` 发布的 Web UI 同样强制校验 `window.__INITIAL_COMPACT__ = [];`。
   - 公开仓库 `member-hierarchy-tree-app` 及其 `MEMORY.md` 严禁出现任何客户真实数据、私服/后台 IP 或端口、Sheet ID、房间密钥或 Token；后台同步默认网址仅通过私有 CI 加密 Secrets 注入或用户本机 `config.json` 配置，账号密码仅用 Windows DPAPI 加密存本机，绝不落盘明文、绝不回传前端、绝不上传云端。
   - 验证码合规红线：后台登录页若存在验证码/动态口令，严禁自动填码、识别或绕过验证码；仅自动填充已保存账密并将焦点移至验证码框由用户人工完成。
   - 孤儿进程清理红线：`terminateOrphanAdminSyncBrowsers` 必须严格校验目标进程命令行包含完整隔离路径 `AdminSyncBrowserProfile`，绝不可终止用户的个人 Edge/Chrome 浏览器或主程序 `WebView2Cache`。
   - 导入数据防错红线：表头映射必须排除「实名状态/是否实名/实名认证/实名时间」等非姓名列并按别名精度优先级选列；老会员累计金额绝不可因空白单元格清零、老会员 `lastLoginTime` 绝不可因旧表倒退、已有上级绝不可被空白上级列清空；触发高危异常（累计金额下降/批量登录时间倒退/跳行/环路）时全自动合并必须自动刹车转人工确认。
2. **视觉与性能硬规范**：
   - 顶部工具栏、侧栏、底栏、小地图、弹窗、引导、撤销提示与协同 Toast 等 UI Chrome 保持 **Solar Bold Duotone SVG 矢量图标，0 卡通 Emoji**（仅保留语义地区锁图标 `📌`）。
   - 实时画布 SVG 保持 **0 个 `[filter]` 高斯模糊元素**（60fps 流畅缩放/平移保障），字体保持 `text-rendering: auto` 以适配 Windows ClearType HiDPI 锐度。
   - HTTP Gzip 响应必须输出 **单成员 RFC 1952 Gzip 流**（严禁拼接多成员 gzip 块，避免 Chromium/Edge 截断 `<body>`）。
   - 视口锚点 `getLayoutNodeAnchorPoint()` 水平坐标必须锁定在节点稳定**左起点 `node.x`**（严禁使用随本节点宽度变化的右边缘 `node.x + w` / `contentRightX`），确保进出直编、改长改短与折叠展开全程 `0.00px` 横向零漂移；但**自由主题拖拽停放**（`moveFloatingTopicPosition`）必须传 `{ skipAnchor: true }`，确保停放后主树画面纹丝不动。
   - 必须保持 `window` 捕获阶段全局 `wheel`/`gesture`/`keydown(Ctrl+ +/-/0)` 浏览器页面缩放拦截，以及 Windows 启动前 `resetStaleWebView2HostZoom()` 自愈清理，永久杜绝任何状态下顶栏/侧栏/底栏跟随放大。
3. **四重数据安全、零覆盖护盾与 30 人级零互扰协作**：
   - 所有人工编辑（框内直改、框内新建、自由主题新建/移动/并入、拖拽换上级、F2 抽屉、右键批处理、批量补录、占位号转正）在线必须原子落盘服务端（WAL + 合并刷盘，更新走 `changedFields` 字段级局部合并），断网必须写入 `pending_cloud_edits.json`（含 `isNew` / `regTime`），联网或软件升级重启后在 Pass 0 自动字段级合并补推。
   - 后台表导入与服务端并发合并绝不可覆盖人工 `📌` 锁地区、姓名、红标/彩色标签、人工备注、自由文字分支及自由主题定位标签 `[#teal:自由主题@X,Y]`（服务端自动去重，并入上级后自动剥离），并在云端合并后用服务端权威保护结果校准本地状态与镜像。
   - 多人协同下的撤销/重做必须严格遵循 **字段级 CAS + 活子节点守护 + 服务端原子终裁**，严禁使用整行快照直接覆盖他人数据；Presence 变更必须原位微更新绝不重建整树 SVG；远端更新必须携带视口锚点补偿确保 `0px` 跳屏。
   - 默认自动隐藏 >30 天非活跃会员必须严格保持**纯视图投影（非破坏性）**：绝不可修改或删除原始表格数据，桥接虚线节点的编辑抽屉必须保留其原始直属上级；**未并入的自由主题与自动占位分支严禁推进统计基准日 `refDate`**，避免创建临时笔记导致边界日真实活跃会员被误隐藏。
4. **跨会话记忆强制规范**：
   - 每次任务开始前读取 `MEMORY.md`；每次更新发版后同步刷新私有与公开 `MEMORY.md`、执行零隐私扫描并推送至公开仓库，同时向用户提供公开记忆链接。

---

## 五、常用构建、测试与发版命令

```bash
# 1. 重建前端三件套（保持 desktop_app.html 为 zero_data=True）
python3 build_frontend.py

# 2. Go 桌面端与协同服务端单元测试（含 Win64 交叉编译、导入严查、CDP/DPAPI、30 人压测、WAL 恢复与 -race 竞态检测）
(cd desktop_exe && GOOS=windows GOARCH=amd64 CGO_ENABLED=0 go build -o /dev/null . && go test -count=1 ./... && go test -race -count=1 -run "TestReadXlsxRecords|TestProtectManualEdits|TestAdminCred|TestCDPClient|TestAdminSync|TestCollabHubWALCrashRecovery|TestUpdateMember|TestPublishWebUI|TestMultiUserSafeUndo|TestResetStaleWebView2HostZoom" .)

# 3. Google Apps Script V8 22 项引擎测试（含 T21 CAS 安全撤销与 T22 字段级局部合并）
node tests/test_code_gs.mjs

# 4. 全套 Playwright 端到端 & 2x Retina 视觉/性能/30人并发/导入严查对比/后台同步回归门禁
python3 verify_v7_5_12_import_audit_diff.py
python3 verify_v7_5_9_admin_auto_sync_e2e.py
python3 verify_v7_4_8_clean_branch.py
python3 verify_v7_4_7_fluidity_perf.py
python3 verify_v7_studio_ui.py
python3 verify_v6_3_internal_ux_icons_tour.py
python3 verify_v6_2_share_link_and_hidpi.py
python3 verify_v3_collab_and_ux.py
python3 verify_v7_4_9_cloud_autosave_e2e.py

# 5. 可选交叉编译 Linux 服务端二进制
(cd desktop_exe && GOOS=linux GOARCH=amd64 CGO_ENABLED=0 go build -trimpath -ldflags="-s -w -X main.AppVersion=v1.3.26" -o /tmp/member-hierarchy-server-v1326 .)

# 6. 私有主仓打 Tag 触发 GitHub Actions 三产物构建与自动三通道同步
git tag -a v1.3.26 -m "Release v1.3.26 (v7.5.12)"
git push origin main --follow-tags
```

---

## 六、已验证用户核心交互偏好（请持续遵守）

- **导入数据必须严谨准确且前后变化一目了然**：导入合并前优先呈现绿/橙/红「数据体检状态条 + 列映射核对 + 导入前后总盘对照表（总人数/30天活跃与重上线/付费人数/总充值/总实提/净存取差/余额前→后→净变）+ 逐人字段级新旧对照标签页与秒搜」；遇累计金额下降或旧表倒灌等高危异常自动刹车暂停免确认合并；合并后无论有无新增分支都在画布顶部常驻本次变化汇总定位条，并支持随时点「查看变化对比」复盘完整报告与点击直达树枝。
- **后台一键「登录启动同步」省心安全**：入口放在顶栏「导入后台表」弹窗最顶部、更多菜单第一项与左侧控制台（不挤占顶栏空间）；4 层防交接 CDP 通道自动处理残留同步窗绝不干扰个人日常浏览器；首次人工登录成功后本机 DPAPI 加密记住账号密码并持久保留登录态，下次免重登或自动填账密直指验证码框接力；登录就绪后全自动依次执行顶部 **「用户会员」→ 左侧「用户管理」→「重置」刷新列表 →「导出」** 并静默拦截最新 `.xlsx`，自动关闭辅助窗口并回到树状图弹窗前置聚焦高亮等待人工点「确认增量合并」（亦可勾选全自动合并免确认，遇高危自动刹车）。
- **自由主题随手记录、随时并入**：双击画布空白区域原地新建柔和薄荷绿「自由主题」独立胶囊，不属于任何人也不干扰任何统计；可挂下级、可左键拖到任意空白处停放（主树画面不动），需要归队时直接左键拖到任意树枝/代理线松开即可整支并入并滚算团队，且 `Ctrl+Z` 可一键还原。
- **永不意外放大工具栏**：任何时候（包括双击正在编辑树枝时）按 `Ctrl + 滚轮` 或 `Ctrl + +/-/0` 都只缩放画布与当前编辑框本身，顶部工具栏、底栏与侧栏永远固定 100% 大小绝不跟随放大。
- **30 人同时在线依然丝滑流畅、互不打扰**：同事点选绝不引发自己的画布卡顿或重建；同事在上方增删分支绝不让眼前树枝跳屏；打字、滚轮、拖拽、框选绝不被远端消息打断；按 `Enter` 编辑瞬间生效零等待感。
- **双击框内直编紧凑清爽且全程零漂移**：树枝框内直编时文字末尾与右侧标红圆点 `🔴` 保持约 `8–10px` 紧凑呼吸距，拒绝多余大段空白，输入变长时丝滑自动扩宽、删短时干净回缩且不裁字不撞 `−`/`+N`；双击打开、点击空白退出、按 `Esc` 取消或改长/改短文字保存，屏幕均 `0.00px` 原地纹丝不动绝不右移/左移。
- **默认聚焦活跃战力 + 零数据破坏**：每次启动/刷新自动隐藏最后登录超过 30 天的非活跃会员，并彻底将其排除出树状图节点与所有统计口径（底栏一键可随时临时查看全表、不持久化关闭状态；跨失联上级的活跃下级虚线无损桥接不断链；搜索命中隐藏人员可一键显露直达）。
- **折叠一眼看清团队有充值人数**：分支展开态仅留克制极简的 `−` 圆标，折叠收拢态药丸直观显示整个下级团队（不含本人）的有充值记录人数 `+N`（翡翠绿有充值 / 石板灰 `+0`），且点击 `− ↔ +N` 时以左端锚定锁死原地收拢展开、任意高倍缩放均零跳屏零抖动。
- **清爽树枝极简默认 + 控制台默认收起**：默认亮灰白 `#f3f4f6` 画布 + 全展开树枝态 + 左侧控制台默认收起为左上角小药丸，精确金额展示（不缩写成 `万`），无多余花哨卡片外壳。
- **清晰克制的视觉高亮**：红标警示节点在全选/选中/筛选时保持纯红底白字，仅在外圈绘制电光蓝发光轮廓环（不要把红底冲淡成浅蓝）；清爽树枝搜索命中采用 XMind 风格明黄底 `#fef08a` + 粗金橙边框 `#f59e0b` + 纯黑清晰文字（不要右侧多余「命中」胶囊）。
- **纯 XMind 零打断直编体验**：双击树枝原地编辑、按 `Tab`（下级）/ `Enter`（同级）在新建树枝蓝框内原地打字、绝不弹出独立的 `#tab-quick-bar` 表单卡片或黑色浮动提示条，一键标红圆点精致缩在框内最右端；自由文字分支补录手机号时自动转正并保留全部下级。
- **一键粘贴微信备注智能补录**：在软件内直接整段粘贴微信/IM 多行客户备注（前号=本人、后号=推荐人），默认智能精简备注、含「退」自动标红、微信姓名与真实地区优先（同省保留原城市）、自动拦截同号与残缺号、支持 ≥7 位截断号唯一匹配与单步 `Ctrl+Z` 整批撤销。
- **拖拽所见即所得**：左键长按树枝拖动时，必须有清晰的 XMind 实线蓝色直角折线、目标父框高亮与悬浮蓝卡，一眼看清松开后会挂在谁的下级，且拖放过程中不被同事远端更新打断。
- **滚轮与快捷键习惯**：单独鼠标滚轮上下滚动页面，`Ctrl + 滚轮` 放大缩小画布；支持 `Ctrl+C` 复制手机号、`Alt+R` 标红切换、`Ctrl+0/1/=/−` 缩放。
- **防覆盖、自动保存、多人安全撤回与分享链接同步**：编辑完/新建完/拖放完/批量补录完必须自动保存到服务器，下次更新软件或导入后台表绝不覆盖已改内容；按 `Ctrl+Z` 撤回只撤回本人错误字段绝不伤及同事数据；EXE 发版更新后服务端与分享链接网页端均由 CI 全自动同步。
- **公开记忆持续同步**：每次更新完毕后，将最新脱敏记忆上传到公开仓库 `qianshou330-cyber/member-hierarchy-tree-app/blob/main/MEMORY.md` 并向用户附上链接地址。
