package main

import (
	"archive/zip"
	"bytes"
	"crypto/sha256"
	"encoding/base64"
	"encoding/hex"
	"encoding/json"
	"io"
	"math"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func TestFiveSheetXlsxRoundTripSynthetic(t *testing.T) {
	recs := []MemberRecord{
		{Phone: "13800001001", Parent: "代理01A线", ID: "VIP01", Name: "张队长", RegTime: "2026-09-01 10:00:00", Deposit: 50000, ActualWithdraw: 12000, Balance: 8000, BasePosition: 25000, RawWithdraw: 12000, TotalAssets: 33000, Note: "核心"},
		{Phone: "13800001002", Parent: "13800001001", ID: "VIP02", Name: "李成员", RegTime: "2026-09-05 11:00:00", Deposit: 15000, ActualWithdraw: 2500, Balance: 4000, BasePosition: 10000, RawWithdraw: 2500, TotalAssets: 14000},
		{Phone: "13800001003", Parent: "13800001002", RegTime: "2026-10-01 12:00:00", Deposit: 8000, ActualWithdraw: 0, Balance: 8000, BasePosition: 0, RawWithdraw: 0, TotalAssets: 8000},
	}
	netCf := round2((50000 - 12000) + (15000 - 2500) + 8000)

	outBytes, err := WriteCollabXlsx(recs)
	if err != nil {
		t.Fatalf("WriteCollabXlsx failed: %v", err)
	}
	zr, err := zip.NewReader(bytes.NewReader(outBytes), int64(len(outBytes)))
	if err != nil {
		t.Fatalf("output xlsx is not valid zip: %v", err)
	}
	entryContents := map[string]string{}
	for _, f := range zr.File {
		rc, _ := f.Open()
		b, _ := io.ReadAll(rc)
		_ = rc.Close()
		entryContents[f.Name] = string(b)
	}
	wb := entryContents["xl/workbook.xml"]
	for _, sh := range []string{"会员主表（多人编辑）", "树状层级缩进视图", "团队战力诊断榜", "代理线汇总统计", "修改日志"} {
		if !strings.Contains(wb, sh) {
			t.Fatalf("missing sheet %q in workbook.xml", sh)
		}
	}
	if !strings.Contains(entryContents["xl/worksheets/sheet1.xml"], "<f>F2-G2</f>") {
		t.Fatalf("expected live cashflow formula F2-G2 in sheet1")
	}
	if !strings.Contains(entryContents["xl/worksheets/sheet4.xml"], "SUMIF(") {
		t.Fatalf("expected live SUMIF formula in sheet4")
	}
	recs2, err := ReadXlsxRecords(outBytes)
	if err != nil {
		t.Fatalf("round-trip ReadXlsxRecords failed: %v", err)
	}
	if len(recs2) != len(recs) {
		t.Fatalf("round-trip expected %d members, got %d", len(recs), len(recs2))
	}
	var totalDep2, totalAwd2 float64
	for _, r := range recs2 {
		totalDep2 += r.Deposit
		totalAwd2 += r.ActualWithdraw
	}
	if math.Abs(round2(totalDep2-totalAwd2)-netCf) > 0.01 {
		t.Fatalf("round-trip cashflow drift: %.2f vs %.2f", round2(totalDep2-totalAwd2), netCf)
	}
}

func TestThreeWayMergeAndConflictDetection(t *testing.T) {
	base := []MemberRecord{
		{Phone: "13800000001", Parent: "代理01A线", Deposit: 1000, ActualWithdraw: 200, Name: "", Note: ""},
		{Phone: "13800000002", Parent: "13800000001", Deposit: 500, ActualWithdraw: 0, Name: "旧名"},
	}
	local := []MemberRecord{
		// Local filled Name & Note; also edited Deposit to 1500 (conflict with remote 2000!)
		{Phone: "13800000001", Parent: "代理01A线", Deposit: 1500, ActualWithdraw: 200, Name: "张队长", Note: "核心"},
		// Local unchanged on 13800000002 -> remote Deposit 900 should auto-update
		{Phone: "13800000002", Parent: "13800000001", Deposit: 500, ActualWithdraw: 0, Name: "旧名"},
		// Local newly added member via Tab shortcut -> must be preserved!
		{Phone: "13800000099", Parent: "13800000001", Deposit: 3000, ActualWithdraw: 0, Name: "本地新建"},
	}
	remote := []MemberRecord{
		// Remote updated Deposit to 2000 (conflicts with local 1500), Name/Note still blank
		{Phone: "13800000001", Parent: "代理01A线", Deposit: 2000, ActualWithdraw: 200, Name: "", Note: ""},
		// Remote updated Deposit to 900 (no local change -> auto-adopt)
		{Phone: "13800000002", Parent: "13800000001", Deposit: 900, ActualWithdraw: 0, Name: "旧名"},
		// Remote added new member 13800000003 -> auto-add
		{Phone: "13800000003", Parent: "13800000001", Deposit: 800, ActualWithdraw: 0, Name: "云端新人"},
	}

	res := ComputeThreeWayMerge(base, local, remote)
	if !res.Ok {
		t.Fatalf("merge not ok: %s", res.Message)
	}
	if res.AutoAdded != 1 {
		t.Fatalf("expected AutoAdded=1, got %d", res.AutoAdded)
	}
	if res.AutoUpdated != 1 {
		t.Fatalf("expected AutoUpdated=1, got %d", res.AutoUpdated)
	}
	if res.PreservedLocal < 3 {
		t.Fatalf("expected PreservedLocal>=3 (name, note, local new member), got %d", res.PreservedLocal)
	}
	if len(res.Conflicts) != 1 {
		t.Fatalf("expected exactly 1 conflict, got %d: %+v", len(res.Conflicts), res.Conflicts)
	}
	c := res.Conflicts[0]
	if c.Phone != "13800000001" || c.Field != "deposit" || c.BaseValue != "1000.00" || c.LocalValue != "1500.00" || c.RemoteValue != "2000.00" {
		t.Fatalf("unexpected conflict details: %+v", c)
	}

	byPhone := map[string]MemberRecord{}
	for _, r := range res.MergedRecords {
		byPhone[r.Phone] = r
	}
	if byPhone["13800000001"].Name != "张队长" || byPhone["13800000001"].Note != "核心" {
		t.Fatalf("local Name/Note were not preserved: %+v", byPhone["13800000001"])
	}
	if byPhone["13800000002"].Deposit != 900 {
		t.Fatalf("expected remote deposit 900 adopted, got %.2f", byPhone["13800000002"].Deposit)
	}
	if _, ok := byPhone["13800000099"]; !ok {
		t.Fatalf("local-only member 13800000099 was lost!")
	}
	if _, ok := byPhone["13800000003"]; !ok {
		t.Fatalf("remote new member 13800000003 was not added!")
	}
}

func TestMockGithubCheckSelfUpdateAndPullData(t *testing.T) {
	fakeExe := append([]byte("MZ"), bytes.Repeat([]byte("A"), 256)...)
	exeSum := sha256.Sum256(fakeExe)
	exeShaHex := hex.EncodeToString(exeSum[:])

	remoteRecs := []MemberRecord{
		{Phone: "13900000001", Parent: "代理01A线", Deposit: 5000, ActualWithdraw: 1000, Name: "云端王总"},
	}
	remoteXlsx, err := WriteCollabXlsx(remoteRecs)
	if err != nil {
		t.Fatalf("WriteCollabXlsx failed: %v", err)
	}
	remoteXlsxB64 := base64.StdEncoding.EncodeToString(remoteXlsx)

	var srvURL string
	mockGH := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		switch r.URL.Path {
		case "/repos/owner/private-repo/releases/latest":
			_ = json.NewEncoder(w).Encode(map[string]any{
				"tag_name": "v2.0.0",
				"body":     "测试新版发布",
				"assets": []map[string]any{
					{"name": "会员层级树状图.exe", "url": srvURL + "/assets/app.exe"},
					{"name": "SHA256SUMS.txt", "url": srvURL + "/assets/SHA256SUMS.txt"},
				},
			})
		case "/assets/app.exe":
			_, _ = w.Write(fakeExe)
		case "/assets/SHA256SUMS.txt":
			_, _ = w.Write([]byte(exeShaHex + "  会员层级树状图.exe\n"))
		case "/repos/owner/private-repo/contents/data/latest.xlsx":
			_ = json.NewEncoder(w).Encode(map[string]any{
				"sha":      "abcdef1234567890",
				"path":     "data/latest.xlsx",
				"encoding": "base64",
				"content":  remoteXlsxB64,
			})
		default:
			http.NotFound(w, r)
		}
	}))
	defer mockGH.Close()
	srvURL = mockGH.URL

	cfgDir := t.TempDir()
	cfg := AppConfig{
		AppUpdateRepo:  "owner/public-app-repo",
		DataRepo:       "owner/private-repo",
		GithubToken:    "ghp_test_token",
		GithubDataPath: "data/latest.xlsx",
		LastDataSha:    "oldsha000",
	}
	// Make mock serve public-app-repo too by setting AppUpdateRepo to owner/private-repo for this test
	cfg.AppUpdateRepo = "owner/private-repo"

	chk := CheckGithubUpdates(cfg, srvURL)
	if !chk.Ok || !chk.AppUpdate.HasUpdate || chk.AppUpdate.LatestVersion != "v2.0.0" {
		t.Fatalf("expected app update v2.0.0, got %+v", chk)
	}
	if chk.AppUpdate.SHA256 != exeShaHex {
		t.Fatalf("expected sha %s, got %s", exeShaHex, chk.AppUpdate.SHA256)
	}
	if !chk.DataUpdate.HasUpdate || chk.DataUpdate.RemoteSha != "abcdef1234567890" {
		t.Fatalf("expected data update detected, got %+v", chk.DataUpdate)
	}

	// Self-update rejects tampered SHA-256
	err = PerformSelfUpdate(SelfUpdateRequest{
		DownloadUrl:    chk.AppUpdate.DownloadUrl,
		SHA256:         strings.Repeat("0", 64),
		UnsavedRecords: remoteRecs,
		IsDocDirty:     true,
		DocFileName:    "draft.xlsx",
	}, cfg, cfgDir, true)
	if err == nil || !strings.Contains(err.Error(), "SHA-256") {
		t.Fatalf("expected SHA-256 mismatch error, got %v", err)
	}

	// Self-update succeeds with valid SHA-256, tracks progress, creates permanent backup & persists pending_recovery.json
	tracker := &UpdateProgressTracker{}
	err = PerformSelfUpdateWithProgress(SelfUpdateRequest{
		DownloadUrl:    chk.AppUpdate.DownloadUrl,
		SHA256:         exeShaHex,
		UnsavedRecords: remoteRecs,
		IsDocDirty:     true,
		DocFileName:    "unsaved_work.xlsx",
	}, cfg, cfgDir, true, tracker)
	if err != nil {
		t.Fatalf("expected self-update success, got %v", err)
	}
	if p := tracker.Get(); !p.Done || p.Percent != 100 {
		t.Fatalf("expected progress 100%% done, got %+v", p)
	}
	backups := listBackups(cfgDir)
	if len(backups) == 0 {
		t.Fatalf("expected automatic pre_update backup created")
	}
	restoredSnap, err := loadBackupByName(cfgDir, backups[0].Name)
	if err != nil || len(restoredSnap.Records) != 1 {
		t.Fatalf("backup restore failed: %+v, err=%v", restoredSnap, err)
	}
	recov, err := consumePendingRecovery(cfgDir)
	if err != nil || recov == nil || !recov.IsDirty || len(recov.Records) != 1 || recov.DocFileName != "unsaved_work.xlsx" {
		t.Fatalf("pending recovery mismatch: %+v, err=%v", recov, err)
	}

	// Pull data & 3-way merge via mock GitHub Contents API
	pullRes := PullAndThreeWayMerge([]MemberRecord{
		{Phone: "13900000001", Parent: "代理01A线", Deposit: 3000, ActualWithdraw: 1000, Name: "本地改名"},
	}, cfg, cfgDir, srvURL)
	if !pullRes.Ok || len(pullRes.Conflicts) < 1 {
		t.Fatalf("expected conflict on 13900000001, got %+v", pullRes)
	}
}

func TestS3RedirectStripsAuthorizationHeaderAndSplitPublicRepo(t *testing.T) {
	fakeExe := append([]byte("MZ"), bytes.Repeat([]byte("Z"), 2048)...)
	s3SawAuth := false
	// Distinct host (different port) simulating objects.githubusercontent.com S3 redirect
	s3Srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.Header.Get("Authorization") != "" {
			s3SawAuth = true
			http.Error(w, "Only one auth mechanism allowed", http.StatusBadRequest)
			return
		}
		w.Header().Set("Content-Length", "2050")
		_, _ = w.Write(fakeExe)
	}))
	defer s3Srv.Close()

	apiSrv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		switch r.URL.Path {
		case "/repos/pub/app/releases/latest":
			// Public repo requires NO Authorization header!
			_ = json.NewEncoder(w).Encode(map[string]any{
				"tag_name": "v2.5.0",
				"body":     "公开零数据新版",
				"assets": []map[string]any{
					{"name": "MemberHierarchyTree-win64.exe", "browser_download_url": s3Srv.URL + "/signed/exe"},
				},
			})
		case "/repos/priv/data/contents/data/latest.xlsx":
			if r.Header.Get("Authorization") == "" {
				http.Error(w, "not found", http.StatusNotFound)
				return
			}
		case "/redirect-to-s3":
			http.Redirect(w, r, s3Srv.URL+"/signed/exe", http.StatusFound)
		default:
			http.NotFound(w, r)
		}
	}))
	defer apiSrv.Close()

	// 1. Verify cross-host redirect strips Authorization header cleanly
	bin, code, err := githubDownloadWithProgress(apiSrv.URL+"/redirect-to-s3", "ghp_secret", "application/octet-stream", 10_000_000_000, nil)
	if err != nil || code != 200 || len(bin) != len(fakeExe) {
		t.Fatalf("redirect download failed: code=%d len=%d err=%v", code, len(bin), err)
	}
	if s3SawAuth {
		t.Fatalf("Authorization header leaked onto cross-host S3 redirect!")
	}

	// 2. Split repos with NO token: public AppUpdate succeeds AND private DataAuthStatus reports needs_token (never fake up-to-date!)
	cfg := AppConfig{AppUpdateRepo: "pub/app", DataRepo: "priv/data", GithubToken: ""}
	chk := CheckGithubUpdates(cfg, apiSrv.URL)
	if !chk.AppUpdate.HasUpdate || chk.AppUpdate.LatestVersion != "v2.5.0" {
		t.Fatalf("expected public app update without token, got %+v", chk)
	}
	if chk.DataAuthStatus != "needs_token" {
		t.Fatalf("expected DataAuthStatus=needs_token when private data repo lacks token, got %q", chk.DataAuthStatus)
	}
}

func TestCollabHubRealtimeAndBranchScopedUndo(t *testing.T) {
	hub := newCollabHub()
	info, err := hub.Start("127.0.0.1:0", "ROOM99", []MemberRecord{
		{Phone: "13800000001", Parent: "代理01A线", Name: "张总", Deposit: 10000},
		{Phone: "13800000002", Parent: "13800000001", Name: "小李", Deposit: 5000},
		{Phone: "13800000003", Parent: "代理05B线", Name: "王姐", Deposit: 3000},
	}, "")
	if err != nil {
		t.Fatalf("hub start failed: %v", err)
	}
	defer hub.Stop()
	baseURL := info["localUrl"].(string)

	postOp := func(body map[string]any) map[string]any {
		body["key"] = "ROOM99"
		b, _ := json.Marshal(body)
		resp, err := http.Post(baseURL+"/collab/op", "application/json", bytes.NewReader(b))
		if err != nil {
			t.Fatalf("postOp failed: %v", err)
		}
		defer resp.Body.Close()
		var out map[string]any
		_ = json.NewDecoder(resp.Body).Decode(&out)
		return out
	}

	// Colleague A deletes 13800000002
	delRes := postOp(map[string]any{"action": "deleteMember", "phone": "13800000002", "childStrategy": "reparent", "clientId": "A", "nickname": "张总"})
	if ok, _ := delRes["ok"].(bool); !ok {
		t.Fatalf("deleteMember failed: %+v", delRes)
	}
	// Colleague B concurrently updates 13800000003
	updRes := postOp(map[string]any{
		"action":   "updateMember",
		"clientId": "B",
		"nickname": "王姐",
		"payload":  MemberRecord{Phone: "13800000003", Parent: "代理05B线", Name: "王姐已更新", Deposit: 8888},
	})
	if ok, _ := updRes["ok"].(bool); !ok {
		t.Fatalf("updateMember failed: %+v", updRes)
	}
	// Colleague A clicks Undo -> branch-scoped restorePatch restores 13800000002 WITHOUT touching 13800000003!
	undoRes := postOp(map[string]any{
		"action":        "restorePatch",
		"clientId":      "A",
		"nickname":      "张总",
		"opLabel":       "撤销删除 13800000002",
		"upsertRecords": []MemberRecord{{Phone: "13800000002", Parent: "13800000001", Name: "小李", Deposit: 5000}},
		"deletePhones":  []string{},
	})
	if ok, _ := undoRes["ok"].(bool); !ok {
		t.Fatalf("restorePatch failed: %+v", undoRes)
	}
	pullRes := postOp(map[string]any{"action": "pull"})
	rawRecs, _ := json.Marshal(pullRes["records"])
	var recs []MemberRecord
	_ = json.Unmarshal(rawRecs, &recs)
	if len(recs) != 3 {
		t.Fatalf("expected 3 records after undo, got %d", len(recs))
	}
	byP := map[string]MemberRecord{}
	for _, r := range recs {
		byP[r.Phone] = r
	}
	if byP["13800000002"].Deposit != 5000 || byP["13800000003"].Deposit != 8888 || byP["13800000003"].Name != "王姐已更新" {
		t.Fatalf("branch-scoped undo violated concurrent edit preservation: %+v", byP)
	}
}

func TestGoogleSheetsSyncMock(t *testing.T) {
	mockGAS := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		var body map[string]any
		_ = json.NewDecoder(r.Body).Decode(&body)
		if body["syncKey"] != "secret123" {
			_ = json.NewEncoder(w).Encode(map[string]any{"ok": false, "message": "口令错误"})
			return
		}
		_ = json.NewEncoder(w).Encode(map[string]any{"ok": true, "version": 42, "totalMembers": 1061})
	}))
	defer mockGAS.Close()

	cfg := AppConfig{GsheetUrl: mockGAS.URL, GsheetSyncKey: "secret123"}
	res := SyncWithGoogleSheets(cfg, GSheetSyncRequest{Action: "ping"})
	if ok, _ := res["ok"].(bool); !ok {
		t.Fatalf("expected ok ping, got %+v", res)
	}
}

func TestManualSaveAsDoesNotOverwriteOriginal(t *testing.T) {
	tmp := t.TempDir()
	origPath := filepath.Join(tmp, "original.json")
	origRecs := []MemberRecord{{Phone: "13700000001", Parent: "代理01A线", Deposit: 100}}
	if err := WriteDocumentFile(origPath, origRecs); err != nil {
		t.Fatalf("write orig failed: %v", err)
	}
	origBytes, _ := os.ReadFile(origPath)

	outDir := filepath.Join(tmp, "saved")
	srv := newDesktopServer(tmp, "", outDir, origPath, true)
	ts := httptest.NewServer(srv.routes())
	defer ts.Close()

	// Save As new xlsx
	payload, _ := json.Marshal(map[string]any{
		"suggestedName": "edited_copy.xlsx",
		"records":       []MemberRecord{{Phone: "13700000001", Parent: "代理01A线", Deposit: 9999}},
	})
	resp, err := http.Post(ts.URL+"/api/save-as", "application/json", bytes.NewReader(payload))
	if err != nil {
		t.Fatalf("save-as request failed: %v", err)
	}
	defer resp.Body.Close()
	var out map[string]any
	_ = json.NewDecoder(resp.Body).Decode(&out)
	if ok, _ := out["ok"].(bool); !ok {
		t.Fatalf("save-as failed: %+v", out)
	}

	// Original file completely untouched
	origAfter, _ := os.ReadFile(origPath)
	if !bytes.Equal(origBytes, origAfter) {
		t.Fatalf("original file was mutated by save-as!")
	}
}
