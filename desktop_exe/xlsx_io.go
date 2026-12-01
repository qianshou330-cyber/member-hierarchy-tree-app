package main

import (
	"archive/zip"
	"bytes"
	"encoding/xml"
	"fmt"
	"io"
	"math"
	"path"
	"sort"
	"strconv"
	"strings"
	"time"
)

// Pure Go stdlib OOXML (.xlsx) Reader and 5-Sheet Formula Writer.
// Zero third-party dependencies, 100% compatible with Excel, WPS, LibreOffice, and Google Sheets.

type xmlWorkbook struct {
	Sheets []struct {
		Name string `xml:"name,attr"`
		RID  string `xml:"http://schemas.openxmlformats.org/officeDocument/2006/relationships id,attr"`
	} `xml:"sheets>sheet"`
}

type xmlRelationships struct {
	Rels []struct {
		ID     string `xml:"Id,attr"`
		Target string `xml:"Target,attr"`
	} `xml:"Relationship"`
}

type xmlSST struct {
	Items []struct {
		T    string `xml:"t"`
		Runs []struct {
			T string `xml:"t"`
		} `xml:"r"`
	} `xml:"si"`
}

type xmlWorksheet struct {
	Rows []struct {
		R     int `xml:"r,attr"`
		Cells []struct {
			Ref    string `xml:"r,attr"`
			Type   string `xml:"t,attr"`
			Style  int    `xml:"s,attr"`
			Value  string `xml:"v"`
			Inline struct {
				T    string `xml:"t"`
				Runs []struct {
					T string `xml:"t"`
				} `xml:"r"`
			} `xml:"is"`
		} `xml:"c"`
	} `xml:"sheetData>row"`
}

func colLettersToIndex(ref string) int {
	col := 0
	for i := 0; i < len(ref); i++ {
		ch := ref[i]
		if ch >= 'A' && ch <= 'Z' {
			col = col*26 + int(ch-'A'+1)
		} else if ch >= 'a' && ch <= 'z' {
			col = col*26 + int(ch-'a'+1)
		} else {
			break
		}
	}
	return col - 1
}

func colIndexToLetters(idx int) string {
	n := idx + 1
	var buf []byte
	for n > 0 {
		rem := (n - 1) % 26
		buf = append([]byte{byte('A' + rem)}, buf...)
		n = (n - 1) / 26
	}
	return string(buf)
}

func excelSerialToDateTime(raw string) string {
	s := strings.TrimSpace(raw)
	if s == "" {
		return ""
	}
	// If already formatted date string (contains '-' or '/'), keep normalized
	if strings.ContainsAny(s, "-/:") {
		return cleanText(s)
	}
	f, err := strconv.ParseFloat(s, 64)
	if err != nil || f < 25000 || f > 90000 {
		return cleanText(s)
	}
	days := int(math.Floor(f))
	frac := f - float64(days)
	base := time.Date(1899, 12, 30, 0, 0, 0, 0, time.UTC)
	sec := int(math.Round(frac * 86400))
	dt := base.AddDate(0, 0, days).Add(time.Duration(sec) * time.Second)
	return dt.Format("2006-01-02 15:04:05")
}

// InspectXlsxKind classifies an OOXML .xlsx file as a raw backend export (e.g., sheet "用户数据"
// or headers containing 会员账号/上级账号/最近登录IP without 5-sheet 所属顶层代理) vs a 5-sheet master workbook.
func InspectXlsxKind(data []byte) (isBackendExport bool, hasIPCol bool, sheetName string) {
	zr, err := zip.NewReader(bytes.NewReader(data), int64(len(data)))
	if err != nil {
		return false, false, ""
	}
	files := make(map[string]*zip.File, len(zr.File))
	for _, f := range zr.File {
		files[strings.TrimPrefix(path.Clean(f.Name), "/")] = f
	}
	readZipEntry := func(name string) ([]byte, error) {
		f, ok := files[strings.TrimPrefix(path.Clean(name), "/")]
		if !ok {
			return nil, fmt.Errorf("missing %s", name)
		}
		rc, err := f.Open()
		if err != nil {
			return nil, err
		}
		defer rc.Close()
		return io.ReadAll(rc)
	}
	var sharedStrings []string
	if rawSST, err := readZipEntry("xl/sharedStrings.xml"); err == nil {
		var sst xmlSST
		if err := xml.Unmarshal(rawSST, &sst); err == nil {
			sharedStrings = make([]string, len(sst.Items))
			for i, si := range sst.Items {
				if len(si.Runs) > 0 {
					var sb strings.Builder
					for _, run := range si.Runs {
						sb.WriteString(run.T)
					}
					sharedStrings[i] = sb.String()
				} else {
					sharedStrings[i] = si.T
				}
			}
		}
	}
	sheetPath := "xl/worksheets/sheet1.xml"
	hasMasterSheetName := false
	hasBackendSheetName := false
	if rawWB, err := readZipEntry("xl/workbook.xml"); err == nil {
		var wb xmlWorkbook
		if err := xml.Unmarshal(rawWB, &wb); err == nil && len(wb.Sheets) > 0 {
			relMap := make(map[string]string)
			if rawRels, err := readZipEntry("xl/_rels/workbook.xml.rels"); err == nil {
				var rels xmlRelationships
				if err := xml.Unmarshal(rawRels, &rels); err == nil {
					for _, r := range rels.Rels {
						relMap[r.ID] = r.Target
					}
				}
			}
			chosenRID := wb.Sheets[0].RID
			sheetName = wb.Sheets[0].Name
			for _, sh := range wb.Sheets {
				if sh.Name == "会员主表（多人编辑）" {
					hasMasterSheetName = true
					chosenRID = sh.RID
					sheetName = sh.Name
					break
				}
				if sh.Name == "用户数据" {
					hasBackendSheetName = true
					chosenRID = sh.RID
					sheetName = sh.Name
				}
			}
			if tgt, ok := relMap[chosenRID]; ok && tgt != "" {
				tgt = strings.TrimPrefix(tgt, "/")
				if !strings.HasPrefix(tgt, "xl/") {
					tgt = "xl/" + strings.TrimPrefix(tgt, "./")
				}
				sheetPath = path.Clean(tgt)
			}
		}
	}
	rawSheet, err := readZipEntry(sheetPath)
	if err != nil {
		return hasBackendSheetName && !hasMasterSheetName, false, sheetName
	}
	var ws xmlWorksheet
	if err := xml.Unmarshal(rawSheet, &ws); err != nil {
		return hasBackendSheetName && !hasMasterSheetName, false, sheetName
	}
	hasAccountCol := false
	hasTopAgencyCol := false
	hasNameCol := false
	for i := 0; i < len(ws.Rows) && i < 10; i++ {
		foundHeader := false
		for _, c := range ws.Rows[i].Cells {
			var v string
			switch c.Type {
			case "s":
				if si, err := strconv.Atoi(strings.TrimSpace(c.Value)); err == nil && si >= 0 && si < len(sharedStrings) {
					v = sharedStrings[si]
				}
			case "inlineStr":
				if len(c.Inline.Runs) > 0 {
					var sb strings.Builder
					for _, run := range c.Inline.Runs {
						sb.WriteString(run.T)
					}
					v = sb.String()
				} else {
					v = c.Inline.T
				}
			default:
				v = c.Value
			}
			h := strings.TrimSpace(v)
			if h == "" {
				continue
			}
			if strings.Contains(h, "会员账号") || strings.Contains(h, "上级账号") {
				hasAccountCol = true
				foundHeader = true
			}
			if strings.Contains(h, "手机号") {
				foundHeader = true
			}
			if strings.Contains(strings.ToLower(h), "ip") {
				hasIPCol = true
			}
			if strings.Contains(h, "所属顶层代理") || strings.Contains(h, "完整上级链路") {
				hasTopAgencyCol = true
			}
			if strings.Contains(h, "姓名") {
				hasNameCol = true
			}
		}
		if foundHeader {
			break
		}
	}
	if hasMasterSheetName || hasTopAgencyCol {
		return false, hasIPCol, sheetName
	}
	if hasBackendSheetName || hasAccountCol || hasIPCol || !hasNameCol {
		return true, hasIPCol, sheetName
	}
	return false, hasIPCol, sheetName
}

func ReadXlsxRecords(data []byte) ([]MemberRecord, error) {
	zr, err := zip.NewReader(bytes.NewReader(data), int64(len(data)))
	if err != nil {
		return nil, fmt.Errorf("无法解析 Excel 压缩包：%w", err)
	}

	files := make(map[string]*zip.File, len(zr.File))
	for _, f := range zr.File {
		files[strings.TrimPrefix(path.Clean(f.Name), "/")] = f
	}

	readZipEntry := func(name string) ([]byte, error) {
		f, ok := files[strings.TrimPrefix(path.Clean(name), "/")]
		if !ok {
			return nil, fmt.Errorf("缺少工作簿条目 %s", name)
		}
		rc, err := f.Open()
		if err != nil {
			return nil, err
		}
		defer rc.Close()
		return io.ReadAll(rc)
	}

	// Shared strings (optional)
	var sharedStrings []string
	if rawSST, err := readZipEntry("xl/sharedStrings.xml"); err == nil {
		var sst xmlSST
		if err := xml.Unmarshal(rawSST, &sst); err == nil {
			sharedStrings = make([]string, len(sst.Items))
			for i, si := range sst.Items {
				if len(si.Runs) > 0 {
					var sb strings.Builder
					for _, run := range si.Runs {
						sb.WriteString(run.T)
					}
					sharedStrings[i] = sb.String()
				} else {
					sharedStrings[i] = si.T
				}
			}
		}
	}

	// Resolve target sheet path
	sheetPath := "xl/worksheets/sheet1.xml"
	if rawWB, err := readZipEntry("xl/workbook.xml"); err == nil {
		var wb xmlWorkbook
		if err := xml.Unmarshal(rawWB, &wb); err == nil && len(wb.Sheets) > 0 {
			relMap := make(map[string]string)
			if rawRels, err := readZipEntry("xl/_rels/workbook.xml.rels"); err == nil {
				var rels xmlRelationships
				if err := xml.Unmarshal(rawRels, &rels); err == nil {
					for _, r := range rels.Rels {
						relMap[r.ID] = r.Target
					}
				}
			}
			chosenRID := wb.Sheets[0].RID
			for _, sh := range wb.Sheets {
				if sh.Name == "会员主表（多人编辑）" || sh.Name == "用户数据" {
					chosenRID = sh.RID
					break
				}
			}
			if tgt, ok := relMap[chosenRID]; ok && tgt != "" {
				tgt = strings.TrimPrefix(tgt, "/")
				if !strings.HasPrefix(tgt, "xl/") {
					tgt = "xl/" + strings.TrimPrefix(tgt, "./")
				}
				sheetPath = path.Clean(tgt)
			}
		}
	}

	rawSheet, err := readZipEntry(sheetPath)
	if err != nil {
		return nil, err
	}
	var ws xmlWorksheet
	if err := xml.Unmarshal(rawSheet, &ws); err != nil {
		return nil, fmt.Errorf("解析工作表 XML 失败：%w", err)
	}
	if len(ws.Rows) == 0 {
		return []MemberRecord{}, nil
	}

	extractRow := func(rowIdx int) []string {
		row := ws.Rows[rowIdx]
		maxCol := 0
		vals := make(map[int]string, len(row.Cells))
		for idx, c := range row.Cells {
			col := idx
			if c.Ref != "" {
				if ci := colLettersToIndex(c.Ref); ci >= 0 {
					col = ci
				}
			}
			if col > maxCol {
				maxCol = col
			}
			var v string
			switch c.Type {
			case "s":
				if si, err := strconv.Atoi(strings.TrimSpace(c.Value)); err == nil && si >= 0 && si < len(sharedStrings) {
					v = sharedStrings[si]
				}
			case "inlineStr":
				if len(c.Inline.Runs) > 0 {
					var sb strings.Builder
					for _, run := range c.Inline.Runs {
						sb.WriteString(run.T)
					}
					v = sb.String()
				} else {
					v = c.Inline.T
				}
			default:
				v = c.Value
			}
			vals[col] = v
		}
		out := make([]string, maxCol+1)
		for k, v := range vals {
			out[k] = v
		}
		return out
	}

	// Find header row (first row containing "手机号" or "会员账号")
	headerRowIdx := -1
	var headerMap map[string]int
	for i := 0; i < len(ws.Rows) && i < 10; i++ {
		cells := extractRow(i)
		hm := make(map[string]int, len(cells))
		for ci, raw := range cells {
			h := strings.TrimSpace(raw)
			if h != "" {
				hm[h] = ci
			}
		}
		for k := range hm {
			if strings.Contains(k, "手机号") || strings.Contains(k, "会员账号") {
				headerRowIdx = i
				headerMap = hm
				break
			}
		}
		if headerRowIdx >= 0 {
			break
		}
	}
	if headerRowIdx < 0 {
		return nil, fmt.Errorf("Excel 表头中未找到「手机号」或「会员账号」列")
	}

	findCol := func(exactOnly bool, aliases ...string) int {
		for _, a := range aliases {
			if ci, ok := headerMap[a]; ok {
				return ci
			}
		}
		if exactOnly {
			return -1
		}
		for _, a := range aliases {
			for k, ci := range headerMap {
				if strings.Contains(k, a) {
					return ci
				}
			}
		}
		return -1
	}

	cPhone := findCol(false, "手机号", "会员账号", "手机号（主标识）", "手机号(主标识)")
	cParent := findCol(false, "所属上级", "上级账号")
	cID := findCol(true, "ID", "会员ID", "会员 ID")
	cName := findCol(false, "姓名")
	cReg := findCol(false, "注册时间", "注册日期")
	cDep := findCol(true, "充值金额")
	if cDep < 0 {
		cDep = findCol(false, "充值金额")
	}
	cAwd := findCol(false, "实际提现金额")
	cBal := findCol(false, "会员余额")
	cBase := findCol(false, "固定底仓")
	cRawW := findCol(true, "原始提现金额", "提现金额")
	cTotA := findCol(false, "总资产")
	cNote := findCol(false, "备注")
	cFirstDep := findCol(false, "首次充值时间")
	cLastLog := findCol(false, "最近登录时间")

	getCell := func(cells []string, ci int) string {
		if ci < 0 || ci >= len(cells) {
			return ""
		}
		return cells[ci]
	}

	records := make([]MemberRecord, 0, len(ws.Rows))
	for i := headerRowIdx + 1; i < len(ws.Rows); i++ {
		cells := extractRow(i)
		phone := cleanPhoneKey(getCell(cells, cPhone))
		if phone == "" {
			continue
		}
		rec := MemberRecord{
			Phone:            phone,
			Parent:           cleanPhoneKey(getCell(cells, cParent)),
			ID:               cleanText(getCell(cells, cID)),
			Name:             cleanText(getCell(cells, cName)),
			RegTime:          excelSerialToDateTime(getCell(cells, cReg)),
			Deposit:          parseFloatLoose(getCell(cells, cDep)),
			ActualWithdraw:   parseFloatLoose(getCell(cells, cAwd)),
			Balance:          parseFloatLoose(getCell(cells, cBal)),
			BasePosition:     parseFloatLoose(getCell(cells, cBase)),
			RawWithdraw:      parseFloatLoose(getCell(cells, cRawW)),
			TotalAssets:      parseFloatLoose(getCell(cells, cTotA)),
			Note:             cleanText(getCell(cells, cNote)),
			FirstDepositTime: excelSerialToDateTime(getCell(cells, cFirstDep)),
			LastLoginTime:    excelSerialToDateTime(getCell(cells, cLastLog)),
		}
		records = append(records, rec)
	}
	return normalizeRecords(records), nil
}

// --- OOXML 5-Sheet Formula Writer ---

type xlsxCell struct {
	Kind    string  // "s", "n", "f"
	Str     string
	Num     float64
	Formula string
	Style   int
}

func sCell(s string, style int) xlsxCell {
	return xlsxCell{Kind: "s", Str: s, Style: style}
}

func nCell(v float64, style int) xlsxCell {
	return xlsxCell{Kind: "n", Num: round2(v), Style: style}
}

func fCell(formula string, cached float64, style int) xlsxCell {
	return xlsxCell{Kind: "f", Formula: formula, Num: round2(cached), Style: style}
}

func xmlEscape(s string) string {
	var b bytes.Buffer
	_ = xml.EscapeText(&b, []byte(reCtrlChars.ReplaceAllString(s, "")))
	return b.String()
}

func buildSheetXML(headers []string, rows [][]xlsxCell, colWidths []float64) string {
	var sb strings.Builder
	sb.WriteString(`<?xml version="1.0" encoding="UTF-8" standalone="yes"?>`)
	sb.WriteString(`<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">`)
	sb.WriteString(`<sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>`)
	if len(colWidths) > 0 {
		sb.WriteString(`<cols>`)
		for i, w := range colWidths {
			sb.WriteString(fmt.Sprintf(`<col min="%d" max="%d" width="%.1f" customWidth="1"/>`, i+1, i+1, w))
		}
		sb.WriteString(`</cols>`)
	}
	sb.WriteString(`<sheetData>`)
	// Header Row 1
	sb.WriteString(`<row r="1">`)
	for ci, h := range headers {
		ref := colIndexToLetters(ci) + "1"
		sb.WriteString(fmt.Sprintf(`<c r="%s" s="1" t="inlineStr"><is><t>%s</t></is></c>`, ref, xmlEscape(h)))
	}
	sb.WriteString(`</row>`)
	// Data Rows
	for ri, row := range rows {
		rNum := ri + 2
		sb.WriteString(fmt.Sprintf(`<row r="%d">`, rNum))
		for ci, c := range row {
			ref := colIndexToLetters(ci) + strconv.Itoa(rNum)
			switch c.Kind {
			case "n":
				sb.WriteString(fmt.Sprintf(`<c r="%s" s="%d"><v>%s</v></c>`, ref, c.Style, strconv.FormatFloat(c.Num, 'f', -1, 64)))
			case "f":
				if c.Str != "" {
					sb.WriteString(fmt.Sprintf(`<c r="%s" s="%d" t="str"><f>%s</f><v>%s</v></c>`, ref, c.Style, xmlEscape(c.Formula), xmlEscape(c.Str)))
				} else {
					sb.WriteString(fmt.Sprintf(`<c r="%s" s="%d"><f>%s</f><v>%s</v></c>`, ref, c.Style, xmlEscape(c.Formula), strconv.FormatFloat(c.Num, 'f', -1, 64)))
				}
			default:
				sb.WriteString(fmt.Sprintf(`<c r="%s" s="%d" t="inlineStr"><is><t>%s</t></is></c>`, ref, c.Style, xmlEscape(c.Str)))
			}
		}
		sb.WriteString(`</row>`)
	}
	sb.WriteString(`</sheetData></worksheet>`)
	return sb.String()
}

func WriteCollabXlsx(records []MemberRecord) ([]byte, error) {
	norm := normalizeRecords(records)
	hier := computeHierarchy(norm)

	// Sheet 1: 会员主表（多人编辑） (19 columns, live formulas in H and R)
	s1Headers := []string{
		"手机号", "所属上级", "ID", "姓名", "注册时间",
		"充值金额", "实际提现金额", "个人存取差(公式)", "会员余额", "固定底仓",
		"原始提现金额", "总资产", "备注", "首次充值时间", "最近登录时间",
		"层级深度", "所属顶层代理", "现金流状态(公式)", "团队净现金流(含本人)",
	}
	s1Rows := make([][]xlsxCell, 0, len(norm))
	for i, r := range norm {
		rowNum := i + 2
		nm := hier.ByPhone[r.Phone]
		selfCf := round2(r.Deposit - r.ActualWithdraw)
		statusCached := "持平/0充值"
		if selfCf > 0 {
			statusCached = "正现金流"
		} else if selfCf < 0 {
			statusCached = "净流出"
		}
		statusCell := xlsxCell{
			Kind:    "f",
			Formula: fmt.Sprintf(`IF(H%d>0,"正现金流",IF(H%d<0,"净流出","持平/0充值"))`, rowNum, rowNum),
			Str:     statusCached,
			Style:   0,
		}
		s1Rows = append(s1Rows, []xlsxCell{
			sCell(r.Phone, 0),
			sCell(r.Parent, 0),
			sCell(r.ID, 0),
			sCell(r.Name, 0),
			sCell(r.RegTime, 0),
			nCell(r.Deposit, 2),
			nCell(r.ActualWithdraw, 2),
			fCell(fmt.Sprintf("F%d-G%d", rowNum, rowNum), selfCf, 2),
			nCell(r.Balance, 2),
			nCell(r.BasePosition, 2),
			nCell(r.RawWithdraw, 2),
			nCell(r.TotalAssets, 2),
			sCell(r.Note, 0),
			sCell(r.FirstDepositTime, 0),
			sCell(r.LastLoginTime, 0),
			nCell(float64(nm.Depth), 0),
			sCell(nm.TopAgency, 0),
			statusCell,
			nCell(nm.TeamCashflow, 2),
		})
	}
	s1XML := buildSheetXML(s1Headers, s1Rows, []float64{15, 15, 12, 12, 20, 13, 13, 15, 13, 13, 13, 13, 20, 20, 20, 10, 15, 14, 18})

	// Sheet 2: 树状层级缩进视图
	s2Headers := []string{
		"层级结构视图（按注册日期升序）", "层级", "手机号", "姓名", "ID", "注册日期",
		"个人充值", "个人实提", "个人存取差", "直推数", "团队人数", "团队总充值", "团队总实提", "团队净现金流",
	}
	var s2Rows [][]xlsxCell
	var walkTree func(phone string, level int, visited map[string]bool)
	walkTree = func(phone string, level int, visited map[string]bool) {
		if visited[phone] {
			return
		}
		visited[phone] = true
		nm := hier.ByPhone[phone]
		indent := strings.Repeat("    ", level)
		medal := ""
		if nm.DirectCount > 0 {
			medal = "🏅 "
		}
		regDate := nm.Record.RegTime
		if len(regDate) >= 10 {
			regDate = regDate[:10]
		}
		label := fmt.Sprintf("%s├─ %s[L%d] %s %s", indent, medal, nm.Depth, nm.Record.Phone, nm.Record.Name)
		s2Rows = append(s2Rows, []xlsxCell{
			sCell(strings.TrimRight(label, " "), 0),
			sCell(fmt.Sprintf("L%d", nm.Depth), 0),
			sCell(nm.Record.Phone, 0),
			sCell(nm.Record.Name, 0),
			sCell(nm.Record.ID, 0),
			sCell(regDate, 0),
			nCell(nm.Record.Deposit, 2),
			nCell(nm.Record.ActualWithdraw, 2),
			nCell(nm.SelfCashflow, 2),
			nCell(float64(nm.DirectCount), 0),
			nCell(float64(nm.TeamSize), 0),
			nCell(nm.TeamDeposit, 2),
			nCell(nm.TeamActualWithdraw, 2),
			nCell(nm.TeamCashflow, 2),
		})
		for _, cp := range nm.Children {
			walkTree(cp, level+1, visited)
		}
	}
	for _, rs := range hier.Roots {
		s2Rows = append(s2Rows, []xlsxCell{
			sCell("🏢 "+rs.RootName, 1),
			sCell("L0", 1),
			sCell(rs.RootName, 1),
			sCell("", 0),
			sCell("", 0),
			sCell("", 0),
			nCell(0, 2),
			nCell(0, 2),
			nCell(0, 2),
			nCell(float64(rs.DirectCount), 0),
			nCell(float64(rs.TeamSize), 0),
			nCell(rs.TeamDeposit, 2),
			nCell(rs.TeamActualWithdraw, 2),
			nCell(rs.TeamCashflow, 2),
		})
		for _, kp := range rs.Children {
			walkTree(kp, 1, map[string]bool{})
		}
	}
	s2XML := buildSheetXML(s2Headers, s2Rows, []float64{48, 8, 15, 12, 12, 13, 13, 13, 13, 9, 10, 14, 14, 15})

	// Sheet 3: 团队战力诊断榜
	s3Headers := []string{
		"队长手机号", "姓名", "所属顶层代理", "层级", "直推人数", "团队总人数",
		"团队总充值", "团队总实提", "团队净现金流(含本人)", "下级纯现金流", "团队余额", "团队底仓",
	}
	leaders := make([]*ComputedNodeMetrics, 0)
	for _, nm := range hier.ByPhone {
		if nm.DirectCount > 0 {
			leaders = append(leaders, nm)
		}
	}
	sort.Slice(leaders, func(i, j int) bool {
		if leaders[i].TeamCashflow != leaders[j].TeamCashflow {
			return leaders[i].TeamCashflow > leaders[j].TeamCashflow
		}
		if leaders[i].TeamSize != leaders[j].TeamSize {
			return leaders[i].TeamSize > leaders[j].TeamSize
		}
		return leaders[i].Record.Phone < leaders[j].Record.Phone
	})
	s3Rows := make([][]xlsxCell, 0, len(leaders))
	for _, nm := range leaders {
		s3Rows = append(s3Rows, []xlsxCell{
			sCell(nm.Record.Phone, 0),
			sCell(nm.Record.Name, 0),
			sCell(nm.TopAgency, 0),
			sCell(fmt.Sprintf("L%d", nm.Depth), 0),
			nCell(float64(nm.DirectCount), 0),
			nCell(float64(nm.TeamSize), 0),
			nCell(nm.TeamDeposit, 2),
			nCell(nm.TeamActualWithdraw, 2),
			nCell(nm.TeamCashflow, 2),
			nCell(nm.SubCashflow, 2),
			nCell(nm.TeamBalance, 2),
			nCell(nm.TeamBase, 2),
		})
	}
	s3XML := buildSheetXML(s3Headers, s3Rows, []float64{16, 12, 16, 8, 10, 12, 14, 14, 18, 15, 14, 14})

	// Sheet 4: 代理线汇总统计 (with live COUNTIF / SUMIF formulas)
	s4Headers := []string{
		"顶层代理线", "直推人数", "团队总人数(公式)", "最深层级",
		"团队总充值(公式)", "团队总实提(公式)", "团队净现金流(公式)", "团队余额(公式)", "团队底仓(公式)",
	}
	lastMainRow := len(norm) + 1
	if lastMainRow < 2 {
		lastMainRow = 2
	}
	s4Rows := make([][]xlsxCell, 0, len(hier.Roots))
	for i, rs := range hier.Roots {
		rNum := i + 2
		s4Rows = append(s4Rows, []xlsxCell{
			sCell(rs.RootName, 0),
			nCell(float64(rs.DirectCount), 0),
			fCell(fmt.Sprintf(`COUNTIF('会员主表（多人编辑）'!$Q$2:$Q$%d,A%d)`, lastMainRow, rNum), float64(rs.TeamSize), 0),
			nCell(float64(rs.MaxDepth), 0),
			fCell(fmt.Sprintf(`SUMIF('会员主表（多人编辑）'!$Q$2:$Q$%d,A%d,'会员主表（多人编辑）'!$F$2:$F$%d)`, lastMainRow, rNum, lastMainRow), rs.TeamDeposit, 2),
			fCell(fmt.Sprintf(`SUMIF('会员主表（多人编辑）'!$Q$2:$Q$%d,A%d,'会员主表（多人编辑）'!$G$2:$G$%d)`, lastMainRow, rNum, lastMainRow), rs.TeamActualWithdraw, 2),
			fCell(fmt.Sprintf(`E%d-F%d`, rNum, rNum), rs.TeamCashflow, 2),
			fCell(fmt.Sprintf(`SUMIF('会员主表（多人编辑）'!$Q$2:$Q$%d,A%d,'会员主表（多人编辑）'!$I$2:$I$%d)`, lastMainRow, rNum, lastMainRow), rs.TeamBalance, 2),
			fCell(fmt.Sprintf(`SUMIF('会员主表（多人编辑）'!$Q$2:$Q$%d,A%d,'会员主表（多人编辑）'!$J$2:$J$%d)`, lastMainRow, rNum, lastMainRow), rs.TeamBase, 2),
		})
	}
	s4XML := buildSheetXML(s4Headers, s4Rows, []float64{18, 12, 16, 10, 16, 16, 18, 16, 16})

	// Sheet 5: 修改日志
	s5Headers := []string{"时间", "操作来源", "会员总数", "程序版本", "备注"}
	s5Rows := [][]xlsxCell{{
		sCell(nowDateTimeStr(), 0),
		sCell("桌面独立版 EXE 保存", 0),
		nCell(float64(len(norm)), 0),
		sCell(AppVersion, 0),
		sCell("标准 5 工作表公式簿（含实时存取差与代理线汇总公式）", 0),
	}}
	s5XML := buildSheetXML(s5Headers, s5Rows, []float64{22, 22, 12, 12, 46})

	var buf bytes.Buffer
	zw := zip.NewWriter(&buf)
	writeEntry := func(name, content string) error {
		w, err := zw.Create(name)
		if err != nil {
			return err
		}
		_, err = io.WriteString(w, content)
		return err
	}

	contentTypes := `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
  <Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>
  <Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
  <Override PartName="/xl/worksheets/sheet2.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
  <Override PartName="/xl/worksheets/sheet3.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
  <Override PartName="/xl/worksheets/sheet4.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
  <Override PartName="/xl/worksheets/sheet5.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
</Types>`

	rootRels := `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>`

	workbookXML := `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <sheets>
    <sheet name="会员主表（多人编辑）" sheetId="1" r:id="rId1"/>
    <sheet name="树状层级缩进视图" sheetId="2" r:id="rId2"/>
    <sheet name="团队战力诊断榜" sheetId="3" r:id="rId3"/>
    <sheet name="代理线汇总统计" sheetId="4" r:id="rId4"/>
    <sheet name="修改日志" sheetId="5" r:id="rId5"/>
  </sheets>
</workbook>`

	wbRels := `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet2.xml"/>
  <Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet3.xml"/>
  <Relationship Id="rId4" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet4.xml"/>
  <Relationship Id="rId5" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet5.xml"/>
  <Relationship Id="rId6" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>`

	stylesXML := `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <fonts count="2">
    <font><sz val="10"/><name val="Microsoft YaHei"/></font>
    <font><b/><sz val="10"/><color rgb="FFFFFFFF"/><name val="Microsoft YaHei"/></font>
  </fonts>
  <fills count="3">
    <fill><patternFill patternType="none"/></fill>
    <fill><patternFill patternType="gray125"/></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FF1E3A8A"/><bgColor indexed="64"/></patternFill></fill>
  </fills>
  <borders count="1">
    <border><left/><right/><top/><bottom/><diagonal/></border>
  </borders>
  <cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
  <cellXfs count="3">
    <xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
    <xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1"/>
    <xf numFmtId="4" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>
  </cellXfs>
</styleSheet>`

	entries := []struct {
		k, v string
	}{
		{"[Content_Types].xml", contentTypes},
		{"_rels/.rels", rootRels},
		{"xl/workbook.xml", workbookXML},
		{"xl/_rels/workbook.xml.rels", wbRels},
		{"xl/styles.xml", stylesXML},
		{"xl/worksheets/sheet1.xml", s1XML},
		{"xl/worksheets/sheet2.xml", s2XML},
		{"xl/worksheets/sheet3.xml", s3XML},
		{"xl/worksheets/sheet4.xml", s4XML},
		{"xl/worksheets/sheet5.xml", s5XML},
	}
	for _, e := range entries {
		if err := writeEntry(e.k, e.v); err != nil {
			return nil, err
		}
	}
	if err := zw.Close(); err != nil {
		return nil, err
	}
	return buf.Bytes(), nil
}
