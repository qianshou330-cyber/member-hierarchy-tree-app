package main

import (
	"bytes"
	"crypto/sha256"
	"encoding/base64"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"net/url"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"strconv"
	"strings"
	"sync"
	"time"
)

const defaultGithubApiBase = "https://api.github.com"

type AppUpdateInfo struct {
	HasUpdate     bool   `json:"hasUpdate"`
	Repo          string `json:"repo"`
	LatestVersion string `json:"latestVersion"`
	ReleaseNotes  string `json:"releaseNotes"`
	DownloadUrl   string `json:"downloadUrl"`
	AssetName     string `json:"assetName"`
	SHA256        string `json:"sha256"`
}

type DataUpdateInfo struct {
	HasUpdate bool   `json:"hasUpdate"`
	Repo      string `json:"repo"`
	Path      string `json:"path"`
	RemoteSha string `json:"remoteSha"`
	LocalSha  string `json:"localSha"`
}

type UpdateCheckResult struct {
	Ok             bool           `json:"ok"`
	Message        string         `json:"message,omitempty"`
	CurrentVersion string         `json:"currentVersion"`
	AppAuthStatus  string         `json:"appAuthStatus"`  // ok | auth_error | network_error
	DataAuthStatus string         `json:"dataAuthStatus"` // ok | needs_token | auth_error | network_error | unconfigured
	AppUpdate      AppUpdateInfo  `json:"appUpdate"`
	DataUpdate     DataUpdateInfo `json:"dataUpdate"`
}

type SelfUpdateRequest struct {
	DownloadUrl    string         `json:"downloadUrl"`
	SHA256         string         `json:"sha256"`
	TargetVersion  string         `json:"targetVersion"`
	UnsavedRecords []MemberRecord `json:"unsavedRecords"`
	IsDocDirty     bool           `json:"isDocDirty"`
	DocFilePath    string         `json:"docFilePath"`
	DocFileName    string         `json:"docFileName"`
}

type MergeConflictItem struct {
	Phone       string `json:"phone"`
	Field       string `json:"field"`
	BaseValue   string `json:"baseValue"`
	LocalValue  string `json:"localValue"`
	RemoteValue string `json:"remoteValue"`
}

type ThreeWayMergeResult struct {
	Ok             bool                `json:"ok"`
	Message        string              `json:"message,omitempty"`
	RemoteSha      string              `json:"remoteSha"`
	AutoAdded      int                 `json:"autoAdded"`
	AutoUpdated    int                 `json:"autoUpdated"`
	PreservedLocal int                 `json:"preservedLocal"`
	Conflicts      []MergeConflictItem `json:"conflicts"`
	MergedRecords  []MemberRecord      `json:"mergedRecords"`
	RemoteRecords  []MemberRecord      `json:"remoteRecords"`
}

type UpdateProgressTracker struct {
	mu sync.RWMutex
	p  UpdateProgress
}

func (t *UpdateProgressTracker) Set(p UpdateProgress) {
	t.mu.Lock()
	t.p = p
	t.mu.Unlock()
}

func (t *UpdateProgressTracker) Get() UpdateProgress {
	t.mu.RLock()
	defer t.mu.RUnlock()
	return t.p
}

func parseSemverParts(v string) [3]int {
	s := strings.TrimPrefix(strings.TrimSpace(strings.ToLower(v)), "v")
	if idx := strings.IndexAny(s, "-+"); idx >= 0 {
		s = s[:idx]
	}
	parts := strings.Split(s, ".")
	var out [3]int
	for i := 0; i < 3 && i < len(parts); i++ {
		if n, err := strconv.Atoi(strings.TrimSpace(parts[i])); err == nil {
			out[i] = n
		}
	}
	return out
}

func compareSemver(a, b string) int {
	pa := parseSemverParts(a)
	pb := parseSemverParts(b)
	for i := 0; i < 3; i++ {
		if pa[i] > pb[i] {
			return 1
		}
		if pa[i] < pb[i] {
			return -1
		}
	}
	return 0
}

// githubDownloadWithProgress performs a GitHub GET request that safely strips Authorization
// on cross-host redirects (such as GitHub Releases 302 -> objects.githubusercontent.com S3 signed URLs)
// so AWS S3 never rejects with HTTP 400 "Only one auth mechanism allowed".
func githubDownloadWithProgress(
	rawURL string,
	token string,
	accept string,
	timeout time.Duration,
	onProgress func(downloaded, total int64),
) ([]byte, int, error) {
	initialParsed, err := url.Parse(rawURL)
	if err != nil {
		return nil, 0, err
	}
	initialHost := strings.ToLower(initialParsed.Host)

	client := &http.Client{
		Timeout: timeout,
		CheckRedirect: func(req *http.Request, via []*http.Request) error {
			if len(via) >= 10 {
				return fmt.Errorf("重定向次数过多")
			}
			// CRITICAL: Strip Authorization & GitHub-specific headers when redirected off the initial API host (e.g. to S3)
			if strings.ToLower(req.URL.Host) != initialHost {
				req.Header.Del("Authorization")
				req.Header.Del("X-GitHub-Api-Version")
			}
			return nil
		},
	}

	req, err := http.NewRequest("GET", rawURL, nil)
	if err != nil {
		return nil, 0, err
	}
	req.Header.Set("User-Agent", "MemberHierarchyTreeDesktop/"+AppVersion)
	req.Header.Set("X-GitHub-Api-Version", "2022-11-28")
	if accept != "" {
		req.Header.Set("Accept", accept)
	} else {
		req.Header.Set("Accept", "application/vnd.github+json")
	}
	if strings.TrimSpace(token) != "" {
		req.Header.Set("Authorization", "Bearer "+strings.TrimSpace(token))
	}

	resp, err := client.Do(req)
	if err != nil {
		return nil, 0, err
	}
	defer resp.Body.Close()

	if onProgress == nil {
		body, readErr := io.ReadAll(resp.Body)
		return body, resp.StatusCode, readErr
	}

	total := resp.ContentLength
	var buf bytes.Buffer
	chunk := make([]byte, 32*1024)
	var downloaded int64
	for {
		n, rerr := resp.Body.Read(chunk)
		if n > 0 {
			buf.Write(chunk[:n])
			downloaded += int64(n)
			onProgress(downloaded, total)
		}
		if rerr == io.EOF {
			break
		}
		if rerr != nil {
			return nil, resp.StatusCode, rerr
		}
	}
	return buf.Bytes(), resp.StatusCode, nil
}

func githubHttpGet(rawURL string, token string, accept string) ([]byte, int, error) {
	return githubDownloadWithProgress(rawURL, token, accept, 30*time.Second, nil)
}

func parseSha256Sums(content string, assetName string) string {
	lines := strings.Split(content, "\n")
	for _, ln := range lines {
		fields := strings.Fields(strings.TrimSpace(ln))
		if len(fields) >= 2 && len(fields[0]) == 64 {
			name := strings.TrimPrefix(fields[1], "*")
			if name == assetName || strings.HasSuffix(strings.ToLower(name), ".exe") {
				return strings.ToLower(fields[0])
			}
		}
	}
	return ""
}

func CheckGithubUpdates(cfg AppConfig, apiBase string) UpdateCheckResult {
	res := UpdateCheckResult{
		Ok:             true,
		CurrentVersion: AppVersion,
		AppAuthStatus:  "ok",
		DataAuthStatus: "unconfigured",
	}
	base := strings.TrimRight(strings.TrimSpace(apiBase), "/")
	if base == "" {
		base = defaultGithubApiBase
	}
	appRepo := strings.Trim(strings.TrimSpace(cfg.AppUpdateRepo), "/")
	if appRepo == "" {
		appRepo = DefaultPublicAppRepo
	}
	dataRepo := strings.Trim(strings.TrimSpace(cfg.DataRepo), "/")
	dataPath := strings.TrimLeft(strings.TrimSpace(cfg.GithubDataPath), "/")
	if dataPath == "" {
		dataPath = "data/latest.xlsx"
	}

	// Track 1: Software EXE Release check (default PUBLIC repo -> works WITHOUT Token!)
	if strings.Contains(appRepo, "/") {
		res.AppUpdate.Repo = appRepo
		// Only attach token if user points AppUpdateRepo at the same private DataRepo
		appToken := ""
		if strings.EqualFold(appRepo, dataRepo) {
			appToken = cfg.GithubToken
		}
		relURL := fmt.Sprintf("%s/repos/%s/releases/latest", base, appRepo)
		body, code, err := githubHttpGet(relURL, appToken, "application/vnd.github+json")
		if err != nil {
			res.AppAuthStatus = "network_error"
		} else if code == 200 {
			res.AppAuthStatus = "ok"
			var rel struct {
				TagName string `json:"tag_name"`
				Name    string `json:"name"`
				Body    string `json:"body"`
				Assets  []struct {
					Name               string `json:"name"`
					URL                string `json:"url"`
					BrowserDownloadURL string `json:"browser_download_url"`
				} `json:"assets"`
			}
			if json.Unmarshal(body, &rel) == nil && rel.TagName != "" {
				res.AppUpdate.LatestVersion = rel.TagName
				if compareSemver(rel.TagName, AppVersion) > 0 {
					var exeURL, exeName, shaAssetURL string
					for _, a := range rel.Assets {
						low := strings.ToLower(a.Name)
						if strings.HasSuffix(low, ".exe") && exeURL == "" {
							// For public repos prefer direct browser_download_url when available; fallback to API asset URL
							if appToken == "" && a.BrowserDownloadURL != "" {
								exeURL = a.BrowserDownloadURL
							} else if a.URL != "" {
								exeURL = a.URL
							} else {
								exeURL = a.BrowserDownloadURL
							}
							exeName = a.Name
						}
						if strings.Contains(low, "sha256") && shaAssetURL == "" {
							if appToken == "" && a.BrowserDownloadURL != "" {
								shaAssetURL = a.BrowserDownloadURL
							} else if a.URL != "" {
								shaAssetURL = a.URL
							} else {
								shaAssetURL = a.BrowserDownloadURL
							}
						}
					}
					var expectedSha string
					if shaAssetURL != "" {
						if sb, sc, serr := githubHttpGet(shaAssetURL, appToken, "application/octet-stream"); serr == nil && sc == 200 {
							expectedSha = parseSha256Sums(string(sb), exeName)
						}
					}
					notes := strings.TrimSpace(rel.Body)
					if len([]rune(notes)) > 140 {
						notes = string([]rune(notes)[:140]) + "…"
					}
					res.AppUpdate = AppUpdateInfo{
						HasUpdate:     exeURL != "",
						Repo:          appRepo,
						LatestVersion: rel.TagName,
						ReleaseNotes:  notes,
						DownloadUrl:   exeURL,
						AssetName:     exeName,
						SHA256:        expectedSha,
					}
				}
			}
		} else if code == 401 || code == 403 {
			res.AppAuthStatus = "auth_error"
		} else if code == 404 {
			// Either no releases yet on public repo, or repo is private without token
			if appToken == "" && strings.EqualFold(appRepo, dataRepo) {
				res.AppAuthStatus = "auth_error"
			} else {
				res.AppAuthStatus = "ok"
			}
		}
	}

	// Track 2: Latest source Excel data SHA check (PRIVATE repo)
	if strings.Contains(dataRepo, "/") {
		res.DataUpdate.Repo = dataRepo
		res.DataUpdate.Path = dataPath
		res.DataUpdate.LocalSha = cfg.LastDataSha
		contentURL := fmt.Sprintf("%s/repos/%s/contents/%s", base, dataRepo, dataPath)
		body, code, err := githubHttpGet(contentURL, cfg.GithubToken, "application/vnd.github+json")
		if err != nil {
			res.DataAuthStatus = "network_error"
		} else if code == 200 {
			res.DataAuthStatus = "ok"
			var meta struct {
				SHA  string `json:"sha"`
				Path string `json:"path"`
			}
			if json.Unmarshal(body, &meta) == nil && meta.SHA != "" {
				res.DataUpdate = DataUpdateInfo{
					HasUpdate: meta.SHA != cfg.LastDataSha,
					Repo:      dataRepo,
					Path:      dataPath,
					RemoteSha: meta.SHA,
					LocalSha:  cfg.LastDataSha,
				}
			}
		} else if code == 401 || code == 403 || code == 404 {
			if strings.TrimSpace(cfg.GithubToken) == "" {
				res.DataAuthStatus = "needs_token"
			} else {
				res.DataAuthStatus = "auth_error"
				res.Message = fmt.Sprintf("私有数据仓库返回 HTTP %d，请检查只读 PAT 令牌权限", code)
			}
		}
	}

	if res.AppAuthStatus == "network_error" && res.DataAuthStatus == "network_error" {
		res.Ok = false
		res.Message = "无法连接到 GitHub，请检查网络连接"
	}

	return res
}

func PerformSelfUpdateWithProgress(
	req SelfUpdateRequest,
	cfg AppConfig,
	cfgDir string,
	testSimulate bool,
	tracker *UpdateProgressTracker,
) error {
	setP := func(stage string, pct int, dl, tot int64, msg string, done bool, errStr string) {
		if tracker != nil {
			tracker.Set(UpdateProgress{
				Active:          !done && errStr == "",
				Stage:           stage,
				Percent:         pct,
				DownloadedBytes: dl,
				TotalBytes:      tot,
				Message:         msg,
				Done:            done,
				Error:           errStr,
			})
		}
	}

	if strings.TrimSpace(req.DownloadUrl) == "" {
		setP("error", 0, 0, 0, "缺少新版下载地址", false, "缺少新版下载地址")
		return fmt.Errorf("缺少新版下载地址")
	}

	// Stage 1: Dual backup (permanent timestamped backup + durable pending_recovery.json) BEFORE touching binary
	setP("backup", 10, 0, 0, "1/4 正在自动备份本地数据与未保存修改…", false, "")
	normRecs := normalizeRecords(req.UnsavedRecords)
	if len(normRecs) > 0 {
		docPath := strings.TrimSpace(req.DocFilePath)
		docName := strings.TrimSpace(req.DocFileName)
		if _, err := saveAutoBackup(cfgDir, "pre_update", docName, normRecs); err != nil {
			setP("error", 10, 0, 0, err.Error(), false, err.Error())
			return fmt.Errorf("创建更新前本地备份失败：%w", err)
		}
		// Unbound session (e.g. drag-dropped file, collab room, or legacy embedded EXE without LastDocPath):
		// persist a durable 5-sheet workbook under %APPDATA% so multiple restarts can NEVER drop back to a blank screen!
		if docPath == "" {
			recoveredPath := filepath.Join(cfgDir, "recovered_workspace.xlsx")
			if err := WriteDocumentFile(recoveredPath, normRecs); err != nil {
				setP("error", 10, 0, 0, err.Error(), false, err.Error())
				return fmt.Errorf("落盘更新前工作区副本失败：%w", err)
			}
			docPath = recoveredPath
			if docName == "" || docName == "空白工作区" || docName == "内置初始数据" {
				docName = filepath.Base(recoveredPath)
			}
			curCfg := loadAppConfig(cfgDir)
			if strings.TrimSpace(curCfg.LastDocPath) == "" {
				curCfg.LastDocPath = recoveredPath
				_ = saveAppConfig(cfgDir, curCfg)
			} else if st, statErr := os.Stat(curCfg.LastDocPath); statErr != nil || st.IsDir() {
				curCfg.LastDocPath = recoveredPath
				_ = saveAppConfig(cfgDir, curCfg)
			}
		} else if st, statErr := os.Stat(docPath); statErr == nil && !st.IsDir() {
			curCfg := loadAppConfig(cfgDir)
			if curCfg.LastDocPath != docPath {
				curCfg.LastDocPath = docPath
				_ = saveAppConfig(cfgDir, curCfg)
			}
		}
		if err := savePendingRecovery(cfgDir, PendingRecovery{
			Records:     normRecs,
			IsDirty:     req.IsDocDirty,
			DocFilePath: docPath,
			DocFileName: docName,
			FromVersion: AppVersion,
			SavedAt:     nowDateTimeStr(),
		}); err != nil {
			setP("error", 10, 0, 0, err.Error(), false, err.Error())
			return fmt.Errorf("保存未保存草稿快照失败：%w", err)
		}
	}

	// Stage 2: Streaming download with S3-safe CheckRedirect & 180s timeout
	setP("downloading", 15, 0, 0, "2/4 正在下载新版程序…", false, "")
	dlToken := ""
	if strings.EqualFold(strings.TrimSpace(cfg.AppUpdateRepo), strings.TrimSpace(cfg.DataRepo)) {
		dlToken = cfg.GithubToken
	}
	binData, code, err := githubDownloadWithProgress(
		req.DownloadUrl,
		dlToken,
		"application/octet-stream",
		180*time.Second,
		func(dl, tot int64) {
			pct := 20
			msg := fmt.Sprintf("2/4 正在下载新版程序（%.2f MB）…", float64(dl)/(1024*1024))
			if tot > 0 {
				pct = 15 + int(float64(dl)/float64(tot)*70.0)
				if pct > 85 {
					pct = 85
				}
				msg = fmt.Sprintf("2/4 正在下载新版程序（%.2f MB / %.2f MB · %d%%）",
					float64(dl)/(1024*1024), float64(tot)/(1024*1024), int(float64(dl)/float64(tot)*100))
			}
			setP("downloading", pct, dl, tot, msg, false, "")
		},
	)
	if err != nil {
		setP("error", 15, 0, 0, err.Error(), false, err.Error())
		return fmt.Errorf("下载新版程序失败：%w", err)
	}
	if code != 200 || len(binData) < 64 {
		eMsg := fmt.Sprintf("下载新版程序失败（HTTP %d，长度 %d）", code, len(binData))
		setP("error", 15, 0, 0, eMsg, false, eMsg)
		return fmt.Errorf("%s", eMsg)
	}

	// Stage 3: Verify SHA-256 checksum & PE header
	setP("verifying", 90, int64(len(binData)), int64(len(binData)), "3/4 正在校验 SHA-256 完整性…", false, "")
	sum := sha256.Sum256(binData)
	gotHex := strings.ToLower(hex.EncodeToString(sum[:]))
	wantHex := strings.ToLower(strings.TrimSpace(req.SHA256))
	if wantHex != "" && gotHex != wantHex {
		eMsg := fmt.Sprintf("SHA-256 校验失败（期望 %s，实际 %s），已中止更新并保持原程序完好", wantHex[:12], gotHex[:12])
		setP("error", 90, int64(len(binData)), int64(len(binData)), eMsg, false, eMsg)
		return fmt.Errorf("%s", eMsg)
	}
	if runtime.GOOS == "windows" && (len(binData) < 2 || binData[0] != 'M' || binData[1] != 'Z') {
		eMsg := "下载文件不是有效的 Windows EXE 可执行文件，已中止更新"
		setP("error", 90, int64(len(binData)), int64(len(binData)), eMsg, false, eMsg)
		return fmt.Errorf("%s", eMsg)
	}

	if testSimulate {
		setP("done", 100, int64(len(binData)), int64(len(binData)), "4/4 校验通过！本地数据已双备份，正在自动重启恢复现场…", true, "")
		return nil
	}

	// Stage 4: Atomic Windows in-place swap preserving original .exe filename & waiting for old PID
	setP("restarting", 96, int64(len(binData)), int64(len(binData)), "4/4 正在安全替换并无缝重启…", false, "")
	exePath, err := os.Executable()
	if err != nil {
		setP("error", 96, 0, 0, err.Error(), false, err.Error())
		return fmt.Errorf("获取当前程序路径失败：%w", err)
	}
	exePath, _ = filepath.EvalSymlinks(exePath)
	newPath := exePath + ".new"
	oldPath := exePath + ".old"

	_ = os.Remove(newPath)
	if err := os.WriteFile(newPath, binData, 0o755); err != nil {
		setP("error", 96, 0, 0, err.Error(), false, err.Error())
		return fmt.Errorf("写入新版临时文件失败：%w", err)
	}
	_ = os.Remove(oldPath)
	if err := os.Rename(exePath, oldPath); err != nil {
		_ = os.Remove(newPath)
		setP("error", 96, 0, 0, err.Error(), false, err.Error())
		return fmt.Errorf("备份当前程序失败：%w", err)
	}
	if err := os.Rename(newPath, exePath); err != nil {
		_ = os.Rename(oldPath, exePath)
		_ = os.Remove(newPath)
		setP("error", 96, 0, 0, err.Error(), false, err.Error())
		return fmt.Errorf("替换新版程序失败（已自动回滚）：%w", err)
	}

	cmd := exec.Command(
		exePath,
		"--wait-pid", strconv.Itoa(os.Getpid()),
		"--recover-after-update",
		"--cleanup-old", oldPath,
	)
	if err := cmd.Start(); err != nil {
		_ = os.Remove(exePath)
		_ = os.Rename(oldPath, exePath)
		setP("error", 96, 0, 0, err.Error(), false, err.Error())
		return fmt.Errorf("启动新版程序失败（已自动回滚）：%w", err)
	}
	setP("done", 100, int64(len(binData)), int64(len(binData)), "更新完成，正在无缝重启并恢复您的全部本地数据…", true, "")
	return nil
}

func PerformSelfUpdate(req SelfUpdateRequest, cfg AppConfig, cfgDir string, testSimulate bool) error {
	return PerformSelfUpdateWithProgress(req, cfg, cfgDir, testSimulate, nil)
}

// --- Field-level 3-Way Merge Engine (Base vs Local vs Remote) ---

type fieldSpec struct {
	name string
	get  func(MemberRecord) string
	set  func(*MemberRecord, string)
}

var mergeFields = []fieldSpec{
	{"parent", func(r MemberRecord) string { return r.Parent }, func(r *MemberRecord, v string) { r.Parent = cleanPhoneKey(v) }},
	{"id", func(r MemberRecord) string { return r.ID }, func(r *MemberRecord, v string) { r.ID = cleanText(v) }},
	{"name", func(r MemberRecord) string { return r.Name }, func(r *MemberRecord, v string) { r.Name = cleanText(v) }},
	{"regTime", func(r MemberRecord) string { return r.RegTime }, func(r *MemberRecord, v string) { r.RegTime = cleanText(v) }},
	{"deposit", func(r MemberRecord) string { return formatMoneyField(r.Deposit) }, func(r *MemberRecord, v string) { r.Deposit = parseFloatLoose(v) }},
	{"actualWithdraw", func(r MemberRecord) string { return formatMoneyField(r.ActualWithdraw) }, func(r *MemberRecord, v string) { r.ActualWithdraw = parseFloatLoose(v) }},
	{"balance", func(r MemberRecord) string { return formatMoneyField(r.Balance) }, func(r *MemberRecord, v string) { r.Balance = parseFloatLoose(v) }},
	{"basePosition", func(r MemberRecord) string { return formatMoneyField(r.BasePosition) }, func(r *MemberRecord, v string) { r.BasePosition = parseFloatLoose(v) }},
	{"rawWithdraw", func(r MemberRecord) string { return formatMoneyField(r.RawWithdraw) }, func(r *MemberRecord, v string) { r.RawWithdraw = parseFloatLoose(v) }},
	{"totalAssets", func(r MemberRecord) string { return formatMoneyField(r.TotalAssets) }, func(r *MemberRecord, v string) { r.TotalAssets = parseFloatLoose(v) }},
	{"note", func(r MemberRecord) string { return r.Note }, func(r *MemberRecord, v string) { r.Note = cleanText(v) }},
	{"firstDepositTime", func(r MemberRecord) string { return r.FirstDepositTime }, func(r *MemberRecord, v string) { r.FirstDepositTime = cleanText(v) }},
	{"lastLoginTime", func(r MemberRecord) string { return r.LastLoginTime }, func(r *MemberRecord, v string) { r.LastLoginTime = cleanText(v) }},
}

func ComputeThreeWayMerge(baseList, localList, remoteList []MemberRecord) ThreeWayMergeResult {
	baseNorm := normalizeRecords(baseList)
	localNorm := normalizeRecords(localList)
	remoteNorm := normalizeRecords(remoteList)

	baseMap := make(map[string]MemberRecord, len(baseNorm))
	for _, r := range baseNorm {
		baseMap[r.Phone] = r
	}
	remoteMap := make(map[string]MemberRecord, len(remoteNorm))
	for _, r := range remoteNorm {
		remoteMap[r.Phone] = r
	}

	res := ThreeWayMergeResult{
		Ok:            true,
		Conflicts:     make([]MergeConflictItem, 0),
		MergedRecords: make([]MemberRecord, 0, len(localNorm)+len(remoteNorm)),
		RemoteRecords: remoteNorm,
	}

	seen := make(map[string]bool)
	for _, loc := range localNorm {
		seen[loc.Phone] = true
		rem, hasRem := remoteMap[loc.Phone]
		base, hasBase := baseMap[loc.Phone]
		if !hasRem {
			res.MergedRecords = append(res.MergedRecords, loc)
			res.PreservedLocal++
			continue
		}
		merged := loc
		for _, f := range mergeFields {
			lVal := f.get(loc)
			rVal := f.get(rem)
			if lVal == rVal {
				continue
			}
			bVal := ""
			if hasBase {
				bVal = f.get(base)
			}
			// Always preserve manual Name/ID/Note/Parent when only local changed or remote is blank
			if hasBase && lVal == bVal && rVal != bVal {
				f.set(&merged, rVal)
				res.AutoUpdated++
			} else if hasBase && rVal == bVal && lVal != bVal {
				res.PreservedLocal++
			} else if !hasBase && (lVal == "" || lVal == "0.00") && (rVal != "" && rVal != "0.00") {
				f.set(&merged, rVal)
				res.AutoUpdated++
			} else if !hasBase && (rVal == "" || rVal == "0.00") && (lVal != "" && lVal != "0.00") {
				res.PreservedLocal++
			} else if !hasBase && (f.name == "parent" || f.name == "name" || f.name == "id" || f.name == "note") {
				// Preserve local manual hierarchy & profile by default when no prior baseline exists
				res.PreservedLocal++
			} else {
				res.Conflicts = append(res.Conflicts, MergeConflictItem{
					Phone:       loc.Phone,
					Field:       f.name,
					BaseValue:   bVal,
					LocalValue:  lVal,
					RemoteValue: rVal,
				})
			}
		}
		res.MergedRecords = append(res.MergedRecords, merged)
	}

	for _, rem := range remoteNorm {
		if seen[rem.Phone] {
			continue
		}
		res.MergedRecords = append(res.MergedRecords, rem)
		res.AutoAdded++
	}
	return res
}

func PullAndThreeWayMerge(localRecords []MemberRecord, cfg AppConfig, cfgDir string, apiBase string) ThreeWayMergeResult {
	repo := strings.Trim(strings.TrimSpace(cfg.DataRepo), "/")
	if repo == "" || !strings.Contains(repo, "/") {
		return ThreeWayMergeResult{Ok: false, Message: "未配置私有源表格仓库"}
	}
	base := strings.TrimRight(strings.TrimSpace(apiBase), "/")
	if base == "" {
		base = defaultGithubApiBase
	}
	dataPath := strings.TrimLeft(strings.TrimSpace(cfg.GithubDataPath), "/")
	if dataPath == "" {
		dataPath = "data/latest.xlsx"
	}

	contentURL := fmt.Sprintf("%s/repos/%s/contents/%s", base, repo, dataPath)
	body, code, err := githubHttpGet(contentURL, cfg.GithubToken, "application/vnd.github+json")
	if err != nil {
		return ThreeWayMergeResult{Ok: false, Message: fmt.Sprintf("连接 GitHub 失败：%v", err)}
	}
	if code != 200 {
		return ThreeWayMergeResult{Ok: false, Message: fmt.Sprintf("拉取私有源表格失败（HTTP %d，请确认已配置只读 PAT Token）", code)}
	}

	var meta struct {
		SHA         string `json:"sha"`
		Content     string `json:"content"`
		Encoding    string `json:"encoding"`
		DownloadURL string `json:"download_url"`
	}
	if err := json.Unmarshal(body, &meta); err != nil {
		return ThreeWayMergeResult{Ok: false, Message: fmt.Sprintf("解析 GitHub 返回失败：%v", err)}
	}

	var xlsxBytes []byte
	if meta.Encoding == "base64" && strings.TrimSpace(meta.Content) != "" {
		cleanB64 := strings.ReplaceAll(strings.ReplaceAll(meta.Content, "\n", ""), "\r", "")
		dec, err := base64.StdEncoding.DecodeString(cleanB64)
		if err != nil {
			return ThreeWayMergeResult{Ok: false, Message: fmt.Sprintf("解码源表格失败：%v", err)}
		}
		xlsxBytes = dec
	} else if meta.DownloadURL != "" {
		dlBytes, dlCode, dlErr := githubHttpGet(meta.DownloadURL, cfg.GithubToken, "application/octet-stream")
		if dlErr != nil || dlCode != 200 {
			return ThreeWayMergeResult{Ok: false, Message: fmt.Sprintf("下载源表格文件失败（HTTP %d）", dlCode)}
		}
		xlsxBytes = dlBytes
	} else {
		rawBytes, rCode, rErr := githubHttpGet(contentURL, cfg.GithubToken, "application/vnd.github.raw+json")
		if rErr != nil || rCode != 200 {
			return ThreeWayMergeResult{Ok: false, Message: fmt.Sprintf("获取源表格原始内容失败（HTTP %d）", rCode)}
		}
		xlsxBytes = rawBytes
	}

	remoteRecords, err := ReadXlsxRecords(xlsxBytes)
	if err != nil {
		return ThreeWayMergeResult{Ok: false, Message: fmt.Sprintf("解析云端 Excel 失败：%v", err)}
	}

	var baseRecords []MemberRecord
	if snap, err := loadBaseSnapshot(cfgDir); err == nil && snap != nil {
		baseRecords = snap.Records
	}

	res := ComputeThreeWayMerge(baseRecords, localRecords, remoteRecords)
	res.RemoteSha = meta.SHA
	return res
}
