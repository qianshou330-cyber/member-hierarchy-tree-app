package main

import (
	"crypto/rand"
	"crypto/subtle"
	"encoding/json"
	"fmt"
	"math/big"
	"net"
	"net/http"
	"strings"
	"sync"
	"time"
)

// CollabHub is a zero-dependency real-time multi-user collaboration room server
// powered by Go net/http + SSE (Server-Sent Events) for < 50ms Tencent Docs-style sync.
type CollabHub struct {
	mu             sync.Mutex
	running        bool
	listener       net.Listener
	server         *http.Server
	port           int
	roomKey        string
	persistPath    string
	backupDir      string
	lastAutoBackup time.Time
	authCheck        func(r *http.Request, providedKey string) bool
	readOnlyCheck    func(r *http.Request, providedKey string) bool
	adminCheck       func(r *http.Request, providedKey string) bool
	shareIDExtractor func(r *http.Request, providedKey string) string
	supportsShare    bool
	version          int
	updatedAt        string
	updatedBy        string
	records          []MemberRecord
	clients          map[string]*sseClient
	presence         map[string]CollabPresence
}

type sseClient struct {
	id      string
	nick    string
	shareID string
	closed  bool
	ch      chan string
}

func newCollabHub() *CollabHub {
	return &CollabHub{
		clients:  make(map[string]*sseClient),
		presence: make(map[string]CollabPresence),
	}
}

func generateShortRoomKey() string {
	const alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
	var sb strings.Builder
	for i := 0; i < 6; i++ {
		n, err := rand.Int(rand.Reader, big.NewInt(int64(len(alphabet))))
		if err != nil {
			sb.WriteByte('K')
		} else {
			sb.WriteByte(alphabet[n.Int64()])
		}
	}
	return sb.String()
}

func listLocalLanIPs() []string {
	ips := []string{}
	ifaces, err := net.Interfaces()
	if err != nil {
		return ips
	}
	for _, iface := range ifaces {
		if iface.Flags&net.FlagUp == 0 || iface.Flags&net.FlagLoopback != 0 {
			continue
		}
		addrs, err := iface.Addrs()
		if err != nil {
			continue
		}
		for _, a := range addrs {
			if ipnet, ok := a.(*net.IPNet); ok && ipnet.IP != nil {
				if v4 := ipnet.IP.To4(); v4 != nil && !v4.IsLoopback() {
					ips = append(ips, v4.String())
				}
			}
		}
	}
	return ips
}

func (h *CollabHub) Start(bindAddr string, roomKey string, initialRecords []MemberRecord, persistPath string) (map[string]any, error) {
	h.mu.Lock()
	if h.running {
		info := h.statusLocked()
		h.mu.Unlock()
		return info, nil
	}
	if strings.TrimSpace(roomKey) == "" {
		roomKey = generateShortRoomKey()
	}
	if strings.TrimSpace(bindAddr) == "" {
		bindAddr = "0.0.0.0:0"
	}
	ln, err := net.Listen("tcp", bindAddr)
	if err != nil {
		h.mu.Unlock()
		return nil, err
	}
	h.listener = ln
	h.port = ln.Addr().(*net.TCPAddr).Port
	h.roomKey = strings.TrimSpace(roomKey)
	h.persistPath = strings.TrimSpace(persistPath)
	h.records = normalizeRecords(initialRecords)
	if h.version == 0 {
		h.version = 1
	}
	h.updatedAt = nowDateTimeStr()
	h.updatedBy = "主机初始化"
	h.running = true
	h.clients = make(map[string]*sseClient)
	h.presence = make(map[string]CollabPresence)

	mux := http.NewServeMux()
	mux.HandleFunc("/collab/events", h.handleEvents)
	mux.HandleFunc("/collab/op", h.handleOp)
	h.server = &http.Server{Handler: mux, ReadHeaderTimeout: 10 * time.Second}
	go func() {
		_ = h.server.Serve(ln)
	}()

	info := h.statusLocked()
	h.mu.Unlock()
	return info, nil
}

func (h *CollabHub) Stop() {
	h.mu.Lock()
	if !h.running {
		h.mu.Unlock()
		return
	}
	h.running = false
	for id, c := range h.clients {
		if !c.closed {
			c.closed = true
			close(c.ch)
		}
		delete(h.clients, id)
	}
	h.presence = make(map[string]CollabPresence)
	srv := h.server
	ln := h.listener
	h.server = nil
	h.listener = nil
	h.mu.Unlock()
	if srv != nil {
		_ = srv.Close()
	}
	if ln != nil {
		_ = ln.Close()
	}
}

func (h *CollabHub) Status() map[string]any {
	h.mu.Lock()
	defer h.mu.Unlock()
	return h.statusLocked()
}

func (h *CollabHub) statusLocked() map[string]any {
	lanIPs := listLocalLanIPs()
	urls := make([]string, 0, len(lanIPs)+1)
	for _, ip := range lanIPs {
		urls = append(urls, fmt.Sprintf("http://%s:%d", ip, h.port))
	}
	localURL := fmt.Sprintf("http://127.0.0.1:%d", h.port)
	if len(urls) == 0 {
		urls = append(urls, localURL)
	}
	return map[string]any{
		"ok":          true,
		"running":     h.running,
		"port":        h.port,
		"roomKey":     h.roomKey,
		"localUrl":    localURL,
		"lanUrls":     urls,
		"primaryUrl":  urls[0],
		"version":     h.version,
		"recordCount": len(h.records),
		"onlineUsers": h.onlineListLocked(),
	}
}

func (h *CollabHub) onlineListLocked() []CollabPresence {
	out := make([]CollabPresence, 0, len(h.presence))
	for _, p := range h.presence {
		out = append(out, p)
	}
	return out
}

func (h *CollabHub) broadcastLocked(eventType string, payload map[string]any) {
	b, err := json.Marshal(payload)
	if err != nil {
		return
	}
	msg := fmt.Sprintf("event: %s\ndata: %s\n\n", eventType, string(b))
	for _, c := range h.clients {
		if c.closed {
			continue
		}
		select {
		case c.ch <- msg:
		default:
			// Slow consumer: skip single tick; next heartbeat/patch catches up
		}
	}
}

func (h *CollabHub) InitStandalone(roomKey string, initialRecords []MemberRecord, persistPath string, backupDir string, authCheck func(*http.Request, string) bool) {
	h.mu.Lock()
	defer h.mu.Unlock()
	h.roomKey = strings.TrimSpace(roomKey)
	h.persistPath = strings.TrimSpace(persistPath)
	h.backupDir = strings.TrimSpace(backupDir)
	h.authCheck = authCheck
	h.records = normalizeRecords(initialRecords)
	if h.version == 0 {
		h.version = 1
	}
	h.updatedAt = nowDateTimeStr()
	h.updatedBy = "云端服务器启动"
	h.running = true
	if h.clients == nil {
		h.clients = make(map[string]*sseClient)
	}
	if h.presence == nil {
		h.presence = make(map[string]CollabPresence)
	}
}

func (h *CollabHub) SetShareHooks(
	readOnlyCheck func(*http.Request, string) bool,
	adminCheck func(*http.Request, string) bool,
	shareIDExtractor func(*http.Request, string) string,
) {
	h.mu.Lock()
	defer h.mu.Unlock()
	h.supportsShare = true
	h.readOnlyCheck = readOnlyCheck
	h.adminCheck = adminCheck
	h.shareIDExtractor = shareIDExtractor
}

// DisconnectShareClients immediately revokes and disconnects every active SSE stream
// bound to a reset or paused share token ID.
func (h *CollabHub) DisconnectShareClients(shareID string) int {
	target := strings.TrimSpace(shareID)
	if target == "" {
		return 0
	}
	h.mu.Lock()
	defer h.mu.Unlock()
	revokedMsg := "event: revoked\ndata: {\"reason\":\"share_revoked\"}\n\n"
	kicked := 0
	for id, c := range h.clients {
		if c.shareID != target {
			continue
		}
		if !c.closed {
			select {
			case c.ch <- revokedMsg:
			default:
			}
			c.closed = true
			close(c.ch)
		}
		delete(h.clients, id)
		delete(h.presence, id)
		kicked++
	}
	if kicked > 0 {
		h.broadcastLocked("presence", map[string]any{
			"type":        "presence",
			"onlineUsers": h.onlineListLocked(),
		})
	}
	return kicked
}

func (h *CollabHub) SnapshotRecords() ([]MemberRecord, int) {
	h.mu.Lock()
	defer h.mu.Unlock()
	out := make([]MemberRecord, len(h.records))
	copy(out, h.records)
	return out, h.version
}

func (h *CollabHub) ReplaceAllFromBackup(records []MemberRecord, operator string, label string) int {
	h.mu.Lock()
	defer h.mu.Unlock()
	if h.backupDir != "" && len(h.records) > 0 {
		_, _ = saveAutoBackup(h.backupDir, "pre_restore", "master.xlsx", h.records)
	}
	h.records = normalizeRecords(records)
	h.version++
	h.updatedAt = nowDateTimeStr()
	if strings.TrimSpace(operator) == "" {
		operator = "管理员"
	}
	h.updatedBy = operator
	h.persistLocked()
	if h.backupDir != "" && len(h.records) > 0 {
		_, _ = saveAutoBackup(h.backupDir, "post_restore", "master.xlsx", h.records)
		h.lastAutoBackup = time.Now()
	}
	h.broadcastLocked("full", map[string]any{
		"type":     "full",
		"version":  h.version,
		"operator": operator,
		"clientId": "",
		"opLabel":  label,
		"records":  h.records,
	})
	return h.version
}

func (h *CollabHub) isAuthorizedLocked(r *http.Request, providedKey string) bool {
	if h.authCheck != nil {
		return h.authCheck(r, providedKey)
	}
	if h.roomKey == "" {
		return true
	}
	return subtle.ConstantTimeCompare([]byte(providedKey), []byte(h.roomKey)) == 1
}

func (h *CollabHub) persistLocked() {
	if h.persistPath != "" {
		_ = WriteDocumentFile(h.persistPath, h.records)
	}
	if h.backupDir != "" && len(h.records) > 0 && time.Since(h.lastAutoBackup) >= 15*time.Minute {
		if _, err := saveAutoBackup(h.backupDir, "auto_sync", "master.xlsx", h.records); err == nil {
			h.lastAutoBackup = time.Now()
		}
	}
}

func (h *CollabHub) handleEvents(w http.ResponseWriter, r *http.Request) {
	w.Header().Set("Access-Control-Allow-Origin", "*")
	key := strings.TrimSpace(r.URL.Query().Get("key"))
	h.mu.Lock()
	if !h.isAuthorizedLocked(r, key) {
		h.mu.Unlock()
		http.Error(w, "unauthorized", http.StatusUnauthorized)
		return
	}
	clientID := strings.TrimSpace(r.URL.Query().Get("clientId"))
	if clientID == "" {
		clientID = fmt.Sprintf("c_%d", time.Now().UnixNano())
	}
	nick := strings.TrimSpace(r.URL.Query().Get("nickname"))
	if nick == "" {
		nick = "协作成员"
	}
	flusher, ok := w.(http.Flusher)
	if !ok {
		h.mu.Unlock()
		http.Error(w, "streaming unsupported", http.StatusInternalServerError)
		return
	}
	shareID := ""
	if h.shareIDExtractor != nil {
		shareID = h.shareIDExtractor(r, key)
	}
	cl := &sseClient{id: clientID, nick: nick, shareID: shareID, ch: make(chan string, 32)}
	h.clients[clientID] = cl
	h.presence[clientID] = CollabPresence{ClientID: clientID, Nickname: nick, ActivePhone: "", LastSeenMs: 0}
	helloPayload, _ := json.Marshal(map[string]any{
		"type":        "hello",
		"version":     h.version,
		"updatedAt":   h.updatedAt,
		"updatedBy":   h.updatedBy,
		"records":     h.records,
		"onlineUsers": h.onlineListLocked(),
	})
	h.broadcastLocked("presence", map[string]any{
		"type":        "presence",
		"onlineUsers": h.onlineListLocked(),
	})
	h.mu.Unlock()

	w.Header().Set("Content-Type", "text/event-stream; charset=utf-8")
	w.Header().Set("Cache-Control", "no-cache")
	w.Header().Set("Connection", "keep-alive")
	_, _ = fmt.Fprintf(w, "event: hello\ndata: %s\n\n", string(helloPayload))
	flusher.Flush()

	ticker := time.NewTicker(15 * time.Second)
	defer ticker.Stop()
	defer func() {
		h.mu.Lock()
		if cur, ok := h.clients[clientID]; ok && cur == cl {
			delete(h.clients, clientID)
			delete(h.presence, clientID)
			h.broadcastLocked("presence", map[string]any{
				"type":        "presence",
				"onlineUsers": h.onlineListLocked(),
			})
		}
		h.mu.Unlock()
	}()

	ctx := r.Context()
	for {
		select {
		case <-ctx.Done():
			return
		case msg, open := <-cl.ch:
			if !open {
				return
			}
			_, _ = fmt.Fprint(w, msg)
			flusher.Flush()
		case <-ticker.C:
			_, _ = fmt.Fprint(w, ": ping\n\n")
			flusher.Flush()
		}
	}
}

func (h *CollabHub) wouldCreateCycle(records []MemberRecord, childPhone, newParent string) bool {
	if newParent == "" {
		return false
	}
	if childPhone == newParent {
		return true
	}
	parentOf := make(map[string]string, len(records))
	for _, r := range records {
		parentOf[r.Phone] = r.Parent
	}
	parentOf[childPhone] = newParent
	cur := newParent
	seen := map[string]bool{childPhone: true}
	for cur != "" {
		if seen[cur] {
			return true
		}
		seen[cur] = true
		cur = parentOf[cur]
	}
	return false
}

func (h *CollabHub) hasGlobalCycle(records []MemberRecord) bool {
	parentOf := make(map[string]string, len(records))
	for _, r := range records {
		if r.Phone != "" {
			parentOf[r.Phone] = r.Parent
		}
	}
	// 0 = unvisited, 1 = visiting, 2 = done
	state := make(map[string]int, len(parentOf))
	for phone := range parentOf {
		if state[phone] != 0 {
			continue
		}
		path := make([]string, 0, 8)
		cur := phone
		for cur != "" {
			if st, exists := state[cur]; exists && st == 1 {
				return true
			}
			if st, exists := state[cur]; exists && st == 2 {
				break
			}
			if _, isMember := parentOf[cur]; !isMember {
				break
			}
			state[cur] = 1
			path = append(path, cur)
			cur = parentOf[cur]
		}
		for _, p := range path {
			state[p] = 2
		}
	}
	return false
}

func (h *CollabHub) handleOp(w http.ResponseWriter, r *http.Request) {
	w.Header().Set("Access-Control-Allow-Origin", "*")
	w.Header().Set("Access-Control-Allow-Headers", "Content-Type")
	if r.Method == http.MethodOptions {
		w.WriteHeader(http.StatusNoContent)
		return
	}
	var req struct {
		Key           string         `json:"key"`
		SyncKey       string         `json:"syncKey"`
		Action        string         `json:"action"`
		ClientID      string         `json:"clientId"`
		Nickname      string         `json:"nickname"`
		ActivePhone   string         `json:"activePhone"`
		Phone         string         `json:"phone"`
		ChildStrategy string         `json:"childStrategy"`
		OpLabel       string         `json:"opLabel"`
		Payload       *MemberRecord  `json:"payload"`
		Record        *MemberRecord  `json:"record"`
		Records       []MemberRecord `json:"records"`
		UpsertRecords []MemberRecord `json:"upsertRecords"`
		DeletePhones  []string       `json:"deletePhones"`
	}
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		writeJSON(w, http.StatusBadRequest, map[string]any{"ok": false, "message": "无效请求体"})
		return
	}
	providedKey := strings.TrimSpace(req.Key)
	if providedKey == "" {
		providedKey = strings.TrimSpace(req.SyncKey)
	}

	h.mu.Lock()
	defer h.mu.Unlock()
	if !h.isAuthorizedLocked(r, providedKey) {
		writeJSON(w, http.StatusUnauthorized, map[string]any{"ok": false, "errorCode": "UNAUTHORIZED", "message": "房间口令错误或登录已过期"})
		return
	}

	nick := strings.TrimSpace(req.Nickname)
	if nick == "" {
		nick = "协作成员"
	}
	action := strings.ToLower(strings.TrimSpace(req.Action))
	if req.ClientID != "" {
		h.presence[req.ClientID] = CollabPresence{
			ClientID:    req.ClientID,
			Nickname:    nick,
			ActivePhone: strings.TrimSpace(req.ActivePhone),
			LastSeenMs:  0,
		}
	}

	switch action {
	case "ping", "heartbeat", "presence":
		h.broadcastLocked("presence", map[string]any{
			"type":        "presence",
			"onlineUsers": h.onlineListLocked(),
		})
		writeJSON(w, http.StatusOK, map[string]any{
			"ok":          true,
			"version":     h.version,
			"updatedAt":   h.updatedAt,
			"updatedBy":   h.updatedBy,
			"rowCount":    len(h.records),
			"onlineUsers": h.onlineListLocked(),
		})
		return

	case "pull":
		isRO := h.readOnlyCheck != nil && h.readOnlyCheck(r, providedKey)
		isAdm := h.adminCheck != nil && h.adminCheck(r, providedKey)
		writeJSON(w, http.StatusOK, map[string]any{
			"ok":            true,
			"version":       h.version,
			"updatedAt":     h.updatedAt,
			"updatedBy":     h.updatedBy,
			"records":       h.records,
			"onlineUsers":   h.onlineListLocked(),
			"supportsShare": h.supportsShare,
			"isReadOnly":    isRO,
			"isAdmin":       isAdm,
		})
		return
	}

	if h.readOnlyCheck != nil && h.readOnlyCheck(r, providedKey) {
		writeJSON(w, http.StatusForbidden, map[string]any{
			"ok":        false,
			"errorCode": "READ_ONLY",
			"message":   "当前为仅查看只读链接，禁止修改或保存数据",
		})
		return
	}

	switch action {
	case "addmember":
		recPtr := req.Payload
		if recPtr == nil {
			recPtr = req.Record
		}
		if recPtr == nil {
			writeJSON(w, http.StatusOK, map[string]any{"ok": false, "message": "缺少新增会员数据"})
			return
		}
		normList := normalizeRecords([]MemberRecord{*recPtr})
		if len(normList) == 0 {
			writeJSON(w, http.StatusOK, map[string]any{"ok": false, "message": "手机号无效"})
			return
		}
		rec := normList[0]
		for _, cur := range h.records {
			if cur.Phone == rec.Phone {
				writeJSON(w, http.StatusOK, map[string]any{"ok": false, "errorCode": "DUPLICATE_PHONE", "message": "手机号已存在：" + rec.Phone})
				return
			}
		}
		if h.wouldCreateCycle(h.records, rec.Phone, rec.Parent) {
			writeJSON(w, http.StatusOK, map[string]any{"ok": false, "errorCode": "CYCLE_DETECTED", "message": "检测到环路"})
			return
		}
		h.records = append(h.records, rec)
		h.version++
		h.updatedAt = nowDateTimeStr()
		h.updatedBy = nick
		h.persistLocked()
		h.broadcastLocked("patch", map[string]any{
			"type":          "patch",
			"version":       h.version,
			"operator":      nick,
			"clientId":      req.ClientID,
			"opLabel":       "新增会员 " + rec.Phone,
			"upsertRecords": []MemberRecord{rec},
			"deletePhones":  []string{},
			"affectedPhone": rec.Phone,
		})
		writeJSON(w, http.StatusOK, map[string]any{"ok": true, "version": h.version, "records": h.records})
		return

	case "updatemember":
		recPtr := req.Payload
		if recPtr == nil {
			recPtr = req.Record
		}
		if recPtr == nil {
			writeJSON(w, http.StatusOK, map[string]any{"ok": false, "message": "缺少会员数据"})
			return
		}
		normList := normalizeRecords([]MemberRecord{*recPtr})
		if len(normList) == 0 {
			writeJSON(w, http.StatusOK, map[string]any{"ok": false, "message": "手机号无效"})
			return
		}
		upd := normList[0]
		idx := -1
		for i, cur := range h.records {
			if cur.Phone == upd.Phone {
				idx = i
				break
			}
		}
		if idx < 0 {
			writeJSON(w, http.StatusOK, map[string]any{"ok": false, "errorCode": "NOT_FOUND", "message": "未找到会员：" + upd.Phone})
			return
		}
		if h.wouldCreateCycle(h.records, upd.Phone, upd.Parent) {
			writeJSON(w, http.StatusOK, map[string]any{"ok": false, "errorCode": "CYCLE_DETECTED", "message": "修改上级会导致环路"})
			return
		}
		h.records[idx] = upd
		h.version++
		h.updatedAt = nowDateTimeStr()
		h.updatedBy = nick
		h.persistLocked()
		h.broadcastLocked("patch", map[string]any{
			"type":          "patch",
			"version":       h.version,
			"operator":      nick,
			"clientId":      req.ClientID,
			"opLabel":       "更新会员 " + upd.Phone,
			"upsertRecords": []MemberRecord{upd},
			"deletePhones":  []string{},
			"affectedPhone": upd.Phone,
		})
		writeJSON(w, http.StatusOK, map[string]any{"ok": true, "version": h.version, "records": h.records})
		return

	case "deletemember":
		target := cleanPhoneKey(req.Phone)
		if target == "" {
			writeJSON(w, http.StatusOK, map[string]any{"ok": false, "message": "无效手机号"})
			return
		}
		var targetRec *MemberRecord
		for i := range h.records {
			if h.records[i].Phone == target {
				cp := h.records[i]
				targetRec = &cp
				break
			}
		}
		if targetRec == nil {
			writeJSON(w, http.StatusOK, map[string]any{"ok": false, "errorCode": "NOT_FOUND", "message": "未找到要删除的会员"})
			return
		}
		strat := strings.ToLower(strings.TrimSpace(req.ChildStrategy))
		if strat == "" {
			strat = "reparent"
		}
		delSet := map[string]bool{target: true}
		delList := []string{target}
		var upserted []MemberRecord
		if strat == "cascade" {
			kidsByP := map[string][]string{}
			for _, r := range h.records {
				if r.Parent != "" {
					kidsByP[r.Parent] = append(kidsByP[r.Parent], r.Phone)
				}
			}
			q := []string{target}
			for len(q) > 0 {
				cur := q[0]
				q = q[1:]
				for _, kp := range kidsByP[cur] {
					if !delSet[kp] {
						delSet[kp] = true
						delList = append(delList, kp)
						q = append(q, kp)
					}
				}
			}
		}
		next := make([]MemberRecord, 0, len(h.records))
		for _, r := range h.records {
			if delSet[r.Phone] {
				continue
			}
			if strat == "reparent" && r.Parent == target {
				r.Parent = targetRec.Parent
				if r.Parent == r.Phone {
					r.Parent = ""
				}
				upserted = append(upserted, r)
			}
			next = append(next, r)
		}
		h.records = next
		h.version++
		h.updatedAt = nowDateTimeStr()
		h.updatedBy = nick
		h.persistLocked()
		h.broadcastLocked("patch", map[string]any{
			"type":          "patch",
			"version":       h.version,
			"operator":      nick,
			"clientId":      req.ClientID,
			"opLabel":       fmt.Sprintf("删除 %s（共 %d 人）", target, len(delList)),
			"upsertRecords": upserted,
			"deletePhones":  delList,
			"affectedPhone": target,
		})
		writeJSON(w, http.StatusOK, map[string]any{"ok": true, "version": h.version, "deletedPhones": delList, "records": h.records})
		return

	case "restorepatch":
		// Branch/record-scoped multi-user safe Undo/Redo: NEVER overwrites unrelated teammate edits!
		delSet := make(map[string]bool, len(req.DeletePhones))
		for _, p := range req.DeletePhones {
			if cp := cleanPhoneKey(p); cp != "" {
				delSet[cp] = true
			}
		}
		upserts := normalizeRecords(req.UpsertRecords)
		upMap := make(map[string]MemberRecord, len(upserts))
		for _, u := range upserts {
			delete(delSet, u.Phone)
			upMap[u.Phone] = u
		}
		next := make([]MemberRecord, 0, len(h.records)+len(upserts))
		seen := make(map[string]bool, len(h.records))
		for _, cur := range h.records {
			if delSet[cur.Phone] {
				continue
			}
			if u, ok := upMap[cur.Phone]; ok {
				next = append(next, u)
				seen[cur.Phone] = true
			} else {
				next = append(next, cur)
				seen[cur.Phone] = true
			}
		}
		for _, u := range upserts {
			if !seen[u.Phone] {
				next = append(next, u)
				seen[u.Phone] = true
			}
		}
		if h.hasGlobalCycle(next) {
			writeJSON(w, http.StatusOK, map[string]any{"ok": false, "errorCode": "CYCLE_DETECTED", "message": "批量移动或撤销操作会导致上下级环路，已拦截"})
			return
		}
		h.records = next
		h.version++
		h.updatedAt = nowDateTimeStr()
		h.updatedBy = nick
		h.persistLocked()
		delOut := make([]string, 0, len(delSet))
		for p := range delSet {
			delOut = append(delOut, p)
		}
		h.broadcastLocked("patch", map[string]any{
			"type":          "patch",
			"version":       h.version,
			"operator":      nick,
			"clientId":      req.ClientID,
			"opLabel":       req.OpLabel,
			"upsertRecords": upserts,
			"deletePhones":  delOut,
		})
		writeJSON(w, http.StatusOK, map[string]any{"ok": true, "version": h.version, "records": h.records})
		return

	case "replaceall", "push":
		h.records = normalizeRecords(req.Records)
		h.version++
		h.updatedAt = nowDateTimeStr()
		h.updatedBy = nick
		h.persistLocked()
		h.broadcastLocked("full", map[string]any{
			"type":     "full",
			"version":  h.version,
			"operator": nick,
			"clientId": req.ClientID,
			"opLabel":  "全量同步表格",
			"records":  h.records,
		})
		writeJSON(w, http.StatusOK, map[string]any{"ok": true, "version": h.version, "records": h.records})
		return

	default:
		writeJSON(w, http.StatusOK, map[string]any{"ok": false, "message": "不支持的协作动作：" + action})
	}
}
