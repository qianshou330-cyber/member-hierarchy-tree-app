package main

import (
	"bytes"
	"context"
	_ "embed"
	"encoding/base64"
	"encoding/json"
	"flag"
	"fmt"
	"io"
	"net"
	"net/http"
	"net/url"
	"os"
	"os/signal"
	"path/filepath"
	"strings"
	"sync"
	"syscall"
	"time"
)

//go:embed assets/desktop_app.html
var embeddedDesktopHTML []byte

type DesktopServer struct {
	mu                   sync.Mutex
	cfgDir               string
	githubApiBase        string
	geoApiEndpoint       string
	testOutDir           string
	testOpenFile         string
	testSimSelfUpdate    bool
	records              []MemberRecord
	docFilePath          string
	docFileName          string
	isDirty              bool
	recoveredAfterUpdate bool
	hasPendingRecovery   bool
	progress             *UpdateProgressTracker
	hub                  *CollabHub
}

func newDesktopServer(cfgDir, githubApiBase, testOutDir, testOpenFile string, testSimSelfUpdate bool) *DesktopServer {
	return &DesktopServer{
		cfgDir:            cfgDir,
		githubApiBase:     githubApiBase,
		geoApiEndpoint:    defaultGeoBatchEndpoint,
		testOutDir:        testOutDir,
		testOpenFile:      testOpenFile,
		testSimSelfUpdate: testSimSelfUpdate,
		docFileName:       "",
		progress:          &UpdateProgressTracker{},
		hub:               newCollabHub(),
	}
}

func (s *DesktopServer) loadInitialDocument(argPath string) {
	// Priority 1: CLI dragged/double-clicked file
	loadedInitial := false
	if strings.TrimSpace(argPath) != "" {
		if st, err := os.Stat(argPath); err == nil && !st.IsDir() {
			if recs, err := ReadDocumentFile(argPath); err == nil {
				s.records = recs
				s.docFilePath = argPath
				s.docFileName = filepath.Base(argPath)
				s.isDirty = false
				loadedInitial = true
				ensureInitialBaseline(s.cfgDir, recs, "")
				cfg := loadAppConfig(s.cfgDir)
				cfg.LastDocPath = argPath
				_ = saveAppConfig(s.cfgDir, cfg)
			}
		}
	}

	// Priority 2: Durable post-update pending recovery (works on BOTH auto-restart AND manual double-click!)
	// Never deletes pending_recovery.json until user saves/opens/dismisses unless clean AND backing disk file is intact.
	if !loadedInitial {
		if rec, err := peekPendingRecovery(s.cfgDir); err == nil && rec != nil && len(rec.Records) > 0 {
			s.records = rec.Records
			s.isDirty = rec.IsDirty
			s.docFilePath = rec.DocFilePath
			s.docFileName = rec.DocFileName
			if s.docFileName == "" && s.docFilePath != "" {
				s.docFileName = filepath.Base(s.docFilePath)
			}
			s.recoveredAfterUpdate = true
			s.hasPendingRecovery = true
			loadedInitial = true
			if !rec.IsDirty && strings.TrimSpace(rec.DocFilePath) != "" {
				if st, statErr := os.Stat(rec.DocFilePath); statErr == nil && !st.IsDir() {
					clearPendingRecovery(s.cfgDir)
					s.hasPendingRecovery = false
				}
			}
		}
	}

	// Priority 3: Automatically reopen last opened/saved local document (still strictly manual Ctrl+S save!)
	if !loadedInitial {
		cfg := loadAppConfig(s.cfgDir)
		if strings.TrimSpace(cfg.LastDocPath) != "" {
			if st, err := os.Stat(cfg.LastDocPath); err == nil && !st.IsDir() {
				if recs, err := ReadDocumentFile(cfg.LastDocPath); err == nil {
					s.records = recs
					s.docFilePath = cfg.LastDocPath
					s.docFileName = filepath.Base(cfg.LastDocPath)
					s.isDirty = false
					ensureInitialBaseline(s.cfgDir, recs, "")
				}
			}
		}
	}
}

func writeJSON(w http.ResponseWriter, status int, v any) {
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	w.Header().Set("Cache-Control", "no-store")
	w.WriteHeader(status)
	_ = json.NewEncoder(w).Encode(v)
}

func (s *DesktopServer) routes() http.Handler {
	mux := http.NewServeMux()

	mux.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path != "/" {
			http.NotFound(w, r)
			return
		}
		w.Header().Set("Content-Type", "text/html; charset=utf-8")
		w.Header().Set("Cache-Control", "no-store")
		_, _ = w.Write(embeddedDesktopHTML)
	})

	mux.HandleFunc("/api/state", func(w http.ResponseWriter, r *http.Request) {
		cfg := loadAppConfig(s.cfgDir)
		s.mu.Lock()
		defer s.mu.Unlock()
		writeJSON(w, http.StatusOK, map[string]any{
			"ok":                   true,
			"appVersion":           AppVersion,
			"records":              s.records,
			"filePath":             s.docFilePath,
			"fileName":             s.docFileName,
			"isDirty":              s.isDirty,
			"recoveredAfterUpdate": s.recoveredAfterUpdate,
			"hasPendingRecovery":   s.hasPendingRecovery,
			"collabConfig": map[string]any{
				"mode":                cfg.CollabMode,
				"url":                 cfg.CollabUrl,
				"key":                 cfg.CollabKey,
				"hasKey":              cfg.CollabKey != "",
				"nickname":            cfg.CollabNickname,
				"autoConnectDisabled": cfg.CollabAutoConnectDisabled,
				"autoConnect":         cfg.CollabMode == "lan" && strings.TrimSpace(cfg.CollabUrl) != "" && strings.TrimSpace(cfg.CollabKey) != "" && !cfg.CollabAutoConnectDisabled,
			},
			"hostStatus": s.hub.Status(),
		})
		s.recoveredAfterUpdate = false
	})

	mux.HandleFunc("/api/init-baseline", func(w http.ResponseWriter, r *http.Request) {
		var req struct {
			Records []MemberRecord `json:"records"`
			Sha     string         `json:"sha"`
		}
		_ = json.NewDecoder(r.Body).Decode(&req)
		created := ensureInitialBaseline(s.cfgDir, req.Records, req.Sha)
		writeJSON(w, http.StatusOK, map[string]any{"ok": true, "created": created})
	})

	mux.HandleFunc("/api/dirty", func(w http.ResponseWriter, r *http.Request) {
		var req struct {
			Dirty    bool   `json:"dirty"`
			FileName string `json:"fileName"`
		}
		_ = json.NewDecoder(r.Body).Decode(&req)
		s.mu.Lock()
		s.isDirty = req.Dirty
		if req.FileName != "" {
			s.docFileName = req.FileName
		}
		s.mu.Unlock()
		writeJSON(w, http.StatusOK, map[string]any{"ok": true})
	})

	mux.HandleFunc("/api/open-file", func(w http.ResponseWriter, r *http.Request) {
		var req struct {
			FilePath     string `json:"filePath"`
			ForceReplace bool   `json:"forceReplace"`
			HasExisting  bool   `json:"hasExisting"`
		}
		_ = json.NewDecoder(r.Body).Decode(&req)
		chosen := strings.TrimSpace(req.FilePath)
		if chosen == "" {
			var canceled bool
			var err error
			chosen, canceled, err = showOpenDocumentDialog(s.testOpenFile)
			if err != nil {
				writeJSON(w, http.StatusOK, map[string]any{"ok": false, "message": err.Error()})
				return
			}
			if canceled || chosen == "" {
				writeJSON(w, http.StatusOK, map[string]any{"ok": true, "canceled": true})
				return
			}
		}
		s.mu.Lock()
		existingCount := len(s.records)
		s.mu.Unlock()
		if !req.ForceReplace && (existingCount > 0 || req.HasExisting) {
			ext := strings.ToLower(filepath.Ext(chosen))
			if rawBytes, rerr := os.ReadFile(chosen); rerr == nil {
				isBackend := ext == ".csv" || ext == ".tsv"
				if ext == ".xlsx" || ext == ".xlsm" {
					isBackend, _, _ = InspectXlsxKind(rawBytes)
				}
				if isBackend {
					writeJSON(w, http.StatusOK, map[string]any{
						"ok":                      true,
						"interceptAsBackendMerge": true,
						"filePath":                chosen,
						"fileName":                filepath.Base(chosen),
						"fileBase64":              base64.StdEncoding.EncodeToString(rawBytes),
					})
					return
				}
			}
		}
		recs, err := ReadDocumentFile(chosen)
		if err != nil {
			writeJSON(w, http.StatusOK, map[string]any{"ok": false, "message": err.Error()})
			return
		}
		ensureInitialBaseline(s.cfgDir, recs, "")
		cfg := loadAppConfig(s.cfgDir)
		cfg.LastDocPath = chosen
		_ = saveAppConfig(s.cfgDir, cfg)
		clearPendingRecovery(s.cfgDir)

		s.mu.Lock()
		s.records = recs
		s.docFilePath = chosen
		s.docFileName = filepath.Base(chosen)
		s.isDirty = false
		s.hasPendingRecovery = false
		s.mu.Unlock()
		writeJSON(w, http.StatusOK, map[string]any{
			"ok":       true,
			"filePath": chosen,
			"fileName": filepath.Base(chosen),
			"records":  recs,
		})
	})

	mux.HandleFunc("/api/open-dropped-file", func(w http.ResponseWriter, r *http.Request) {
		var req struct {
			FileName   string `json:"fileName"`
			DataBase64 string `json:"dataBase64"`
		}
		if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
			writeJSON(w, http.StatusBadRequest, map[string]any{"ok": false, "message": "无效请求体"})
			return
		}
		raw, err := base64.StdEncoding.DecodeString(req.DataBase64)
		if err != nil {
			writeJSON(w, http.StatusOK, map[string]any{"ok": false, "message": "文件解码失败"})
			return
		}
		recs, err := ReadDocumentBytes(req.FileName, raw)
		if err != nil {
			writeJSON(w, http.StatusOK, map[string]any{"ok": false, "message": err.Error()})
			return
		}
		ensureInitialBaseline(s.cfgDir, recs, "")
		s.mu.Lock()
		s.records = recs
		s.docFilePath = ""
		s.docFileName = filepath.Base(req.FileName)
		s.isDirty = false
		s.mu.Unlock()
		writeJSON(w, http.StatusOK, map[string]any{
			"ok":       true,
			"filePath": "",
			"fileName": filepath.Base(req.FileName),
			"records":  recs,
		})
	})

	mux.HandleFunc("/api/save-file", func(w http.ResponseWriter, r *http.Request) {
		var req struct {
			FilePath string         `json:"filePath"`
			Records  []MemberRecord `json:"records"`
		}
		if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
			writeJSON(w, http.StatusBadRequest, map[string]any{"ok": false, "message": "无效请求体"})
			return
		}
		target := strings.TrimSpace(req.FilePath)
		if target == "" {
			s.mu.Lock()
			target = s.docFilePath
			s.mu.Unlock()
		}
		if target == "" {
			writeJSON(w, http.StatusOK, map[string]any{"ok": false, "message": "请使用另存为选择目标文件路径"})
			return
		}
		if err := WriteDocumentFile(target, req.Records); err != nil {
			writeJSON(w, http.StatusOK, map[string]any{"ok": false, "message": err.Error()})
			return
		}
		cfg := loadAppConfig(s.cfgDir)
		cfg.LastDocPath = target
		_ = saveAppConfig(s.cfgDir, cfg)
		clearPendingRecovery(s.cfgDir)

		s.mu.Lock()
		s.records = normalizeRecords(req.Records)
		s.docFilePath = target
		s.docFileName = filepath.Base(target)
		s.isDirty = false
		s.hasPendingRecovery = false
		s.mu.Unlock()
		writeJSON(w, http.StatusOK, map[string]any{
			"ok":       true,
			"filePath": target,
			"fileName": filepath.Base(target),
		})
	})

	mux.HandleFunc("/api/save-as", func(w http.ResponseWriter, r *http.Request) {
		var req struct {
			SuggestedName string         `json:"suggestedName"`
			Records       []MemberRecord `json:"records"`
		}
		if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
			writeJSON(w, http.StatusBadRequest, map[string]any{"ok": false, "message": "无效请求体"})
			return
		}
		chosen, canceled, err := showSaveDocumentDialog(req.SuggestedName, s.testOutDir)
		if err != nil {
			writeJSON(w, http.StatusOK, map[string]any{"ok": false, "message": err.Error()})
			return
		}
		if canceled || chosen == "" {
			writeJSON(w, http.StatusOK, map[string]any{"ok": true, "canceled": true})
			return
		}
		if err := WriteDocumentFile(chosen, req.Records); err != nil {
			writeJSON(w, http.StatusOK, map[string]any{"ok": false, "message": err.Error()})
			return
		}
		cfg := loadAppConfig(s.cfgDir)
		cfg.LastDocPath = chosen
		_ = saveAppConfig(s.cfgDir, cfg)
		clearPendingRecovery(s.cfgDir)

		s.mu.Lock()
		s.records = normalizeRecords(req.Records)
		s.docFilePath = chosen
		s.docFileName = filepath.Base(chosen)
		s.isDirty = false
		s.hasPendingRecovery = false
		s.mu.Unlock()
		writeJSON(w, http.StatusOK, map[string]any{
			"ok":       true,
			"filePath": chosen,
			"fileName": filepath.Base(chosen),
		})
	})

	mux.HandleFunc("/api/recovery/dismiss", func(w http.ResponseWriter, r *http.Request) {
		clearPendingRecovery(s.cfgDir)
		s.mu.Lock()
		s.hasPendingRecovery = false
		s.mu.Unlock()
		writeJSON(w, http.StatusOK, map[string]any{"ok": true})
	})

	mux.HandleFunc("/api/save-png", func(w http.ResponseWriter, r *http.Request) {
		var req struct {
			Filename   string `json:"filename"`
			DataBase64 string `json:"dataBase64"`
		}
		if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
			writeJSON(w, http.StatusBadRequest, map[string]any{"ok": false, "message": "无效请求体"})
			return
		}
		pngBytes, err := base64.StdEncoding.DecodeString(req.DataBase64)
		if err != nil || len(pngBytes) < 16 {
			writeJSON(w, http.StatusOK, map[string]any{"ok": false, "message": "PNG 图像数据解码失败"})
			return
		}
		chosen, canceled, err := showSavePngDialog(req.Filename, s.testOutDir)
		if err != nil {
			writeJSON(w, http.StatusOK, map[string]any{"ok": false, "message": err.Error()})
			return
		}
		if canceled || chosen == "" {
			writeJSON(w, http.StatusOK, map[string]any{"ok": true, "canceled": true})
			return
		}
		if err := atomicWriteFile(chosen, pngBytes, 0o644); err != nil {
			writeJSON(w, http.StatusOK, map[string]any{"ok": false, "message": err.Error()})
			return
		}
		writeJSON(w, http.StatusOK, map[string]any{"ok": true, "path": chosen, "bytes": len(pngBytes)})
	})

	mux.HandleFunc("/api/open-folder", func(w http.ResponseWriter, r *http.Request) {
		var req struct {
			Path string `json:"path"`
		}
		_ = json.NewDecoder(r.Body).Decode(&req)
		_ = revealInFileManager(req.Path)
		writeJSON(w, http.StatusOK, map[string]any{"ok": true})
	})

	// Local automatic backups (list & 1-click restore)
	mux.HandleFunc("/api/backups/list", func(w http.ResponseWriter, r *http.Request) {
		writeJSON(w, http.StatusOK, map[string]any{
			"ok":      true,
			"backups": listBackups(s.cfgDir),
		})
	})

	mux.HandleFunc("/api/backups/restore", func(w http.ResponseWriter, r *http.Request) {
		var req struct {
			Name string `json:"name"`
		}
		if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
			writeJSON(w, http.StatusBadRequest, map[string]any{"ok": false, "message": "无效请求"})
			return
		}
		snap, err := loadBackupByName(s.cfgDir, req.Name)
		if err != nil {
			writeJSON(w, http.StatusOK, map[string]any{"ok": false, "message": err.Error()})
			return
		}
		writeJSON(w, http.StatusOK, map[string]any{
			"ok":      true,
			"savedAt": snap.SavedAt,
			"reason":  snap.Reason,
			"docName": snap.DocName,
			"records": snap.Records,
		})
	})

	// GitHub dual-repo config, check, test-connection, streaming progress self-update & 3-way merge
	mux.HandleFunc("/api/github/config", func(w http.ResponseWriter, r *http.Request) {
		if r.Method == http.MethodGet {
			cfg := loadAppConfig(s.cfgDir)
			writeJSON(w, http.StatusOK, map[string]any{
				"ok":         true,
				"appVersion": AppVersion,
				"config": map[string]any{
					"appUpdateRepo":  cfg.AppUpdateRepo,
					"dataRepo":       cfg.DataRepo,
					"githubRepo":     cfg.DataRepo,
					"githubDataPath": cfg.GithubDataPath,
					"hasToken":       cfg.GithubToken != "",
					"gsheetUrl":      cfg.GsheetUrl,
					"hasGsheetKey":   cfg.GsheetSyncKey != "",
					"lastDataSha":    cfg.LastDataSha,
					"lastDocPath":    cfg.LastDocPath,
				},
			})
			return
		}
		var req struct {
			AppUpdateRepo  string  `json:"appUpdateRepo"`
			DataRepo       string  `json:"dataRepo"`
			GithubRepo     string  `json:"githubRepo"`
			GithubDataPath string  `json:"githubDataPath"`
			GithubToken    *string `json:"githubToken"`
			GsheetUrl      string  `json:"gsheetUrl"`
			GsheetSyncKey  *string `json:"gsheetSyncKey"`
		}
		if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
			writeJSON(w, http.StatusBadRequest, map[string]any{"ok": false, "message": "无效配置格式"})
			return
		}
		cfg := loadAppConfig(s.cfgDir)
		if strings.TrimSpace(req.AppUpdateRepo) != "" {
			cfg.AppUpdateRepo = strings.TrimSpace(req.AppUpdateRepo)
		}
		dr := strings.TrimSpace(req.DataRepo)
		if dr == "" {
			dr = strings.TrimSpace(req.GithubRepo)
		}
		if dr != "" {
			cfg.DataRepo = dr
		}
		if strings.TrimSpace(req.GithubDataPath) != "" {
			cfg.GithubDataPath = strings.TrimSpace(req.GithubDataPath)
		}
		if req.GithubToken != nil {
			cfg.GithubToken = strings.TrimSpace(*req.GithubToken)
		}
		if req.GsheetUrl != "" || req.GsheetSyncKey != nil {
			cfg.GsheetUrl = strings.TrimSpace(req.GsheetUrl)
		}
		if req.GsheetSyncKey != nil {
			cfg.GsheetSyncKey = strings.TrimSpace(*req.GsheetSyncKey)
		}
		if err := saveAppConfig(s.cfgDir, cfg); err != nil {
			writeJSON(w, http.StatusOK, map[string]any{"ok": false, "message": err.Error()})
			return
		}
		writeJSON(w, http.StatusOK, map[string]any{"ok": true})
	})

	mux.HandleFunc("/api/github/check", func(w http.ResponseWriter, r *http.Request) {
		cfg := loadAppConfig(s.cfgDir)
		res := CheckGithubUpdates(cfg, s.githubApiBase)
		writeJSON(w, http.StatusOK, res)
	})

	mux.HandleFunc("/api/github/test-connection", func(w http.ResponseWriter, r *http.Request) {
		cfg := loadAppConfig(s.cfgDir)
		res := CheckGithubUpdates(cfg, s.githubApiBase)
		writeJSON(w, http.StatusOK, res)
	})

	mux.HandleFunc("/api/github/update-progress", func(w http.ResponseWriter, r *http.Request) {
		writeJSON(w, http.StatusOK, s.progress.Get())
	})

	mux.HandleFunc("/api/github/self-update", func(w http.ResponseWriter, r *http.Request) {
		var req SelfUpdateRequest
		if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
			writeJSON(w, http.StatusBadRequest, map[string]any{"ok": false, "message": "无效更新请求"})
			return
		}
		s.mu.Lock()
		if len(req.UnsavedRecords) == 0 && len(s.records) > 0 {
			req.UnsavedRecords = append([]MemberRecord(nil), s.records...)
			if strings.TrimSpace(req.DocFilePath) == "" {
				req.DocFilePath = s.docFilePath
			}
			if strings.TrimSpace(req.DocFileName) == "" {
				req.DocFileName = s.docFileName
			}
			req.IsDocDirty = req.IsDocDirty || s.isDirty
		}
		s.mu.Unlock()
		cfg := loadAppConfig(s.cfgDir)
		if err := PerformSelfUpdateWithProgress(req, cfg, s.cfgDir, s.testSimSelfUpdate, s.progress); err != nil {
			writeJSON(w, http.StatusOK, map[string]any{"ok": false, "message": err.Error()})
			return
		}
		writeJSON(w, http.StatusOK, map[string]any{"ok": true})
		if !s.testSimSelfUpdate {
			go func() {
				time.Sleep(500 * time.Millisecond)
				os.Exit(0)
			}()
		}
	})

	mux.HandleFunc("/api/github/pull-data", func(w http.ResponseWriter, r *http.Request) {
		var req struct {
			LocalRecords []MemberRecord `json:"localRecords"`
		}
		if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
			writeJSON(w, http.StatusBadRequest, map[string]any{"ok": false, "message": "无效请求体"})
			return
		}
		cfg := loadAppConfig(s.cfgDir)
		res := PullAndThreeWayMerge(req.LocalRecords, cfg, s.cfgDir, s.githubApiBase)
		writeJSON(w, http.StatusOK, res)
	})

	mux.HandleFunc("/api/github/apply-merge", func(w http.ResponseWriter, r *http.Request) {
		var req struct {
			RemoteSha     string         `json:"remoteSha"`
			RemoteRecords []MemberRecord `json:"remoteRecords"`
			BeforeRecords []MemberRecord `json:"beforeRecords"`
			DocName       string         `json:"docName"`
		}
		if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
			writeJSON(w, http.StatusBadRequest, map[string]any{"ok": false, "message": "无效请求体"})
			return
		}
		if len(req.BeforeRecords) > 0 {
			_, _ = saveAutoBackup(s.cfgDir, "pre_merge", req.DocName, req.BeforeRecords)
		}
		cfg := loadAppConfig(s.cfgDir)
		if req.RemoteSha != "" {
			cfg.LastDataSha = req.RemoteSha
			_ = saveAppConfig(s.cfgDir, cfg)
		}
		if len(req.RemoteRecords) > 0 {
			_ = saveBaseSnapshot(s.cfgDir, BaseSnapshot{
				SHA:     req.RemoteSha,
				SavedAt: nowDateTimeStr(),
				Records: req.RemoteRecords,
			})
		}
		writeJSON(w, http.StatusOK, map[string]any{"ok": true})
	})

	// Google Sheets real-time collab & backup sync
	mux.HandleFunc("/api/gsheet/sync", func(w http.ResponseWriter, r *http.Request) {
		var req GSheetSyncRequest
		if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
			writeJSON(w, http.StatusBadRequest, map[string]any{"ok": false, "message": "无效同步请求"})
			return
		}
		cfg := loadAppConfig(s.cfgDir)
		res := SyncWithGoogleSheets(cfg, req)
		writeJSON(w, http.StatusOK, res)
	})

	// Multi-user Real-Time Collaboration Room endpoints (Cloud Server + Built-in LAN SSE Hub + Google Sheets)
	mux.HandleFunc("/api/collab/config", func(w http.ResponseWriter, r *http.Request) {
		if r.Method == http.MethodGet {
			cfg := loadAppConfig(s.cfgDir)
			writeJSON(w, http.StatusOK, map[string]any{
				"ok": true,
				"config": map[string]any{
					"mode":                cfg.CollabMode,
					"url":                 cfg.CollabUrl,
					"key":                 cfg.CollabKey,
					"nickname":            cfg.CollabNickname,
					"autoConnectDisabled": cfg.CollabAutoConnectDisabled,
					"autoConnect":         cfg.CollabMode == "lan" && strings.TrimSpace(cfg.CollabUrl) != "" && strings.TrimSpace(cfg.CollabKey) != "" && !cfg.CollabAutoConnectDisabled,
				},
				"hostStatus": s.hub.Status(),
			})
			return
		}
		var req struct {
			Mode                string `json:"mode"`
			Url                 string `json:"url"`
			Key                 string `json:"key"`
			Nickname            string `json:"nickname"`
			AutoConnectDisabled *bool  `json:"autoConnectDisabled"`
		}
		if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
			writeJSON(w, http.StatusBadRequest, map[string]any{"ok": false, "message": "无效协作配置"})
			return
		}
		cfg := loadAppConfig(s.cfgDir)
		if req.AutoConnectDisabled != nil {
			cfg.CollabAutoConnectDisabled = *req.AutoConnectDisabled
		}
		if req.AutoConnectDisabled == nil || !*req.AutoConnectDisabled {
			if strings.TrimSpace(req.Mode) != "" {
				cfg.CollabMode = strings.TrimSpace(req.Mode)
			}
			if strings.TrimSpace(req.Url) != "" {
				cfg.CollabUrl = strings.TrimRight(strings.TrimSpace(req.Url), "/")
			}
			if strings.TrimSpace(req.Key) != "" {
				cfg.CollabKey = strings.TrimSpace(req.Key)
			}
			if strings.TrimSpace(req.Nickname) != "" {
				cfg.CollabNickname = strings.TrimSpace(req.Nickname)
			}
			if req.AutoConnectDisabled == nil && cfg.CollabMode != "" {
				cfg.CollabAutoConnectDisabled = false
			}
		} else if strings.TrimSpace(req.Nickname) != "" {
			cfg.CollabNickname = strings.TrimSpace(req.Nickname)
		}
		if cfg.CollabMode == "gsheet" && cfg.CollabUrl != "" {
			cfg.GsheetUrl = cfg.CollabUrl
			if cfg.CollabKey != "" {
				cfg.GsheetSyncKey = cfg.CollabKey
			}
		}
		_ = saveAppConfig(s.cfgDir, cfg)
		writeJSON(w, http.StatusOK, map[string]any{"ok": true})
	})

	// Proxy cloud share-link management & redemption from Desktop EXE frontend without CORS restrictions
	mux.HandleFunc("/api/collab/proxy-share", func(w http.ResponseWriter, r *http.Request) {
		var req struct {
			ServerUrl string         `json:"serverUrl"`
			Endpoint  string         `json:"endpoint"` // "info" | "reset" | "toggle" | "redeem"
			Body      map[string]any `json:"body"`
		}
		if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
			writeJSON(w, http.StatusBadRequest, map[string]any{"ok": false, "message": "无效分享请求"})
			return
		}
		target := strings.TrimRight(strings.TrimSpace(req.ServerUrl), "/")
		if target == "" {
			writeJSON(w, http.StatusOK, map[string]any{"ok": false, "message": "缺少云服务器地址"})
			return
		}
		ep := strings.ToLower(strings.TrimSpace(req.Endpoint))
		if ep != "info" && ep != "reset" && ep != "toggle" && ep != "redeem" {
			writeJSON(w, http.StatusBadRequest, map[string]any{"ok": false, "message": "不支持的分享接口：" + ep})
			return
		}
		if req.Body == nil {
			req.Body = map[string]any{}
		}
		b, _ := json.Marshal(req.Body)
		client := &http.Client{Timeout: 15 * time.Second}
		resp, err := client.Post(target+"/api/share/"+ep, "application/json", bytes.NewReader(b))
		if err != nil {
			writeJSON(w, http.StatusOK, map[string]any{"ok": false, "message": "连接云服务器失败：" + err.Error()})
			return
		}
		defer resp.Body.Close()
		raw, _ := io.ReadAll(resp.Body)
		w.Header().Set("Content-Type", "application/json; charset=utf-8")
		w.WriteHeader(resp.StatusCode)
		_, _ = w.Write(raw)
	})

	// Silently cache latest cloud-synced snapshot to local_workspace.xlsx for seamless offline resilience
	mux.HandleFunc("/api/doc/mirror-cloud", func(w http.ResponseWriter, r *http.Request) {
		var req struct {
			Records []MemberRecord `json:"records"`
		}
		if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
			writeJSON(w, http.StatusBadRequest, map[string]any{"ok": false, "message": "无效请求"})
			return
		}
		norm := normalizeRecords(req.Records)
		if len(norm) == 0 {
			writeJSON(w, http.StatusOK, map[string]any{"ok": true, "skipped": true})
			return
		}
		cachePath := filepath.Join(s.cfgDir, "local_workspace.xlsx")
		if err := WriteDocumentFile(cachePath, norm); err != nil {
			writeJSON(w, http.StatusOK, map[string]any{"ok": false, "message": err.Error()})
			return
		}
		s.mu.Lock()
		s.records = norm
		if s.docFilePath == "" {
			s.docFilePath = cachePath
			s.docFileName = "local_workspace.xlsx"
		}
		s.mu.Unlock()
		writeJSON(w, http.StatusOK, map[string]any{"ok": true, "rowCount": len(norm)})
	})

	mux.HandleFunc("/api/collab/host-start", func(w http.ResponseWriter, r *http.Request) {
		var req struct {
			Port        int            `json:"port"`
			RoomKey     string         `json:"roomKey"`
			Records     []MemberRecord `json:"records"`
			PersistPath string         `json:"persistPath"`
		}
		_ = json.NewDecoder(r.Body).Decode(&req)
		bind := fmt.Sprintf("0.0.0.0:%d", req.Port)
		if s.testSimSelfUpdate {
			bind = fmt.Sprintf("127.0.0.1:%d", req.Port)
		}
		persist := strings.TrimSpace(req.PersistPath)
		if persist == "" {
			s.mu.Lock()
			persist = s.docFilePath
			s.mu.Unlock()
		}
		info, err := s.hub.Start(bind, req.RoomKey, req.Records, persist)
		if err != nil {
			writeJSON(w, http.StatusOK, map[string]any{"ok": false, "message": err.Error()})
			return
		}
		writeJSON(w, http.StatusOK, info)
	})

	mux.HandleFunc("/api/collab/host-stop", func(w http.ResponseWriter, r *http.Request) {
		s.hub.Stop()
		writeJSON(w, http.StatusOK, map[string]any{"ok": true, "running": false})
	})

	mux.HandleFunc("/api/collab/host-status", func(w http.ResponseWriter, r *http.Request) {
		writeJSON(w, http.StatusOK, s.hub.Status())
	})

	mux.HandleFunc("/api/collab/proxy-op", func(w http.ResponseWriter, r *http.Request) {
		var req struct {
			ServerUrl string         `json:"serverUrl"`
			Body      map[string]any `json:"body"`
		}
		if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
			writeJSON(w, http.StatusBadRequest, map[string]any{"ok": false, "message": "无效请求"})
			return
		}
		target := strings.TrimRight(strings.TrimSpace(req.ServerUrl), "/")
		if target == "" {
			writeJSON(w, http.StatusOK, map[string]any{"ok": false, "message": "缺少协作服务器地址"})
			return
		}
		b, _ := json.Marshal(req.Body)
		client := &http.Client{Timeout: 20 * time.Second}
		resp, err := client.Post(target+"/collab/op", "application/json", bytes.NewReader(b))
		if err != nil {
			writeJSON(w, http.StatusOK, map[string]any{"ok": false, "message": "连接协作主机失败：" + err.Error()})
			return
		}
		defer resp.Body.Close()
		raw, _ := io.ReadAll(resp.Body)
		w.Header().Set("Content-Type", "application/json; charset=utf-8")
		w.WriteHeader(resp.StatusCode)
		_, _ = w.Write(raw)
	})

	mux.HandleFunc("/api/collab/proxy-events", func(w http.ResponseWriter, r *http.Request) {
		serverURL := strings.TrimRight(strings.TrimSpace(r.URL.Query().Get("serverUrl")), "/")
		if serverURL == "" {
			http.Error(w, "missing serverUrl", http.StatusBadRequest)
			return
		}
		q := url.Values{}
		q.Set("key", r.URL.Query().Get("key"))
		q.Set("clientId", r.URL.Query().Get("clientId"))
		q.Set("nickname", r.URL.Query().Get("nickname"))
		upstreamURL := serverURL + "/collab/events?" + q.Encode()

		upReq, err := http.NewRequestWithContext(r.Context(), "GET", upstreamURL, nil)
		if err != nil {
			http.Error(w, err.Error(), http.StatusBadRequest)
			return
		}
		resp, err := http.DefaultClient.Do(upReq)
		if err != nil {
			http.Error(w, err.Error(), http.StatusBadGateway)
			return
		}
		defer resp.Body.Close()
		if resp.StatusCode != http.StatusOK {
			http.Error(w, "upstream auth/status error", resp.StatusCode)
			return
		}
		flusher, ok := w.(http.Flusher)
		if !ok {
			http.Error(w, "streaming unsupported", http.StatusInternalServerError)
			return
		}
		w.Header().Set("Content-Type", "text/event-stream; charset=utf-8")
		w.Header().Set("Cache-Control", "no-cache")
		w.Header().Set("Connection", "keep-alive")
		buf := make([]byte, 4096)
		for {
			n, rerr := resp.Body.Read(buf)
			if n > 0 {
				_, _ = w.Write(buf[:n])
				flusher.Flush()
			}
			if rerr != nil {
				return
			}
		}
	})

	mux.HandleFunc("/api/doc/bootstrap-embedded", func(w http.ResponseWriter, r *http.Request) {
		var req struct {
			Records []MemberRecord `json:"records"`
			DocName string         `json:"docName"`
		}
		if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
			writeJSON(w, http.StatusBadRequest, map[string]any{"ok": false, "message": "无效请求体"})
			return
		}
		norm := normalizeRecords(req.Records)
		if len(norm) == 0 {
			writeJSON(w, http.StatusOK, map[string]any{"ok": true, "skipped": true})
			return
		}
		cfg := loadAppConfig(s.cfgDir)
		if strings.TrimSpace(cfg.LastDocPath) != "" {
			if st, err := os.Stat(cfg.LastDocPath); err == nil && !st.IsDir() {
				writeJSON(w, http.StatusOK, map[string]any{
					"ok":       true,
					"skipped":  true,
					"filePath": cfg.LastDocPath,
					"fileName": filepath.Base(cfg.LastDocPath),
				})
				return
			}
		}
		_ = os.MkdirAll(s.cfgDir, 0700)
		target := filepath.Join(s.cfgDir, "local_workspace.xlsx")
		if err := WriteDocumentFile(target, norm); err != nil {
			writeJSON(w, http.StatusOK, map[string]any{"ok": false, "message": err.Error()})
			return
		}
		ensureInitialBaseline(s.cfgDir, norm, "")
		cfg.LastDocPath = target
		_ = saveAppConfig(s.cfgDir, cfg)
		s.mu.Lock()
		s.records = norm
		s.docFilePath = target
		s.docFileName = filepath.Base(target)
		s.isDirty = false
		s.mu.Unlock()
		writeJSON(w, http.StatusOK, map[string]any{
			"ok":       true,
			"created":  true,
			"filePath": target,
			"fileName": filepath.Base(target),
		})
	})

	mux.HandleFunc("/api/geo/resolve-ips", func(w http.ResponseWriter, r *http.Request) {
		var req struct {
			IPs []string `json:"ips"`
		}
		if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
			writeJSON(w, http.StatusBadRequest, map[string]any{"ok": false, "message": "无效请求体"})
			return
		}
		geoMap, cachedHits, remoteResolved := resolveIPRegions(s.cfgDir, req.IPs, s.geoApiEndpoint)
		writeJSON(w, http.StatusOK, map[string]any{
			"ok":             true,
			"regions":        geoMap,
			"cachedHits":     cachedHits,
			"remoteResolved": remoteResolved,
		})
	})

	return mux
}

func main() {
	headless := flag.Bool("headless-test-server", false, "Run loopback HTTP server without GUI window for automated testing")
	serveHub := flag.Bool("serve-collab-hub", false, "Run standalone real-time SSE collaboration hub server")
	serveWebHub := flag.Bool("serve-web-hub", false, "Run unified production password-protected Web App + 50ms real-time Desktop Sync server")
	port := flag.Int("port", 0, "TCP port (0 = ephemeral)")
	roomKeyFlag := flag.String("room-key", "", "Room/access key (prefer MHT_ROOM_KEY env var in production)")
	dataDirFlag := flag.String("data-dir", "", "Persistent data directory for --serve-web-hub (master.xlsx, ip_geo_cache.json, backups/)")
	dataFileFlag := flag.String("data-file", "", "Excel/JSON backing file for standalone --serve-collab-hub or --serve-web-hub")
	publicURLFlag := flag.String("public-url", "", "Public base URL (e.g. http://your-server-ip:18888) for desktop invite codes")
	configDirFlag := flag.String("config-dir", "", "Override AppData config directory")
	testOutDir := flag.String("test-out-dir", "", "Directory for headless save dialogs")
	testOpenFile := flag.String("test-open-file", "", "File path for headless open dialog")
	githubApiBase := flag.String("github-api-base", "", "Override GitHub API base URL (for mock update tests)")
	geoApiUrl := flag.String("geo-api-url", "", "Override IP batch geolocation endpoint URL (for offline tests)")
	waitPid := flag.Int("wait-pid", 0, "Wait for previous process PID to exit before opening window")
	recoverFlag := flag.Bool("recover-after-update", false, "Recover unsaved edits after self-update restart")
	cleanupOld := flag.String("cleanup-old", "", "Path of old .exe.old to remove after self-update")
	flag.Parse()

	if *serveWebHub {
		dataDir := strings.TrimSpace(*dataDirFlag)
		if dataDir == "" {
			dataDir = resolveConfigDir(*configDirFlag)
		}
		_ = os.MkdirAll(dataDir, 0o700)
		masterPath := strings.TrimSpace(*dataFileFlag)
		if masterPath == "" {
			masterPath = filepath.Join(dataDir, "master.xlsx")
		}
		var initRecs []MemberRecord
		if st, err := os.Stat(masterPath); err == nil && !st.IsDir() {
			if recs, rerr := ReadDocumentFile(masterPath); rerr == nil {
				initRecs = recs
			} else {
				fmt.Fprintf(os.Stderr, "[WARN] 读取主表 %s 失败：%v\n", masterPath, rerr)
			}
		}
		key := strings.TrimSpace(os.Getenv("MHT_ROOM_KEY"))
		if key == "" {
			key = strings.TrimSpace(*roomKeyFlag)
		}
		if key == "" {
			key = generateStrongRoomKey(20)
		}
		p := *port
		if p == 0 {
			p = 18888
		}
		pubURL := strings.TrimSpace(*publicURLFlag)
		if pubURL == "" {
			pubURL = strings.TrimSpace(os.Getenv("MHT_PUBLIC_URL"))
		}
		ws := newWebHubServer(dataDir, masterPath, key, pubURL, *geoApiUrl, initRecs)
		ln, err := net.Listen("tcp", fmt.Sprintf("0.0.0.0:%d", p))
		if err != nil {
			fmt.Fprintf(os.Stderr, "启动云端同步服务监听 0.0.0.0:%d 失败：%v\n", p, err)
			os.Exit(1)
		}
		httpSrv := &http.Server{
			Handler:           ws.routes(),
			ReadHeaderTimeout: 10 * time.Second,
		}
		fmt.Printf("WEB_HUB_READY listen=0.0.0.0:%d records=%d master=%s version=%s\n",
			ln.Addr().(*net.TCPAddr).Port, len(initRecs), masterPath, AppVersion)
		sigCh := make(chan os.Signal, 1)
		signal.Notify(sigCh, os.Interrupt, syscall.SIGTERM)
		go func() {
			<-sigCh
			recs, _ := ws.hub.SnapshotRecords()
			if len(recs) > 0 {
				_ = WriteDocumentFile(masterPath, recs)
			}
			ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
			defer cancel()
			_ = httpSrv.Shutdown(ctx)
		}()
		if err := httpSrv.Serve(ln); err != nil && err != http.ErrServerClosed {
			fmt.Fprintf(os.Stderr, "云端同步服务异常退出：%v\n", err)
			os.Exit(1)
		}
		return
	}

	if *serveHub {
		hub := newCollabHub()
		var initRecs []MemberRecord
		if *dataFileFlag != "" {
			if recs, err := ReadDocumentFile(*dataFileFlag); err == nil {
				initRecs = recs
			}
		}
		p := *port
		if p == 0 {
			p = 18888
		}
		info, err := hub.Start(fmt.Sprintf("0.0.0.0:%d", p), *roomKeyFlag, initRecs, *dataFileFlag)
		if err != nil {
			fmt.Fprintf(os.Stderr, "启动实时协作服务端失败：%v\n", err)
			os.Exit(1)
		}
		b, _ := json.MarshalIndent(info, "", "  ")
		fmt.Printf("COLLAB_HUB_READY %s\n", string(b))
		_ = runDesktopWindow(fmt.Sprintf("%v", info["primaryUrl"]), "")
		return
	}

	// Wait gracefully for old EXE process to exit so WebView2Cache and .old file are unlocked cleanly
	if *waitPid > 0 {
		waitForProcessExit(*waitPid, 5000)
	}
	if *cleanupOld != "" {
		for i := 0; i < 15; i++ {
			if err := os.Remove(*cleanupOld); err == nil || os.IsNotExist(err) {
				break
			}
			time.Sleep(150 * time.Millisecond)
		}
	}
	if exePath, err := os.Executable(); err == nil {
		_ = os.Remove(exePath + ".old")
	}

	cfgDir := resolveConfigDir(*configDirFlag)
	srv := newDesktopServer(cfgDir, *githubApiBase, *testOutDir, *testOpenFile, *headless)
	if strings.TrimSpace(*geoApiUrl) != "" {
		srv.geoApiEndpoint = strings.TrimSpace(*geoApiUrl)
	}

	_ = *recoverFlag // kept for CLI backward compatibility; Priority 2 now recovers pending_recovery.json even on manual double-click!
	argPath := ""
	if flag.NArg() > 0 {
		argPath = flag.Arg(0)
	}
	srv.loadInitialDocument(argPath)

	addr := fmt.Sprintf("127.0.0.1:%d", *port)
	ln, err := net.Listen("tcp", addr)
	if err != nil {
		showNativeMessageBox("启动失败", fmt.Sprintf("本地端口监听失败：%v", err))
		os.Exit(1)
	}
	listenURL := "http://" + ln.Addr().String() + "/"
	httpSrv := &http.Server{
		Handler:           srv.routes(),
		ReadHeaderTimeout: 10 * time.Second,
	}

	go func() {
		_ = httpSrv.Serve(ln)
	}()

	if *headless {
		fmt.Printf("READY %s\n", listenURL)
		_ = runDesktopWindow(listenURL, cfgDir)
		return
	}

	_ = runDesktopWindow(listenURL, cfgDir)
}
