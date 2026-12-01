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

func TestCollabHubRestorePatchCycleBlockingAndBatchReparent(t *testing.T) {
	hub := newCollabHub()
	info, err := hub.Start("127.0.0.1:0", "CYCKEY", []MemberRecord{
		{Phone: "13800001001", Parent: "代理01A线", Name: "大队长", Deposit: 10000},
		{Phone: "13800001002", Parent: "13800001001", Name: "副队长", Deposit: 5000},
		{Phone: "13800001003", Parent: "13800001002", Name: "队员", Deposit: 2000},
		{Phone: "13800001004", Parent: "代理05B线", Name: "B线头", Deposit: 3000},
	}, "")
	if err != nil {
		t.Fatalf("hub start failed: %v", err)
	}
	defer hub.Stop()
	baseURL := info["localUrl"].(string)

	postOp := func(body map[string]any) map[string]any {
		body["key"] = "CYCKEY"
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

	cycRes := postOp(map[string]any{
		"action":   "restorePatch",
		"clientId": "A",
		"opLabel":  "非法环路移动",
		"upsertRecords": []MemberRecord{
			{Phone: "13800001001", Parent: "13800001003", Name: "大队长", Deposit: 10000},
		},
	})
	if ok, _ := cycRes["ok"].(bool); ok || cycRes["errorCode"] != "CYCLE_DETECTED" {
		t.Fatalf("expected CYCLE_DETECTED, got %+v", cycRes)
	}

	okRes := postOp(map[string]any{
		"action":   "restorePatch",
		"clientId": "A",
		"opLabel":  "批量移动分支",
		"upsertRecords": []MemberRecord{
			{Phone: "13800001002", Parent: "13800001004", Name: "副队长", Deposit: 5000},
		},
	})
	if ok, _ := okRes["ok"].(bool); !ok {
		t.Fatalf("expected valid batch reparent ok, got %+v", okRes)
	}
}

func TestBootstrapEmbeddedWorkspaceAndGeoIPCacheSynthetic(t *testing.T) {
	tmp := t.TempDir()
	geoCalls := 0
	mockGeo := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		geoCalls++
		var ips []string
		_ = json.NewDecoder(r.Body).Decode(&ips)
		out := []geoBatchItem{}
		for _, ip := range ips {
			switch ip {
			case "1.1.1.1":
				out = append(out, geoBatchItem{Status: "success", Country: "中国", CountryCode: "CN", RegionName: "江苏省", City: "南京市", Query: ip})
			case "2606:4700:4700::1111":
				out = append(out, geoBatchItem{Status: "success", Country: "中国", CountryCode: "CN", RegionName: "北京市", City: "北京", Query: ip})
			case "8.8.8.8":
				out = append(out, geoBatchItem{Status: "success", Country: "美国", CountryCode: "US", RegionName: "California", City: "Mountain View", Query: ip})
			}
		}
		_ = json.NewEncoder(w).Encode(out)
	}))
	defer mockGeo.Close()

	srv := newDesktopServer(tmp, "", tmp, "", true)
	srv.geoApiEndpoint = mockGeo.URL
	ts := httptest.NewServer(srv.routes())
	defer ts.Close()

	bPayload, _ := json.Marshal(map[string]any{
		"records": []MemberRecord{
			{Phone: "13800009001", Parent: "代理01A线", Deposit: 5000, Note: "[#teal:📍江苏·南京]"},
			{Phone: "13800009002", Parent: "13800009001", Deposit: 2000, Note: "[#blue:📌北京]"},
		},
	})
	resp, err := http.Post(ts.URL+"/api/doc/bootstrap-embedded", "application/json", bytes.NewReader(bPayload))
	if err != nil {
		t.Fatalf("bootstrap request failed: %v", err)
	}
	var bOut map[string]any
	_ = json.NewDecoder(resp.Body).Decode(&bOut)
	resp.Body.Close()
	if ok, _ := bOut["ok"].(bool); !ok || bOut["created"] != true {
		t.Fatalf("bootstrap failed: %+v", bOut)
	}
	cfg := loadAppConfig(tmp)
	if cfg.LastDocPath == "" || !strings.HasSuffix(cfg.LastDocPath, "local_workspace.xlsx") {
		t.Fatalf("expected LastDocPath bound to local_workspace.xlsx, got %q", cfg.LastDocPath)
	}
	reloaded, err := ReadDocumentFile(cfg.LastDocPath)
	if err != nil || len(reloaded) != 2 || reloaded[1].Note != "[#blue:📌北京]" {
		t.Fatalf("reloaded local_workspace.xlsx mismatch: len=%d err=%v", len(reloaded), err)
	}

	gPayload, _ := json.Marshal(map[string]any{
		"ips": []string{"1.1.1.1", "2606:4700:4700::1111", "8.8.8.8", "192.168.1.1"},
	})
	gResp1, err := http.Post(ts.URL+"/api/geo/resolve-ips", "application/json", bytes.NewReader(gPayload))
	if err != nil {
		t.Fatalf("geo resolve 1 failed: %v", err)
	}
	var gOut1 struct {
		Ok             bool              `json:"ok"`
		Regions        map[string]string `json:"regions"`
		CachedHits     int               `json:"cachedHits"`
		RemoteResolved int               `json:"remoteResolved"`
	}
	_ = json.NewDecoder(gResp1.Body).Decode(&gOut1)
	gResp1.Body.Close()
	if !gOut1.Ok || gOut1.Regions["1.1.1.1"] != "江苏·南京" || gOut1.Regions["2606:4700:4700::1111"] != "北京" || gOut1.Regions["8.8.8.8"] != "美国" {
		t.Fatalf("unexpected geo regions: %+v", gOut1)
	}
	if _, hasPrivate := gOut1.Regions["192.168.1.1"]; hasPrivate {
		t.Fatalf("private LAN IP should not be resolved")
	}

	gResp2, _ := http.Post(ts.URL+"/api/geo/resolve-ips", "application/json", bytes.NewReader(gPayload))
	var gOut2 struct {
		Ok         bool `json:"ok"`
		CachedHits int  `json:"cachedHits"`
	}
	_ = json.NewDecoder(gResp2.Body).Decode(&gOut2)
	gResp2.Body.Close()
	if geoCalls != 1 || gOut2.CachedHits != 3 {
		t.Fatalf("expected 1 remote batch call and 3 disk cache hits, got calls=%d hits=%d", geoCalls, gOut2.CachedHits)
	}
}

func TestSelfUpdateRecoverySurvivesDoubleRestartAndManualLaunch(t *testing.T) {
	fakeExe := append([]byte("MZ"), bytes.Repeat([]byte("V122"), 256)...)
	sum := sha256.Sum256(fakeExe)
	fakeSha := hex.EncodeToString(sum[:])
	dlSrv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		w.WriteHeader(http.StatusOK)
		_, _ = w.Write(fakeExe)
	}))
	defer dlSrv.Close()

	cfgDir1 := t.TempDir()
	diskFile := filepath.Join(cfgDir1, "team_disk.xlsx")
	origDiskRecs := []MemberRecord{
		{Phone: "13800001101", Parent: "代理01A线", Name: "原名老张", Deposit: 10000},
	}
	if err := WriteDocumentFile(diskFile, origDiskRecs); err != nil {
		t.Fatalf("write orig disk file failed: %v", err)
	}
	editedUnsaved := []MemberRecord{
		{Phone: "13800001101", Parent: "代理01A线", Name: "未保存新名张总", Deposit: 18888, Note: "[#blue:📌江苏·南京]"},
		{Phone: "13800001102", Parent: "13800001101", Name: "新加未保存下级", Deposit: 5000},
	}
	cfg1 := loadAppConfig(cfgDir1)
	if err := PerformSelfUpdateWithProgress(SelfUpdateRequest{
		DownloadUrl:    dlSrv.URL + "/app.exe",
		SHA256:         fakeSha,
		TargetVersion:  "v1.2.2",
		UnsavedRecords: editedUnsaved,
		IsDocDirty:     true,
		DocFilePath:    diskFile,
		DocFileName:    "team_disk.xlsx",
	}, cfg1, cfgDir1, true, nil); err != nil {
		t.Fatalf("scenario 1 self-update failed: %v", err)
	}

	s1 := newDesktopServer(cfgDir1, "", cfgDir1, "", true)
	s1.loadInitialDocument("")
	if len(s1.records) != 2 || s1.records[0].Name != "未保存新名张总" || !s1.isDirty || !s1.hasPendingRecovery {
		t.Fatalf("restart #1 failed to recover dirty edits: len=%d dirty=%v pend=%v", len(s1.records), s1.isDirty, s1.hasPendingRecovery)
	}
	s2 := newDesktopServer(cfgDir1, "", cfgDir1, "", true)
	s2.loadInitialDocument("")
	if len(s2.records) != 2 || s2.records[0].Name != "未保存新名张总" || !s2.isDirty || !s2.hasPendingRecovery {
		t.Fatalf("restart #2 lost unsaved edits: len=%d dirty=%v", len(s2.records), s2.isDirty)
	}
	ts2 := httptest.NewServer(s2.routes())
	saveBody, _ := json.Marshal(map[string]any{"filePath": diskFile, "records": s2.records})
	resp, err := http.Post(ts2.URL+"/api/save-file", "application/json", bytes.NewReader(saveBody))
	if err != nil {
		t.Fatalf("save-file failed: %v", err)
	}
	resp.Body.Close()
	ts2.Close()
	if _, err := os.Stat(filepath.Join(cfgDir1, "pending_recovery.json")); !os.IsNotExist(err) {
		t.Fatalf("expected pending_recovery.json cleared after Ctrl+S save")
	}

	cfgDir2 := t.TempDir()
	droppedRecs := []MemberRecord{
		{Phone: "13900002201", Parent: "代理02A线", Name: "拖放用户", Deposit: 9900},
	}
	if err := PerformSelfUpdateWithProgress(SelfUpdateRequest{
		DownloadUrl:    dlSrv.URL + "/app.exe",
		SHA256:         fakeSha,
		TargetVersion:  "v1.2.2",
		UnsavedRecords: droppedRecs,
		IsDocDirty:     false,
		DocFilePath:    "",
		DocFileName:    "拖入表.xlsx",
	}, loadAppConfig(cfgDir2), cfgDir2, true, nil); err != nil {
		t.Fatalf("scenario 2 self-update failed: %v", err)
	}
	d1 := newDesktopServer(cfgDir2, "", cfgDir2, "", true)
	d1.loadInitialDocument("")
	if len(d1.records) != 1 || d1.records[0].Name != "拖放用户" || d1.docFilePath == "" {
		t.Fatalf("drag-drop restart #1 lost data: len=%d path=%q", len(d1.records), d1.docFilePath)
	}
	d2 := newDesktopServer(cfgDir2, "", cfgDir2, "", true)
	d2.loadInitialDocument("")
	if len(d2.records) != 1 || d2.records[0].Name != "拖放用户" {
		t.Fatalf("drag-drop restart #2 dropped to blank welcome screen! len=%d", len(d2.records))
	}

	cfgDir3 := t.TempDir()
	existingFile := filepath.Join(cfgDir3, "existing_last.xlsx")
	if err := WriteDocumentFile(existingFile, origDiskRecs); err != nil {
		t.Fatalf("write existing file failed: %v", err)
	}
	cfg3 := loadAppConfig(cfgDir3)
	cfg3.LastDocPath = existingFile
	_ = saveAppConfig(cfgDir3, cfg3)
	if err := PerformSelfUpdateWithProgress(SelfUpdateRequest{
		DownloadUrl:    dlSrv.URL + "/app.exe",
		SHA256:         fakeSha,
		TargetVersion:  "v1.2.2",
		UnsavedRecords: []MemberRecord{},
		IsDocDirty:     false,
	}, cfg3, cfgDir3, true, nil); err != nil {
		t.Fatalf("scenario 3 self-update failed: %v", err)
	}
	if _, err := os.Stat(filepath.Join(cfgDir3, "pending_recovery.json")); !os.IsNotExist(err) {
		t.Fatalf("empty-screen update must NOT create pending_recovery.json")
	}
	e1 := newDesktopServer(cfgDir3, "", cfgDir3, "", true)
	e1.loadInitialDocument("")
	if len(e1.records) != 1 || e1.records[0].Name != "原名老张" {
		t.Fatalf("empty-screen update masked existing LastDocPath! len=%d", len(e1.records))
	}
}

func TestWebServerAuthAndCrossClientSync(t *testing.T) {
	dataDir := t.TempDir()
	masterPath := filepath.Join(dataDir, "master.xlsx")
	initRecs := []MemberRecord{
		{Phone: "13800008801", Parent: "代理01A线", Name: "初始老大", Deposit: 20000, Note: "[#teal:📍江苏·南京]"},
		{Phone: "13800008802", Parent: "13800008801", Name: "初始队员", Deposit: 5000},
	}
	if err := WriteDocumentFile(masterPath, initRecs); err != nil {
		t.Fatalf("write initial master.xlsx failed: %v", err)
	}
	secretKey := "TestStrongKey_2026_XYZ"
	ws := newWebHubServer(dataDir, masterPath, secretKey, "http://example.test:18888", "", initRecs)
	ts := httptest.NewServer(ws.routes())
	defer ts.Close()

	// 1. Unauthenticated `/` returns login page with ZERO customer phones leaked
	resp, err := http.Get(ts.URL + "/")
	if err != nil {
		t.Fatalf("GET / failed: %v", err)
	}
	bodyBytes, _ := io.ReadAll(resp.Body)
	resp.Body.Close()
	if !strings.Contains(string(bodyBytes), "团队访问口令") || strings.Contains(string(bodyBytes), "13800008801") {
		t.Fatalf("unauthenticated / must show login gate with zero customer PII")
	}

	// 2. Unauthenticated APIs MUST return 401 Unauthorized
	for _, ep := range []struct{ method, path string }{
		{"GET", "/api/export-xlsx"},
		{"GET", "/api/server/invite-info"},
		{"GET", "/api/backups/list"},
		{"GET", "/collab/events?clientId=x"},
	} {
		req, _ := http.NewRequest(ep.method, ts.URL+ep.path, nil)
		r, err := http.DefaultClient.Do(req)
		if err != nil {
			t.Fatalf("req %s failed: %v", ep.path, err)
		}
		r.Body.Close()
		if r.StatusCode != http.StatusUnauthorized {
			t.Fatalf("expected 401 for unauthenticated %s, got %d", ep.path, r.StatusCode)
		}
	}

	// 3. Login with valid password -> receives HttpOnly mht_session cookie
	loginBody, _ := json.Marshal(map[string]string{"password": secretKey, "nickname": "张总"})
	lResp, err := http.Post(ts.URL+"/auth/login", "application/json", bytes.NewReader(loginBody))
	if err != nil {
		t.Fatalf("POST /auth/login failed: %v", err)
	}
	cookies := lResp.Cookies()
	lResp.Body.Close()
	if lResp.StatusCode != http.StatusOK || len(cookies) == 0 {
		t.Fatalf("expected 200 and session cookie, got %d cookies=%d", lResp.StatusCode, len(cookies))
	}
	var sessCookie *http.Cookie
	for _, c := range cookies {
		if c.Name == webSessionCookieName && c.HttpOnly {
			sessCookie = c
		}
	}
	if sessCookie == nil {
		t.Fatalf("missing HttpOnly mht_session cookie")
	}

	// 4. Web Cookie client mutates member via POST /collab/op -> Desktop EXE roomKey client sees update & master.xlsx persists!
	opPayload, _ := json.Marshal(map[string]any{
		"action":   "updateMember",
		"clientId": "web_1",
		"nickname": "张总",
		"payload":  MemberRecord{Phone: "13800008801", Parent: "代理01A线", Name: "网页端实时改名", Deposit: 25000, Note: "[#blue:📌广东·深圳]"},
	})
	opReq, _ := http.NewRequest("POST", ts.URL+"/collab/op", bytes.NewReader(opPayload))
	opReq.Header.Set("Content-Type", "application/json")
	opReq.AddCookie(sessCookie)
	opResp, err := http.DefaultClient.Do(opReq)
	if err != nil {
		t.Fatalf("web /collab/op failed: %v", err)
	}
	var opOut map[string]any
	_ = json.NewDecoder(opResp.Body).Decode(&opOut)
	opResp.Body.Close()
	if ok, _ := opOut["ok"].(bool); !ok {
		t.Fatalf("web mutation failed: %+v", opOut)
	}

	// Desktop EXE client authenticates ONLY with roomKey (no cookie) and pulls live state!
	pullPayload, _ := json.Marshal(map[string]any{"action": "pull", "key": secretKey, "clientId": "exe_1", "nickname": "王姐"})
	pullResp, err := http.Post(ts.URL+"/collab/op", "application/json", bytes.NewReader(pullPayload))
	if err != nil {
		t.Fatalf("desktop pull failed: %v", err)
	}
	var pullOut struct {
		Ok      bool           `json:"ok"`
		Records []MemberRecord `json:"records"`
	}
	_ = json.NewDecoder(pullResp.Body).Decode(&pullOut)
	pullResp.Body.Close()
	if !pullOut.Ok || len(pullOut.Records) != 2 || pullOut.Records[0].Name != "网页端实时改名" {
		t.Fatalf("desktop client did not receive web mutation: %+v", pullOut)
	}

	// Verify master.xlsx on disk persisted the mutation & survives full server restart!
	reloaded, err := ReadDocumentFile(masterPath)
	if err != nil || len(reloaded) != 2 || reloaded[0].Name != "网页端实时改名" || reloaded[0].Note != "[#blue:📌广东·深圳]" {
		t.Fatalf("master.xlsx did not persist mutation: err=%v recs=%+v", err, reloaded)
	}

	// Verify authenticated /api/export-xlsx returns valid 5-sheet Excel with edited name
	expReq, _ := http.NewRequest("GET", ts.URL+"/api/export-xlsx", nil)
	expReq.AddCookie(sessCookie)
	expResp, err := http.DefaultClient.Do(expReq)
	if err != nil {
		t.Fatalf("export-xlsx failed: %v", err)
	}
	expBytes, _ := io.ReadAll(expResp.Body)
	expResp.Body.Close()
	if expResp.StatusCode != http.StatusOK {
		t.Fatalf("export-xlsx status=%d", expResp.StatusCode)
	}
	expRecs, err := ReadXlsxRecords(expBytes)
	if err != nil || len(expRecs) != 2 || expRecs[0].Name != "网页端实时改名" {
		t.Fatalf("exported xlsx content mismatch: err=%v recs=%+v", err, expRecs)
	}
}

func buildSyntheticBackendExportXlsx(t *testing.T) []byte {
	t.Helper()
	var buf bytes.Buffer
	zw := zip.NewWriter(&buf)
	writeEntry := func(name, content string) {
		w, err := zw.Create(name)
		if err != nil {
			t.Fatalf("zip create %s: %v", name, err)
		}
		_, _ = w.Write([]byte(content))
	}
	writeEntry("[Content_Types].xml", `<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
  <Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
</Types>`)
	writeEntry("_rels/.rels", `<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>`)
	writeEntry("xl/workbook.xml", `<?xml version="1.0" encoding="UTF-8"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <sheets><sheet name="用户数据" sheetId="1" r:id="rId1"/></sheets>
</workbook>`)
	writeEntry("xl/_rels/workbook.xml.rels", `<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
</Relationships>`)
	writeEntry("xl/worksheets/sheet1.xml", `<?xml version="1.0" encoding="UTF-8"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <sheetData>
    <row r="1">
      <c r="A1" t="inlineStr"><is><t>会员账号</t></is></c>
      <c r="B1" t="inlineStr"><is><t>上级账号</t></is></c>
      <c r="C1" t="inlineStr"><is><t>充值金额</t></is></c>
      <c r="D1" t="inlineStr"><is><t>最近登录IP</t></is></c>
    </row>
    <row r="2">
      <c r="A2" t="inlineStr"><is><t>13800009901</t></is></c>
      <c r="B2" t="inlineStr"><is><t>代理01A线</t></is></c>
      <c r="C2"><v>8888</v></c>
      <c r="D2" t="inlineStr"><is><t>114.219.79.216</t></is></c>
    </row>
  </sheetData>
</worksheet>`)
	if err := zw.Close(); err != nil {
		t.Fatalf("zip close: %v", err)
	}
	return buf.Bytes()
}

func TestInspectXlsxKindBackendVsMaster(t *testing.T) {
	// 1. 5-sheet master workbook -> isBackendExport == false
	masterRecs := []MemberRecord{
		{Phone: "13800009901", Parent: "代理01A线", Name: "已填姓名", Deposit: 5000, Note: "[#blue:📌江苏·南京] 核心队长"},
	}
	masterBytes, err := WriteCollabXlsx(masterRecs)
	if err != nil {
		t.Fatalf("WriteCollabXlsx failed: %v", err)
	}
	isBack, _, shName := InspectXlsxKind(masterBytes)
	if isBack || shName != "会员主表（多人编辑）" {
		t.Fatalf("expected 5-sheet master to be isBackendExport=false, got isBack=%v sheet=%q", isBack, shName)
	}

	// 2. Raw backend export (用户数据 + 会员账号 + 最近登录IP) -> isBackendExport == true, hasIPCol == true
	backendBytes := buildSyntheticBackendExportXlsx(t)
	isBack2, hasIP, shName2 := InspectXlsxKind(backendBytes)
	if !isBack2 || !hasIP || shName2 != "用户数据" {
		t.Fatalf("expected backend export detection, got isBack=%v hasIP=%v sheet=%q", isBack2, hasIP, shName2)
	}

	// 3. /api/open-file on populated workspace must intercept backend export instead of clobbering existing annotations!
	cfgDir := t.TempDir()
	backendPath := filepath.Join(cfgDir, "backend_export.xlsx")
	if err := os.WriteFile(backendPath, backendBytes, 0o600); err != nil {
		t.Fatalf("write backendPath: %v", err)
	}
	ds := newDesktopServer(cfgDir, "", cfgDir, backendPath, true)
	ds.mu.Lock()
	ds.records = masterRecs
	ds.docFileName = "master.xlsx"
	ds.mu.Unlock()

	ts := httptest.NewServer(ds.routes())
	defer ts.Close()

	resp, err := http.Post(ts.URL+"/api/open-file", "application/json", bytes.NewReader([]byte(`{"hasExisting":true}`)))
	if err != nil {
		t.Fatalf("POST /api/open-file failed: %v", err)
	}
	var out struct {
		Ok                      bool   `json:"ok"`
		InterceptAsBackendMerge bool   `json:"interceptAsBackendMerge"`
		FileName                string `json:"fileName"`
		FileBase64              string `json:"fileBase64"`
	}
	_ = json.NewDecoder(resp.Body).Decode(&out)
	resp.Body.Close()
	if !out.Ok || !out.InterceptAsBackendMerge || out.FileBase64 == "" {
		t.Fatalf("expected backend export interception, got %+v", out)
	}
	ds.mu.Lock()
	stillName := ds.records[0].Name
	ds.mu.Unlock()
	if stillName != "已填姓名" {
		t.Fatalf("existing workspace annotations were clobbered! name=%q", stillName)
	}
}

