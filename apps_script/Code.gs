/**
 * 会员层级树状图与团队战力诊断系统 — Google Apps Script V8 并发协作后端
 *
 * 严格遵循纯 Google Apps Script V8 顶层函数规范：
 * - 纯顶层 function / var 声明（无 CommonJS 或 ESM 模块语句）
 * - 并发控制：6 个写操作全部经由 withScriptLock_ (LockService.getScriptLock().waitLock(30000))
 * - 公式保护：绝不覆写主表 H 列 (=IF(A{r}="","",N(F{r})-N(G{r}))) 与 R 列 (=IF(A{r}="","",COUNTIF($B$2:$B$5000,A{r})))
 * - 安全防护：防环路拦截 + 自由文本公式注入转义 + 全文本列前置 '@' 格式 + 全 RPC 零 Date 对象输出
 * - 三透镜口径：严格整数分运算 + UTC 自然日闭区间 (0 <= diffDays <= W) + 停滞默认 60 天
 */

// ============================================================================
// 1. Canonical Sheet Names & System Constants (Top-Level var for GAS V8)
// ============================================================================

var SHEET_MASTER = '会员主表（多人编辑）';
var SHEET_TREE   = '树状层级缩进视图';
var SHEET_RADAR  = '团队战力诊断榜';
var SHEET_AGENCY = '代理线汇总统计';
var SHEET_LOG    = '修改日志';

var ANOMALY_NO_PARENT        = '(无上级)';
var ANOMALY_CYCLE_ROOT       = '(环路异常)';
var DEFAULT_STAGNANT_DAYS    = 60;
var LOGIN_ACTIVE_WINDOW_DAYS = 30;
var SHELL_MIN_TEAM_SIZE      = 5;
var CORE_SUBTEAM_MIN_SIZE    = 3;
var CASHFLOW_COW_CENTS       = 5000000; // 50,000.00 in integer cents
var CASHFLOW_COW_BIG         = BigInt(CASHFLOW_COW_CENTS);
var MS_PER_DAY               = 86400000;
var LOCK_WAIT_MS             = 30000;
var MIN_RANGE_CAP            = 5000;
var MAX_SAFE_MONEY           = 90071992547409.91; // Number.MAX_SAFE_INTEGER / 100
var STRICT_DEC_RE            = /^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$/;
var GROUPED_COMMA_NUM_RE     = /^[+-]?\d{1,3}(?:,\d{3})+(?:\.\d*)?$/;
var ILLEGAL_CTRL_RE          = /[\x00-\x08\x0B\x0C\x0E-\x1F\x7F\uFFFE\uFFFF]/g;
var EXCEL_ERROR_TOKEN_RE     = /^#(?:REF!|NAME\?|VALUE!|DIV\/0!|NUM!|N\/A|NULL!|ERROR!|GETTING_DATA)$/i;

var MASTER_COL_COUNT = 19;
var MASTER_HEADERS = [
  '手机号', '所属上级', 'ID', '姓名', '注册日期',
  '充值金额', '实际提现金额', '存取差', '会员余额', '固定底仓', '原始提现金额', '总资产',
  '备注', '首次充值时间', '最近登录时间',
  '所属顶层代理', '层级深度', '直推人数', '完整上级链路'
];

var LOG_HEADERS = ['时间', '操作人', '操作类型', '目标手机号', '变更详情'];

var PROP_VERSION        = 'COLLAB_VERSION';
var PROP_UPDATED_AT     = 'COLLAB_UPDATED_AT';
var PROP_UPDATED_BY     = 'COLLAB_UPDATED_BY';
var PROP_LAST_ROW_COUNT = 'COLLAB_LAST_ROW_COUNT';
var PROP_SYNC_KEY       = 'COLLAB_SYNC_KEY';

var FMT_TEXT    = '@';
var FMT_MONEY   = '#,##0.00';
var FMT_SIGNED  = '+#,##0.00;-#,##0.00;0.00';
var FMT_INT     = '#,##0';
var FMT_PERCENT = '0.00%';


// ============================================================================
// 2. Public UI Triggers, Menus & Web App Entrypoints (F14, F15)
// ============================================================================

/**
 * 表格打开触发器：注册「🌳 会员树状图与战力诊断」自定义菜单。
 * 非 UI 上下文中静默跳过，避免触发异常。
 */
function onOpen(e) {
  try {
    var ui = SpreadsheetApp.getUi();
    ui.createMenu('🌳 会员树状图与战力诊断')
      .addItem('打开交互式会员树状图', 'openTreeDialog')
      .addSeparator()
      .addItem('一键同步衍生工作表与层级链路', 'syncDerivedSheetsFromMenu')
      .addItem('数据完整性与环路体检', 'runIntegrityCheckFromMenu')
      .addToUi();
  } catch (_) {
    // 非交互 UI 上下文（如无头触发器或 Web App）静默忽略
  }
}

/**
 * 在 Google Sheets 内部以 1280×820 模态窗打开交互式树状图前端。
 */
function openTreeDialog() {
  try {
    var html = HtmlService.createHtmlOutputFromFile('TreeApp')
      .setWidth(1280)
      .setHeight(820);
    SpreadsheetApp.getUi().showModalDialog(html, '会员层级树状图与团队战力诊断系统');
  } catch (err) {
    return errorRes_('INTERNAL_ERROR', extractErrorMessage_(err));
  }
}

/**
 * 菜单回调：执行全量衍生工作表同步并弹窗汇报结果。
 */
function syncDerivedSheetsFromMenu() {
  var core = syncDerivedSheetsCore_();
  var res = core.response;
  try {
    var ui = SpreadsheetApp.getUi();
    if (res && res.ok) {
      var s = res.summary || {};
      var msg = '同步完成！\n'
        + '已更新工作表：' + (res.updatedSheets || []).join('、') + '\n'
        + '有效会员总数：' + (s.totalMembers || 0) + ' 人\n'
        + '全表总存取差：' + core.totalCashflowStr + '\n'
        + '顶层代理/异常根：' + (s.rootCount || 0) + ' 个\n'
        + '当前数据版本：v' + res.version;
      ui.alert(msg);
    } else {
      ui.alert('同步失败 [' + (res ? res.errorCode : 'INTERNAL_ERROR') + ']：' + (res ? res.message : '未知错误'));
    }
  } catch (_) {}
  return res;
}

/**
 * 菜单回调：执行全表完整性与环路体检并弹窗汇报结果。
 */
function runIntegrityCheckFromMenu() {
  var res = checkIntegrity();
  try {
    var ui = SpreadsheetApp.getUi();
    if (res && res.ok) {
      var lines = [
        '数据完整性与环路体检报告',
        '会员总记录数：' + res.totalMembers,
        '重复手机号：' + res.duplicates.length + (res.duplicates.length > 0 ? ' (' + res.duplicates.slice(0, 10).join(', ') + ')' : ' (正常)'),
        '环路数量：' + res.cycles.length + (res.cycles.length > 0 ? ' (' + res.cycles.slice(0, 5).map(function (c) { return c.join(' -> '); }).join('; ') + ')' : ' (正常)'),
        '待归属异常根：' + res.anomalyRoots.length + (res.anomalyRoots.length > 0 ? ' (' + res.anomalyRoots.join(', ') + ')' : ' (无)')
      ];
      ui.alert(lines.join('\n'));
    } else {
      ui.alert('体检失败 [' + (res ? res.errorCode : 'INTERNAL_ERROR') + ']：' + (res ? res.message : '未知错误'));
    }
  } catch (_) {}
  return res;
}

/**
 * 独立 Web App 入口（支持桌面与手机端自适应视口）。
 */
function doGet(e) {
  var out = HtmlService.createHtmlOutputFromFile('TreeApp')
    .setTitle('会员层级树状图与团队战力诊断系统')
    .addMetaTag('viewport', 'width=device-width, initial-scale=1, maximum-scale=1');
  var xMode = (HtmlService.XFrameOptionsMode && HtmlService.XFrameOptionsMode.ALLOWALL) || 'ALLOWALL';
  if (typeof out.setXFrameOptionsMode === 'function') {
    out.setXFrameOptionsMode(xMode);
  }
  return out;
}

/**
 * 桌面 EXE 云端双向备份同步接口（支持 action: 'ping' | 'pull' | 'push'）。
 * 可选在文档属性 COLLAB_SYNC_KEY 配置同步口令；未配置时按已部署权限放行。
 */
function doPost(e) {
  try {
    var rawBody = (e && e.postData && typeof e.postData.contents === 'string') ? e.postData.contents : '';
    var body = {};
    if (rawBody && rawBody.trim()) {
      body = JSON.parse(rawBody);
    }
    var res = handleDesktopSyncRequest_(body);
    return jsonResponse_(res);
  } catch (err) {
    return jsonResponse_(errorRes_('INVALID_INPUT', '请求解析失败：' + extractErrorMessage_(err)));
  }
}

function jsonResponse_(obj) {
  var text = JSON.stringify(obj);
  if (typeof ContentService !== 'undefined' && ContentService && typeof ContentService.createTextOutput === 'function') {
    var out = ContentService.createTextOutput(text);
    if (ContentService.MimeType && ContentService.MimeType.JSON && typeof out.setMimeType === 'function') {
      out.setMimeType(ContentService.MimeType.JSON);
    }
    return out;
  }
  return { getContent: function () { return text; }, payload: obj };
}

/**
 * 一键生成或查看 32 位实时协作房间强口令（保存在文档属性 COLLAB_SYNC_KEY）。
 * 在 Apps Script 编辑器选择本函数点击「运行」即可获取口令并用于桌面 EXE 多人实时同步。
 */
function initCollabRoomKey(forceRegenerate) {
  var props = getDocProps_();
  if (!props) return errorRes_('INTERNAL_ERROR', '无法读取文档属性');
  var existing = props.getProperty(PROP_SYNC_KEY) || '';
  if (existing && !forceRegenerate) {
    try {
      SpreadsheetApp.getUi().alert('当前实时协作房间口令（请妥善保管）：\n\n' + existing);
    } catch (_) {}
    return { ok: true, syncKey: existing, created: false };
  }
  var chars = 'ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789';
  var key = 'MHTK_';
  for (var i = 0; i < 28; i++) {
    key += chars.charAt(Math.floor(Math.random() * chars.length));
  }
  props.setProperty(PROP_SYNC_KEY, key);
  try {
    SpreadsheetApp.getUi().alert('已生成新的 32 位实时协作房间口令：\n\n' + key + '\n\n请将该口令与部署的网页应用链接一并填入桌面 EXE「多人协作」面板。');
  } catch (_) {}
  return { ok: true, syncKey: key, created: true };
}

function getPresenceStore_() {
  try {
    if (typeof CacheService !== 'undefined' && CacheService && typeof CacheService.getScriptCache === 'function') {
      var cache = CacheService.getScriptCache();
      if (cache && typeof cache.get === 'function' && typeof cache.put === 'function') {
        return {
          get: function (k) { return cache.get(k); },
          put: function (k, v) { cache.put(k, v, 120); }
        };
      }
    }
  } catch (_) {}
  var props = getDocProps_();
  return {
    get: function (k) { return props ? props.getProperty(k) : null; },
    put: function (k, v) { if (props) props.setProperty(k, v); }
  };
}

function recordPresenceHeartbeat_(body) {
  var store = getPresenceStore_();
  var cacheKey = 'MHT_COLLAB_PRESENCE_V1';
  var nowMs = Date.now();
  var ttlMs = 30000;
  var map = {};
  try {
    var raw = store.get(cacheKey);
    if (raw) {
      var parsed = JSON.parse(raw);
      if (isPlainObject_(parsed)) map = parsed;
    }
  } catch (_) {}

  var clientId = String(body.clientId || '').trim().slice(0, 64);
  if (clientId) {
    if (body.leaving) {
      delete map[clientId];
    } else {
      map[clientId] = {
        clientId: clientId,
        nickname: String(body.nickname || body.operator || '协作成员').trim().slice(0, 32) || '协作成员',
        activePhone: String(body.activePhone || '').trim().slice(0, 32),
        ts: nowMs
      };
    }
  }

  var onlineUsers = [];
  var cleaned = {};
  var keys = Object.keys(map);
  for (var i = 0; i < keys.length; i++) {
    var item = map[keys[i]];
    if (item && typeof item.ts === 'number' && (nowMs - item.ts) <= ttlMs) {
      cleaned[keys[i]] = item;
      onlineUsers.push({
        clientId: item.clientId,
        nickname: item.nickname,
        activePhone: item.activePhone || '',
        lastSeenMs: nowMs - item.ts
      });
    }
  }
  try {
    store.put(cacheKey, JSON.stringify(cleaned));
  } catch (_) {}

  var ver = getVersion();
  if (!ver || !ver.ok) return ver || errorRes_('INTERNAL_ERROR', '无法读取版本');
  return {
    ok: true,
    version: ver.version,
    updatedAt: ver.updatedAt,
    updatedBy: ver.updatedBy,
    rowCount: ver.rowCount,
    onlineUsers: onlineUsers
  };
}

/**
 * 多人安全局部撤销/重做补丁接口：仅精准恢复或删除受影响的 phone 集合，
 * 绝不覆盖其他协作者同时在无关分支上所做的修改。
 */
function restorePatch(payload) {
  return withScriptLock_(function () {
    if (!isPlainObject_(payload)) {
      return errorRes_('INVALID_INPUT', '参数必须为对象');
    }
    var ss = SpreadsheetApp.getActiveSpreadsheet();
    if (!ss) return errorRes_('INTERNAL_ERROR', '无法获取当前活动电子表格');
    var s1 = ss.getSheetByName(SHEET_MASTER);
    if (!s1) return errorRes_('NOT_FOUND', '未找到主工作表：' + SHEET_MASTER);

    var tz = getSpreadsheetTz_(ss);
    var nowStr = formatNow_(tz);
    var oldLastRow = s1.getLastRow();
    var current = readMasterRecords_(s1, tz);

    var delSet = {};
    var delList = Array.isArray(payload.deletePhones) ? payload.deletePhones : [];
    for (var d = 0; d < delList.length; d++) {
      var dp = normalizePhoneStrict_(delList[d]);
      if (dp) delSet[dp] = true;
    }

    var upsertList = Array.isArray(payload.upsertRecords) ? payload.upsertRecords : [];
    var upsertMap = {};
    var upsertOrder = [];
    for (var u = 0; u < upsertList.length; u++) {
      var item = upsertList[u];
      if (!isPlainObject_(item)) continue;
      var phone = normalizePhoneStrict_(item.phone);
      if (!phone) return errorRes_('INVALID_INPUT', '撤销补丁包含无效手机号');
      var pRes = (item.parent !== undefined) ? normalizeParentStrict_(item.parent) : { ok: true, value: '' };
      if (!pRes.ok) return errorRes_('INVALID_INPUT', '撤销补丁上级格式非法：' + phone);
      var idRes = (item.id !== undefined) ? normalizeSingleLineTextStrict_(item.id) : { ok: true, value: '' };
      var nameRes = (item.name !== undefined) ? normalizeFreeTextStrict_(item.name) : { ok: true, value: '' };
      var noteRes = (item.note !== undefined) ? normalizeFreeTextStrict_(item.note) : { ok: true, value: '' };
      if (!idRes.ok || !nameRes.ok || !noteRes.ok) {
        return errorRes_('INVALID_INPUT', '撤销补丁文本字段非法：' + phone);
      }
      var regRes = (item.regTime !== undefined && item.regTime !== '' && item.regTime !== null)
        ? parseInputDateTimeStrict_(item.regTime, tz)
        : { ok: true, value: nowStr };
      var fdRes = (item.firstDepositTime !== undefined && item.firstDepositTime !== '' && item.firstDepositTime !== null)
        ? parseInputDateTimeStrict_(item.firstDepositTime, tz)
        : { ok: true, value: '' };
      var llRes = (item.lastLoginTime !== undefined && item.lastLoginTime !== '' && item.lastLoginTime !== null)
        ? parseInputDateTimeStrict_(item.lastLoginTime, tz)
        : { ok: true, value: '' };
      if (!regRes.ok || !fdRes.ok || !llRes.ok) {
        return errorRes_('INVALID_INPUT', '撤销补丁时间字段非法：' + phone);
      }
      var depRes = parseMoneyStrict_(item.deposit !== undefined ? item.deposit : 0);
      var awdRes = parseMoneyStrict_(item.actualWithdraw !== undefined ? item.actualWithdraw : 0);
      var balRes = parseMoneyStrict_(item.balance !== undefined ? item.balance : 0);
      var basRes = parseMoneyStrict_(item.basePosition !== undefined ? item.basePosition : 0);
      var rwdRes = parseMoneyStrict_(item.rawWithdraw !== undefined ? item.rawWithdraw : 0);
      var tasRes = parseMoneyStrict_(item.totalAssets !== undefined ? item.totalAssets : 0);
      if (!depRes.ok || !awdRes.ok || !balRes.ok || !basRes.ok || !rwdRes.ok || !tasRes.ok) {
        return errorRes_('INVALID_INPUT', '撤销补丁金额字段非法：' + phone);
      }
      delete delSet[phone];
      if (!upsertMap[phone]) upsertOrder.push(phone);
      upsertMap[phone] = {
        phone: phone,
        parent: pRes.value,
        id: idRes.value,
        name: nameRes.value,
        regTime: regRes.value || nowStr,
        deposit: depRes.value,
        actualWithdraw: awdRes.value,
        cashflow: calcCashflow_(depRes.value, awdRes.value),
        balance: balRes.value,
        basePosition: basRes.value,
        rawWithdraw: rwdRes.value,
        totalAssets: tasRes.value,
        note: noteRes.value,
        firstDepositTime: fdRes.value,
        lastLoginTime: llRes.value,
        topAgency: ANOMALY_NO_PARENT,
        depth: 1,
        directCount: 0,
        fullPath: ''
      };
    }

    var merged = [];
    var seenExisting = {};
    var deletedCount = 0;
    var restoredCount = 0;
    for (var i = 0; i < current.length; i++) {
      var cur = current[i];
      if (delSet[cur.phone]) {
        deletedCount++;
        continue;
      }
      if (upsertMap[cur.phone]) {
        if (!seenExisting[cur.phone]) {
          seenExisting[cur.phone] = true;
          merged.push(upsertMap[cur.phone]);
          restoredCount++;
        }
        continue;
      }
      merged.push(cloneRecord_(cur));
    }
    for (var k = 0; k < upsertOrder.length; k++) {
      var up = upsertOrder[k];
      if (!seenExisting[up]) {
        merged.push(upsertMap[up]);
        restoredCount++;
      }
    }

    var pMap = buildParentMap_(merged);
    var cycles = detectGlobalCycles_(pMap);
    if (cycles.length > 0) {
      return errorRes_('CYCLE_DETECTED', '撤销操作将导致环路：' + cycles[0].join(' -> '));
    }

    ensureMasterHeader_(s1);
    var n = merged.length;
    var rangeCap = Math.max(MIN_RANGE_CAP, n + 500);
    if (n > 0) {
      enrichTopology_(merged);
      var agRows = [];
      var hFormulas = [];
      var ioRows = [];
      var pqRows = [];
      var rFormulas = [];
      var sRows = [];
      for (i = 0; i < n; i++) {
        var rec = merged[i];
        var rNum = i + 2;
        rec._rowNum = rNum;
        agRows.push([
          escapeFormulaText_(rec.phone),
          escapeFormulaText_(rec.parent),
          escapeFormulaText_(rec.id),
          escapeFormulaText_(rec.name),
          escapeFormulaText_(rec.regTime),
          rec.deposit,
          rec.actualWithdraw
        ]);
        hFormulas.push([buildColHFormula_(rNum)]);
        ioRows.push([
          rec.balance,
          rec.basePosition,
          rec.rawWithdraw,
          rec.totalAssets,
          escapeFormulaText_(rec.note),
          escapeFormulaText_(rec.firstDepositTime),
          escapeFormulaText_(rec.lastLoginTime)
        ]);
        pqRows.push([escapeFormulaText_(rec.topAgency), rec.depth]);
        rFormulas.push([buildColRFormula_(rNum, rangeCap, rec.phone)]);
        sRows.push([escapeFormulaText_(rec.fullPath)]);
      }
      s1.getRange(2, 1, n, 5).setNumberFormat(FMT_TEXT);
      s1.getRange(2, 6, n, 7).setNumberFormat(FMT_MONEY);
      s1.getRange(2, 13, n, 4).setNumberFormat(FMT_TEXT);
      s1.getRange(2, 17, n, 2).setNumberFormat(FMT_INT);
      s1.getRange(2, 19, n, 1).setNumberFormat(FMT_TEXT);
      s1.getRange(2, 1, n, 7).setValues(agRows);
      setFormulasSafe_(s1.getRange(2, 8, n, 1), hFormulas);
      s1.getRange(2, 9, n, 7).setValues(ioRows);
      s1.getRange(2, 16, n, 2).setValues(pqRows);
      setFormulasSafe_(s1.getRange(2, 18, n, 1), rFormulas);
      s1.getRange(2, 19, n, 1).setValues(sRows);
    }
    var newLastRow = n + 1;
    if (oldLastRow > newLastRow) {
      s1.getRange(newLastRow + 1, 1, oldLastRow - newLastRow, 19).clearContent();
    }

    var operator = resolveOperator_(payload.operator);
    var opLabel = String(payload.opLabel || '撤销/恢复').trim();
    var targetLabel = upsertOrder.length > 0 ? upsertOrder[0] : (delList.length > 0 ? String(delList[0]) : 'ALL');
    appendAuditLog_(ss, operator, '撤销/恢复', targetLabel, opLabel + '（恢复 ' + restoredCount + ' 条，移除 ' + deletedCount + ' 条）');
    var meta = bumpVersion_(ss, s1, operator);
    return {
      ok: true,
      version: meta.version,
      restoredCount: restoredCount,
      deletedCount: deletedCount,
      records: toPublicRecords_(merged)
    };
  });
}

function handleDesktopSyncRequest_(body) {
  if (!isPlainObject_(body)) {
    return errorRes_('INVALID_INPUT', '同步请求体必须为 JSON 对象');
  }
  var props = getDocProps_();
  var configuredKey = props ? (props.getProperty(PROP_SYNC_KEY) || '') : '';
  if (configuredKey) {
    var providedKey = typeof body.syncKey === 'string' ? body.syncKey : '';
    if (providedKey !== configuredKey) {
      return errorRes_('UNAUTHORIZED', '同步口令错误或缺失');
    }
  }
  var action = String(body.action || 'pull').trim().toLowerCase();
  if (action === 'ping') {
    var ver = getVersion();
    if (!ver || !ver.ok) return ver || errorRes_('INTERNAL_ERROR', '无法读取版本');
    return {
      ok: true,
      app: 'member-hierarchy-tree',
      version: ver.version,
      updatedAt: ver.updatedAt,
      updatedBy: ver.updatedBy,
      rowCount: ver.rowCount
    };
  }
  if (action === 'heartbeat') {
    return recordPresenceHeartbeat_(body);
  }
  if (action === 'pull') {
    var st = getTreeState();
    if (st && st.ok && body.clientId) {
      var hb = recordPresenceHeartbeat_(body);
      if (hb && hb.ok) st.onlineUsers = hb.onlineUsers;
    }
    return st;
  }
  if (action === 'addmember') {
    var addPayload = isPlainObject_(body.payload) ? Object.assign({}, body.payload) : Object.assign({}, body.record || {});
    if (!addPayload.operator && (body.nickname || body.operator)) addPayload.operator = body.nickname || body.operator;
    return addMember(addPayload);
  }
  if (action === 'updatemember') {
    var updPayload = isPlainObject_(body.payload) ? Object.assign({}, body.payload) : Object.assign({}, body.record || {});
    if (!updPayload.operator && (body.nickname || body.operator)) updPayload.operator = body.nickname || body.operator;
    return updateMember(updPayload);
  }
  if (action === 'deletemember') {
    return deleteMember(body.phone, body.childStrategy || body.strategy || 'reparent', body.nickname || body.operator || '桌面协同');
  }
  if (action === 'restorepatch') {
    var rp = isPlainObject_(body.payload) ? Object.assign({}, body.payload) : {
      upsertRecords: body.upsertRecords || [],
      deletePhones: body.deletePhones || [],
      opLabel: body.opLabel || '撤销/恢复',
      operator: body.nickname || body.operator || '桌面协同'
    };
    if (!rp.operator && (body.nickname || body.operator)) rp.operator = body.nickname || body.operator;
    return restorePatch(rp);
  }
  if (action === 'batchprofile') {
    return batchImportProfiles(Array.isArray(body.rows) ? body.rows : [], body.nickname || body.operator || '桌面协同');
  }
  if (action === 'mergebackend') {
    var mOpts = isPlainObject_(body.options) ? Object.assign({}, body.options) : {};
    if (!mOpts.operator) mOpts.operator = body.nickname || body.operator || '桌面协同';
    return mergeBackendExport(Array.isArray(body.records) ? body.records : [], mOpts);
  }
  if (action === 'push') {
    var mode = String(body.mode || 'merge').trim().toLowerCase();
    var rows = Array.isArray(body.records) ? body.records : [];
    var operator = resolveOperator_(body.nickname || body.operator || '桌面EXE同步');
    if (mode === 'replace') {
      return replaceAllRecordsFromDesktop_(rows, operator);
    }
    var opts = isPlainObject_(body.options) ? Object.assign({}, body.options) : {};
    if (!opts.operator) opts.operator = operator;
    if (opts.preserveManualParent === undefined) opts.preserveManualParent = false;
    return mergeBackendExport(rows, opts);
  }
  return errorRes_('INVALID_INPUT', '不支持的同步动作：' + action);
}

/**
 * 桌面 EXE 全量推送覆盖 Google Sheets 主表并同步刷新衍生表（带 LockService 并发锁、H/R 公式保护与环路校验）。
 */
function replaceAllRecordsFromDesktop_(rawRows, operator) {
  return withScriptLock_(function () {
    if (!Array.isArray(rawRows)) {
      return errorRes_('INVALID_INPUT', '参数 records 必须为数组');
    }
    var ss = SpreadsheetApp.getActiveSpreadsheet();
    if (!ss) return errorRes_('INTERNAL_ERROR', '无法获取当前活动电子表格');
    var s1 = ss.getSheetByName(SHEET_MASTER);
    if (!s1) return errorRes_('NOT_FOUND', '未找到主工作表：' + SHEET_MASTER);

    var tz = getSpreadsheetTz_(ss);
    var nowStr = formatNow_(tz);
    var oldLastRow = s1.getLastRow();
    var seen = {};
    var cleaned = [];

    for (var i = 0; i < rawRows.length; i++) {
      var item = rawRows[i];
      if (!isPlainObject_(item)) continue;
      var phone = normalizePhoneStrict_(item.phone);
      if (!phone) return errorRes_('INVALID_INPUT', '第 ' + (i + 1) + ' 条记录手机号无效');
      if (seen[phone]) return errorRes_('DUPLICATE_PHONE', '推送数据包含重复手机号：' + phone);
      seen[phone] = true;

      var pRes = (item.parent !== undefined) ? normalizeParentStrict_(item.parent) : { ok: true, value: '' };
      if (!pRes.ok) return errorRes_('INVALID_INPUT', '手机号 ' + phone + ' 的所属上级格式非法');
      var idRes = (item.id !== undefined) ? normalizeSingleLineTextStrict_(item.id) : { ok: true, value: '' };
      var nameRes = (item.name !== undefined) ? normalizeFreeTextStrict_(item.name) : { ok: true, value: '' };
      var noteRes = (item.note !== undefined) ? normalizeFreeTextStrict_(item.note) : { ok: true, value: '' };
      if (!idRes.ok || !nameRes.ok || !noteRes.ok) {
        return errorRes_('INVALID_INPUT', '手机号 ' + phone + ' 文本字段格式非法');
      }
      var regRes = (item.regTime !== undefined && item.regTime !== '' && item.regTime !== null)
        ? parseInputDateTimeStrict_(item.regTime, tz)
        : { ok: true, value: nowStr };
      var fdRes = (item.firstDepositTime !== undefined && item.firstDepositTime !== '' && item.firstDepositTime !== null)
        ? parseInputDateTimeStrict_(item.firstDepositTime, tz)
        : { ok: true, value: '' };
      var llRes = (item.lastLoginTime !== undefined && item.lastLoginTime !== '' && item.lastLoginTime !== null)
        ? parseInputDateTimeStrict_(item.lastLoginTime, tz)
        : { ok: true, value: '' };
      if (!regRes.ok || !fdRes.ok || !llRes.ok) {
        return errorRes_('INVALID_INPUT', '手机号 ' + phone + ' 时间字段格式非法');
      }
      var depRes = parseMoneyStrict_(item.deposit !== undefined ? item.deposit : 0);
      var awdRes = parseMoneyStrict_(item.actualWithdraw !== undefined ? item.actualWithdraw : 0);
      var balRes = parseMoneyStrict_(item.balance !== undefined ? item.balance : 0);
      var basRes = parseMoneyStrict_(item.basePosition !== undefined ? item.basePosition : 0);
      var rwdRes = parseMoneyStrict_(item.rawWithdraw !== undefined ? item.rawWithdraw : 0);
      var tasRes = parseMoneyStrict_(item.totalAssets !== undefined ? item.totalAssets : 0);
      if (!depRes.ok || !awdRes.ok || !balRes.ok || !basRes.ok || !rwdRes.ok || !tasRes.ok) {
        return errorRes_('INVALID_INPUT', '手机号 ' + phone + ' 金额字段格式非法');
      }
      cleaned.push({
        _rowNum: i + 2,
        phone: phone,
        parent: pRes.value,
        id: idRes.value,
        name: nameRes.value,
        regTime: regRes.value || nowStr,
        deposit: depRes.value,
        actualWithdraw: awdRes.value,
        cashflow: calcCashflow_(depRes.value, awdRes.value),
        balance: balRes.value,
        basePosition: basRes.value,
        rawWithdraw: rwdRes.value,
        totalAssets: tasRes.value,
        note: noteRes.value,
        firstDepositTime: fdRes.value,
        lastLoginTime: llRes.value,
        topAgency: ANOMALY_NO_PARENT,
        depth: 1,
        directCount: 0,
        fullPath: ''
      });
    }

    var pMap = buildParentMap_(cleaned);
    var cycles = detectGlobalCycles_(pMap);
    if (cycles.length > 0) {
      return errorRes_('CYCLE_DETECTED', '推送数据中检测到层级环路：' + cycles[0].join(' -> '));
    }

    ensureMasterHeader_(s1);
    var n = cleaned.length;
    var rangeCap = Math.max(MIN_RANGE_CAP, n + 500);

    if (n > 0) {
      enrichTopology_(cleaned);
      var agRows = [];
      var hFormulas = [];
      var ioRows = [];
      var pqRows = [];
      var rFormulas = [];
      var sRows = [];
      for (i = 0; i < n; i++) {
        var rec = cleaned[i];
        var rNum = i + 2;
        rec._rowNum = rNum;
        agRows.push([
          escapeFormulaText_(rec.phone),
          escapeFormulaText_(rec.parent),
          escapeFormulaText_(rec.id),
          escapeFormulaText_(rec.name),
          escapeFormulaText_(rec.regTime),
          rec.deposit,
          rec.actualWithdraw
        ]);
        hFormulas.push([buildColHFormula_(rNum)]);
        ioRows.push([
          rec.balance,
          rec.basePosition,
          rec.rawWithdraw,
          rec.totalAssets,
          escapeFormulaText_(rec.note),
          escapeFormulaText_(rec.firstDepositTime),
          escapeFormulaText_(rec.lastLoginTime)
        ]);
        pqRows.push([escapeFormulaText_(rec.topAgency), rec.depth]);
        rFormulas.push([buildColRFormula_(rNum, rangeCap, rec.phone)]);
        sRows.push([escapeFormulaText_(rec.fullPath)]);
      }

      s1.getRange(2, 1, n, 5).setNumberFormat(FMT_TEXT);
      s1.getRange(2, 6, n, 7).setNumberFormat(FMT_MONEY);
      s1.getRange(2, 13, n, 4).setNumberFormat(FMT_TEXT);
      s1.getRange(2, 17, n, 2).setNumberFormat(FMT_INT);
      s1.getRange(2, 19, n, 1).setNumberFormat(FMT_TEXT);

      s1.getRange(2, 1, n, 7).setValues(agRows);
      setFormulasSafe_(s1.getRange(2, 8, n, 1), hFormulas);
      s1.getRange(2, 9, n, 7).setValues(ioRows);
      s1.getRange(2, 16, n, 2).setValues(pqRows);
      setFormulasSafe_(s1.getRange(2, 18, n, 1), rFormulas);
      s1.getRange(2, 19, n, 1).setValues(sRows);
    }

    var firstGhostRow = n + 2;
    if (oldLastRow >= firstGhostRow) {
      clearRangeContentSafe_(s1.getRange(firstGhostRow, 1, oldLastRow - firstGhostRow + 1, MASTER_COL_COUNT));
    }

    syncDerivedSheetsUnlocked_(ss, s1, cleaned, DEFAULT_STAGNANT_DAYS);
    var actor = resolveOperator_(operator);
    appendAuditLog_(ss, actor, '桌面EXE全量同步', '共' + n + '条', '模式=replace，已同步全部衍生工作表');
    var meta = bumpVersion_(ss, s1, actor);

    return {
      ok: true,
      mode: 'replace',
      version: meta.version,
      totalMembers: n,
      records: toPublicRecords_(cleaned)
    };
  });
}

function buildRollupSummary_(records, phone) {
  var lens = computeThreeLens_(records, DEFAULT_STAGNANT_DAYS);
  var node = lens.nodeMetrics ? lens.nodeMetrics[phone] : null;
  if (!node) return null;
  var rec = null;
  for (var i = 0; i < records.length; i++) {
    if (records[i].phone === phone) { rec = records[i]; break; }
  }
  var parentKey = rec ? (rec.parent || '') : '';
  var topAgency = rec ? (rec.topAgency || ANOMALY_NO_PARENT) : ANOMALY_NO_PARENT;
  var parentNode = (parentKey && lens.nodeMetrics && lens.nodeMetrics[parentKey]) ? lens.nodeMetrics[parentKey] : null;
  var rootNode = (lens.rootMetrics && lens.rootMetrics[topAgency]) ? lens.rootMetrics[topAgency] : null;
  return {
    phone: phone,
    selfCashflow: node.selfCashflow,
    teamDeposit: node.teamDeposit,
    teamActualWithdraw: node.teamActualWithdraw,
    teamCashflow: node.teamCashflow,
    parentPhone: parentNode ? parentKey : topAgency,
    parentTeamDeposit: parentNode ? parentNode.teamDeposit : (rootNode ? rootNode.teamDeposit : 0),
    parentTeamCashflow: parentNode ? parentNode.teamCashflow : (rootNode ? rootNode.teamCashflow : 0),
    topAgency: topAgency,
    topTeamDeposit: rootNode ? rootNode.teamDeposit : 0,
    topTeamCashflow: rootNode ? rootNode.teamCashflow : 0
  };
}

/**
 * 简单编辑触发器：监听用户在主表第 2 行及以下的直接手工编辑，轻量递增版本号。
 * 绝不获取 LockService 锁，且对缺失/部分事件对象安全降级。
 */
function onEdit(e) {
  try {
    if (!e || !e.range) return;
    var sheet = (typeof e.range.getSheet === 'function') ? e.range.getSheet() : null;
    if (!sheet || sheet.getName() !== SHEET_MASTER) return;

    var lastRow = (typeof e.range.getLastRow === 'function')
      ? e.range.getLastRow()
      : (typeof e.range.getRow === 'function' ? e.range.getRow() : 2);
    if (lastRow < 2) return;

    var ss = SpreadsheetApp.getActiveSpreadsheet();
    var tz = getSpreadsheetTz_(ss);
    var nowStr = formatNow_(tz);
    var actor = resolveEditOperator_(e);
    var rowCount = Math.max(0, sheet.getLastRow() - 1);

    var props = getDocProps_();
    if (!props) return;
    var curVer = parseInt(props.getProperty(PROP_VERSION), 10);
    var nextVer = (isFinite(curVer) && curVer >= 1 ? curVer : 1) + 1;
    saveVersionProps_(props, nextVer, nowStr, actor, rowCount);
  } catch (_) {
    // 简单触发器永不向外抛错
  }
}


// ============================================================================
// 3. Public Read & Audit RPCs (F15, F21)
// ============================================================================

/**
 * 轻量级 15 秒轮询接口（不读取整表、不加锁），自动检测直接增删行引起的行数变化。
 */
function getVersion() {
  try {
    var ss = SpreadsheetApp.getActiveSpreadsheet();
    if (!ss) return errorRes_('INTERNAL_ERROR', '无法获取当前活动电子表格');
    var s1 = ss.getSheetByName(SHEET_MASTER);
    if (!s1) return errorRes_('NOT_FOUND', '未找到主工作表：' + SHEET_MASTER);
    var s5 = ss.getSheetByName(SHEET_LOG);

    var meta = readVersionMeta_(ss, s1);
    var logRows = s5 ? Math.max(0, s5.getLastRow() - 1) : 0;

    return {
      ok: true,
      version: meta.version,
      updatedAt: meta.updatedAt,
      updatedBy: meta.updatedBy,
      rowCount: meta.rowCount,
      logRows: logRows
    };
  } catch (err) {
    return errorRes_('INTERNAL_ERROR', extractErrorMessage_(err));
  }
}

/**
 * 读取主表全量数据并计算准确拓扑字段（所有日期均序列化为 YYYY-MM-DD HH:MM:SS 字符串）。
 */
function getTreeState() {
  try {
    var ss = SpreadsheetApp.getActiveSpreadsheet();
    if (!ss) return errorRes_('INTERNAL_ERROR', '无法获取当前活动电子表格');
    var s1 = ss.getSheetByName(SHEET_MASTER);
    if (!s1) return errorRes_('NOT_FOUND', '未找到主工作表：' + SHEET_MASTER);

    var tz = getSpreadsheetTz_(ss);
    var records = readMasterRecords_(s1, tz);
    enrichTopology_(records);

    var meta = readVersionMeta_(ss, s1);
    var currentUser = resolveOperator_(null);
    var spreadsheetUrl = safeGetUrl_(ss);

    return {
      ok: true,
      version: meta.version,
      updatedAt: meta.updatedAt,
      updatedBy: meta.updatedBy,
      currentUser: currentUser,
      spreadsheetUrl: spreadsheetUrl,
      records: toPublicRecords_(records)
    };
  } catch (err) {
    return errorRes_('INTERNAL_ERROR', extractErrorMessage_(err));
  }
}

/**
 * 全表完整性审计：检测重复手机号、精确环路（不含尾巴/无重复）与待归属异常根。
 */
function checkIntegrity() {
  try {
    var ss = SpreadsheetApp.getActiveSpreadsheet();
    if (!ss) return errorRes_('INTERNAL_ERROR', '无法获取当前活动电子表格');
    var s1 = ss.getSheetByName(SHEET_MASTER);
    if (!s1) return errorRes_('NOT_FOUND', '未找到主工作表：' + SHEET_MASTER);

    var tz = getSpreadsheetTz_(ss);
    var records = readMasterRecords_(s1, tz);

    // 1. Duplicate phone scan
    var phoneCounts = Object.create(null);
    var duplicates = [];
    var i;
    for (i = 0; i < records.length; i++) {
      var ph = records[i].phone;
      phoneCounts[ph] = (phoneCounts[ph] || 0) + 1;
    }
    var keys = Object.keys(phoneCounts);
    for (i = 0; i < keys.length; i++) {
      if (phoneCounts[keys[i]] >= 2) {
        duplicates.push(keys[i]);
      }
    }
    duplicates.sort();

    // 2. Functional-graph O(N) iterative 3-color cycle detection
    var parentMap = buildParentMap_(records);
    var cycles = detectGlobalCycles_(parentMap);

    // 3. Topology + 3-lens root ordering for deterministic anomalyRoots (excluding cyclic nodes)
    enrichTopology_(records);
    var lens = computeThreeLens_(records, DEFAULT_STAGNANT_DAYS);
    var anomalyRoots = [];
    for (i = 0; i < lens.orderedRoots.length; i++) {
      var rootName = lens.orderedRoots[i];
      if (rootName !== ANOMALY_CYCLE_ROOT && isAnomalyRoot_(rootName)) {
        anomalyRoots.push(rootName);
      }
    }

    return {
      ok: true,
      duplicates: duplicates,
      cycles: cycles,
      anomalyRoots: anomalyRoots,
      totalMembers: records.length
    };
  } catch (err) {
    return errorRes_('INTERNAL_ERROR', extractErrorMessage_(err));
  }
}


// ============================================================================
// 4. Public Concurrent Mutating RPCs (F16–F21) — Wrapped in withScriptLock_
// ============================================================================

/**
 * 更新单条会员信息（支持所属上级防环路修改、公式保护、注入防护与修改日志）。
 */
function updateMember(payload) {
  return withScriptLock_(function () {
    if (!isPlainObject_(payload)) {
      return errorRes_('INVALID_INPUT', '参数 payload 必须为对象');
    }
    var phone = normalizePhoneStrict_(payload.phone);
    if (!phone) {
      return errorRes_('INVALID_INPUT', '无效的会员手机号');
    }

    var ss = SpreadsheetApp.getActiveSpreadsheet();
    if (!ss) return errorRes_('INTERNAL_ERROR', '无法获取当前活动电子表格');
    var s1 = ss.getSheetByName(SHEET_MASTER);
    if (!s1) return errorRes_('NOT_FOUND', '未找到主工作表：' + SHEET_MASTER);

    var tz = getSpreadsheetTz_(ss);
    var records = readMasterRecords_(s1, tz);

    var targetIdx = -1;
    for (var i = 0; i < records.length; i++) {
      if (records[i].phone === phone) {
        targetIdx = i;
        break;
      }
    }
    if (targetIdx === -1) {
      return errorRes_('NOT_FOUND', '未找到手机号对应的会员：' + phone);
    }

    var existing = records[targetIdx];
    var next = cloneRecord_(existing);
    var diffs = [];

    // Validate & stage parent change (with cycle check BEFORE any write)
    if (payload.parent !== undefined) {
      var pRes = normalizeParentStrict_(payload.parent);
      if (!pRes.ok) return errorRes_('INVALID_INPUT', '所属上级格式非法');
      if (pRes.value !== existing.parent) {
        var parentMap = buildParentMap_(records);
        if (wouldCreateCycle_(parentMap, phone, pRes.value)) {
          return errorRes_('CYCLE_DETECTED', '禁止将上级修改为自己或自己的下级（会产生环路）：' + phone + ' -> ' + pRes.value);
        }
        diffs.push('所属上级:' + (existing.parent || ANOMALY_NO_PARENT) + '->' + (pRes.value || ANOMALY_NO_PARENT));
        next.parent = pRes.value;
      }
    }

    // Validate & stage text fields
    if (payload.id !== undefined) {
      var idRes = normalizeSingleLineTextStrict_(payload.id);
      if (!idRes.ok) return errorRes_('INVALID_INPUT', 'ID 格式非法');
      if (idRes.value !== existing.id) {
        diffs.push('ID:' + existing.id + '->' + idRes.value);
        next.id = idRes.value;
      }
    }
    if (payload.name !== undefined) {
      var nameRes = normalizeFreeTextStrict_(payload.name);
      if (!nameRes.ok) return errorRes_('INVALID_INPUT', '姓名格式非法');
      if (nameRes.value !== existing.name) {
        diffs.push('姓名:' + existing.name + '->' + nameRes.value);
        next.name = nameRes.value;
      }
    }
    if (payload.note !== undefined) {
      var noteRes = normalizeFreeTextStrict_(payload.note);
      if (!noteRes.ok) return errorRes_('INVALID_INPUT', '备注格式非法');
      if (noteRes.value !== existing.note) {
        diffs.push('备注:' + existing.note + '->' + noteRes.value);
        next.note = noteRes.value;
      }
    }

    // Validate & stage date fields
    var dateFields = [
      ['regTime', '注册日期'],
      ['firstDepositTime', '首次充值时间'],
      ['lastLoginTime', '最近登录时间']
    ];
    for (var d = 0; d < dateFields.length; d++) {
      var dfKey = dateFields[d][0];
      var dfLabel = dateFields[d][1];
      if (payload[dfKey] !== undefined) {
        var dtRes = parseInputDateTimeStrict_(payload[dfKey], tz);
        if (!dtRes.ok) return errorRes_('INVALID_INPUT', dfLabel + '日期格式非法');
        if (dtRes.value !== existing[dfKey]) {
          diffs.push(dfLabel + ':' + existing[dfKey] + '->' + dtRes.value);
          next[dfKey] = dtRes.value;
        }
      }
    }

    // Validate & stage numeric money fields
    var moneyFields = [
      ['deposit', '充值金额'],
      ['actualWithdraw', '实际提现金额'],
      ['balance', '会员余额'],
      ['basePosition', '固定底仓'],
      ['rawWithdraw', '原始提现金额'],
      ['totalAssets', '总资产']
    ];
    for (var m = 0; m < moneyFields.length; m++) {
      var mfKey = moneyFields[m][0];
      var mfLabel = moneyFields[m][1];
      if (payload[mfKey] !== undefined) {
        var numRes = parseMoneyStrict_(payload[mfKey]);
        if (!numRes.ok) return errorRes_('INVALID_INPUT', mfLabel + '必须为有效数字');
        if (numRes.value !== existing[mfKey]) {
          diffs.push(mfLabel + ':' + existing[mfKey] + '->' + numRes.value);
          next[mfKey] = numRes.value;
        }
      }
    }

    // Apply in-memory mutation & recompute topology
    records[targetIdx] = next;
    enrichTopology_(records);

    // Formula-safe write on row r: NEVER touch Col H (8) or Col R (18) if formulas intact!
    var rowNum = existing._rowNum;
    s1.getRange(rowNum, 2, 1, 4).setNumberFormat(FMT_TEXT);   // B..E
    s1.getRange(rowNum, 6, 1, 2).setNumberFormat(FMT_MONEY);  // F..G
    s1.getRange(rowNum, 2, 1, 6).setValues([[
      escapeFormulaText_(next.parent),
      escapeFormulaText_(next.id),
      escapeFormulaText_(next.name),
      escapeFormulaText_(next.regTime),
      next.deposit,
      next.actualWithdraw
    ]]);

    s1.getRange(rowNum, 9, 1, 4).setNumberFormat(FMT_MONEY);  // I..L
    s1.getRange(rowNum, 13, 1, 3).setNumberFormat(FMT_TEXT);  // M..O
    s1.getRange(rowNum, 9, 1, 7).setValues([[
      next.balance,
      next.basePosition,
      next.rawWithdraw,
      next.totalAssets,
      escapeFormulaText_(next.note),
      escapeFormulaText_(next.firstDepositTime),
      escapeFormulaText_(next.lastLoginTime)
    ]]);

    // Only heal Col H if missing a formula (never clobber existing formula)
    var hCell = s1.getRange(rowNum, 8, 1, 1);
    var hFormula = (typeof hCell.getFormula === 'function') ? hCell.getFormula() : '=IF';
    if (!hFormula) {
      hCell.setNumberFormat(FMT_MONEY);
      setFormulasSafe_(hCell, [[buildColHFormula_(rowNum)]]);
    }

    // Write P:Q and S in TWO separate batch calls (Col R untouched!)
    writeTopologyCols_(s1, records);

    var operator = resolveOperator_(payload.operator);
    var detail = diffs.length > 0 ? diffs.join('；') : '无字段变更';
    appendAuditLog_(ss, operator, '修改会员', phone, detail);
    var meta = bumpVersion_(ss, s1, operator);

    return {
      ok: true,
      version: meta.version,
      updatedPhone: phone,
      rollupSummary: buildRollupSummary_(records, phone),
      records: toPublicRecords_(records)
    };
  });
}

/**
 * 新增单条会员（校验手机号唯一性 + 完整祖先环路校验 + 写入 H/R 动态公式 + 重算链路）。
 */
function addMember(payload) {
  return withScriptLock_(function () {
    if (!isPlainObject_(payload)) {
      return errorRes_('INVALID_INPUT', '参数 payload 必须为对象');
    }
    var phone = normalizePhoneStrict_(payload.phone);
    if (!phone) {
      return errorRes_('INVALID_INPUT', '无效的会员手机号');
    }

    var ss = SpreadsheetApp.getActiveSpreadsheet();
    if (!ss) return errorRes_('INTERNAL_ERROR', '无法获取当前活动电子表格');
    var s1 = ss.getSheetByName(SHEET_MASTER);
    if (!s1) return errorRes_('NOT_FOUND', '未找到主工作表：' + SHEET_MASTER);

    var tz = getSpreadsheetTz_(ss);
    var records = readMasterRecords_(s1, tz);

    for (var i = 0; i < records.length; i++) {
      if (records[i].phone === phone) {
        return errorRes_('DUPLICATE_PHONE', '手机号已存在：' + phone);
      }
    }

    var pRes = (payload.parent !== undefined) ? normalizeParentStrict_(payload.parent) : { ok: true, value: '' };
    if (!pRes.ok) return errorRes_('INVALID_INPUT', '所属上级格式非法');

    // Full ancestor-walk cycle guard: catches BOTH self-loop AND promoting anomaly root under own descendant!
    var parentMap = buildParentMap_(records);
    if (wouldCreateCycle_(parentMap, phone, pRes.value)) {
      return errorRes_('CYCLE_DETECTED', '新增会员上级指向自身或已有下级，将形成环路：' + phone + ' -> ' + pRes.value);
    }

    var idRes = (payload.id !== undefined) ? normalizeSingleLineTextStrict_(payload.id) : { ok: true, value: '' };
    if (!idRes.ok) return errorRes_('INVALID_INPUT', 'ID 格式非法');
    var nameRes = (payload.name !== undefined) ? normalizeFreeTextStrict_(payload.name) : { ok: true, value: '' };
    if (!nameRes.ok) return errorRes_('INVALID_INPUT', '姓名格式非法');
    var noteRes = (payload.note !== undefined) ? normalizeFreeTextStrict_(payload.note) : { ok: true, value: '' };
    if (!noteRes.ok) return errorRes_('INVALID_INPUT', '备注格式非法');

    var nowStr = formatNow_(tz);
    var regRes = (payload.regTime !== undefined && payload.regTime !== '' && payload.regTime !== null)
      ? parseInputDateTimeStrict_(payload.regTime, tz)
      : { ok: true, value: nowStr };
    if (!regRes.ok) return errorRes_('INVALID_INPUT', '注册日期格式非法');
    if (!regRes.value) regRes.value = nowStr;

    var fdRes = (payload.firstDepositTime !== undefined)
      ? parseInputDateTimeStrict_(payload.firstDepositTime, tz)
      : { ok: true, value: '' };
    if (!fdRes.ok) return errorRes_('INVALID_INPUT', '首次充值时间格式非法');

    var llRes = (payload.lastLoginTime !== undefined)
      ? parseInputDateTimeStrict_(payload.lastLoginTime, tz)
      : { ok: true, value: '' };
    if (!llRes.ok) return errorRes_('INVALID_INPUT', '最近登录时间格式非法');

    var depRes = (payload.deposit !== undefined) ? parseMoneyStrict_(payload.deposit) : { ok: true, value: 0 };
    var awdRes = (payload.actualWithdraw !== undefined) ? parseMoneyStrict_(payload.actualWithdraw) : { ok: true, value: 0 };
    var balRes = (payload.balance !== undefined) ? parseMoneyStrict_(payload.balance) : { ok: true, value: 0 };
    var basRes = (payload.basePosition !== undefined) ? parseMoneyStrict_(payload.basePosition) : { ok: true, value: 0 };
    var rwdRes = (payload.rawWithdraw !== undefined) ? parseMoneyStrict_(payload.rawWithdraw) : { ok: true, value: 0 };
    var tasRes = (payload.totalAssets !== undefined) ? parseMoneyStrict_(payload.totalAssets) : { ok: true, value: 0 };

    if (!depRes.ok || !awdRes.ok || !balRes.ok || !basRes.ok || !rwdRes.ok || !tasRes.ok) {
      return errorRes_('INVALID_INPUT', '金额字段必须为有效数字');
    }

    var oldN = records.length;
    var newRowNum = (oldN > 0 ? records[oldN - 1]._rowNum + 1 : 2);
    var existingCap = detectColRRangeCap_(s1, records);
    var neededCap = Math.max(MIN_RANGE_CAP, newRowNum + 500);
    var needsCapUpgrade = (newRowNum > existingCap);
    var useCap = needsCapUpgrade ? Math.max(existingCap, neededCap) : existingCap;

    var newRec = {
      _rowNum: newRowNum,
      phone: phone,
      parent: pRes.value,
      id: idRes.value,
      name: nameRes.value,
      regTime: regRes.value,
      deposit: depRes.value,
      actualWithdraw: awdRes.value,
      cashflow: calcCashflow_(depRes.value, awdRes.value),
      balance: balRes.value,
      basePosition: basRes.value,
      rawWithdraw: rwdRes.value,
      totalAssets: tasRes.value,
      note: noteRes.value,
      firstDepositTime: fdRes.value,
      lastLoginTime: llRes.value,
      topAgency: ANOMALY_NO_PARENT,
      depth: 1,
      directCount: 0,
      fullPath: ''
    };

    records.push(newRec);
    enrichTopology_(records);

    // Ensure header exists on empty sheet
    ensureMasterHeader_(s1);

    // Pre-apply formats BEFORE writing values on new row
    s1.getRange(newRowNum, 1, 1, 5).setNumberFormat(FMT_TEXT);   // A..E
    s1.getRange(newRowNum, 6, 1, 3).setNumberFormat(FMT_MONEY);  // F..H
    s1.getRange(newRowNum, 9, 1, 4).setNumberFormat(FMT_MONEY);  // I..L
    s1.getRange(newRowNum, 13, 1, 3).setNumberFormat(FMT_TEXT);  // M..O

    s1.getRange(newRowNum, 1, 1, 7).setValues([[
      escapeFormulaText_(newRec.phone),
      escapeFormulaText_(newRec.parent),
      escapeFormulaText_(newRec.id),
      escapeFormulaText_(newRec.name),
      escapeFormulaText_(newRec.regTime),
      newRec.deposit,
      newRec.actualWithdraw
    ]]);
    setFormulasSafe_(s1.getRange(newRowNum, 8, 1, 1), [[buildColHFormula_(newRowNum)]]);

    s1.getRange(newRowNum, 9, 1, 7).setValues([[
      newRec.balance,
      newRec.basePosition,
      newRec.rawWithdraw,
      newRec.totalAssets,
      escapeFormulaText_(newRec.note),
      escapeFormulaText_(newRec.firstDepositTime),
      escapeFormulaText_(newRec.lastLoginTime)
    ]]);

    // Col R formula: only upgrade all rows 2..newRowNum if newRowNum exceeds existingCap; otherwise only write newRowNum
    if (needsCapUpgrade) {
      writeAllColRFormulas_(s1, newRowNum - 1, useCap, records);
    } else {
      s1.getRange(newRowNum, 18, 1, 1).setNumberFormat(FMT_INT);
      setFormulasSafe_(s1.getRange(newRowNum, 18, 1, 1), [[buildColRFormula_(newRowNum, useCap, newRec.phone)]]);
    }

    // Recompute P:Q and S in 2 separate batch calls (never touching Col R)
    writeTopologyCols_(s1, records);

    var operator = resolveOperator_(payload.operator);
    var detail = '上级=' + (newRec.parent || ANOMALY_NO_PARENT)
      + '，充值=' + formatBigCentsFixed2_(toBigCents_(newRec.deposit))
      + '，实提=' + formatBigCentsFixed2_(toBigCents_(newRec.actualWithdraw));
    appendAuditLog_(ss, operator, '新增会员', phone, detail);
    var meta = bumpVersion_(ss, s1, operator);

    return {
      ok: true,
      version: meta.version,
      addedPhone: phone,
      rollupSummary: buildRollupSummary_(records, phone),
      records: toPublicRecords_(records)
    };
  });
}

/**
 * 安全删除会员：支持 'reparent'（默认，直推上移承接上级）与 'cascade'（BFS 级联删除子树）。
 * 均采用单批次整表重写 + 行号公式修复 + Range.clearContent() 清理尾部残留行。
 */
function deleteMember(phone, childStrategy, operator) {
  return withScriptLock_(function () {
    var targetPhone = normalizePhoneStrict_(phone);
    if (!targetPhone) {
      return errorRes_('INVALID_INPUT', '无效的会员手机号');
    }

    var strategy = (childStrategy === undefined || childStrategy === null || childStrategy === '')
      ? 'reparent'
      : String(childStrategy).trim();
    if (strategy !== 'reparent' && strategy !== 'cascade') {
      return errorRes_('INVALID_INPUT', '不支持的删除策略（仅支持 reparent 或 cascade）：' + strategy);
    }

    var ss = SpreadsheetApp.getActiveSpreadsheet();
    if (!ss) return errorRes_('INTERNAL_ERROR', '无法获取当前活动电子表格');
    var s1 = ss.getSheetByName(SHEET_MASTER);
    if (!s1) return errorRes_('NOT_FOUND', '未找到主工作表：' + SHEET_MASTER);

    var tz = getSpreadsheetTz_(ss);
    var oldLastRow = s1.getLastRow();
    var records = readMasterRecords_(s1, tz);

    var targetRec = null;
    var i;
    for (i = 0; i < records.length; i++) {
      if (records[i].phone === targetPhone) {
        targetRec = records[i];
        break;
      }
    }
    if (!targetRec) {
      return errorRes_('NOT_FOUND', '未找到要删除的会员：' + targetPhone);
    }

    var deletedPhones = [];
    var reparentedCount = 0;
    var remaining = [];

    var inheritedParent = '';
    if (strategy === 'reparent') {
      // Guard pre-existing self-loop target (X -> X) AND corrupted 2-/N-cycles (X <-> Y, X -> Y -> Z -> X)
      inheritedParent = (targetRec.parent === targetPhone) ? '' : targetRec.parent;
      deletedPhones.push(targetPhone);

      var remParentMap = new Map();
      for (i = 0; i < records.length; i++) {
        var r0 = records[i];
        if (r0.phone === targetPhone) continue;
        if (!remParentMap.has(r0.phone)) {
          remParentMap.set(r0.phone, r0.parent === targetPhone ? '' : (r0.parent || ''));
        }
      }

      var seenRepPhones = Object.create(null);
      for (i = 0; i < records.length; i++) {
        var r = records[i];
        if (r.phone === targetPhone) continue;
        var copy = cloneRecord_(r);
        var isFirstForPhone = !!(copy.phone && !seenRepPhones[copy.phone]);
        if (copy.phone) seenRepPhones[copy.phone] = true;
        if (copy.parent === targetPhone) {
          var nextParent = (inheritedParent === copy.phone || wouldCreateCycle_(remParentMap, copy.phone, inheritedParent))
            ? ''
            : inheritedParent;
          copy.parent = nextParent;
          if (isFirstForPhone) {
            remParentMap.set(copy.phone, nextParent);
            reparentedCount++;
          }
        }
        remaining.push(copy);
      }
    } else {
      // Iterative visited-set BFS (cycle-safe, zero recursion limit, first-wins dedup)
      var childrenByParent = Object.create(null);
      var seenCasPhones = Object.create(null);
      for (i = 0; i < records.length; i++) {
        var cp = records[i].phone;
        if (!cp || seenCasPhones[cp]) continue;
        seenCasPhones[cp] = true;
        var p = records[i].parent;
        if (p) {
          if (!childrenByParent[p]) childrenByParent[p] = [];
          childrenByParent[p].push(cp);
        }
      }
      var deletedSet = Object.create(null);
      deletedSet[targetPhone] = true;
      var queue = [targetPhone];
      var head = 0;
      while (head < queue.length) {
        var cur = queue[head++];
        deletedPhones.push(cur);
        var kids = childrenByParent[cur] || [];
        for (var k = 0; k < kids.length; k++) {
          if (!deletedSet[kids[k]]) {
            deletedSet[kids[k]] = true;
            queue.push(kids[k]);
          }
        }
      }
      for (i = 0; i < records.length; i++) {
        if (!deletedSet[records[i].phone]) {
          remaining.push(cloneRecord_(records[i]));
        }
      }
    }

    var n = remaining.length;
    var rangeCap = Math.max(MIN_RANGE_CAP, n + 500);

    if (n > 0) {
      enrichTopology_(remaining);

      var agRows = [];
      var hFormulas = [];
      var ioRows = [];
      var pqRows = [];
      var rFormulas = [];
      var sRows = [];

      for (i = 0; i < n; i++) {
        var rec = remaining[i];
        var rNum = i + 2;
        rec._rowNum = rNum;
        agRows.push([
          escapeFormulaText_(rec.phone),
          escapeFormulaText_(rec.parent),
          escapeFormulaText_(rec.id),
          escapeFormulaText_(rec.name),
          escapeFormulaText_(rec.regTime),
          rec.deposit,
          rec.actualWithdraw
        ]);
        hFormulas.push([buildColHFormula_(rNum)]);
        ioRows.push([
          rec.balance,
          rec.basePosition,
          rec.rawWithdraw,
          rec.totalAssets,
          escapeFormulaText_(rec.note),
          escapeFormulaText_(rec.firstDepositTime),
          escapeFormulaText_(rec.lastLoginTime)
        ]);
        pqRows.push([escapeFormulaText_(rec.topAgency), rec.depth]);
        rFormulas.push([buildColRFormula_(rNum, rangeCap, rec.phone)]);
        sRows.push([escapeFormulaText_(rec.fullPath)]);
      }

      // Pre-apply exact text & numeric formats BEFORE writing
      s1.getRange(2, 1, n, 5).setNumberFormat(FMT_TEXT);   // A..E
      s1.getRange(2, 6, n, 7).setNumberFormat(FMT_MONEY);  // F..L (includes H)
      s1.getRange(2, 13, n, 4).setNumberFormat(FMT_TEXT);  // M..P
      s1.getRange(2, 17, n, 2).setNumberFormat(FMT_INT);   // Q..R
      s1.getRange(2, 19, n, 1).setNumberFormat(FMT_TEXT);  // S

      s1.getRange(2, 1, n, 7).setValues(agRows);
      setFormulasSafe_(s1.getRange(2, 8, n, 1), hFormulas);
      s1.getRange(2, 9, n, 7).setValues(ioRows);
      s1.getRange(2, 16, n, 2).setValues(pqRows);
      setFormulasSafe_(s1.getRange(2, 18, n, 1), rFormulas);
      s1.getRange(2, 19, n, 1).setValues(sRows);
    }

    // Clear trailing ghost rows using Range.clearContent() (SINGULAR! NEVER clearContents() on Range!)
    var firstGhostRow = n + 2;
    if (oldLastRow >= firstGhostRow) {
      clearRangeContentSafe_(s1.getRange(firstGhostRow, 1, oldLastRow - firstGhostRow + 1, MASTER_COL_COUNT));
    }

    var actor = resolveOperator_(operator);
    var actionLabel = (strategy === 'reparent') ? '删除会员(下级上移)' : '删除会员(级联删除)';
    var detail = (strategy === 'reparent')
      ? ('策略=reparent，删除1人，' + reparentedCount + '个直推上移至 ' + (inheritedParent || ANOMALY_NO_PARENT))
      : ('策略=cascade，共级联删除 ' + deletedPhones.length + ' 人');
    appendAuditLog_(ss, actor, actionLabel, targetPhone, detail);
    var meta = bumpVersion_(ss, s1, actor);

    return {
      ok: true,
      version: meta.version,
      deletedPhones: deletedPhones,
      reparentedCount: reparentedCount,
      records: toPublicRecords_(remaining)
    };
  });
}

/**
 * 后台新表一键增量合并：
 * - 按手机号匹配更新资金与时间，100% 保留已有非空 ID/姓名/备注
 * - 支持中英双语表头与部分字段更新，重复来行后覆盖前
 * - 固定点多轮防环路解析（支持合法互换并拦截所有环路）
 * - 同锁内无死锁重建衍生工作表 2/3/4
 */
function mergeBackendExport(rows, options) {
  return withScriptLock_(function () {
    if (!Array.isArray(rows)) {
      return errorRes_('INVALID_INPUT', '参数 rows 必须为数组');
    }
    if (options !== undefined && options !== null && !isPlainObject_(options)) {
      return errorRes_('INVALID_INPUT', '参数 options 必须为对象');
    }

    var preserveManualParent = !(options && options.preserveManualParent === false);

    var ss = SpreadsheetApp.getActiveSpreadsheet();
    if (!ss) return errorRes_('INTERNAL_ERROR', '无法获取当前活动电子表格');
    var s1 = ss.getSheetByName(SHEET_MASTER);
    if (!s1) return errorRes_('NOT_FOUND', '未找到主工作表：' + SHEET_MASTER);

    var tz = getSpreadsheetTz_(ss);
    var nowStr = formatNow_(tz);
    var existingRecords = readMasterRecords_(s1, tz);

    var stats = {
      added: 0,
      updated: 0,
      preservedProfiles: 0,
      parentUpdated: 0,
      skippedCycles: 0,
      skippedInvalid: 0
    };

    // 1. Parse & deduplicate incoming rows (last wins)
    var dedupOrder = [];
    var dedupByPhone = Object.create(null);
    var i;
    for (i = 0; i < rows.length; i++) {
      var parsed = parseIncomingMergeRow_(rows[i], tz);
      if (!parsed.ok) {
        stats.skippedInvalid++;
        continue;
      }
      var ph = parsed.data.phone;
      if (!dedupByPhone[ph]) {
        dedupOrder.push(ph);
      }
      dedupByPhone[ph] = parsed.data;
    }

    // 2. Build working copy & lookup index
    var working = [];
    var indexByPhone = Object.create(null);
    for (i = 0; i < existingRecords.length; i++) {
      var copy = cloneRecord_(existingRecords[i]);
      working.push(copy);
      if (indexByPhone[copy.phone] === undefined) {
        indexByPhone[copy.phone] = i;
      }
    }

    var workingParentMap = buildParentMap_(working);
    var pendingParents = [];

    // 3. Stage updates & new rows (defer parent graph changes to fixed-point cycle resolver)
    for (i = 0; i < dedupOrder.length; i++) {
      var phone = dedupOrder[i];
      var inc = dedupByPhone[phone];

      if (indexByPhone[phone] !== undefined) {
        var ex = working[indexByPhone[phone]];

        // 100% preserve existing non-empty ID / 姓名 / 备注
        var hadProfile = (ex.id !== '' || ex.name !== '' || ex.note !== '');
        if (hadProfile) {
          stats.preservedProfiles++;
        }
        if (ex.id === '' && inc.hasId && inc.id !== '') ex.id = inc.id;
        if (ex.name === '' && inc.hasName && inc.name !== '') ex.name = inc.name;
        if (ex.note === '' && inc.hasNote && inc.note !== '') ex.note = inc.note;

        // Timestamps: never clobber existing regTime; only overwrite firstDepositTime/lastLoginTime when incoming non-empty
        if (ex.regTime === '' && inc.hasRegTime && inc.regTime !== '') {
          ex.regTime = inc.regTime;
        }
        if (inc.hasFirstDepositTime && inc.firstDepositTime !== '') {
          ex.firstDepositTime = inc.firstDepositTime;
        }
        if (inc.hasLastLoginTime && inc.lastLoginTime !== '') {
          ex.lastLoginTime = inc.lastLoginTime;
        }

        // Financials: update only present keys (protects partial payloads from zeroing omitted fields)
        if (inc.hasDeposit) ex.deposit = inc.deposit;
        if (inc.hasActualWithdraw) ex.actualWithdraw = inc.actualWithdraw;
        if (inc.hasBalance) ex.balance = inc.balance;
        if (inc.hasBasePosition) ex.basePosition = inc.basePosition;
        if (inc.hasRawWithdraw) ex.rawWithdraw = inc.rawWithdraw;
        if (inc.hasTotalAssets) ex.totalAssets = inc.totalAssets;

        // Parent update (only when preserveManualParent === false)
        if (!preserveManualParent && inc.hasParent && inc.parent !== ex.parent) {
          pendingParents.push({
            rec: ex,
            proposedParent: inc.parent,
            isExisting: true
          });
        }

        stats.updated++;
      } else {
        // New member: initialize parent = '' in workingParentMap first so cycle resolver validates all edges cleanly
        var newRec = {
          _rowNum: working.length + 2,
          phone: phone,
          parent: '',
          id: inc.hasId ? inc.id : '',
          name: inc.hasName ? inc.name : '',
          regTime: (inc.hasRegTime && inc.regTime !== '') ? inc.regTime : nowStr,
          deposit: inc.hasDeposit ? inc.deposit : 0,
          actualWithdraw: inc.hasActualWithdraw ? inc.actualWithdraw : 0,
          cashflow: 0,
          balance: inc.hasBalance ? inc.balance : 0,
          basePosition: inc.hasBasePosition ? inc.basePosition : 0,
          rawWithdraw: inc.hasRawWithdraw ? inc.rawWithdraw : 0,
          totalAssets: inc.hasTotalAssets ? inc.totalAssets : 0,
          note: inc.hasNote ? inc.note : '',
          firstDepositTime: inc.hasFirstDepositTime ? inc.firstDepositTime : '',
          lastLoginTime: inc.hasLastLoginTime ? inc.lastLoginTime : '',
          topAgency: ANOMALY_NO_PARENT,
          depth: 1,
          directCount: 0,
          fullPath: ''
        };
        indexByPhone[phone] = working.length;
        working.push(newRec);
        workingParentMap.set(phone, '');

        if (inc.hasParent && inc.parent !== '') {
          pendingParents.push({
            rec: newRec,
            proposedParent: inc.parent,
            isExisting: false
          });
        }

        stats.added++;
      }
    }

    // 4. Bounded fixed-point cycle-safe parent resolution
    while (pendingParents.length > 0) {
      var deferred = [];
      var appliedThisRound = 0;
      for (i = 0; i < pendingParents.length; i++) {
        var item = pendingParents[i];
        if (!wouldCreateCycle_(workingParentMap, item.rec.phone, item.proposedParent)) {
          item.rec.parent = item.proposedParent;
          workingParentMap.set(item.rec.phone, item.proposedParent);
          if (item.isExisting) stats.parentUpdated++;
          appliedThisRound++;
        } else {
          deferred.push(item);
        }
      }
      if (appliedThisRound === 0) {
        stats.skippedCycles += deferred.length;
        break;
      }
      pendingParents = deferred;
    }

    // 5. Fast return when nothing changed
    if (stats.added === 0 && stats.updated === 0) {
      enrichTopology_(working);
      var metaNoop = readVersionMeta_(ss, s1);
      return {
        ok: true,
        version: metaNoop.version,
        stats: stats,
        records: toPublicRecords_(working)
      };
    }

    // 6. Write Sheet 1 preserving existing Col H and Col R formulas (and repairing H/R if sparse blank gaps compacted!)
    enrichTopology_(working);
    ensureMasterHeader_(s1);

    var oldLastRow = s1.getLastRow();
    var oldN = existingRecords.length;
    var newN = working.length;

    // Detect sparse blank gap compaction BEFORE overwriting working[i]._rowNum
    var hasSparseGaps = false;
    for (i = 0; i < oldN; i++) {
      if (existingRecords[i]._rowNum !== i + 2) {
        hasSparseGaps = true;
        break;
      }
    }

    var existingCap = detectColRRangeCap_(s1, existingRecords);
    var neededCap = Math.max(MIN_RANGE_CAP, newN + 500);
    var useCap = (newN + 1 > existingCap) ? Math.max(existingCap, neededCap) : existingCap;

    var agRows = [];
    var ioRows = [];
    for (i = 0; i < newN; i++) {
      var w = working[i];
      w._rowNum = i + 2;
      agRows.push([
        escapeFormulaText_(w.phone),
        escapeFormulaText_(w.parent),
        escapeFormulaText_(w.id),
        escapeFormulaText_(w.name),
        escapeFormulaText_(w.regTime),
        w.deposit,
        w.actualWithdraw
      ]);
      ioRows.push([
        w.balance,
        w.basePosition,
        w.rawWithdraw,
        w.totalAssets,
        escapeFormulaText_(w.note),
        escapeFormulaText_(w.firstDepositTime),
        escapeFormulaText_(w.lastLoginTime)
      ]);
    }

    // Pre-apply formats (NEVER '@' on H or R, NEVER touch existing H/R on contiguous sheet unless capacity exceeded)
    s1.getRange(2, 1, newN, 5).setNumberFormat(FMT_TEXT);   // A..E
    s1.getRange(2, 6, newN, 2).setNumberFormat(FMT_MONEY);  // F..G
    s1.getRange(2, 9, newN, 4).setNumberFormat(FMT_MONEY);  // I..L
    s1.getRange(2, 13, newN, 3).setNumberFormat(FMT_TEXT);  // M..O

    s1.getRange(2, 1, newN, 7).setValues(agRows);
    s1.getRange(2, 9, newN, 7).setValues(ioRows);

    if (hasSparseGaps) {
      // Sheet was compacted across blank gaps: rebuild BOTH Col H and Col R across all compacted rows 2..newN+1
      var allH = [];
      for (i = 0; i < newN; i++) {
        allH.push([buildColHFormula_(i + 2)]);
      }
      s1.getRange(2, 8, newN, 1).setNumberFormat(FMT_MONEY);
      setFormulasSafe_(s1.getRange(2, 8, newN, 1), allH);
      writeAllColRFormulas_(s1, newN, useCap, working);
    } else if (stats.added > 0) {
      // Contiguous sheet: preserve surgical zero-touch on existing rows' H/R; write H/R ONLY for newly appended rows
      var firstNewRow = oldN + 2;
      var newH = [];
      var newR = [];
      for (i = 0; i < stats.added; i++) {
        var rn = firstNewRow + i;
        newH.push([buildColHFormula_(rn)]);
        newR.push([buildColRFormula_(rn, useCap, working[oldN + i].phone)]);
      }
      s1.getRange(firstNewRow, 8, stats.added, 1).setNumberFormat(FMT_MONEY);
      setFormulasSafe_(s1.getRange(firstNewRow, 8, stats.added, 1), newH);

      if (newN + 1 > existingCap) {
        writeAllColRFormulas_(s1, newN, useCap, working);
      } else {
        s1.getRange(firstNewRow, 18, stats.added, 1).setNumberFormat(FMT_INT);
        setFormulasSafe_(s1.getRange(firstNewRow, 18, stats.added, 1), newR);
      }
    } else if (newN + 1 > existingCap) {
      writeAllColRFormulas_(s1, newN, useCap, working);
    }

    // Clear any trailing ghost rows if source sheet previously had sparse blank gaps
    if (oldLastRow >= newN + 2) {
      clearRangeContentSafe_(s1.getRange(newN + 2, 1, oldLastRow - (newN + 2) + 1, MASTER_COL_COUNT));
    }

    // 7. Sync Sheet 1 P:Q/S + Sheets 2, 3, 4 UNDER THE SAME LOCK (zero nested waitLock!)
    syncDerivedSheetsUnlocked_(ss, s1, working, DEFAULT_STAGNANT_DAYS);

    var operator = resolveOperator_(options && options.operator);
    var detail = '新增 ' + stats.added + '，更新 ' + stats.updated
      + '，保护资料 ' + stats.preservedProfiles
      + '，调线 ' + stats.parentUpdated
      + '，跳过环路 ' + stats.skippedCycles
      + '，忽略无效行 ' + stats.skippedInvalid
      + '（保留手工上级=' + (preserveManualParent ? '是' : '否') + '）';
    appendAuditLog_(ss, operator, '后台增量合并', '批量(' + (stats.added + stats.updated) + ')', detail);
    var meta = bumpVersion_(ss, s1, operator);

    return {
      ok: true,
      version: meta.version,
      stats: stats,
      records: toPublicRecords_(working)
    };
  });
}

/**
 * 批量补录会员 ID / 姓名 / 备注：
 * - 绝不改动资金列 (F..L)、日期列 (E, N, O)、上级 (B) 或公式列 (H, R)
 * - 仅写入 C:D 与 M 列，空字符串不会覆盖已有资料，未找到的手机号返回至 notFoundPhones
 */
function batchImportProfiles(rows, operator) {
  return withScriptLock_(function () {
    if (!Array.isArray(rows)) {
      return errorRes_('INVALID_INPUT', '参数 rows 必须为数组');
    }

    var ss = SpreadsheetApp.getActiveSpreadsheet();
    if (!ss) return errorRes_('INTERNAL_ERROR', '无法获取当前活动电子表格');
    var s1 = ss.getSheetByName(SHEET_MASTER);
    if (!s1) return errorRes_('NOT_FOUND', '未找到主工作表：' + SHEET_MASTER);

    var tz = getSpreadsheetTz_(ss);
    var records = readMasterRecords_(s1, tz);

    var indexByPhone = Object.create(null);
    var i;
    for (i = 0; i < records.length; i++) {
      if (indexByPhone[records[i].phone] === undefined) {
        indexByPhone[records[i].phone] = i;
      }
    }

    var matchedSet = Object.create(null);
    var updatedSet = Object.create(null);
    var notFoundSet = Object.create(null);
    var notFoundPhones = [];

    for (i = 0; i < rows.length; i++) {
      var item = rows[i];
      if (!isPlainObject_(item)) continue;

      var rawPhone = pickFirstPresent_(item, ['phone', '手机号', '会员账号', '账号']);
      if (!rawPhone.present) continue;
      var phone = normalizePhoneStrict_(rawPhone.value);
      if (!phone) continue;

      if (indexByPhone[phone] === undefined) {
        if (!notFoundSet[phone]) {
          notFoundSet[phone] = true;
          notFoundPhones.push(phone);
        }
        continue;
      }

      matchedSet[phone] = true;
      var rec = records[indexByPhone[phone]];
      var changed = false;

      var rawId = pickFirstPresent_(item, ['id', 'ID', '编号', '会员ID']);
      if (rawId.present && rawId.value !== null && rawId.value !== undefined) {
        var idParsed = parseStrictTextField_(rawId.value, true);
        if (idParsed.ok && idParsed.value !== '' && idParsed.value !== rec.id) {
          rec.id = idParsed.value;
          changed = true;
        }
      }

      var rawName = pickFirstPresent_(item, ['name', '姓名', '昵称']);
      if (rawName.present && rawName.value !== null && rawName.value !== undefined) {
        var nameParsed = parseStrictTextField_(rawName.value, false);
        if (nameParsed.ok && nameParsed.value !== '' && nameParsed.value !== rec.name) {
          rec.name = nameParsed.value;
          changed = true;
        }
      }

      var rawNote = pickFirstPresent_(item, ['note', '备注']);
      if (rawNote.present && rawNote.value !== null && rawNote.value !== undefined) {
        var noteParsed = parseStrictTextField_(rawNote.value, false);
        if (noteParsed.ok && noteParsed.value !== '' && noteParsed.value !== rec.note) {
          rec.note = noteParsed.value;
          changed = true;
        }
      }

      if (changed) {
        updatedSet[phone] = true;
      }
    }

    var matchedCount = Object.keys(matchedSet).length;
    var updatedCount = Object.keys(updatedSet).length;
    enrichTopology_(records);

    var version;
    if (updatedCount > 0 && records.length > 0) {
      var lastDataRow = records[records.length - 1]._rowNum;
      var span = Math.max(records.length, lastDataRow - 1);
      var cdRows = [];
      var mRows = [];
      for (i = 0; i < span; i++) {
        cdRows.push(['', '']);
        mRows.push(['']);
      }
      for (i = 0; i < records.length; i++) {
        var idx = records[i]._rowNum - 2;
        cdRows[idx] = [
          escapeFormulaText_(records[i].id),
          escapeFormulaText_(records[i].name)
        ];
        mRows[idx] = [escapeFormulaText_(records[i].note)];
      }

      // Targeted write ONLY to Cols C:D (3..4) and Col M (13)
      s1.getRange(2, 3, span, 2).setNumberFormat(FMT_TEXT);
      s1.getRange(2, 3, span, 2).setValues(cdRows);
      s1.getRange(2, 13, span, 1).setNumberFormat(FMT_TEXT);
      s1.getRange(2, 13, span, 1).setValues(mRows);

      var actor = resolveOperator_(operator);
      var detail = '匹配 ' + matchedCount + ' 人，更新 ' + updatedCount + ' 人，未找到 ' + notFoundPhones.length + ' 人';
      appendAuditLog_(ss, actor, '批量补录资料', '批量(' + updatedCount + ')', detail);
      version = bumpVersion_(ss, s1, actor).version;
    } else {
      version = readVersionMeta_(ss, s1).version;
    }

    return {
      ok: true,
      version: version,
      stats: {
        matched: matchedCount,
        updated: updatedCount,
        notFoundPhones: notFoundPhones
      },
      records: toPublicRecords_(records)
    };
  });
}

/**
 * 内部同步核心：返回公开 RPC 响应对象与精确 BigInt 格式化后的 totalCashflowStr，
 * 供 syncDerivedSheets() 与 syncDerivedSheetsFromMenu() 共享（保持公开 summary 结构不变）。
 */
function syncDerivedSheetsCore_(operator) {
  var totalCashflowStr = '0.00';
  var response = withScriptLock_(function () {
    var ss = SpreadsheetApp.getActiveSpreadsheet();
    if (!ss) return errorRes_('INTERNAL_ERROR', '无法获取当前活动电子表格');
    var s1 = ss.getSheetByName(SHEET_MASTER);
    if (!s1) return errorRes_('NOT_FOUND', '未找到主工作表：' + SHEET_MASTER);

    var tz = getSpreadsheetTz_(ss);
    var records = readMasterRecords_(s1, tz);

    var unlocked = syncDerivedSheetsUnlocked_(ss, s1, records, DEFAULT_STAGNANT_DAYS);
    totalCashflowStr = unlocked.totalCashflowStr;
    var summary = {
      totalMembers: unlocked.totalMembers,
      totalCashflow: unlocked.totalCashflow,
      rootCount: unlocked.rootCount
    };

    var actor = resolveOperator_(operator);
    var detail = '同步 4 张工作表：会员 ' + summary.totalMembers
      + ' 人，全表存取差 ' + totalCashflowStr
      + '，顶层根 ' + summary.rootCount + ' 个';
    appendAuditLog_(ss, actor, '同步衍生表', '全表', detail);
    var meta = bumpVersion_(ss, s1, actor);

    return {
      ok: true,
      version: meta.version,
      updatedSheets: [SHEET_MASTER, SHEET_TREE, SHEET_RADAR, SHEET_AGENCY],
      summary: summary
    };
  });
  return {
    response: response,
    totalCashflowStr: totalCashflowStr
  };
}

/**
 * 同步重算主表 P:Q/S（绝不触碰 R 列公式），并全量清空重建 Sheet 2/3/4（零残留行）。
 */
function syncDerivedSheets(operator) {
  return syncDerivedSheetsCore_(operator).response;
}


// ============================================================================
// 5. Internal Lock-Free Derived Sync & Sheets 2–5 Builders
// ============================================================================

/**
 * 内部无锁衍生表同步器：供 syncDerivedSheets() 与 mergeBackendExport() 复用，彻底杜绝嵌套锁死锁。
 */
function syncDerivedSheetsUnlocked_(ss, s1, records, thresholdDays) {
  enrichTopology_(records);
  var lens = computeThreeLens_(records, thresholdDays);

  // 1. Update Sheet 1 P:Q (cols 16..17) and S (col 19) in 2 separate batch writes (NEVER touch Col R!)
  writeTopologyCols_(s1, records);

  // 2. Rebuild Sheet 2, Sheet 3, Sheet 4 cleanly (Sheet.clearContents() + batch setValues/setFormulas)
  var s1LastRow = (s1 && typeof s1.getLastRow === 'function') ? s1.getLastRow() : 0;
  rebuildSheet2Tree_(ss, records, lens);
  rebuildSheet3Radar_(ss, records, lens);
  rebuildSheet4Agency_(ss, records, lens, s1LastRow);

  return {
    totalMembers: lens.uniqueCount,
    totalCashflow: lens.totalCashflow,
    totalCashflowStr: lens.totalCashflowStr,
    rootCount: lens.orderedRoots.length
  };
}

/**
 * 仅分两次批次写入主表 P:Q (cols 16..17) 与 S (col 19)，严格跳过 R (col 18) 保护 COUNTIF 公式。
 * 同时覆盖尾部已清空 Col A 的残留行（含全表清空场景），防止 Sheet 4 COUNTIF 虚高计数。
 */
function writeTopologyCols_(s1, records) {
  var n = records.length;
  var maxRow = 1;
  var i;
  for (i = 0; i < n; i++) {
    var rn = records[i]._rowNum || (i + 2);
    if (rn > maxRow) maxRow = rn;
  }

  var sheetLastRow = Math.max(1, s1.getLastRow());
  var endRow = Math.max(maxRow, sheetLastRow);
  if (endRow < 2) return;

  var span = endRow - 1;
  var pqRows = [];
  var sRows = [];
  for (i = 0; i < span; i++) {
    pqRows.push(['', '']);
    sRows.push(['']);
  }
  for (i = 0; i < n; i++) {
    var idx = (records[i]._rowNum || (i + 2)) - 2;
    if (idx >= 0 && idx < span) {
      pqRows[idx] = [escapeFormulaText_(records[i].topAgency), records[i].depth];
      sRows[idx] = [escapeFormulaText_(records[i].fullPath)];
    }
  }

  // Call 1: P:Q (cols 16..17)
  s1.getRange(2, 16, span, 1).setNumberFormat(FMT_TEXT);
  s1.getRange(2, 17, span, 1).setNumberFormat(FMT_INT);
  s1.getRange(2, 16, span, 2).setValues(pqRows);

  // Call 2: S (col 19) — Col 18 (R) is never touched!
  s1.getRange(2, 19, span, 1).setNumberFormat(FMT_TEXT);
  s1.getRange(2, 19, span, 1).setValues(sRows);
}

/**
 * 重建 Sheet 2「树状层级缩进视图」(26 列 A..Z，DFS 先序，标准代理线在前、待归属异常根在后)。
 */
function rebuildSheet2Tree_(ss, records, lens) {
  var s2 = getOrCreateSheet_(ss, SHEET_TREE);
  s2.clearContents(); // PLURAL on Sheet

  var headers = [
    '层级树状结构', '归属类别', '所属顶层代理', '层级', '手机号', '所属上级', 'ID', '姓名', '注册日期',
    '个人充值', '个人实际提现', '个人存取差', '个人余额', '个人底仓',
    '直推人数', '团队总人数', '裂变层数', '近30天新增', '近30天有效充值新增',
    '团队现金流(含本人)', '下级纯现金流', '团队余额', '团队底仓',
    '停滞天数', '近30天登录人数', '三透镜诊断标签'
  ];

  var rows = [headers];
  var orderedRoots = lens.orderedRoots;
  var rootMetrics = lens.rootMetrics;
  var nodeMetrics = lens.nodeMetrics;
  var rootChildren = lens.rootChildren;
  var treeChildren = lens.treeChildren;

  function cmpChildren(a, b) {
    return compareNodeMetrics_(nodeMetrics[a.phone], nodeMetrics[b.phone], a.phone, b.phone);
  }

  for (var r = 0; r < orderedRoots.length; r++) {
    var rootName = orderedRoots[r];
    var rm = rootMetrics[rootName];
    var isAnom = isAnomalyRoot_(rootName);
    var rootLabel = isAnom ? ('⚠️ [待归属异常根] ' + rootName) : ('🏢 ' + rootName);
    var rootCategory = isAnom ? '待归属异常根' : '标准代理线';
    var rootTags = [rm.growthTier, rm.cashflowTier].concat(rm.tags).join(' | ');

    rows.push([
      rootLabel.replace(/[\r\n]+/g, ' '),
      rootCategory,
      escapeFormulaText_(rootName),
      'L0',
      escapeFormulaText_(rootName),
      '',
      '',
      '',
      '',
      0,
      0,
      0,
      0,
      0,
      rm.directCount,
      rm.teamSize,
      rm.subDepth,
      rm.new30d,
      rm.paidNew30d,
      rm.teamCashflow,
      rm.subCashflow,
      rm.teamBalance,
      rm.teamBase,
      rm.stagnantDays,
      rm.activeLogin30d,
      rootTags
    ]);

    var l1Kids = (rootChildren[rootName] || []).slice().sort(cmpChildren);
    var dfsStack = [];
    for (var j = l1Kids.length - 1; j >= 0; j--) {
      dfsStack.push({ rec: l1Kids[j], prefix: '', isLast: j === l1Kids.length - 1 });
    }
    while (dfsStack.length > 0) {
      var item = dfsStack.pop();
      var rec = item.rec;
      var prefix = item.prefix;
      var isLast = item.isLast;
      var m = nodeMetrics[rec.phone];
      var branch = isLast ? '└── ' : '├── ';
      var label = prefix + branch + rec.phone + (rec.name ? ' (' + rec.name + ')' : '');
      var category = isAnomalyRoot_(rec.topAgency) ? '待归属异常根' : '标准代理线';
      var tagStr = [m.growthTier, m.cashflowTier].concat(m.tags).join(' | ');

      rows.push([
        label.replace(/[\r\n]+/g, ' '),
        category,
        escapeFormulaText_(rec.topAgency),
        'L' + rec.depth,
        escapeFormulaText_(rec.phone),
        escapeFormulaText_(rec.parent),
        escapeFormulaText_(rec.id),
        escapeFormulaText_(rec.name),
        escapeFormulaText_(rec.regTime),
        rec.deposit,
        rec.actualWithdraw,
        m.selfCashflow,
        rec.balance,
        rec.basePosition,
        m.directCount,
        m.teamSize,
        m.subDepth,
        m.new30d,
        m.paidNew30d,
        m.teamCashflow,
        m.subCashflow,
        m.teamBalance,
        m.teamBase,
        m.stagnantDays,
        m.activeLogin30d,
        tagStr
      ]);

      var kids = (treeChildren[rec.phone] || []).slice().sort(cmpChildren);
      var nextPrefix = prefix + (isLast ? '    ' : '│   ');
      for (var k = kids.length - 1; k >= 0; k--) {
        dfsStack.push({ rec: kids[k], prefix: nextPrefix, isLast: k === kids.length - 1 });
      }
    }
  }

  var totalRows = rows.length;
  // Pre-apply ALL text '@' AND numeric formats BEFORE setValues (Sheet.clearContents preserves stale formats!)
  s2.getRange(1, 1, 1, 26).setNumberFormat(FMT_TEXT);
  if (totalRows > 1) {
    var dataN = totalRows - 1;
    s2.getRange(2, 1, dataN, 9).setNumberFormat(FMT_TEXT);     // A..I
    s2.getRange(2, 10, dataN, 2).setNumberFormat(FMT_MONEY);   // J..K
    s2.getRange(2, 12, dataN, 1).setNumberFormat(FMT_SIGNED);  // L
    s2.getRange(2, 13, dataN, 2).setNumberFormat(FMT_MONEY);   // M..N
    s2.getRange(2, 15, dataN, 5).setNumberFormat(FMT_INT);     // O..S
    s2.getRange(2, 20, dataN, 2).setNumberFormat(FMT_SIGNED);  // T..U
    s2.getRange(2, 22, dataN, 2).setNumberFormat(FMT_MONEY);   // V..W
    s2.getRange(2, 24, dataN, 2).setNumberFormat(FMT_INT);     // X..Y
    s2.getRange(2, 26, dataN, 1).setNumberFormat(FMT_TEXT);    // Z
  }
  s2.getRange(1, 1, totalRows, 26).setValues(rows);

  if (typeof s2.setFrozenRows === 'function') s2.setFrozenRows(1);
}

/**
 * 重建 Sheet 3「团队战力诊断榜」(统一 24 列矩形网格 A..X：代理线主对比 + 核心子团队 + 零裂变抽血老号)。
 */
function rebuildSheet3Radar_(ss, records, lens) {
  var s3 = getOrCreateSheet_(ss, SHEET_RADAR);
  s3.clearContents(); // PLURAL on Sheet

  var WIDTH = 24;
  var T = lens.thresholdDays;
  var rows = [];

  // Row 1: Title Banner
  var bannerCount = (typeof lens.uniqueCount === 'number') ? lens.uniqueCount : records.length;
  rows.push(padRow_([
    '🏆 团队战力诊断榜（基准日: ' + lens.refDateStr
    + ' | 停滞红线: ' + T + '天'
    + ' | 总人数: ' + bannerCount
    + ' | 全表存取差: ' + lens.totalCashflowStr + '）'
  ], WIDTH));

  var sec12Headers = [
    '排名', '归属类别', '代理线/账号', 'ID/姓名', '层级', '所属顶层代理',
    '直推人数', '团队总人数', '裂变层数',
    '近7天新增', '近7天有效新增', '近30天新增', '近30天有效新增', '近60天新增', '近60天有效新增',
    '团队现金流(含本人)', '下级纯现金流', '团队余额', '团队底仓',
    '最近拉新日期', '停滞天数', '近30天登录人数', '增速/现金流分级', '异常诊断标签'
  ];

  // Section 1: Agency Main Comparison (Standard + Anomaly)
  rows.push(padRow_(['一、代理线主对比（标准代理线 + 待归属异常根）'], WIDTH));
  rows.push(sec12Headers);
  var sec1StartRow = rows.length + 1;
  for (var i = 0; i < lens.orderedRoots.length; i++) {
    var rootName = lens.orderedRoots[i];
    var rm = lens.rootMetrics[rootName];
    rows.push([
      i + 1,
      isAnomalyRoot_(rootName) ? '待归属异常根' : '标准代理线',
      escapeFormulaText_(rootName),
      '',
      'L0',
      escapeFormulaText_(rootName),
      rm.directCount,
      rm.teamSize,
      rm.subDepth,
      rm.new7d,
      rm.paidNew7d,
      rm.new30d,
      rm.paidNew30d,
      rm.new60d,
      rm.paidNew60d,
      rm.teamCashflow,
      rm.subCashflow,
      rm.teamBalance,
      rm.teamBase,
      rm.lastRecruitDate || '从未拉新',
      rm.stagnantDays,
      rm.activeLogin30d,
      rm.growthTier + ' / ' + rm.cashflowTier,
      rm.tags.join(' / ')
    ]);
  }
  var sec1Count = lens.orderedRoots.length;

  rows.push(padRow_([], WIDTH));

  // Section 2: Core Sub-Teams (teamSize >= 3)
  rows.push(padRow_(['二、内部核心子团队诊断榜（团队人数 ≥ 3 人）'], WIDTH));
  rows.push(sec12Headers);
  var sec2StartRow = rows.length + 1;

  var coreTeams = [];
  var seenSec2 = Object.create(null);
  for (i = 0; i < records.length; i++) {
    var rec = records[i];
    if (seenSec2[rec.phone]) continue;
    seenSec2[rec.phone] = true;
    var nm = lens.nodeMetrics[rec.phone];
    if (nm && nm.teamSize >= CORE_SUBTEAM_MIN_SIZE) {
      coreTeams.push({ rec: rec, m: nm });
    }
  }
  coreTeams.sort(function (a, b) {
    return compareNodeMetrics_(a.m, b.m, a.rec.phone, b.rec.phone);
  });

  for (i = 0; i < coreTeams.length; i++) {
    var ct = coreTeams[i];
    var idName = [ct.rec.id, ct.rec.name].filter(Boolean).join(' / ');
    rows.push([
      i + 1,
      isAnomalyRoot_(ct.rec.topAgency) ? '待归属异常根' : '标准代理线',
      escapeFormulaText_(ct.rec.phone),
      escapeFormulaText_(idName),
      'L' + ct.rec.depth,
      escapeFormulaText_(ct.rec.topAgency),
      ct.m.directCount,
      ct.m.teamSize,
      ct.m.subDepth,
      ct.m.new7d,
      ct.m.paidNew7d,
      ct.m.new30d,
      ct.m.paidNew30d,
      ct.m.new60d,
      ct.m.paidNew60d,
      ct.m.teamCashflow,
      ct.m.subCashflow,
      ct.m.teamBalance,
      ct.m.teamBase,
      ct.m.lastRecruitDate || '从未拉新',
      ct.m.stagnantDays,
      ct.m.activeLogin30d,
      ct.m.growthTier + ' / ' + ct.m.cashflowTier,
      ct.m.tags.join(' / ')
    ]);
  }
  var sec2Count = coreTeams.length;

  rows.push(padRow_([], WIDTH));

  // Section 3: Zero-Fission Bleeders
  rows.push(padRow_(['三、零裂变纯提现抽血老号排查（注册 ≥ ' + T + ' 天 · 直推 = 0 · 存取差 < 0）'], WIDTH));
  rows.push(padRow_([
    '排名', '手机号', '所属顶层代理', '所属上级', '层级', 'ID', '姓名',
    '注册日期', '注册天数', '最近登录时间', '近30天活跃',
    '个人充值', '个人实际提现', '个人存取差', '个人余额', '诊断标签'
  ], WIDTH));
  var sec3StartRow = rows.length + 1;

  var bleeders = [];
  var seenSec3 = Object.create(null);
  for (i = 0; i < records.length; i++) {
    var bRec = records[i];
    if (seenSec3[bRec.phone]) continue;
    seenSec3[bRec.phone] = true;
    var bm = lens.nodeMetrics[bRec.phone];
    if (bm && bm.isZeroFissionBleeder) {
      bleeders.push({ rec: bRec, m: bm });
    }
  }
  bleeders.sort(function (a, b) {
    if (a.m._selfCashflowBig !== b.m._selfCashflowBig) {
      return a.m._selfCashflowBig < b.m._selfCashflowBig ? -1 : 1;
    }
    if (a.m.selfRegAgeDays !== b.m.selfRegAgeDays) {
      return b.m.selfRegAgeDays - a.m.selfRegAgeDays;
    }
    return a.rec.phone < b.rec.phone ? -1 : (a.rec.phone > b.rec.phone ? 1 : 0);
  });

  var sumDepBig = 0n;
  var sumAwdBig = 0n;
  var sumCFBig = 0n;
  var sumBalBig = 0n;

  for (i = 0; i < bleeders.length; i++) {
    var bl = bleeders[i];
    sumDepBig += toBigCents_(bl.rec.deposit);
    sumAwdBig += toBigCents_(bl.rec.actualWithdraw);
    sumCFBig += bl.m._selfCashflowBig;
    sumBalBig += toBigCents_(bl.rec.balance);

    rows.push(padRow_([
      i + 1,
      escapeFormulaText_(bl.rec.phone),
      escapeFormulaText_(bl.rec.topAgency),
      escapeFormulaText_(bl.rec.parent),
      'L' + bl.rec.depth,
      escapeFormulaText_(bl.rec.id),
      escapeFormulaText_(bl.rec.name),
      escapeFormulaText_(bl.rec.regTime),
      bl.m.selfRegAgeDays,
      escapeFormulaText_(bl.rec.lastLoginTime),
      bl.m.activeLogin30d > 0 ? '活跃' : '未登录',
      bl.rec.deposit,
      bl.rec.actualWithdraw,
      bl.m.selfCashflow,
      bl.rec.balance,
      bl.m.tags.join(' / ')
    ], WIDTH));
  }

  // Section 3 subtotal row
  rows.push(padRow_([
    '小计', '共 ' + bleeders.length + ' 人', '', '', '', '', '', '', '', '', '',
    bigCentsToNumber_(sumDepBig), bigCentsToNumber_(sumAwdBig), bigCentsToNumber_(sumCFBig), bigCentsToNumber_(sumBalBig),
    '🚫 零裂变抽血合计'
  ], WIDTH));

  // Pre-apply ALL text '@' AND numeric formats per section BEFORE setValues
  // (Real Google Sheets Sheet.clearContents() preserves stale '@' formats across re-syncs!)
  s3.getRange(1, 1, 3, WIDTH).setNumberFormat(FMT_TEXT);
  s3.getRange(sec2StartRow - 3, 1, 3, WIDTH).setNumberFormat(FMT_TEXT);
  s3.getRange(sec3StartRow - 3, 1, 3, WIDTH).setNumberFormat(FMT_TEXT);

  if (sec1Count > 0) {
    formatRadarSec12All_(s3, sec1StartRow, sec1Count);
  }
  if (sec2Count > 0) {
    formatRadarSec12All_(s3, sec2StartRow, sec2Count);
  }
  if (bleeders.length > 0) {
    s3.getRange(sec3StartRow, 1, bleeders.length, 1).setNumberFormat(FMT_INT);       // A
    s3.getRange(sec3StartRow, 2, bleeders.length, 7).setNumberFormat(FMT_TEXT);      // B..H
    s3.getRange(sec3StartRow, 9, bleeders.length, 1).setNumberFormat(FMT_INT);       // I
    s3.getRange(sec3StartRow, 10, bleeders.length, 2).setNumberFormat(FMT_TEXT);     // J..K
    s3.getRange(sec3StartRow, 12, bleeders.length, 2).setNumberFormat(FMT_MONEY);    // L..M
    s3.getRange(sec3StartRow, 14, bleeders.length, 1).setNumberFormat(FMT_SIGNED);   // N
    s3.getRange(sec3StartRow, 15, bleeders.length, 1).setNumberFormat(FMT_MONEY);    // O
    s3.getRange(sec3StartRow, 16, bleeders.length, 9).setNumberFormat(FMT_TEXT);     // P..X
  }
  var sec3SubRow = sec3StartRow + bleeders.length;
  s3.getRange(sec3SubRow, 1, 1, 11).setNumberFormat(FMT_TEXT);    // A..K
  s3.getRange(sec3SubRow, 12, 1, 2).setNumberFormat(FMT_MONEY);   // L..M
  s3.getRange(sec3SubRow, 14, 1, 1).setNumberFormat(FMT_SIGNED);  // N
  s3.getRange(sec3SubRow, 15, 1, 1).setNumberFormat(FMT_MONEY);   // O
  s3.getRange(sec3SubRow, 16, 1, 9).setNumberFormat(FMT_TEXT);    // P..X

  s3.getRange(1, 1, rows.length, WIDTH).setValues(rows);

  if (typeof s3.setFrozenRows === 'function') s3.setFrozenRows(1);
}

function formatRadarSec12All_(s3, startRow, count) {
  s3.getRange(startRow, 2, count, 5).setNumberFormat(FMT_TEXT);    // B..F
  s3.getRange(startRow, 20, count, 1).setNumberFormat(FMT_TEXT);   // T
  s3.getRange(startRow, 23, count, 2).setNumberFormat(FMT_TEXT);   // W..X
  formatRadarSec12Numbers_(s3, startRow, count);                   // A, G..O, P..Q, R..S, U..V
}

function formatRadarSec12Numbers_(s3, startRow, count) {
  s3.getRange(startRow, 1, count, 1).setNumberFormat(FMT_INT);      // A
  s3.getRange(startRow, 7, count, 9).setNumberFormat(FMT_INT);      // G..O
  s3.getRange(startRow, 16, count, 2).setNumberFormat(FMT_SIGNED);  // P..Q
  s3.getRange(startRow, 18, count, 2).setNumberFormat(FMT_MONEY);   // R..S
  s3.getRange(startRow, 21, count, 2).setNumberFormat(FMT_INT);     // U..V
}

/**
 * 重建 Sheet 4「代理线汇总统计」(13 列 A..M，全动态跨表 COUNTIF/COUNTIFS/SUMIF/SUM 公式)。
 */
function rebuildSheet4Agency_(ss, records, lens, s1LastRow) {
  var s4 = getOrCreateSheet_(ss, SHEET_AGENCY);
  s4.clearContents(); // PLURAL on Sheet

  var lastRowHint = (typeof s1LastRow === 'number' && isFinite(s1LastRow) && s1LastRow > 0) ? s1LastRow : 0;
  var maxRecRow = 0;
  for (var mr = 0; mr < records.length; mr++) {
    var recRow = records[mr] && records[mr]._rowNum;
    if (typeof recRow === 'number' && recRow > maxRecRow) maxRecRow = recRow;
  }
  var cap = Math.max(MIN_RANGE_CAP, records.length + 500, lastRowHint + 500, maxRecRow + 500);
  var refP = "'" + SHEET_MASTER + "'!$P$2:$P$" + cap;
  var refF = "'" + SHEET_MASTER + "'!$F$2:$F$" + cap;
  var refG = "'" + SHEET_MASTER + "'!$G$2:$G$" + cap;
  var refH = "'" + SHEET_MASTER + "'!$H$2:$H$" + cap;
  var refI = "'" + SHEET_MASTER + "'!$I$2:$I$" + cap;
  var refJ = "'" + SHEET_MASTER + "'!$J$2:$J$" + cap;
  var refK = "'" + SHEET_MASTER + "'!$K$2:$K$" + cap;
  var refL = "'" + SHEET_MASTER + "'!$L$2:$L$" + cap;

  var headers = [
    '归属类别', '代理线 / 顶层根', '团队总人数', '有效充值人数', '充值转化率',
    '团队总充值', '团队实际提现', '团队存取差', '人均存取差',
    '团队会员余额', '团队固定底仓', '团队原始提现', '团队总资产'
  ];

  var stdRoots = [];
  var anomRoots = [];
  for (var i = 0; i < lens.orderedRoots.length; i++) {
    var rn = lens.orderedRoots[i];
    if (isAnomalyRoot_(rn)) anomRoots.push(rn);
    else stdRoots.push(rn);
  }

  var labelRows = [];   // A..B for rows 2..end
  var formulaRows = []; // C..M for rows 2..end

  // Row 2: Full-table totals
  labelRows.push(['全表总计', '全表汇总']);
  formulaRows.push([
    '=COUNTIF(' + refP + ',"<>")',
    '=COUNTIF(' + refF + ',">0")',
    '=IF(C2=0,0,D2/C2)',
    '=SUM(' + refF + ')',
    '=SUM(' + refG + ')',
    '=SUM(' + refH + ')',
    '=IF(C2=0,0,H2/C2)',
    '=SUM(' + refI + ')',
    '=SUM(' + refJ + ')',
    '=SUM(' + refK + ')',
    '=SUM(' + refL + ')'
  ]);

  function makeRootFormulas(r, rootName) {
    var crit = buildCriteriaExpr_('B' + r, rootName);
    return [
      '=COUNTIF(' + refP + ',' + crit + ')',
      '=COUNTIFS(' + refP + ',' + crit + ',' + refF + ',">0")',
      '=IF(C' + r + '=0,0,D' + r + '/C' + r + ')',
      '=SUMIF(' + refP + ',' + crit + ',' + refF + ')',
      '=SUMIF(' + refP + ',' + crit + ',' + refG + ')',
      '=SUMIF(' + refP + ',' + crit + ',' + refH + ')',
      '=IF(C' + r + '=0,0,H' + r + '/C' + r + ')',
      '=SUMIF(' + refP + ',' + crit + ',' + refI + ')',
      '=SUMIF(' + refP + ',' + crit + ',' + refJ + ')',
      '=SUMIF(' + refP + ',' + crit + ',' + refK + ')',
      '=SUMIF(' + refP + ',' + crit + ',' + refL + ')'
    ];
  }

  function makeSubtotalFormulas(r, r1, r2, count) {
    if (count <= 0) {
      return [
        '=0', '=0', '=IF(C' + r + '=0,0,D' + r + '/C' + r + ')',
        '=0', '=0', '=0', '=IF(C' + r + '=0,0,H' + r + '/C' + r + ')',
        '=0', '=0', '=0', '=0'
      ];
    }
    return [
      '=SUM(C' + r1 + ':C' + r2 + ')',
      '=SUM(D' + r1 + ':D' + r2 + ')',
      '=IF(C' + r + '=0,0,D' + r + '/C' + r + ')',
      '=SUM(F' + r1 + ':F' + r2 + ')',
      '=SUM(G' + r1 + ':G' + r2 + ')',
      '=SUM(H' + r1 + ':H' + r2 + ')',
      '=IF(C' + r + '=0,0,H' + r + '/C' + r + ')',
      '=SUM(J' + r1 + ':J' + r2 + ')',
      '=SUM(K' + r1 + ':K' + r2 + ')',
      '=SUM(L' + r1 + ':L' + r2 + ')',
      '=SUM(M' + r1 + ':M' + r2 + ')'
    ];
  }

  // Standard agency rows
  var stdStart = 3;
  for (i = 0; i < stdRoots.length; i++) {
    var rowIdx = 2 + labelRows.length;
    labelRows.push(['标准代理线', escapeFormulaText_(stdRoots[i])]);
    formulaRows.push(makeRootFormulas(rowIdx, stdRoots[i]));
  }
  var stdEnd = stdStart + stdRoots.length - 1;
  var stdSubRow = 2 + labelRows.length;
  labelRows.push(['小计', '标准代理线小计']);
  formulaRows.push(makeSubtotalFormulas(stdSubRow, stdStart, stdEnd, stdRoots.length));

  // Anomaly root rows
  var anomStart = 2 + labelRows.length;
  for (i = 0; i < anomRoots.length; i++) {
    var aRowIdx = 2 + labelRows.length;
    labelRows.push(['待归属异常根', escapeFormulaText_(anomRoots[i])]);
    formulaRows.push(makeRootFormulas(aRowIdx, anomRoots[i]));
  }
  var anomEnd = anomStart + anomRoots.length - 1;
  var anomSubRow = 2 + labelRows.length;
  labelRows.push(['小计', '待归属异常根小计']);
  formulaRows.push(makeSubtotalFormulas(anomSubRow, anomStart, anomEnd, anomRoots.length));

  var dataN = labelRows.length;

  // Header row 1
  s4.getRange(1, 1, 1, 13).setNumberFormat(FMT_TEXT);
  s4.getRange(1, 1, 1, 13).setValues([headers]);

  // Pre-apply ALL text '@' (A..B) AND numeric/percent formats (C..M) BEFORE setValues & setFormulas!
  // (Real Google Sheets Sheet.clearContents() preserves stale '@' formats across re-syncs!)
  s4.getRange(2, 1, dataN, 2).setNumberFormat(FMT_TEXT);    // A..B
  s4.getRange(2, 3, dataN, 2).setNumberFormat(FMT_INT);     // C..D
  s4.getRange(2, 5, dataN, 1).setNumberFormat(FMT_PERCENT); // E
  s4.getRange(2, 6, dataN, 2).setNumberFormat(FMT_MONEY);   // F..G
  s4.getRange(2, 8, dataN, 2).setNumberFormat(FMT_SIGNED);  // H..I
  s4.getRange(2, 10, dataN, 4).setNumberFormat(FMT_MONEY);  // J..M

  s4.getRange(2, 1, dataN, 2).setValues(labelRows);
  setFormulasSafe_(s4.getRange(2, 3, dataN, 11), formulaRows);

  if (typeof s4.setFrozenRows === 'function') s4.setFrozenRows(1);
}

/**
 * 追加 Sheet 5「修改日志」审计行（自动建表、全列前置 '@' 格式，绝不盲用 appendRow）。
 */
function appendAuditLog_(ss, operator, action, targetPhone, detail) {
  var s5 = getOrCreateSheet_(ss, SHEET_LOG);
  if (s5.getLastRow() === 0) {
    s5.getRange(1, 1, 1, 5).setNumberFormat(FMT_TEXT);
    s5.getRange(1, 1, 1, 5).setValues([LOG_HEADERS]);
  }
  var tz = getSpreadsheetTz_(ss);
  var ts = formatNow_(tz);
  var nextRow = Math.max(2, s5.getLastRow() + 1);
  s5.getRange(nextRow, 1, 1, 5).setNumberFormat(FMT_TEXT);
  s5.getRange(nextRow, 1, 1, 5).setValues([[
    ts,
    escapeFormulaText_(operator || '协作成员'),
    escapeFormulaText_(action || ''),
    escapeFormulaText_(String(targetPhone == null ? '' : targetPhone).trim()),
    escapeFormulaText_(detail || '')
  ]]);
}


// ============================================================================
// 6. Canonical Topology, Cycle Detection & 3-Lens Integer-Cent Engine
// ============================================================================

/**
 * 构建 phone -> parent 映射（首次出现优先，防止手工重复行引发震荡）。
 */
function buildParentMap_(records) {
  var map = new Map();
  for (var i = 0; i < records.length; i++) {
    var ph = records[i].phone;
    if (!map.has(ph)) {
      map.set(ph, records[i].parent || '');
    }
  }
  return map;
}

/**
 * O(depth) 有界祖先回溯环路检测：
 * 判断将 nodePhone 的上级设为 candidateParent 是否会产生环路或接入已有损坏环路。
 */
function wouldCreateCycle_(parentMap, nodePhone, candidateParent) {
  if (!candidateParent) return false;
  if (candidateParent === nodePhone) return true;

  var visited = new Set([nodePhone]);
  var curr = candidateParent;
  var maxSteps = parentMap.size + 2;
  var steps = 0;

  while (curr) {
    if (steps > maxSteps) return true;
    if (curr === nodePhone) return true;
    if (visited.has(curr)) return true;
    visited.add(curr);
    if (!parentMap.has(curr)) return false; // 到达外部顶层根（如 代理01A线 / admin）
    curr = parentMap.get(curr) || '';
    steps++;
  }
  return false; // 到达空白上级根（如 13800000000 -> ""），无环路
}

/**
 * 迭代式 O(N) 三色有向功能图环路检测（零递归栈溢出风险、仅输出精确简单环、按字典序规范化去重）。
 */
function detectGlobalCycles_(parentMap) {
  var state = new Map(); // 0=未访问, 1=当前路径, 2=已归类
  var cycles = [];
  var seenCanon = Object.create(null);

  parentMap.forEach(function (_parent, startPhone) {
    if ((state.get(startPhone) || 0) !== 0) return;

    var path = [];
    var pathIndex = new Map();
    var curr = startPhone;

    while (curr && parentMap.has(curr)) {
      var st = state.get(curr) || 0;
      if (st === 2) break;
      if (st === 1) {
        var rawCycle = path.slice(pathIndex.get(curr));
        var canon = canonicalizeCycle_(rawCycle);
        var sig = canon.join('\u0001');
        if (!seenCanon[sig]) {
          seenCanon[sig] = true;
          cycles.push(canon);
        }
        break;
      }
      state.set(curr, 1);
      pathIndex.set(curr, path.length);
      path.push(curr);
      curr = parentMap.get(curr) || '';
    }

    for (var i = 0; i < path.length; i++) {
      state.set(path[i], 2);
    }
  });

  cycles.sort(function (a, b) {
    var sa = a.join(',');
    var sb = b.join(',');
    return sa < sb ? -1 : (sa > sb ? 1 : 0);
  });
  return cycles;
}

function canonicalizeCycle_(cycle) {
  if (cycle.length <= 1) return cycle.slice();
  var minIdx = 0;
  for (var i = 1; i < cycle.length; i++) {
    if (cycle[i] < cycle[minIdx]) minIdx = i;
  }
  return cycle.slice(minIdx).concat(cycle.slice(0, minIdx));
}

/**
 * 解析单节点至顶层根的有界链路（对主表手工环路免疫，永不死循环）。
 */
function resolveLineage_(phone, parentMap) {
  var chain = [phone];
  var visited = new Set([phone]);
  var curr = parentMap.get(phone) || '';
  var isCycle = false;

  while (curr) {
    if (visited.has(curr)) {
      isCycle = true;
      break;
    }
    visited.add(curr);
    chain.push(curr);
    if (!parentMap.has(curr)) break;
    curr = parentMap.get(curr) || '';
  }

  if (isCycle) {
    return {
      topAgency: ANOMALY_CYCLE_ROOT,
      depth: chain.length,
      fullPath: '[环路] ' + chain.slice().reverse().join(' > '),
      isCycle: true
    };
  }

  var last = chain[chain.length - 1];
  if (!parentMap.has(last)) {
    return {
      topAgency: last,
      depth: chain.length - 1,
      fullPath: chain.slice().reverse().join(' > '),
      isCycle: false
    };
  }

  return {
    topAgency: ANOMALY_NO_PARENT,
    depth: chain.length,
    fullPath: ANOMALY_NO_PARENT + ' > ' + chain.slice().reverse().join(' > '),
    isCycle: false
  };
}

/**
 * 原地补全每条记录的 cashflow / topAgency / depth / directCount / fullPath。
 */
function enrichTopology_(records) {
  var parentMap = buildParentMap_(records);
  var directCounts = Object.create(null);
  var i;

  parentMap.forEach(function (p) {
    if (p) {
      directCounts[p] = (directCounts[p] || 0) + 1;
    }
  });

  for (i = 0; i < records.length; i++) {
    var r = records[i];
    r.cashflow = calcCashflow_(r.deposit, r.actualWithdraw);
    var lin = resolveLineage_(r.phone, parentMap);
    r.topAgency = lin.topAgency;
    r.depth = lin.depth;
    r.directCount = lin.isCycle ? 0 : (directCounts[r.phone] || 0);
    r.fullPath = lin.fullPath;
    r._isCycle = lin.isCycle;
  }
}

/**
 * 权威三透镜引擎（严格整数分 + UTC 自然日闭区间 0 <= diffDays <= W）。
 * 与 Python Decimal ground truth 在 1,061 节点 + 9 顶层根 × 29 指标上 0 偏差。
 */
function computeThreeLens_(records, thresholdDays) {
  var T = (typeof thresholdDays === 'number' && isFinite(thresholdDays) && thresholdDays > 0)
    ? thresholdDays
    : DEFAULT_STAGNANT_DAYS;

  var refMs = computeRefDateMs_(records);
  var refDateStr = formatUtcDate_(refMs);

  var byPhone = Object.create(null);
  var treeChildren = Object.create(null);
  var rootChildren = Object.create(null);
  var rootSet = Object.create(null);
  var i;

  for (i = 0; i < records.length; i++) {
    var r = records[i];
    if (!byPhone[r.phone]) {
      byPhone[r.phone] = r;
      treeChildren[r.phone] = [];
    }
  }

  var totalCashflowBig = 0n;
  for (i = 0; i < records.length; i++) {
    var rec = records[i];
    if (byPhone[rec.phone] !== rec) continue; // skip duplicate phone rows in tree graph
    totalCashflowBig += (toBigCents_(rec.deposit) - toBigCents_(rec.actualWithdraw));

    var top = rec.topAgency || ANOMALY_NO_PARENT;
    rootSet[top] = true;
    if (!rootChildren[top]) rootChildren[top] = [];

    if (!rec._isCycle && rec.parent && byPhone[rec.parent] && !byPhone[rec.parent]._isCycle) {
      treeChildren[rec.parent].push(rec);
    } else {
      rootChildren[top].push(rec);
    }
  }

  var nodeMetrics = Object.create(null);
  var visitState = Object.create(null); // 1 = in-progress, 2 = finished
  var postOrder = [];

  for (i = 0; i < records.length; i++) {
    var startRec = records[i];
    if (byPhone[startRec.phone] !== startRec) continue;
    if (visitState[startRec.phone]) continue;

    var dfsStack = [{ rec: startRec, expanded: false }];
    while (dfsStack.length > 0) {
      var frame = dfsStack.pop();
      var fRec = frame.rec;
      var fPhone = fRec.phone;
      if (frame.expanded) {
        if (visitState[fPhone] !== 2) {
          visitState[fPhone] = 2;
          postOrder.push(fRec);
        }
        continue;
      }
      if (visitState[fPhone]) continue;
      visitState[fPhone] = 1;
      dfsStack.push({ rec: fRec, expanded: true });
      var chList = treeChildren[fPhone] || [];
      for (var ci = chList.length - 1; ci >= 0; ci--) {
        if (!visitState[chList[ci].phone]) {
          dfsStack.push({ rec: chList[ci], expanded: false });
        }
      }
    }
  }

  for (var po = 0; po < postOrder.length; po++) {
    var curRec = postOrder[po];
    var selfDepBig = toBigCents_(curRec.deposit);
    var selfAwdBig = toBigCents_(curRec.actualWithdraw);
    var selfCFBig = selfDepBig - selfAwdBig;
    var selfBalBig = toBigCents_(curRec.balance);
    var selfBaseBig = toBigCents_(curRec.basePosition);
    var selfRawWdBig = toBigCents_(curRec.rawWithdraw);
    var selfAssetsBig = toBigCents_(curRec.totalAssets);
    var selfPaid = selfDepBig > 0n ? 1 : 0;

    var regMs = parseUtcDateMs_(curRec.regTime);
    var loginMs = parseUtcDateMs_(curRec.lastLoginTime);
    var regDiff = regMs !== null ? diffUtcDays_(refMs, regMs) : null;
    var loginDiff = loginMs !== null ? diffUtcDays_(refMs, loginMs) : null;

    var teamSize = 1;
    var paidCount = selfPaid;
    var teamDepBig = selfDepBig;
    var teamAwdBig = selfAwdBig;
    var teamBalBig = selfBalBig;
    var teamBaseBig = selfBaseBig;
    var teamRawWdBig = selfRawWdBig;
    var teamAssetsBig = selfAssetsBig;

    var in7 = (regDiff !== null && regDiff >= 0 && regDiff <= 7);
    var in30 = (regDiff !== null && regDiff >= 0 && regDiff <= 30);
    var in60 = (regDiff !== null && regDiff >= 0 && regDiff <= 60);

    var new7d = in7 ? 1 : 0;
    var paidNew7d = (in7 && selfPaid) ? 1 : 0;
    var new30d = in30 ? 1 : 0;
    var paidNew30d = (in30 && selfPaid) ? 1 : 0;
    var new60d = in60 ? 1 : 0;
    var paidNew60d = (in60 && selfPaid) ? 1 : 0;
    var activeLogin30d = (loginDiff !== null && loginDiff >= 0 && loginDiff <= LOGIN_ACTIVE_WINDOW_DAYS) ? 1 : 0;

    var subDepth = 0;
    var maxDescRegMs = null;
    var maxSubtreeRegMs = regMs;

    var kids = treeChildren[curRec.phone] || [];
    for (var k = 0; k < kids.length; k++) {
      var cm = nodeMetrics[kids[k].phone] || createEmptyMetric_(0);
      teamSize += cm.teamSize;
      paidCount += cm.paidCount;
      teamDepBig += cm._teamDepositBig;
      teamAwdBig += cm._teamActualWithdrawBig;
      teamBalBig += cm._teamBalanceBig;
      teamBaseBig += cm._teamBaseBig;
      teamRawWdBig += cm._teamRawWithdrawBig;
      teamAssetsBig += cm._teamTotalAssetsBig;

      new7d += cm.new7d;
      paidNew7d += cm.paidNew7d;
      new30d += cm.new30d;
      paidNew30d += cm.paidNew30d;
      new60d += cm.new60d;
      paidNew60d += cm.paidNew60d;
      activeLogin30d += cm.activeLogin30d;

      if (cm.subDepth + 1 > subDepth) subDepth = cm.subDepth + 1;
      if (cm._maxSubtreeRegMs !== null) {
        if (maxDescRegMs === null || cm._maxSubtreeRegMs > maxDescRegMs) {
          maxDescRegMs = cm._maxSubtreeRegMs;
        }
        if (maxSubtreeRegMs === null || cm._maxSubtreeRegMs > maxSubtreeRegMs) {
          maxSubtreeRegMs = cm._maxSubtreeRegMs;
        }
      }
    }

    var teamCFBig = teamDepBig - teamAwdBig;
    var subCFBig = teamCFBig - selfCFBig;
    var directCount = kids.length;

    var lastRecMs = (directCount >= 1) ? maxDescRegMs : null;
    var lastRecruitDate = lastRecMs !== null ? formatUtcDate_(lastRecMs) : '';
    var selfRegAgeDays = regMs !== null ? Math.max(0, diffUtcDays_(refMs, regMs)) : 0;
    var baseMs = lastRecMs !== null ? lastRecMs : regMs;
    var stagnantDays = baseMs !== null ? Math.max(0, diffUtcDays_(refMs, baseMs)) : 0;

    var diag = classifyDiagnostics_(
      false, directCount, teamSize, teamDepBig, teamCFBig,
      selfCFBig, selfRegAgeDays, stagnantDays, activeLogin30d,
      new30d, paidNew30d, T
    );

    nodeMetrics[curRec.phone] = attachBigMetrics_({
      directCount: directCount,
      teamSize: teamSize,
      subDepth: subDepth,
      paidCount: paidCount,
      selfCashflowCents: Number(selfCFBig),
      selfCashflow: bigCentsToNumber_(selfCFBig),
      teamDepositCents: Number(teamDepBig),
      teamDeposit: bigCentsToNumber_(teamDepBig),
      teamActualWithdrawCents: Number(teamAwdBig),
      teamActualWithdraw: bigCentsToNumber_(teamAwdBig),
      teamCashflowCents: Number(teamCFBig),
      teamCashflow: bigCentsToNumber_(teamCFBig),
      subCashflowCents: Number(subCFBig),
      subCashflow: bigCentsToNumber_(subCFBig),
      teamBalanceCents: Number(teamBalBig),
      teamBalance: bigCentsToNumber_(teamBalBig),
      teamBaseCents: Number(teamBaseBig),
      teamBase: bigCentsToNumber_(teamBaseBig),
      teamRawWithdrawCents: Number(teamRawWdBig),
      teamRawWithdraw: bigCentsToNumber_(teamRawWdBig),
      teamTotalAssetsCents: Number(teamAssetsBig),
      teamTotalAssets: bigCentsToNumber_(teamAssetsBig),
      new7d: new7d,
      paidNew7d: paidNew7d,
      new30d: new30d,
      paidNew30d: paidNew30d,
      new60d: new60d,
      paidNew60d: paidNew60d,
      activeLogin30d: activeLogin30d,
      lastRecruitDate: lastRecruitDate,
      selfRegAgeDays: selfRegAgeDays,
      stagnantDays: stagnantDays,
      isShellFission: diag.isShellFission,
      isDormant: diag.isDormant,
      isLyingFlat: diag.isLyingFlat,
      isZeroFissionBleeder: diag.isZeroFissionBleeder,
      growthTier: diag.growthTier,
      cashflowTier: diag.cashflowTier,
      tags: diag.tags,
      _maxSubtreeRegMs: maxSubtreeRegMs
    }, {
      selfCFBig: selfCFBig,
      teamDepBig: teamDepBig,
      teamAwdBig: teamAwdBig,
      teamCFBig: teamCFBig,
      subCFBig: subCFBig,
      teamBalBig: teamBalBig,
      teamBaseBig: teamBaseBig,
      teamRawWdBig: teamRawWdBig,
      teamAssetsBig: teamAssetsBig
    });
  }

  // Aggregate L0 virtual roots
  var rootMetrics = Object.create(null);
  var allRoots = Object.keys(rootSet);

  for (i = 0; i < allRoots.length; i++) {
    var rootName = allRoots[i];
    var l1List = rootChildren[rootName] || [];
    var rTeamSize = 0;
    var rPaidCount = 0;
    var rDepBig = 0n;
    var rAwdBig = 0n;
    var rBalBig = 0n;
    var rBaseBig = 0n;
    var rRawWdBig = 0n;
    var rAssetsBig = 0n;
    var rNew7 = 0, rPaid7 = 0, rNew30 = 0, rPaid30 = 0, rNew60 = 0, rPaid60 = 0;
    var rAct30 = 0;
    var rMaxDepth = 0;
    var rMaxRegMs = null;

    for (var j = 0; j < l1List.length; j++) {
      var l1m = nodeMetrics[l1List[j].phone];
      rTeamSize += l1m.teamSize;
      rPaidCount += l1m.paidCount;
      rDepBig += l1m._teamDepositBig;
      rAwdBig += l1m._teamActualWithdrawBig;
      rBalBig += l1m._teamBalanceBig;
      rBaseBig += l1m._teamBaseBig;
      rRawWdBig += l1m._teamRawWithdrawBig;
      rAssetsBig += l1m._teamTotalAssetsBig;
      rNew7 += l1m.new7d;
      rPaid7 += l1m.paidNew7d;
      rNew30 += l1m.new30d;
      rPaid30 += l1m.paidNew30d;
      rNew60 += l1m.new60d;
      rPaid60 += l1m.paidNew60d;
      rAct30 += l1m.activeLogin30d;
      if (l1m.subDepth + 1 > rMaxDepth) rMaxDepth = l1m.subDepth + 1;
      if (l1m._maxSubtreeRegMs !== null && (rMaxRegMs === null || l1m._maxSubtreeRegMs > rMaxRegMs)) {
        rMaxRegMs = l1m._maxSubtreeRegMs;
      }
    }

    var rCFBig = rDepBig - rAwdBig;
    var rLastRec = rMaxRegMs !== null ? formatUtcDate_(rMaxRegMs) : '';
    var rStag = rMaxRegMs !== null ? Math.max(0, diffUtcDays_(refMs, rMaxRegMs)) : 0;

    var rDiag = classifyDiagnostics_(
      true, l1List.length, rTeamSize, rDepBig, rCFBig,
      0n, rStag, rStag, rAct30,
      rNew30, rPaid30, T
    );

    rootMetrics[rootName] = attachBigMetrics_({
      directCount: l1List.length,
      teamSize: rTeamSize,
      subDepth: rMaxDepth,
      maxDepth: rMaxDepth,
      paidCount: rPaidCount,
      selfCashflowCents: 0,
      selfCashflow: 0,
      teamDepositCents: Number(rDepBig),
      teamDeposit: bigCentsToNumber_(rDepBig),
      teamActualWithdrawCents: Number(rAwdBig),
      teamActualWithdraw: bigCentsToNumber_(rAwdBig),
      teamCashflowCents: Number(rCFBig),
      teamCashflow: bigCentsToNumber_(rCFBig),
      subCashflowCents: Number(rCFBig),
      subCashflow: bigCentsToNumber_(rCFBig),
      teamBalanceCents: Number(rBalBig),
      teamBalance: bigCentsToNumber_(rBalBig),
      teamBaseCents: Number(rBaseBig),
      teamBase: bigCentsToNumber_(rBaseBig),
      teamRawWithdrawCents: Number(rRawWdBig),
      teamRawWithdraw: bigCentsToNumber_(rRawWdBig),
      teamTotalAssetsCents: Number(rAssetsBig),
      teamTotalAssets: bigCentsToNumber_(rAssetsBig),
      new7d: rNew7,
      paidNew7d: rPaid7,
      new30d: rNew30,
      paidNew30d: rPaid30,
      new60d: rNew60,
      paidNew60d: rPaid60,
      activeLogin30d: rAct30,
      lastRecruitDate: rLastRec,
      selfRegAgeDays: rStag,
      stagnantDays: rStag,
      isShellFission: rDiag.isShellFission,
      isDormant: rDiag.isDormant,
      isLyingFlat: rDiag.isLyingFlat,
      isZeroFissionBleeder: false,
      growthTier: rDiag.growthTier,
      cashflowTier: rDiag.cashflowTier,
      tags: rDiag.tags
    }, {
      selfCFBig: 0n,
      teamDepBig: rDepBig,
      teamAwdBig: rAwdBig,
      teamCFBig: rCFBig,
      subCFBig: rCFBig,
      teamBalBig: rBalBig,
      teamBaseBig: rBaseBig,
      teamRawWdBig: rRawWdBig,
      teamAssetsBig: rAssetsBig
    });
  }

  // Deterministic root ordering: standard agencies first, then anomaly roots
  var stdRoots = [];
  var anomRoots = [];
  for (i = 0; i < allRoots.length; i++) {
    if (isAnomalyRoot_(allRoots[i])) anomRoots.push(allRoots[i]);
    else stdRoots.push(allRoots[i]);
  }

  function cmpRoots(a, b) {
    var ma = rootMetrics[a], mb = rootMetrics[b];
    if (ma.teamSize !== mb.teamSize) return mb.teamSize - ma.teamSize;
    if (ma.paidNew30d !== mb.paidNew30d) return mb.paidNew30d - ma.paidNew30d;
    if (ma.new30d !== mb.new30d) return mb.new30d - ma.new30d;
    if (ma._teamCashflowBig !== mb._teamCashflowBig) return mb._teamCashflowBig > ma._teamCashflowBig ? 1 : -1;
    var aUn = (a === ANOMALY_NO_PARENT) ? 1 : 0;
    var bUn = (b === ANOMALY_NO_PARENT) ? 1 : 0;
    if (aUn !== bUn) return aUn - bUn;
    return a < b ? -1 : (a > b ? 1 : 0);
  }

  stdRoots.sort(cmpRoots);
  anomRoots.sort(cmpRoots);

  return {
    thresholdDays: T,
    refMs: refMs,
    refDateStr: refDateStr,
    uniqueCount: postOrder.length,
    totalCashflow: bigCentsToNumber_(totalCashflowBig),
    totalCashflowStr: formatBigCentsFixed2_(totalCashflowBig),
    orderedRoots: stdRoots.concat(anomRoots),
    rootMetrics: rootMetrics,
    nodeMetrics: nodeMetrics,
    rootChildren: rootChildren,
    treeChildren: treeChildren
  };
}

function attachBigMetrics_(obj, m) {
  Object.defineProperties(obj, {
    _selfCashflowBig:       { value: m.selfCFBig,     enumerable: false, writable: true, configurable: true },
    _teamDepositBig:        { value: m.teamDepBig,    enumerable: false, writable: true, configurable: true },
    _teamActualWithdrawBig: { value: m.teamAwdBig,    enumerable: false, writable: true, configurable: true },
    _teamCashflowBig:       { value: m.teamCFBig,     enumerable: false, writable: true, configurable: true },
    _subCashflowBig:        { value: m.subCFBig,      enumerable: false, writable: true, configurable: true },
    _teamBalanceBig:        { value: m.teamBalBig,    enumerable: false, writable: true, configurable: true },
    _teamBaseBig:           { value: m.teamBaseBig,   enumerable: false, writable: true, configurable: true },
    _teamRawWithdrawBig:    { value: m.teamRawWdBig,  enumerable: false, writable: true, configurable: true },
    _teamTotalAssetsBig:    { value: m.teamAssetsBig, enumerable: false, writable: true, configurable: true }
  });
  return obj;
}

function classifyDiagnostics_(
  isVirtual, directCount, teamSize, teamDepBig, teamCFBig,
  selfCFBig, selfRegAgeDays, stagnantDays, activeLogin30d,
  new30d, paidNew30d, T
) {
  var depB = typeof teamDepBig === 'bigint' ? teamDepBig : BigInt(Math.round(teamDepBig || 0));
  var tcfB = typeof teamCFBig === 'bigint' ? teamCFBig : BigInt(Math.round(teamCFBig || 0));
  var scfB = typeof selfCFBig === 'bigint' ? selfCFBig : BigInt(Math.round(selfCFBig || 0));

  var isShellFission = (teamSize >= SHELL_MIN_TEAM_SIZE && depB === 0n);
  var isDormant = (stagnantDays >= T && activeLogin30d === 0);
  var isLyingFlat = (stagnantDays >= T && activeLogin30d > 0);
  var isZeroFissionBleeder = (!isVirtual && directCount === 0 && selfRegAgeDays >= T && scfB < 0n);

  var growthTier;
  if (paidNew30d >= 10) growthTier = '🔥 爆发';
  else if (paidNew30d >= 1) growthTier = '📈 增长';
  else if (new30d >= 1 && !isShellFission) growthTier = '🌱 萌芽';
  else if (isShellFission) growthTier = '🫧 空壳裂变';
  else growthTier = '🧊 无新增';

  var cashflowTier;
  if (tcfB >= CASHFLOW_COW_BIG) cashflowTier = '💎 现金牛';
  else if (tcfB > 0n) cashflowTier = '💰 正现金流';
  else if (tcfB === 0n) cashflowTier = '➖ 持平';
  else cashflowTier = '🩸 失血';

  var tags = [];
  if (isShellFission) tags.push('🫧 空壳裂变');
  if (isDormant) tags.push('💀 彻底休眠');
  if (isLyingFlat) tags.push('🛋️ 在线躺平');
  if (isZeroFissionBleeder) tags.push('🚫 零裂变抽血');

  return {
    isShellFission: isShellFission,
    isDormant: isDormant,
    isLyingFlat: isLyingFlat,
    isZeroFissionBleeder: isZeroFissionBleeder,
    growthTier: growthTier,
    cashflowTier: cashflowTier,
    tags: tags
  };
}

function createEmptyMetric_(directCount) {
  return attachBigMetrics_({
    directCount: directCount,
    teamSize: 0,
    subDepth: 0,
    paidCount: 0,
    selfCashflowCents: 0,
    selfCashflow: 0,
    teamDepositCents: 0,
    teamDeposit: 0,
    teamActualWithdrawCents: 0,
    teamActualWithdraw: 0,
    teamCashflowCents: 0,
    teamCashflow: 0,
    subCashflowCents: 0,
    subCashflow: 0,
    teamBalanceCents: 0,
    teamBalance: 0,
    teamBaseCents: 0,
    teamBase: 0,
    teamRawWithdrawCents: 0,
    teamRawWithdraw: 0,
    teamTotalAssetsCents: 0,
    teamTotalAssets: 0,
    new7d: 0,
    paidNew7d: 0,
    new30d: 0,
    paidNew30d: 0,
    new60d: 0,
    paidNew60d: 0,
    activeLogin30d: 0,
    lastRecruitDate: '',
    selfRegAgeDays: 0,
    stagnantDays: 0,
    isShellFission: false,
    isDormant: false,
    isLyingFlat: false,
    isZeroFissionBleeder: false,
    growthTier: '🧊 无新增',
    cashflowTier: '➖ 持平',
    tags: [],
    _maxSubtreeRegMs: null
  }, {
    selfCFBig: 0n,
    teamDepBig: 0n,
    teamAwdBig: 0n,
    teamCFBig: 0n,
    subCFBig: 0n,
    teamBalBig: 0n,
    teamBaseBig: 0n,
    teamRawWdBig: 0n,
    teamAssetsBig: 0n
  });
}

function compareNodeMetrics_(ma, mb, phoneA, phoneB) {
  if (ma.paidNew30d !== mb.paidNew30d) return mb.paidNew30d - ma.paidNew30d;
  if (ma.new30d !== mb.new30d) return mb.new30d - ma.new30d;
  var aCF = ma._teamCashflowBig !== undefined ? ma._teamCashflowBig : BigInt(Math.round(ma.teamCashflowCents || 0));
  var bCF = mb._teamCashflowBig !== undefined ? mb._teamCashflowBig : BigInt(Math.round(mb.teamCashflowCents || 0));
  if (aCF !== bCF) return bCF > aCF ? 1 : -1;
  if (ma.teamSize !== mb.teamSize) return mb.teamSize - ma.teamSize;
  return phoneA < phoneB ? -1 : (phoneA > phoneB ? 1 : 0);
}


// ============================================================================
// 7. LockService Concurrency Wrapper & Version / Operator Utilities
// ============================================================================

/**
 * 统一脚本锁包装器：
 * - 捕获 waitLock(30000) 异常或返回 false -> 严格映射为 LOCK_TIMEOUT
 * - try 内执行业务并调用 SpreadsheetApp.flush()
 * - finally 内保证释放锁
 */
function withScriptLock_(fn) {
  var lock = null;
  var acquired = false;
  try {
    lock = LockService.getScriptLock();
    if (!lock || typeof lock.waitLock !== 'function') {
      return errorRes_('INTERNAL_ERROR', '无法获取脚本并发锁服务');
    }
  } catch (err) {
    return errorRes_('INTERNAL_ERROR', '获取脚本并发锁服务失败：' + extractErrorMessage_(err));
  }

  try {
    var waitRes = lock.waitLock(LOCK_WAIT_MS);
    if (waitRes === false) {
      return errorRes_('LOCK_TIMEOUT', '当前多人正在同时写入，请稍后重试（获取并发锁超时）');
    }
    acquired = true;
  } catch (_) {
    return errorRes_('LOCK_TIMEOUT', '当前多人正在同时写入，请稍后重试（获取并发锁超时）');
  }

  try {
    var out = fn();
    if (typeof SpreadsheetApp !== 'undefined' && SpreadsheetApp && typeof SpreadsheetApp.flush === 'function') {
      SpreadsheetApp.flush();
    }
    return out;
  } catch (err) {
    if (err && err.__gasErrorCode) {
      return errorRes_(err.__gasErrorCode, err.message);
    }
    return errorRes_('INTERNAL_ERROR', extractErrorMessage_(err));
  } finally {
    if (acquired && lock) {
      try {
        lock.releaseLock();
      } catch (_) {}
    }
  }
}

function errorRes_(errorCode, message) {
  return {
    ok: false,
    errorCode: String(errorCode || 'INTERNAL_ERROR'),
    message: String(message || '操作失败')
  };
}

function extractErrorMessage_(err) {
  if (err && err.message) return String(err.message);
  return String(err);
}

function getDocProps_() {
  try {
    if (typeof PropertiesService !== 'undefined' && PropertiesService) {
      if (typeof PropertiesService.getDocumentProperties === 'function') {
        var dp = PropertiesService.getDocumentProperties();
        if (dp) return dp;
      }
      if (typeof PropertiesService.getScriptProperties === 'function') {
        return PropertiesService.getScriptProperties();
      }
    }
  } catch (_) {}
  return null;
}

function saveVersionProps_(props, version, updatedAt, updatedBy, rowCount) {
  if (!props) return;
  var payload = {};
  payload[PROP_VERSION] = String(version);
  payload[PROP_UPDATED_AT] = String(updatedAt);
  payload[PROP_UPDATED_BY] = String(updatedBy || '');
  payload[PROP_LAST_ROW_COUNT] = String(rowCount);
  try {
    if (typeof props.setProperties === 'function') {
      props.setProperties(payload);
    } else if (typeof props.setProperty === 'function') {
      var ks = Object.keys(payload);
      for (var i = 0; i < ks.length; i++) {
        props.setProperty(ks[i], payload[ks[i]]);
      }
    }
  } catch (_) {}
}

function readVersionMeta_(ss, s1) {
  var tz = getSpreadsheetTz_(ss);
  var nowStr = formatNow_(tz);
  var rowCount = Math.max(0, s1.getLastRow() - 1);
  var props = getDocProps_();

  if (!props) {
    return { version: 1, updatedAt: nowStr, updatedBy: '', rowCount: rowCount };
  }

  var rawVer = props.getProperty(PROP_VERSION);
  var version = parseInt(rawVer, 10);
  if (!isFinite(version) || version < 1) version = 1;

  var updatedAt = props.getProperty(PROP_UPDATED_AT) || nowStr;
  var updatedBy = props.getProperty(PROP_UPDATED_BY) || '';
  var storedRowCount = props.getProperty(PROP_LAST_ROW_COUNT);

  if (storedRowCount !== null && storedRowCount !== '' && Number(storedRowCount) !== rowCount) {
    // 检测到用户直接在 Google Sheets 插入/删除行（绕过简单 onEdit）
    version += 1;
    updatedAt = nowStr;
    updatedBy = '表格直接编辑';
    saveVersionProps_(props, version, updatedAt, updatedBy, rowCount);
  } else if (storedRowCount === null || storedRowCount === '') {
    saveVersionProps_(props, version, updatedAt, updatedBy, rowCount);
  }

  return {
    version: version,
    updatedAt: String(updatedAt),
    updatedBy: String(updatedBy),
    rowCount: rowCount
  };
}

function bumpVersion_(ss, s1, operator) {
  var tz = getSpreadsheetTz_(ss);
  var nowStr = formatNow_(tz);
  var rowCount = Math.max(0, s1.getLastRow() - 1);
  var props = getDocProps_();

  var curVer = 1;
  if (props) {
    var parsed = parseInt(props.getProperty(PROP_VERSION), 10);
    if (isFinite(parsed) && parsed >= 1) curVer = parsed;
  }
  var nextVer = curVer + 1;
  var actor = operator || '协作成员';
  saveVersionProps_(props, nextVer, nowStr, actor, rowCount);

  return {
    version: nextVer,
    updatedAt: nowStr,
    updatedBy: actor,
    rowCount: rowCount
  };
}

function resolveOperator_(explicitOperator, editEvent) {
  if (explicitOperator !== undefined && explicitOperator !== null) {
    var exp = String(explicitOperator).trim();
    if (exp) return exp;
  }
  try {
    if (editEvent && editEvent.user && typeof editEvent.user.getEmail === 'function') {
      var eMail = String(editEvent.user.getEmail() || '').trim();
      if (eMail) return eMail;
    }
  } catch (_) {}
  try {
    if (typeof Session !== 'undefined' && Session && typeof Session.getActiveUser === 'function') {
      var active = Session.getActiveUser();
      if (active && typeof active.getEmail === 'function') {
        var aMail = String(active.getEmail() || '').trim();
        if (aMail) return aMail;
      }
    }
  } catch (_) {}
  try {
    if (typeof Session !== 'undefined' && Session && typeof Session.getEffectiveUser === 'function') {
      var eff = Session.getEffectiveUser();
      if (eff && typeof eff.getEmail === 'function') {
        var effMail = String(eff.getEmail() || '').trim();
        if (effMail) return effMail;
      }
    }
  } catch (_) {}
  return '协作成员';
}

function resolveEditOperator_(editEvent) {
  var op = resolveOperator_(null, editEvent);
  return op === '协作成员' ? '表格直接编辑' : op;
}


// ============================================================================
// 8. Sheet Reading, Formula Helpers & Parsing / Sanitization Utilities
// ============================================================================

function readMasterRecords_(s1, tz) {
  var lastRow = s1.getLastRow();
  if (lastRow < 2) return [];

  var numRows = lastRow - 1;
  var maxCols = Math.min(MASTER_COL_COUNT, Math.max(15, s1.getLastColumn()));
  var grid = s1.getRange(2, 1, numRows, maxCols).getValues();
  var records = [];

  for (var i = 0; i < grid.length; i++) {
    var row = grid[i];
    var phone = normalizePhoneFromSheet_(row[0]);
    if (!phone) continue;

    var parent = normalizeParentFromSheet_(row[1]);
    var id = normalizeTextFromSheet_(row[2]);
    var name = normalizeTextFromSheet_(row[3]);
    var regTime = normalizeDateTime_(row[4], tz);
    var deposit = parseMoneyLoose_(row[5]);
    var actualWithdraw = parseMoneyLoose_(row[6]);
    var balance = parseMoneyLoose_(row[8]);
    var basePosition = parseMoneyLoose_(row[9]);
    var rawWithdraw = parseMoneyLoose_(row[10]);
    var totalAssets = parseMoneyLoose_(row[11]);
    var note = normalizeTextFromSheet_(row[12]);
    var firstDepositTime = normalizeDateTime_(row[13], tz);
    var lastLoginTime = normalizeDateTime_(row[14], tz);

    records.push({
      _rowNum: i + 2,
      phone: phone,
      parent: parent,
      id: id,
      name: name,
      regTime: regTime,
      deposit: deposit,
      actualWithdraw: actualWithdraw,
      cashflow: calcCashflow_(deposit, actualWithdraw),
      balance: balance,
      basePosition: basePosition,
      rawWithdraw: rawWithdraw,
      totalAssets: totalAssets,
      note: note,
      firstDepositTime: firstDepositTime,
      lastLoginTime: lastLoginTime,
      topAgency: ANOMALY_NO_PARENT,
      depth: 1,
      directCount: 0,
      fullPath: ''
    });
  }

  return records;
}

function toPublicRecords_(records) {
  var out = [];
  for (var i = 0; i < records.length; i++) {
    var r = records[i];
    out.push({
      phone: r.phone,
      parent: r.parent,
      id: r.id,
      name: r.name,
      regTime: r.regTime,
      deposit: r.deposit,
      actualWithdraw: r.actualWithdraw,
      cashflow: r.cashflow,
      balance: r.balance,
      basePosition: r.basePosition,
      rawWithdraw: r.rawWithdraw,
      totalAssets: r.totalAssets,
      note: r.note,
      firstDepositTime: r.firstDepositTime,
      lastLoginTime: r.lastLoginTime,
      topAgency: r.topAgency,
      depth: r.depth,
      directCount: r.directCount,
      fullPath: r.fullPath
    });
  }
  return out;
}

function cloneRecord_(r) {
  return {
    _rowNum: r._rowNum,
    phone: r.phone,
    parent: r.parent,
    id: r.id,
    name: r.name,
    regTime: r.regTime,
    deposit: r.deposit,
    actualWithdraw: r.actualWithdraw,
    cashflow: r.cashflow,
    balance: r.balance,
    basePosition: r.basePosition,
    rawWithdraw: r.rawWithdraw,
    totalAssets: r.totalAssets,
    note: r.note,
    firstDepositTime: r.firstDepositTime,
    lastLoginTime: r.lastLoginTime,
    topAgency: r.topAgency,
    depth: r.depth,
    directCount: r.directCount,
    fullPath: r.fullPath
  };
}

function ensureMasterHeader_(s1) {
  if (s1.getLastRow() === 0) {
    s1.getRange(1, 1, 1, MASTER_COL_COUNT).setNumberFormat(FMT_TEXT);
    s1.getRange(1, 1, 1, MASTER_COL_COUNT).setValues([MASTER_HEADERS]);
  }
}

function getOrCreateSheet_(ss, name) {
  var sheet = ss.getSheetByName(name);
  if (!sheet) {
    sheet = ss.insertSheet(name);
  }
  return sheet;
}

function buildCriteriaExpr_(cellRef, rawVal) {
  var s = String(rawVal == null ? '' : rawVal);
  if (!s) return cellRef;
  var first = s.charAt(0);
  if (
    first === '=' || first === '<' || first === '>' ||
    s.indexOf('*') !== -1 || s.indexOf('?') !== -1 || s.indexOf('~') !== -1
  ) {
    return '"="&SUBSTITUTE(SUBSTITUTE(SUBSTITUTE(' + cellRef + ',"~","~~"),"*","~*"),"?","~?")';
  }
  return cellRef;
}

function buildColHFormula_(rowNum) {
  return '=IF(A' + rowNum + '="","",N(F' + rowNum + ')-N(G' + rowNum + '))';
}

function buildColRFormula_(rowNum, rangeCap, rawPhone) {
  var crit = buildCriteriaExpr_('A' + rowNum, rawPhone);
  return '=IF(A' + rowNum + '="","",COUNTIF($B$2:$B$' + rangeCap + ',' + crit + '))';
}

function detectColRRangeCap_(s1, recordsOrFirstRow) {
  var candidateRows = [];
  if (Array.isArray(recordsOrFirstRow)) {
    if (recordsOrFirstRow.length === 0) return MIN_RANGE_CAP;
    var maxScan = Math.min(recordsOrFirstRow.length, 20);
    for (var i = 0; i < maxScan; i++) {
      var rn = recordsOrFirstRow[i] && recordsOrFirstRow[i]._rowNum;
      if (typeof rn === 'number' && rn >= 2) {
        candidateRows.push(rn);
      }
    }
  } else if (typeof recordsOrFirstRow === 'number') {
    if (recordsOrFirstRow < 2) return MIN_RANGE_CAP;
    candidateRows.push(recordsOrFirstRow);
  } else {
    return MIN_RANGE_CAP;
  }

  if (candidateRows.length === 0) return MIN_RANGE_CAP;

  try {
    for (var j = 0; j < candidateRows.length; j++) {
      var cell = s1.getRange(candidateRows[j], 18, 1, 1);
      if (typeof cell.getFormula === 'function') {
        var f = cell.getFormula();
        if (!f) continue;
        var m = /\$B\$\d+:\$B\$(\d+)/.exec(String(f));
        if (m) {
          var parsed = Number(m[1]);
          if (isFinite(parsed) && parsed >= 2) return parsed;
        }
      }
    }
  } catch (_) {}
  return MIN_RANGE_CAP;
}

function writeAllColRFormulas_(s1, count, rangeCap, records) {
  if (count <= 0) return;
  var phoneByRow = Object.create(null);
  if (Array.isArray(records)) {
    for (var j = 0; j < records.length; j++) {
      var rec = records[j];
      if (rec && typeof rec._rowNum === 'number') {
        phoneByRow[rec._rowNum] = rec.phone;
      }
    }
  }
  var rFormulas = [];
  for (var i = 0; i < count; i++) {
    var rNum = i + 2;
    rFormulas.push([buildColRFormula_(rNum, rangeCap, phoneByRow[rNum])]);
  }
  s1.getRange(2, 18, count, 1).setNumberFormat(FMT_INT);
  setFormulasSafe_(s1.getRange(2, 18, count, 1), rFormulas);
}

function setFormulasSafe_(range, matrix) {
  if (typeof range.setFormulas === 'function') {
    range.setFormulas(matrix);
  } else {
    range.setValues(matrix);
  }
}

function clearRangeContentSafe_(range) {
  // Real GAS Range uses singular clearContent() — NEVER call range.clearContents()!
  if (typeof range.clearContent === 'function') {
    range.clearContent();
    return;
  }
  var numRows = typeof range.getNumRows === 'function' ? range.getNumRows() : 1;
  var numCols = typeof range.getNumColumns === 'function' ? range.getNumColumns() : 1;
  var blanks = [];
  for (var r = 0; r < numRows; r++) {
    var line = [];
    for (var c = 0; c < numCols; c++) line.push('');
    blanks.push(line);
  }
  range.setValues(blanks);
}

function parseIncomingMergeRow_(rawRow, tz) {
  if (!isPlainObject_(rawRow)) return { ok: false };

  var phonePick = pickFirstPresent_(rawRow, ['phone', '手机号', '会员账号', '账号']);
  if (!phonePick.present) return { ok: false };
  var phone = normalizePhoneStrict_(phonePick.value);
  if (!phone) return { ok: false };

  var data = {
    phone: phone,
    hasParent: false, parent: '',
    hasId: false, id: '',
    hasName: false, name: '',
    hasRegTime: false, regTime: '',
    hasDeposit: false, deposit: 0,
    hasActualWithdraw: false, actualWithdraw: 0,
    hasBalance: false, balance: 0,
    hasBasePosition: false, basePosition: 0,
    hasRawWithdraw: false, rawWithdraw: 0,
    hasTotalAssets: false, totalAssets: 0,
    hasNote: false, note: '',
    hasFirstDepositTime: false, firstDepositTime: '',
    hasLastLoginTime: false, lastLoginTime: ''
  };

  var pPick = pickFirstPresent_(rawRow, ['parent', '所属上级', '上级账号', '上级']);
  if (pPick.present) {
    var pNorm = normalizeParentStrict_(pPick.value);
    if (!pNorm.ok) return { ok: false };
    data.hasParent = true;
    data.parent = pNorm.value;
  }

  var idPick = pickFirstPresent_(rawRow, ['id', 'ID', '编号', '会员ID']);
  if (idPick.present && idPick.value !== undefined) {
    var idParsed = parseStrictTextField_(idPick.value, true);
    if (!idParsed.ok) return { ok: false };
    data.hasId = true;
    data.id = idParsed.value;
  }

  var namePick = pickFirstPresent_(rawRow, ['name', '姓名', '昵称']);
  if (namePick.present && namePick.value !== undefined) {
    var nameParsed = parseStrictTextField_(namePick.value, false);
    if (!nameParsed.ok) return { ok: false };
    data.hasName = true;
    data.name = nameParsed.value;
  }

  var notePick = pickFirstPresent_(rawRow, ['note', '备注']);
  if (notePick.present && notePick.value !== undefined) {
    var noteParsed = parseStrictTextField_(notePick.value, false);
    if (!noteParsed.ok) return { ok: false };
    data.hasNote = true;
    data.note = noteParsed.value;
  }

  var dateSpecs = [
    ['hasRegTime', 'regTime', ['regTime', '注册日期', '注册时间']],
    ['hasFirstDepositTime', 'firstDepositTime', ['firstDepositTime', '首次充值时间']],
    ['hasLastLoginTime', 'lastLoginTime', ['lastLoginTime', '最近登录时间']]
  ];
  for (var d = 0; d < dateSpecs.length; d++) {
    var dp = pickFirstPresent_(rawRow, dateSpecs[d][2]);
    if (dp.present) {
      var dr = parseInputDateTimeStrict_(dp.value, tz);
      if (!dr.ok) return { ok: false };
      data[dateSpecs[d][0]] = true;
      data[dateSpecs[d][1]] = dr.value;
    }
  }

  var moneySpecs = [
    ['hasDeposit', 'deposit', ['deposit', '充值金额', '充值']],
    ['hasActualWithdraw', 'actualWithdraw', ['actualWithdraw', '实际提现金额', '实际提现', '实提']],
    ['hasBalance', 'balance', ['balance', '会员余额', '余额']],
    ['hasBasePosition', 'basePosition', ['basePosition', '固定底仓', '底仓']],
    ['hasRawWithdraw', 'rawWithdraw', ['rawWithdraw', '原始提现金额', '提现金额', '原始提现']],
    ['hasTotalAssets', 'totalAssets', ['totalAssets', '总资产']]
  ];
  for (var m = 0; m < moneySpecs.length; m++) {
    var mp = pickFirstPresent_(rawRow, moneySpecs[m][2]);
    if (mp.present) {
      var mr = parseMoneyStrict_(mp.value);
      if (!mr.ok) return { ok: false };
      data[moneySpecs[m][0]] = true;
      data[moneySpecs[m][1]] = mr.value;
    }
  }

  return { ok: true, data: data };
}

function pickFirstPresent_(obj, keys) {
  for (var i = 0; i < keys.length; i++) {
    var k = keys[i];
    if (Object.prototype.hasOwnProperty.call(obj, k) && obj[k] !== undefined) {
      return { present: true, value: obj[k] };
    }
  }
  return { present: false, value: undefined };
}


// ============================================================================
// 9. Exact Integer-Cent Math, Date Serialization & Injection Guard Helpers
// ============================================================================

function toCents_(val) {
  var n = Number(val);
  if (!isFinite(n) || n === 0 || Math.abs(n) > MAX_SAFE_MONEY) return 0;
  var sign = n < 0 ? -1 : 1;
  var scaled = Math.abs(n) * 100;
  var c = sign * Math.round(scaled < 1e14 ? Number(scaled.toPrecision(15)) : scaled);
  return c === 0 ? 0 : c;
}

function fromCents_(cents) {
  if (!isFinite(cents) || cents === 0) return 0;
  var res = cents / 100;
  return res === 0 ? 0 : res;
}

function toBigCents_(val) {
  return BigInt(toCents_(val));
}

function formatBigCentsFixed2_(bc) {
  if (bc === 0n) return '0.00';
  var neg = bc < 0n;
  var abs = neg ? -bc : bc;
  var whole = abs / 100n;
  var frac = abs % 100n;
  return (neg ? '-' : '') + whole.toString() + '.' + (frac < 10n ? '0' : '') + frac.toString();
}

function bigCentsToNumber_(bc) {
  if (bc === 0n) return 0;
  var n = Number(formatBigCentsFixed2_(bc));
  return n === 0 ? 0 : n;
}

function calcCashflow_(dep, awd) {
  return bigCentsToNumber_(toBigCents_(dep) - toBigCents_(awd));
}

function round2_(val) {
  return fromCents_(toCents_(val));
}

function parseMoneyLoose_(val) {
  if (val === null || val === undefined || val === '') return 0;
  if (typeof val === 'number') {
    return (isFinite(val) && Math.abs(val) <= MAX_SAFE_MONEY) ? round2_(val) : 0;
  }
  if (typeof val === 'boolean' || typeof val === 'object') return 0;
  var raw = String(val).trim();
  if (!raw) return 0;
  var s = raw;
  if (raw.indexOf(',') !== -1) {
    if (!GROUPED_COMMA_NUM_RE.test(raw)) return 0;
    s = raw.replace(/,/g, '');
  }
  if (!s || !STRICT_DEC_RE.test(s)) return 0;
  var n = Number(s);
  return (isFinite(n) && Math.abs(n) <= MAX_SAFE_MONEY) ? round2_(n) : 0;
}

function parseMoneyStrict_(val) {
  if (val === null || val === '') return { ok: true, value: 0 };
  if (typeof val === 'number') {
    return (isFinite(val) && Math.abs(val) <= MAX_SAFE_MONEY)
      ? { ok: true, value: round2_(val) }
      : { ok: false };
  }
  if (typeof val === 'string') {
    var raw = val.trim();
    if (!raw) return { ok: true, value: 0 };
    var s = raw;
    if (raw.indexOf(',') !== -1) {
      if (!GROUPED_COMMA_NUM_RE.test(raw)) return { ok: false };
      s = raw.replace(/,/g, '');
    }
    if (!s || !STRICT_DEC_RE.test(s)) return { ok: false };
    var n = Number(s);
    if (!isFinite(n) || Math.abs(n) > MAX_SAFE_MONEY) return { ok: false };
    return { ok: true, value: round2_(n) };
  }
  return { ok: false };
}

function isAnomalyRoot_(rootName) {
  return !(typeof rootName === 'string' && rootName.indexOf('代理') === 0);
}

function isPlainObject_(v) {
  return v !== null && Object.prototype.toString.call(v) === '[object Object]';
}

function isDateObj_(v) {
  return Object.prototype.toString.call(v) === '[object Date]' && !isNaN(v.getTime());
}

function pad2_(n) {
  var s = String(n);
  return s.length < 2 ? '0' + s : s;
}

function formatUtcDate_(ms) {
  var dt = new Date(ms);
  return dt.getUTCFullYear() + '-' + pad2_(dt.getUTCMonth() + 1) + '-' + pad2_(dt.getUTCDate());
}

function formatUtcDateTime_(ms) {
  var dt = new Date(ms);
  return dt.getUTCFullYear() + '-' + pad2_(dt.getUTCMonth() + 1) + '-' + pad2_(dt.getUTCDate())
    + ' ' + pad2_(dt.getUTCHours()) + ':' + pad2_(dt.getUTCMinutes()) + ':' + pad2_(dt.getUTCSeconds());
}

function formatDateObj_(dt, tz) {
  try {
    if (typeof Utilities !== 'undefined' && Utilities && typeof Utilities.formatDate === 'function') {
      return Utilities.formatDate(dt, tz || 'Asia/Shanghai', 'yyyy-MM-dd HH:mm:ss');
    }
  } catch (_) {}
  return formatUtcDateTime_(dt.getTime());
}

function formatNow_(tz) {
  return formatDateObj_(new Date(), tz);
}

function getSpreadsheetTz_(ss) {
  try {
    if (ss && typeof ss.getSpreadsheetTimeZone === 'function') {
      var tz = ss.getSpreadsheetTimeZone();
      if (tz) return tz;
    }
  } catch (_) {}
  return 'Asia/Shanghai';
}

function safeGetUrl_(ss) {
  try {
    if (ss && typeof ss.getUrl === 'function') return String(ss.getUrl() || '');
  } catch (_) {}
  return '';
}

function parseUtcDateMs_(str) {
  if (str === null || str === undefined || str === '') return null;
  var s = String(str).trim();
  var m = /^(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})(?:$|[ T])/.exec(s);
  if (!m) return null;
  var y = Number(m[1]), mo = Number(m[2]), d = Number(m[3]);
  var ms = Date.UTC(y, mo - 1, d);
  var dt = new Date(ms);
  if (dt.getUTCFullYear() !== y || dt.getUTCMonth() !== mo - 1 || dt.getUTCDate() !== d) {
    return null;
  }
  return ms;
}

function diffUtcDays_(refMs, targetMs) {
  return Math.round((refMs - targetMs) / MS_PER_DAY);
}

function computeRefDateMs_(records) {
  var refMs = null;
  var seen = Object.create(null);
  for (var i = 0; i < records.length; i++) {
    var r = records[i];
    if (!r) continue;
    if (r.phone) {
      if (seen[r.phone]) continue;
      seen[r.phone] = true;
    }
    var ms = parseUtcDateMs_(r.regTime);
    if (ms !== null && (refMs === null || ms > refMs)) {
      refMs = ms;
    }
  }
  if (refMs === null) {
    var now = new Date();
    refMs = Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), now.getUTCDate());
  }
  return refMs;
}

function excelSerialToDateTime_(serial) {
  var ms = Date.UTC(1899, 11, 30) + Math.round(serial * 86400) * 1000;
  return formatUtcDateTime_(ms);
}

function parseDateTimeCore_(val, tz) {
  if (val === null || val === undefined || val === '') return { ok: true, value: '' };
  if (isDateObj_(val)) return { ok: true, value: formatDateObj_(val, tz) };
  if (typeof val === 'number') {
    if (isFinite(val) && val >= 20000 && val <= 80000) {
      return { ok: true, value: excelSerialToDateTime_(val) };
    }
    return { ok: false };
  }
  if (typeof val === 'boolean' || typeof val === 'object') return { ok: false };

  var s = String(val).trim();
  if (!s) return { ok: true, value: '' };

  var m = /^(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})(?:[ T](\d{1,2}):(\d{1,2})(?::(\d{1,2}))?(?:\.\d+)?)?$/.exec(s);
  if (m) {
    var y = Number(m[1]), mo = Number(m[2]), d = Number(m[3]);
    var h = m[4] !== undefined ? Number(m[4]) : 0;
    var mi = m[5] !== undefined ? Number(m[5]) : 0;
    var sec = m[6] !== undefined ? Number(m[6]) : 0;
    var checkDt = new Date(Date.UTC(y, mo - 1, d));
    if (checkDt.getUTCFullYear() !== y || checkDt.getUTCMonth() !== mo - 1 || checkDt.getUTCDate() !== d) {
      return { ok: false };
    }
    if (h < 0 || h > 23 || mi < 0 || mi > 59 || sec < 0 || sec > 59) {
      return { ok: false };
    }
    return {
      ok: true,
      value: y + '-' + pad2_(mo) + '-' + pad2_(d) + ' ' + pad2_(h) + ':' + pad2_(mi) + ':' + pad2_(sec)
    };
  }

  // Numeric string representing Excel serial date
  if (/^\d+(?:\.\d+)?$/.test(s)) {
    var serial = Number(s);
    if (isFinite(serial) && serial >= 20000 && serial <= 80000) {
      return { ok: true, value: excelSerialToDateTime_(serial) };
    }
    return { ok: false };
  }

  // ISO-8601 with timezone (e.g. 2026-05-16T13:15:34Z or +08:00): strictly validate calendar & time bounds first!
  var isoM = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})(?::(\d{2})(?:\.\d+)?)?(?:Z|[+-]\d{2}:?\d{2})$/i.exec(s);
  if (isoM) {
    var iy = Number(isoM[1]), imo = Number(isoM[2]), id = Number(isoM[3]);
    var ih = Number(isoM[4]), imi = Number(isoM[5]);
    var isec = isoM[6] !== undefined ? Number(isoM[6]) : 0;
    var isoCheck = new Date(Date.UTC(iy, imo - 1, id));
    if (isoCheck.getUTCFullYear() !== iy || isoCheck.getUTCMonth() !== imo - 1 || isoCheck.getUTCDate() !== id) {
      return { ok: false };
    }
    if (ih < 0 || ih > 23 || imi < 0 || imi > 59 || isec < 0 || isec > 59) {
      return { ok: false };
    }
    var parsed = new Date(s);
    if (!isNaN(parsed.getTime())) {
      return { ok: true, value: formatDateObj_(parsed, tz) };
    }
  }

  return { ok: false };
}

function normalizeDateTime_(val, tz) {
  var input = (typeof val === 'string') ? val.replace(ILLEGAL_CTRL_RE, '') : val;
  var res = parseDateTimeCore_(input, tz);
  if (res.ok) return res.value;
  // On readback, NEVER return a Date object or illegal control bytes; fall back to sanitized trimmed string
  return String(input == null ? '' : input).replace(ILLEGAL_CTRL_RE, '').trim();
}

function parseInputDateTimeStrict_(val, tz) {
  return parseDateTimeCore_(val, tz);
}

function normalizePhoneStrict_(val) {
  if (val === null || val === undefined) return '';
  var s;
  if (typeof val === 'number') {
    if (!isFinite(val) || val < 0 || Math.floor(val) !== val || val > Number.MAX_SAFE_INTEGER) return '';
    s = String(val);
  } else if (typeof val === 'string') {
    if (/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F\uFFFE\uFFFF]/.test(val)) return '';
    s = val.trim();
  } else {
    return '';
  }
  if (!s) return '';
  if (/[\r\n\t\x00-\x1f\x7f\uFFFE\uFFFF]/.test(s)) return '';
  if (EXCEL_ERROR_TOKEN_RE.test(s)) return '';
  if (/^[=+\-@']/.test(s)) return '';
  if (/^[+-]?\d+(?:\.\d+)?e[+\-]?\d+$/i.test(s)) return '';
  if (/^\d+\.0+$/.test(s)) s = s.replace(/\.0+$/, '');
  if (/^-\d/.test(s) || /^\d+\.\d+$/.test(s)) return '';
  if (s === ANOMALY_NO_PARENT || s === ANOMALY_CYCLE_ROOT) return '';
  return s;
}

function normalizePhoneFromSheet_(val) {
  if (val === null || val === undefined || val === '') return '';
  if (typeof val === 'number') {
    return isFinite(val) ? String(Math.round(val)) : '';
  }
  var s = normalizeTextFromSheet_(val);
  if (/^\d+\.0+$/.test(s)) s = s.replace(/\.0+$/, '');
  return s;
}

function normalizeParentStrict_(val) {
  if (val === null || val === undefined || val === '') return { ok: true, value: '' };
  var s;
  if (typeof val === 'number') {
    if (!isFinite(val) || val < 0 || Math.floor(val) !== val || val > Number.MAX_SAFE_INTEGER) return { ok: false };
    s = String(val);
  } else if (typeof val === 'string') {
    if (/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F\uFFFE\uFFFF]/.test(val)) return { ok: false };
    s = val.replace(/\r\n?/g, '\n').trim();
  } else {
    return { ok: false };
  }
  if (/[\r\n\t\x00-\x1f\x7f\uFFFE\uFFFF]/.test(s)) return { ok: false };
  if (EXCEL_ERROR_TOKEN_RE.test(s)) return { ok: false };
  if (/^[+-]?\d+(?:\.\d+)?e[+\-]?\d+$/i.test(s)) return { ok: false };
  if (/^\d+\.0+$/.test(s)) s = s.replace(/\.0+$/, '');
  if (/^-\d/.test(s) || /^\d+\.\d+$/.test(s)) return { ok: false };
  if (s === ANOMALY_CYCLE_ROOT) return { ok: false };
  if (s === ANOMALY_NO_PARENT) s = '';
  return { ok: true, value: s };
}

function normalizeParentFromSheet_(val) {
  if (val === null || val === undefined || val === '') return '';
  if (typeof val === 'number') {
    return isFinite(val) ? String(Math.round(val)) : '';
  }
  var s = normalizeTextFromSheet_(val);
  if (/^\d+\.0+$/.test(s)) s = s.replace(/\.0+$/, '');
  if (s === ANOMALY_NO_PARENT) s = '';
  return s;
}

function parseStrictTextField_(val, singleLine) {
  if (val === null || val === undefined) return { ok: true, value: '' };
  if (typeof val === 'string') {
    var s = val.replace(ILLEGAL_CTRL_RE, '').replace(/\r\n?/g, '\n').trim();
    if (singleLine && /[\r\n]/.test(s)) return { ok: false };
    return { ok: true, value: s };
  }
  if (typeof val === 'number') {
    if (!isFinite(val)) return { ok: false };
    return { ok: true, value: String(val) };
  }
  return { ok: false };
}

function normalizeSingleLineTextStrict_(val) {
  return parseStrictTextField_(val, true);
}

function normalizeFreeTextStrict_(val) {
  return parseStrictTextField_(val, false);
}

function normalizeTextValue_(val) {
  if (val === null || val === undefined) return '';
  return String(val).replace(ILLEGAL_CTRL_RE, '').replace(/\r\n?/g, '\n').trim();
}

/**
 * 自由文本公式注入防护（写入时）：先剥离 XML 1.0 非法控制字符再做前导 = + - @ ' 判定与单引号转义。
 * 真实 Google Sheets 在 setValues() 写入时会消耗首个 ' 作为纯文本转义前缀（不存入显示值），
 * 既能彻底阻断公式执行，也能保证以 ' 开头的字面文本在 N 轮读写中 100% 无损往返。
 */
function escapeFormulaText_(val) {
  var s = String(val == null ? '' : val)
    .replace(ILLEGAL_CTRL_RE, '')
    .replace(/\r\n?/g, '\n')
    .trim();
  if (!s) return '';
  if (/^[=+\-@']/.test(s)) return "'" + s;
  return s;
}

/**
 * 读取端文本标准化（读取时）：先剥离非法控制字符，真实 Google Sheets 的 getValues() 已自动剥离写入转义单引号，
 * 此处绝不再二次剥离前导单引号，保证 '=ALREADY_ESCAPED / ''=DOUBLE_ESCAPED 100% 无损往返。
 */
function normalizeTextFromSheet_(val) {
  return String(val == null ? '' : val)
    .replace(ILLEGAL_CTRL_RE, '')
    .replace(/\r\n?/g, '\n')
    .trim();
}

function unescapeFormulaText_(val) {
  return normalizeTextFromSheet_(val);
}

function padRow_(arr, width) {
  var out = arr.slice();
  while (out.length < width) out.push('');
  return out;
}
