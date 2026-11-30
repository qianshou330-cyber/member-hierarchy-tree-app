//go:build !windows

package main

import (
	"os"
	"syscall"
	"time"
)

func waitForProcessExit(pid int, timeoutMs uint32) {
	if pid <= 0 {
		return
	}
	deadline := time.Now().Add(time.Duration(timeoutMs) * time.Millisecond)
	for time.Now().Before(deadline) {
		p, err := os.FindProcess(pid)
		if err != nil {
			return
		}
		if err := p.Signal(syscall.Signal(0)); err != nil {
			return
		}
		time.Sleep(100 * time.Millisecond)
	}
}
