package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"strings"
	"time"
)

type GSheetSyncRequest struct {
	Action        string         `json:"action"` // "ping" | "heartbeat" | "pull" | "push" | "addMember" | "updateMember" | "deleteMember" | "restorePatch" | "batchProfile" | "mergeBackend"
	Mode          string         `json:"mode,omitempty"`
	Url           string         `json:"url,omitempty"`
	SyncKey       string         `json:"syncKey,omitempty"`
	ClientID      string         `json:"clientId,omitempty"`
	Nickname      string         `json:"nickname,omitempty"`
	ActivePhone   string         `json:"activePhone,omitempty"`
	Leaving       bool           `json:"leaving,omitempty"`
	Phone         string         `json:"phone,omitempty"`
	ChildStrategy string         `json:"childStrategy,omitempty"`
	OpLabel       string         `json:"opLabel,omitempty"`
	Payload       any            `json:"payload,omitempty"`
	Records       []MemberRecord `json:"records,omitempty"`
	UpsertRecords []MemberRecord `json:"upsertRecords,omitempty"`
	DeletePhones  []string       `json:"deletePhones,omitempty"`
	Rows          any            `json:"rows,omitempty"`
	Options       any            `json:"options,omitempty"`
}

func SyncWithGoogleSheets(cfg AppConfig, req GSheetSyncRequest) map[string]any {
	targetURL := strings.TrimSpace(req.Url)
	if targetURL == "" {
		targetURL = strings.TrimSpace(cfg.GsheetUrl)
	}
	if targetURL == "" {
		targetURL = strings.TrimSpace(cfg.CollabUrl)
	}
	if targetURL == "" || (!strings.HasPrefix(targetURL, "https://") && !strings.HasPrefix(targetURL, "http://")) {
		return map[string]any{"ok": false, "message": "请先配置有效的 Google Apps Script Web App 网址"}
	}
	syncKey := strings.TrimSpace(req.SyncKey)
	if syncKey == "" {
		syncKey = strings.TrimSpace(cfg.GsheetSyncKey)
	}
	if syncKey == "" {
		syncKey = strings.TrimSpace(cfg.CollabKey)
	}

	payload := map[string]any{
		"action":   req.Action,
		"syncKey":  syncKey,
		"clientId": req.ClientID,
		"nickname": req.Nickname,
	}
	if req.Mode != "" {
		payload["mode"] = req.Mode
	}
	if req.ActivePhone != "" {
		payload["activePhone"] = req.ActivePhone
	}
	if req.Leaving {
		payload["leaving"] = true
	}
	if req.Phone != "" {
		payload["phone"] = req.Phone
	}
	if req.ChildStrategy != "" {
		payload["childStrategy"] = req.ChildStrategy
	}
	if req.OpLabel != "" {
		payload["opLabel"] = req.OpLabel
	}
	if req.Payload != nil {
		payload["payload"] = req.Payload
	}
	if len(req.Records) > 0 || req.Action == "push" {
		payload["records"] = normalizeRecords(req.Records)
	}
	if len(req.UpsertRecords) > 0 {
		payload["upsertRecords"] = normalizeRecords(req.UpsertRecords)
	}
	if len(req.DeletePhones) > 0 {
		payload["deletePhones"] = req.DeletePhones
	}
	if req.Rows != nil {
		payload["rows"] = req.Rows
	}
	if req.Options != nil {
		payload["options"] = req.Options
	}

	bodyBytes, err := json.Marshal(payload)
	if err != nil {
		return map[string]any{"ok": false, "message": fmt.Sprintf("序列化请求失败：%v", err)}
	}

	client := &http.Client{Timeout: 45 * time.Second}
	httpReq, err := http.NewRequest("POST", targetURL, bytes.NewReader(bodyBytes))
	if err != nil {
		return map[string]any{"ok": false, "message": fmt.Sprintf("构建请求失败：%v", err)}
	}
	httpReq.Header.Set("Content-Type", "application/json")
	httpReq.Header.Set("User-Agent", "MemberHierarchyTreeDesktop/"+AppVersion)

	resp, err := client.Do(httpReq)
	if err != nil {
		return map[string]any{"ok": false, "message": fmt.Sprintf("连接 Google Sheets 失败：%v", err)}
	}
	defer resp.Body.Close()

	respBytes, err := io.ReadAll(resp.Body)
	if err != nil {
		return map[string]any{"ok": false, "message": fmt.Sprintf("读取云端响应失败：%v", err)}
	}
	var out map[string]any
	if err := json.Unmarshal(respBytes, &out); err != nil {
		snippet := string(respBytes)
		if len(snippet) > 160 {
			snippet = snippet[:160]
		}
		return map[string]any{
			"ok":      false,
			"message": fmt.Sprintf("云端返回非 JSON（HTTP %d，请确认 Apps Script 已重新部署网页应用）：%s", resp.StatusCode, snippet),
		}
	}
	return out
}
