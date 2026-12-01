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
	if length < 16 {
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

func clientRemoteIP(r *http.Request) string {
	host, _, err := net.SplitHostPort(strings.TrimSpace(r.RemoteAddr))
	if err == nil && host != "" {
		return host
	}
	return strings.TrimSpace(r.RemoteAddr)
}

// WebHubServer serves both the password-protected Web App and the 50ms Desktop EXE Collab Hub on one port.
type WebHubServer struct {
	dataDir        string
	masterPath     string
	roomKey        string
	publicURL      string
	geoApiEndpoint string
	hmacSecret     []byte
	hub            *CollabHub
	limiter        *loginFailTracker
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
	ws.hub.InitStandalone(ws.roomKey, initialRecords, ws.masterPath, ws.dataDir, ws.isAuthorizedRequest)
	return ws
}

func (ws *WebHubServer) signSessionToken(nickname string, ttl time.Duration) string {
	nick := strings.TrimSpace(nickname)
	if nick == "" {
		nick = "协作成员"
	}
	exp := time.Now().Add(ttl).Unix()
	payload := base64.RawURLEncoding.EncodeToString([]byte(fmt.Sprintf("%d|%s", exp, nick)))
	mac := hmac.New(sha256.New, ws.hmacSecret)
	mac.Write([]byte(payload))
	sig := base64.RawURLEncoding.EncodeToString(mac.Sum(nil))
	return payload + "." + sig
}

func (ws *WebHubServer) verifySessionCookie(r *http.Request) (bool, string) {
	c, err := r.Cookie(webSessionCookieName)
	if err != nil || strings.TrimSpace(c.Value) == "" {
		return false, ""
	}
	parts := strings.SplitN(c.Value, ".", 2)
	if len(parts) != 2 {
		return false, ""
	}
	mac := hmac.New(sha256.New, ws.hmacSecret)
	mac.Write([]byte(parts[0]))
	expectedSig := base64.RawURLEncoding.EncodeToString(mac.Sum(nil))
	if subtle.ConstantTimeCompare([]byte(parts[1]), []byte(expectedSig)) != 1 {
		return false, ""
	}
	rawPayload, err := base64.RawURLEncoding.DecodeString(parts[0])
	if err != nil {
		return false, ""
	}
	fields := strings.SplitN(string(rawPayload), "|", 2)
	if len(fields) != 2 {
		return false, ""
	}
	expUnix, err := strconv.ParseInt(fields[0], 10, 64)
	if err != nil || time.Now().Unix() > expUnix {
		return false, ""
	}
	nick := strings.TrimSpace(fields[1])
	if nick == "" {
		nick = "协作成员"
	}
	return true, nick
}

func (ws *WebHubServer) isAuthorizedRequest(r *http.Request, providedKey string) bool {
	if ok, _ := ws.verifySessionCookie(r); ok {
		return true
	}
	key := strings.TrimSpace(providedKey)
	if key == "" {
		key = strings.TrimSpace(r.Header.Get("X-Room-Key"))
	}
	if key == "" {
		key = strings.TrimSpace(r.URL.Query().Get("key"))
	}
	if key == "" {
		return false
	}
	return subtle.ConstantTimeCompare([]byte(key), []byte(ws.roomKey)) == 1
}

func (ws *WebHubServer) buildInviteCode(r *http.Request) (string, string) {
	baseURL := ws.publicURL
	if baseURL == "" && r != nil && r.Host != "" {
		scheme := "http"
		if r.TLS != nil || strings.EqualFold(r.Header.Get("X-Forwarded-Proto"), "https") {
			scheme = "https"
		}
		baseURL = scheme + "://" + r.Host
	}
	payload, _ := json.Marshal(map[string]string{
		"m": "lan",
		"u": baseURL,
		"k": ws.roomKey,
	})
	return "MHT-ROOM-" + base64.RawURLEncoding.EncodeToString(payload), baseURL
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
    <p class="sub">全端 50ms 实时双向同步（网页版 ↔ Windows 桌面 EXE ↔ 服务器主表）。请输入团队访问口令进入。</p>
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

func (ws *WebHubServer) renderAuthenticatedAppHTML(nickname string) []byte {
	nickJSON, _ := json.Marshal(nickname)
	verJSON, _ := json.Marshal(AppVersion)
	inject := fmt.Sprintf(
		"<script>window.__WEB_SERVER_MODE__=true;window.__WEB_NICKNAME__=%s;window.__APP_VERSION__=%s;</script>\n</head>",
		string(nickJSON),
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
		nick := strings.TrimSpace(req.Nickname)
		if nick == "" {
			nick = "协作成员"
		}
		tok := ws.signSessionToken(nick, 7*24*time.Hour)
		http.SetCookie(w, &http.Cookie{
			Name:     webSessionCookieName,
			Value:    tok,
			Path:     "/",
			MaxAge:   7 * 24 * 3600,
			HttpOnly: true,
			SameSite: http.SameSiteLaxMode,
		})
		writeJSON(w, http.StatusOK, map[string]any{"ok": true, "nickname": nick})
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
		ok, nick := ws.verifySessionCookie(r)
		if !ok {
			_, _ = w.Write([]byte(ws.renderLoginHTML()))
			return
		}
		_, _ = w.Write(ws.renderAuthenticatedAppHTML(nick))
	})

	// 50ms Real-Time Collaboration Hub (dual-auth: Web Session Cookie OR Desktop EXE roomKey)
	mux.HandleFunc("/collab/events", ws.hub.handleEvents)
	mux.HandleFunc("/collab/op", ws.hub.handleOp)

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
		if !ws.isAuthorizedRequest(r, "") {
			writeJSON(w, http.StatusUnauthorized, map[string]any{"ok": false, "message": "未登录或口令无效"})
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

	// Authenticated invite code for Windows Desktop EXE teammates (session cookie required!)
	mux.HandleFunc("/api/server/invite-info", func(w http.ResponseWriter, r *http.Request) {
		ok, _ := ws.verifySessionCookie(r)
		if !ok {
			writeJSON(w, http.StatusUnauthorized, map[string]any{"ok": false, "message": "请先登录网页工作台"})
			return
		}
		code, baseURL := ws.buildInviteCode(r)
		writeJSON(w, http.StatusOK, map[string]any{
			"ok":         true,
			"mode":       "lan",
			"url":        baseURL,
			"inviteCode": code,
		})
	})

	// Authenticated rolling server backups list & 1-click live restore
	mux.HandleFunc("/api/backups/list", func(w http.ResponseWriter, r *http.Request) {
		if !ws.isAuthorizedRequest(r, "") {
			writeJSON(w, http.StatusUnauthorized, map[string]any{"ok": false, "message": "未登录或口令无效"})
			return
		}
		writeJSON(w, http.StatusOK, map[string]any{
			"ok":      true,
			"backups": listBackups(ws.dataDir),
		})
	})

	mux.HandleFunc("/api/backups/restore", func(w http.ResponseWriter, r *http.Request) {
		ok, nick := ws.verifySessionCookie(r)
		if !ok && !ws.isAuthorizedRequest(r, "") {
			writeJSON(w, http.StatusUnauthorized, map[string]any{"ok": false, "message": "未登录或口令无效"})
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
