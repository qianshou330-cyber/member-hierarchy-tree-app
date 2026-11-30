//go:build windows

package main

import (
	"os/exec"
	"path/filepath"
	"strings"
	"syscall"
	"unicode/utf16"
	"unsafe"
)

var (
	modComdlg32      = syscall.NewLazyDLL("comdlg32.dll")
	procGetOpenFileW = modComdlg32.NewProc("GetOpenFileNameW")
	procGetSaveFileW = modComdlg32.NewProc("GetSaveFileNameW")

	modUser32       = syscall.NewLazyDLL("user32.dll")
	procMessageBoxW = modUser32.NewProc("MessageBoxW")
)

const (
	ofnOverwritePrompt = 0x00000002
	ofnNoChangeDir     = 0x00000008
	ofnPathMustExist   = 0x00000800
	ofnFileMustExist   = 0x00001000
	ofnExplorer        = 0x00080000
)

type openFileNameW struct {
	lStructSize       uint32
	hwndOwner         uintptr
	hInstance         uintptr
	lpstrFilter       *uint16
	lpstrCustomFilter *uint16
	nMaxCustFilter    uint32
	nFilterIndex      uint32
	lpstrFile         *uint16
	nMaxFile          uint32
	lpstrFileTitle    *uint16
	nMaxFileTitle     uint32
	lpstrInitialDir   *uint16
	lpstrTitle        *uint16
	Flags             uint32
	nFileOffset       uint16
	nFileExtension    uint16
	lpstrDefExt       *uint16
	lCustData         uintptr
	lpfnHook          uintptr
	lpTemplateName    *uint16
	pvReserved        uintptr
	dwReserved        uint32
	FlagsEx           uint32
}

func utf16Filter(pairs []string) []uint16 {
	var buf []uint16
	for _, s := range pairs {
		buf = append(buf, utf16.Encode([]rune(s))...)
		buf = append(buf, 0)
	}
	buf = append(buf, 0)
	return buf
}

func showOpenDocumentDialog(_ string) (string, bool, error) {
	fileBuf := make([]uint16, 4096)
	filter := utf16Filter([]string{
		"Excel 工作簿 / JSON 数据 (*.xlsx;*.json)", "*.xlsx;*.json",
		"Excel 工作簿 (*.xlsx)", "*.xlsx",
		"JSON 数据文件 (*.json)", "*.json",
		"所有文件 (*.*)", "*.*",
	})
	title, _ := syscall.UTF16PtrFromString("打开会员层级数据文件")

	var ofn openFileNameW
	ofn.lStructSize = uint32(unsafe.Sizeof(ofn))
	ofn.lpstrFilter = &filter[0]
	ofn.nFilterIndex = 1
	ofn.lpstrFile = &fileBuf[0]
	ofn.nMaxFile = uint32(len(fileBuf))
	ofn.lpstrTitle = title
	ofn.Flags = ofnExplorer | ofnFileMustExist | ofnPathMustExist | ofnNoChangeDir

	ret, _, _ := procGetOpenFileW.Call(uintptr(unsafe.Pointer(&ofn)))
	if ret == 0 {
		return "", true, nil
	}
	return syscall.UTF16ToString(fileBuf), false, nil
}

func showSaveDocumentDialog(suggestedName string, _ string) (string, bool, error) {
	fileBuf := make([]uint16, 4096)
	if suggestedName != "" {
		enc := utf16.Encode([]rune(suggestedName))
		if len(enc) < len(fileBuf)-1 {
			copy(fileBuf, enc)
		}
	}
	filter := utf16Filter([]string{
		"Excel 5工作表公式簿 (*.xlsx)", "*.xlsx",
		"JSON 数据文件 (*.json)", "*.json",
	})
	title, _ := syscall.UTF16PtrFromString("另存为会员层级数据文件")
	defExt, _ := syscall.UTF16PtrFromString("xlsx")

	var ofn openFileNameW
	ofn.lStructSize = uint32(unsafe.Sizeof(ofn))
	ofn.lpstrFilter = &filter[0]
	ofn.nFilterIndex = 1
	if strings.HasSuffix(strings.ToLower(suggestedName), ".json") {
		ofn.nFilterIndex = 2
	}
	ofn.lpstrFile = &fileBuf[0]
	ofn.nMaxFile = uint32(len(fileBuf))
	ofn.lpstrTitle = title
	ofn.lpstrDefExt = defExt
	ofn.Flags = ofnExplorer | ofnOverwritePrompt | ofnPathMustExist | ofnNoChangeDir

	ret, _, _ := procGetSaveFileW.Call(uintptr(unsafe.Pointer(&ofn)))
	if ret == 0 {
		return "", true, nil
	}
	chosen := syscall.UTF16ToString(fileBuf)
	if filepath.Ext(chosen) == "" {
		if ofn.nFilterIndex == 2 {
			chosen += ".json"
		} else {
			chosen += ".xlsx"
		}
	}
	return chosen, false, nil
}

func showSavePngDialog(suggestedName string, _ string) (string, bool, error) {
	fileBuf := make([]uint16, 4096)
	if suggestedName != "" {
		enc := utf16.Encode([]rune(suggestedName))
		if len(enc) < len(fileBuf)-1 {
			copy(fileBuf, enc)
		}
	}
	filter := utf16Filter([]string{
		"高清 PNG 图片 (*.png)", "*.png",
	})
	title, _ := syscall.UTF16PtrFromString("保存子团队高清 PNG 图片")
	defExt, _ := syscall.UTF16PtrFromString("png")

	var ofn openFileNameW
	ofn.lStructSize = uint32(unsafe.Sizeof(ofn))
	ofn.lpstrFilter = &filter[0]
	ofn.nFilterIndex = 1
	ofn.lpstrFile = &fileBuf[0]
	ofn.nMaxFile = uint32(len(fileBuf))
	ofn.lpstrTitle = title
	ofn.lpstrDefExt = defExt
	ofn.Flags = ofnExplorer | ofnOverwritePrompt | ofnPathMustExist | ofnNoChangeDir

	ret, _, _ := procGetSaveFileW.Call(uintptr(unsafe.Pointer(&ofn)))
	if ret == 0 {
		return "", true, nil
	}
	chosen := syscall.UTF16ToString(fileBuf)
	if !strings.HasSuffix(strings.ToLower(chosen), ".png") {
		chosen += ".png"
	}
	return chosen, false, nil
}

func showNativeMessageBox(title, message string) {
	t, _ := syscall.UTF16PtrFromString(title)
	m, _ := syscall.UTF16PtrFromString(message)
	_, _, _ = procMessageBoxW.Call(0, uintptr(unsafe.Pointer(m)), uintptr(unsafe.Pointer(t)), 0x00000040)
}

func revealInFileManager(targetPath string) error {
	if targetPath == "" {
		return nil
	}
	return exec.Command("explorer.exe", "/select,"+targetPath).Start()
}
