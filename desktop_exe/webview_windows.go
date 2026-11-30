//go:build windows

package main

import (
	"path/filepath"

	"github.com/jchv/go-webview2"
)

func runDesktopWindow(url string, cfgDir string) error {
	w := webview2.NewWithOptions(webview2.WebViewOptions{
		Debug:     false,
		AutoFocus: true,
		DataPath:  filepath.Join(cfgDir, "WebView2Cache"),
		WindowOptions: webview2.WindowOptions{
			Title:  "会员层级树状图与团队战力诊断系统 " + AppVersion,
			Width:  1440,
			Height: 900,
			Center: true,
		},
	})
	if w == nil {
		showNativeMessageBox(
			"缺少 Microsoft Edge WebView2 运行库",
			"未检测到系统内置的 Microsoft Edge WebView2 运行库。\nWindows 10/11 通常已预装；如为精简版系统，请先安装 Microsoft Edge WebView2 Evergreen 运行库后再双击启动本程序。",
		)
		return nil
	}
	defer w.Destroy()
	w.SetSize(1440, 900, webview2.HintNone)
	w.Navigate(url)
	w.Run()
	return nil
}
