//go:build !windows

package main

import (
	"fmt"
	"os"
	"path/filepath"
	"strings"
)

func showOpenDocumentDialog(testOpenPath string) (string, bool, error) {
	if strings.TrimSpace(testOpenPath) == "" {
		return "", true, nil
	}
	return testOpenPath, false, nil
}

func showSaveDocumentDialog(suggestedName string, testOutDir string) (string, bool, error) {
	dir := strings.TrimSpace(testOutDir)
	if dir == "" {
		dir = os.TempDir()
	}
	_ = os.MkdirAll(dir, 0o755)
	name := filepath.Base(suggestedName)
	if name == "" || name == "." || name == "/" {
		name = "会员层级树状图数据.xlsx"
	}
	if filepath.Ext(name) == "" {
		name += ".xlsx"
	}
	return filepath.Join(dir, name), false, nil
}

func showSavePngDialog(suggestedName string, testOutDir string) (string, bool, error) {
	dir := strings.TrimSpace(testOutDir)
	if dir == "" {
		dir = os.TempDir()
	}
	_ = os.MkdirAll(dir, 0o755)
	name := filepath.Base(suggestedName)
	if name == "" || name == "." || name == "/" {
		name = "subtree_export.png"
	}
	if !strings.HasSuffix(strings.ToLower(name), ".png") {
		name += ".png"
	}
	return filepath.Join(dir, name), false, nil
}

func showNativeMessageBox(title, message string) {
	fmt.Printf("[%s] %s\n", title, message)
}

func revealInFileManager(_ string) error {
	return nil
}
