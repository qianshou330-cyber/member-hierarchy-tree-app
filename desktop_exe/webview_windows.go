//go:build windows

package main

import (
	"path/filepath"
	"sync"
	"unsafe"

	"github.com/jchv/go-webview2"
	"golang.org/x/sys/windows"
)

type winRect struct {
	Left   int32
	Top    int32
	Right  int32
	Bottom int32
}

const (
	wmDpiChanged    = 0x02E0
	spiGetWorkArea  = 0x0030
	smCxScreen      = 0
	smCyScreen      = 1
	logPixelsX      = 88
	swpNoZOrder     = 0x0004
	swpNoActivate   = 0x0010
	swpFrameChanged = 0x0020
)

var (
	dpiUser32     = windows.NewLazySystemDLL("user32.dll")
	dpiShcore     = windows.NewLazySystemDLL("shcore.dll")
	dpiGdi32      = windows.NewLazySystemDLL("gdi32.dll")
	procSetDpiCtx = dpiUser32.NewProc("SetProcessDpiAwarenessContext")
	procSetDpiOld = dpiUser32.NewProc("SetProcessDPIAware")
	procSetDpiShc = dpiShcore.NewProc("SetProcessDpiAwareness")
	procGetSysDpi = dpiUser32.NewProc("GetDpiForSystem")
	procGetWndDpi = dpiUser32.NewProc("GetDpiForWindow")
	procSysParam  = dpiUser32.NewProc("SystemParametersInfoW")
	procGetMetric = dpiUser32.NewProc("GetSystemMetrics")
	procGetDC     = dpiUser32.NewProc("GetDC")
	procReleaseDC = dpiUser32.NewProc("ReleaseDC")
	procGetDevCap = dpiGdi32.NewProc("GetDeviceCaps")
	procSetWndPos = dpiUser32.NewProc("SetWindowPos")
	procSetWndPtr = dpiUser32.NewProc("SetWindowLongPtrW")
	procCallWnd   = dpiUser32.NewProc("CallWindowProcW")

	dpiSubclassMu sync.Mutex
	dpiPrevProc   = map[uintptr]uintptr{}
	dpiWndProcCB  uintptr
)

// enableHighDPIAwareness enables Per-Monitor V2 DPI awareness at runtime
// as a second layer of protection alongside the embedded PE RT_MANIFEST (.syso).
func enableHighDPIAwareness() {
	// DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2 = (HANDLE)-4
	const dpiContextPerMonitorV2 = ^uintptr(3)
	if procSetDpiCtx.Find() == nil {
		if r, _, _ := procSetDpiCtx.Call(dpiContextPerMonitorV2); r != 0 {
			return
		}
	}
	// Fallback: Windows 8.1+ PROCESS_PER_MONITOR_DPI_AWARE = 2
	if procSetDpiShc.Find() == nil {
		if r, _, _ := procSetDpiShc.Call(2); r == 0 {
			return
		}
	}
	// Legacy fallback: System DPI aware
	if procSetDpiOld.Find() == nil {
		_, _, _ = procSetDpiOld.Call()
	}
}

func querySystemDPI() int32 {
	if procGetSysDpi.Find() == nil {
		if r, _, _ := procGetSysDpi.Call(); r >= 96 && r <= 480 {
			return int32(r)
		}
	}
	if procGetDC.Find() == nil && procGetDevCap.Find() == nil {
		hdc, _, _ := procGetDC.Call(0)
		if hdc != 0 {
			dpi, _, _ := procGetDevCap.Call(hdc, logPixelsX)
			_, _, _ = procReleaseDC.Call(0, hdc)
			if dpi >= 96 && dpi <= 480 {
				return int32(dpi)
			}
		}
	}
	return 96
}

func queryWindowDPI(hwnd uintptr) int32 {
	if hwnd != 0 && procGetWndDpi.Find() == nil {
		if r, _, _ := procGetWndDpi.Call(hwnd); r >= 96 && r <= 480 {
			return int32(r)
		}
	}
	return querySystemDPI()
}

func queryWorkArea() winRect {
	var wa winRect
	if procSysParam.Find() == nil {
		if r, _, _ := procSysParam.Call(spiGetWorkArea, 0, uintptr(unsafe.Pointer(&wa)), 0); r != 0 {
			if wa.Right > wa.Left && wa.Bottom > wa.Top {
				return wa
			}
		}
	}
	sw, _, _ := procGetMetric.Call(smCxScreen)
	sh, _, _ := procGetMetric.Call(smCyScreen)
	if sw == 0 {
		sw = 1920
	}
	if sh == 0 {
		sh = 1080
	}
	return winRect{Left: 0, Top: 0, Right: int32(sw), Bottom: int32(sh)}
}

// computeCenteredLargeRect scales the logical 1440x900 target by current DPI,
// clamps safely to 92% of the work area (excluding taskbar), and centers cleanly
// without ever auto-maximizing.
func computeCenteredLargeRect(dpi int32) (x, y, width, height int32) {
	if dpi < 96 {
		dpi = 96
	}
	wa := queryWorkArea()
	waW := wa.Right - wa.Left
	waH := wa.Bottom - wa.Top
	if waW < 640 {
		waW = 1440
	}
	if waH < 480 {
		waH = 900
	}

	targetW := (1440 * dpi) / 96
	targetH := (900 * dpi) / 96
	maxW := (waW * 92) / 100
	maxH := (waH * 92) / 100
	if targetW > maxW {
		targetW = maxW
	}
	if targetH > maxH {
		targetH = maxH
	}
	if targetW < 800 && maxW >= 800 {
		targetW = 800
	}
	if targetH < 560 && maxH >= 560 {
		targetH = 560
	}

	x = wa.Left + (waW-targetW)/2
	y = wa.Top + (waH-targetH)/2
	return x, y, targetW, targetH
}

func dpiSubclassWndProc(hwnd, msg, wParam, lParam uintptr) uintptr {
	if msg == wmDpiChanged && lParam != 0 {
		suggested := (*winRect)(unsafe.Pointer(lParam))
		if suggested != nil {
			sw := suggested.Right - suggested.Left
			sh := suggested.Bottom - suggested.Top
			if sw > 200 && sh > 200 {
				_, _, _ = procSetWndPos.Call(
					hwnd,
					0,
					uintptr(int(suggested.Left)),
					uintptr(int(suggested.Top)),
					uintptr(int(sw)),
					uintptr(int(sh)),
					swpNoZOrder|swpNoActivate,
				)
			}
		}
		return 0
	}
	dpiSubclassMu.Lock()
	prev := dpiPrevProc[hwnd]
	dpiSubclassMu.Unlock()
	if prev != 0 {
		r, _, _ := procCallWnd.Call(prev, hwnd, msg, wParam, lParam)
		return r
	}
	return 0
}

func installDpiChangeSubclass(hwnd uintptr) {
	if hwnd == 0 || procSetWndPtr.Find() != nil || procCallWnd.Find() != nil {
		return
	}
	// GWLP_WNDPROC = -4
	const gwlpWndProc = ^uintptr(3)
	dpiSubclassMu.Lock()
	if dpiWndProcCB == 0 {
		dpiWndProcCB = windows.NewCallback(dpiSubclassWndProc)
	}
	cb := dpiWndProcCB
	dpiSubclassMu.Unlock()

	prev, _, _ := procSetWndPtr.Call(hwnd, gwlpWndProc, cb)
	if prev != 0 {
		dpiSubclassMu.Lock()
		dpiPrevProc[hwnd] = prev
		dpiSubclassMu.Unlock()
	}
}

func runDesktopWindow(url string, cfgDir string) error {
	enableHighDPIAwareness()
	posX, posY, winW, winH := computeCenteredLargeRect(querySystemDPI())

	w := webview2.NewWithOptions(webview2.WebViewOptions{
		Debug:     false,
		AutoFocus: true,
		DataPath:  filepath.Join(cfgDir, "WebView2Cache"),
		WindowOptions: webview2.WindowOptions{
			Title:  "会员层级树状图与团队战力诊断系统 " + AppVersion,
			Width:  uint(winW),
			Height: uint(winH),
			Center: false,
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

	if hwnd := uintptr(w.Window()); hwnd != 0 {
		posX, posY, winW, winH = computeCenteredLargeRect(queryWindowDPI(hwnd))
		_, _, _ = procSetWndPos.Call(
			hwnd,
			0,
			uintptr(int(posX)),
			uintptr(int(posY)),
			uintptr(int(winW)),
			uintptr(int(winH)),
			swpNoZOrder|swpNoActivate|swpFrameChanged,
		)
		installDpiChangeSubclass(hwnd)
	}

	w.Navigate(url)
	w.Run()
	return nil
}
