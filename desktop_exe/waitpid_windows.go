//go:build windows

package main

import (
	"syscall"
)

const winSynchronize = 0x00100000

func waitForProcessExit(pid int, timeoutMs uint32) {
	if pid <= 0 {
		return
	}
	h, err := syscall.OpenProcess(winSynchronize, false, uint32(pid))
	if err != nil || h == 0 {
		return
	}
	defer syscall.CloseHandle(h)
	_, _ = syscall.WaitForSingleObject(h, timeoutMs)
}
