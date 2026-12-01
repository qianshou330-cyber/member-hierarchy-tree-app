package main

import (
	"crypto/hmac"
	"crypto/rand"
	"crypto/sha256"
	"crypto/subtle"
	"encoding/base64"
	"encoding/json"
	"fmt"
	"html"
	"math/big"
	"net"
	"net/http"
	"net/url"
	"os"
	"path/filepath"
	"strconv"
	"strings"
	"sync"
	"time"
)

const webSessionCookieName = "mht_session"

type ShareSlot struct {
	Token     string `json:"token"`     // 24-char URL-safe random token (never exposes master roomKey)
	TokenID   string `json:"tokenId"`   // 8-char ID bound to session cookies for instant targeted revocation
	Enabled   bool   `json:"enabled"`   // Admin can pause/resume independently
	ExpiresAt int64  `json:"expiresAt"` // 0 = permanent; otherwise Unix timestamp (seconds)
	CreatedAt string `json:"createdAt"`
}

type ShareLinksStore struct {
	Edit ShareSlot `json:"edit"` // Full co-editing parity (except admin link management)
	View ShareSlot `json:"view"` // Strict read-only live view (50ms follow-along)
}

type webSessionInfo struct {
	Valid   bool
	Role    string // "admin" | "share_edit" | "share_view"
	ShareID string // "" for admin; slot.TokenID for share links
	Nick    string
	ExpUnix int64
}

type loginFailTracker struct {
	mu       sync.Mutex
	attempts map[string][]time.Time
}

func newLoginFailTracker() *loginFailTracker {
	return &loginFailTracker{attempts: make(map[string][]time.Time)}
}

func (l *loginFailTracker) isLocked(ip string) (bool, int) {
	l.mu.Lock()
	defer l.mu.Unlock()
	now := time.Now()
	cutoff := now.Add(-5 * time.Minute)
	raw := l.attempts[ip]
	kept := raw[:0]
	for _, ts := range raw {
		if ts.After(cutoff) {
			kept = append(kept, ts)
		}
	}
	if len(kept) == 0 {
		delete(l.attempts, ip)
		return false, 0
	}
	l.attempts[ip] = kept
	if len(kept) >= 10 {
		waitSec := int(kept[0].Add(5 * time.Minute).Sub(now).Seconds())
		if waitSec < 1 {
			waitSec = 1
		}
		return true, waitSec
	}
	return false, 0
}

func (l *loginFailTracker) recordFail(ip string) {
	l.mu.Lock()
	defer l.mu.Unlock()
	l.attempts[ip] = append(l.attempts[ip], time.Now())
}

func (l *loginFailTracker) clear(ip string) {
	l.mu.Lock()
	defer l.mu.Unlock()
	delete(l.attempts, ip)
}

func generateStrongRoomKey(length int) string {
	const alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnpqrstuvwxyz23456789"
	if length < 8 {
		length = 20
	}
	var sb strings.Builder
	for i := 0; i < length; i++ {
		n, err := rand.Int(rand.Reader, big.NewInt(int64(len(alphabet))))
		if err != nil {
			sb.WriteByte('X')
		} else {
			sb.WriteByte(alphabet[n.Int64()])
		}
	}
	return sb.String()
}

func generateShortDigits(length int) string {
	var sb strings.Builder
	for i := 0; i < length; i++ {
		n, err := rand.Int(rand.Reader, big.NewInt(10))
		if err != nil {
			sb.WriteByte('5')
		} else {
			sb.WriteByte(byte('0' + n.Int64()))
		}
	}
	return sb.String()
}

func newShareSlot(ttlHours int) ShareSlot {
	exp := int64(0)
	if ttlHours > 0 {
		exp = time.Now().Add(time.Duration(ttlHours) * time.Hour).Unix()
	}
	return ShareSlot{
		Token:     generateStrongRoomKey(24),
		TokenID:   generateStrongRoomKey(8),
		Enabled:   true,
		ExpiresAt: exp,
		CreatedAt: nowDateTimeStr(),
	}
}

func clientRemoteIP(r *http.Request) string {
	host, _, err := net.SplitHostPort(strings.TrimSpace(r.RemoteAddr))
	if err == nil && host != "" {
		return host
	}
	return strings.TrimSpace(r.RemoteAddr)
}

func sanitizeNickname(raw string, fallback string) string {
	s := strings.TrimSpace(raw)
	s = strings.ReplaceAll(s, "|", " ")
	s = strings.ReplaceAll(s, "\r", "")
	s = strings.ReplaceAll(s, "\n", "")
	runes := []rune(s)
	if len(runes) > 24 {
		s = string(runes[:24])
	}
	s = strings.TrimSpace(s)
	if s == "" {
		return fallback
	}
	return s
}

// WebHubServer serves both the Web App (password + dual-mode share links) and the 50ms Desktop EXE Collab Hub on one port.
type WebHubServer struct {
	dataDir        string
	masterPath     string
	roomKey        string
	publicURL      string
	geoApiEndpoint string
	hmacSecret     []byte
	hub            *CollabHub
	limiter        *loginFailTracker

	shareMu sync.Mutex
	shares  ShareLinksStore
}

func newWebHubServer(dataDir, masterPath, roomKey, publicURL, geoApiEndpoint string, initialRecords []MemberRecord) *WebHubServer {
	_ = os.MkdirAll(dataDir, 0o700)
	if strings.TrimSpace(roomKey) == "" {
		roomKey = generateStrongRoomKey(20)
	}
	if strings.TrimSpace(masterPath) == "" {
		masterPath = filepath.Join(dataDir, "master.xlsx")
	}
	if strings.TrimSpace(geoApiEndpoint) == "" {
		geoApiEndpoint = defaultGeoBatchEndpoint
	}
	secretSum := sha256.Sum256([]byte(roomKey + "|mht_web_session_hmac_v1"))
	ws := &WebHubServer{
		dataDir:        dataDir,
		masterPath:     masterPath,
		roomKey:        strings.TrimSpace(roomKey),
		publicURL:      strings.TrimRight(strings.TrimSpace(publicURL), "/"),
		geoApiEndpoint: geoApiEndpoint,
		hmacSecret:     secretSum[:],
		hub:            newCollabHub(),
		limiter:        newLoginFailTracker(),
	}
	ws.loadOrInitShares()
	ws.hub.InitStandalone(ws.roomKey, initialRecords, ws.masterPath, ws.dataDir, ws.isAuthorizedRequest)
	ws.hub.SetShareHooks(ws.isReadOnlyRequest, ws.isAdminRequest, ws.extractShareID)
	return ws
}

func (ws *WebHubServer) shareStorePath() string {
	return filepath.Join(ws.dataDir, "share_links.json")
}

func (ws *WebHubServer) loadOrInitShares() {
	ws.shareMu.Lock()
	defer ws.shareMu.Unlock()
	changed := false
	if raw, err := os.ReadFile(ws.shareStorePath()); err == nil {
		_ = json.Unmarshal(raw, &ws.shares)
	}
	if strings.TrimSpace(ws.shares.Edit.Token) == "" || strings.TrimSpace(ws.shares.Edit.TokenID) == "" {
		ws.shares.Edit = newShareSlot(0)
		changed = true
	}
	if strings.TrimSpace(ws.shares.View.Token) == "" || strings.TrimSpace(ws.shares.View.TokenID) == "" {
		ws.shares.View = newShareSlot(0)
		changed = true
	}
	if changed {
		ws.saveSharesLocked()
	}
}

func (ws *WebHubServer) saveSharesLocked() {
	b, err := json.MarshalIndent(ws.shares, "", "  ")
	if err != nil {
		return
	}
	_ = atomicWriteFile(ws.shareStorePath(), b, 0o600)
}

func isSlotActive(slot ShareSlot) bool {
	if !slot.Enabled || strings.TrimSpace(slot.Token) == "" || strings.TrimSpace(slot.TokenID) == "" {
		return false
	}
	if slot.ExpiresAt > 0 && time.Now().Unix() > slot.ExpiresAt {
		return false
	}
	return true
}

func (ws *WebHubServer) isShareIDActive(role, shareID string) bool {
	if strings.TrimSpace(shareID) == "" {
		return false
	}
	ws.shareMu.Lock()
	defer ws.shareMu.Unlock()
	switch role {
	case "share_edit":
		return isSlotActive(ws.shares.Edit) && subtle.ConstantTimeCompare([]byte(shareID), []byte(ws.shares.Edit.TokenID)) == 1
	case "share_view":
		return isSlotActive(ws.shares.View) && subtle.ConstantTimeCompare([]byte(shareID), []byte(ws.shares.View.TokenID)) == 1
	default:
		return false
	}
}

func (ws *WebHubServer) matchShareToken(token string) (bool, string, ShareSlot) {
	t := strings.TrimSpace(token)
	if len(t) < 12 {
		return false, "", ShareSlot{}
	}
	ws.shareMu.Lock()
	defer ws.shareMu.Unlock()
	if isSlotActive(ws.shares.Edit) && subtle.ConstantTimeCompare([]byte(t), []byte(ws.shares.Edit.Token)) == 1 {
		return true, "share_edit", ws.shares.Edit
	}
	if isSlotActive(ws.shares.View) && subtle.ConstantTimeCompare([]byte(t), []byte(ws.shares.View.Token)) == 1 {
		return true, "share_view", ws.shares.View
	}
	return false, "", ShareSlot{}
}

func (ws *WebHubServer) signSessionToken(nickname string, ttl time.Duration) string {
	return ws.signSessionTokenEx("admin", "", nickname, ttl)
}

func (ws *WebHubServer) signSessionTokenEx(role, shareID, nickname string, ttl time.Duration) string {
	if role == "" {
		role = "admin"
	}
	nick := sanitizeNickname(nickname, "协作成员")
	if ttl < time.Minute {
		ttl = time.Minute
	}
	exp := time.Now().Add(ttl).Unix()
	payload := base64.RawURLEncoding.EncodeToString([]byte(fmt.Sprintf("%d|%s|%s|%s", exp, role, shareID, nick)))
	mac := hmac.New(sha256.New, ws.hmacSecret)
	mac.Write([]byte(payload))
	sig := base64.RawURLEncoding.EncodeToString(mac.Sum(nil))
	return payload + "." + sig
}

func (ws *WebHubServer) verifySessionCookieEx(r *http.Request) webSessionInfo {
	c, err := r.Cookie(webSessionCookieName)
	if err != nil || strings.TrimSpace(c.Value) == "" {
		return webSessionInfo{}
	}
	parts := strings.SplitN(c.Value, ".", 2)
	if len(parts) != 2 {
		return webSessionInfo{}
	}
	mac := hmac.New(sha256.New, ws.hmacSecret)
	mac.Write([]byte(parts[0]))
	expectedSig := base64.RawURLEncoding.EncodeToString(mac.Sum(nil))
	if subtle.ConstantTimeCompare([]byte(parts[1]), []byte(expectedSig)) != 1 {
		return webSessionInfo{}
	}
	rawPayload, err := base64.RawURLEncoding.DecodeString(parts[0])
	if err != nil {
		return webSessionInfo{}
	}
	fields := strings.Split(string(rawPayload), "|")
	var expUnix int64
	var role, shareID, nick string
	if len(fields) == 2 {
		// Backward compatible with v1.2.3/v1.2.4 admin cookies: exp|nick
		expUnix, err = strconv.ParseInt(fields[0], 10, 64)
		role = "admin"
		nick = sanitizeNickname(fields[1], "协作成员")
	} else if len(fields) >= 4 {
		expUnix, err = strconv.ParseInt(fields[0], 10, 64)
		role = strings.TrimSpace(fields[1])
		shareID = strings.TrimSpace(fields[2])
		nick = sanitizeNickname(strings.Join(fields[3:], "|"), "协作成员")
	} else {
		return webSessionInfo{}
	}
	if err != nil || time.Now().Unix() > expUnix {
		return webSessionInfo{}
	}
	switch role {
	case "admin":
		return webSessionInfo{Valid: true, Role: "admin", ShareID: "", Nick: nick, ExpUnix: expUnix}
	case "share_edit", "share_view":
		if !ws.isShareIDActive(role, shareID) {
			return webSessionInfo{}
		}
		return webSessionInfo{Valid: true, Role: role, ShareID: shareID, Nick: nick, ExpUnix: expUnix}
	default:
		return webSessionInfo{}
	}
}

func (ws *WebHubServer) verifySessionCookie(r *http.Request) (bool, string) {
	info := ws.verifySessionCookieEx(r)
	return info.Valid, info.Nick
}

// resolveRequestAuth unifies dual-auth:
// 1) Explicit key / header / query (master roomKey => admin; "share:<token>" => share_edit/share_view)
// 2) Signed HttpOnly session cookie (admin / share_edit / share_view)
func (ws *WebHubServer) resolveRequestAuth(r *http.Request, providedKey string) (valid bool, role string, shareID string, nick string) {
	key := strings.TrimSpace(providedKey)
	if key == "" {
		key = strings.TrimSpace(r.Header.Get("X-Room-Key"))
	}
	if key == "" {
		if st := strings.TrimSpace(r.Header.Get("X-Share-Token")); st != "" {
			key = "share:" + st
		}
	}
	if key == "" {
		key = strings.TrimSpace(r.URL.Query().Get("key"))
	}
	if key == "" {
		if st := strings.TrimSpace(r.URL.Query().Get("shareToken")); st != "" {
			key = "share:" + st
		}
	}
	if key != "" {
		if subtle.ConstantTimeCompare([]byte(key), []byte(ws.roomKey)) == 1 {
			return true, "admin", "", "管理员"
		}
		if strings.HasPrefix(key, "share:") {
			tok := strings.TrimSpace(strings.TrimPrefix(key, "share:"))
			if ok, sRole, slot := ws.matchShareToken(tok); ok {
				defNick := "协作成员"
				if sRole == "share_view" {
					defNick = "只读访客"
				}
				return true, sRole, slot.TokenID, defNick
			}
			return false, "", "", ""
		}
		// Non-empty key provided explicitly and did not match master roomKey -> reject
		return false, "", "", ""
	}
	if info := ws.verifySessionCookieEx(r); info.Valid {
		return true, info.Role, info.ShareID, info.Nick
	}
	return false, "", "", ""
}

func (ws *WebHubServer) isAuthorizedRequest(r *http.Request, providedKey string) bool {
	ok, _, _, _ := ws.resolveRequestAuth(r, providedKey)
	return ok
}

func (ws *WebHubServer) isReadOnlyRequest(r *http.Request, providedKey string) bool {
	ok, role, _, _ := ws.resolveRequestAuth(r, providedKey)
	return ok && role == "share_view"
}

func (ws *WebHubServer) isAdminRequest(r *http.Request, providedKey string) bool {
	ok, role, _, _ := ws.resolveRequestAuth(r, providedKey)
	return ok && role == "admin"
}

func (ws *WebHubServer) extractShareID(r *http.Request, providedKey string) string {
	ok, _, sid, _ := ws.resolveRequestAuth(r, providedKey)
	if !ok {
		return ""
	}
	return sid
}

func (ws *WebHubServer) resolveBaseURL(r *http.Request) string {
	baseURL := ws.publicURL
	if baseURL == "" && r != nil && r.Host != "" {
		scheme := "http"
		if r.TLS != nil || strings.EqualFold(r.Header.Get("X-Forwarded-Proto"), "https") {
			scheme = "https"
		}
		baseURL = scheme + "://" + r.Host
	}
	return strings.TrimRight(baseURL, "/")
}

func (ws *WebHubServer) buildInviteCode(r *http.Request) (string, string) {
	baseURL := ws.resolveBaseURL(r)
	payload, _ := json.Marshal(map[string]string{
		"m": "lan",
		"u": baseURL,
		"k": ws.roomKey,
	})
	return "MHT-ROOM-" + base64.RawURLEncoding.EncodeToString(payload), baseURL
}

func (ws *WebHubServer) buildShareInfoResponse(baseURL, role string) map[string]any {
	ws.shareMu.Lock()
	editSlot := ws.shares.Edit
	viewSlot := ws.shares.View
	ws.shareMu.Unlock()

	viewURL := baseURL + "/s/" + viewSlot.Token
	editURL := baseURL + "/s/" + editSlot.Token
	isAdmin := role == "admin"
	isReadOnly := role == "share_view"
	if isReadOnly {
		// Never expose edit token to read-only viewers!
		editURL = ""
	}
	return map[string]any{
		"ok":            true,
		"serverUrl":     baseURL,
		"role":          role,
		"isAdmin":       isAdmin,
		"isReadOnly":    isReadOnly,
		"editUrl":       editURL,
		"editEnabled":   isSlotActive(editSlot),
		"editRawEnable": editSlot.Enabled,
		"editExpiresAt": editSlot.ExpiresAt,
		"editCreatedAt": editSlot.CreatedAt,
		"viewUrl":       viewURL,
		"viewEnabled":   isSlotActive(viewSlot),
		"viewRawEnable": viewSlot.Enabled,
		"viewExpiresAt": viewSlot.ExpiresAt,
		"viewCreatedAt": viewSlot.CreatedAt,
	}
}

func extractTokenFromShareInput(rawToken, rawURL string) string {
	if t := strings.TrimSpace(rawToken); t != "" {
		return strings.Trim(t, "/")
	}
	u := strings.TrimSpace(rawURL)
	if idx := strings.Index(u, "/s/"); idx >= 0 {
		rest := u[idx+3:]
		if q := strings.IndexAny(rest, "?#/"); q >= 0 {
			rest = rest[:q]
		}
		return strings.TrimSpace(rest)
	}
	return ""
}

func (ws *WebHubServer) renderShareInvalidHTML(reason string) string {
	if strings.TrimSpace(reason) == "" {
		reason = "该分享协作链接已失效、已过期或已被管理员重置。"
	}
	return `<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>分享链接已失效 · 会员层级树状图</title>
  <style>
    * { box-sizing: border-box; }
    body {
      margin: 0; min-height: 100vh; display: flex; align-items: center; justify-content: center;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
      background: linear-gradient(135deg, #fef2f2 0%, #f8fafc 55%, #eff6ff 100%);
      color: #0f172a; padding: 16px;
    }
    .card {
      width: 100%; max-width: 440px; background: #ffffff; border: 1px solid #fecaca;
      border-radius: 16px; padding: 28px 26px; box-shadow: 0 20px 50px rgba(15, 23, 42, 0.10);
      text-align: center;
    }
    .icon { font-size: 42px; margin-bottom: 10px; }
    h1 { margin: 0 0 8px; font-size: 19px; color: #b91c1c; }
    p { margin: 0 0 18px; font-size: 13.5px; color: #475569; line-height: 1.6; }
    a.btn {
      display: inline-block; padding: 10px 18px; border-radius: 9px; background: #2563eb;
      color: #fff; text-decoration: none; font-size: 13.5px; font-weight: 600;
    }
    a.btn:hover { background: #1d4ed8; }
  </style>
</head>
<body>
  <main class="card">
    <div class="icon">🔗</div>
    <h1>分享协作链接不可用</h1>
    <p>` + html.EscapeString(reason) + `<br/>请联系团队管理员在桌面 EXE 顶栏点击「🔗 分享链接」重新发送最新链接。</p>
    <a class="btn" href="/">使用管理员口令登录</a>
  </main>
</body>
</html>`
}

func (ws *WebHubServer) renderLoginHTML() string {
	return `<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>团队安全登录 · 会员层级树状图与战力诊断系统</title>
  <style>
    * { box-sizing: border-box; }
    body {
      margin: 0; min-height: 100vh; display: flex; align-items: center; justify-content: center;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
      background: linear-gradient(135deg, #eff6ff 0%, #f8fafc 50%, #ecfdf5 100%);
      color: #0f172a; padding: 16px;
    }
    .card {
      width: 100%; max-width: 420px; background: #ffffff; border: 1px solid #e2e8f0;
      border-radius: 16px; padding: 28px 26px; box-shadow: 0 20px 50px rgba(15, 23, 42, 0.10);
    }
    .badge {
      display: inline-block; font-size: 11px; font-weight: 700; color: #1d4ed8;
      background: #dbeafe; padding: 3px 10px; border-radius: 999px; margin-bottom: 10px;
    }
    h1 { margin: 0 0 6px; font-size: 19px; line-height: 1.35; }
    p.sub { margin: 0 0 20px; font-size: 12.5px; color: #64748b; line-height: 1.5; }
    label { display: block; font-size: 12.5px; font-weight: 600; margin-bottom: 6px; color: #334155; }
    input {
      width: 100%; height: 40px; padding: 8px 12px; border: 1px solid #cbd5e1; border-radius: 9px;
      font-size: 14px; outline: none; margin-bottom: 14px; background: #f8fafc;
    }
    input:focus { border-color: #2563eb; background: #ffffff; box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.15); }
    button {
      width: 100%; height: 42px; border: none; border-radius: 9px; font-size: 14px; font-weight: 700;
      color: #ffffff; background: #2563eb; cursor: pointer; transition: background 0.15s;
    }
    button:hover:not(:disabled) { background: #1d4ed8; }
    button:disabled { opacity: 0.6; cursor: not-allowed; }
    .err {
      display: none; margin-bottom: 14px; padding: 9px 12px; border-radius: 8px;
      background: #fef2f2; border: 1px solid #fecaca; color: #b91c1c; font-size: 12.5px;
    }
    .foot { margin-top: 16px; font-size: 11.5px; color: #94a3b8; text-align: center; line-height: 1.5; }
  </style>
</head>
<body>
  <main class="card">
    <span class="badge">🔐 团队专属云端协同 ` + html.EscapeString(AppVersion) + `</span>
    <h1>🌳 会员层级树状图与战力诊断</h1>
    <p class="sub">全端 50ms 实时双向同步（网页版 ↔ Windows 桌面 EXE ↔ 服务器主表）。请输入团队访问口令，或直接打开管理员发出的「🔗 分享链接」免密进入。</p>
    <div id="err" class="err" role="alert"></div>
    <form id="login-form">
      <label for="nickname">您的协作昵称（在线同事可见）</label>
      <input id="nickname" data-testid="login-nickname" type="text" placeholder="如：张总 / 王姐 / 小李" autocomplete="username" />
      <label for="password">团队访问口令 *</label>
      <input id="password" data-testid="login-password" type="password" placeholder="请输入 20 位团队访问口令" autocomplete="current-password" required />
      <button id="submit-btn" data-testid="btn-login-submit" type="submit">🔓 验证并进入实时工作台</button>
    </form>
    <div class="foot">已启用签名 Cookie 鉴权与防爆破限流 · 未登录绝不返回任何会员数据</div>
  </main>
  <script>
    const nickEl = document.getElementById('nickname');
    try { nickEl.value = localStorage.getItem('mht_web_nick') || ''; } catch (e) {}
    document.getElementById('login-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      const errEl = document.getElementById('err');
      const btn = document.getElementById('submit-btn');
      errEl.style.display = 'none';
      const password = document.getElementById('password').value.trim();
      const nickname = nickEl.value.trim() || '协作成员';
      try { localStorage.setItem('mht_web_nick', nickname); } catch (_e) {}
      btn.disabled = true;
      btn.textContent = '⏳ 正在验证口令…';
      try {
        const resp = await fetch('/auth/login', {
          method: 'POST',
          credentials: 'same-origin',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ password, nickname })
        });
        const data = await resp.json();
        if (data && data.ok) {
          window.location.replace('/');
          return;
        }
        errEl.textContent = (data && data.message) || '访问口令错误，请重试';
        errEl.style.display = 'block';
      } catch (err) {
        errEl.textContent = '连接服务器失败：' + (err.message || err);
        errEl.style.display = 'block';
      } finally {
        btn.disabled = false;
        btn.textContent = '🔓 验证并进入实时工作台';
      }
    });
  </script>
</body>
</html>`
}

func (ws *WebHubServer) renderAuthenticatedAppHTML(nickname string, role string) []byte {
	if role == "" {
		role = "admin"
	}
	nickJSON, _ := json.Marshal(nickname)
	verJSON, _ := json.Marshal(AppVersion)
	roleJSON, _ := json.Marshal(role)
	isReadOnly := "false"
	if role == "share_view" {
		isReadOnly = "true"
	}
	inject := fmt.Sprintf(
		"<script>window.__WEB_SERVER_MODE__=true;window.__WEB_NICKNAME__=%s;window.__WEB_ROLE__=%s;window.__WEB_READONLY__=%s;window.__APP_VERSION__=%s;</script>\n</head>",
		string(nickJSON),
		string(roleJSON),
		isReadOnly,
		string(verJSON),
	)
	page := string(embeddedDesktopHTML)
	if strings.Contains(page, "</head>") {
		page = strings.Replace(page, "</head>", inject, 1)
	} else {
		page = inject + page
	}
	return []byte(page)
}

func (ws *WebHubServer) routes() http.Handler {
	mux := http.NewServeMux()

	mux.HandleFunc("/health", func(w http.ResponseWriter, r *http.Request) {
		writeJSON(w, http.StatusOK, map[string]any{
			"ok":      true,
			"version": AppVersion,
			"mode":    "web_hub",
		})
	})

	// Zero-password direct share link entry: /s/<editToken> or /s/<viewToken>
	mux.HandleFunc("/s/", func(w http.ResponseWriter, r *http.Request) {
		ip := clientRemoteIP(r)
		if locked, waitSec := ws.limiter.isLocked(ip); locked {
			w.Header().Set("Content-Type", "text/html; charset=utf-8")
			w.Header().Set("Cache-Control", "no-store")
			w.WriteHeader(http.StatusTooManyRequests)
			_, _ = w.Write([]byte(ws.renderShareInvalidHTML(fmt.Sprintf("尝试次数过多，请 %d 秒后重试。", waitSec))))
			return
		}
		tok := strings.Trim(strings.TrimPrefix(r.URL.Path, "/s/"), "/")
		ok, role, slot := ws.matchShareToken(tok)
		if !ok {
			ws.limiter.recordFail(ip)
			w.Header().Set("Content-Type", "text/html; charset=utf-8")
			w.Header().Set("Cache-Control", "no-store")
			w.WriteHeader(http.StatusForbidden)
			_, _ = w.Write([]byte(ws.renderShareInvalidHTML("该分享协作链接已失效、已过期或已被管理员重置。")))
			return
		}
		ws.limiter.clear(ip)

		// Pick nickname: ?nick= > existing cookie nickname > friendly default
		nick := sanitizeNickname(r.URL.Query().Get("nick"), "")
		if nick == "" {
			if prev := ws.verifySessionCookieEx(r); prev.Valid && prev.Nick != "" {
				nick = prev.Nick
			}
		}
		if nick == "" {
			if role == "share_view" {
				nick = "访客-" + generateShortDigits(4)
			} else {
				nick = "协作成员-" + generateShortDigits(4)
			}
		}

		ttl := 7 * 24 * time.Hour
		if slot.ExpiresAt > 0 {
			rem := time.Until(time.Unix(slot.ExpiresAt, 0))
			if rem <= 0 {
				w.Header().Set("Content-Type", "text/html; charset=utf-8")
				w.WriteHeader(http.StatusForbidden)
				_, _ = w.Write([]byte(ws.renderShareInvalidHTML("该分享协作链接已过期。")))
				return
			}
			if rem < ttl {
				ttl = rem
			}
		}
		tokCookie := ws.signSessionTokenEx(role, slot.TokenID, nick, ttl)
		http.SetCookie(w, &http.Cookie{
			Name:     webSessionCookieName,
			Value:    tokCookie,
			Path:     "/",
			MaxAge:   int(ttl.Seconds()),
			HttpOnly: true,
			SameSite: http.SameSiteLaxMode,
		})
		w.Header().Set("Cache-Control", "no-store")
		w.Header().Set("Referrer-Policy", "no-referrer")
		http.Redirect(w, r, "/", http.StatusFound)
	})

	mux.HandleFunc("/auth/login", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodPost {
			writeJSON(w, http.StatusMethodNotAllowed, map[string]any{"ok": false, "message": "仅支持 POST 登录"})
			return
		}
		ip := clientRemoteIP(r)
		if locked, waitSec := ws.limiter.isLocked(ip); locked {
			writeJSON(w, http.StatusTooManyRequests, map[string]any{
				"ok":      false,
				"message": fmt.Sprintf("尝试次数过多，请 %d 秒后重试", waitSec),
			})
			return
		}
		var req struct {
			Password string `json:"password"`
			Nickname string `json:"nickname"`
		}
		if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
			writeJSON(w, http.StatusBadRequest, map[string]any{"ok": false, "message": "无效登录请求"})
			return
		}
		if subtle.ConstantTimeCompare([]byte(strings.TrimSpace(req.Password)), []byte(ws.roomKey)) != 1 {
			ws.limiter.recordFail(ip)
			writeJSON(w, http.StatusUnauthorized, map[string]any{"ok": false, "message": "访问口令错误，请核对后重试"})
			return
		}
		ws.limiter.clear(ip)
		nick := sanitizeNickname(req.Nickname, "管理员")
		tok := ws.signSessionTokenEx("admin", "", nick, 7*24*time.Hour)
		http.SetCookie(w, &http.Cookie{
			Name:     webSessionCookieName,
			Value:    tok,
			Path:     "/",
			MaxAge:   7 * 24 * 3600,
			HttpOnly: true,
			SameSite: http.SameSiteLaxMode,
		})
		writeJSON(w, http.StatusOK, map[string]any{"ok": true, "nickname": nick, "role": "admin"})
	})

	mux.HandleFunc("/auth/nickname", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodPost {
			writeJSON(w, http.StatusMethodNotAllowed, map[string]any{"ok": false, "message": "仅支持 POST"})
			return
		}
		info := ws.verifySessionCookieEx(r)
		if !info.Valid {
			writeJSON(w, http.StatusUnauthorized, map[string]any{"ok": false, "message": "会话已失效，请重新打开链接"})
			return
		}
		var req struct {
			Nickname string `json:"nickname"`
		}
		if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
			writeJSON(w, http.StatusBadRequest, map[string]any{"ok": false, "message": "无效请求"})
			return
		}
		nick := sanitizeNickname(req.Nickname, info.Nick)
		rem := time.Until(time.Unix(info.ExpUnix, 0))
		if rem < time.Minute {
			rem = 24 * time.Hour
		}
		tok := ws.signSessionTokenEx(info.Role, info.ShareID, nick, rem)
		http.SetCookie(w, &http.Cookie{
			Name:     webSessionCookieName,
			Value:    tok,
			Path:     "/",
			MaxAge:   int(rem.Seconds()),
			HttpOnly: true,
			SameSite: http.SameSiteLaxMode,
		})
		writeJSON(w, http.StatusOK, map[string]any{"ok": true, "nickname": nick, "role": info.Role})
	})

	mux.HandleFunc("/auth/logout", func(w http.ResponseWriter, r *http.Request) {
		http.SetCookie(w, &http.Cookie{
			Name:     webSessionCookieName,
			Value:    "",
			Path:     "/",
			MaxAge:   -1,
			HttpOnly: true,
			SameSite: http.SameSiteLaxMode,
		})
		writeJSON(w, http.StatusOK, map[string]any{"ok": true})
	})

	mux.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path != "/" {
			http.NotFound(w, r)
			return
		}
		w.Header().Set("Content-Type", "text/html; charset=utf-8")
		w.Header().Set("Cache-Control", "no-store")
		w.Header().Set("X-Content-Type-Options", "nosniff")
		info := ws.verifySessionCookieEx(r)
		if !info.Valid {
			_, _ = w.Write([]byte(ws.renderLoginHTML()))
			return
		}
		_, _ = w.Write(ws.renderAuthenticatedAppHTML(info.Nick, info.Role))
	})

	// 50ms Real-Time Collaboration Hub (dual-auth: Web Session Cookie OR Desktop EXE roomKey / share:<token>)
	mux.HandleFunc("/collab/events", ws.hub.handleEvents)
	mux.HandleFunc("/collab/op", ws.hub.handleOp)

	// Dual-Mode Share Link Management APIs
	mux.HandleFunc("/api/share/info", func(w http.ResponseWriter, r *http.Request) {
		var req struct {
			Key string `json:"key"`
		}
		if r.Method == http.MethodPost && r.Body != nil {
			_ = json.NewDecoder(r.Body).Decode(&req)
		}
		ok, role, _, _ := ws.resolveRequestAuth(r, req.Key)
		if !ok {
			writeJSON(w, http.StatusUnauthorized, map[string]any{"ok": false, "message": "未登录或口令无效"})
			return
		}
		writeJSON(w, http.StatusOK, ws.buildShareInfoResponse(ws.resolveBaseURL(r), role))
	})

	mux.HandleFunc("/api/share/reset", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodPost {
			writeJSON(w, http.StatusMethodNotAllowed, map[string]any{"ok": false, "message": "仅支持 POST"})
			return
		}
		var req struct {
			Key      string `json:"key"`
			Kind     string `json:"kind"` // "edit" | "view"
			TTLHours int    `json:"ttlHours"`
		}
		if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
			writeJSON(w, http.StatusBadRequest, map[string]any{"ok": false, "message": "无效请求"})
			return
		}
		ok, role, _, _ := ws.resolveRequestAuth(r, req.Key)
		if !ok {
			writeJSON(w, http.StatusUnauthorized, map[string]any{"ok": false, "message": "未登录或口令无效"})
			return
		}
		if role != "admin" {
			writeJSON(w, http.StatusForbidden, map[string]any{"ok": false, "message": "仅管理员可重置或作废分享链接"})
			return
		}
		kind := strings.ToLower(strings.TrimSpace(req.Kind))
		if kind != "view" {
			kind = "edit"
		}
		var oldID string
		ws.shareMu.Lock()
		if kind == "view" {
			oldID = ws.shares.View.TokenID
			ws.shares.View = newShareSlot(req.TTLHours)
		} else {
			oldID = ws.shares.Edit.TokenID
			ws.shares.Edit = newShareSlot(req.TTLHours)
		}
		ws.saveSharesLocked()
		ws.shareMu.Unlock()

		kicked := ws.hub.DisconnectShareClients(oldID)
		res := ws.buildShareInfoResponse(ws.resolveBaseURL(r), role)
		res["resetKind"] = kind
		res["kickedCount"] = kicked
		writeJSON(w, http.StatusOK, res)
	})

	mux.HandleFunc("/api/share/toggle", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodPost {
			writeJSON(w, http.StatusMethodNotAllowed, map[string]any{"ok": false, "message": "仅支持 POST"})
			return
		}
		var req struct {
			Key     string `json:"key"`
			Kind    string `json:"kind"` // "edit" | "view"
			Enabled bool   `json:"enabled"`
		}
		if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
			writeJSON(w, http.StatusBadRequest, map[string]any{"ok": false, "message": "无效请求"})
			return
		}
		ok, role, _, _ := ws.resolveRequestAuth(r, req.Key)
		if !ok {
			writeJSON(w, http.StatusUnauthorized, map[string]any{"ok": false, "message": "未登录或口令无效"})
			return
		}
		if role != "admin" {
			writeJSON(w, http.StatusForbidden, map[string]any{"ok": false, "message": "仅管理员可暂停或恢复分享链接"})
			return
		}
		kind := strings.ToLower(strings.TrimSpace(req.Kind))
		if kind != "view" {
			kind = "edit"
		}
		var targetID string
		ws.shareMu.Lock()
		if kind == "view" {
			ws.shares.View.Enabled = req.Enabled
			targetID = ws.shares.View.TokenID
		} else {
			ws.shares.Edit.Enabled = req.Enabled
			targetID = ws.shares.Edit.TokenID
		}
		ws.saveSharesLocked()
		ws.shareMu.Unlock()

		kicked := 0
		if !req.Enabled {
			kicked = ws.hub.DisconnectShareClients(targetID)
		}
		res := ws.buildShareInfoResponse(ws.resolveBaseURL(r), role)
		res["toggledKind"] = kind
		res["kickedCount"] = kicked
		writeJSON(w, http.StatusOK, res)
	})

	mux.HandleFunc("/api/share/redeem", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodPost {
			writeJSON(w, http.StatusMethodNotAllowed, map[string]any{"ok": false, "message": "仅支持 POST"})
			return
		}
		ip := clientRemoteIP(r)
		if locked, waitSec := ws.limiter.isLocked(ip); locked {
			writeJSON(w, http.StatusTooManyRequests, map[string]any{
				"ok":      false,
				"message": fmt.Sprintf("尝试次数过多，请 %d 秒后重试", waitSec),
			})
			return
		}
		var req struct {
			Token    string `json:"token"`
			ShareUrl string `json:"shareUrl"`
		}
		if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
			writeJSON(w, http.StatusBadRequest, map[string]any{"ok": false, "message": "无效请求"})
			return
		}
		tok := extractTokenFromShareInput(req.Token, req.ShareUrl)
		ok, role, _ := ws.matchShareToken(tok)
		if !ok {
			ws.limiter.recordFail(ip)
			writeJSON(w, http.StatusUnauthorized, map[string]any{"ok": false, "message": "分享链接无效、已暂停或已被管理员重置"})
			return
		}
		ws.limiter.clear(ip)
		writeJSON(w, http.StatusOK, map[string]any{
			"ok":         true,
			"role":       role,
			"isReadOnly": role == "share_view",
			"shareKey":   "share:" + tok,
			"serverUrl":  ws.resolveBaseURL(r),
		})
	})

	// Server-side IP geolocation with persistent dataDir/ip_geo_cache.json
	mux.HandleFunc("/api/geo/resolve-ips", func(w http.ResponseWriter, r *http.Request) {
		if !ws.isAuthorizedRequest(r, "") {
			writeJSON(w, http.StatusUnauthorized, map[string]any{"ok": false, "message": "未登录或口令无效"})
			return
		}
		var req struct {
			IPs []string `json:"ips"`
		}
		if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
			writeJSON(w, http.StatusBadRequest, map[string]any{"ok": false, "message": "无效请求体"})
			return
		}
		geoMap, cachedHits, remoteResolved := resolveIPRegions(ws.dataDir, req.IPs, ws.geoApiEndpoint)
		writeJSON(w, http.StatusOK, map[string]any{
			"ok":             true,
			"regions":        geoMap,
			"cachedHits":     cachedHits,
			"remoteResolved": remoteResolved,
		})
	})

	// Authenticated 1-click download of latest live 5-sheet Excel workbook
	mux.HandleFunc("/api/export-xlsx", func(w http.ResponseWriter, r *http.Request) {
		ok, role, _, _ := ws.resolveRequestAuth(r, "")
		if !ok {
			writeJSON(w, http.StatusUnauthorized, map[string]any{"ok": false, "message": "未登录或口令无效"})
			return
		}
		if role == "share_view" {
			writeJSON(w, http.StatusForbidden, map[string]any{"ok": false, "message": "只读分享链接不支持导出完整原始主表"})
			return
		}
		recs, _ := ws.hub.SnapshotRecords()
		xlsxBytes, err := WriteCollabXlsx(recs)
		if err != nil {
			writeJSON(w, http.StatusInternalServerError, map[string]any{"ok": false, "message": err.Error()})
			return
		}
		dlName := fmt.Sprintf("会员层级协作与诊断主表_%s.xlsx", time.Now().Format("20060102_1504"))
		w.Header().Set("Content-Type", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
		w.Header().Set("Cache-Control", "no-store")
		w.Header().Set("Content-Disposition", fmt.Sprintf(`attachment; filename="member_hierarchy_master.xlsx"; filename*=UTF-8''%s`, url.PathEscape(dlName)))
		_, _ = w.Write(xlsxBytes)
	})

	// Authenticated invite code for Windows Desktop EXE teammates
	// Admin gets master invite code; share_edit guest gets share-link based invite code (never exposes master roomKey)
	mux.HandleFunc("/api/server/invite-info", func(w http.ResponseWriter, r *http.Request) {
		info := ws.verifySessionCookieEx(r)
		if !info.Valid {
			writeJSON(w, http.StatusUnauthorized, map[string]any{"ok": false, "message": "请先登录网页工作台"})
			return
		}
		baseURL := ws.resolveBaseURL(r)
		if info.Role == "admin" {
			code, _ := ws.buildInviteCode(r)
			res := ws.buildShareInfoResponse(baseURL, info.Role)
			res["mode"] = "lan"
			res["url"] = baseURL
			res["inviteCode"] = code
			writeJSON(w, http.StatusOK, res)
			return
		}
		ws.shareMu.Lock()
		tok := ws.shares.Edit.Token
		if info.Role == "share_view" {
			tok = ws.shares.View.Token
		}
		ws.shareMu.Unlock()
		payload, _ := json.Marshal(map[string]string{
			"m": "lan",
			"u": baseURL,
			"k": "share:" + tok,
		})
		res := ws.buildShareInfoResponse(baseURL, info.Role)
		res["mode"] = "lan"
		res["url"] = baseURL
		res["inviteCode"] = "MHT-ROOM-" + base64.RawURLEncoding.EncodeToString(payload)
		writeJSON(w, http.StatusOK, res)
	})

	// Authenticated rolling server backups list & 1-click live restore
	mux.HandleFunc("/api/backups/list", func(w http.ResponseWriter, r *http.Request) {
		ok, role, _, _ := ws.resolveRequestAuth(r, "")
		if !ok {
			writeJSON(w, http.StatusUnauthorized, map[string]any{"ok": false, "message": "未登录或口令无效"})
			return
		}
		if role == "share_view" {
			writeJSON(w, http.StatusForbidden, map[string]any{"ok": false, "message": "只读分享链接不可查看服务器备份列表"})
			return
		}
		writeJSON(w, http.StatusOK, map[string]any{
			"ok":      true,
			"backups": listBackups(ws.dataDir),
		})
	})

	mux.HandleFunc("/api/backups/restore", func(w http.ResponseWriter, r *http.Request) {
		ok, role, _, nick := ws.resolveRequestAuth(r, "")
		if !ok {
			writeJSON(w, http.StatusUnauthorized, map[string]any{"ok": false, "message": "未登录或口令无效"})
			return
		}
		if role == "share_view" {
			writeJSON(w, http.StatusForbidden, map[string]any{"ok": false, "message": "只读分享链接不可回滚服务器历史备份"})
			return
		}
		var req struct {
			Name string `json:"name"`
		}
		if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
			writeJSON(w, http.StatusBadRequest, map[string]any{"ok": false, "message": "无效请求"})
			return
		}
		snap, err := loadBackupByName(ws.dataDir, req.Name)
		if err != nil {
			writeJSON(w, http.StatusOK, map[string]any{"ok": false, "message": err.Error()})
			return
		}
		ver := ws.hub.ReplaceAllFromBackup(snap.Records, nick, "从历史备份恢复 ("+req.Name+")")
		writeJSON(w, http.StatusOK, map[string]any{
			"ok":      true,
			"version": ver,
			"savedAt": snap.SavedAt,
			"reason":  snap.Reason,
			"docName": snap.DocName,
			"records": snap.Records,
		})
	})

	return mux
}
