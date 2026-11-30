//go:build !windows

package main

import (
	"fmt"
	"os"
	"os/signal"
	"syscall"
)

func runDesktopWindow(url string, _ string) error {
	fmt.Printf("Desktop server listening at %s (press Ctrl+C to stop)\n", url)
	sig := make(chan os.Signal, 1)
	signal.Notify(sig, os.Interrupt, syscall.SIGTERM)
	<-sig
	return nil
}
