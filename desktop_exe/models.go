package main

import (
	"fmt"
	"math"
	"regexp"
	"sort"
	"strconv"
	"strings"
	"time"
)

var (
	AppVersion            = "v1.2.5"
	InitialDataSha        = ""
	DefaultCloudServerUrl = "" // Public builds stay empty; private builds inject via -ldflags
	DefaultCloudServerKey = "" // Public builds stay empty; private builds inject via -ldflags
)

const (
	UnassignedRoot        = "(无上级)"
	CycleRoot             = "(环路异常)"
	DefaultPublicAppRepo  = "qianshou330-cyber/member-hierarchy-tree-app"
	DefaultPrivateDataRep = "qianshou330-cyber/member-hierarchy-tree-desktop"
)

type MemberRecord struct {
	Phone            string  `json:"phone"`
	Parent           string  `json:"parent"`
	ID               string  `json:"id"`
	Name             string  `json:"name"`
	RegTime          string  `json:"regTime"`
	Deposit          float64 `json:"deposit"`
	ActualWithdraw   float64 `json:"actualWithdraw"`
	Balance          float64 `json:"balance"`
	BasePosition     float64 `json:"basePosition"`
	RawWithdraw      float64 `json:"rawWithdraw"`
	TotalAssets      float64 `json:"totalAssets"`
	Note             string  `json:"note"`
	FirstDepositTime string  `json:"firstDepositTime"`
	LastLoginTime    string  `json:"lastLoginTime"`
}

type UpdateProgress struct {
	Active          bool   `json:"active"`
	Stage           string `json:"stage"` // idle | backup | downloading | verifying | restarting | done | error
	Percent         int    `json:"percent"`
	DownloadedBytes int64  `json:"downloadedBytes"`
	TotalBytes      int64  `json:"totalBytes"`
	Message         string `json:"message"`
	Done            bool   `json:"done"`
	Error           string `json:"error,omitempty"`
}

type BackupEntry struct {
	Name        string `json:"name"`
	Reason      string `json:"reason"`
	DocName     string `json:"docName"`
	SavedAt     string `json:"savedAt"`
	RecordCount int    `json:"recordCount"`
	SizeBytes   int64  `json:"sizeBytes"`
}

type CollabPresence struct {
	ClientID    string `json:"clientId"`
	Nickname    string `json:"nickname"`
	ActivePhone string `json:"activePhone"`
	LastSeenMs  int64  `json:"lastSeenMs"`
}

var (
	reCtrlChars  = regexp.MustCompile(`[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]`)
	reTrailing00 = regexp.MustCompile(`^(\d+)\.0+$`)
)

func cleanPhoneKey(raw string) string {
	s := strings.TrimSpace(reCtrlChars.ReplaceAllString(raw, ""))
	if s == "" || s == "-" || s == "—" || strings.EqualFold(s, "none") || strings.EqualFold(s, "null") {
		return ""
	}
	if m := reTrailing00.FindStringSubmatch(s); len(m) == 2 {
		s = m[1]
	}
	if strings.ContainsAny(s, "eE") {
		if f, err := strconv.ParseFloat(s, 64); err == nil && !math.IsNaN(f) && !math.IsInf(f, 0) && f > 1e6 && f < 1e16 {
			s = strconv.FormatInt(int64(math.Round(f)), 10)
		}
	}
	return strings.TrimSpace(s)
}

func cleanText(raw string) string {
	s := reCtrlChars.ReplaceAllString(raw, "")
	s = strings.ReplaceAll(s, "\r\n", " ")
	s = strings.ReplaceAll(s, "\n", " ")
	s = strings.ReplaceAll(s, "\r", " ")
	return strings.TrimSpace(s)
}

func round2(v float64) float64 {
	if math.IsNaN(v) || math.IsInf(v, 0) {
		return 0
	}
	r := math.Round(v*100) / 100
	if r == 0 {
		return 0
	}
	return r
}

func parseFloatLoose(raw string) float64 {
	s := strings.TrimSpace(strings.ReplaceAll(raw, ",", ""))
	if s == "" || s == "-" || s == "—" {
		return 0
	}
	v, err := strconv.ParseFloat(s, 64)
	if err != nil || math.IsNaN(v) || math.IsInf(v, 0) {
		return 0
	}
	return round2(v)
}

func normalizeRecords(in []MemberRecord) []MemberRecord {
	out := make([]MemberRecord, 0, len(in))
	seen := make(map[string]int, len(in))
	for _, r := range in {
		phone := cleanPhoneKey(r.Phone)
		if phone == "" {
			continue
		}
		parent := cleanPhoneKey(r.Parent)
		if parent == UnassignedRoot || parent == CycleRoot || parent == phone {
			parent = ""
		}
		norm := MemberRecord{
			Phone:            phone,
			Parent:           parent,
			ID:               cleanText(r.ID),
			Name:             cleanText(r.Name),
			RegTime:          cleanText(r.RegTime),
			Deposit:          round2(r.Deposit),
			ActualWithdraw:   round2(r.ActualWithdraw),
			Balance:          round2(r.Balance),
			BasePosition:     round2(r.BasePosition),
			RawWithdraw:      round2(r.RawWithdraw),
			TotalAssets:      round2(r.TotalAssets),
			Note:             cleanText(r.Note),
			FirstDepositTime: cleanText(r.FirstDepositTime),
			LastLoginTime:    cleanText(r.LastLoginTime),
		}
		if idx, ok := seen[phone]; ok {
			out[idx] = norm
		} else {
			seen[phone] = len(out)
			out = append(out, norm)
		}
	}
	return out
}

func nowDateTimeStr() string {
	return time.Now().Format("2006-01-02 15:04:05")
}

// ComputedNodeMetrics provides summary stats for exported 5-sheet Excel workbooks.
type ComputedNodeMetrics struct {
	Record             MemberRecord
	Depth              int
	TopAgency          string
	DirectCount        int
	TeamSize           int
	TeamDeposit        float64
	TeamActualWithdraw float64
	TeamCashflow       float64
	TeamBalance        float64
	TeamBase           float64
	SelfCashflow       float64
	SubCashflow        float64
	Children           []string
}

type ComputedRootSummary struct {
	RootName           string
	DirectCount        int
	TeamSize           int
	MaxDepth           int
	TeamDeposit        float64
	TeamActualWithdraw float64
	TeamCashflow       float64
	TeamBalance        float64
	TeamBase           float64
	Children           []string
}

type ComputedHierarchy struct {
	ByPhone map[string]*ComputedNodeMetrics
	Roots   []*ComputedRootSummary
	ByRoot  map[string]*ComputedRootSummary
}

func computeHierarchy(records []MemberRecord) *ComputedHierarchy {
	norm := normalizeRecords(records)
	byPhone := make(map[string]*ComputedNodeMetrics, len(norm))
	for _, r := range norm {
		selfCf := round2(r.Deposit - r.ActualWithdraw)
		byPhone[r.Phone] = &ComputedNodeMetrics{
			Record:       r,
			SelfCashflow: selfCf,
		}
	}

	rootKids := make(map[string][]string)
	for _, r := range norm {
		parent := r.Parent
		if parent == "" {
			rootKids[UnassignedRoot] = append(rootKids[UnassignedRoot], r.Phone)
		} else if pm, ok := byPhone[parent]; ok {
			pm.Children = append(pm.Children, r.Phone)
		} else {
			rootKids[parent] = append(rootKids[parent], r.Phone)
		}
	}

	for phone, nm := range byPhone {
		seen := map[string]bool{phone: true}
		cur := nm.Record.Parent
		depth := 1
		top := UnassignedRoot
		for cur != "" {
			if seen[cur] {
				top = CycleRoot
				break
			}
			seen[cur] = true
			if pm, ok := byPhone[cur]; ok {
				depth++
				cur = pm.Record.Parent
			} else {
				top = cur
				break
			}
		}
		if nm.Record.Parent == "" {
			top = UnassignedRoot
		}
		nm.Depth = depth
		nm.TopAgency = top
	}

	cmpRegAsc := func(aPhone, bPhone string) bool {
		a := byPhone[aPhone].Record
		b := byPhone[bPhone].Record
		if a.RegTime != "" && b.RegTime == "" {
			return true
		}
		if a.RegTime == "" && b.RegTime != "" {
			return false
		}
		if a.RegTime != b.RegTime {
			return a.RegTime < b.RegTime
		}
		return a.Phone < b.Phone
	}
	for _, nm := range byPhone {
		sort.Slice(nm.Children, func(i, j int) bool {
			return cmpRegAsc(nm.Children[i], nm.Children[j])
		})
		nm.DirectCount = len(nm.Children)
	}
	for rn := range rootKids {
		sort.Slice(rootKids[rn], func(i, j int) bool {
			return cmpRegAsc(rootKids[rn][i], rootKids[rn][j])
		})
	}

	visited := make(map[string]bool, len(byPhone))
	inStack := make(map[string]bool, len(byPhone))
	var dfs func(p string)
	dfs = func(p string) {
		if visited[p] || inStack[p] {
			return
		}
		inStack[p] = true
		nm := byPhone[p]
		tSize := 1
		tDep := nm.Record.Deposit
		tAwd := nm.Record.ActualWithdraw
		tBal := nm.Record.Balance
		tBase := nm.Record.BasePosition
		for _, cp := range nm.Children {
			if inStack[cp] {
				continue
			}
			dfs(cp)
			cm := byPhone[cp]
			tSize += cm.TeamSize
			tDep += cm.TeamDeposit
			tAwd += cm.TeamActualWithdraw
			tBal += cm.TeamBalance
			tBase += cm.TeamBase
		}
		nm.TeamSize = tSize
		nm.TeamDeposit = round2(tDep)
		nm.TeamActualWithdraw = round2(tAwd)
		nm.TeamCashflow = round2(tDep - tAwd)
		nm.SubCashflow = round2(nm.TeamCashflow - nm.SelfCashflow)
		nm.TeamBalance = round2(tBal)
		nm.TeamBase = round2(tBase)
		delete(inStack, p)
		visited[p] = true
	}
	for p := range byPhone {
		dfs(p)
	}

	byRoot := make(map[string]*ComputedRootSummary, len(rootKids))
	roots := make([]*ComputedRootSummary, 0, len(rootKids))
	for rn, kids := range rootKids {
		rs := &ComputedRootSummary{
			RootName:    rn,
			DirectCount: len(kids),
			Children:    kids,
		}
		var maxD int
		var tSize int
		var tDep, tAwd, tBal, tBase float64
		for _, kp := range kids {
			km := byPhone[kp]
			tSize += km.TeamSize
			tDep += km.TeamDeposit
			tAwd += km.TeamActualWithdraw
			tBal += km.TeamBalance
			tBase += km.TeamBase
		}
		for _, nm := range byPhone {
			if nm.TopAgency == rn && nm.Depth > maxD {
				maxD = nm.Depth
			}
		}
		rs.TeamSize = tSize
		rs.MaxDepth = maxD
		rs.TeamDeposit = round2(tDep)
		rs.TeamActualWithdraw = round2(tAwd)
		rs.TeamCashflow = round2(tDep - tAwd)
		rs.TeamBalance = round2(tBal)
		rs.TeamBase = round2(tBase)
		byRoot[rn] = rs
		roots = append(roots, rs)
	}
	sort.Slice(roots, func(i, j int) bool {
		if roots[i].TeamSize != roots[j].TeamSize {
			return roots[i].TeamSize > roots[j].TeamSize
		}
		return roots[i].RootName < roots[j].RootName
	})
	return &ComputedHierarchy{ByPhone: byPhone, Roots: roots, ByRoot: byRoot}
}

func formatMoneyField(v float64) string {
	return fmt.Sprintf("%.2f", round2(v))
}
