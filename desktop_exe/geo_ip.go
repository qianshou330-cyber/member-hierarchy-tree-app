package main

import (
	"bytes"
	"encoding/json"
	"net"
	"net/http"
	"os"
	"path/filepath"
	"strings"
	"sync"
	"time"
)

const defaultGeoBatchEndpoint = "http://ip-api.com/batch?lang=zh-CN&fields=status,country,countryCode,regionName,city,query"

var geoCacheMu sync.Mutex

func normalizePublicIP(raw string) string {
	s := strings.TrimSpace(raw)
	if idx := strings.IndexByte(s, ','); idx >= 0 {
		s = strings.TrimSpace(s[:idx])
	}
	if s == "" {
		return ""
	}
	ip := net.ParseIP(s)
	if ip == nil {
		return ""
	}
	if ip.IsLoopback() || ip.IsPrivate() || ip.IsMulticast() || ip.IsLinkLocalUnicast() || ip.IsLinkLocalMulticast() || ip.IsUnspecified() {
		return ""
	}
	return ip.String()
}

func cleanCnAdminName(raw string) string {
	s := strings.TrimSpace(raw)
	if s == "" {
		return ""
	}
	suffixes := []string{
		"维吾尔自治区",
		"回族自治区",
		"壮族自治区",
		"特别行政区",
		"自治区",
		"自治州",
		"自治县",
		"省",
		"市",
	}
	for _, suf := range suffixes {
		if strings.HasSuffix(s, suf) && len([]rune(s)) > len([]rune(suf))+1 {
			s = strings.TrimSuffix(s, suf)
			break
		}
	}
	runes := []rune(s)
	if len(runes) == 3 && runes[2] == '市' {
		head := string(runes[:2])
		if head == "北京" || head == "上海" || head == "天津" || head == "重庆" {
			s = head
		}
	}
	if len([]rune(s)) >= 3 && strings.HasSuffix(s, "省") {
		s = strings.TrimSuffix(s, "省")
	}
	return strings.TrimSpace(s)
}

func isASCIIOnly(s string) bool {
	for i := 0; i < len(s); i++ {
		if s[i] >= 128 {
			return false
		}
	}
	return true
}

func normalizeGeoLabel(country, countryCode, regionName, city string) string {
	cc := strings.ToUpper(strings.TrimSpace(countryCode))
	ctry := strings.TrimSpace(country)
	reg := cleanCnAdminName(regionName)
	cty := cleanCnAdminName(city)

	if cc == "HK" || strings.Contains(ctry, "香港") || strings.Contains(reg, "香港") {
		return "中国香港"
	}
	if cc == "MO" || strings.Contains(ctry, "澳门") || strings.Contains(reg, "澳门") {
		return "中国澳门"
	}
	if cc == "TW" || strings.Contains(ctry, "台湾") || strings.Contains(reg, "台湾") {
		return "中国台湾"
	}
	if cc == "CN" || ctry == "中国" || strings.EqualFold(ctry, "China") {
		if reg == "" && cty != "" {
			return cty
		}
		if reg == "北京" || reg == "上海" || reg == "天津" || reg == "重庆" {
			return reg
		}
		if reg != "" && cty != "" && cty != reg {
			return reg + "·" + cty
		}
		if reg != "" {
			return reg
		}
		return "中国"
	}
	base := ctry
	if base == "" {
		base = cc
	}
	if base == "" {
		base = reg
	}
	if base == "" {
		return ""
	}
	if cty != "" && cty != base && len([]rune(cty)) <= 12 && !isASCIIOnly(cty) {
		return base + "·" + cty
	}
	if reg != "" && reg != base && len([]rune(reg)) <= 12 && !isASCIIOnly(reg) {
		return base + "·" + reg
	}
	return base
}

func loadGeoCache(cfgDir string) map[string]string {
	out := map[string]string{}
	if cfgDir == "" {
		return out
	}
	p := filepath.Join(cfgDir, "ip_geo_cache.json")
	b, err := os.ReadFile(p)
	if err != nil {
		return out
	}
	_ = json.Unmarshal(b, &out)
	return out
}

func saveGeoCache(cfgDir string, cache map[string]string) {
	if cfgDir == "" {
		return
	}
	_ = os.MkdirAll(cfgDir, 0700)
	b, err := json.MarshalIndent(cache, "", "  ")
	if err != nil {
		return
	}
	_ = os.WriteFile(filepath.Join(cfgDir, "ip_geo_cache.json"), b, 0600)
}

type geoBatchItem struct {
	Status      string `json:"status"`
	Country     string `json:"country"`
	CountryCode string `json:"countryCode"`
	RegionName  string `json:"regionName"`
	City        string `json:"city"`
	Query       string `json:"query"`
}

// resolveIPRegions resolves bare IPv4/IPv6 addresses (ZERO PII sent!) with local disk caching.
func resolveIPRegions(cfgDir string, ips []string, endpoint string) (map[string]string, int, int) {
	if strings.TrimSpace(endpoint) == "" {
		endpoint = defaultGeoBatchEndpoint
	}
	geoCacheMu.Lock()
	cache := loadGeoCache(cfgDir)
	geoCacheMu.Unlock()

	unique := make([]string, 0, len(ips))
	seen := make(map[string]bool, len(ips))
	missing := make([]string, 0)
	cachedHits := 0

	for _, raw := range ips {
		norm := normalizePublicIP(raw)
		if norm == "" || seen[norm] {
			continue
		}
		seen[norm] = true
		unique = append(unique, norm)
		if _, ok := cache[norm]; ok {
			cachedHits++
		} else {
			missing = append(missing, norm)
		}
	}

	resolvedRemote := 0
	if len(missing) > 0 {
		client := &http.Client{Timeout: 12 * time.Second}
		for start := 0; start < len(missing); start += 100 {
			end := start + 100
			if end > len(missing) {
				end = len(missing)
			}
			chunk := missing[start:end]
			body, _ := json.Marshal(chunk)
			req, err := http.NewRequest("POST", endpoint, bytes.NewReader(body))
			if err != nil {
				continue
			}
			req.Header.Set("Content-Type", "application/json")
			req.Header.Set("User-Agent", "MemberHierarchyTreeDesktop/"+AppVersion)
			resp, err := client.Do(req)
			if err != nil {
				// Graceful offline fallback
				break
			}
			var items []geoBatchItem
			_ = json.NewDecoder(resp.Body).Decode(&items)
			_ = resp.Body.Close()
			for _, it := range items {
				if it.Status != "success" {
					continue
				}
				q := normalizePublicIP(it.Query)
				lbl := normalizeGeoLabel(it.Country, it.CountryCode, it.RegionName, it.City)
				if q != "" && lbl != "" {
					cache[q] = lbl
					resolvedRemote++
				}
			}
		}
		if resolvedRemote > 0 {
			geoCacheMu.Lock()
			saveGeoCache(cfgDir, cache)
			geoCacheMu.Unlock()
		}
	}

	out := make(map[string]string, len(unique))
	for _, raw := range ips {
		norm := normalizePublicIP(raw)
		if norm == "" {
			continue
		}
		if lbl, ok := cache[norm]; ok && lbl != "" {
			out[strings.TrimSpace(raw)] = lbl
			out[norm] = lbl
		}
	}
	return out, cachedHits, resolvedRemote
}
