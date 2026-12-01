package main

import (
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"sort"
	"strings"
	"time"
)

type AppConfig struct {
	AppUpdateRepo  string `json:"appUpdateRepo"`
	DataRepo       string `json:"dataRepo"`
	GithubRepo     string `json:"githubRepo,omitempty"` // legacy compat alias for DataRepo
	GithubToken    string `json:"githubToken"`
	GithubDataPath string `json:"githubDataPath"`
	GsheetUrl      string `json:"gsheetUrl"`
	GsheetSyncKey  string `json:"gsheetSyncKey"`
	LastDataSha    string `json:"lastDataSha"`
	LastDocPath    string `json:"lastDocPath"`
	CollabMode                string `json:"collabMode"`                // "" | "gsheet" | "lan"
	CollabUrl                 string `json:"collabUrl"`                 // LAN/Server URL or GSheet Web App URL
	CollabKey                 string `json:"collabKey"`                 // Room secret key or "share:<token>"
	CollabNickname            string `json:"collabNickname"`            // User display name in multi-user room
	CollabAutoConnectDisabled bool   `json:"collabAutoConnectDisabled"` // True only after user explicitly disconnects
}

type BaseSnapshot struct {
	SHA     string         `json:"sha"`
	SavedAt string         `json:"savedAt"`
	Records []MemberRecord `json:"records"`
}

type PendingRecovery struct {
	Records     []MemberRecord `json:"records"`
	IsDirty     bool           `json:"isDirty"`
	DocFilePath string         `json:"docFilePath"`
	DocFileName string         `json:"docFileName"`
	FromVersion string         `json:"fromVersion"`
	SavedAt     string         `json:"savedAt"`
}

type BackupSnapshot struct {
	Reason  string         `json:"reason"`
	DocName string         `json:"docName"`
	SavedAt string         `json:"savedAt"`
	Version string         `json:"version"`
	Records []MemberRecord `json:"records"`
}

type DocumentEnvelope struct {
	Schema  string         `json:"schema"`
	SavedAt string         `json:"savedAt"`
	Version string         `json:"version"`
	Records []MemberRecord `json:"records"`
}

func resolveConfigDir(override string) string {
	if strings.TrimSpace(override) != "" {
		_ = os.MkdirAll(override, 0o700)
		return override
	}
	base, err := os.UserConfigDir()
	if err != nil || base == "" {
		base = "."
	}
	dir := filepath.Join(base, "MemberHierarchyTree")
	_ = os.MkdirAll(dir, 0o700)
	return dir
}

func atomicWriteFile(targetPath string, data []byte, perm os.FileMode) error {
	dir := filepath.Dir(targetPath)
	if err := os.MkdirAll(dir, 0o755); err != nil {
		return err
	}
	tmp := targetPath + ".tmp"
	if err := os.WriteFile(tmp, data, perm); err != nil {
		return err
	}
	if err := os.Rename(tmp, targetPath); err != nil {
		_ = os.Remove(targetPath)
		if err2 := os.Rename(tmp, targetPath); err2 != nil {
			_ = os.Remove(tmp)
			return err2
		}
	}
	return nil
}

func loadAppConfig(cfgDir string) AppConfig {
	cfg := AppConfig{
		AppUpdateRepo:  DefaultPublicAppRepo,
		DataRepo:       DefaultPrivateDataRep,
		GithubDataPath: "data/latest.xlsx",
		LastDataSha:    InitialDataSha,
	}
	if raw, err := os.ReadFile(filepath.Join(cfgDir, "config.json")); err == nil {
		_ = json.Unmarshal(raw, &cfg)
	}
	if strings.TrimSpace(cfg.AppUpdateRepo) == "" {
		cfg.AppUpdateRepo = DefaultPublicAppRepo
	}
	if strings.TrimSpace(cfg.DataRepo) == "" {
		if strings.TrimSpace(cfg.GithubRepo) != "" {
			cfg.DataRepo = strings.TrimSpace(cfg.GithubRepo)
		} else {
			cfg.DataRepo = DefaultPrivateDataRep
		}
	}
	if strings.TrimSpace(cfg.GithubDataPath) == "" {
		cfg.GithubDataPath = "data/latest.xlsx"
	}
	if cfg.LastDataSha == "" && InitialDataSha != "" {
		cfg.LastDataSha = InitialDataSha
	}
	if strings.TrimSpace(cfg.CollabMode) == "" &&
		!cfg.CollabAutoConnectDisabled &&
		strings.TrimSpace(DefaultCloudServerUrl) != "" &&
		strings.TrimSpace(DefaultCloudServerKey) != "" {
		cfg.CollabMode = "lan"
		cfg.CollabUrl = strings.TrimRight(strings.TrimSpace(DefaultCloudServerUrl), "/")
		cfg.CollabKey = strings.TrimSpace(DefaultCloudServerKey)
	}
	return cfg
}

func saveAppConfig(cfgDir string, cfg AppConfig) error {
	if strings.TrimSpace(cfg.DataRepo) != "" {
		cfg.GithubRepo = cfg.DataRepo
	}
	b, err := json.MarshalIndent(cfg, "", "  ")
	if err != nil {
		return err
	}
	return atomicWriteFile(filepath.Join(cfgDir, "config.json"), b, 0o600)
}

func loadBaseSnapshot(cfgDir string) (*BaseSnapshot, error) {
	raw, err := os.ReadFile(filepath.Join(cfgDir, "base_snapshot.json"))
	if err != nil {
		return nil, err
	}
	var snap BaseSnapshot
	if err := json.Unmarshal(raw, &snap); err != nil {
		return nil, err
	}
	snap.Records = normalizeRecords(snap.Records)
	return &snap, nil
}

func saveBaseSnapshot(cfgDir string, snap BaseSnapshot) error {
	snap.Records = normalizeRecords(snap.Records)
	if snap.SavedAt == "" {
		snap.SavedAt = nowDateTimeStr()
	}
	b, err := json.Marshal(snap)
	if err != nil {
		return err
	}
	return atomicWriteFile(filepath.Join(cfgDir, "base_snapshot.json"), b, 0o600)
}

func ensureInitialBaseline(cfgDir string, records []MemberRecord, sha string) bool {
	if len(records) == 0 {
		return false
	}
	if _, err := os.Stat(filepath.Join(cfgDir, "base_snapshot.json")); err == nil {
		return false
	}
	if sha == "" {
		sha = InitialDataSha
	}
	_ = saveBaseSnapshot(cfgDir, BaseSnapshot{
		SHA:     sha,
		SavedAt: nowDateTimeStr(),
		Records: records,
	})
	if sha != "" {
		cfg := loadAppConfig(cfgDir)
		if cfg.LastDataSha == "" {
			cfg.LastDataSha = sha
			_ = saveAppConfig(cfgDir, cfg)
		}
	}
	return true
}

func savePendingRecovery(cfgDir string, rec PendingRecovery) error {
	rec.Records = normalizeRecords(rec.Records)
	if rec.SavedAt == "" {
		rec.SavedAt = nowDateTimeStr()
	}
	b, err := json.Marshal(rec)
	if err != nil {
		return err
	}
	return atomicWriteFile(filepath.Join(cfgDir, "pending_recovery.json"), b, 0o600)
}

func peekPendingRecovery(cfgDir string) (*PendingRecovery, error) {
	p := filepath.Join(cfgDir, "pending_recovery.json")
	raw, err := os.ReadFile(p)
	if err != nil {
		return nil, err
	}
	var rec PendingRecovery
	if err := json.Unmarshal(raw, &rec); err != nil {
		return nil, err
	}
	rec.Records = normalizeRecords(rec.Records)
	return &rec, nil
}

func clearPendingRecovery(cfgDir string) {
	_ = os.Remove(filepath.Join(cfgDir, "pending_recovery.json"))
}

func consumePendingRecovery(cfgDir string) (*PendingRecovery, error) {
	rec, err := peekPendingRecovery(cfgDir)
	if err != nil {
		return nil, err
	}
	clearPendingRecovery(cfgDir)
	return rec, nil
}

func saveAutoBackup(cfgDir string, reason string, docName string, records []MemberRecord) (string, error) {
	bDir := filepath.Join(cfgDir, "backups")
	if err := os.MkdirAll(bDir, 0o700); err != nil {
		return "", err
	}
	safeReason := strings.Map(func(r rune) rune {
		if (r >= 'a' && r <= 'z') || (r >= 'A' && r <= 'Z') || (r >= '0' && r <= '9') || r == '_' || r == '-' {
			return r
		}
		return '_'
	}, reason)
	if safeReason == "" {
		safeReason = "auto"
	}
	fileName := fmt.Sprintf("%s_%s.json", time.Now().Format("20060102_150405.000"), safeReason)
	snap := BackupSnapshot{
		Reason:  reason,
		DocName: docName,
		SavedAt: nowDateTimeStr(),
		Version: AppVersion,
		Records: normalizeRecords(records),
	}
	b, err := json.Marshal(snap)
	if err != nil {
		return "", err
	}
	target := filepath.Join(bDir, fileName)
	if err := atomicWriteFile(target, b, 0o600); err != nil {
		return "", err
	}
	// Prune older backups beyond 50 newest
	if entries, err := os.ReadDir(bDir); err == nil && len(entries) > 50 {
		names := make([]string, 0, len(entries))
		for _, e := range entries {
			if !e.IsDir() && strings.HasSuffix(e.Name(), ".json") {
				names = append(names, e.Name())
			}
		}
		sort.Strings(names)
		for i := 0; i < len(names)-50; i++ {
			_ = os.Remove(filepath.Join(bDir, names[i]))
		}
	}
	return fileName, nil
}

func listBackups(cfgDir string) []BackupEntry {
	bDir := filepath.Join(cfgDir, "backups")
	entries, err := os.ReadDir(bDir)
	if err != nil {
		return []BackupEntry{}
	}
	out := make([]BackupEntry, 0, len(entries))
	for _, e := range entries {
		if e.IsDir() || !strings.HasSuffix(e.Name(), ".json") {
			continue
		}
		info, err := e.Info()
		if err != nil {
			continue
		}
		raw, err := os.ReadFile(filepath.Join(bDir, e.Name()))
		if err != nil {
			continue
		}
		var snap BackupSnapshot
		if json.Unmarshal(raw, &snap) != nil {
			continue
		}
		out = append(out, BackupEntry{
			Name:        e.Name(),
			Reason:      snap.Reason,
			DocName:     snap.DocName,
			SavedAt:     snap.SavedAt,
			RecordCount: len(snap.Records),
			SizeBytes:   info.Size(),
		})
	}
	sort.Slice(out, func(i, j int) bool {
		return out[i].Name > out[j].Name
	})
	return out
}

func loadBackupByName(cfgDir string, name string) (*BackupSnapshot, error) {
	clean := filepath.Base(strings.TrimSpace(name))
	if clean == "" || clean == "." || !strings.HasSuffix(clean, ".json") {
		return nil, fmt.Errorf("无效的备份文件名")
	}
	raw, err := os.ReadFile(filepath.Join(cfgDir, "backups", clean))
	if err != nil {
		return nil, err
	}
	var snap BackupSnapshot
	if err := json.Unmarshal(raw, &snap); err != nil {
		return nil, err
	}
	snap.Records = normalizeRecords(snap.Records)
	return &snap, nil
}

func ReadDocumentFile(filePath string) ([]MemberRecord, error) {
	raw, err := os.ReadFile(filePath)
	if err != nil {
		return nil, err
	}
	return ReadDocumentBytes(filepath.Base(filePath), raw)
}

func ReadDocumentBytes(fileName string, raw []byte) ([]MemberRecord, error) {
	ext := strings.ToLower(filepath.Ext(fileName))
	if ext == ".json" {
		var env DocumentEnvelope
		if err := json.Unmarshal(raw, &env); err == nil && len(env.Records) > 0 {
			return normalizeRecords(env.Records), nil
		}
		var snap BackupSnapshot
		if err := json.Unmarshal(raw, &snap); err == nil && len(snap.Records) > 0 {
			return normalizeRecords(snap.Records), nil
		}
		var arr []MemberRecord
		if err := json.Unmarshal(raw, &arr); err == nil {
			return normalizeRecords(arr), nil
		}
		return nil, fmt.Errorf("JSON 文件格式无法识别")
	}
	if ext == ".xlsx" {
		return ReadXlsxRecords(raw)
	}
	return nil, fmt.Errorf("不支持的文件格式：%s（仅支持 .xlsx 与 .json）", ext)
}

func WriteDocumentFile(filePath string, records []MemberRecord) error {
	norm := normalizeRecords(records)
	ext := strings.ToLower(filepath.Ext(filePath))
	if ext == ".json" {
		env := DocumentEnvelope{
			Schema:  "member_hierarchy_tree_v3",
			SavedAt: nowDateTimeStr(),
			Version: AppVersion,
			Records: norm,
		}
		b, err := json.MarshalIndent(env, "", "  ")
		if err != nil {
			return err
		}
		return atomicWriteFile(filePath, b, 0o644)
	}
	xlsxBytes, err := WriteCollabXlsx(norm)
	if err != nil {
		return err
	}
	return atomicWriteFile(filePath, xlsxBytes, 0o644)
}
