#!/usr/bin/env python3
"""Pure Python 3.12 stdlib Dual-Runtime Frontend Builder (Milestone M3, F22-F36).

Generates BOTH:
  1. /home/antigravity/apps_script/TreeApp.html
     (Google Apps Script HtmlService Web App / 1280x820 Modal Dialog UI:
      standalone light/dark semantic CSS tokens + manual theme toggle,
      omits 1,061-row embedded data, wires all 9 Code.gs RPCs + 15s polling.)
  2. /home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/91cb1f46-df1f-48be-8a1a-5cc628953096/member_hierarchy_tree.html
     (Standalone generative_ui HTML Artifact: ZERO `:root` rules, ZERO host-internal
      tokens, ONLY allowlisted gstatic Tailwind CDN, embeds 1,061-row compact dataset
      with in-memory + localStorage persistence.)

Both outputs are assembled from ONE single-source DRY HTML/CSS/JS template core.
Zero third-party Python dependencies.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import tempfile
from typing import Any

DEFAULT_TREE_APP_PATH = Path("/home/antigravity/apps_script/TreeApp.html")
DEFAULT_DESKTOP_HTML_PATH = Path("/home/antigravity/desktop_exe/assets/desktop_app.html")
DEFAULT_ARTIFACT_PATH = Path(
    "/home/antigravity/.gemini/jetski/brain/v1/default/"
    "jetski_remote_agents_3p_devbox/91cb1f46-df1f-48be-8a1a-5cc628953096/"
    "member_hierarchy_tree.html"
)
TAILWIND_CDN_URL = "https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"


def _escape_json_for_script(obj: Any) -> str:
    """Serialize JSON safely for inline <script> embedding (prevents HTML5 script breakout)."""
    raw = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    return (
        raw.replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("&", "\\u0026")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def _atomic_write_text(target: Path, content: str) -> None:
    """Atomically write UTF-8 file without touching sibling files (e.g. .metadata.json)."""
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(
        dir=str(target.parent),
        prefix=f".{target.name}.",
        suffix=".tmp",
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(content)
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, target)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def _build_standalone_theme_style() -> str:
    """Standalone light/dark semantic variables ONLY for apps_script/TreeApp.html."""
    return """<style id="standalone-theme-tokens">
html,
html[data-theme="light"] {
  --background: #f8fafc;
  --content: #ffffff;
  --card: #ffffff;
  --sidebar: #f1f5f9;
  --card-border: #cbd5e1;
  --border: #e2e8f0;
  --foreground: #0f172a;
  --muted-foreground: #64748b;
  --placeholder: #94a3b8;
  --code-foreground: #334155;
  --primary: #2563eb;
  --primary-foreground: #ffffff;
  --secondary: #f1f5f9;
  --secondary-foreground: #0f172a;
  --accent: #e0f2fe;
  --link: #2563eb;
  --success: #16a34a;
  --warning: #d97706;
  --error: #dc2626;
  --chart-1: #2563eb;
  --chart-2: #16a34a;
  --chart-3: #d97706;
  --chart-4: #dc2626;
  --chart-5: #9333ea;
  --chart-6: #ec4899;
}
html[data-theme="dark"] {
  --background: #0f172a;
  --content: #111827;
  --card: #1e293b;
  --sidebar: #0b1220;
  --card-border: #334155;
  --border: #334155;
  --foreground: #f8fafc;
  --muted-foreground: #94a3b8;
  --placeholder: #64748b;
  --code-foreground: #e2e8f0;
  --primary: #3b82f6;
  --primary-foreground: #0b1120;
  --secondary: #1e293b;
  --secondary-foreground: #f8fafc;
  --accent: #1e3a5f;
  --link: #60a5fa;
  --success: #22c55e;
  --warning: #f59e0b;
  --error: #f87171;
  --chart-1: #3b82f6;
  --chart-2: #22c55e;
  --chart-3: #f59e0b;
  --chart-4: #f87171;
  --chart-5: #a855f7;
  --chart-6: #f472b6;
}
@media (prefers-color-scheme: dark) {
  html:not([data-theme="light"]) {
    --background: #0f172a;
    --content: #111827;
    --card: #1e293b;
    --sidebar: #0b1220;
    --card-border: #334155;
    --border: #334155;
    --foreground: #f8fafc;
    --muted-foreground: #94a3b8;
    --placeholder: #64748b;
    --code-foreground: #e2e8f0;
    --primary: #3b82f6;
    --primary-foreground: #0b1120;
    --secondary: #1e293b;
    --secondary-foreground: #f8fafc;
    --accent: #1e3a5f;
    --link: #60a5fa;
    --success: #22c55e;
    --warning: #f59e0b;
    --error: #f87171;
    --chart-1: #3b82f6;
    --chart-2: #22c55e;
    --chart-3: #f59e0b;
    --chart-4: #f87171;
    --chart-5: #a855f7;
    --chart-6: #f472b6;
  }
}
</style>"""


def _build_offline_tailwind_css() -> str:
    """Zero-CDN inline CSS utilities used ONLY in desktop_exe mode so the Windows .exe is 100% offline."""
    return r"""<style id="offline-tailwind-utilities">
.hidden { display: none !important; }
.inline-block { display: inline-block; }
.flex { display: flex; }
.grid { display: grid; }
.relative { position: relative; }
.flex-col { flex-direction: column; }
.flex-wrap { flex-wrap: wrap; }
.flex-1 { flex: 1 1 0%; }
.shrink-0 { flex-shrink: 0; }
.items-center { align-items: center; }
.items-start { align-items: flex-start; }
.items-stretch { align-items: stretch; }
.justify-between { justify-content: space-between; }
.justify-end { justify-content: flex-end; }
.order-2 { order: 2; }
.order-3 { order: 3; }
.grid-cols-2 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
.grid-cols-3 { grid-template-columns: repeat(3, minmax(0, 1fr)); }
.grid-cols-4 { grid-template-columns: repeat(4, minmax(0, 1fr)); }
.col-span-2 { grid-column: span 2 / span 2; }
.gap-0\.5 { gap: 0.125rem; }
.gap-1 { gap: 0.25rem; }
.gap-1\.5 { gap: 0.375rem; }
.gap-2 { gap: 0.5rem; }
.gap-2\.5 { gap: 0.625rem; }
.gap-x-2 { column-gap: 0.5rem; }
.gap-y-1\.5 { row-gap: 0.375rem; }
.m-0 { margin: 0; }
.ml-1 { margin-left: 0.25rem; }
.mr-1 { margin-right: 0.25rem; }
.mt-0\.5 { margin-top: 0.125rem; }
.mt-1 { margin-top: 0.25rem; }
.mt-2 { margin-top: 0.5rem; }
.p-0 { padding: 0; }
.p-2 { padding: 0.5rem; }
.p-2\.5 { padding: 0.625rem; }
.p-3 { padding: 0.75rem; }
.p-3\.5 { padding: 0.875rem; }
.p-4 { padding: 1rem; }
.pb-2 { padding-bottom: 0.5rem; }
.pt-1 { padding-top: 0.25rem; }
.pt-2 { padding-top: 0.5rem; }
.pt-2\.5 { padding-top: 0.625rem; }
.px-1\.5 { padding-left: 0.375rem; padding-right: 0.375rem; }
.px-2\.5 { padding-left: 0.625rem; padding-right: 0.625rem; }
.px-3 { padding-left: 0.75rem; padding-right: 0.75rem; }
.px-3\.5 { padding-left: 0.875rem; padding-right: 0.875rem; }
.py-0\.5 { padding-top: 0.125rem; padding-bottom: 0.125rem; }
.py-1 { padding-top: 0.25rem; padding-bottom: 0.25rem; }
.py-1\.5 { padding-top: 0.375rem; padding-bottom: 0.375rem; }
.py-2 { padding-top: 0.5rem; padding-bottom: 0.5rem; }
.py-2\.5 { padding-top: 0.625rem; padding-bottom: 0.625rem; }
.py-6 { padding-top: 1.5rem; padding-bottom: 1.5rem; }
.w-5 { width: 1.25rem; }
.w-6 { width: 1.5rem; }
.w-20 { width: 5rem; }
.w-24 { width: 6rem; }
.w-52 { width: 13rem; }
.w-full { width: 100%; }
.min-w-0 { min-width: 0; }
.min-h-0 { min-height: 0; }
.max-w-full { max-width: 100%; }
.max-w-md { max-width: 28rem; }
.max-w-lg { max-width: 32rem; }
.max-w-xl { max-width: 36rem; }
.max-w-3xl { max-width: 48rem; }
.overflow-auto { overflow: auto; }
.overflow-hidden { overflow: hidden; }
.overflow-x-auto { overflow-x: auto; }
.overflow-x-hidden { overflow-x: hidden; }
.overflow-y-auto { overflow-y: auto; }
.whitespace-nowrap { white-space: nowrap; }
.truncate { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.text-xs { font-size: 0.75rem; line-height: 1rem; }
.text-sm { font-size: 0.875rem; line-height: 1.25rem; }
.text-lg { font-size: 1.125rem; line-height: 1.75rem; }
.text-center { text-align: center; }
.text-left { text-align: left; }
.font-semibold { font-weight: 600; }
.font-bold { font-weight: 700; }
.antialiased { -webkit-font-smoothing: antialiased; -moz-osx-font-smoothing: grayscale; }
.cursor-pointer { cursor: pointer; }
.rounded-lg { border-radius: 0.5rem; }
.rounded-xl { border-radius: 0.75rem; }
.border { border-width: 1px; border-style: solid; border-color: var(--border, #e2e8f0); }
.border-b { border-bottom-width: 1px; border-bottom-style: solid; border-color: var(--border, #e2e8f0); }
.border-t { border-top-width: 1px; border-top-style: solid; border-color: var(--border, #e2e8f0); }
.bg-\[var\(--background\,\#f8fafc\)\] { background-color: var(--background, #f8fafc); }
.bg-\[var\(--card\,\#ffffff\)\] { background-color: var(--card, #ffffff); }
.text-\[var\(--foreground\,\#0f172a\)\] { color: var(--foreground, #0f172a); }
.border-\[var\(--border\,\#e2e8f0\)\] { border-color: var(--border, #e2e8f0); }
.hover\:border-\[var\(--primary\,\#2563eb\)\]:hover { border-color: var(--primary, #2563eb); }
.hover\:border-\[var\(--error\,\#dc2626\)\]:hover { border-color: var(--error, #dc2626); }
.space-y-0\.5 > :not([hidden]) ~ :not([hidden]) { margin-top: 0.125rem; }
.space-y-1 > :not([hidden]) ~ :not([hidden]) { margin-top: 0.25rem; }
.space-y-1\.5 > :not([hidden]) ~ :not([hidden]) { margin-top: 0.375rem; }
.space-y-2 > :not([hidden]) ~ :not([hidden]) { margin-top: 0.5rem; }
.space-y-2\.5 > :not([hidden]) ~ :not([hidden]) { margin-top: 0.625rem; }
.space-y-3 > :not([hidden]) ~ :not([hidden]) { margin-top: 0.75rem; }
@media (min-width: 640px) {
  .sm\:flex-row { flex-direction: row; }
  .sm\:flex-nowrap { flex-wrap: nowrap; }
  .sm\:items-center { align-items: center; }
  .sm\:justify-between { justify-content: space-between; }
  .sm\:order-none { order: 0; }
  .sm\:shrink-0 { flex-shrink: 0; }
  .sm\:hidden { display: none !important; }
  .sm\:w-56 { width: 14rem; }
  .sm\:w-64 { width: 16rem; }
  .sm\:grid-cols-3 { grid-template-columns: repeat(3, minmax(0, 1fr)); }
}
@media (min-width: 768px) {
  .md\:w-64 { width: 16rem; }
  .md\:grid-cols-4 { grid-template-columns: repeat(4, minmax(0, 1fr)); }
}
</style>"""


def _build_shared_css() -> str:
    """Shared structural, typography (>=12px), dark-safe pill & responsive CSS."""
    return """<style id="shared-app-styles">
*, *::before, *::after { box-sizing: border-box; }
html {
  margin: 0;
  padding: 0;
  width: 100%;
  height: 100%;
  font-size: 16px;
}
body {
  margin: 0;
  padding: 0;
  width: 100%;
  height: 100%;
  overflow-x: hidden;
  background-color: var(--background, #f8fafc);
  color: var(--foreground, #0f172a);
  font-size: 14px;
  line-height: 1.45;
  -webkit-font-smoothing: antialiased;
}
.hidden { display: none !important; }
.app-shell {
  display: flex;
  flex-direction: column;
  width: 100%;
  height: 100vh;
  height: 100dvh;
  overflow: hidden;
  background-color: var(--background, #f8fafc);
  color: var(--foreground, #0f172a);
}
.tabular-nums { font-variant-numeric: tabular-nums; }
.surface-card {
  background-color: var(--card, #ffffff);
  border: 1px solid var(--border, #e2e8f0);
  color: var(--foreground, #0f172a);
}
.surface-sub {
  background-color: var(--secondary, var(--background, #f1f5f9));
  border: 1px solid var(--border, #e2e8f0);
  color: var(--foreground, #0f172a);
}
.surface-content {
  background-color: var(--content, var(--card, #ffffff));
}
.surface-secondary {
  background-color: var(--secondary, var(--background, #f1f5f9));
}
.desktop-kpi-strip { display: none; }
.mobile-only-flex { display: inline-flex; }
@media (min-width: 640px) {
  .mobile-only-flex { display: none; }
}
@media (min-width: 768px) {
  .desktop-kpi-strip { display: inline-flex; }
}
.text-muted { color: color-mix(in srgb, var(--muted-foreground, #64748b) 78%, var(--foreground, #0f172a)); }
.text-pos { color: color-mix(in srgb, var(--success, #16a34a) 50%, var(--foreground, #0f172a)); }
.text-neg { color: color-mix(in srgb, var(--error, #dc2626) 50%, var(--foreground, #0f172a)); }
.text-warn { color: color-mix(in srgb, var(--warning, #d97706) 50%, var(--foreground, #0f172a)); }
.text-prim { color: color-mix(in srgb, var(--primary, #2563eb) 50%, var(--foreground, #0f172a)); }

.pill-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 3px;
  font-size: 12px;
  line-height: 1.2;
  padding: 4px 8px;
  border-radius: 6px;
  border: 1px solid var(--border, #e2e8f0);
  background-color: var(--card, #ffffff);
  color: var(--foreground, #0f172a);
  cursor: pointer;
  white-space: nowrap;
  transition: border-color 0.12s ease, box-shadow 0.12s ease;
}
.pill-btn:not([data-active="true"]):not(.btn-primary):not(.btn-danger):not(.btn-danger-outline):hover:not(:disabled) {
  border-color: var(--primary, #2563eb);
  background-color: color-mix(in srgb, var(--primary, #2563eb) 10%, var(--card, #ffffff));
}
.pill-btn:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}
.pill-btn[data-active="true"],
.pill-btn.btn-primary {
  background-color: var(--primary, #2563eb);
  border-color: var(--primary, #2563eb);
  color: var(--primary-foreground, var(--background, #ffffff));
  font-weight: 600;
}
.pill-btn[data-active="true"]:hover:not(:disabled),
.pill-btn.btn-primary:hover:not(:disabled) {
  background-color: var(--primary, #2563eb);
  border-color: var(--primary, #2563eb);
  color: var(--primary-foreground, var(--background, #ffffff));
  box-shadow: 0 0 0 2px color-mix(in srgb, var(--primary, #2563eb) 32%, transparent);
}
.pill-btn.btn-danger {
  background-color: color-mix(in srgb, var(--error, #dc2626) 72%, #000000);
  border-color: color-mix(in srgb, var(--error, #dc2626) 72%, #000000);
  color: #ffffff;
  font-weight: 600;
}
.pill-btn.btn-danger:hover:not(:disabled) {
  background-color: color-mix(in srgb, var(--error, #dc2626) 62%, #000000);
  border-color: color-mix(in srgb, var(--error, #dc2626) 62%, #000000);
  color: #ffffff;
}
.pill-btn.btn-danger-outline {
  border-color: color-mix(in srgb, var(--error, #dc2626) 55%, var(--border, #e2e8f0));
  color: color-mix(in srgb, var(--error, #dc2626) 50%, var(--foreground, #0f172a));
  background-color: color-mix(in srgb, var(--error, #dc2626) 8%, var(--card, #ffffff));
}
.pill-btn.btn-danger-outline:hover:not(:disabled) {
  border-color: var(--error, #dc2626);
  color: color-mix(in srgb, var(--error, #dc2626) 50%, var(--foreground, #0f172a));
  background-color: color-mix(in srgb, var(--error, #dc2626) 16%, var(--card, #ffffff));
}

.badge {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  font-size: 12px;
  line-height: 1.25;
  padding: 2px 7px;
  border-radius: 999px;
  white-space: nowrap;
  font-weight: 600;
}
.badge-success {
  background-color: color-mix(in srgb, var(--success, #16a34a) 15%, transparent);
  color: color-mix(in srgb, var(--success, #16a34a) 50%, var(--foreground, #0f172a));
}
.badge-warning {
  background-color: color-mix(in srgb, var(--warning, #d97706) 16%, transparent);
  color: color-mix(in srgb, var(--warning, #d97706) 50%, var(--foreground, #0f172a));
}
.badge-error {
  background-color: color-mix(in srgb, var(--error, #dc2626) 15%, transparent);
  color: color-mix(in srgb, var(--error, #dc2626) 50%, var(--foreground, #0f172a));
}
.badge-primary {
  background-color: color-mix(in srgb, var(--primary, #2563eb) 15%, transparent);
  color: color-mix(in srgb, var(--primary, #2563eb) 50%, var(--foreground, #0f172a));
}
.badge-neutral {
  background-color: color-mix(in srgb, var(--muted-foreground, #64748b) 15%, transparent);
  color: color-mix(in srgb, var(--muted-foreground, #64748b) 50%, var(--foreground, #0f172a));
}

.field-input {
  width: 100%;
  font-size: 13px;
  line-height: 1.35;
  padding: 6px 10px;
  border-radius: 7px;
  border: 1px solid var(--border, #e2e8f0);
  background-color: var(--content, var(--card, #ffffff));
  color: var(--foreground, #0f172a);
  outline: none;
}
.field-input:focus {
  border-color: var(--primary, #2563eb);
  box-shadow: 0 0 0 2px color-mix(in srgb, var(--primary, #2563eb) 20%, transparent);
}
.field-input[readonly] {
  background-color: var(--secondary, var(--background, #f1f5f9));
  color: color-mix(in srgb, var(--muted-foreground, #64748b) 78%, var(--foreground, #0f172a));
}

.select-ctrl {
  font-size: 12px;
  line-height: 1.2;
  padding: 3px 7px;
  border-radius: 6px;
  border: 1px solid var(--border, #e2e8f0);
  background-color: var(--card, #ffffff);
  color: var(--foreground, #0f172a);
  outline: none;
  max-width: 100%;
  min-width: 0;
}

/* Tree Canvas & Synced Ruler */
#tree-view-wrap {
  display: flex;
  flex-direction: column;
  flex: 1 1 0%;
  min-width: 0;
  min-height: 0;
  position: relative;
}
#level-ruler {
  position: relative;
  height: 34px;
  flex-shrink: 0;
  overflow: hidden;
  background-color: var(--sidebar, var(--background, #f1f5f9));
  border-bottom: 1px solid var(--border, #e2e8f0);
  user-select: none;
}
.ruler-col-label {
  position: absolute;
  top: 4px;
  left: 0;
  height: 26px;
  display: flex;
  align-items: center;
  padding: 0 10px;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 600;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  background-color: var(--card, #ffffff);
  border: 1px solid var(--border, #e2e8f0);
  color: var(--foreground, #0f172a);
  will-change: transform;
}
#tree-viewport-box {
  display: flex;
  flex-direction: column;
  flex: 1 1 0%;
  min-width: 0;
  min-height: 0;
  position: relative;
  overflow: hidden;
}
#tree-svg {
  flex: 1 1 0%;
  width: 100%;
  height: 100%;
  min-height: 0;
  display: block;
  touch-action: none;
  cursor: default;
  background-color: var(--background, #f8fafc);
}
#tree-svg.dragging, #tree-svg.panning, #tree-svg.dragging-node { cursor: grabbing; }
#tree-svg.marquee-selecting { cursor: crosshair; }
#tree-svg text, .text-measure-svg text {
  font-variant-numeric: tabular-nums;
  text-rendering: auto;
  user-select: none;
}
.tree-card-group { cursor: pointer; }
.tree-card-group:hover .card-bg-rect {
  stroke: var(--primary, #2563eb);
}
.tree-card-group.drag-source-dimmed { opacity: 0.30 !important; }
.tree-card-group.cut-pending-card { opacity: 0.45 !important; }
.tree-card-group.cut-pending-card .card-bg-rect {
  stroke: #d97706 !important;
  stroke-dasharray: 6,3 !important;
  stroke-width: 2.2 !important;
}
.tree-card-group.card-hold-armed .card-bg-rect {
  stroke: #10b981 !important;
  stroke-width: 2.8 !important;
  filter: drop-shadow(0 4px 10px rgba(16, 185, 129, 0.35));
}

/* Main workspace & Edit Drawer responsive behavior */
#workspace-row {
  display: flex;
  flex: 1 1 0%;
  min-height: 0;
  min-width: 0;
  overflow: hidden;
  position: relative;
}
#main-stage {
  display: flex;
  flex-direction: column;
  flex: 1 1 0%;
  min-width: 0;
  min-height: 0;
  overflow: hidden;
}
#edit-drawer {
  width: 400px;
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  border-left: 1px solid var(--border, #e2e8f0);
  background-color: var(--card, #ffffff);
  color: var(--foreground, #0f172a);
  min-height: 0;
  overflow: hidden;
}
#edit-drawer-panel {
  display: flex;
  flex-direction: column;
  width: 100%;
  height: 100%;
  min-height: 0;
  background-color: var(--card, #ffffff);
}

/* Secondary controls & Mobile <640px responsive rules */
#secondary-controls {
  display: flex;
  flex-direction: column;
  align-items: stretch;
  gap: 4px;
  overflow-x: hidden;
}
#btn-mobile-controls { display: none; }

@media (max-width: 639px) {
  #btn-mobile-controls { display: inline-flex; }
  #secondary-controls {
    display: none;
    flex-direction: column;
    align-items: stretch;
    gap: 8px;
    padding: 8px 10px;
    border-top: 1px solid var(--border, #e2e8f0);
    background-color: var(--sidebar, var(--background, #f1f5f9));
    max-height: 52vh;
    overflow-y: auto;
    overflow-x: hidden;
  }
  #secondary-controls.mobile-open {
    display: flex;
  }
}

@media (max-width: 767px) {
  #mode-badge { display: none; }
  #edit-drawer {
    position: fixed;
    inset: 0;
    width: 100%;
    z-index: 50;
    border-left: none;
    background-color: rgba(15, 23, 42, 0.55);
    justify-content: flex-end;
    align-items: stretch;
  }
  #edit-drawer-panel {
    height: auto;
    max-height: 90vh;
    border-radius: 16px 16px 0 0;
    border-top: 1px solid var(--border, #e2e8f0);
    box-shadow: 0 -10px 30px rgba(0, 0, 0, 0.25);
  }
}

/* Modal overlay */
.modal-backdrop {
  position: fixed;
  inset: 0;
  z-index: 60;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 12px;
  background-color: rgba(15, 23, 42, 0.55);
}
.modal-card {
  width: 100%;
  min-width: 0;
  max-height: 90vh;
  overflow-y: auto;
  overflow-x: hidden;
  overflow-wrap: anywhere;
  word-break: break-word;
  border-radius: 12px;
  background-color: var(--card, #ffffff);
  border: 1px solid var(--border, #e2e8f0);
  color: var(--foreground, #0f172a);
  box-shadow: 0 20px 50px rgba(0, 0, 0, 0.25);
}
.modal-card > *,
#drawer-error {
  min-width: 0;
  overflow-wrap: anywhere;
  word-break: break-word;
}

/* Tables */
.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 12px;
}
.data-table th, .data-table td {
  padding: 7px 9px;
  border-bottom: 1px solid var(--border, #e2e8f0);
  text-align: left;
  white-space: nowrap;
}
.data-table th {
  position: sticky;
  top: 0;
  z-index: 5;
  background-color: var(--sidebar, var(--background, #f1f5f9));
  color: color-mix(in srgb, var(--muted-foreground, #64748b) 78%, var(--foreground, #0f172a));
  font-weight: 600;
}
.data-table tbody tr:hover {
  background-color: color-mix(in srgb, var(--primary, #2563eb) 7%, transparent);
}
.data-table tbody tr[data-selected="true"] {
  background-color: color-mix(in srgb, var(--primary, #2563eb) 14%, transparent);
}

/* Scrollable panels */
.scroll-pane {
  flex: 1 1 0%;
  min-height: 0;
  min-width: 0;
  overflow-y: auto;
  overflow-x: hidden;
}
.radar-grid-3 {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
}
.radar-grid-2 {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}
@media (max-width: 1023px) {
  .radar-grid-3 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 639px) {
  .radar-grid-3, .radar-grid-2 { grid-template-columns: minmax(0, 1fr); }
}

/* Search dropdown & wrapping guards */
#search-results {
  position: absolute;
  top: calc(100% + 4px);
  left: 0;
  right: 0;
  z-index: 45;
  max-height: 360px;
  overflow-y: auto;
  overflow-x: hidden;
  border-radius: 10px;
  background-color: var(--card, #ffffff);
  border: 1px solid var(--card-border, var(--border, #cbd5e1));
  box-shadow: 0 12px 28px rgba(0, 0, 0, 0.16);
}
.search-row-btn {
  width: 100%;
  min-width: 0;
  max-width: 100%;
  text-align: left;
  padding: 8px 10px;
  font-size: 12px;
  border: none;
  border-bottom: 1px solid var(--border, #e2e8f0);
  background: transparent;
  color: var(--foreground, #0f172a);
  cursor: pointer;
  display: flex;
  flex-direction: column;
  gap: 2px;
  overflow-wrap: anywhere;
  word-break: break-word;
}
.search-row-btn > div {
  width: 100%;
  min-width: 0;
  max-width: 100%;
  overflow-wrap: anywhere;
  word-break: break-word;
}
.search-row-btn span {
  min-width: 0;
  overflow-wrap: anywhere;
  word-break: break-word;
}
.search-row-btn:hover {
  background-color: color-mix(in srgb, var(--primary, #2563eb) 10%, transparent);
}
#peer-update-text,
#gas-offline-text,
#focus-banner-text {
  min-width: 0;
  max-width: 100%;
  overflow-wrap: anywhere;
  word-break: break-word;
}
#drawer-breadcrumb {
  min-width: 0;
  max-width: 100%;
  overflow: hidden;
}
#drawer-breadcrumb .pill-btn {
  display: inline-block;
  max-width: 100%;
  overflow: hidden;
  text-overflow: ellipsis;
  vertical-align: middle;
}
#drawer-breadcrumb span {
  min-width: 0;
  max-width: 100%;
  overflow-wrap: anywhere;
  word-break: break-word;
}
#radar-kpi-cards > div,
#radar-drilldown-panel,
#radar-drilldown-panel > div > div {
  min-width: 0;
  max-width: 100%;
  overflow-wrap: anywhere;
  word-break: break-word;
}
#radar-kpi-cards > div {
  overflow: hidden;
}
#radar-drilldown-panel button,
#radar-growth-list button,
#radar-cashflow-list button,
#radar-bleeding-list button,
#radar-stagnation-list button {
  min-width: 0;
  max-width: 100%;
  overflow: hidden;
}

#app-toast {
  position: fixed;
  bottom: 34px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 80;
  max-width: min(520px, calc(100vw - 32px));
  padding: 9px 16px;
  border-radius: 10px;
  font-size: 12px;
  font-weight: 600;
  overflow-wrap: anywhere;
  word-break: break-word;
  background-color: var(--card, #ffffff);
  border: 1px solid var(--primary, #2563eb);
  color: var(--foreground, #0f172a);
  box-shadow: 0 12px 30px rgba(0, 0, 0, 0.22);
}
#tree-viewport-box:focus {
  outline: none;
}
#tab-quick-bar {
  position: absolute;
  z-index: 45;
  left: 16px;
  top: 12px;
  max-width: min(920px, calc(100% - 32px));
  background-color: var(--card, #ffffff);
  border: 2px solid var(--primary, #2563eb);
  border-radius: 10px;
  padding: 8px 10px;
  box-shadow: 0 14px 36px rgba(15, 23, 42, 0.26);
}
#tab-quick-bar input.quick-inp {
  height: 28px;
  padding: 2px 7px;
  font-size: 12px;
  border-radius: 6px;
  border: 1px solid var(--card-border, var(--border, #cbd5e1));
  background-color: var(--background, #f8fafc);
  color: var(--foreground, #0f172a);
  min-width: 0;
}
#tab-quick-bar input.quick-inp:focus {
  outline: none;
  border-color: var(--primary, #2563eb);
  box-shadow: 0 0 0 2px color-mix(in srgb, var(--primary, #2563eb) 22%, transparent);
}
.dirty-dot {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 2px 8px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 700;
  background-color: color-mix(in srgb, var(--warning, #d97706) 18%, transparent);
  color: var(--warning, #d97706);
}
#collab-presence-pill {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 3px 9px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
  border: 1px solid color-mix(in srgb, var(--success, #16a34a) 45%, var(--border, #e2e8f0));
  background-color: color-mix(in srgb, var(--success, #16a34a) 14%, var(--card, #ffffff));
  color: color-mix(in srgb, var(--success, #16a34a) 55%, var(--foreground, #0f172a));
  white-space: nowrap;
  max-width: 320px;
  overflow: hidden;
  text-overflow: ellipsis;
}
#empty-workspace-card {
  position: absolute;
  inset: 0;
  z-index: 25;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
  background-color: var(--background, #f8fafc);
}
.empty-welcome-box {
  width: 100%;
  max-width: 580px;
  border-radius: 16px;
  padding: 28px 24px;
  background-color: var(--card, #ffffff);
  border: 2px dashed var(--card-border, #cbd5e1);
  box-shadow: 0 12px 34px rgba(15, 23, 42, 0.08);
  text-align: center;
}
#drop-file-overlay {
  position: fixed;
  inset: 0;
  z-index: 90;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: rgba(37, 99, 235, 0.16);
  backdrop-filter: blur(2px);
  pointer-events: none;
}
.drop-file-box {
  padding: 24px 36px;
  border-radius: 16px;
  background-color: var(--card, #ffffff);
  border: 2px dashed var(--primary, #2563eb);
  color: var(--foreground, #0f172a);
  font-size: 16px;
  font-weight: 700;
  box-shadow: 0 20px 50px rgba(0, 0, 0, 0.22);
}
@keyframes remotePulseStroke {
  0% { stroke: #10b981; stroke-width: 3.4; }
  50% { stroke: #34d399; stroke-width: 2.6; }
  100% { stroke: #10b981; stroke-width: 1.4; }
}
.remote-flash-card .card-bg-rect {
  animation: remotePulseStroke 1.8s ease-out;
  stroke: #10b981 !important;
}
.upd-progress-track {
  width: 100%;
  height: 12px;
  border-radius: 999px;
  overflow: hidden;
  background-color: var(--secondary, #e2e8f0);
  border: 1px solid var(--border, #cbd5e1);
}
.upd-progress-fill {
  height: 100%;
  width: 0%;
  border-radius: 999px;
  background: linear-gradient(90deg, var(--primary, #2563eb), #10b981);
  transition: width 0.2s ease;
}
.backup-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 6px 8px;
  border-radius: 8px;
  border: 1px solid var(--border, #e2e8f0);
  background-color: var(--card, #ffffff);
}
#multi-select-bar, #cut-clipboard-bar {
  position: absolute;
  z-index: 44;
  left: 50%;
  top: 10px;
  transform: translateX(-50%);
  max-width: calc(100% - 24px);
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
  padding: 6px 10px;
  border-radius: 10px;
  background-color: var(--card, #ffffff);
  border: 2px solid var(--primary, #2563eb);
  box-shadow: 0 10px 28px rgba(15, 23, 42, 0.20);
  font-size: 12px;
}
#cut-clipboard-bar {
  border-color: #d97706;
  top: 52px;
}
#inline-card-editor {
  position: absolute;
  z-index: 60;
  width: 440px;
  max-width: calc(100% - 24px);
  background-color: var(--card, #ffffff);
  color: var(--foreground, #0f172a);
  border: 2px solid var(--primary, #2563eb);
  border-radius: 12px;
  padding: 10px 12px;
  box-shadow: 0 18px 46px rgba(15, 23, 42, 0.28);
  font-size: 12px;
}
#inline-card-editor input.ie-inp,
#canvas-context-menu input.ie-inp {
  height: 28px;
  padding: 2px 7px;
  font-size: 12px;
  border-radius: 6px;
  border: 1px solid var(--card-border, var(--border, #cbd5e1));
  background-color: var(--background, #f8fafc);
  color: var(--foreground, #0f172a);
  width: 100%;
  min-width: 0;
}
#inline-card-editor input.ie-inp:focus,
#canvas-context-menu input.ie-inp:focus {
  outline: none;
  border-color: var(--primary, #2563eb);
  box-shadow: 0 0 0 2px color-mix(in srgb, var(--primary, #2563eb) 22%, transparent);
}
#canvas-context-menu {
  position: fixed;
  z-index: 80;
  width: 268px;
  max-width: calc(100vw - 16px);
  background-color: var(--card, #ffffff);
  color: var(--foreground, #0f172a);
  border: 1px solid var(--card-border, #cbd5e1);
  border-radius: 10px;
  padding: 5px;
  box-shadow: 0 16px 40px rgba(15, 23, 42, 0.24);
  font-size: 12px;
}
.ctx-item,
.ctx-menu-item {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  padding: 6px 9px;
  border-radius: 6px;
  border: none;
  background: transparent;
  color: inherit;
  text-align: left;
  cursor: pointer;
  font-size: 12px;
  line-height: 1.35;
}
.ctx-item:hover:not(:disabled),
.ctx-menu-item:hover:not(:disabled) {
  background-color: color-mix(in srgb, var(--primary, #2563eb) 11%, transparent);
}
.ctx-item:disabled,
.ctx-menu-item:disabled { opacity: 0.42; cursor: not-allowed; }
.ctx-item.ctx-danger,
.ctx-menu-item.danger { color: var(--error, #dc2626); }
.ctx-menu-item.danger:hover:not(:disabled) {
  background-color: rgba(220, 38, 38, 0.1);
}
.ctx-kbd {
  font-size: 10px;
  font-weight: 600;
  color: var(--muted-foreground, #64748b);
  padding: 1px 5px;
  border-radius: 4px;
  background-color: color-mix(in srgb, var(--border, #e2e8f0) 65%, transparent);
  white-space: nowrap;
  flex-shrink: 0;
}
.ctx-kbd:empty { display: none; }
.ctx-sep,
.ctx-menu-sep { height: 1px; margin: 4px 2px; background-color: var(--border, #e2e8f0); }
#tree-minimap-box {
  position: absolute;
  right: 14px;
  bottom: 14px;
  z-index: 35;
  border-radius: 10px;
  border: 1px solid var(--card-border, #cbd5e1);
  background-color: color-mix(in srgb, var(--card, #ffffff) 92%, transparent);
  backdrop-filter: blur(6px);
  box-shadow: 0 8px 24px rgba(15, 23, 42, 0.16);
  overflow: hidden;
  user-select: none;
}
#tree-minimap-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 4px 8px;
  font-size: 11px;
  font-weight: 700;
  border-bottom: 1px solid var(--border, #e2e8f0);
  color: var(--foreground, #0f172a);
}
#tree-minimap-canvas {
  display: block;
  width: 212px;
  height: 136px;
  cursor: crosshair;
}
#tree-minimap-toggle-btn {
  position: absolute;
  right: 14px;
  bottom: 14px;
  z-index: 35;
  box-shadow: 0 6px 18px rgba(15, 23, 42, 0.16);
}
.tag-chip {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 2px 7px;
  border-radius: 999px;
  font-size: 11px;
  font-weight: 600;
  border: 1px solid currentColor;
  white-space: nowrap;
  cursor: pointer;
}
.tag-color-dot {
  width: 14px;
  height: 14px;
  border-radius: 999px;
  border: 2px solid transparent;
  cursor: pointer;
  flex-shrink: 0;
}
.tag-color-dot[data-selected="true"] {
  border-color: var(--foreground, #0f172a);
  transform: scale(1.15);
}
.crumb-btn {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  padding: 1px 6px;
  border-radius: 5px;
  border: 1px solid transparent;
  background: transparent;
  color: var(--foreground, #0f172a);
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
}
.crumb-btn:hover {
  background-color: color-mix(in srgb, var(--primary, #2563eb) 14%, transparent);
  border-color: color-mix(in srgb, var(--primary, #2563eb) 35%, transparent);
}
.region-radar-grid {
  display: grid;
  grid-template-columns: minmax(290px, 345px) minmax(0, 1fr);
  gap: 12px;
  align-items: start;
}
@media (max-width: 1024px) {
  .region-radar-grid { grid-template-columns: 1fr; }
}
#region-rank-table th,
#region-rank-table td {
  padding: 5px 6px;
  font-size: 11.5px;
}
.power-bar-track {
  width: 38px;
  height: 7px;
  border-radius: 999px;
  background-color: var(--secondary, #e2e8f0);
  overflow: hidden;
  display: inline-block;
  vertical-align: middle;
}
.power-bar-fill {
  height: 100%;
  border-radius: 999px;
  background: linear-gradient(90deg, #2563eb, #10b981);
}
</style>"""


def _build_html_body(mode: str) -> str:
    """Shared semantic HTML body shell exposing all canonical controls across desktop_exe, artifact, and apps_script."""
    is_desktop = mode == "desktop_exe"
    theme_toggle_slot = (
        '<button type="button" data-testid="btn-theme-toggle" id="btn-theme-toggle" '
        'class="pill-btn" title="切换深浅主题">🌓 主题</button>'
        if mode in ("apps_script", "desktop_exe")
        else ""
    )
    desktop_file_bar = (
        '<div id="desktop-file-bar" data-testid="desktop-file-bar" class="flex flex-wrap items-center gap-1.5 pb-1 border-b border-[var(--border,#e2e8f0)]">'
        '<button type="button" data-testid="btn-file-open" id="btn-file-open" class="pill-btn" title="打开本地 .xlsx 或 .json (Ctrl+O)">📂 打开</button>'
        '<button type="button" data-testid="btn-file-save" id="btn-file-save" class="pill-btn btn-primary" title="保存到当前文件 (Ctrl+S)">💾 保存</button>'
        '<button type="button" data-testid="btn-file-save-as" id="btn-file-save-as" class="pill-btn" title="另存为标准 5 工作表 Excel 或 JSON (Ctrl+Shift+S)">💾 另存为</button>'
        '<button type="button" data-testid="btn-topbar-import-backend" id="btn-topbar-import-backend" class="pill-btn" style="border-color:color-mix(in srgb,var(--success,#16a34a) 45%,var(--border,#e2e8f0));color:var(--success,#15803d);font-weight:700;" title="导入后台导出的用户数据 .xlsx/.csv：自动识别新增分支与更新资金，100% 保护原姓名/地区/标签">📥 导入后台新表</button>'
        '<span id="doc-filename-badge" data-testid="doc-filename-badge" class="badge badge-neutral">空白工作区</span>'
        '<span id="doc-dirty-dot" data-testid="doc-dirty-dot" class="dirty-dot hidden">● 未保存</span>'
        '<span id="web-server-badge" data-testid="web-server-badge" class="badge badge-pos hidden" title="所有修改已通过 50ms SSE 实时写入服务器 master.xlsx">🌐 云端权威主库 · 50ms 实时同步</span>'
        '<span id="web-readonly-badge" data-testid="web-readonly-badge" class="badge badge-warn hidden" title="当前通过仅查看只读链接进入，50ms 实时跟随最新数据但禁止修改">👁️ 仅查看只读模式</span>'
        '<span class="flex-1"></span>'
        '<button type="button" data-testid="btn-web-change-nick" id="btn-web-change-nick" class="pill-btn hidden" title="点击修改在线同事看到的协作昵称">👤 协作成员 ✎</button>'
        '<button type="button" data-testid="collab-presence-pill" id="collab-presence-pill" class="hidden" title="点击查看在线协作成员或管理协作房间">🟢 实时同步中 · 1人在线</button>'
        '<button type="button" data-testid="btn-share-collab-link" id="btn-share-collab-link" class="pill-btn btn-primary" title="一键生成免密分享链接（含同步编辑链接 + 仅查看只读链接），点开即 50ms 同步协作">🔗 分享链接</button>'
        '<button type="button" data-testid="btn-web-download-xlsx" id="btn-web-download-xlsx" class="pill-btn hidden" title="下载服务器当前最新完整 5 工作表 Excel 主表">📥 下载最新 Excel</button>'
        '<button type="button" data-testid="btn-web-copy-invite" id="btn-web-copy-invite" class="pill-btn hidden" title="获取桌面 EXE 一键接入本服务器的实时协作邀请码">📋 复制桌面版邀请码</button>'
        '<button type="button" data-testid="btn-web-backups" id="btn-web-backups" class="pill-btn hidden" title="查看服务器自动快照并一键回滚">⏪ 历史备份回滚</button>'
        '<button type="button" data-testid="btn-web-logout" id="btn-web-logout" class="pill-btn hidden" title="清除登录状态并退出当前会话">🚪 退出登录</button>'
        '<button type="button" data-testid="btn-open-collab" id="btn-open-collab" class="pill-btn" title="管理专属云服务器连接、局域网主机或 Google Sheets 房间">🌐 多人协作</button>'
        '<button type="button" data-testid="btn-gh-check-update" id="btn-gh-check-update" class="pill-btn" title="检查公开软件版本（免Token）与私有源表格">🔄 检查更新</button>'
        '<button type="button" data-testid="btn-open-gsheet-sync" id="btn-open-gsheet-sync" class="pill-btn" title="同步到私有 Google Sheets 云端备份">☁️ Google Sheets</button>'
        '<button type="button" data-testid="btn-open-gh-settings" id="btn-open-gh-settings" class="pill-btn" title="配置软件更新、私有仓库、云端备份与历史备份恢复">⚙️ 更新与设置</button>'
        '</div>'
        if is_desktop
        else ""
    )
    if mode == "apps_script":
        mode_extra_actions = (
            '<button type="button" data-testid="btn-sync-derived" id="btn-sync-derived" '
            'class="pill-btn" title="重算Sheet2-4派生表">🔄 同步派生表</button>'
            '<button type="button" data-testid="btn-check-integrity" id="btn-check-integrity" '
            'class="pill-btn" title="校验环路/重复/异常根">🛡️ 完整性体检</button>'
            '<a data-testid="link-spreadsheet" id="link-spreadsheet" href="#" target="_blank" '
            'rel="noopener noreferrer" class="pill-btn hidden" title="打开Google协作主表">📊 主表</a>'
        )
    elif is_desktop:
        mode_extra_actions = (
            '<button type="button" data-testid="btn-export-png-top" id="btn-export-png-top" '
            'class="pill-btn" title="导出当前聚焦子团队或当前视图为高清 PNG">📸 导出高清PNG</button>'
        )
    else:
        mode_extra_actions = (
            '<button type="button" data-testid="btn-export-png-top" id="btn-export-png-top" '
            'class="pill-btn" title="导出当前聚焦子团队或当前视图为高清 PNG">📸 导出高清PNG</button>'
            '<button type="button" data-testid="btn-reset-demo" id="btn-reset-demo" '
            'class="pill-btn" title="清除本地修改恢复初始数据">↺ 恢复初始</button>'
        )
    right_actions_cls = (
        "flex items-center gap-1.5 shrink-0 order-2 sm:order-none"
        if mode in ("apps_script", "desktop_exe")
        else "mobile-only-flex items-center gap-1.5 shrink-0 order-2 sm:order-none"
    )
    return f"""<div id="app-shell" class="app-shell bg-[var(--background,#f8fafc)] text-[var(--foreground,#0f172a)]">
  <!-- Drag-and-Drop File Overlay -->
  <div id="drop-file-overlay" class="hidden">
    <div class="drop-file-box">📥 松开鼠标智能导入 .xlsx / .csv / .json（后台表自动安全合并，绝不覆盖原姓名/地区/标签）</div>
  </div>
  <!-- Compact Top Header -->
  <header class="shrink-0 bg-[var(--card,#ffffff)] border-b border-[var(--border,#e2e8f0)] px-3 py-1 flex flex-col gap-1">
    {desktop_file_bar}
    <!-- Row 1: Title + Live KPI Summary + Search + Mobile Controls Toggle -->
    <div id="header-row-1" class="flex flex-wrap sm:flex-nowrap items-center justify-between gap-x-2 gap-y-1.5 min-w-0">
      <div class="flex items-center gap-2 min-w-0 flex-1">
        <span id="app-title" class="text-sm font-bold whitespace-nowrap truncate min-w-0 sm:shrink-0">🌳 会员层级树状图与战力诊断</span>
        <span id="mode-badge" class="badge badge-primary shrink-0"></span>
        <div id="header-kpi-strip" class="desktop-kpi-strip items-center gap-1.5 text-xs tabular-nums text-muted truncate min-w-0"></div>
      </div>
      <div class="relative w-full sm:w-56 md:w-64 order-3 sm:order-none shrink-0">
        <input
          type="text"
          data-testid="search-input"
          id="search-input"
          class="field-input text-xs py-1 px-2.5"
          placeholder="搜手机号 / ID / 姓名 / 备注…"
          aria-label="搜索会员"
          aria-controls="search-results"
          autocomplete="off"
        />
        <div data-testid="search-results" id="search-results" role="listbox" class="hidden"></div>
      </div>
      <div class="{right_actions_cls}">
        {theme_toggle_slot}
        <button
          type="button"
          data-testid="btn-mobile-controls"
          id="btn-mobile-controls"
          class="pill-btn shrink-0"
          aria-expanded="false"
          aria-controls="secondary-controls"
        >⚙️ 筛选与操作</button>
      </div>
    </div>

    <!-- Row 2: View Tab Strip + Always-Visible Undo/Redo Buttons -->
    <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-1 min-w-0">
      <div role="tablist" aria-label="视图切换" class="flex items-center gap-1.5 overflow-x-auto whitespace-nowrap shrink-0">
        <button type="button" role="tab" data-testid="tab-tree" id="tab-tree" aria-selected="true" data-active="true" class="pill-btn">🌳 横向树状图</button>
        <button type="button" role="tab" data-testid="tab-radar" id="tab-radar" aria-selected="false" data-active="false" class="pill-btn">📊 代理线与战力雷达</button>
        <button type="button" role="tab" data-testid="tab-region-radar" id="tab-region-radar" aria-selected="false" data-active="false" class="pill-btn">🗺️ 地区战力雷达</button>
        <button type="button" role="tab" data-testid="tab-outline" id="tab-outline" aria-selected="false" data-active="false" class="pill-btn">📋 全字段层级大纲</button>
      </div>

      <div class="flex items-center gap-1.5 shrink-0">
        <button type="button" data-testid="btn-undo" id="btn-undo" disabled class="pill-btn" title="撤销上一步 (Ctrl+Z)">↩️ 撤销</button>
        <button type="button" data-testid="btn-redo" id="btn-redo" disabled class="pill-btn" title="重做 (Ctrl+Y)">↪️ 重做</button>
      </div>

      <div id="mobile-kpi-line" class="sm:hidden text-xs tabular-nums text-muted truncate"></div>
    </div>

    <!-- Row 3: Secondary Controls (Always Visible on >=640px; Collapsible behind btn-mobile-controls on <640px) -->
    <div id="secondary-controls" class="min-w-0 pt-1 border-t border-[var(--border,#e2e8f0)] flex-col items-stretch gap-1">
      <!-- Sub-row A: Default Neutral Full Tree + 3 Lenses + Stagnation Thresholds + Tree Navigation -->
      <div class="w-full flex flex-wrap items-center justify-between gap-1.5 min-w-0">
        <div class="flex flex-wrap items-center gap-1 min-w-0">
          <div class="flex items-center gap-1" role="group" aria-label="透镜切换">
            <span class="text-xs text-muted">透镜:</span>
            <button type="button" data-testid="lens-full" id="lens-full" aria-pressed="true" data-active="true" class="pill-btn">🌳 完整树状图</button>
            <button type="button" data-testid="btn-rainbow-toggle" id="btn-rainbow-toggle" aria-pressed="true" data-active="true" class="pill-btn" title="按9条顶层代理线自动区分连线与侧边色条主题色（卡片底色保持纯白）">🌈 彩虹分支</button>
            <button type="button" data-testid="lens-growth" id="lens-growth" aria-pressed="false" data-active="false" class="pill-btn">🚀 发展最快</button>
            <button type="button" data-testid="lens-cashflow" id="lens-cashflow" aria-pressed="false" data-active="false" class="pill-btn">💰 现金流</button>
            <button type="button" data-testid="lens-stagnation" id="lens-stagnation" aria-pressed="false" data-active="false" class="pill-btn">🧊 长期不发展</button>
          </div>
          <div class="flex items-center gap-1" role="group" aria-label="停滞天数阈值">
            <span class="text-xs text-muted ml-1">停滞:</span>
            <button type="button" data-testid="stagnant-14" id="stagnant-14" data-days="14" aria-pressed="false" data-active="false" class="pill-btn">14天</button>
            <button type="button" data-testid="stagnant-30" id="stagnant-30" data-days="30" aria-pressed="false" data-active="false" class="pill-btn">30天</button>
            <button type="button" data-testid="stagnant-60" id="stagnant-60" data-days="60" aria-pressed="true" data-active="true" class="pill-btn">60天</button>
            <button type="button" data-testid="stagnant-90" id="stagnant-90" data-days="90" aria-pressed="false" data-active="false" class="pill-btn">90天</button>
          </div>
        </div>
        <div class="flex flex-wrap items-center gap-1 min-w-0 max-w-full">
          <select data-testid="agency-filter" id="agency-filter" aria-label="筛选代理线" class="select-ctrl"></select>
          <select data-testid="tag-filter" id="tag-filter" aria-label="按地区或标签筛选" class="select-ctrl" title="按省份、具体城市、疑似VPN或自定义彩色标签筛选高亮">
            <option value="ALL">🏷️ 全部地区与标签</option>
          </select>
          <button type="button" data-testid="btn-expand-all" id="btn-expand-all" class="pill-btn" title="展开全部层级">⊞ 全展开</button>
          <button type="button" data-testid="btn-expand-level" id="btn-expand-level" data-current-level="12" class="pill-btn" title="展开下一层级">已展全层 (L12)</button>
          <select data-testid="expand-level-select" id="expand-level-select" aria-label="展开至指定层级" class="select-ctrl" title="直达层级"></select>
          <button type="button" data-testid="btn-back-roots" id="btn-back-roots" aria-label="回到顶层代理" class="pill-btn">⇤ 回顶层</button>
          <button type="button" data-testid="btn-fit-view" id="btn-fit-view" aria-label="全貌总览" class="pill-btn" title="无限制缩放：一键收进整棵树状图查看全貌">⊡ 全貌</button>
          <button type="button" data-testid="density-toggle" id="density-toggle" aria-pressed="false" data-density="mindmap" class="pill-btn" title="切换：导图模式 / 大卡片 / 精简卡">🌿 导图模式</button>
          <button type="button" data-testid="btn-zoom-out" id="btn-zoom-out" class="pill-btn" title="缩小（支持滚轮无限制缩放至全貌）">−</button>
          <button type="button" data-testid="btn-zoom-in" id="btn-zoom-in" class="pill-btn" title="放大（最高 800%）">+</button>
        </div>
      </div>

      <!-- Sub-row B: Collaborative Action Buttons -->
      <div class="w-full flex flex-wrap items-center justify-end gap-1.5 min-w-0">
        <button type="button" data-testid="btn-add-member" id="btn-add-member" class="pill-btn btn-primary">＋ 新增会员</button>
        <button type="button" data-testid="btn-open-merge" id="btn-open-merge" class="pill-btn">📥 后台新表合并</button>
        <button type="button" data-testid="btn-open-batch-profile" id="btn-open-batch-profile" class="pill-btn">👥 批量补录资料</button>
        <button type="button" data-testid="btn-export-csv" id="btn-export-csv" class="pill-btn">📤 导出诊断CSV</button>
        {mode_extra_actions}
      </div>
    </div>
  </header>

  <!-- Post-Merge New Branch Quick Navigation Bar -->
  <div
    data-testid="new-branch-nav-bar"
    id="new-branch-nav-bar"
    role="status"
    class="hidden shrink-0 px-3 py-1.5 text-xs flex flex-wrap items-center justify-between gap-2 min-w-0 max-w-full overflow-x-hidden border-b border-[var(--border,#e2e8f0)]"
    style="background-color: color-mix(in srgb, var(--success, #16a34a) 14%, var(--card, #ffffff));"
  >
    <div id="new-branch-nav-text" data-testid="new-branch-nav-text" class="font-semibold text-[var(--foreground,#0f172a)] min-w-0 max-w-full"></div>
    <div class="flex items-center gap-1.5 shrink-0">
      <button type="button" data-testid="btn-new-branch-prev" id="btn-new-branch-prev" class="pill-btn">◀ 上一位</button>
      <button type="button" data-testid="btn-new-branch-next" id="btn-new-branch-next" class="pill-btn btn-primary">🎯 定位下一位</button>
      <button type="button" data-testid="btn-new-branch-close" id="btn-new-branch-close" class="pill-btn">✕ 关闭</button>
    </div>
  </div>

  <!-- Durable Post-Update Unsaved Draft Recovery Banner (Stays visible until user saves or dismisses) -->
  <div
    data-testid="pending-recovery-banner"
    id="pending-recovery-banner"
    role="status"
    class="hidden shrink-0 px-3 py-2 text-xs flex flex-wrap items-center justify-between gap-2 min-w-0 max-w-full overflow-x-hidden border-b border-[var(--border,#e2e8f0)]"
    style="background-color: color-mix(in srgb, var(--warning, #d97706) 15%, var(--card, #ffffff));"
  >
    <div id="pending-recovery-text" class="font-semibold text-[var(--foreground,#0f172a)] min-w-0 max-w-full"></div>
    <div class="flex items-center gap-2 shrink-0">
      <button type="button" data-testid="btn-recovery-save-now" id="btn-recovery-save-now" class="pill-btn btn-primary">💾 立即保存到本地 (Ctrl+S)</button>
      <button type="button" data-testid="btn-recovery-save-as" id="btn-recovery-save-as" class="pill-btn">📄 另存为</button>
      <button type="button" data-testid="btn-recovery-dismiss" id="btn-recovery-dismiss" class="pill-btn">✕ 忽略草稿</button>
    </div>
  </div>

  <!-- GitHub Software Update Banner (Desktop EXE - Public Zero-Data Repo, No Token Required) -->
  <div
    data-testid="gh-app-update-banner"
    id="gh-app-update-banner"
    role="status"
    class="hidden shrink-0 px-3 py-2 text-xs flex flex-wrap items-center justify-between gap-2 min-w-0 max-w-full overflow-x-hidden border-b border-[var(--border,#e2e8f0)]"
    style="background-color: color-mix(in srgb, var(--primary, #2563eb) 14%, var(--card, #ffffff));"
  >
    <div id="gh-app-update-text" class="font-semibold text-[var(--foreground,#0f172a)] min-w-0 max-w-full"></div>
    <div class="flex items-center gap-2 shrink-0">
      <button type="button" data-testid="btn-gh-do-self-update" id="btn-gh-do-self-update" class="pill-btn btn-primary">⚡ 一键更新并自动重启</button>
      <button type="button" id="btn-gh-dismiss-app" class="pill-btn">稍后</button>
    </div>
  </div>

  <!-- GitHub Source Data Update Banner (Desktop EXE) -->
  <div
    data-testid="gh-data-update-banner"
    id="gh-data-update-banner"
    role="status"
    class="hidden shrink-0 px-3 py-2 text-xs flex flex-wrap items-center justify-between gap-2 min-w-0 max-w-full overflow-x-hidden border-b border-[var(--border,#e2e8f0)]"
    style="background-color: color-mix(in srgb, var(--success, #16a34a) 14%, var(--card, #ffffff));"
  >
    <div id="gh-data-update-text" class="font-semibold text-[var(--foreground,#0f172a)] min-w-0 max-w-full"></div>
    <div class="flex items-center gap-2 shrink-0">
      <button type="button" data-testid="btn-gh-pull-merge" id="btn-gh-pull-merge" class="pill-btn btn-primary">📥 拉取并三方智能合并</button>
      <button type="button" id="btn-gh-dismiss-data" class="pill-btn">稍后</button>
    </div>
  </div>

  <!-- Private Data Repo Token Hint Banner (Shown only when private data repo needs Token; never misreports up-to-date) -->
  <div
    data-testid="gh-token-hint-banner"
    id="gh-token-hint-banner"
    role="status"
    class="hidden shrink-0 px-3 py-1.5 text-xs flex flex-wrap items-center justify-between gap-2 min-w-0 max-w-full overflow-x-hidden border-b border-[var(--border,#e2e8f0)]"
    style="background-color: color-mix(in srgb, var(--warning, #d97706) 12%, var(--card, #ffffff));"
  >
    <div id="gh-token-hint-text" class="font-semibold text-[var(--foreground,#0f172a)] min-w-0 max-w-full"></div>
    <div class="flex items-center gap-2 shrink-0">
      <button type="button" id="btn-gh-open-settings-from-hint" class="pill-btn btn-primary">⚙️ 配置私有库令牌</button>
      <button type="button" id="btn-gh-dismiss-token-hint" class="pill-btn">知道了</button>
    </div>
  </div>

  <!-- Peer Change Polling Banner (Apps Script 15s getVersion() polling, F35) -->
  <div
    data-testid="peer-update-banner"
    id="peer-update-banner"
    role="status"
    class="hidden shrink-0 px-3 py-2 text-xs flex flex-wrap items-center justify-between gap-2 min-w-0 max-w-full overflow-x-hidden border-b border-[var(--border,#e2e8f0)]"
    style="background-color: color-mix(in srgb, var(--warning, #d97706) 14%, var(--card, #ffffff));"
  >
    <div id="peer-update-text" class="font-semibold text-[var(--foreground,#0f172a)] min-w-0 max-w-full"></div>
    <div class="flex items-center gap-2 shrink-0">
      <button type="button" data-testid="btn-peer-sync" id="btn-peer-sync" class="pill-btn btn-primary">立即同步最新数据</button>
      <button type="button" data-testid="btn-peer-dismiss" id="btn-peer-dismiss" class="pill-btn">稍后</button>
    </div>
  </div>

  <!-- Graceful GAS Offline Banner (Apps Script mode opened outside GAS) -->
  <div
    data-testid="gas-offline-banner"
    id="gas-offline-banner"
    class="hidden shrink-0 px-3 py-2 text-xs flex flex-wrap items-center justify-between gap-2 min-w-0 max-w-full overflow-x-hidden border-b border-[var(--border,#e2e8f0)]"
    style="background-color: color-mix(in srgb, var(--primary, #2563eb) 10%, var(--card, #ffffff));"
  >
    <span id="gas-offline-text" class="text-[var(--foreground,#0f172a)] min-w-0 max-w-full"></span>
  </div>

  <!-- Subtree Focus Banner -->
  <div
    data-testid="focus-banner"
    id="focus-banner"
    class="hidden shrink-0 px-3 py-1.5 text-xs flex flex-wrap items-center justify-between gap-2 min-w-0 max-w-full overflow-x-hidden border-b border-[var(--border,#e2e8f0)]"
    style="background-color: color-mix(in srgb, var(--primary, #2563eb) 12%, var(--card, #ffffff));"
  >
    <span id="focus-banner-text" class="font-semibold min-w-0 max-w-full"></span>
    <div class="flex items-center gap-1.5 shrink-0">
      <button type="button" data-testid="btn-export-png" id="btn-export-png" class="pill-btn btn-primary shrink-0">📸 导出高清PNG</button>
      <button type="button" data-testid="btn-exit-focus" id="btn-exit-focus" class="pill-btn shrink-0">✕ 退出聚焦子团队</button>
    </div>
  </div>

  <!-- Main Workspace Row: Active View + Docked/Modal Edit Drawer -->
  <div id="workspace-row">
    <main id="main-stage">
      <!-- VIEW 1: Horizontal Left-to-Right SVG Tree -->
      <section id="view-tree" class="flex flex-col flex-1 min-h-0 min-w-0">
        <div id="tree-view-wrap">
          <div data-testid="level-ruler" id="level-ruler" aria-hidden="false"></div>
          <div data-testid="tree-viewport" id="tree-viewport-box" tabindex="0" data-tx="24" data-ty="20" data-scale="1" data-lod="detail" class="flex flex-col flex-1 min-h-0 min-w-0 relative overflow-hidden">
            <!-- Zero-Data Clean Welcome Card (shown when records.length === 0) -->
            <div data-testid="empty-workspace-card" id="empty-workspace-card" class="hidden">
              <div class="empty-welcome-box space-y-3">
                <div class="text-lg font-bold">🌳 欢迎使用会员层级树状图（零数据纯净版）</div>
                <p class="text-xs text-muted">
                  本程序不包含任何预设客户数据，充分保障团队隐私。将您的 <strong>.xlsx / .json</strong> 表格直接拖入窗口，或从下方任选一种方式开始工作（下次启动将自动记住上次打开的文件）：
                </p>
                <div class="flex flex-wrap items-center justify-center gap-2 pt-1">
                  <button type="button" data-testid="btn-empty-open-file" id="btn-empty-open-file" class="pill-btn btn-primary">📂 打开本地 Excel / JSON</button>
                  <button type="button" data-testid="btn-empty-join-collab" id="btn-empty-join-collab" class="pill-btn">🌐 粘贴邀请码加入多人协作</button>
                  <button type="button" data-testid="btn-empty-pull-github" id="btn-empty-pull-github" class="pill-btn">📥 拉取私有 GitHub 源表格</button>
                  <button type="button" data-testid="btn-empty-add-first" id="btn-empty-add-first" class="pill-btn">＋ 手动新建第一位会员</button>
                </div>
                <div class="text-xs text-muted pt-1">
                  快捷键提示：选中卡片按 <strong>Tab</strong> 建下级 · <strong>Enter</strong> 建同级 · <strong>Backspace</strong> 删节点/分支 · <strong>Ctrl+Z</strong> 撤销 · 滚轮无限制缩放看全貌
                </div>
              </div>
            </div>
            <!-- Floating XMind Tab Quick-Add Bar -->
            <div data-testid="tab-quick-bar" id="tab-quick-bar" class="hidden flex flex-col gap-1.5">
              <div class="flex flex-wrap items-center justify-between gap-1.5 text-xs">
                <span id="quick-bar-title" class="font-bold text-prim">✨ Tab 快捷新增下级</span>
                <span class="text-muted">填完按 Enter 保存并自动累加团队现金流 · Esc 取消</span>
              </div>
              <div class="flex flex-wrap items-center gap-1.5">
                <input type="text" data-testid="quick-phone" id="quick-phone" class="quick-inp tabular-nums" style="width:130px" placeholder="手机号(可空自动编)" />
                <input type="text" data-testid="quick-name" id="quick-name" class="quick-inp" style="width:88px" placeholder="姓名" />
                <input type="text" data-testid="quick-id" id="quick-id" class="quick-inp" style="width:76px" placeholder="ID" />
                <input type="number" step="0.01" data-testid="quick-deposit" id="quick-deposit" class="quick-inp tabular-nums" style="width:92px" placeholder="充值金额" />
                <input type="number" step="0.01" data-testid="quick-actual-withdraw" id="quick-actual-withdraw" class="quick-inp tabular-nums" style="width:92px" placeholder="实际提现" />
                <input type="number" step="0.01" data-testid="quick-balance" id="quick-balance" class="quick-inp tabular-nums" style="width:86px" placeholder="余额" />
                <input type="number" step="0.01" data-testid="quick-base" id="quick-base" class="quick-inp tabular-nums" style="width:86px" placeholder="底仓" />
                <button type="button" data-testid="btn-quick-save" id="btn-quick-save" class="pill-btn btn-primary">✓ 保存(Enter)</button>
                <button type="button" data-testid="btn-quick-cancel" id="btn-quick-cancel" class="pill-btn">✕ 取消</button>
              </div>
              <div data-testid="quick-rollup-preview" id="quick-rollup-preview" class="text-xs font-semibold tabular-nums text-pos"></div>
            </div>
            <!-- Multi-Select Floating Action Bar -->
            <div data-testid="multi-select-bar" id="multi-select-bar" class="hidden">
              <span id="multi-select-summary" class="font-bold text-prim tabular-nums">已选 0 个节点</span>
              <span class="text-muted hidden sm:inline">· 按住任一已选卡片拖到目标右侧可批量改上级</span>
              <button type="button" data-testid="btn-ms-lock-region" id="btn-ms-lock-region" class="pill-btn" title="为全部已选成员批量设定并锁定地区（防VPN覆盖）">📌 批量锁定地区</button>
              <button type="button" data-testid="btn-ms-add-tag" id="btn-ms-add-tag" class="pill-btn" title="为全部已选成员批量贴彩色标签">🏷️ 批量打标</button>
              <button type="button" data-testid="btn-ms-cut" id="btn-ms-cut" class="pill-btn" title="剪切所选分支以便粘贴到远处上级 (Ctrl+X)">✂️ 剪切</button>
              <button type="button" data-testid="btn-ms-delete" id="btn-ms-delete" class="pill-btn btn-danger-outline" title="删除选中节点/分支 (Backspace)">🗑️ 批量删除</button>
              <button type="button" data-testid="btn-ms-clear" id="btn-ms-clear" class="pill-btn" title="取消选择 (Esc)">✕</button>
            </div>
            <!-- Cut-Branch Clipboard Bar -->
            <div data-testid="cut-clipboard-bar" id="cut-clipboard-bar" class="hidden">
              <span id="cut-clipboard-text" class="font-bold text-warn">✂️ 已剪切分支</span>
              <span class="text-muted">点击/搜索目标上级后按 <strong>Ctrl+V</strong> 粘贴挂接</span>
              <button type="button" data-testid="btn-cut-paste-now" id="btn-cut-paste-now" class="pill-btn btn-primary">📋 粘贴到当前选中下级</button>
              <button type="button" data-testid="btn-cut-cancel" id="btn-cut-cancel" class="pill-btn">✕ 取消(Esc)</button>
            </div>
            <!-- Left Double-Click In-Place Floating Card Editor -->
            <div data-testid="inline-card-editor" id="inline-card-editor" class="hidden space-y-2">
              <div class="flex items-center justify-between gap-2 pb-1 border-b border-[var(--border,#e2e8f0)]">
                <div class="font-bold text-prim truncate" id="ie-title">✏️ 原位编辑</div>
                <div class="flex items-center gap-1 shrink-0">
                  <button type="button" data-testid="btn-ie-open-drawer" id="btn-ie-open-drawer" class="pill-btn text-xs" style="padding:2px 6px" title="展开右侧完整资料抽屉 (F2)">↗ 完整抽屉</button>
                  <button type="button" data-testid="btn-ie-cancel" id="btn-ie-cancel" class="pill-btn text-xs" style="padding:2px 6px" title="放弃本次修改 (Esc)">✕</button>
                </div>
              </div>
              <div class="grid grid-cols-3 gap-1.5">
                <label class="flex flex-col gap-0.5"><span class="text-muted font-semibold">姓名</span><input type="text" data-testid="ie-name" id="ie-name" class="ie-inp" placeholder="填写真实姓名" /></label>
                <label class="flex flex-col gap-0.5"><span class="text-muted font-semibold">地区（改后📌锁定）</span><input type="text" data-testid="ie-region" id="ie-region" class="ie-inp" placeholder="如 江苏·南京" /></label>
                <label class="flex flex-col gap-0.5"><span class="text-muted font-semibold">会员 ID</span><input type="text" data-testid="ie-id" id="ie-id" class="ie-inp" placeholder="ID" /></label>
              </div>
              <div class="grid grid-cols-4 gap-1.5">
                <label class="flex flex-col gap-0.5"><span class="text-muted">充值金额</span><input type="number" step="0.01" data-testid="ie-deposit" id="ie-deposit" class="ie-inp tabular-nums" /></label>
                <label class="flex flex-col gap-0.5"><span class="text-muted">实际提现</span><input type="number" step="0.01" data-testid="ie-actual-withdraw" id="ie-actual-withdraw" class="ie-inp tabular-nums" /></label>
                <label class="flex flex-col gap-0.5"><span class="text-muted">余额</span><input type="number" step="0.01" data-testid="ie-balance" id="ie-balance" class="ie-inp tabular-nums" /></label>
                <label class="flex flex-col gap-0.5"><span class="text-muted">底仓</span><input type="number" step="0.01" data-testid="ie-base" id="ie-base" class="ie-inp tabular-nums" /></label>
              </div>
              <label class="flex flex-col gap-0.5">
                <span class="text-muted font-semibold">纯备注文本</span>
                <input type="text" data-testid="ie-note" id="ie-note" class="ie-inp" placeholder="如：核心队长 / 不出款 / 沟通记录" />
              </label>
              <!-- Inline Custom Colored Tag Editor -->
              <div class="rounded-lg p-2 surface-secondary border border-[var(--border,#e2e8f0)] space-y-1.5">
                <div class="flex items-center justify-between gap-1">
                  <span class="font-semibold text-muted">🏷️ 彩色标签（点击开关，可自由输入地区/特殊备注）</span>
                  <span id="ie-region-lock-badge" class="text-xs font-semibold"></span>
                </div>
                <div data-testid="ie-active-tags" id="ie-active-tags" class="flex flex-wrap items-center gap-1"></div>
                <div id="ie-preset-tags" class="flex flex-wrap items-center gap-1"></div>
                <div class="flex items-center gap-1.5 pt-0.5">
                  <div id="ie-color-dots" class="flex items-center gap-1"></div>
                  <input type="text" data-testid="ie-custom-tag-input" id="ie-custom-tag-input" class="ie-inp flex-1" placeholder="自定义标签（如 VIP大户）回车添加" />
                  <button type="button" data-testid="btn-ie-add-tag" id="btn-ie-add-tag" class="pill-btn" style="padding:2px 8px">＋</button>
                </div>
              </div>
              <details id="ie-more-details" class="rounded-lg border border-[var(--border,#e2e8f0)] px-2 py-1">
                <summary class="cursor-pointer font-semibold text-muted">更多字段（所属上级 / 注册日期）</summary>
                <div class="grid grid-cols-2 gap-1.5 mt-1.5 pb-1">
                  <label class="flex flex-col gap-0.5"><span class="text-muted">所属上级</span><input type="text" data-testid="ie-parent" id="ie-parent" list="parent-options-datalist" class="ie-inp" /></label>
                  <label class="flex flex-col gap-0.5"><span class="text-muted">注册时间</span><input type="text" data-testid="ie-reg-time" id="ie-reg-time" class="ie-inp tabular-nums" /></label>
                </div>
              </details>
              <div class="flex items-center justify-between gap-2 pt-1 border-t border-[var(--border,#e2e8f0)]">
                <span data-testid="ie-cashflow-preview" id="ie-cashflow-preview" class="font-bold tabular-nums text-xs">存取差 0.00</span>
                <div class="flex items-center gap-1.5">
                  <span class="text-muted hidden sm:inline">点空白自动存</span>
                  <button type="button" data-testid="btn-ie-save" id="btn-ie-save" class="pill-btn btn-primary">✓ 保存(Enter)</button>
                </div>
              </div>
            </div>
            <!-- Bottom-Right Collapsible Radar Minimap -->
            <div data-testid="tree-minimap-box" id="tree-minimap-box">
              <div id="tree-minimap-header">
                <span>🧭 全景导航小地图</span>
                <button type="button" data-testid="btn-minimap-hide" id="btn-minimap-hide" class="pill-btn" style="padding:1px 6px;font-size:11px" title="收起小地图">−</button>
              </div>
              <canvas data-testid="tree-minimap-canvas" id="tree-minimap-canvas" width="424" height="272"></canvas>
            </div>
            <button type="button" data-testid="tree-minimap-toggle-btn" id="tree-minimap-toggle-btn" class="pill-btn hidden" title="展开全景导航小地图">🧭 小地图</button>
            <svg
              data-testid="tree-svg"
              id="tree-svg"
              role="img"
              aria-label="会员层级横向树状图"
            >
              <defs id="tree-svg-defs">
                <!-- Shared Full Member Card (352x176) clipPaths (disjoint with 4px glyph bleed) -->
                <clipPath id="cp-m-phone" clipPathUnits="userSpaceOnUse"><rect x="5" y="4" width="109" height="28"/></clipPath>
                <clipPath id="cp-m-lvl" clipPathUnits="userSpaceOnUse"><rect x="114" y="6" width="36" height="24"/></clipPath>
                <clipPath id="cp-m-badges" clipPathUnits="userSpaceOnUse"><rect x="150" y="4" width="117" height="28"/></clipPath>
                <clipPath id="cp-m-expand" clipPathUnits="userSpaceOnUse"><rect x="268" y="6" width="79" height="26"/></clipPath>
                <clipPath id="cp-m-idname" clipPathUnits="userSpaceOnUse"><rect x="5" y="30" width="153" height="26"/></clipPath>
                <clipPath id="cp-m-parent" clipPathUnits="userSpaceOnUse"><rect x="158" y="30" width="116" height="26"/></clipPath>
                <clipPath id="cp-m-reg" clipPathUnits="userSpaceOnUse"><rect x="274" y="30" width="75" height="26"/></clipPath>
                <clipPath id="cp-m-r3a" clipPathUnits="userSpaceOnUse"><rect x="5" y="59" width="104" height="26"/></clipPath>
                <clipPath id="cp-m-r3b" clipPathUnits="userSpaceOnUse"><rect x="109" y="59" width="103" height="26"/></clipPath>
                <clipPath id="cp-m-r3c" clipPathUnits="userSpaceOnUse"><rect x="212" y="59" width="137" height="26"/></clipPath>
                <clipPath id="cp-m-r4a" clipPathUnits="userSpaceOnUse"><rect x="5" y="82" width="104" height="26"/></clipPath>
                <clipPath id="cp-m-r4b" clipPathUnits="userSpaceOnUse"><rect x="109" y="82" width="103" height="26"/></clipPath>
                <clipPath id="cp-m-r4c" clipPathUnits="userSpaceOnUse"><rect x="212" y="82" width="137" height="26"/></clipPath>
                <clipPath id="cp-m-r5l" clipPathUnits="userSpaceOnUse"><rect x="6" y="116" width="198" height="28"/></clipPath>
                <clipPath id="cp-m-r5r" clipPathUnits="userSpaceOnUse"><rect x="204" y="116" width="144" height="28"/></clipPath>
                <clipPath id="cp-m-r6l" clipPathUnits="userSpaceOnUse"><rect x="6" y="141" width="182" height="28"/></clipPath>
                <clipPath id="cp-m-r6r" clipPathUnits="userSpaceOnUse"><rect x="188" y="141" width="160" height="28"/></clipPath>

                <!-- Shared Full L0 Root Card (352x176) clipPaths (disjoint with 4-6px glyph bleed) -->
                <clipPath id="cp-r-title" clipPathUnits="userSpaceOnUse"><rect x="8" y="4" width="150" height="28"/></clipPath>
                <clipPath id="cp-r-struct" clipPathUnits="userSpaceOnUse"><rect x="8" y="32" width="214" height="26"/></clipPath>
                <clipPath id="cp-r-badges" clipPathUnits="userSpaceOnUse"><rect x="222" y="32" width="128" height="26"/></clipPath>
                <clipPath id="cp-r-hero" clipPathUnits="userSpaceOnUse"><rect x="164" y="60" width="186" height="30"/></clipPath>
                <clipPath id="cp-r-r4l" clipPathUnits="userSpaceOnUse"><rect x="8" y="86" width="168" height="26"/></clipPath>
                <clipPath id="cp-r-r4r" clipPathUnits="userSpaceOnUse"><rect x="176" y="86" width="172" height="26"/></clipPath>
                <clipPath id="cp-r-r5l" clipPathUnits="userSpaceOnUse"><rect x="8" y="119" width="208" height="26"/></clipPath>
                <clipPath id="cp-r-r5r" clipPathUnits="userSpaceOnUse"><rect x="216" y="119" width="132" height="26"/></clipPath>
                <clipPath id="cp-r-r6l" clipPathUnits="userSpaceOnUse"><rect x="8" y="143" width="168" height="26"/></clipPath>
                <clipPath id="cp-r-r6r" clipPathUnits="userSpaceOnUse"><rect x="176" y="143" width="172" height="26"/></clipPath>

                <!-- Shared Compact Card (260x84) clipPaths (disjoint with 4-6px glyph bleed) -->
                <clipPath id="cp-c-phone" clipPathUnits="userSpaceOnUse"><rect x="5" y="3" width="108" height="26"/></clipPath>
                <clipPath id="cp-c-lvl" clipPathUnits="userSpaceOnUse"><rect x="114" y="3" width="58" height="26"/></clipPath>
                <clipPath id="cp-c-expand" clipPathUnits="userSpaceOnUse"><rect x="174" y="5" width="80" height="24"/></clipPath>
                <clipPath id="cp-c-r2l" clipPathUnits="userSpaceOnUse"><rect x="5" y="30" width="141" height="26"/></clipPath>
                <clipPath id="cp-c-r2r" clipPathUnits="userSpaceOnUse"><rect x="146" y="30" width="110" height="26"/></clipPath>
                <clipPath id="cp-c-r3l" clipPathUnits="userSpaceOnUse"><rect x="5" y="54" width="163" height="26"/></clipPath>
                <clipPath id="cp-c-r3r" clipPathUnits="userSpaceOnUse"><rect x="168" y="54" width="88" height="26"/></clipPath>
              </defs>
              <g id="tree-viewport-g" data-tx="24" data-ty="20" data-scale="1" transform="translate(24, 20) scale(1)">
                <g id="tree-links-layer"></g>
                <g id="tree-nodes-layer"></g>
                <g id="tree-interaction-layer" pointer-events="none"></g>
              </g>
            </svg>
          </div>
          <!-- Bottom Status Legend -->
          <div id="tree-footer-bar" class="shrink-0 px-3 py-1 text-xs bg-[var(--card,#ffffff)] border-t border-[var(--border,#e2e8f0)] flex flex-wrap items-center justify-between gap-2 text-muted tabular-nums">
            <span id="tree-legend-text"></span>
            <span id="tree-status-text"></span>
          </div>
        </div>
      </section>

      <!-- VIEW 2: Agency Line Radar & 3-Lens Leaderboards -->
      <section id="view-radar" class="hidden scroll-pane p-3 space-y-3">
        <!-- Top KPI Summary Cards -->
        <div id="radar-kpi-cards" class="grid grid-cols-2 md:grid-cols-4 gap-2.5"></div>

        <!-- Primary Agency Line Comparison + L1/L2 Drilldown -->
        <div class="surface-card rounded-xl p-3 space-y-2.5">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 class="text-sm font-bold">🏢 顶层代理线主对比（含待归属异常根）</h2>
              <p class="text-xs text-muted">点击任意代理线行即可在下方下钻对比内部 L1 / L2 核心子分支</p>
            </div>
            <span id="radar-ref-meta" class="text-xs text-muted tabular-nums"></span>
          </div>
          <div class="w-full overflow-x-auto">
            <table data-testid="radar-agency-table" id="radar-agency-table" class="data-table">
              <thead>
                <tr>
                  <th>顶层代理 / 根节点</th>
                  <th>归属分类</th>
                  <th>团队人数</th>
                  <th>直推 / 最深</th>
                  <th>30天有效新增(总)</th>
                  <th>团队存取差(真实盈亏)</th>
                  <th>团队余额 / 团队底仓</th>
                  <th>停滞天数 / 30天活跃</th>
                  <th>诊断标签</th>
                  <th>操作</th>
                </tr>
              </thead>
              <tbody id="radar-agency-tbody"></tbody>
            </table>
          </div>
        </div>

        <!-- Agency Internal L1/L2 Drilldown Panel -->
        <div data-testid="radar-drilldown-panel" id="radar-drilldown-panel" data-agency="" class="surface-card rounded-xl p-3 space-y-2.5"></div>

        <!-- 3-Lens Diagnostic Leaderboards -->
        <div class="radar-grid-3">
          <!-- Growth Leaderboard + Shell Fission Warnings -->
          <div class="surface-card rounded-xl p-3 flex flex-col gap-2 min-w-0">
            <div class="flex items-center justify-between gap-2">
              <h3 class="text-sm font-bold">🚀 发展最快榜（核心团队≥3人）</h3>
              <span class="badge badge-success">按有效新增排序</span>
            </div>
            <p class="text-xs text-muted">同时展示有效充值新增与总新增；底部同步预警 🫧 空壳裂变分支（≥5人且0充值）</p>
            <div data-testid="radar-growth-list" id="radar-growth-list" class="space-y-1.5"></div>
          </div>

          <!-- Cashflow & Bleeding Leaderboards -->
          <div class="surface-card rounded-xl p-3 flex flex-col gap-2.5 min-w-0">
            <div class="flex items-center justify-between gap-2">
              <h3 class="text-sm font-bold">💰 最赚现金流榜</h3>
              <span class="badge badge-primary">按团队含本人存取差</span>
            </div>
            <div data-testid="radar-cashflow-list" id="radar-cashflow-list" class="space-y-1.5"></div>

            <div class="border-t border-[var(--border,#e2e8f0)] pt-2.5 flex items-center justify-between gap-2">
              <h3 class="text-sm font-bold text-neg">🩸 失血团队榜（团队净负）</h3>
              <span class="badge badge-error">高风险预警</span>
            </div>
            <div data-testid="radar-bleeding-list" id="radar-bleeding-list" class="space-y-1.5"></div>
          </div>

          <!-- Stagnation & Non-Fission 3 Sub-Tabs -->
          <div class="surface-card rounded-xl p-3 flex flex-col gap-2 min-w-0">
            <div class="flex items-center justify-between gap-2">
              <h3 class="text-sm font-bold">🧊 长期不发展与零裂变排查</h3>
              <span id="radar-stag-threshold-badge" class="badge badge-warning">阈值 60天</span>
            </div>
            <div role="tablist" aria-label="停滞分类" class="flex flex-wrap items-center gap-1.5">
              <button type="button" role="tab" data-testid="radar-stagnation-tab-dormant" id="radar-stagnation-tab-dormant" aria-selected="true" data-active="true" data-count="0" class="pill-btn">💀 彻底休眠 (0)</button>
              <button type="button" role="tab" data-testid="radar-stagnation-tab-lying" id="radar-stagnation-tab-lying" aria-selected="false" data-active="false" data-count="0" class="pill-btn">🛋️ 在线躺平 (0)</button>
              <button type="button" role="tab" data-testid="radar-stagnation-tab-bleeder" id="radar-stagnation-tab-bleeder" aria-selected="false" data-active="false" data-count="0" class="pill-btn">🚫 零裂变抽血 (0)</button>
            </div>
            <div id="radar-stagnation-summary" class="text-xs text-muted tabular-nums"></div>
            <div data-testid="radar-stagnation-list" id="radar-stagnation-list" data-stagnation-tab="dormant" data-count="0" data-threshold="60" class="space-y-1.5"></div>
          </div>
        </div>
      </section>

      <!-- VIEW 2B: Dedicated 4th Top-Level Tab — Region Power Radar & Anti-VPN Audit Center -->
      <section id="view-region-radar" data-testid="view-region-radar" class="hidden scroll-pane p-3 space-y-3">
        <!-- Top Region KPI Strip -->
        <div id="region-kpi-cards" class="grid grid-cols-2 md:grid-cols-4 gap-2.5"></div>

        <!-- Toolbar: Province vs City, Sort Mode, VPN Quick Jump -->
        <div class="surface-card rounded-xl p-2.5 flex flex-wrap items-center justify-between gap-2">
          <div class="flex flex-wrap items-center gap-1.5">
            <span class="text-xs font-bold">🗺️ 地区战力雷达</span>
            <button type="button" data-testid="region-gran-province" id="region-gran-province" data-active="true" class="pill-btn">按省份 / 国家</button>
            <button type="button" data-testid="region-gran-city" id="region-gran-city" data-active="false" class="pill-btn">按具体城市</button>
            <span class="text-xs text-muted ml-2">排序:</span>
            <select data-testid="region-sort-select" id="region-sort-select" class="select-ctrl">
              <option value="power">🔥 综合战力最猛</option>
              <option value="paidNew30d">🚀 30天有效拉新最猛</option>
              <option value="cashflow">💰 净现金流最赚</option>
              <option value="members">👥 会员规模最大</option>
              <option value="deposit">💳 总充值最高</option>
            </select>
          </div>
          <div class="flex items-center gap-1.5 text-xs text-muted">
            <span id="region-reconcile-badge" data-testid="region-reconcile-badge" class="badge badge-success tabular-nums">按个人实际地区精确汇总 · 零重复</span>
            <button type="button" data-testid="btn-scroll-vpn-audit" id="btn-scroll-vpn-audit" class="pill-btn">🛡️ 疑似 VPN 核对中心</button>
          </div>
        </div>

        <!-- 6-Axis Spider Radar Chart + Most-Powerful Regions Leaderboard -->
        <div class="region-radar-grid">
          <!-- Left: Pure Inline SVG 6-Axis Spider Radar -->
          <div class="surface-card rounded-xl p-3 space-y-2">
            <div class="flex items-center justify-between gap-2">
              <h2 class="text-sm font-bold">🕸️ 6 维地区战力多边形对比</h2>
              <span class="text-xs text-muted">勾选右侧最多 5 个地区叠图</span>
            </div>
            <div data-testid="region-spider-svg-wrap" id="region-spider-svg-wrap" class="w-full flex items-center justify-center"></div>
            <div id="region-spider-legend" class="flex flex-wrap items-center justify-center gap-2 text-xs"></div>
          </div>

          <!-- Right: Sortable Most-Powerful Regions Table -->
          <div class="surface-card rounded-xl p-3 space-y-2 min-w-0">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <div>
                <h2 class="text-sm font-bold">🏆 地区发展最猛排行榜</h2>
                <p class="text-xs text-muted">勾选最左侧复选框在雷达图同台对比；点击「🌳 树上高亮」直接回树状图高亮该地区全部成员</p>
              </div>
              <span id="region-total-count-badge" class="text-xs text-muted tabular-nums"></span>
            </div>
            <div class="w-full overflow-x-auto">
              <table data-testid="region-rank-table" id="region-rank-table" class="data-table">
                <thead>
                  <tr>
                    <th style="width:28px">对比</th>
                    <th>排名 / 地区</th>
                    <th>人数 (📌已锁)</th>
                    <th>团队长</th>
                    <th>30天有效新增(总)</th>
                    <th>总充值</th>
                    <th>地区净现金流</th>
                    <th>30天活跃率</th>
                    <th>综合战力</th>
                    <th>操作</th>
                  </tr>
                </thead>
                <tbody id="region-rank-tbody"></tbody>
              </table>
            </div>
          </div>
        </div>

        <!-- Selected Region Drilldown: Top Team Leaders & Member Correction -->
        <div data-testid="region-drilldown-panel" id="region-drilldown-panel" class="surface-card rounded-xl p-3 space-y-2"></div>

        <!-- 3-Category Suspected VPN / Region Manual Audit Center -->
        <div data-testid="vpn-audit-panel" id="vpn-audit-panel" class="surface-card rounded-xl p-3 space-y-2.5">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 class="text-sm font-bold">🛡️ 疑似 VPN / 异常地区人工核对中心</h2>
              <p class="text-xs text-muted">会员开 VPN 跳 IP 导致定位偏差时，可一键「↳ 同上级地区 📌」或手改真实省·市并锁定（锁定后后续导入新表永不覆盖）</p>
            </div>
            <div class="flex flex-wrap items-center gap-1.5" role="tablist" aria-label="疑似VPN分类">
              <button type="button" role="tab" data-testid="vpn-tab-overseas" id="vpn-tab-overseas" data-active="true" class="pill-btn">🌐 海外 / 港澳台 IP (0)</button>
              <button type="button" role="tab" data-testid="vpn-tab-diffparent" id="vpn-tab-diffparent" data-active="false" class="pill-btn">🔀 与直属上级不同省 (0)</button>
              <button type="button" role="tab" data-testid="vpn-tab-empty" id="vpn-tab-empty" data-active="false" class="pill-btn">❓ 缺失 IP 空白地区 (0)</button>
            </div>
          </div>
          <div data-testid="vpn-audit-list" id="vpn-audit-list" class="w-full overflow-x-auto"></div>
        </div>
      </section>

      <!-- VIEW 3: Hierarchical Outline Tree Table -->
      <section id="view-outline" class="hidden flex flex-col flex-1 min-h-0 min-w-0 p-3 gap-2">
        <div class="surface-card rounded-xl p-2.5 flex flex-wrap items-center justify-between gap-2 shrink-0">
          <div class="flex flex-wrap items-center gap-2 min-w-0">
            <input
              type="text"
              data-testid="outline-search"
              id="outline-search"
              class="field-input text-xs py-1 px-2.5 w-52 sm:w-64"
              placeholder="在大纲中搜索手机号/ID/姓名/备注…"
              aria-label="搜索大纲表格"
              autocomplete="off"
            />
            <button type="button" id="btn-outline-expand-all" class="pill-btn">全部展开</button>
            <button type="button" id="btn-outline-collapse-all" class="pill-btn">折叠至顶层</button>
            <button type="button" id="btn-outline-reset-sort" class="pill-btn">按树形缩进</button>
          </div>
          <span id="outline-count-meta" class="text-xs text-muted tabular-nums"></span>
        </div>

        <div class="surface-card rounded-xl flex-1 min-h-0 overflow-auto">
          <table data-testid="outline-table" id="outline-table" class="data-table">
            <thead>
              <tr>
                <th data-sort-col="default" class="cursor-pointer">层级与手机号 ↕</th>
                <th>ID / 姓名</th>
                <th>所属上级 / 代理线</th>
                <th data-sort-col="regTime" class="cursor-pointer">注册日期 ↕</th>
                <th data-sort-col="deposit" class="cursor-pointer">个人充/提/差 ↕</th>
                <th data-sort-col="balance" class="cursor-pointer">余额 / 底仓 ↕</th>
                <th data-sort-col="teamSize" class="cursor-pointer">团队/有效新增 ↕</th>
                <th data-sort-col="teamCashflow" class="cursor-pointer">团队现金流/下级纯流 ↕</th>
                <th data-sort-col="stagnantDays" class="cursor-pointer">停滞与诊断 ↕</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody id="outline-tbody"></tbody>
          </table>
        </div>
      </section>
    </main>

    <!-- Edit Drawer (Desktop Right Pane >=768px / Mobile Bottom-Sheet Modal <768px) -->
    <aside
      data-testid="edit-drawer"
      id="edit-drawer"
      role="dialog"
      aria-label="会员详情与编辑"
      data-mode="edit"
      data-dirty="false"
      class="hidden"
    >
      <div id="edit-drawer-panel">
        <div class="shrink-0 px-3.5 py-2.5 border-b border-[var(--border,#e2e8f0)] flex items-center justify-between gap-2">
          <div class="min-w-0">
            <h2 id="drawer-title" class="text-sm font-bold truncate">编辑会员</h2>
            <p id="drawer-subtitle" class="text-xs text-muted truncate"></p>
          </div>
          <button type="button" data-testid="btn-close-drawer" id="btn-close-drawer" class="pill-btn" aria-label="关闭抽屉">✕</button>
        </div>

        <div class="flex-1 min-h-0 min-w-0 overflow-y-auto overflow-x-hidden p-3.5 space-y-3">
          <!-- Clickable Lineage Breadcrumb -->
          <nav
            data-testid="drawer-breadcrumb"
            id="drawer-breadcrumb"
            aria-label="上级血缘路径"
            class="flex flex-wrap items-center gap-1 text-xs p-2 rounded-lg surface-secondary min-w-0 max-w-full overflow-hidden"
          ></nav>

          <!-- 3-Lens Snapshot Summary (Edit Mode Only) -->
          <div id="drawer-metrics-box" class="hidden rounded-lg p-2.5 border border-[var(--border,#e2e8f0)] surface-secondary space-y-1.5 text-xs tabular-nums"></div>

          <!-- Validation / Cycle Error Alert -->
          <div
            data-testid="drawer-error"
            id="drawer-error"
            role="alert"
            class="hidden rounded-lg p-2.5 text-xs font-semibold border"
            style="border-color: var(--error, #dc2626); background-color: color-mix(in srgb, var(--error, #dc2626) 12%, transparent); color: color-mix(in srgb, var(--error, #dc2626) 50%, var(--foreground, #0f172a));"
          ></div>

          <!-- Edit Form Fields -->
          <div class="grid grid-cols-2 gap-2.5">
            <label class="flex flex-col gap-1 text-xs">
              <span class="font-semibold">手机号（主标识）*</span>
              <input type="text" data-testid="field-phone" id="field-phone" class="field-input tabular-nums" placeholder="例如 13800001001" />
            </label>
            <label class="flex flex-col gap-1 text-xs">
              <span class="font-semibold">所属上级（空为无上级）</span>
              <input type="text" data-testid="field-parent" id="field-parent" list="parent-options-datalist" class="field-input" placeholder="代理01A线 或 上级手机号" />
            </label>
            <label class="flex flex-col gap-1 text-xs">
              <span class="font-semibold">会员 ID</span>
              <input type="text" data-testid="field-id" id="field-id" class="field-input" placeholder="补录会员ID" />
            </label>
            <label class="flex flex-col gap-1 text-xs">
              <span class="font-semibold">姓名</span>
              <input type="text" data-testid="field-name" id="field-name" class="field-input" placeholder="补录会员姓名" />
            </label>
            <label class="flex flex-col gap-1 text-xs">
              <span class="font-semibold">充值金额</span>
              <input type="number" step="0.01" data-testid="field-deposit" id="field-deposit" class="field-input tabular-nums" />
            </label>
            <label class="flex flex-col gap-1 text-xs">
              <span class="font-semibold">实际提现金额</span>
              <input type="number" step="0.01" data-testid="field-actual-withdraw" id="field-actual-withdraw" class="field-input tabular-nums" />
            </label>
          </div>

          <!-- Live Synchronous Cashflow Preview -->
          <div
            data-testid="drawer-cashflow-preview"
            id="drawer-cashflow-preview"
            aria-live="polite"
            data-cashflow="0"
            class="rounded-lg px-3 py-2 text-xs font-bold tabular-nums border border-[var(--border,#e2e8f0)] surface-secondary"
          >存取差预览（充值 − 实提）: 0.00</div>
          <div
            data-testid="drawer-ancestor-preview"
            id="drawer-ancestor-preview"
            aria-live="polite"
            class="hidden rounded-lg px-3 py-1.5 text-xs font-semibold tabular-nums border border-[var(--border,#e2e8f0)] surface-content text-pos"
          ></div>

          <div class="grid grid-cols-2 gap-2.5">
            <label class="flex flex-col gap-1 text-xs">
              <span class="font-semibold">会员余额</span>
              <input type="number" step="0.01" data-testid="field-balance" id="field-balance" class="field-input tabular-nums" />
            </label>
            <label class="flex flex-col gap-1 text-xs">
              <span class="font-semibold">固定底仓</span>
              <input type="number" step="0.01" data-testid="field-base" id="field-base" class="field-input tabular-nums" />
            </label>
          </div>

          <!-- Region (IP Auto vs Manual 📌 Lock) & Custom Colored Tag Editor -->
          <div class="rounded-lg border border-[var(--border,#e2e8f0)] p-2.5 surface-secondary space-y-2 text-xs">
            <div class="flex items-center justify-between gap-2">
              <span class="font-semibold">📍 归属地区（修改即自动 📌 锁定防 VPN 覆盖）</span>
              <span id="drawer-region-status" class="text-xs font-semibold"></span>
            </div>
            <div class="flex items-center gap-1.5">
              <input type="text" data-testid="field-region" id="field-region" class="field-input flex-1 text-xs" placeholder="如 江苏·南京 / 广东·深圳 / 北京" />
              <label class="flex items-center gap-1 whitespace-nowrap cursor-pointer" title="勾选后后续导入新表或开 VPN 跳 IP 绝不覆盖此地区">
                <input type="checkbox" data-testid="field-region-locked" id="field-region-locked" />
                <span>📌锁定</span>
              </label>
            </div>
            <div class="space-y-1">
              <span class="font-semibold text-muted">🏷️ 自定义彩色标签（特殊备注 / 自定义分组）</span>
              <div data-testid="drawer-active-tags" id="drawer-active-tags" class="flex flex-wrap items-center gap-1"></div>
              <div id="drawer-preset-tags" class="flex flex-wrap items-center gap-1"></div>
              <div class="flex items-center gap-1.5 pt-0.5">
                <div id="drawer-tag-colors" class="flex items-center gap-1"></div>
                <input type="text" data-testid="drawer-custom-tag-input" id="drawer-custom-tag-input" class="field-input flex-1 text-xs" placeholder="输入自定义标签回车添加" />
                <button type="button" data-testid="btn-drawer-add-tag" id="btn-drawer-add-tag" class="pill-btn" style="padding:2px 8px">＋</button>
              </div>
            </div>
          </div>

          <label class="flex flex-col gap-1 text-xs">
            <span class="font-semibold">备注（纯文本说明）</span>
            <textarea data-testid="field-note" id="field-note" rows="2" class="field-input" placeholder="如：核心队长 / 不出款 / 调线说明"></textarea>
          </label>

          <!-- Extra Reference Fields -->
          <details class="rounded-lg border border-[var(--border,#e2e8f0)] p-2">
            <summary class="text-xs font-semibold cursor-pointer text-muted">更多时间与参考资金字段</summary>
            <div class="grid grid-cols-2 gap-2 mt-2">
              <label class="flex flex-col gap-1 text-xs">
                <span>注册时间</span>
                <input type="text" data-testid="field-reg-time" id="field-reg-time" class="field-input tabular-nums" placeholder="YYYY-MM-DD HH:MM:SS" />
              </label>
              <label class="flex flex-col gap-1 text-xs">
                <span>原始提现金额</span>
                <input type="number" step="0.01" data-testid="field-raw-withdraw" id="field-raw-withdraw" class="field-input tabular-nums" />
              </label>
              <label class="flex flex-col gap-1 text-xs">
                <span>总资产</span>
                <input type="number" step="0.01" data-testid="field-total-assets" id="field-total-assets" class="field-input tabular-nums" />
              </label>
              <label class="flex flex-col gap-1 text-xs">
                <span>首次充值时间</span>
                <input type="text" data-testid="field-first-deposit" id="field-first-deposit" class="field-input tabular-nums" />
              </label>
              <label class="flex flex-col gap-1 text-xs col-span-2">
                <span>最近登录时间</span>
                <input type="text" data-testid="field-last-login" id="field-last-login" class="field-input tabular-nums" />
              </label>
            </div>
          </details>
        </div>

        <!-- Drawer Footer Actions -->
        <div class="shrink-0 p-3 border-t border-[var(--border,#e2e8f0)] flex flex-col gap-2 bg-[var(--card,#ffffff)]">
          <button type="button" data-testid="btn-save-member" id="btn-save-member" class="pill-btn btn-primary w-full py-2">💾 保存修改</button>
          <div id="drawer-edit-actions" class="grid grid-cols-3 gap-1.5">
            <button type="button" data-testid="btn-add-child" id="btn-add-child" class="pill-btn">＋ 新增下级</button>
            <button type="button" data-testid="btn-focus-subtree" id="btn-focus-subtree" aria-pressed="false" class="pill-btn">🎯 聚焦团队</button>
            <button type="button" data-testid="btn-delete-member" id="btn-delete-member" class="pill-btn btn-danger-outline">🗑️ 删除节点</button>
          </div>
        </div>
      </div>
    </aside>
  </div>

  <datalist id="parent-options-datalist"></datalist>

  <!-- Safe Delete Modal (Single & Multi-Select Batch Mode) -->
  <div data-testid="delete-modal" id="delete-modal" role="dialog" aria-modal="true" aria-label="安全删除会员" class="modal-backdrop hidden">
    <div class="modal-card max-w-md p-4 space-y-3">
      <div class="flex items-center justify-between gap-2 border-b border-[var(--border,#e2e8f0)] pb-2">
        <h3 class="text-sm font-bold text-neg">🗑️ 安全删除节点 / 分支（支持「↩️ 撤销」恢复）</h3>
        <button type="button" data-testid="btn-close-delete-modal" id="btn-close-delete-modal" class="pill-btn">✕</button>
      </div>
      <div id="delete-modal-info" class="text-xs space-y-1 tabular-nums"></div>
      <div class="space-y-2 text-xs">
        <label class="flex items-start gap-2 p-2.5 rounded-lg border border-[var(--border,#e2e8f0)] cursor-pointer">
          <input type="radio" name="delete-strategy" value="reparent" data-testid="delete-strategy-reparent" id="delete-strategy-reparent" checked class="mt-0.5" />
          <span><strong>安全防断链删除（默认推荐）</strong><br/><span class="text-muted">仅删除选中节点，其直推下级自动上移挂靠至原上级。</span></span>
        </label>
        <label class="flex items-start gap-2 p-2.5 rounded-lg border border-[var(--border,#e2e8f0)] cursor-pointer">
          <input type="radio" name="delete-strategy" value="cascade" data-testid="delete-strategy-cascade" id="delete-strategy-cascade" class="mt-0.5" />
          <span><strong class="text-neg">级联删除整个错误子分支</strong><br/><span class="text-muted">删除选中节点及其名下全部子孙成员（误删后可点顶栏「↩️ 撤销」完整复原）。</span></span>
        </label>
        <div id="delete-cascade-confirm-row" class="hidden p-2.5 rounded-lg border" style="border-color: var(--error, #dc2626); background-color: color-mix(in srgb, var(--error, #dc2626) 10%, transparent);">
          <label class="flex items-center gap-2 cursor-pointer font-semibold text-neg">
            <input type="checkbox" data-testid="delete-cascade-confirm" id="delete-cascade-confirm" />
            <span id="delete-cascade-confirm-label">我已确认级联删除该节点及全部下级成员</span>
          </label>
        </div>
      </div>
      <div class="flex items-center justify-between gap-2 pt-2 border-t border-[var(--border,#e2e8f0)]">
        <span class="text-xs text-muted">Enter 确认 · Esc 取消</span>
        <div class="flex items-center gap-2">
          <button type="button" id="btn-cancel-delete" class="pill-btn">取消</button>
          <button type="button" data-testid="btn-confirm-delete" id="btn-confirm-delete" class="pill-btn btn-danger">确认删除</button>
        </div>
      </div>
    </div>
  </div>

  <!-- Incremental Backend Merge Modal -->
  <div data-testid="merge-modal" id="merge-modal" role="dialog" aria-modal="true" aria-label="后台新表增量合并" class="modal-backdrop hidden">
    <div class="modal-card max-w-2xl p-4 space-y-3">
      <div class="flex items-center justify-between gap-2 border-b border-[var(--border,#e2e8f0)] pb-2">
        <h3 class="text-sm font-bold">📥 后台导出新表智能增量合并（.xlsx / .csv / .tsv）</h3>
        <button type="button" data-testid="btn-close-merge-modal" id="btn-close-merge-modal" class="pill-btn">✕</button>
      </div>
      <p class="text-xs text-muted">
        自动识别后台导出表结构并<strong>自动新增分支</strong>，按手机号增量更新资金与时间，<strong>100% 保护</strong>原有 <strong>姓名 / ID / 彩色标签 / 手工备注</strong> 与全部已标注的 <strong>📌/📍 地区</strong>；缺失老会员永不删除，支持 <code>Ctrl+Z</code> 一键撤回。
      </p>
      <div class="space-y-2 text-xs">
        <label class="flex flex-col gap-1">
          <span class="font-semibold">选择后台导出的 .xlsx / .csv / .tsv 文件（也可直接将表格拖入软件窗口）</span>
          <input type="file" data-testid="merge-file-input" id="merge-file-input" accept=".xlsx,.csv,.tsv" class="field-input text-xs" />
        </label>
        <details class="rounded-lg border border-[var(--border,#e2e8f0)] p-2">
          <summary class="cursor-pointer font-semibold text-muted">或直接粘贴 CSV / TSV 文本预览</summary>
          <div class="mt-2 space-y-1.5">
            <textarea data-testid="merge-paste-textarea" id="merge-paste-textarea" rows="3" class="field-input text-xs" placeholder="手机号,所属上级,充值金额,实际提现金额,最近登录IP&#10;13800001001,代理01A线,9000,2000.00,114.219.79.216"></textarea>
            <button type="button" id="btn-parse-merge-paste" class="pill-btn">解析粘贴内容</button>
          </div>
        </details>
        <label class="flex items-center gap-2 p-2 rounded-lg surface-secondary cursor-pointer">
          <input type="checkbox" data-testid="merge-preserve-parent" id="merge-preserve-parent" />
          <span><strong>锁定现有上级不调线（默认关闭）</strong>：不勾选时默认按新后台表「上级账号」自动同步调线（自动拦截环路）</span>
        </label>
        <label class="flex items-center gap-2 p-2 rounded-lg surface-secondary cursor-pointer">
          <input type="checkbox" data-testid="merge-auto-geo" id="merge-auto-geo" checked />
          <span><strong>📍 为新增会员及空白地区成员自动推算 IP 归属地（默认开启）</strong>：仅发纯 IP，<strong>100% 保护</strong>老会员已有 <strong>📌/📍</strong> 地区不被 VPN 覆盖</span>
        </label>
        <label class="flex items-center gap-2 px-2 py-1.5 rounded-lg surface-secondary cursor-pointer text-muted">
          <input type="checkbox" data-testid="merge-refresh-auto-geo" id="merge-refresh-auto-geo" />
          <span>🔄 同时按新表 IP 刷新老会员未锁定的 <strong>📍</strong> 地区（默认关闭，防 VPN 跳 IP 覆写；<strong>📌</strong> 人工锁定永远不动）</span>
        </label>
      </div>
      <div
        data-testid="merge-preview-summary"
        id="merge-preview-summary"
        data-added="0"
        data-updated="0"
        data-preserved="0"
        data-parent-updated="0"
        data-skipped-cycles="0"
        data-errors="0"
        class="rounded-lg p-3 text-xs border border-[var(--border,#e2e8f0)] surface-secondary space-y-1.5 tabular-nums max-h-72 overflow-y-auto"
      >请选择 .xlsx / .csv / .tsv 文件查看增量合并与新增分支预览。</div>
      <div class="flex items-center justify-between gap-2 pt-2 border-t border-[var(--border,#e2e8f0)]">
        <button type="button" data-testid="btn-merge-skip-geo" id="btn-merge-skip-geo" class="pill-btn hidden">⏭️ 跳过 IP 联网解析直接合并</button>
        <span class="flex-1"></span>
        <button type="button" id="btn-cancel-merge" class="pill-btn">取消</button>
        <button type="button" data-testid="btn-confirm-merge" id="btn-confirm-merge" disabled class="pill-btn btn-primary">确认增量合并</button>
      </div>
    </div>
  </div>

  <!-- Smart Drag-and-Drop Action Guard Modal (for 5-sheet master files dropped onto populated Desktop EXE canvas) -->
  <div data-testid="drop-action-modal" id="drop-action-modal" role="dialog" aria-modal="true" aria-label="选择导入方式" class="modal-backdrop hidden">
    <div class="modal-card max-w-md p-4 space-y-3">
      <div class="flex items-center justify-between gap-2 border-b border-[var(--border,#e2e8f0)] pb-2">
        <h3 class="text-sm font-bold">📂 检测到您拖入了表格文件</h3>
        <button type="button" data-testid="btn-close-drop-action" id="btn-close-drop-action" class="pill-btn">✕</button>
      </div>
      <p id="drop-action-desc" class="text-xs text-muted leading-relaxed">
        当前画布已有会员数据。请选择要将拖入的文件作为「增量合并」保留当前标注，还是切换打开为新工作表？
      </p>
      <div class="flex flex-col gap-2 pt-1">
        <button type="button" data-testid="btn-drop-as-merge" id="btn-drop-as-merge" class="pill-btn btn-primary py-2 text-xs">🔄 作为增量合并导入（100% 保护当前姓名/地区/标签 · 推荐）</button>
        <button type="button" data-testid="btn-drop-as-open" id="btn-drop-as-open" class="pill-btn py-2 text-xs">📂 切换为新工作表整体打开（替换当前画布）</button>
      </div>
      <div class="flex justify-end pt-1 border-t border-[var(--border,#e2e8f0)]">
        <button type="button" id="btn-cancel-drop-action" class="pill-btn">取消</button>
      </div>
    </div>
  </div>

  <!-- Custom Right-Click Context Menu (Zero native browser menu, zero conflict with right-drag pan) -->
  <div data-testid="canvas-context-menu" id="canvas-context-menu" role="menu" class="hidden"></div>

  <!-- Batch Profile Import Modal -->
  <div data-testid="batch-profile-modal" id="batch-profile-modal" role="dialog" aria-modal="true" aria-label="批量补录资料" class="modal-backdrop hidden">
    <div class="modal-card max-w-lg p-4 space-y-3">
      <div class="flex items-center justify-between gap-2 border-b border-[var(--border,#e2e8f0)] pb-2">
        <h3 class="text-sm font-bold">👥 批量补录会员资料（手机号,ID,姓名,备注）</h3>
        <button type="button" data-testid="btn-close-batch-modal" id="btn-close-batch-modal" class="pill-btn">✕</button>
      </div>
      <p class="text-xs text-muted">
        每行一条，支持逗号或 Tab 分隔。仅更新非空的 ID / 姓名 / 备注，绝不改动资金与上下级关系。
      </p>
      <textarea
        data-testid="batch-profile-textarea"
        id="batch-profile-textarea"
        rows="6"
        class="field-input text-xs tabular-nums"
        placeholder="手机号,ID,姓名,备注&#10;13800001001,VIP001,张主管,华东一区&#10;13800001002,VIP002,李队长,"
      ></textarea>
      <div data-testid="batch-profile-result" id="batch-profile-result" class="hidden rounded-lg p-2.5 text-xs border border-[var(--border,#e2e8f0)] surface-secondary"></div>
      <div class="flex items-center justify-end gap-2 pt-2 border-t border-[var(--border,#e2e8f0)]">
        <button type="button" id="btn-cancel-batch" class="pill-btn">关闭</button>
        <button type="button" data-testid="btn-confirm-batch-profile" id="btn-confirm-batch-profile" class="pill-btn btn-primary">执行批量补录</button>
      </div>
    </div>
  </div>

  <!-- HD PNG Export Modal -->
  <div data-testid="png-export-modal" id="png-export-modal" role="dialog" aria-modal="true" aria-label="导出子团队高清PNG" class="modal-backdrop hidden">
    <div class="modal-card max-w-lg p-4 space-y-3">
      <div class="flex items-center justify-between gap-2 border-b border-[var(--border,#e2e8f0)] pb-2">
        <h3 class="text-sm font-bold">📸 导出高清 PNG 图片</h3>
        <button type="button" data-testid="btn-close-png-modal" id="btn-close-png-modal" class="pill-btn">✕</button>
      </div>
      <div id="png-export-scope-info" class="rounded-lg p-2.5 text-xs surface-secondary border border-[var(--border,#e2e8f0)] tabular-nums"></div>
      <div class="space-y-2 text-xs">
        <div class="flex flex-wrap items-center gap-2">
          <span class="font-semibold">背景主题：</span>
          <label class="flex items-center gap-1 cursor-pointer"><input type="radio" name="png-bg-theme" value="light" id="png-bg-light" checked /> 清爽浅色白底（推荐）</label>
          <label class="flex items-center gap-1 cursor-pointer"><input type="radio" name="png-bg-theme" value="dark" id="png-bg-dark" /> 深色暗底</label>
          <label class="flex items-center gap-1 cursor-pointer"><input type="radio" name="png-bg-theme" value="current" id="png-bg-current" /> 跟随当前</label>
        </div>
        <div class="flex flex-wrap items-center gap-2">
          <span class="font-semibold">清晰度倍率：</span>
          <select id="png-opt-scale" data-testid="png-opt-scale" class="select-ctrl">
            <option value="2" selected>超清 2x（推荐，文件适中）</option>
            <option value="3">极清 3x（打印/放大更锐利）</option>
          </select>
        </div>
        <label class="flex items-center gap-2 p-2 rounded-lg surface-secondary cursor-pointer">
          <input type="checkbox" id="png-opt-header" data-testid="png-opt-header" checked />
          <span><strong>包含顶部子团队汇总标题栏</strong>（显示团队长、总人数、总充值、总实提、净现金流与导出时间）</span>
        </label>
        <label class="flex items-center gap-2 p-2 rounded-lg surface-secondary cursor-pointer">
          <input type="checkbox" id="png-opt-expand-all" data-testid="png-opt-expand-all" checked />
          <span><strong>全展开完整子树</strong>（取消勾选则仅按当前已展开分支出图）</span>
        </label>
        <label class="flex items-center gap-2 p-2 rounded-lg surface-secondary cursor-pointer">
          <input type="checkbox" id="png-opt-mask-phone" data-testid="png-opt-mask-phone" />
          <span><strong>🔒 手机号脱敏打码（如 138****1001）</strong>：方便发微信群复盘而不泄露完整手机号</span>
        </label>
      </div>
      <div id="png-export-status" data-testid="png-export-status" class="hidden rounded-lg p-2.5 text-xs border border-[var(--border,#e2e8f0)] surface-secondary tabular-nums"></div>
      <div id="png-preview-wrap" class="hidden max-w-full overflow-auto rounded-lg border border-[var(--border,#e2e8f0)] p-2" style="max-height:200px;">
        <img id="png-preview-img" alt="导出PNG预览" style="max-width:100%; height:auto; display:block;" />
      </div>
      <div class="flex items-center justify-end gap-2 pt-2 border-t border-[var(--border,#e2e8f0)]">
        <button type="button" id="btn-cancel-png" class="pill-btn">关闭</button>
        <button type="button" data-testid="btn-confirm-export-png" id="btn-confirm-export-png" class="pill-btn btn-primary">📸 生成并保存高清PNG</button>
      </div>
    </div>
  </div>

  <!-- Multi-User Real-Time Collaboration Room Modal (Desktop EXE) -->
  <div data-testid="collab-room-modal" id="collab-room-modal" role="dialog" aria-modal="true" aria-label="多人实时协作房间" class="modal-backdrop hidden">
    <div class="modal-card max-w-xl p-4 space-y-3">
      <div class="flex items-center justify-between gap-2 border-b border-[var(--border,#e2e8f0)] pb-2">
        <h3 class="text-sm font-bold">🌐 多人实时协作（专属云服务器 50ms 实时同步）</h3>
        <button type="button" data-testid="btn-close-collab-modal" id="btn-close-collab-modal" class="pill-btn">✕</button>
      </div>

      <!-- Current Live Room Status -->
      <div id="collab-modal-status-box" class="rounded-lg p-2.5 text-xs surface-secondary border border-[var(--border,#e2e8f0)] space-y-1.5">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <span id="collab-modal-status" data-testid="collab-modal-status" class="font-semibold">⚪ 当前未加入协作房间（单机离线模式）</span>
          <div class="flex flex-wrap items-center gap-1.5">
            <button type="button" data-testid="btn-collab-open-share" id="btn-collab-open-share" class="pill-btn btn-primary hidden">🔗 获取分享链接</button>
            <button type="button" data-testid="btn-collab-copy-invite" id="btn-collab-copy-invite" class="pill-btn hidden">📋 复制邀请码</button>
            <button type="button" data-testid="btn-collab-disconnect" id="btn-collab-disconnect" class="pill-btn btn-danger-outline hidden">🔌 断开协作</button>
          </div>
        </div>
        <div id="collab-online-list" data-testid="collab-online-list" class="text-muted"></div>
        <div id="collab-invite-display" data-testid="collab-invite-display" class="hidden font-semibold text-prim break-all"></div>
      </div>

      <!-- Nickname & 1-Click Share URL / Invite Paste -->
      <div class="grid grid-cols-2 gap-2 text-xs">
        <label class="flex flex-col gap-1">
          <span class="font-semibold">我的协作昵称（同事可见）*</span>
          <input type="text" id="collab-nickname" data-testid="collab-nickname" class="field-input" placeholder="如：张总 / 小李 / 王姐" />
        </label>
        <label class="flex flex-col gap-1">
          <span class="font-semibold">⚡ 粘贴分享链接或邀请码一键加入</span>
          <div class="flex items-center gap-1">
            <input type="text" id="collab-invite-input" data-testid="collab-invite-input" class="field-input flex-1" placeholder="http://.../s/... 或 MHT-ROOM-..." />
            <button type="button" id="btn-collab-apply-invite" data-testid="btn-collab-apply-invite" class="pill-btn btn-primary shrink-0">加入</button>
          </div>
        </label>
      </div>

      <!-- Backend Mode Tabs (Cloud Server / 50ms Host is Tab 1 Default!) -->
      <div class="flex items-center gap-1.5 border-b border-[var(--border,#e2e8f0)] pb-2 text-xs">
        <button type="button" id="collab-tab-lan" data-testid="collab-tab-lan" data-active="true" class="pill-btn">🚀 我的专属云服务器 / 50ms 主机（推荐）</button>
        <button type="button" id="collab-tab-gsheet" data-testid="collab-tab-gsheet" data-active="false" class="pill-btn">☁️ Google Sheets 备用房间</button>
      </div>

      <!-- Panel A (Default): Dedicated Cloud Server / Built-in LAN 50ms SSE Hub -->
      <div id="collab-panel-lan" class="space-y-2.5 text-xs">
        <div class="p-2.5 rounded-lg surface-secondary border border-[var(--border,#e2e8f0)] space-y-2">
          <div class="font-bold text-pos">1) 连接您的专属云服务器（开机自动重连 · 50ms 全端双向同步）</div>
          <div class="grid grid-cols-2 gap-2">
            <label class="flex flex-col gap-1">
              <span>云服务器 / 局域网主机地址</span>
              <input type="text" id="collab-lan-url" data-testid="collab-lan-url" class="field-input" placeholder="http://您的服务器IP:18888" />
            </label>
            <label class="flex flex-col gap-1">
              <span>房间口令 / 分享令牌</span>
              <input type="password" id="collab-lan-key" data-testid="collab-lan-key" class="field-input" placeholder="服务器口令或自动填充" />
            </label>
          </div>
          <div class="flex flex-wrap items-center gap-2">
            <button type="button" id="btn-collab-join-lan" data-testid="btn-collab-join-lan" class="pill-btn btn-primary">🟢 连接并同步 50ms 实时房间</button>
          </div>
        </div>
        <div class="p-2.5 rounded-lg surface-secondary border border-[var(--border,#e2e8f0)] space-y-2">
          <div class="font-bold text-prim">2) 备用：把当前电脑临时变成局域网 50ms 协作主机</div>
          <div class="flex flex-wrap items-center gap-2">
            <button type="button" id="btn-collab-host-start" data-testid="btn-collab-host-start" class="pill-btn">🏠 开启本机实时协作主机</button>
            <button type="button" id="btn-collab-host-stop" data-testid="btn-collab-host-stop" class="pill-btn btn-danger-outline hidden">⏹ 停止主机</button>
          </div>
          <div id="collab-host-info" data-testid="collab-host-info" class="text-muted"></div>
        </div>
      </div>

      <!-- Panel B (Secondary): Google Sheets Real-Time Room -->
      <div id="collab-panel-gsheet" class="hidden space-y-2 text-xs">
        <p class="text-muted">备用方案：以团队私有 Google Sheets 为云端真源（3秒增量同步 · 32位强口令保护）。</p>
        <div class="grid grid-cols-2 gap-2">
          <label class="flex flex-col gap-1 col-span-2">
            <span>Apps Script Web App 链接</span>
            <input type="text" id="collab-gsheet-url" data-testid="collab-gsheet-url" class="field-input" placeholder="https://script.google.com/macros/s/.../exec" />
          </label>
          <label class="flex flex-col gap-1 col-span-2">
            <span>强房间口令（COLLAB_SYNC_KEY，在表格内运行 initCollabRoomKey 生成）</span>
            <input type="password" id="collab-gsheet-key" data-testid="collab-gsheet-key" class="field-input" placeholder="粘贴 32 位房间口令" />
          </label>
        </div>
        <div class="flex flex-wrap items-center gap-2 pt-1">
          <button type="button" id="btn-collab-join-gsheet" data-testid="btn-collab-join-gsheet" class="pill-btn btn-primary">🟢 加入 Google Sheets 实时房间</button>
          <button type="button" id="btn-collab-gsheet-gen-invite" data-testid="btn-collab-gsheet-gen-invite" class="pill-btn">🔑 生成邀请码发给同事</button>
        </div>
      </div>

      <div class="flex items-center justify-end gap-2 pt-2 border-t border-[var(--border,#e2e8f0)]">
        <button type="button" id="btn-cancel-collab-modal" class="pill-btn">关闭</button>
      </div>
    </div>
  </div>

  <!-- Dual-Mode Cloud Share Link Modal (Desktop EXE & Web Hub) -->
  <div data-testid="share-link-modal" id="share-link-modal" role="dialog" aria-modal="true" aria-label="分享实时协作链接" class="modal-backdrop hidden">
    <div class="modal-card max-w-xl p-4 space-y-3">
      <div class="flex items-center justify-between gap-2 border-b border-[var(--border,#e2e8f0)] pb-2">
        <h3 class="text-sm font-bold text-prim">🔗 分享实时协作链接（点开免密码 · 50ms 全端同步）</h3>
        <button type="button" data-testid="btn-close-share-modal" id="btn-close-share-modal" class="pill-btn">✕</button>
      </div>
      <div id="share-modal-online-summary" data-testid="share-modal-online-summary" class="text-xs rounded-lg p-2 surface-secondary border border-[var(--border,#e2e8f0)] text-muted">
        正在连接云服务器获取分享链接…
      </div>

      <!-- Card 1: Co-Edit Share Link -->
      <div id="share-edit-card" data-testid="share-edit-card" class="rounded-lg p-3 border border-[var(--border,#e2e8f0)] space-y-2 text-xs" style="background:color-mix(in srgb,var(--primary,#2563eb) 5%,var(--card,#ffffff));">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <div class="font-bold text-prim">✏️ 同步编辑链接（微信 / 浏览器点开即同步编辑 · 支持粘贴进 EXE）</div>
          <span id="share-edit-status" data-testid="share-edit-status" class="badge badge-pos">✅ 生效中 · 长期有效</span>
        </div>
        <p class="text-muted">同事用手机或电脑点开即可 0 密码进入实时树状图并同步编辑、导入新表、下载 Excel 与回滚快照（不含管理员重置权限）。</p>
        <div class="flex items-center gap-1.5">
          <input type="text" id="share-edit-url" data-testid="share-edit-url" readonly class="field-input flex-1 font-mono text-[11.5px]" value="" />
          <button type="button" id="btn-share-copy-edit" data-testid="btn-share-copy-edit" class="pill-btn btn-primary shrink-0">📋 复制编辑链接</button>
        </div>
        <div id="share-edit-admin-controls" data-testid="share-edit-admin-controls" class="flex flex-wrap items-center gap-1.5 pt-1 border-t border-[var(--border,#e2e8f0)] hidden">
          <label class="flex items-center gap-1 text-muted">
            <span class="whitespace-nowrap shrink-0">重置有效期：</span>
            <select id="share-edit-ttl" data-testid="share-edit-ttl" class="field-input !h-7 !py-0 !px-2 !w-auto text-xs">
              <option value="0">长期有效</option>
              <option value="168">7 天有效</option>
              <option value="24">24 小时有效</option>
            </select>
          </label>
          <button type="button" id="btn-share-reset-edit" data-testid="btn-share-reset-edit" class="pill-btn btn-danger-outline">🔄 作废旧链接重生成</button>
          <button type="button" id="btn-share-toggle-edit" data-testid="btn-share-toggle-edit" class="pill-btn">⏸️ 暂停此链接</button>
        </div>
      </div>

      <!-- Card 2: Read-Only View Share Link -->
      <div id="share-view-card" data-testid="share-view-card" class="rounded-lg p-3 border border-[var(--border,#e2e8f0)] space-y-2 text-xs surface-secondary">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <div class="font-bold">👁️ 仅查看只读链接（实时看图与战力雷达 · 前后端双锁不可修改）</div>
          <span id="share-view-status" data-testid="share-view-status" class="badge badge-pos">✅ 生效中 · 长期有效</span>
        </div>
        <p class="text-muted">适合发给老板或外部人员只看树状图与地区战力雷达：50ms 实时跟随最新变化，禁止修改、删改、导入与导出整表。</p>
        <div class="flex items-center gap-1.5">
          <input type="text" id="share-view-url" data-testid="share-view-url" readonly class="field-input flex-1 font-mono text-[11.5px]" value="" />
          <button type="button" id="btn-share-copy-view" data-testid="btn-share-copy-view" class="pill-btn shrink-0">📋 复制只读链接</button>
        </div>
        <div id="share-view-admin-controls" data-testid="share-view-admin-controls" class="flex flex-wrap items-center gap-1.5 pt-1 border-t border-[var(--border,#e2e8f0)] hidden">
          <label class="flex items-center gap-1 text-muted">
            <span class="whitespace-nowrap shrink-0">重置有效期：</span>
            <select id="share-view-ttl" data-testid="share-view-ttl" class="field-input !h-7 !py-0 !px-2 !w-auto text-xs">
              <option value="0">长期有效</option>
              <option value="168">7 天有效</option>
              <option value="24">24 小时有效</option>
            </select>
          </label>
          <button type="button" id="btn-share-reset-view" data-testid="btn-share-reset-view" class="pill-btn btn-danger-outline">🔄 作废旧链接重生成</button>
          <button type="button" id="btn-share-toggle-view" data-testid="btn-share-toggle-view" class="pill-btn">⏸️ 暂停此链接</button>
        </div>
      </div>

      <div id="share-guest-hint" class="hidden text-[11.5px] text-muted">
        ℹ️ 提示：您当前通过分享链接接入，可直接复制链接分享给同事；作废/重置或暂停链接仅限管理员本人操作。
      </div>

      <div class="flex items-center justify-end gap-2 pt-2 border-t border-[var(--border,#e2e8f0)]">
        <button type="button" id="btn-cancel-share-modal" class="pill-btn">关闭</button>
      </div>
    </div>
  </div>

  <!-- 4-Stage Online Self-Update Progress Modal (Desktop EXE) -->
  <div data-testid="gh-update-progress-modal" id="gh-update-progress-modal" role="dialog" aria-modal="true" aria-label="软件在线更新进度" class="modal-backdrop hidden">
    <div class="modal-card max-w-md p-4 space-y-3">
      <div class="flex items-center justify-between gap-2 border-b border-[var(--border,#e2e8f0)] pb-2">
        <h3 class="text-sm font-bold text-prim">🚀 正在一键在线更新（本地数据零影响）</h3>
        <button type="button" data-testid="btn-close-upd-progress" id="btn-close-upd-progress" disabled class="pill-btn">✕</button>
      </div>
      <div id="gh-upd-stage-badges" class="flex flex-wrap items-center gap-1.5 text-xs">
        <span data-upd-stage="backup" class="badge badge-neutral">1. 备份数据</span>
        <span data-upd-stage="downloading" class="badge badge-neutral">2. 流式下载</span>
        <span data-upd-stage="verifying" class="badge badge-neutral">3. SHA-256校验</span>
        <span data-upd-stage="restarting" class="badge badge-neutral">4. 无缝重启</span>
      </div>
      <div class="upd-progress-track">
        <div id="gh-upd-bar" data-testid="gh-upd-bar" class="upd-progress-fill"></div>
      </div>
      <div class="flex items-center justify-between text-xs tabular-nums">
        <span id="gh-upd-msg" data-testid="gh-upd-msg" class="font-semibold">准备开始更新…</span>
        <span id="gh-upd-pct" data-testid="gh-upd-pct" class="font-bold text-prim">0%</span>
      </div>
      <div id="gh-upd-detail" data-testid="gh-upd-detail" class="text-xs text-muted tabular-nums">更新前将强制落盘双重本地备份，绝不丢失您当前未保存的修改。</div>
    </div>
  </div>

  <!-- Split Public/Private GitHub Updater, Google Sheets & Backup Restore Modal (Desktop EXE) -->
  <div data-testid="gh-settings-modal" id="gh-settings-modal" role="dialog" aria-modal="true" aria-label="软件更新、私有库与历史备份设置" class="modal-backdrop hidden">
    <div class="modal-card max-w-xl p-4 space-y-3">
      <div class="flex items-center justify-between gap-2 border-b border-[var(--border,#e2e8f0)] pb-2">
        <h3 class="text-sm font-bold">⚙️ 在线更新、云端同步与历史自动备份</h3>
        <button type="button" data-testid="btn-close-gh-settings" id="btn-close-gh-settings" class="pill-btn">✕</button>
      </div>
      <div class="space-y-2.5 text-xs">
        <div class="p-3 rounded-lg surface-secondary border border-[var(--border,#e2e8f0)] space-y-2">
          <div class="font-bold text-prim">🚀 双轨安全在线更新（公开软件库免 Token + 私有数据表库独立鉴权）</div>
          <div class="grid grid-cols-2 gap-2">
            <label class="flex flex-col gap-1 col-span-2">
              <span>公开零数据软件更新仓库（免填 Token，自动检测与一键更新 EXE）</span>
              <input type="text" id="gh-cfg-app-repo" data-testid="gh-cfg-app-repo" class="field-input" placeholder="qianshou330-cyber/member-hierarchy-tree-app" />
            </label>
            <label class="flex flex-col gap-1">
              <span>私有业务源表格仓库（owner/repo）</span>
              <input type="text" id="gh-cfg-repo" data-testid="gh-cfg-repo" class="field-input" placeholder="qianshou330-cyber/member-hierarchy-tree-desktop" />
            </label>
            <label class="flex flex-col gap-1">
              <span>源表格仓库路径</span>
              <input type="text" id="gh-cfg-datapath" data-testid="gh-cfg-datapath" class="field-input" placeholder="data/latest.xlsx" />
            </label>
            <label class="flex flex-col gap-1 col-span-2">
              <span>私有数据仓库只读令牌（仅同步私有源表格需要；软件更新免填，仅存本机）</span>
              <input type="password" id="gh-cfg-token" data-testid="gh-cfg-token" class="field-input" placeholder="github_pat_...（仅拉取私有表时填写）" />
            </label>
          </div>
          <div class="flex flex-wrap items-center gap-2 pt-1">
            <button type="button" data-testid="btn-save-gh-config" id="btn-save-gh-config" class="pill-btn btn-primary">💾 保存配置</button>
            <button type="button" data-testid="btn-test-gh-conn" id="btn-test-gh-conn" class="pill-btn">🧪 测试连接</button>
            <button type="button" data-testid="btn-modal-check-update" id="btn-modal-check-update" class="pill-btn">🔄 立即检查更新</button>
          </div>
          <div id="gh-cfg-status" data-testid="gh-cfg-status" class="text-muted"></div>
        </div>

        <div class="p-3 rounded-lg surface-secondary border border-[var(--border,#e2e8f0)] space-y-2">
          <div class="font-bold text-pos">☁️ 私有 Google Sheets 备份同步（对接 Apps Script Web App）</div>
          <div class="grid grid-cols-2 gap-2">
            <label class="flex flex-col gap-1 col-span-2">
              <span>Apps Script Web App 网址（https://script.google.com/macros/s/.../exec）</span>
              <input type="text" id="gsheet-cfg-url" data-testid="gsheet-cfg-url" class="field-input" placeholder="粘贴部署后的网页应用链接" />
            </label>
            <label class="flex flex-col gap-1 col-span-2">
              <span>房间 / 同步口令（COLLAB_SYNC_KEY）</span>
              <input type="password" id="gsheet-cfg-key" data-testid="gsheet-cfg-key" class="field-input" placeholder="32位强口令" />
            </label>
          </div>
          <div class="flex flex-wrap items-center gap-2 pt-1">
            <button type="button" data-testid="btn-gsheet-pull" id="btn-gsheet-pull" class="pill-btn">⬇️ 从云端拉取到本地</button>
            <button type="button" data-testid="btn-gsheet-push-merge" id="btn-gsheet-push-merge" class="pill-btn btn-primary">⬆️ 增量推送到云端</button>
            <button type="button" data-testid="btn-gsheet-push-replace" id="btn-gsheet-push-replace" class="pill-btn">⬆️ 整表覆盖推送</button>
          </div>
          <div id="gsheet-sync-status" data-testid="gsheet-sync-status" class="text-muted"></div>
        </div>

        <div class="p-3 rounded-lg surface-secondary border border-[var(--border,#e2e8f0)] space-y-2">
          <div class="flex items-center justify-between gap-2">
            <span class="font-bold">⏪ 本地历史自动备份（每次更新 / 合并前自动保留）</span>
            <button type="button" id="btn-refresh-backups" data-testid="btn-refresh-backups" class="pill-btn">🔄 刷新列表</button>
          </div>
          <div id="backup-list-box" data-testid="backup-list-box" class="space-y-1.5 max-h-40 overflow-y-auto text-xs text-muted">暂无历史自动备份</div>
        </div>
      </div>
      <div class="flex items-center justify-end gap-2 pt-2 border-t border-[var(--border,#e2e8f0)]">
        <button type="button" id="btn-cancel-gh-settings" class="pill-btn">关闭</button>
      </div>
    </div>
  </div>

  <!-- Web Server Rolling Backups Modal -->
  <div data-testid="web-backups-modal" id="web-backups-modal" role="dialog" aria-modal="true" aria-label="服务器历史备份与回滚" class="modal-backdrop hidden">
    <div class="modal-card max-w-xl p-4 space-y-3">
      <div class="flex items-center justify-between gap-2 border-b border-[var(--border,#e2e8f0)] pb-2">
        <h3 class="text-sm font-bold">⏪ 云端服务器历史快照回滚</h3>
        <button type="button" data-testid="btn-close-web-backups" id="btn-close-web-backups" class="pill-btn">✕</button>
      </div>
      <div class="text-xs text-muted leading-relaxed">
        服务器每隔 15 分钟在发生编辑时自动保存历史快照（最多滚动保留 50 份）。点击「恢复此快照」将立即原子写回服务器主表并通过 50ms SSE 实时同步给所有在线同事。
      </div>
      <div class="flex items-center justify-between gap-2">
        <span class="text-xs font-semibold">可用快照列表</span>
        <button type="button" data-testid="btn-refresh-web-backups" id="btn-refresh-web-backups" class="pill-btn">🔄 刷新列表</button>
      </div>
      <div id="web-backup-list-box" data-testid="web-backup-list-box" class="space-y-1.5 max-h-64 overflow-y-auto text-xs text-muted">正在加载服务器备份列表…</div>
      <div class="flex items-center justify-end gap-2 pt-2 border-t border-[var(--border,#e2e8f0)]">
        <button type="button" id="btn-cancel-web-backups" class="pill-btn">关闭</button>
      </div>
    </div>
  </div>

  <!-- Web Server Desktop EXE Invite Code Modal -->
  <div data-testid="web-invite-modal" id="web-invite-modal" role="dialog" aria-modal="true" aria-label="Windows 桌面 EXE 实时接入邀请码" class="modal-backdrop hidden">
    <div class="modal-card max-w-lg p-4 space-y-3">
      <div class="flex items-center justify-between gap-2 border-b border-[var(--border,#e2e8f0)] pb-2">
        <h3 class="text-sm font-bold">📋 Windows 桌面版 EXE 50ms 实时接入邀请码</h3>
        <button type="button" data-testid="btn-close-web-invite" id="btn-close-web-invite" class="pill-btn">✕</button>
      </div>
      <div class="text-xs text-muted leading-relaxed">
        把下方邀请码发给使用 <strong>Windows 桌面版 EXE</strong> 的同事：打开 EXE 后点击顶部 <strong>「🌐 多人协作」→ 粘贴邀请码 → 一键填入并加入</strong>，即可与当前网页版双向 50ms 毫秒级实时同步！
      </div>
      <label class="flex flex-col gap-1 text-xs">
        <span class="font-semibold">桌面版专用房间邀请码（内含服务器地址与访问口令，请勿外泄）</span>
        <textarea id="web-invite-code-input" data-testid="web-invite-code-input" rows="3" readonly class="field-input font-mono text-xs select-all"></textarea>
      </label>
      <div id="web-invite-online-summary" class="text-xs text-muted"></div>
      <div class="flex items-center justify-end gap-2 pt-2 border-t border-[var(--border,#e2e8f0)]">
        <button type="button" data-testid="btn-copy-web-invite-now" id="btn-copy-web-invite-now" class="pill-btn btn-primary">📋 复制邀请码</button>
        <button type="button" id="btn-cancel-web-invite" class="pill-btn">关闭</button>
      </div>
    </div>
  </div>

  <!-- 3-Way Data Merge Conflict Resolver Modal -->
  <div data-testid="gh-conflict-modal" id="gh-conflict-modal" role="dialog" aria-modal="true" aria-label="GitHub 源数据三方合并与冲突解决" class="modal-backdrop hidden">
    <div class="modal-card max-w-3xl p-4 space-y-3">
      <div class="flex items-center justify-between gap-2 border-b border-[var(--border,#e2e8f0)] pb-2">
        <h3 class="text-sm font-bold">⚡ GitHub 新版源表格三方合并 & 冲突对比</h3>
        <button type="button" data-testid="btn-close-conflict-modal" id="btn-close-conflict-modal" class="pill-btn">✕</button>
      </div>
      <div id="gh-conflict-summary" data-testid="gh-conflict-summary" class="rounded-lg p-2.5 text-xs surface-secondary border border-[var(--border,#e2e8f0)] tabular-nums"></div>
      <div id="gh-conflict-batch-bar" class="flex flex-wrap items-center justify-between gap-2 text-xs">
        <span class="font-semibold text-warn">以下字段在本地与 GitHub 新表中均有不同修改，请逐项确认保留哪一方：</span>
        <div class="flex items-center gap-1.5">
          <button type="button" data-testid="btn-conflicts-all-local" id="btn-conflicts-all-local" class="pill-btn">🖥️ 冲突全部保留本地</button>
          <button type="button" data-testid="btn-conflicts-all-remote" id="btn-conflicts-all-remote" class="pill-btn">☁️ 冲突全部采用云端</button>
        </div>
      </div>
      <div class="scroll-pane rounded-lg border border-[var(--border,#e2e8f0)]" style="max-height: 320px;">
        <table class="data-table">
          <thead>
            <tr>
              <th>手机号</th>
              <th>冲突字段</th>
              <th>原基准值</th>
              <th>🖥️ 本地修改值</th>
              <th>☁️ GitHub 新值</th>
              <th>选择保留</th>
            </tr>
          </thead>
          <tbody id="gh-conflict-tbody" data-testid="gh-conflict-tbody"></tbody>
        </table>
      </div>
      <div class="flex items-center justify-end gap-2 pt-2 border-t border-[var(--border,#e2e8f0)]">
        <button type="button" id="btn-cancel-conflict" class="pill-btn">取消</button>
        <button type="button" data-testid="btn-apply-gh-merge" id="btn-apply-gh-merge" class="pill-btn btn-primary">✓ 确认应用合并并重算团队现金流</button>
      </div>
    </div>
  </div>

  <!-- Status Toast -->
  <div data-testid="app-toast" id="app-toast" role="status" aria-live="polite" class="hidden"></div>
</div>"""


def _build_app_js() -> str:
    """Shared pure-JS application runtime (3-lens engine, SVG tree, Radar, Outline, XLSX/CSV parser, GAS/Artifact adapter)."""
    return r"""<script>
(function () {
  'use strict';

  /* =========================================================================
   * 1. Constants, Exact Integer-Cent Math & UTC Calendar Utilities
   * ========================================================================= */
  const SVG_NS = 'http://www.w3.org/2000/svg';
  const UNASSIGNED_ROOT = '(无上级)';
  const CYCLE_ROOT = '(环路异常)';
  const CASH_COW_CENTS = 5000000; // 50,000.00
  const CASH_COW_BIG = 5000000n;
  const SHELL_MIN_TEAM_SIZE = 5;
  const CORE_SUBTEAM_MIN_SIZE = 3;
  const LOGIN_ACTIVE_WINDOW = 30;
  const MAX_SAFE_MONEY = 90071992547409.91;
  const EXCEL_ERROR_TOKEN_RE = /^#(?:REF!|NAME\?|VALUE!|DIV\/0!|NUM!|N\/A|NULL!|ERROR!|GETTING_DATA)$/i;
  const ILLEGAL_CTRL_RE = /[\x00-\x08\x0B\x0C\x0E-\x1F\x7F\uFFFE\uFFFF]/g;
  const LOCAL_STORAGE_KEY = 'member_hierarchy_tree_state_v1';
  const THEME_STORAGE_KEY = 'member_hierarchy_theme_v1';

  const FULL_GEO = { cardW: 352, cardH: 176, colGap: 72, colStep: 424, rowGap: 16, rootGap: 36, dividerH: 34 };
  const COMPACT_GEO = { cardW: 260, cardH: 84, colGap: 64, colStep: 324, rowGap: 12, rootGap: 28, dividerH: 28 };
  const MINDMAP_GEO = { cardW: 540, cardH: 34, teamCardH: 62, rootH: 64, colGap: 40, colStep: 580, rowGap: 10, rootGap: 28, dividerH: 30 };

  // M8: Rainbow Branch 10-color harmonious palette (colors connectors, left bar, L0 root border, overview LOD & minimap; card bg stays pure white/dark!)
  const RAINBOW_PALETTE = [
    '#10b981', // Emerald
    '#2563eb', // Royal Blue
    '#8b5cf6', // Violet
    '#f59e0b', // Amber
    '#ec4899', // Rose
    '#06b6d4', // Cyan
    '#6366f1', // Indigo
    '#ef4444', // Coral Red
    '#84cc16', // Lime
    '#ea580c'  // Deep Orange
  ];
  const AGENCY_RAINBOW_CACHE = new Map();
  function getAgencyRainbowColor(topAgency) {
    const key = String(topAgency || '').trim();
    if (!key || key === UNASSIGNED_ROOT || key === CYCLE_ROOT) return '#d97706';
    if (state && state.metrics && state.metrics.byRoot && state.metrics.byRoot[key] && state.metrics.byRoot[key].isAnomalyRoot) {
      return '#d97706';
    }
    if (state && state.metrics && Array.isArray(state.metrics.standardRoots)) {
      const idx = state.metrics.standardRoots.findIndex((r) => r.rootName === key);
      if (idx >= 0) return RAINBOW_PALETTE[idx % RAINBOW_PALETTE.length];
    }
    if (!AGENCY_RAINBOW_CACHE.has(key)) {
      let h = 0;
      for (let i = 0; i < key.length; i++) h = ((h * 31) + key.charCodeAt(i)) >>> 0;
      AGENCY_RAINBOW_CACHE.set(key, RAINBOW_PALETTE[h % RAINBOW_PALETTE.length]);
    }
    return AGENCY_RAINBOW_CACHE.get(key);
  }

  // M9 & M12: 8-Color Custom Tag Palette & Structured Note Codec (Zero-Schema-Break!)
  const TAG_COLORS = [
    { key: 'red',     hex: '#dc2626', fg: '#dc2626', border: 'rgba(220,38,38,0.45)',  bg: 'rgba(220,38,38,0.12)',   name: '红' },
    { key: 'orange',  hex: '#ea580c', fg: '#ea580c', border: 'rgba(234,88,12,0.45)',  bg: 'rgba(234,88,12,0.13)',   name: '橙' },
    { key: 'amber',   hex: '#ca8a04', fg: '#b45309', border: 'rgba(202,138,4,0.48)',  bg: 'rgba(202,138,4,0.14)',   name: '金' },
    { key: 'emerald', hex: '#059669', fg: '#059669', border: 'rgba(5,150,105,0.45)',  bg: 'rgba(5,150,105,0.13)',   name: '绿' },
    { key: 'teal',    hex: '#0d9488', fg: '#0d9488', border: 'rgba(13,148,136,0.45)', bg: 'rgba(13,148,136,0.13)',  name: '青' },
    { key: 'blue',    hex: '#2563eb', fg: '#2563eb', border: 'rgba(37,99,235,0.45)',  bg: 'rgba(37,99,235,0.13)',   name: '蓝' },
    { key: 'purple',  hex: '#7c3aed', fg: '#7c3aed', border: 'rgba(124,58,237,0.45)', bg: 'rgba(124,58,237,0.13)',  name: '紫' },
    { key: 'pink',    hex: '#db2777', fg: '#db2777', border: 'rgba(219,39,119,0.45)', bg: 'rgba(219,39,119,0.13)',  name: '粉' }
  ];
  const TAG_COLOR_MAP = new Map(TAG_COLORS.map((c) => [c.key, c]));
  const PRESET_TAGS = [
    { color: 'red',     label: '🔥重点盯盘' },
    { color: 'amber',   label: '⭐核心团队长' },
    { color: 'orange',  label: '⚠️待跟进' },
    { color: 'emerald', label: '✅已核对' }
  ];
  const CN_MAINLAND_PROVINCES = new Set([
    '北京', '上海', '天津', '重庆', '河北', '山西', '辽宁', '吉林', '黑龙江',
    '江苏', '浙江', '安徽', '福建', '江西', '山东', '河南', '湖北', '湖南',
    '广东', '海南', '四川', '贵州', '云南', '陕西', '甘肃', '青海', '内蒙古',
    '广西', '西藏', '宁夏', '新疆', '中国'
  ]);
  const TAG_TOKEN_RE = /\[#(?:([a-zA-Z0-9_-]+):)?([^\[\]]+?)\]/g;

  function getTagColorSpec(colorKey) {
    return TAG_COLOR_MAP.get(String(colorKey || 'blue').toLowerCase()) || TAG_COLOR_MAP.get('blue');
  }

  function parseNoteTags(noteStr) {
    const raw = String(noteStr || '');
    const tags = [];
    const seen = new Set();
    const clean = raw.replace(TAG_TOKEN_RE, (_m, col, lbl) => {
      const cleanLbl = String(lbl || '').trim();
      if (cleanLbl && !seen.has(cleanLbl)) {
        seen.add(cleanLbl);
        const defaultCol = cleanLbl.startsWith('📌') ? 'blue' : (cleanLbl.startsWith('📍') ? 'teal' : 'blue');
        const cKey = String(col || defaultCol).trim().toLowerCase();
        tags.push({ color: TAG_COLOR_MAP.has(cKey) ? cKey : defaultCol, label: cleanLbl });
      }
      return '';
    }).replace(/\s{2,}/g, ' ').trim();
    return { tags, cleanNote: clean };
  }

  function composeNoteWithTags(cleanNote, tags) {
    const parts = [];
    const seen = new Set();
    for (const t of (tags || [])) {
      const lbl = String(t && t.label || '').replace(/[\[\]]/g, '').trim();
      if (!lbl || seen.has(lbl)) continue;
      seen.add(lbl);
      const col = TAG_COLOR_MAP.has(t.color) ? t.color : (lbl.startsWith('📌') ? 'blue' : (lbl.startsWith('📍') ? 'teal' : 'blue'));
      parts.push('[#' + col + ':' + lbl + ']');
    }
    const cn = String(cleanNote || '').trim();
    if (cn) parts.push(cn);
    return parts.join(' ').trim();
  }

  function getNodeRegionInfo(noteStr) {
    const { tags } = parseNoteTags(noteStr);
    for (const t of tags) {
      if (t.label.startsWith('📌')) {
        const reg = t.label.slice(2).trim() || t.label.replace(/^📌/, '').trim();
        const prov = reg ? reg.split('·')[0].trim() : '';
        return { region: reg, province: prov, locked: true, rawLabel: t.label, isOverseas: isOverseasOrHmtRegion(prov) };
      }
    }
    for (const t of tags) {
      if (t.label.startsWith('📍')) {
        const reg = t.label.replace(/^📍/, '').trim();
        const prov = reg ? reg.split('·')[0].trim() : '';
        return { region: reg, province: prov, locked: false, rawLabel: t.label, isOverseas: isOverseasOrHmtRegion(prov) };
      }
    }
    return { region: '', province: '', locked: false, rawLabel: '', isOverseas: false };
  }

  function isOverseasOrHmtRegion(prov) {
    const p = String(prov || '').trim();
    if (!p) return false;
    if (p.includes('香港') || p.includes('澳门') || p.includes('台湾')) return true;
    return !CN_MAINLAND_PROVINCES.has(p);
  }

  function getNonRegionTags(noteStr) {
    return parseNoteTags(noteStr).tags.filter((t) => !t.label.startsWith('📍') && !t.label.startsWith('📌'));
  }

  function buildNoteWithRegionAndTags(cleanNote, regionStr, locked, customTags) {
    const tags = [];
    const cleanReg = String(regionStr || '').replace(/^[📍📌\s]+/, '').replace(/[\[\]]/g, '').trim();
    if (cleanReg) {
      tags.push({ color: locked ? 'blue' : 'teal', label: (locked ? '📌' : '📍') + cleanReg });
    }
    for (const ct of (customTags || [])) {
      const lbl = String(ct && ct.label || '').replace(/[\[\]]/g, '').trim();
      if (!lbl || lbl.startsWith('📍') || lbl.startsWith('📌')) continue;
      tags.push({ color: ct.color || 'blue', label: lbl });
    }
    return composeNoteWithTags(cleanNote, tags);
  }

  function mergeNoteWithIpRegionJs(existingNote, incomingNote, geoLabel, opts) {
    const ex = parseNoteTags(existingNote);
    const inc = parseNoteTags(incomingNote);
    const hasLocked = ex.tags.some((t) => t.label.startsWith('📌'));
    const hasAutoRegion = ex.tags.some((t) => t.label.startsWith('📍'));
    const protectExisting = !opts || opts.protectExistingRegion !== false;
    const mergedTags = [];
    const seen = new Set();
    for (const t of ex.tags) {
      if (!seen.has(t.label)) { seen.add(t.label); mergedTags.push(t); }
    }
    for (const t of inc.tags) {
      const isRegionTag = t.label.startsWith('📍') || t.label.startsWith('📌');
      if (isRegionTag && (hasLocked || (protectExisting && hasAutoRegion))) continue;
      if (!seen.has(t.label)) { seen.add(t.label); mergedTags.push(t); }
    }
    const finalClean = ex.cleanNote ? ex.cleanNote : inc.cleanNote;
    if (geoLabel && !hasLocked && !(protectExisting && hasAutoRegion)) {
      const filtered = mergedTags.filter((t) => !t.label.startsWith('📍'));
      return composeNoteWithTags(finalClean, [{ color: 'teal', label: '📍' + geoLabel }, ...filtered]);
    }
    return composeNoteWithTags(finalClean, mergedTags);
  }

  function toCents(val, enforceBounds) {
    const n = Number(val);
    if (!Number.isFinite(n) || n === 0) return 0;
    if (enforceBounds !== false && Math.abs(n) > MAX_SAFE_MONEY) return 0;
    const sign = n < 0 ? -1 : 1;
    const scaled = Math.abs(n) * 100;
    const c = sign * Math.round(scaled < 1e14 ? Number(scaled.toPrecision(15)) : scaled);
    return c === 0 ? 0 : c;
  }

  function fromCents(c) {
    if (!Number.isFinite(c) || c === 0) return 0;
    const r = c / 100;
    return r === 0 ? 0 : r;
  }

  function round2(v) {
    return fromCents(toCents(v));
  }

  function round2Unbounded(v) {
    const n = Number(v);
    if (!Number.isFinite(n) || n === 0) return 0;
    if (Math.abs(n) <= MAX_SAFE_MONEY) return fromCents(toCents(n));
    return n;
  }

  function formatBigCentsFixed2(bc) {
    if (bc === 0n) return '0.00';
    const neg = bc < 0n;
    const abs = neg ? -bc : bc;
    const whole = abs / 100n;
    const frac = abs % 100n;
    return (neg ? '-' : '') + whole.toString() + '.' + (frac < 10n ? '0' : '') + frac.toString();
  }

  function formatBigCentsGrouped(bc, signed) {
    if (bc === 0n) return '0.00';
    const neg = bc < 0n;
    const abs = neg ? -bc : bc;
    const whole = abs / 100n;
    const frac = abs % 100n;
    const wholeGrouped = whole.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ',');
    const prefix = neg ? '-' : (signed ? '+' : '');
    return prefix + wholeGrouped + '.' + (frac < 10n ? '0' : '') + frac.toString();
  }

  function cmpBig(a, b) {
    return a < b ? -1 : a > b ? 1 : 0;
  }

  function attachBigMetrics(obj, map) {
    const props = {};
    for (const [k, v] of Object.entries(map)) {
      props[k] = { value: v, enumerable: false, writable: true, configurable: true };
    }
    Object.defineProperties(obj, props);
    return obj;
  }

  function bigCentsToNumber(bc) {
    if (bc === 0n) return 0;
    const n = Number(formatBigCentsFixed2(bc));
    return n === 0 ? 0 : n;
  }

  function calcCashflow(dep, awd) {
    return bigCentsToNumber(BigInt(toCents(dep)) - BigInt(toCents(awd)));
  }

  function fmtFixed2(v) {
    if (typeof v === 'bigint') return formatBigCentsFixed2(v);
    const n = round2Unbounded(v);
    if (n === 0) return '0.00';
    const sign = n < 0 ? '-' : '';
    return sign + Math.abs(n).toLocaleString('en-US', { useGrouping: false, minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }

  function escHtml(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  function pad2(n) {
    return n < 10 ? '0' + n : String(n);
  }

  function parseDateUtcMs(str) {
    if (!str) return null;
    const s = String(str).trim();
    const m = /^(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})(?:$|[ T])/.exec(s);
    if (!m) return null;
    const y = Number(m[1]);
    const mo = Number(m[2]);
    const d = Number(m[3]);
    if (mo < 1 || mo > 12 || d < 1 || d > 31) return null;
    const ms = Date.UTC(y, mo - 1, d);
    const dt = new Date(ms);
    if (dt.getUTCFullYear() !== y || dt.getUTCMonth() !== mo - 1 || dt.getUTCDate() !== d) return null;
    return ms;
  }

  function formatUtcDate(ms) {
    if (ms === null || !Number.isFinite(ms)) return '';
    const dt = new Date(ms);
    return dt.getUTCFullYear() + '-' + pad2(dt.getUTCMonth() + 1) + '-' + pad2(dt.getUTCDate());
  }

  function diffUtcDays(refMs, targetMs) {
    return Math.round((refMs - targetMs) / 86400000);
  }

  function nowDateTimeStr() {
    const d = new Date();
    return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()) + ' ' +
      pad2(d.getHours()) + ':' + pad2(d.getMinutes()) + ':' + pad2(d.getSeconds());
  }

  function fmtMoney(v) {
    if (typeof v === 'bigint') return formatBigCentsGrouped(v, false);
    const n = round2Unbounded(v);
    const sign = n < 0 ? '-' : '';
    const absStr = Math.abs(n).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    return sign + absStr;
  }

  function fmtSignedMoney(v) {
    if (typeof v === 'bigint') return formatBigCentsGrouped(v, true);
    const n = round2Unbounded(v);
    if (n === 0) return '0.00';
    return (n > 0 ? '+' : '-') + Math.abs(n).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }

  function fmtWan(v) {
    const n = round2Unbounded(v);
    const abs = Math.abs(n);
    const sign = n < 0 ? '-' : '';
    if (abs >= 99995000) {
      return sign + (abs / 100000000).toLocaleString('en-US', { minimumFractionDigits: 1, maximumFractionDigits: 1 }) + '亿';
    }
    if (abs >= 10000) {
      return sign + (abs / 10000).toLocaleString('en-US', { minimumFractionDigits: 1, maximumFractionDigits: 1 }) + '万';
    }
    return fmtMoney(n);
  }

  function fmtCardMoney(v) {
    const n = round2Unbounded(v);
    if (Math.abs(n) >= 1000000 || n <= -100000) return fmtWan(n);
    return fmtMoney(n);
  }

  function fmtCardSigned(v) {
    const n = round2Unbounded(v);
    if (Math.abs(n) >= 1000000) {
      return (n > 0 ? '+' : n < 0 ? '-' : '') + fmtWan(Math.abs(n));
    }
    return fmtSignedMoney(n);
  }

  function fmtCompactCount(n) {
    const v = Number(n) || 0;
    if (v >= 100000000) return (v / 100000000).toFixed(1).replace(/\.0$/, '') + '亿';
    if (v >= 10000) return (v / 10000).toFixed(1).replace(/\.0$/, '') + '万';
    return String(v);
  }

  function formatExpandPillText(expanded, directCount, teamSize) {
    return (expanded ? '− ' : '+') + fmtCompactCount(directCount) + '/' + fmtCompactCount(teamSize);
  }

  function fmtRootMoney(v) {
    const n = round2Unbounded(v);
    if (Math.abs(n) >= 99995000) return fmtWan(n);
    return fmtMoney(n);
  }

  function fmtRootSigned(v) {
    const n = round2Unbounded(v);
    if (Math.abs(n) >= 99995000) {
      return (n > 0 ? '+' : n < 0 ? '-' : '') + fmtWan(Math.abs(n));
    }
    return fmtSignedMoney(n);
  }

  const GRAPHEME_SEGMENTER = (typeof Intl !== 'undefined' && typeof Intl.Segmenter === 'function')
    ? new Intl.Segmenter(undefined, { granularity: 'grapheme' })
    : null;

  const ELLIPSIS_CHAR = '\u2026';
  const DEFAULT_SAFETY_PX = 1.0;
  const MAX_MEASURE_CACHE = 4000;
  const HAS_BIDI_CTRL_RE = /[\u202A-\u202E\u2066-\u2069]/;
  const TRAIL_ZWJ_RE = /(?:\u200D[\uFE00-\uFE0F]*)+$/;
  const ZERO_WIDTH_GRAPHEME_RE = /^[\p{Cf}\uFE00-\uFE0F\u0000-\u001F\u007F]+$/u;
  const EMOJI_GRAPHEME_RE = /\p{Extended_Pictographic}|\p{Emoji_Presentation}|\p{Regional_Indicator}|\uFE0F|\u20E3/u;
  const HANGUL_JAMO_RE = /^[\u1100-\u11FF\uA960-\uA97F\uD7B0-\uD7FF]+$/;
  const SIMPLE_ASCII_HAN_RE = /^[\x20-\x7E\u4E00-\u9FFF\u3001\u3002\uFF08\uFF09\uFF1A·—−]+$/;
  // Fallback grapheme cluster splitter (used ONLY if Intl.Segmenter is unavailable)
  const FALLBACK_GRAPHEME_RE = /\r\n|\p{Regional_Indicator}{2}|(?:[^\r\n](?:[\uFE00-\uFE0F\u20E3\p{Emoji_Modifier}\p{Mn}\p{Me}\u{E0020}-\u{E007F}])*(?:\u200D[^\r\n](?:[\uFE00-\uFE0F\u20E3\p{Emoji_Modifier}\p{Mn}\p{Me}\u{E0020}-\u{E007F}])*)*\u200D*)/gu;

  const WIDE_NON_ASCII_SET = new Set([
    'Щ', 'Ш', 'Ж', 'Ю', 'Ы', 'Ф', 'Д', 'Ъ', 'щ', 'ш', 'ж', 'ю', 'ы', 'ф', 'ъ',
    'Ӝ', 'ӝ', 'Җ', 'җ',
    'Æ', 'Œ', 'Ω', 'Ψ', 'Φ', 'Ŵ', 'Ẁ', 'Ẃ', 'Ẅ', 'Ḿ', 'Ṁ', 'Ṃ',
    'ﬃ', 'ﬄ', 'ﬀ', 'ﬁ', 'ﬂ', 'ﬅ', 'ﬆ',
    'Ǳ', 'ǲ', 'ǳ', 'Ǆ', 'ǅ', 'ǆ', 'Ǉ', 'ǈ', 'ǉ', 'Ǌ', 'ǋ', 'ǌ'
  ]);

  function toWellFormedString(val) {
    if (val === null || val === undefined) return '';
    const s = String(val);
    if (typeof s.toWellFormed === 'function') return s.toWellFormed();
    return s.replace(/[\uD800-\uDBFF](?![\uDC00-\uDFFF])|(?<![\uD800-\uDBFF])[\uDC00-\uDFFF]/g, '\uFFFD');
  }

  function segmentGraphemes(wellFormedStr) {
    if (!wellFormedStr) return [];
    if (GRAPHEME_SEGMENTER) {
      const out = [];
      for (const part of GRAPHEME_SEGMENTER.segment(wellFormedStr)) {
        out.push(part.segment);
      }
      return out;
    }
    return wellFormedStr.match(FALLBACK_GRAPHEME_RE) || [];
  }

  function closeUnbalancedBidi(str) {
    if (!HAS_BIDI_CTRL_RE.test(str)) return '';
    const stack = [];
    for (let i = 0; i < str.length; i++) {
      const cp = str.charCodeAt(i);
      if (cp >= 0x202A && cp <= 0x202E && cp !== 0x202C) {
        stack.push('\u202C');
      } else if (cp === 0x202C) {
        if (stack.length > 0 && stack[stack.length - 1] === '\u202C') stack.pop();
      } else if (cp >= 0x2066 && cp <= 0x2068) {
        stack.push('\u2069');
      } else if (cp === 0x2069) {
        for (let j = stack.length - 1; j >= 0; j--) {
          if (stack[j] === '\u2069') { stack.length = j; break; }
        }
      }
    }
    return stack.reverse().join('');
  }

  function isolateBidi(val) {
    const wf = toWellFormedString(val);
    if (!wf || !HAS_BIDI_CTRL_RE.test(wf)) return wf;
    return wf + closeUnbalancedBidi(wf);
  }

  function buildTruncatedCandidate(prefix, graphemes, k) {
    const raw = graphemes.slice(0, k).join('');
    const cleaned = raw.replace(TRAIL_ZWJ_RE, '');
    const bidiClose = closeUnbalancedBidi(prefix + cleaned);
    return prefix + cleaned + bidiClose + ELLIPSIS_CHAR;
  }

  function singleBaseCharUnit(ch) {
    if (ch === '⸻') return 2.70;
    if (ch === '⸺') return 2.10;
    if (ch === '·') return 0.34;
    if (ch === '−') return 0.87;
    if (WIDE_NON_ASCII_SET.has(ch)) return 1.36;
    const cp = ch.codePointAt(0);
    if (cp === 0xFDFD) return 14.0;
    if (cp === 0xFDFA || cp === 0xFDFB) return 5.0;
    if (cp >= 0xFB00 && cp <= 0xFB06) return 1.36;
    if (cp > 0x7F) return 1.03;
    if (ch === '@' || ch === 'W' || ch === 'm' || ch === '%') return 1.02;
    if (ch === 'M' || ch === 'w' || ch === '#' || ch === '+' || ch === '=' || ch === '~' || ch === '^' || ch === '<' || ch === '>') return 0.90;
    if (ch === 'O' || ch === 'Q' || ch === 'G' || ch === 'D' || ch === '&') return 0.83;
    if (ch === 'H' || ch === 'N' || ch === 'A' || ch === 'U') return 0.77;
    if (ch === 'V' || ch === 'C' || ch === 'R' || ch === 'K' || ch === 'B' || ch === 'X' || ch === 'Z' || ch === 'Y' || ch === 'P' || ch === 'S' || ch === 'E' || ch === 'T' || ch === 'F') return 0.74;
    if (cp >= 48 && cp <= 57) return 0.64;
    if (ch === '$' || ch === '{' || ch === '}' || ch === 'b' || ch === 'd' || ch === 'g' || ch === 'p' || ch === 'q' || ch === 'h' || ch === 'n' || ch === 'u' || ch === 'e' || ch === 'a' || ch === 'o' || ch === 'v' || ch === 'x' || ch === 'y' || ch === 'k') return 0.66;
    if (ch === 'L' || ch === 'c' || ch === '_' || ch === '?' || ch === 'z' || ch === 's' || ch === '*' || ch === '`' || ch === '"') return 0.58;
    if (ch === 'r' || ch === 't') return 0.46;
    if (ch === '!' || ch === '(' || ch === ')' || ch === '[' || ch === ']' || ch === 'f' || ch === '/' || ch === '\\' || ch === '-') return 0.44;
    if (ch === 'J' || ch === ':' || ch === ';') return 0.38;
    return 0.35;
  }

  function graphemeDisplayUnit(seg) {
    if (!seg) return 0;
    if (ZERO_WIDTH_GRAPHEME_RE.test(seg)) return 0;
    if (EMOJI_GRAPHEME_RE.test(seg)) return 1.36;
    const base = seg.replace(/[\p{Mn}\p{Me}\p{Cf}]+/gu, '');
    if (!base) return 0.50;
    if (HANGUL_JAMO_RE.test(base)) return 1.03;
    const cps = Array.from(base);
    if (cps.length === 1) return singleBaseCharUnit(cps[0]);
    let total = 0;
    for (const ch of cps) total += singleBaseCharUnit(ch);
    return total;
  }

  function displayUnits(str) {
    const wf = toWellFormedString(str);
    let u = 0;
    for (const g of segmentGraphemes(wf)) {
      u += graphemeDisplayUnit(g);
    }
    return u;
  }

  function truncateCore(bodyVal, budget, measureFn, prefixVal) {
    const pfx = toWellFormedString(prefixVal);
    const body = toWellFormedString(bodyVal);
    const fullRaw = pfx + body;
    const full = HAS_BIDI_CTRL_RE.test(fullRaw) ? (fullRaw + closeUnbalancedBidi(fullRaw)) : fullRaw;
    if (budget === Infinity) return full;
    if (!Number.isFinite(budget) || budget <= 0) return '';
    if (!full) return '';

    // Fast path: 1 measurement, skips Intl.Segmenter completely when untruncated
    if (measureFn(full) <= budget) return full;

    // Empty body whose prefix alone overflows
    if (!body) return truncateCore(pfx, budget, measureFn, '');

    // If fixed prefix + '…' overflows degenerate budget, degrade to whole-string truncation
    if (pfx && measureFn(pfx + ELLIPSIS_CHAR) > budget) {
      return truncateCore(pfx + body, budget, measureFn, '');
    }

    // If even standalone '…' exceeds budget, return '' rather than spilling
    if (!pfx && measureFn(ELLIPSIS_CHAR) > budget) return '';

    const graphemes = segmentGraphemes(body);
    let lo = 0;
    let hi = Math.max(0, graphemes.length - 1);
    let best = 0;

    while (lo <= hi) {
      const mid = (lo + hi) >> 1;
      const cand = buildTruncatedCandidate(pfx, graphemes, mid);
      if (measureFn(cand) <= budget) {
        best = mid;
        lo = mid + 1;
      } else {
        hi = mid - 1;
      }
    }

    let res = buildTruncatedCandidate(pfx, graphemes, best);
    while (best > 0 && measureFn(res) > budget) {
      best--;
      res = buildTruncatedCandidate(pfx, graphemes, best);
    }
    if (measureFn(res) > budget) return '';
    return res;
  }

  // Hybrid Pooled Canvas Fast-Path + 4 Isolated Offscreen <svg> getBBox() Exact Oracle
  const offscreenSvgPool = new Map();
  const canvasPool = new Map();
  const svgWidthCache = new Map();
  const truncResultCache = new Map();
  let cachedMeasureFontFamily = '';

  function resolveTreeFontFamily() {
    if (typeof window === 'undefined' || typeof document === 'undefined' || typeof window.getComputedStyle !== 'function') {
      return '';
    }
    const refEl = document.getElementById('tree-svg') || document.body;
    if (!refEl) return '';
    try {
      return window.getComputedStyle(refEl).fontFamily || '';
    } catch (_) {
      return '';
    }
  }

  function invalidateMeasureCaches() {
    svgWidthCache.clear();
    truncResultCache.clear();
  }

  function syncMeasureFontFamily(forceCheck) {
    if (!forceCheck && cachedMeasureFontFamily) return;
    const ff = resolveTreeFontFamily();
    if (!ff) return;
    if (ff !== cachedMeasureFontFamily) {
      cachedMeasureFontFamily = ff;
      invalidateMeasureCaches();
      canvasPool.forEach((entry) => {
        entry.ctx.font = entry.fontWeight + ' ' + entry.fontSize + 'px ' + ff;
      });
      offscreenSvgPool.forEach((entry) => {
        entry.svg.style.fontFamily = ff;
      });
    }
  }

  if (typeof document !== 'undefined' && document.fonts && typeof document.fonts.addEventListener === 'function') {
    document.fonts.addEventListener('loadingdone', () => {
      invalidateMeasureCaches();
    });
  }

  function getOffscreenSvgText(fk) {
    if (typeof document === 'undefined' || !document.body || typeof document.createElementNS !== 'function') {
      return null;
    }
    if (offscreenSvgPool.has(fk)) {
      const existing = offscreenSvgPool.get(fk);
      if (existing.svg.isConnected) return existing.text;
      offscreenSvgPool.delete(fk);
    }
    const parts = fk.split('_');
    const fontSize = Number(parts[0]) || 12;
    const fontWeight = Number(parts[1]) || 400;
    const svg = document.createElementNS(SVG_NS, 'svg');
    svg.setAttribute('class', 'text-measure-svg');
    svg.setAttribute('aria-hidden', 'true');
    svg.setAttribute('focusable', 'false');
    svg.setAttribute('width', '0');
    svg.setAttribute('height', '0');
    svg.style.cssText = 'position:fixed;left:-9999px;top:-9999px;width:0;height:0;overflow:hidden;visibility:hidden;opacity:0;pointer-events:none;';
    if (cachedMeasureFontFamily) {
      svg.style.fontFamily = cachedMeasureFontFamily;
    }
    const text = document.createElementNS(SVG_NS, 'text');
    text.setAttribute('x', '0');
    text.setAttribute('y', '0');
    text.setAttribute('font-size', String(fontSize));
    text.setAttribute('font-weight', String(fontWeight));
    svg.appendChild(text);
    document.body.appendChild(svg);
    offscreenSvgPool.set(fk, { svg: svg, text: text });
    return text;
  }

  function measureOffscreenSvg(fk, wellFormedStr) {
    if (!wellFormedStr || ZERO_WIDTH_GRAPHEME_RE.test(wellFormedStr)) return 0;
    const key = fk + '\0' + wellFormedStr;
    if (svgWidthCache.has(key)) return svgWidthCache.get(key);
    const el = getOffscreenSvgText(fk);
    if (!el) return null;
    let w = null;
    try {
      el.textContent = wellFormedStr;
      const b = el.getBBox();
      if (b && Number.isFinite(b.width) && Number.isFinite(b.x)) {
        const reach = Math.max(b.width, b.x + b.width);
        if (reach > 0) {
          w = reach;
        } else if (wellFormedStr.trim() === '') {
          w = 0;
        } else {
          w = null;
        }
      }
    } catch (_) {
      w = null;
    } finally {
      try { el.textContent = ''; } catch (_) {}
    }
    if (w !== null) {
      if (svgWidthCache.size >= MAX_MEASURE_CACHE) svgWidthCache.clear();
      svgWidthCache.set(key, w);
    }
    return w;
  }

  function getCanvasCtx(fk) {
    if (typeof document === 'undefined' || typeof document.createElement !== 'function') {
      return null;
    }
    if (canvasPool.has(fk)) return canvasPool.get(fk).ctx;
    try {
      const cvs = document.createElement('canvas');
      const ctx = cvs && typeof cvs.getContext === 'function' ? cvs.getContext('2d') : null;
      if (!ctx) return null;
      const parts = fk.split('_');
      const fontSize = Number(parts[0]) || 12;
      const fontWeight = Number(parts[1]) || 400;
      const ff = cachedMeasureFontFamily || resolveTreeFontFamily() || 'sans-serif';
      ctx.font = fontWeight + ' ' + fontSize + 'px ' + ff;
      canvasPool.set(fk, { ctx: ctx, fontSize: fontSize, fontWeight: fontWeight });
      return ctx;
    } catch (_) {
      return null;
    }
  }

  function measureCanvasInk(fk, wellFormedStr) {
    if (!wellFormedStr || ZERO_WIDTH_GRAPHEME_RE.test(wellFormedStr)) return 0;
    const ctx = getCanvasCtx(fk);
    if (!ctx) return null;
    try {
      const m = ctx.measureText(wellFormedStr);
      if (!m || !Number.isFinite(m.width)) return null;
      const right = Number.isFinite(m.actualBoundingBoxRight) ? m.actualBoundingBoxRight : 0;
      const left = Number.isFinite(m.actualBoundingBoxLeft) ? m.actualBoundingBoxLeft : 0;
      return Math.max(m.width, right + Math.max(0, left));
    } catch (_) {
      return null;
    }
  }

  const mmTextWidthCache = new Map();
  function measureSvgTextPx(text, fontSize, fontWeight) {
    const s = String(text || '');
    if (!s) return 0;
    const fs = Number(fontSize) || 12;
    const fw = Number(fontWeight) || 400;
    const fk = fs + '_' + fw;
    const ck = fk + '\0' + s;
    const cached = mmTextWidthCache.get(ck);
    if (cached !== undefined) return cached;
    syncMeasureFontFamily(false);
    let px = measureCanvasInk(fk, s);
    if (px === null || !Number.isFinite(px) || px <= 0) {
      px = displayUnits(s) * fs * 0.64;
    }
    if (mmTextWidthCache.size >= MAX_MEASURE_CACHE) mmTextWidthCache.clear();
    mmTextWidthCache.set(ck, px);
    return px;
  }

  function cacheTruncResult(cacheKey, res) {
    if (truncResultCache.size >= MAX_MEASURE_CACHE) truncResultCache.clear();
    truncResultCache.set(cacheKey, res);
    return res;
  }

  function truncateSvgText(bodyVal, spec) {
    const opts = spec || {};
    const pfx = toWellFormedString(opts.prefix);
    const body = toWellFormedString(bodyVal);
    const maxPx = opts.maxPx;
    const fallbackUnits = Number.isFinite(opts.fallbackUnits) ? opts.fallbackUnits : 10;

    const fullRaw = pfx + body;
    const full = HAS_BIDI_CTRL_RE.test(fullRaw) ? (fullRaw + closeUnbalancedBidi(fullRaw)) : fullRaw;

    if (maxPx === Infinity) return full;
    if (!Number.isFinite(maxPx)) return truncateCore(body, fallbackUnits, displayUnits, pfx);
    if (maxPx <= 0) return '';

    const safetyPx = Number.isFinite(opts.safetyPx) ? opts.safetyPx : DEFAULT_SAFETY_PX;
    const limit = Math.max(0, maxPx - safetyPx);
    if (limit <= 0) return '';
    if (!full) return '';

    const fontSize = Number(opts.fontSize) || 12;
    const fontWeight = Number(opts.fontWeight) || 400;
    const fk = fontSize + '_' + fontWeight;

    syncMeasureFontFamily(false);

    const cacheKey = fk + '\0' + limit + '\0' + pfx + '\0' + body;
    if (truncResultCache.has(cacheKey)) return truncResultCache.get(cacheKey);

    // Probe offscreen SVG oracle availability (O(1) cached after first call per fontKey)
    const ellPx = measureOffscreenSvg(fk, ELLIPSIS_CHAR);
    if (ellPx === null || ellPx <= 0) {
      return truncateCore(body, fallbackUnits, displayUnits, pfx);
    }

    // Fast-accept via pooled Canvas 2D ink box for simple ASCII + CJK Han strings
    if (SIMPLE_ASCII_HAN_RE.test(full)) {
      const cInk = measureCanvasInk(fk, full);
      if (cInk !== null && cInk > 0 && cInk <= limit - 3.0) {
        return cacheTruncResult(cacheKey, full);
      }
    }

    // Exact Offscreen SVG getBBox() full check (skips Intl.Segmenter when text fits)
    const fullPx = measureOffscreenSvg(fk, full);
    if (fullPx === null) {
      return truncateCore(body, fallbackUnits, displayUnits, pfx);
    }
    if (fullPx <= limit) {
      return cacheTruncResult(cacheKey, full);
    }

    // Empty body whose prefix alone overflows -> degrade to prefix truncation
    if (!body) {
      const res = truncateSvgText(pfx, {
        maxPx: maxPx,
        fontSize: fontSize,
        fontWeight: fontWeight,
        fallbackUnits: fallbackUnits,
        prefix: '',
        safetyPx: safetyPx
      });
      return cacheTruncResult(cacheKey, res);
    }

    // If fixed prefix + '…' itself overflows tight budget -> degrade gracefully to whole-string truncation
    if (pfx) {
      const pfxEllPx = measureOffscreenSvg(fk, pfx + ELLIPSIS_CHAR);
      if (pfxEllPx !== null && pfxEllPx > limit) {
        const res = truncateSvgText(pfx + body, {
          maxPx: maxPx,
          fontSize: fontSize,
          fontWeight: fontWeight,
          fallbackUnits: fallbackUnits,
          prefix: '',
          safetyPx: safetyPx
        });
        return cacheTruncResult(cacheKey, res);
      }
    }

    // If even standalone '…' exceeds limit -> return '' rather than spilling
    if (!pfx && ellPx > limit) {
      return cacheTruncResult(cacheKey, '');
    }

    const graphemes = segmentGraphemes(body);
    if (graphemes.length === 0) {
      const zeroCand = buildTruncatedCandidate(pfx, graphemes, 0);
      const zPx = measureOffscreenSvg(fk, zeroCand);
      return cacheTruncResult(cacheKey, (zPx !== null && zPx <= limit) ? zeroCand : '');
    }

    // Phase A: Canvas-guided binary search initial guess (or direct Offscreen SVG if Canvas unavailable)
    const hasCanvas = measureCanvasInk(fk, ELLIPSIS_CHAR) !== null;
    let lo = 0;
    let hi = Math.max(0, graphemes.length - 1);
    let guess = 0;

    if (hasCanvas) {
      while (lo <= hi) {
        const mid = (lo + hi) >> 1;
        const cand = buildTruncatedCandidate(pfx, graphemes, mid);
        const w = measureCanvasInk(fk, cand);
        if (w !== null && w <= limit) {
          guess = mid;
          lo = mid + 1;
        } else {
          hi = mid - 1;
        }
      }
    } else {
      while (lo <= hi) {
        const mid = (lo + hi) >> 1;
        const cand = buildTruncatedCandidate(pfx, graphemes, mid);
        const w = measureOffscreenSvg(fk, cand);
        if (w !== null && w <= limit) {
          guess = mid;
          lo = mid + 1;
        } else {
          hi = mid - 1;
        }
      }
    }

    // Phase B: Exact Offscreen SVG getBBox() refinement (2-4 local steps, O(log N) binary search fallback)
    let k = guess;
    let cand = buildTruncatedCandidate(pfx, graphemes, k);
    let w = measureOffscreenSvg(fk, cand);
    if (w === null) return truncateCore(body, fallbackUnits, displayUnits, pfx);

    if (w > limit) {
      let steps = 0;
      while (k > 0 && w > limit && steps < 4) {
        k--;
        steps++;
        cand = buildTruncatedCandidate(pfx, graphemes, k);
        w = measureOffscreenSvg(fk, cand);
        if (w === null) return truncateCore(body, fallbackUnits, displayUnits, pfx);
      }
      if (w > limit && k > 0) {
        let sLo = 0, sHi = k - 1, sBest = 0;
        while (sLo <= sHi) {
          const sMid = (sLo + sHi) >> 1;
          const sCand = buildTruncatedCandidate(pfx, graphemes, sMid);
          const sW = measureOffscreenSvg(fk, sCand);
          if (sW === null) return truncateCore(body, fallbackUnits, displayUnits, pfx);
          if (sW <= limit) {
            sBest = sMid;
            sLo = sMid + 1;
          } else {
            sHi = sMid - 1;
          }
        }
        k = sBest;
        cand = buildTruncatedCandidate(pfx, graphemes, k);
        w = measureOffscreenSvg(fk, cand);
        if (w === null) return truncateCore(body, fallbackUnits, displayUnits, pfx);
        while (k > 0 && w > limit) {
          k--;
          cand = buildTruncatedCandidate(pfx, graphemes, k);
          w = measureOffscreenSvg(fk, cand);
          if (w === null) return truncateCore(body, fallbackUnits, displayUnits, pfx);
        }
      }
    } else {
      let steps = 0;
      while (k + 1 < graphemes.length && steps < 4) {
        const nextCand = buildTruncatedCandidate(pfx, graphemes, k + 1);
        const nextW = measureOffscreenSvg(fk, nextCand);
        if (nextW === null) return truncateCore(body, fallbackUnits, displayUnits, pfx);
        if (nextW <= limit) {
          k++;
          steps++;
          cand = nextCand;
          w = nextW;
        } else {
          break;
        }
      }
      if (steps === 4 && k + 1 < graphemes.length) {
        let sLo = k + 1, sHi = graphemes.length - 1, sBest = k;
        while (sLo <= sHi) {
          const sMid = (sLo + sHi) >> 1;
          const sCand = buildTruncatedCandidate(pfx, graphemes, sMid);
          const sW = measureOffscreenSvg(fk, sCand);
          if (sW === null) return truncateCore(body, fallbackUnits, displayUnits, pfx);
          if (sW <= limit) {
            sBest = sMid;
            sLo = sMid + 1;
          } else {
            sHi = sMid - 1;
          }
        }
        k = sBest;
        cand = buildTruncatedCandidate(pfx, graphemes, k);
        w = measureOffscreenSvg(fk, cand);
        if (w === null) return truncateCore(body, fallbackUnits, displayUnits, pfx);
        while (k > 0 && w > limit) {
          k--;
          cand = buildTruncatedCandidate(pfx, graphemes, k);
          w = measureOffscreenSvg(fk, cand);
          if (w === null) return truncateCore(body, fallbackUnits, displayUnits, pfx);
        }
      }
    }

    if (w > limit) {
      return cacheTruncResult(cacheKey, '');
    }
    return cacheTruncResult(cacheKey, cand);
  }

  function truncateDisplay(str, maxUnits, opts) {
    if (opts && Number.isFinite(opts.maxPx)) {
      if (typeof opts.measureFn === 'function') {
        const safetyPx = Number.isFinite(opts.safetyPx) ? opts.safetyPx : DEFAULT_SAFETY_PX;
        const limit = Math.max(0, opts.maxPx - safetyPx);
        const probe = opts.measureFn(ELLIPSIS_CHAR);
        if (Number.isFinite(probe) && probe > 0) {
          return truncateCore(str, limit, opts.measureFn, opts.prefix || '');
        }
        return truncateCore(str, maxUnits, displayUnits, opts.prefix || '');
      }
      return truncateSvgText(str, Object.assign({ fallbackUnits: maxUnits }, opts));
    }
    return truncateCore(str, maxUnits, displayUnits, (opts && opts.prefix) || '');
  }

  function cleanText(v) {
    return String(v == null ? '' : v).replace(ILLEGAL_CTRL_RE, '').replace(/\r\n?/g, '\n').trim();
  }

  function normalizePhoneValue(v) {
    if (v === null || v === undefined) return { ok: false, reason: '手机号不能为空' };
    if (typeof v === 'boolean' || typeof v === 'object') return { ok: false, reason: '手机号类型无效' };
    const rawStr = String(v);
    if (/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F\uFFFE\uFFFF]/.test(rawStr)) return { ok: false, reason: '手机号包含非法控制字符' };
    let s = rawStr.trim();
    if (!s) return { ok: false, reason: '手机号不能为空' };
    if (/[\r\n\t\x00-\x1f\x7f\uFFFE\uFFFF]/.test(s)) return { ok: false, reason: '手机号包含非法控制字符' };
    if (EXCEL_ERROR_TOKEN_RE.test(s)) return { ok: false, reason: '手机号为表格公式错误值 (' + s + ')' };
    if (/^[=+\-@']/.test(s)) return { ok: false, reason: '手机号不能以公式或符号字符开头' };
    if (/^[+-]?\d+(?:\.\d+)?e[+\-]?\d+$/i.test(s)) return { ok: false, scientific: true, reason: '科学计数法格式' };
    if (/^\d+\.0+$/.test(s)) s = s.replace(/\.0+$/, '');
    if (/^-\d/.test(s) || /^\d+\.\d+$/.test(s)) return { ok: false, reason: '手机号不能为负数或小数' };
    if (s === UNASSIGNED_ROOT || s === CYCLE_ROOT) return { ok: false, reason: '手机号不能使用系统保留根名称' };
    return { ok: true, value: s };
  }

  function normalizeParentValue(v) {
    if (v === null || v === undefined) return { ok: true, value: '' };
    if (typeof v === 'boolean' || typeof v === 'object') return { ok: false, reason: '所属上级类型无效' };
    const rawStr = String(v);
    if (/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F\uFFFE\uFFFF]/.test(rawStr)) return { ok: false, reason: '所属上级包含非法控制字符' };
    let s = rawStr.trim();
    if (!s || s === UNASSIGNED_ROOT) return { ok: true, value: '' };
    if (/[\r\n\t\x00-\x1f\x7f\uFFFE\uFFFF]/.test(s)) return { ok: false, reason: '所属上级不能包含换行或控制字符' };
    if (EXCEL_ERROR_TOKEN_RE.test(s)) return { ok: false, reason: '所属上级为表格公式错误值 (' + s + ')' };
    if (/^[+-]?\d+(?:\.\d+)?e[+\-]?\d+$/i.test(s)) return { ok: false, scientific: true, reason: '上级账号为科学计数法' };
    if (/^\d+\.0+$/.test(s)) s = s.replace(/\.0+$/, '');
    if (/^-\d/.test(s) || /^\d+\.\d+$/.test(s)) return { ok: false, reason: '所属上级不能为负数或小数' };
    if (s === CYCLE_ROOT) return { ok: false, reason: '所属上级不能使用系统保留根名称' };
    return { ok: true, value: s };
  }

  function parseMoneyInput(v) {
    if (v === null || v === undefined || v === '') return { ok: true, value: 0 };
    if (typeof v === 'boolean' || typeof v === 'object') return { ok: false, reason: '金额类型无效' };
    if (typeof v === 'number') {
      if (!Number.isFinite(v) || Math.abs(v) > MAX_SAFE_MONEY) {
        return { ok: false, reason: '金额超出安全范围: ' + String(v) };
      }
      return { ok: true, value: round2(v) };
    }
    const raw = String(v).trim();
    if (!raw) return { ok: true, value: 0 };
    let sign = '';
    let body = raw;
    const mSignCurr = /^([+-])\s*[¥￥]\s*(.+)$/.exec(raw);
    const mCurrSign = /^[¥￥]\s*([+-])(.+)$/.exec(raw);
    const mCurrOnly = /^[¥￥]\s*(.+)$/.exec(raw);
    const mSignOnly = /^([+-])(.+)$/.exec(raw);
    if (mSignCurr) {
      sign = mSignCurr[1];
      body = mSignCurr[2];
    } else if (mCurrSign) {
      sign = mCurrSign[1];
      body = mCurrSign[2];
    } else if (mCurrOnly) {
      body = mCurrOnly[1];
    } else if (mSignOnly) {
      sign = mSignOnly[1];
      body = mSignOnly[2];
    }
    let numBody = body;
    if (body.indexOf(',') !== -1) {
      if (!/^\d{1,3}(?:,\d{3})+(?:\.\d*)?$/.test(body)) {
        return { ok: false, reason: '金额格式无效: ' + String(v) };
      }
      numBody = body.replace(/,/g, '');
    } else if (!/^(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$/.test(body)) {
      return { ok: false, reason: '金额格式无效: ' + String(v) };
    }
    const s = sign + numBody;
    const n = Number(s);
    if (!Number.isFinite(n) || Math.abs(n) > MAX_SAFE_MONEY) {
      return { ok: false, reason: '金额超出安全范围: ' + String(v) };
    }
    return { ok: true, value: round2(n) };
  }

  function excelSerialToDateTime(serial, is1904) {
    const epoch = is1904 ? Date.UTC(1904, 0, 1) : Date.UTC(1899, 11, 30);
    const totalSec = Math.round(serial * 86400);
    const dt = new Date(epoch + totalSec * 1000);
    return dt.getUTCFullYear() + '-' + pad2(dt.getUTCMonth() + 1) + '-' + pad2(dt.getUTCDate()) +
      ' ' + pad2(dt.getUTCHours()) + ':' + pad2(dt.getUTCMinutes()) + ':' + pad2(dt.getUTCSeconds());
  }

  function parseDateTimeStrict(v, is1904) {
    if (v === null || v === undefined || v === '') return { ok: true, value: '' };
    if (typeof v === 'number') {
      if (Number.isFinite(v) && v >= 20000 && v <= 80000) {
        return { ok: true, value: excelSerialToDateTime(v, !!is1904) };
      }
      return { ok: false, reason: '无效日期时间: ' + String(v) };
    }
    if (typeof v === 'boolean' || typeof v === 'object') {
      return { ok: false, reason: '无效日期时间类型' };
    }
    const s = String(v).trim();
    if (!s) return { ok: true, value: '' };

    const m = /^(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})(?:[ T](\d{1,2}):(\d{1,2})(?::(\d{1,2}))?(?:\.\d+)?)?$/.exec(s);
    if (m) {
      const y = Number(m[1]), mo = Number(m[2]), d = Number(m[3]);
      const h = m[4] !== undefined ? Number(m[4]) : 0;
      const mi = m[5] !== undefined ? Number(m[5]) : 0;
      const sec = m[6] !== undefined ? Number(m[6]) : 0;
      const checkDt = new Date(Date.UTC(y, mo - 1, d));
      if (checkDt.getUTCFullYear() !== y || checkDt.getUTCMonth() !== mo - 1 || checkDt.getUTCDate() !== d) {
        return { ok: false, reason: '无效日期时间: ' + s };
      }
      if (h < 0 || h > 23 || mi < 0 || mi > 59 || sec < 0 || sec > 59) {
        return { ok: false, reason: '无效日期时间: ' + s };
      }
      return {
        ok: true,
        value: y + '-' + pad2(mo) + '-' + pad2(d) + ' ' + pad2(h) + ':' + pad2(mi) + ':' + pad2(sec)
      };
    }

    if (/^\d+(?:\.\d+)?$/.test(s)) {
      const serial = Number(s);
      if (Number.isFinite(serial) && serial >= 20000 && serial <= 80000) {
        return { ok: true, value: excelSerialToDateTime(serial, !!is1904) };
      }
      return { ok: false, reason: '无效日期时间: ' + s };
    }

    const isoM = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})(?::(\d{2})(?:\.\d+)?)?(?:Z|[+-]\d{2}:?\d{2})$/i.exec(s);
    if (isoM) {
      const iy = Number(isoM[1]), imo = Number(isoM[2]), id = Number(isoM[3]);
      const ih = Number(isoM[4]), imi = Number(isoM[5]);
      const isec = isoM[6] !== undefined ? Number(isoM[6]) : 0;
      const isoCheck = new Date(Date.UTC(iy, imo - 1, id));
      if (isoCheck.getUTCFullYear() !== iy || isoCheck.getUTCMonth() !== imo - 1 || isoCheck.getUTCDate() !== id) {
        return { ok: false, reason: '无效日期时间: ' + s };
      }
      if (ih < 0 || ih > 23 || imi < 0 || imi > 59 || isec < 0 || isec > 59) {
        return { ok: false, reason: '无效日期时间: ' + s };
      }
      const parsed = new Date(s);
      if (!Number.isNaN(parsed.getTime())) {
        return {
          ok: true,
          value: parsed.getUTCFullYear() + '-' + pad2(parsed.getUTCMonth() + 1) + '-' + pad2(parsed.getUTCDate()) +
            ' ' + pad2(parsed.getUTCHours()) + ':' + pad2(parsed.getUTCMinutes()) + ':' + pad2(parsed.getUTCSeconds())
        };
      }
    }

    return { ok: false, reason: '无效日期时间: ' + s };
  }

  function hydrateCompactRecords(compactArr) {
    if (!Array.isArray(compactArr)) return [];
    return compactArr.map((row) => {
      const dep = round2(row[5] || 0);
      const awd = round2(row[6] || 0);
      return {
        phone: String(row[0] == null ? '' : row[0]).trim(),
        parent: String(row[1] == null ? '' : row[1]).trim(),
        id: cleanText(row[2] || ''),
        name: cleanText(row[3] || ''),
        regTime: cleanText(row[4] || ''),
        deposit: dep,
        actualWithdraw: awd,
        cashflow: calcCashflow(dep, awd),
        balance: round2(row[7] || 0),
        basePosition: round2(row[8] || 0),
        rawWithdraw: round2(row[9] || 0),
        totalAssets: round2(row[10] || 0),
        note: cleanText(row[11] || ''),
        firstDepositTime: cleanText(row[12] || ''),
        lastLoginTime: cleanText(row[13] || ''),
        topAgency: '',
        depth: 1,
        directCount: 0,
        fullPath: ''
      };
    });
  }

  function normalizeIncomingRecords(arr) {
    if (!Array.isArray(arr)) return [];
    return arr.map((r) => {
      const dep = round2(r.deposit || 0);
      const awd = round2(r.actualWithdraw || 0);
      const rawParent = String(r.parent == null ? '' : r.parent).trim();
      return {
        phone: String(r.phone == null ? '' : r.phone).trim(),
        parent: rawParent === UNASSIGNED_ROOT ? '' : rawParent,
        id: cleanText(r.id || ''),
        name: cleanText(r.name || ''),
        regTime: cleanText(r.regTime || ''),
        deposit: dep,
        actualWithdraw: awd,
        cashflow: calcCashflow(dep, awd),
        balance: round2(r.balance || 0),
        basePosition: round2(r.basePosition || 0),
        rawWithdraw: round2(r.rawWithdraw || 0),
        totalAssets: round2(r.totalAssets || 0),
        note: cleanText(r.note || ''),
        firstDepositTime: cleanText(r.firstDepositTime || ''),
        lastLoginTime: cleanText(r.lastLoginTime || ''),
        topAgency: cleanText(r.topAgency || ''),
        depth: Number(r.depth) || 1,
        directCount: Number(r.directCount) || 0,
        fullPath: cleanText(r.fullPath || '')
      };
    });
  }

  /* =========================================================================
   * 2. Topology Enrichment, Cycle Guard & 3-Lens Engine (100% Python/GS Parity)
   * ========================================================================= */
  function wouldCreateCycle(parentMap, phone, proposedParent) {
    if (!proposedParent) return false;
    if (proposedParent === phone) return true;
    const seen = new Set([phone]);
    let cur = proposedParent;
    let steps = 0;
    const maxSteps = parentMap.size + 2;
    while (cur) {
      if (steps > maxSteps) return true;
      if (seen.has(cur)) return true;
      if (!parentMap.has(cur)) return false;
      seen.add(cur);
      cur = parentMap.get(cur) || '';
      steps++;
    }
    return false;
  }

  function enrichTopology(records) {
    const byPhone = new Map();
    const directMap = new Map();
    for (const r of records) {
      r.deposit = round2(r.deposit);
      r.actualWithdraw = round2(r.actualWithdraw);
      r.cashflow = calcCashflow(r.deposit, r.actualWithdraw);
      r.balance = round2(r.balance);
      r.basePosition = round2(r.basePosition);
      r.rawWithdraw = round2(r.rawWithdraw);
      r.totalAssets = round2(r.totalAssets);
      if (r.parent === UNASSIGNED_ROOT) r.parent = '';
      if (!byPhone.has(r.phone)) {
        byPhone.set(r.phone, r);
        directMap.set(r.phone, 0);
      }
    }
    for (const r of byPhone.values()) {
      if (r.parent && directMap.has(r.parent)) {
        directMap.set(r.parent, directMap.get(r.parent) + 1);
      }
    }
    for (const r of records) {
      const chain = [r.phone];
      const visited = new Set([r.phone]);
      let cur = r.parent;
      let isCycle = false;
      while (cur) {
        if (visited.has(cur)) {
          isCycle = true;
          break;
        }
        if (byPhone.has(cur)) {
          visited.add(cur);
          chain.push(cur);
          cur = byPhone.get(cur).parent;
        } else {
          break;
        }
      }
      if (isCycle) {
        r.topAgency = CYCLE_ROOT;
        r.depth = chain.length;
        r.directCount = 0;
        r.fullPath = '[环路] ' + chain.slice().reverse().join(' > ');
        r._isCycle = true;
      } else {
        const top = cur || UNASSIGNED_ROOT;
        chain.reverse();
        r.topAgency = top;
        r.depth = chain.length;
        r.directCount = directMap.get(r.phone) || 0;
        r.fullPath = top + ' > ' + chain.join(' > ');
        r._isCycle = false;
      }
    }
    return records;
  }

  function classifyTiers({ paidNew30d, new30d, teamCashflowCents, stagnantDays, activeLogin30d, teamSize, teamDepositCents, isVirtual, directCount, selfRegAgeDays, selfCashflowCents, threshold }) {
    const tdBig = typeof teamDepositCents === 'bigint' ? teamDepositCents : BigInt(Math.round(teamDepositCents || 0));
    const tcBig = typeof teamCashflowCents === 'bigint' ? teamCashflowCents : BigInt(Math.round(teamCashflowCents || 0));
    const scBig = typeof selfCashflowCents === 'bigint' ? selfCashflowCents : BigInt(Math.round(selfCashflowCents || 0));
    const isShellFission = teamSize >= SHELL_MIN_TEAM_SIZE && tdBig === 0n;
    const isDormant = stagnantDays >= threshold && activeLogin30d === 0;
    const isLyingFlat = stagnantDays >= threshold && activeLogin30d > 0;
    const isZeroFissionBleeder = !isVirtual && directCount === 0 && selfRegAgeDays >= threshold && scBig < 0n;

    let growthTier = '🧊 无新增';
    if (paidNew30d >= 10) growthTier = '🔥 爆发';
    else if (paidNew30d >= 1) growthTier = '📈 增长';
    else if (new30d >= 1 && !isShellFission) growthTier = '🌱 萌芽';
    else if (isShellFission) growthTier = '🫧 空壳裂变';

    let cashflowTier = '🩸 失血';
    if (tcBig >= CASH_COW_BIG) cashflowTier = '💎 现金牛';
    else if (tcBig > 0n) cashflowTier = '💰 正现金流';
    else if (tcBig === 0n) cashflowTier = '➖ 持平';

    let stagnationStatus = '✅ 活跃';
    if (isDormant) stagnationStatus = '💀 彻底休眠';
    else if (isLyingFlat) stagnationStatus = '🛋️ 在线躺平';

    const tags = [growthTier, cashflowTier];
    if (isShellFission && !tags.includes('🫧 空壳裂变')) tags.push('🫧 空壳裂变');
    if (isDormant) tags.push('💀 彻底休眠');
    else if (isLyingFlat) tags.push('🛋️ 在线躺平');
    if (isZeroFissionBleeder) tags.push('🚫 零裂变抽血');

    return {
      isShellFission,
      isDormant,
      isLyingFlat,
      isZeroFissionBleeder,
      growthTier,
      cashflowTier,
      stagnationStatus,
      tags,
      tagsText: tags.join(' ')
    };
  }

  function cmpMembersCanonical(a, b) {
    if (b.paidNew30d !== a.paidNew30d) return b.paidNew30d - a.paidNew30d;
    if (b.new30d !== a.new30d) return b.new30d - a.new30d;
    const cfCmp = cmpBig(b._teamCashflowBig, a._teamCashflowBig);
    if (cfCmp !== 0) return cfCmp;
    if (b.teamSize !== a.teamSize) return b.teamSize - a.teamSize;
    return a.phone < b.phone ? -1 : a.phone > b.phone ? 1 : 0;
  }

  function cmpRootsCanonical(a, b) {
    if (b.teamSize !== a.teamSize) return b.teamSize - a.teamSize;
    if (b.paidNew30d !== a.paidNew30d) return b.paidNew30d - a.paidNew30d;
    if (b.new30d !== a.new30d) return b.new30d - a.new30d;
    const cfCmp = cmpBig(b._teamCashflowBig, a._teamCashflowBig);
    if (cfCmp !== 0) return cfCmp;
    const aUn = a.rootName === UNASSIGNED_ROOT ? 1 : 0;
    const bUn = b.rootName === UNASSIGNED_ROOT ? 1 : 0;
    if (aUn !== bUn) return aUn - bUn;
    return a.rootName < b.rootName ? -1 : a.rootName > b.rootName ? 1 : 0;
  }

  function computeThreeLens(records, stagnantThreshold) {
    const threshold = Number(stagnantThreshold) || 60;
    enrichTopology(records);

    const recordMap = new Map();
    const rawChildren = new Map();
    const rawRootL1 = new Map();
    const uniqueRecords = [];
    for (const r of records) {
      if (r.phone && !recordMap.has(r.phone)) {
        recordMap.set(r.phone, r);
        rawChildren.set(r.phone, []);
        uniqueRecords.push(r);
      }
    }

    let refMs = null;
    for (const r of uniqueRecords) {
      const ms = parseDateUtcMs(r.regTime);
      if (ms !== null && (refMs === null || ms > refMs)) refMs = ms;
    }
    if (refMs === null) {
      const now = new Date();
      refMs = Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), now.getUTCDate());
    }
    const refDate = formatUtcDate(refMs);

    for (const r of uniqueRecords) {
      if (!r._isCycle && r.parent && recordMap.has(r.parent) && !recordMap.get(r.parent)._isCycle) {
        rawChildren.get(r.parent).push(r.phone);
      } else {
        const rootName = r.topAgency || UNASSIGNED_ROOT;
        if (!rawRootL1.has(rootName)) rawRootL1.set(rootName, []);
        rawRootL1.get(rootName).push(r.phone);
      }
    }

    const byPhone = Object.create(null);
    const nodeBigCents = new Map();
    const maxSubtreeRegMap = new Map();
    const visitState = new Map(); // 1 = in-stack, 2 = done
    const postOrder = [];

    for (const startRec of uniqueRecords) {
      if (visitState.has(startRec.phone)) continue;
      const stack = [{ phone: startRec.phone, expanded: false }];
      while (stack.length > 0) {
        const frame = stack.pop();
        const p = frame.phone;
        if (frame.expanded) {
          if (visitState.get(p) !== 2) {
            visitState.set(p, 2);
            postOrder.push(p);
          }
          continue;
        }
        if (visitState.has(p)) continue;
        visitState.set(p, 1);
        stack.push({ phone: p, expanded: true });
        const kids = rawChildren.get(p) || [];
        for (let k = kids.length - 1; k >= 0; k--) {
          if (!visitState.has(kids[k])) {
            stack.push({ phone: kids[k], expanded: false });
          }
        }
      }
    }

    for (const phone of postOrder) {
      const r = recordMap.get(phone);
      const selfDepC = BigInt(toCents(r.deposit));
      const selfAwdC = BigInt(toCents(r.actualWithdraw));
      const selfCfC = selfDepC - selfAwdC;
      const selfBalC = BigInt(toCents(r.balance));
      const selfBaseC = BigInt(toCents(r.basePosition));
      const selfRawC = BigInt(toCents(r.rawWithdraw));
      const selfAstC = BigInt(toCents(r.totalAssets));
      const selfPaid = selfDepC > 0n ? 1 : 0;

      const regMs = parseDateUtcMs(r.regTime);
      const loginMs = parseDateUtcMs(r.lastLoginTime);
      const regDiff = regMs !== null ? diffUtcDays(refMs, regMs) : null;
      const loginDiff = loginMs !== null ? diffUtcDays(refMs, loginMs) : null;

      const selfNew7 = regDiff !== null && regDiff >= 0 && regDiff <= 7 ? 1 : 0;
      const selfNew30 = regDiff !== null && regDiff >= 0 && regDiff <= 30 ? 1 : 0;
      const selfNew60 = regDiff !== null && regDiff >= 0 && regDiff <= 60 ? 1 : 0;
      const selfActive30 = loginDiff !== null && loginDiff >= 0 && loginDiff <= LOGIN_ACTIVE_WINDOW ? 1 : 0;

      let teamSize = 1;
      let paidCount = selfPaid;
      let subDepth = 0;
      let teamDepC = selfDepC;
      let teamAwdC = selfAwdC;
      let teamBalC = selfBalC;
      let teamBaseC = selfBaseC;
      let teamRawC = selfRawC;
      let teamAstC = selfAstC;
      let new7d = selfNew7, paidNew7d = selfNew7 && selfPaid ? 1 : 0;
      let new30d = selfNew30, paidNew30d = selfNew30 && selfPaid ? 1 : 0;
      let new60d = selfNew60, paidNew60d = selfNew60 && selfPaid ? 1 : 0;
      let activeLogin30d = selfActive30;
      let maxDescRegMs = null;

      const kids = rawChildren.get(phone) || [];
      for (const chPhone of kids) {
        const cm = byPhone[chPhone];
        const cb = nodeBigCents.get(chPhone);
        if (!cm || !cb) continue;
        teamSize += cm.teamSize;
        paidCount += cm.paidCount;
        if (cm.subDepth + 1 > subDepth) subDepth = cm.subDepth + 1;
        teamDepC += cb.teamDepC;
        teamAwdC += cb.teamAwdC;
        teamBalC += cb.teamBalC;
        teamBaseC += cb.teamBaseC;
        teamRawC += cb.teamRawC;
        teamAstC += cb.teamAstC;
        new7d += cm.new7d;
        paidNew7d += cm.paidNew7d;
        new30d += cm.new30d;
        paidNew30d += cm.paidNew30d;
        new60d += cm.new60d;
        paidNew60d += cm.paidNew60d;
        activeLogin30d += cm.activeLogin30d;
        const chMax = maxSubtreeRegMap.get(chPhone);
        if (chMax !== null && chMax !== undefined && (maxDescRegMs === null || chMax > maxDescRegMs)) {
          maxDescRegMs = chMax;
        }
      }

      let maxSubtreeRegMs = regMs;
      if (maxDescRegMs !== null && (maxSubtreeRegMs === null || maxDescRegMs > maxSubtreeRegMs)) {
        maxSubtreeRegMs = maxDescRegMs;
      }
      maxSubtreeRegMap.set(phone, maxSubtreeRegMs);

      const teamCfC = teamDepC - teamAwdC;
      const subCfC = teamCfC - selfCfC;
      const teamCfNum = bigCentsToNumber(teamCfC);
      const selfRegAgeDays = regMs !== null ? Math.max(0, diffUtcDays(refMs, regMs)) : 0;
      const directCount = kids.length;
      const lastRecruitDate = (directCount >= 1 && maxDescRegMs !== null) ? formatUtcDate(maxDescRegMs) : '';
      const anchorMs = (directCount >= 1 && maxDescRegMs !== null) ? maxDescRegMs : regMs;
      const stagnantDays = anchorMs !== null ? Math.max(0, diffUtcDays(refMs, anchorMs)) : 0;

      const isAnomalyRoot = !String(r.topAgency || UNASSIGNED_ROOT).startsWith('代理');
      const tiers = classifyTiers({
        paidNew30d,
        new30d,
        teamCashflowCents: teamCfC,
        stagnantDays,
        activeLogin30d,
        teamSize,
        teamDepositCents: teamDepC,
        isVirtual: false,
        directCount,
        selfRegAgeDays,
        selfCashflowCents: selfCfC,
        threshold
      });

      nodeBigCents.set(phone, {
        selfCfC, teamDepC, teamAwdC, teamCfC, subCfC, teamBalC, teamBaseC, teamRawC, teamAstC
      });

      byPhone[phone] = attachBigMetrics(Object.assign({}, r, {
        directCount,
        regDate: regMs !== null ? formatUtcDate(regMs) : '',
        isVirtual: false,
        isAnomalyRoot,
        category: isAnomalyRoot ? '待归属异常根' : '标准代理线',
        selfCashflow: bigCentsToNumber(selfCfC),
        teamSize,
        paidCount,
        paidRate: teamSize > 0 ? Number((paidCount / teamSize).toFixed(6)) : 0,
        subDepth,
        teamDeposit: bigCentsToNumber(teamDepC),
        teamActualWithdraw: bigCentsToNumber(teamAwdC),
        teamCashflow: teamCfNum,
        subCashflow: bigCentsToNumber(subCfC),
        avgCashflow: teamSize > 0 ? round2Unbounded(teamCfNum / teamSize) : 0,
        teamBalance: bigCentsToNumber(teamBalC),
        teamBase: bigCentsToNumber(teamBaseC),
        teamRawWithdraw: bigCentsToNumber(teamRawC),
        teamTotalAssets: bigCentsToNumber(teamAstC),
        new7d, paidNew7d, new30d, paidNew30d, new60d, paidNew60d,
        activeLogin30d,
        selfActiveLogin30d: selfActive30,
        lastRecruitDate,
        stagnantDays,
        selfRegAgeDays,
        _selfCashflowCents: Number(selfCfC),
        _teamDepositCents: Number(teamDepC),
        _teamActualWithdrawCents: Number(teamAwdC),
        _teamCashflowCents: Number(teamCfC),
        _subCashflowCents: Number(subCfC),
        _teamBalanceCents: Number(teamBalC),
        _teamBaseCents: Number(teamBaseC),
        _teamRawWithdrawCents: Number(teamRawC),
        _teamTotalAssetsCents: Number(teamAstC)
      }, tiers), {
        _selfDepositBig: selfDepC,
        _selfActualWithdrawBig: selfAwdC,
        _selfCashflowBig: selfCfC,
        _selfBalanceBig: selfBalC,
        _selfBaseBig: selfBaseC,
        _selfRawWithdrawBig: selfRawC,
        _selfTotalAssetsBig: selfAstC,
        _teamDepositBig: teamDepC,
        _teamActualWithdrawBig: teamAwdC,
        _teamCashflowBig: teamCfC,
        _subCashflowBig: subCfC,
        _teamBalanceBig: teamBalC,
        _teamBaseBig: teamBaseC,
        _teamRawWithdrawBig: teamRawC,
        _teamTotalAssetsBig: teamAstC
      });
    }

    // Sort childrenByPhone & rootChildren canonically
    const childrenByPhone = Object.create(null);
    for (const [p, kids] of rawChildren.entries()) {
      childrenByPhone[p] = kids.slice().sort((a, b) => cmpMembersCanonical(byPhone[a], byPhone[b]));
    }

    const rootChildren = Object.create(null);
    const byRoot = Object.create(null);
    const rootBigCents = new Map();
    const standardRoots = [];
    const anomalyRoots = [];

    for (const [rootName, l1List] of rawRootL1.entries()) {
      const sortedL1 = l1List.slice().sort((a, b) => cmpMembersCanonical(byPhone[a], byPhone[b]));
      rootChildren[rootName] = sortedL1;

      let teamSize = 0, paidCount = 0, subDepth = 0;
      let teamDepC = 0n, teamAwdC = 0n, teamBalC = 0n, teamBaseC = 0n, teamRawC = 0n, teamAstC = 0n;
      let new7d = 0, paidNew7d = 0, new30d = 0, paidNew30d = 0, new60d = 0, paidNew60d = 0, activeLogin30d = 0;
      let maxDescMs = null;

      for (const p of sortedL1) {
        const cm = byPhone[p];
        const cb = nodeBigCents.get(p);
        teamSize += cm.teamSize;
        paidCount += cm.paidCount;
        if (cm.subDepth + 1 > subDepth) subDepth = cm.subDepth + 1;
        teamDepC += cb.teamDepC;
        teamAwdC += cb.teamAwdC;
        teamBalC += cb.teamBalC;
        teamBaseC += cb.teamBaseC;
        teamRawC += cb.teamRawC;
        teamAstC += cb.teamAstC;
        new7d += cm.new7d; paidNew7d += cm.paidNew7d;
        new30d += cm.new30d; paidNew30d += cm.paidNew30d;
        new60d += cm.new60d; paidNew60d += cm.paidNew60d;
        activeLogin30d += cm.activeLogin30d;
        const ms = maxSubtreeRegMap.get(p);
        if (ms !== null && ms !== undefined && (maxDescMs === null || ms > maxDescMs)) maxDescMs = ms;
      }

      const teamCfC = teamDepC - teamAwdC;
      const teamCfNum = bigCentsToNumber(teamCfC);
      const lastRecruitDate = maxDescMs !== null ? formatUtcDate(maxDescMs) : '';
      const stagnantDays = maxDescMs !== null ? Math.max(0, diffUtcDays(refMs, maxDescMs)) : 0;
      const isAnomalyRoot = !rootName.startsWith('代理');

      const tiers = classifyTiers({
        paidNew30d,
        new30d,
        teamCashflowCents: teamCfC,
        stagnantDays,
        activeLogin30d,
        teamSize,
        teamDepositCents: teamDepC,
        isVirtual: true,
        directCount: sortedL1.length,
        selfRegAgeDays: 0,
        selfCashflowCents: 0n,
        threshold
      });

      rootBigCents.set(rootName, { teamDepC, teamAwdC, teamCfC, teamBalC, teamBaseC, teamRawC, teamAstC });

      const rm = attachBigMetrics(Object.assign({
        rootName,
        phone: rootName,
        parent: '',
        topAgency: rootName,
        isVirtual: true,
        isAnomalyRoot,
        category: isAnomalyRoot ? '待归属异常根' : '标准代理线',
        depth: 0,
        directCount: sortedL1.length,
        teamSize,
        paidCount,
        paidRate: teamSize > 0 ? Number((paidCount / teamSize).toFixed(6)) : 0,
        subDepth,
        selfCashflow: 0,
        teamDeposit: bigCentsToNumber(teamDepC),
        teamActualWithdraw: bigCentsToNumber(teamAwdC),
        teamCashflow: teamCfNum,
        subCashflow: teamCfNum,
        avgCashflow: teamSize > 0 ? round2Unbounded(teamCfNum / teamSize) : 0,
        teamBalance: bigCentsToNumber(teamBalC),
        teamBase: bigCentsToNumber(teamBaseC),
        teamRawWithdraw: bigCentsToNumber(teamRawC),
        teamTotalAssets: bigCentsToNumber(teamAstC),
        new7d, paidNew7d, new30d, paidNew30d, new60d, paidNew60d,
        activeLogin30d,
        lastRecruitDate,
        stagnantDays,
        selfRegAgeDays: 0,
        _teamDepositCents: Number(teamDepC),
        _teamActualWithdrawCents: Number(teamAwdC),
        _teamCashflowCents: Number(teamCfC),
        _subCashflowCents: Number(teamCfC),
        _teamBalanceCents: Number(teamBalC),
        _teamBaseCents: Number(teamBaseC),
        _teamRawWithdrawCents: Number(teamRawC),
        _teamTotalAssetsCents: Number(teamAstC)
      }, tiers), {
        _selfCashflowBig: 0n,
        _teamDepositBig: teamDepC,
        _teamActualWithdrawBig: teamAwdC,
        _teamCashflowBig: teamCfC,
        _subCashflowBig: teamCfC,
        _teamBalanceBig: teamBalC,
        _teamBaseBig: teamBaseC,
        _teamRawWithdrawBig: teamRawC,
        _teamTotalAssetsBig: teamAstC
      });

      byRoot[rootName] = rm;
      if (isAnomalyRoot) anomalyRoots.push(rm);
      else standardRoots.push(rm);
    }

    standardRoots.sort(cmpRootsCanonical);
    anomalyRoots.sort(cmpRootsCanonical);
    const roots = standardRoots.concat(anomalyRoots);

    const allMembers = uniqueRecords.map((r) => byPhone[r.phone]);
    const coreSubteams = allMembers.filter((m) => m.teamSize >= CORE_SUBTEAM_MIN_SIZE).sort(cmpMembersCanonical);
    const shellFissionMembers = allMembers
      .filter((m) => m.isShellFission)
      .sort((a, b) => (b.teamSize - a.teamSize) || (b.new30d - a.new30d) || (a.phone < b.phone ? -1 : 1));
    const dormantCoreTeams = coreSubteams
      .filter((m) => m.isDormant)
      .sort((a, b) => (b.teamSize - a.teamSize) || (b.stagnantDays - a.stagnantDays) || (a.phone < b.phone ? -1 : 1));
    const lyingFlatCoreTeams = coreSubteams
      .filter((m) => m.isLyingFlat)
      .sort((a, b) => (b.teamSize - a.teamSize) || (b.stagnantDays - a.stagnantDays) || (a.phone < b.phone ? -1 : 1));
    const zeroFissionBleeders = allMembers
      .filter((m) => m.isZeroFissionBleeder)
      .sort((a, b) => cmpBig(a._selfCashflowBig, b._selfCashflowBig) || (b.selfRegAgeDays - a.selfRegAgeDays) || (a.phone < b.phone ? -1 : 1));

    let totalDepC = 0n, totalAwdC = 0n, totalBalC = 0n, totalBaseC = 0n, totalRawC = 0n, totalAstC = 0n;
    let totalL1 = 0, paidMembers = 0, maxDepth = 0;
    let sNew7 = 0, sPaid7 = 0, sNew30 = 0, sPaid30 = 0, sNew60 = 0, sPaid60 = 0, sAct30 = 0;
    for (const r of roots) {
      const rb = rootBigCents.get(r.rootName);
      totalL1 += r.directCount;
      paidMembers += r.paidCount;
      if (r.subDepth > maxDepth) maxDepth = r.subDepth;
      totalDepC += rb.teamDepC;
      totalAwdC += rb.teamAwdC;
      totalBalC += rb.teamBalC;
      totalBaseC += rb.teamBaseC;
      totalRawC += rb.teamRawC;
      totalAstC += rb.teamAstC;
      sNew7 += r.new7d; sPaid7 += r.paidNew7d;
      sNew30 += r.new30d; sPaid30 += r.paidNew30d;
      sNew60 += r.new60d; sPaid60 += r.paidNew60d;
      sAct30 += r.activeLogin30d;
    }
    const totalCfC = totalDepC - totalAwdC;
    const totalCfNum = bigCentsToNumber(totalCfC);
    let bleederSumC = 0n;
    for (const b of zeroFissionBleeders) bleederSumC += nodeBigCents.get(b.phone).selfCfC;
    const shellFissionRootCount = roots.filter((r) => r.isShellFission).length;

    const summary = attachBigMetrics({
      totalMembers: uniqueRecords.length,
      totalL1,
      paidMembers,
      paidRate: uniqueRecords.length > 0 ? Number((paidMembers / uniqueRecords.length).toFixed(6)) : 0,
      rootCount: roots.length,
      standardRootCount: standardRoots.length,
      anomalyRootCount: anomalyRoots.length,
      maxDepth,
      totalDeposit: bigCentsToNumber(totalDepC),
      totalActualWithdraw: bigCentsToNumber(totalAwdC),
      totalCashflow: totalCfNum,
      avgCashflow: uniqueRecords.length > 0 ? round2Unbounded(totalCfNum / uniqueRecords.length) : 0,
      totalBalance: bigCentsToNumber(totalBalC),
      totalBase: bigCentsToNumber(totalBaseC),
      totalRawWithdraw: bigCentsToNumber(totalRawC),
      totalAssets: bigCentsToNumber(totalAstC),
      new7d: sNew7, paidNew7d: sPaid7,
      new30d: sNew30, paidNew30d: sPaid30,
      new60d: sNew60, paidNew60d: sPaid60,
      activeLogin30d: sAct30,
      coreSubteamCount: coreSubteams.length,
      shellFissionCount: shellFissionMembers.length,
      shellFissionRootCount,
      dormantCoreCount: dormantCoreTeams.length,
      lyingFlatCoreCount: lyingFlatCoreTeams.length,
      zeroFissionBleederCount: zeroFissionBleeders.length,
      zeroFissionBleederCashflow: bigCentsToNumber(bleederSumC)
    }, {
      _totalDepositBig: totalDepC,
      _totalActualWithdrawBig: totalAwdC,
      _totalCashflowBig: totalCfC,
      _totalBalanceBig: totalBalC,
      _totalBaseBig: totalBaseC,
      _totalRawWithdrawBig: totalRawC,
      _totalAssetsBig: totalAstC,
      _zeroFissionBleederCashflowBig: bleederSumC
    });

    return {
      refDate,
      stagnantThreshold: threshold,
      summary,
      roots,
      standardRoots,
      anomalyRoots,
      byRoot,
      byPhone,
      rootChildren,
      childrenByPhone,
      coreSubteams,
      zeroFissionBleeders,
      shellFissionMembers,
      dormantCoreTeams,
      lyingFlatCoreTeams
    };
  }

  /* =========================================================================
   * 3. Pure-JS Zero-CDN .xlsx (ZIP + OOXML) & .csv/.tsv Parser + Merge Engine
   * ========================================================================= */
  const HEADER_ALIASES = {
    phone: ['phone', '会员账号', '手机号', '手机号码', '账号', '会员手机', '用户账号', '手机号（主标识）', '手机号(主标识)'],
    parent: ['parent', '上级账号', '所属上级', '上级手机号', '上级', '直属上级', '推荐人', '推荐人账号', '邀请人'],
    id: ['id', '会员id', '会员 id', '编号'],
    name: ['name', '姓名', '真实姓名', '会员姓名', '客户姓名', '昵称'],
    regTime: ['regtime', '注册时间', '注册日期', '注册日期时间'],
    deposit: ['deposit', '充值金额', '累计充值', '总充值', '充值'],
    actualWithdraw: ['actualwithdraw', '实际提现金额', '实提金额', '实际提现', '实提'],
    balance: ['balance', '会员余额', '账户余额', '余额'],
    basePosition: ['baseposition', '固定底仓', '底仓'],
    rawWithdraw: ['rawwithdraw', '提现金额', '原始提现金额', '原始提现', '累计提现'],
    totalAssets: ['totalassets', '总资产'],
    note: ['note', '备注', '备注信息'],
    firstDepositTime: ['firstdeposittime', '首次充值时间', '首充时间'],
    lastLoginTime: ['lastlogintime', '最近登录时间', '最后登录时间'],
    lastLoginIp: ['lastloginip', '最近登录ip', '最后登录ip', '登录ip', 'ip', 'ip地址']
  };
  const MONEY_KEYS = new Set(['deposit', 'actualWithdraw', 'balance', 'basePosition', 'rawWithdraw', 'totalAssets']);
  const DATE_KEYS = new Set(['regTime', 'firstDepositTime', 'lastLoginTime']);

  const ALIAS_LOOKUP = new Map();
  for (const [canon, aliases] of Object.entries(HEADER_ALIASES)) {
    for (const al of aliases) ALIAS_LOOKUP.set(al.toLowerCase(), canon);
  }

  function mapHeaderToCanonical(rawHeader) {
    const k = String(rawHeader || '').replace(/^\uFEFF/, '').trim().toLowerCase();
    return ALIAS_LOOKUP.get(k) || null;
  }

  function posixNormalizeZipPath(baseDir, target) {
    const cleaned = String(target || '').replace(/\\/g, '/');
    const combined = cleaned.startsWith('/') ? cleaned.slice(1) : (baseDir ? baseDir + '/' + cleaned : cleaned);
    const parts = [];
    for (const seg of combined.split('/')) {
      if (!seg || seg === '.') continue;
      if (seg === '..') parts.pop();
      else parts.push(seg);
    }
    return parts.join('/');
  }

  function resolveXlRelTarget(zipEntries, target, baseDir) {
    const cleaned = String(target || '').trim().replace(/\\/g, '/');
    const dir = baseDir === undefined ? 'xl' : String(baseDir || '');
    const tryResolve = (rawTarget) => {
      if (rawTarget.startsWith('/')) {
        const absCand = posixNormalizeZipPath('', rawTarget);
        return (zipEntries && zipEntries.has(absCand.toLowerCase())) ? absCand : null;
      }
      const cand = posixNormalizeZipPath(dir, rawTarget);
      if (zipEntries && zipEntries.has(cand.toLowerCase())) return cand;
      const alt = posixNormalizeZipPath('', rawTarget);
      if (zipEntries && zipEntries.has(alt.toLowerCase())) return alt;
      return null;
    };
    const direct = tryResolve(cleaned);
    if (direct !== null) return direct;
    if (cleaned.indexOf('%') !== -1) {
      try {
        const decoded = decodeURIComponent(cleaned).replace(/\\/g, '/');
        const decMatch = tryResolve(decoded);
        if (decMatch !== null) return decMatch;
      } catch (_uriErr) {}
    }
    return cleaned.startsWith('/') ? posixNormalizeZipPath('', cleaned) : posixNormalizeZipPath(dir, cleaned);
  }

  async function readZipEntries(u8) {
    if (u8.length < 22) throw new Error('无效的 XLSX 文件：文件长度不足 ZIP 最小结构');
    const dv = new DataView(u8.buffer, u8.byteOffset, u8.byteLength);
    const minPos = Math.max(0, u8.length - 65557);
    let eocdPos = -1;
    for (let pos = u8.length - 22; pos >= minPos; pos--) {
      if (dv.getUint32(pos, true) === 0x06054b50 && dv.getUint16(pos + 20, true) === u8.length - (pos + 22)) {
        eocdPos = pos;
        break;
      }
    }
    if (eocdPos < 0) throw new Error('无效的 XLSX 压缩包：未找到 ZIP 结尾目录记录 (EOCD)');

    let diskNum = dv.getUint16(eocdPos + 4, true);
    let cdDisk = dv.getUint16(eocdPos + 6, true);
    let cdCount = dv.getUint16(eocdPos + 10, true);
    let cdSize = dv.getUint32(eocdPos + 12, true);
    let cdOffset = dv.getUint32(eocdPos + 16, true);

    const isZip64Sentinel = cdCount === 0xFFFF || cdSize === 0xFFFFFFFF || cdOffset === 0xFFFFFFFF || diskNum === 0xFFFF || cdDisk === 0xFFFF;
    if (isZip64Sentinel) {
      const locPos = eocdPos - 20;
      if (locPos < 0 || dv.getUint32(locPos, true) !== 0x07064b50) {
        throw new Error('检测到受限的 ZIP64 格式，请在 Excel/WPS 中另存为标准 .xlsx 或 UTF-8 CSV 后导入');
      }
      const z64Disk = dv.getUint32(locPos + 4, true);
      const z64OffBig = dv.getBigUint64(locPos + 8, true);
      const z64TotalDisks = dv.getUint32(locPos + 16, true);
      if (z64Disk !== 0 || z64TotalDisks > 1 || z64OffBig > BigInt(u8.length - 56)) {
        throw new Error('不支持分卷或超大 ZIP64 压缩包，请另存为标准 .xlsx 或 CSV');
      }
      const z64Pos = Number(z64OffBig);
      if (dv.getUint32(z64Pos, true) !== 0x06064b50) {
        throw new Error('ZIP64 中央目录头损坏');
      }
      const cntBig = dv.getBigUint64(z64Pos + 32, true);
      const sizeBig = dv.getBigUint64(z64Pos + 40, true);
      const offBig = dv.getBigUint64(z64Pos + 48, true);
      if (cntBig > BigInt(Number.MAX_SAFE_INTEGER) || sizeBig > BigInt(u8.length) || offBig > BigInt(u8.length)) {
        throw new Error('ZIP64 文件尺寸超出浏览器安全限制');
      }
      diskNum = 0; cdDisk = 0;
      cdCount = Number(cntBig);
      cdSize = Number(sizeBig);
      cdOffset = Number(offBig);
    } else if (diskNum !== 0 || cdDisk !== 0) {
      throw new Error('不支持分卷 ZIP 压缩包');
    }

    if (cdOffset + cdSize > eocdPos) {
      throw new Error('ZIP 中央目录偏移越界，文件已损坏');
    }

    const entries = new Map();
    const utf8Dec = new TextDecoder('utf-8');
    let p = cdOffset;
    for (let i = 0; i < cdCount; i++) {
      if (p + 46 > u8.length || dv.getUint32(p, true) !== 0x02014b50) {
        throw new Error('ZIP 中央目录记录损坏');
      }
      const flags = dv.getUint16(p + 8, true);
      if ((flags & 0x0001) !== 0) {
        throw new Error('ZIP 内部条目已加密，请移除密码后重新导入');
      }
      const method = dv.getUint16(p + 10, true);
      let compSize = dv.getUint32(p + 20, true);
      let uncompSize = dv.getUint32(p + 24, true);
      const nameLen = dv.getUint16(p + 28, true);
      const extraLen = dv.getUint16(p + 30, true);
      const commentLen = dv.getUint16(p + 32, true);
      let lfhOffset = dv.getUint32(p + 42, true);

      if (p + 46 + nameLen > u8.length) {
        throw new Error('ZIP 中央目录文件名越界，文件已损坏');
      }
      const nameBytes = u8.subarray(p + 46, p + 46 + nameLen);
      const rawName = utf8Dec.decode(nameBytes).replace(/\\/g, '/').replace(/^\/+/, '');
      const extraStart = p + 46 + nameLen;

      if (uncompSize === 0xFFFFFFFF || compSize === 0xFFFFFFFF || lfhOffset === 0xFFFFFFFF) {
        let ep = extraStart;
        const extraEnd = Math.min(extraStart + extraLen, cdOffset + cdSize, u8.length);
        let foundZ64 = false;
        while (ep + 4 <= extraEnd) {
          const hid = dv.getUint16(ep, true);
          const hlen = dv.getUint16(ep + 2, true);
          ep += 4;
          const fieldEnd = Math.min(ep + hlen, extraEnd);
          if (hid === 0x0001) {
            let z = ep;
            if (uncompSize === 0xFFFFFFFF && z + 8 <= fieldEnd) { uncompSize = Number(dv.getBigUint64(z, true)); z += 8; }
            if (compSize === 0xFFFFFFFF && z + 8 <= fieldEnd) { compSize = Number(dv.getBigUint64(z, true)); z += 8; }
            if (lfhOffset === 0xFFFFFFFF && z + 8 <= fieldEnd) { lfhOffset = Number(dv.getBigUint64(z, true)); z += 8; }
            foundZ64 = true;
            break;
          }
          ep += hlen;
        }
        if (!foundZ64 || uncompSize === 0xFFFFFFFF || compSize === 0xFFFFFFFF || lfhOffset === 0xFFFFFFFF) {
          throw new Error('ZIP64 扩展条目信息缺失或已截断');
        }
      }

      if (uncompSize > 100 * 1024 * 1024) {
        throw new Error('检测到超过 100MB 的超大工作表条目（防炸弹保护），请拆分后导入');
      }

      entries.set(rawName.toLowerCase(), { name: rawName, method, compSize, uncompSize, lfhOffset });
      p += 46 + nameLen + extraLen + commentLen;
    }

    async function getEntryBytes(pathKey) {
      const ent = entries.get(String(pathKey || '').toLowerCase());
      if (!ent) return null;
      if (ent.lfhOffset + 30 > u8.length || dv.getUint32(ent.lfhOffset, true) !== 0x04034b50) {
        throw new Error('ZIP 本地文件头损坏: ' + ent.name);
      }
      const lfhFlags = dv.getUint16(ent.lfhOffset + 6, true);
      if ((lfhFlags & 0x0001) !== 0) {
        throw new Error('ZIP 内部条目已加密，请移除密码后重新导入');
      }
      const lfhNameLen = dv.getUint16(ent.lfhOffset + 26, true);
      const lfhExtraLen = dv.getUint16(ent.lfhOffset + 28, true);
      const start = ent.lfhOffset + 30 + lfhNameLen + lfhExtraLen;
      if (start + ent.compSize > u8.length) {
        throw new Error('ZIP 条目数据越界: ' + ent.name);
      }
      const comp = u8.subarray(start, start + ent.compSize);
      if (ent.method === 0) return comp;
      if (ent.method === 8) {
        if (ent.compSize === 0 && ent.uncompSize === 0) return new Uint8Array(0);
        if (typeof DecompressionStream !== 'function') {
          throw new Error('当前浏览器不支持 DecompressionStream，请升级浏览器或改用 CSV 导入');
        }
        try {
          const ab = await new Response(
            new Blob([comp]).stream().pipeThrough(new DecompressionStream('deflate-raw'))
          ).arrayBuffer();
          return new Uint8Array(ab);
        } catch (_inflateErr) {
          throw new Error('ZIP 条目解压失败（deflate-raw 数据已损坏）: ' + ent.name);
        }
      }
      throw new Error('不支持的 ZIP 压缩算法 (method=' + ent.method + ')，请另存为标准 .xlsx 或 .csv');
    }

    return { entries, getEntryBytes };
  }

  function parseXmlDoc(bytes) {
    const raw = new TextDecoder('utf-8').decode(bytes)
      .replace(/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F\uFFFE\uFFFF]/g, '');
    const doc = new DOMParser().parseFromString(raw, 'application/xml');
    if (doc.getElementsByTagName('parsererror').length > 0) {
      throw new Error('XLSX 内部 XML 解析失败，文件可能已损坏');
    }
    return doc;
  }

  function extractSiText(container) {
    let out = '';
    for (let ch = container.firstElementChild; ch; ch = ch.nextElementSibling) {
      if (ch.localName === 't') {
        out += ch.textContent || '';
      } else if (ch.localName === 'r') {
        for (let sub = ch.firstElementChild; sub; sub = sub.nextElementSibling) {
          if (sub.localName === 't') out += sub.textContent || '';
        }
      }
      // Explicitly skips <rPh> phonetic ruby runs and <phoneticPr>/<rPr>
    }
    return out;
  }

  function colLettersToIndex(letters) {
    let idx = 0;
    const s = letters.toUpperCase();
    for (let i = 0; i < s.length; i++) {
      idx = idx * 26 + (s.charCodeAt(i) - 64);
    }
    return idx - 1;
  }

  function isDateNumFmtId(numFmtId, customFmts) {
    if ((numFmtId >= 14 && numFmtId <= 22) || (numFmtId >= 27 && numFmtId <= 36) ||
        (numFmtId >= 45 && numFmtId <= 47) || (numFmtId >= 50 && numFmtId <= 58)) {
      return true;
    }
    const fmt = customFmts.get(numFmtId);
    if (!fmt) return false;
    const stripped = fmt.replace(/\[[^\]]*\]/g, '').replace(/"[^"]*"/g, '').replace(/\\./g, '');
    return /[ymdhs]/i.test(stripped);
  }

  async function parseXlsxGrid(u8) {
    const zip = await readZipEntries(u8);
    const MAX_XLSX_COL = 16383; // Excel OOXML column XFD limit
    // 1. OPC _rels/.rels officeDocument, workbook rels & date1904 (case-insensitive, External skipped)
    let wbPath = 'xl/workbook.xml';
    const rootRelBytes = await zip.getEntryBytes('_rels/.rels');
    if (rootRelBytes) {
      const rootRelDoc = parseXmlDoc(rootRelBytes);
      const rootRels = rootRelDoc.getElementsByTagNameNS('*', 'Relationship');
      for (let i = 0; i < rootRels.length; i++) {
        const tMode = (rootRels[i].getAttribute('TargetMode') || '').trim().toLowerCase();
        if (tMode === 'external') continue;
        const rType = (rootRels[i].getAttribute('Type') || '').replace(/\/+$/, '');
        const tgt = rootRels[i].getAttribute('Target') || '';
        if (tgt && /\/officeDocument$/i.test(rType)) {
          const resolvedWb = resolveXlRelTarget(zip.entries, tgt, '');
          if (zip.entries.has(resolvedWb.toLowerCase())) {
            wbPath = resolvedWb;
            break;
          }
        }
      }
    }
    const slashIdx = wbPath.lastIndexOf('/');
    const wbDir = slashIdx >= 0 ? wbPath.slice(0, slashIdx) : '';
    const wbBase = slashIdx >= 0 ? wbPath.slice(slashIdx + 1) : wbPath;
    const wbRelsPath = wbDir ? (wbDir + '/_rels/' + wbBase + '.rels') : ('_rels/' + wbBase + '.rels');
    const defaultSheetPath = wbDir ? (wbDir + '/worksheets/sheet1.xml') : 'worksheets/sheet1.xml';
    const defaultSstPath = wbDir ? (wbDir + '/sharedStrings.xml') : 'sharedStrings.xml';
    const defaultStylesPath = wbDir ? (wbDir + '/styles.xml') : 'styles.xml';

    const NON_WORKSHEET_REL_RE = /\/(?:chartsheet|dialogsheet|(?:xl(?:intl)?)?macrosheet)$/i;
    let is1904 = false;
    let sheetPath = defaultSheetPath;
    let sharedStringsPath = defaultSstPath;
    let stylesPath = defaultStylesPath;
    let foundSstRel = false;
    let foundStylesRel = false;
    const relMap = new Map();
    const relTypeMap = new Map();
    const externalRids = new Set();
    const relBytes = await zip.getEntryBytes(wbRelsPath);
    if (relBytes) {
      const relDoc = parseXmlDoc(relBytes);
      const rels = relDoc.getElementsByTagNameNS('*', 'Relationship');
      for (let i = 0; i < rels.length; i++) {
        const id = rels[i].getAttribute('Id') || '';
        const tMode = (rels[i].getAttribute('TargetMode') || '').trim().toLowerCase();
        if (tMode === 'external') {
          if (id) externalRids.add(id);
          continue;
        }
        const tgt = rels[i].getAttribute('Target') || '';
        const rType = (rels[i].getAttribute('Type') || '').replace(/\/+$/, '');
        if (id && tgt) {
          relMap.set(id, tgt);
          if (rType) relTypeMap.set(id, rType);
        }
        if (tgt && !foundSstRel && /\/sharedStrings$/i.test(rType)) {
          const candSst = resolveXlRelTarget(zip.entries, tgt, wbDir);
          if (zip.entries.has(candSst.toLowerCase())) {
            sharedStringsPath = candSst;
            foundSstRel = true;
          }
        } else if (tgt && !foundStylesRel && /\/styles$/i.test(rType)) {
          const candSt = resolveXlRelTarget(zip.entries, tgt, wbDir);
          if (zip.entries.has(candSt.toLowerCase())) {
            stylesPath = candSt;
            foundStylesRel = true;
          }
        }
      }
    }
    let declaredSheetCount = 0;
    let resolvedInternalSheet = false;
    let chosenSheetName = '';
    const wbBytes = await zip.getEntryBytes(wbPath);
    if (wbBytes) {
      const wbDoc = parseXmlDoc(wbBytes);
      const wbPrs = wbDoc.getElementsByTagNameNS('*', 'workbookPr');
      if (wbPrs.length > 0) {
        const d1904 = (wbPrs[0].getAttribute('date1904') || '').trim().toLowerCase();
        is1904 = d1904 === '1' || d1904 === 'true';
      }
      const sheets = wbDoc.getElementsByTagNameNS('*', 'sheet');
      declaredSheetCount = sheets.length;
      const validSheets = [];
      for (let sIdx = 0; sIdx < sheets.length; sIdx++) {
        const sh = sheets[sIdx];
        const sName = (sh.getAttribute('name') || '').trim();
        let rid = sh.getAttribute('r:id') || '';
        if (!rid) {
          for (let a = 0; a < sh.attributes.length; a++) {
            const attr = sh.attributes[a];
            if (attr.localName === 'id' && attr.name !== 'sheetId') {
              rid = attr.value;
              break;
            }
          }
        }
        if (rid && externalRids.has(rid)) continue;
        if (rid && relTypeMap.has(rid) && NON_WORKSHEET_REL_RE.test(relTypeMap.get(rid))) continue;
        const resolvedPath = (rid && relMap.has(rid))
          ? resolveXlRelTarget(zip.entries, relMap.get(rid), wbDir)
          : (wbDir ? (wbDir + '/worksheets/sheet' + (sIdx + 1) + '.xml') : ('worksheets/sheet' + (sIdx + 1) + '.xml'));
        validSheets.push({ name: sName, path: resolvedPath });
      }
      if (validSheets.length > 0) {
        const preferred = validSheets.find((s) => s.name === '会员主表（多人编辑）')
          || validSheets.find((s) => s.name === '用户数据')
          || validSheets[0];
        sheetPath = preferred.path;
        chosenSheetName = preferred.name;
        resolvedInternalSheet = true;
      }
      if (declaredSheetCount > 0 && !resolvedInternalSheet) {
        throw new Error('未在 XLSX 压缩包中找到有效的内部工作表 XML');
      }
    }

    // 2. Shared Strings (skipping <rPh>)
    const sharedStrings = [];
    let ssBytes = await zip.getEntryBytes(sharedStringsPath);
    if (!ssBytes && sharedStringsPath.toLowerCase() !== defaultSstPath.toLowerCase()) {
      ssBytes = await zip.getEntryBytes(defaultSstPath);
    }
    if (!ssBytes && defaultSstPath.toLowerCase() !== 'xl/sharedstrings.xml') {
      ssBytes = await zip.getEntryBytes('xl/sharedStrings.xml');
    }
    if (ssBytes) {
      const ssDoc = parseXmlDoc(ssBytes);
      const sis = ssDoc.getElementsByTagNameNS('*', 'si');
      for (let i = 0; i < sis.length; i++) {
        sharedStrings.push(extractSiText(sis[i]));
      }
    }

    // 3. Styles (date numFmt detection, strict /^\d+$/ indices)
    const customFmts = new Map();
    const xfNumFmtIds = [];
    let stBytes = await zip.getEntryBytes(stylesPath);
    if (!stBytes && stylesPath.toLowerCase() !== defaultStylesPath.toLowerCase()) {
      stBytes = await zip.getEntryBytes(defaultStylesPath);
    }
    if (!stBytes && defaultStylesPath.toLowerCase() !== 'xl/styles.xml') {
      stBytes = await zip.getEntryBytes('xl/styles.xml');
    }
    if (stBytes) {
      const stDoc = parseXmlDoc(stBytes);
      const nfs = stDoc.getElementsByTagNameNS('*', 'numFmt');
      for (let i = 0; i < nfs.length; i++) {
        const idRaw = (nfs[i].getAttribute('numFmtId') || '').trim();
        const code = nfs[i].getAttribute('formatCode') || '';
        if (/^\d+$/.test(idRaw)) customFmts.set(Number(idRaw), code);
      }
      const cellXfsList = stDoc.getElementsByTagNameNS('*', 'cellXfs');
      if (cellXfsList.length > 0) {
        for (let ch = cellXfsList[0].firstElementChild; ch; ch = ch.nextElementSibling) {
          if (ch.localName === 'xf') {
            const nfRaw = (ch.getAttribute('numFmtId') || '0').trim();
            xfNumFmtIds.push(/^\d+$/.test(nfRaw) ? Number(nfRaw) : -1);
          }
        }
      }
    }

    // 4. First Worksheet (sparse Map per row, strict cell ref + XFD cap)
    let shBytes = await zip.getEntryBytes(sheetPath);
    if (!shBytes && !resolvedInternalSheet && sheetPath.toLowerCase() !== defaultSheetPath.toLowerCase()) {
      shBytes = await zip.getEntryBytes(defaultSheetPath);
    }
    if (!shBytes && !resolvedInternalSheet && defaultSheetPath.toLowerCase() !== 'xl/worksheets/sheet1.xml') {
      shBytes = await zip.getEntryBytes('xl/worksheets/sheet1.xml');
    }
    if (!shBytes) throw new Error('未在 XLSX 压缩包中找到有效的工作表 XML');

    const shDoc = parseXmlDoc(shBytes);
    const rowEls = shDoc.getElementsByTagNameNS('*', 'row');
    const grid = [];
    for (let rIdx = 0; rIdx < rowEls.length; rIdx++) {
      const rowEl = rowEls[rIdx];
      const cells = new Map();
      let hasNonEmpty = false;
      let autoCol = 0;
      for (let cEl = rowEl.firstElementChild; cEl; cEl = cEl.nextElementSibling) {
        if (cEl.localName !== 'c') continue;
        const ref = (cEl.getAttribute('r') || '').trim();
        let colIdx;
        if (ref) {
          const rm = /^([A-Za-z]{1,3})([1-9]\d*)$/.exec(ref);
          if (!rm) {
            throw new Error('XLSX 单元格坐标格式非法或超出列上限: ' + ref);
          }
          colIdx = colLettersToIndex(rm[1]);
          if (colIdx > MAX_XLSX_COL) {
            throw new Error('XLSX 单元格列号超出最大限制 (XFD): ' + ref);
          }
        } else {
          colIdx = autoCol;
          if (colIdx > MAX_XLSX_COL) {
            throw new Error('XLSX 单元格列数超出最大限制 (XFD)');
          }
        }
        autoCol = colIdx + 1;

        const t = cEl.getAttribute('t') || '';
        const sAttr = (cEl.getAttribute('s') || '').trim();
        const xfIdx = /^\d+$/.test(sAttr) ? Number(sAttr) : -1;
        const isDateStyle = xfIdx >= 0 && xfIdx < xfNumFmtIds.length && isDateNumFmtId(xfNumFmtIds[xfIdx], customFmts);

        let val = '';
        let isNum = false;
        let isError = false;
        let isBool = false;
        if (t === 'inlineStr') {
          for (let sub = cEl.firstElementChild; sub; sub = sub.nextElementSibling) {
            if (sub.localName === 'is') val += extractSiText(sub);
            else if (sub.localName === 't') val += sub.textContent || '';
          }
        } else {
          let vText = '';
          for (let sub = cEl.firstElementChild; sub; sub = sub.nextElementSibling) {
            if (sub.localName === 'v') { vText = sub.textContent || ''; break; }
          }
          if (t === 's') {
            const trimmed = vText.trim();
            if (/^\d+$/.test(trimmed)) {
              const idx = Number(trimmed);
              val = idx >= 0 && idx < sharedStrings.length ? sharedStrings[idx] : '';
            } else {
              val = '';
            }
          } else if (t === 'str') {
            val = vText;
          } else if (t === 'b') {
            val = vText === '1' ? 'TRUE' : 'FALSE';
            isBool = true;
          } else if (t === 'e') {
            val = vText;
            isError = true;
          } else {
            val = vText;
            isNum = vText.trim() !== '';
          }
        }
        if (isError || isBool || String(val || '').trim() !== '') hasNonEmpty = true;
        cells.set(colIdx, { val, isNum, isDateStyle, isError, isBool });
      }
      if (hasNonEmpty) {
        grid.push(cells);
      }
    }
    return { grid, is1904, sheetName: chosenSheetName, sheetCount: declaredSheetCount };
  }

  function decodeCsvBytes(u8) {
    try {
      return new TextDecoder('utf-8', { fatal: true }).decode(u8);
    } catch (_err) {
      return new TextDecoder('gb18030').decode(u8);
    }
  }

  function parseCsvTextToGrid(rawText) {
    const text = String(rawText || '').replace(/^\uFEFF/, '');
    if (!text.trim()) return [];
    // Skip leading blank / whitespace-only lines before scanning the first non-empty line for commas vs tabs
    let startIdx = 0;
    while (startIdx < text.length) {
      let lineEnd = startIdx;
      while (lineEnd < text.length && text[lineEnd] !== '\n' && text[lineEnd] !== '\r') {
        lineEnd++;
      }
      if (text.slice(startIdx, lineEnd).trim() !== '') break;
      startIdx = lineEnd;
      if (text[startIdx] === '\r' && text[startIdx + 1] === '\n') startIdx += 2;
      else if (startIdx < text.length) startIdx += 1;
    }
    // Auto-detect delimiter on first non-empty line outside quotes
    let commas = 0, tabs = 0, inQ = false;
    for (let i = startIdx; i < text.length; i++) {
      const ch = text[i];
      if (ch === '"') {
        if (inQ && text[i + 1] === '"') { i++; continue; }
        inQ = !inQ;
      } else if (!inQ && (ch === '\n' || ch === '\r')) {
        break;
      } else if (!inQ) {
        if (ch === ',') commas++;
        else if (ch === '\t') tabs++;
      }
    }
    const delim = tabs > 0 && tabs >= commas ? '\t' : ',';

    const rows = [];
    let row = [];
    let field = '';
    inQ = false;
    for (let i = startIdx; i < text.length; i++) {
      const ch = text[i];
      if (inQ) {
        if (ch === '"') {
          if (text[i + 1] === '"') { field += '"'; i++; }
          else inQ = false;
        } else {
          field += ch;
        }
      } else {
        if (ch === '"' && field === '') {
          inQ = true;
        } else if (ch === delim) {
          row.push({ val: field, isNum: false, isDateStyle: false });
          field = '';
        } else if (ch === '\r') {
          if (text[i + 1] === '\n') i++;
          row.push({ val: field, isNum: false, isDateStyle: false });
          if (row.some((c) => String(c.val).trim() !== '')) rows.push(row);
          row = [];
          field = '';
        } else if (ch === '\n') {
          row.push({ val: field, isNum: false, isDateStyle: false });
          if (row.some((c) => String(c.val).trim() !== '')) rows.push(row);
          row = [];
          field = '';
        } else {
          field += ch;
        }
      }
    }
    row.push({ val: field, isNum: false, isDateStyle: false });
    if (row.some((c) => String(c.val).trim() !== '')) rows.push(row);
    return rows;
  }

  function gridToSparseRows(grid, is1904, meta) {
    if (!grid || grid.length < 2) {
      throw new Error('文件缺少有效的表头或数据行');
    }
    const maxScan = Math.min(grid.length, 10);
    let headerRowIdx = -1;
    let colMap = [];
    let dupHeaderWarnings = [];
    let rawHeaderTexts = [];
    for (let hIdx = 0; hIdx < maxScan; hIdx++) {
      const candidateRow = grid[hIdx];
      const headerEntries = (candidateRow instanceof Map)
        ? Array.from(candidateRow.entries()).sort((a, b) => a[0] - b[0])
        : candidateRow.map((cell, idx) => [idx, cell]);
      const cm = [];
      const seenCanon = new Set();
      const dups = [];
      const rawHdrs = [];
      let hasPhoneCol = false;
      for (const [c, cell] of headerEntries) {
        const rawHdr = cell && cell.val != null ? String(cell.val).trim() : '';
        if (rawHdr) rawHdrs.push(rawHdr);
        const canon = mapHeaderToCanonical(rawHdr);
        if (canon) {
          if (seenCanon.has(canon)) {
            dups.push('检测到重复别名表头“' + rawHdr + '”（字段 ' + canon + ' 已优先绑定首个匹配列，已忽略后续重复列）');
            continue;
          }
          seenCanon.add(canon);
          cm.push({ idx: c, key: canon });
          if (canon === 'phone') hasPhoneCol = true;
        }
      }
      if (hasPhoneCol) {
        headerRowIdx = hIdx;
        colMap = cm;
        dupHeaderWarnings = dups;
        rawHeaderTexts = rawHdrs;
        break;
      }
    }
    if (headerRowIdx < 0) {
      throw new Error('未识别到必需的手机号/会员账号表头列（支持：手机号 / 会员账号 / phone）');
    }

    const sheetName = (meta && meta.sheetName) ? String(meta.sheetName) : '';
    const isMasterSheet = sheetName === '会员主表（多人编辑）' || rawHeaderTexts.some((h) => h.includes('所属顶层代理') || h.includes('完整上级链路'));
    const hasAccountOrIpHdr = sheetName === '用户数据'
      || rawHeaderTexts.some((h) => h.includes('会员账号') || h.includes('上级账号') || h.toLowerCase().includes('ip'));
    const hasNameHdr = colMap.some((c) => c.key === 'name');
    const isBackendExport = !isMasterSheet && (Boolean(meta && meta.isCsv) || hasAccountOrIpHdr || !hasNameHdr);

    const rows = [];
    const warnings = dupHeaderWarnings.slice();
    let skippedInvalid = 0;

    for (let r = headerRowIdx + 1; r < grid.length; r++) {
      const cells = grid[r];
      const obj = {};
      const rowWarnings = [];
      let rowValid = true;
      let hasAnyValue = false;

      for (const cm of colMap) {
        const cell = (cells instanceof Map)
          ? (cells.get(cm.idx) || { val: '', isNum: false, isDateStyle: false, isError: false, isBool: false })
          : (cells[cm.idx] || { val: '', isNum: false, isDateStyle: false, isError: false, isBool: false });
        const raw = cell.val == null ? '' : String(cell.val);
        if (cell.isError || cell.isBool || raw.trim() !== '') hasAnyValue = true;

        if (cell.isError) {
          rowValid = false;
          rowWarnings.push('第 ' + (r + 1) + ' 行 ' + cm.key + ' 包含表格公式错误值 (' + (raw.trim() || '#ERROR!') + ') 已跳过');
          continue;
        }
        if (cell.isBool) {
          rowValid = false;
          rowWarnings.push('第 ' + (r + 1) + ' 行 ' + cm.key + ' 包含表格布尔值 (' + (raw.trim() || 'BOOLEAN') + ') 已跳过');
          continue;
        }

        if (cm.key === 'phone') {
          const pn = normalizePhoneValue(raw);
          if (!pn.ok) {
            rowValid = false;
            if (pn.scientific) {
              rowWarnings.push('第 ' + (r + 1) + ' 行手机号为科学计数法 (' + raw.trim() + ') 已跳过，请在源表设为文本格式');
            } else {
              rowWarnings.push('第 ' + (r + 1) + ' 行手机号无效 (' + pn.reason + ') 已跳过');
            }
          } else {
            obj.phone = pn.value;
          }
        } else if (cm.key === 'parent') {
          const pp = normalizeParentValue(raw);
          if (!pp.ok) {
            rowValid = false;
            if (pp.scientific) {
              rowWarnings.push('第 ' + (r + 1) + ' 行所属上级为科学计数法 (' + raw.trim() + ') 已跳过');
            } else {
              rowWarnings.push('第 ' + (r + 1) + ' 行所属上级无效 (' + pp.reason + ') 已跳过');
            }
          } else {
            obj.parent = pp.value;
          }
        } else if (MONEY_KEYS.has(cm.key)) {
          const pm = parseMoneyInput(raw);
          if (!pm.ok) {
            rowValid = false;
            rowWarnings.push('第 ' + (r + 1) + ' 行 ' + cm.key + ' 金额无效 (' + raw.trim() + ') 已跳过');
          } else {
            obj[cm.key] = pm.value;
          }
        } else if (DATE_KEYS.has(cm.key)) {
          const pd = parseDateTimeStrict(raw, is1904);
          if (!pd.ok) {
            rowValid = false;
            rowWarnings.push('第 ' + (r + 1) + ' 行 ' + cm.key + ' ' + pd.reason + '，已跳过');
          } else {
            obj[cm.key] = pd.value;
          }
        } else if (cm.key === 'id') {
          obj.id = raw.replace(ILLEGAL_CTRL_RE, '').replace(/[\r\n]/g, ' ').trim();
        } else {
          obj[cm.key] = cleanText(raw);
        }
      }

      if (!hasAnyValue) continue;
      if (rowWarnings.length > 0) warnings.push(...rowWarnings);
      if (!rowValid || !obj.phone) {
        skippedInvalid++;
        continue;
      }
      rows.push(obj);
    }

    return {
      rows,
      skippedInvalid,
      warnings,
      mappedColumns: colMap.map((c) => c.key),
      sheetName,
      isBackendExport
    };
  }

  async function parseUploadBytes(u8, filename) {
    const fname = String(filename || '').toLowerCase();
    if (!u8 || u8.length === 0) {
      throw new Error('导入文件为空，请选择包含表头与会员数据的 .xlsx / .csv / .tsv 文件');
    }
    // OLE2 magic guard (legacy .xls or encrypted .xlsx)
    if (u8.length >= 8 && u8[0] === 0xD0 && u8[1] === 0xCF && u8[2] === 0x11 && u8[3] === 0xE0) {
      throw new Error('检测到旧版 .xls 或加密 .xlsx 文件（OLE2 格式），浏览器端不支持直接解析。请在 Excel / WPS 中另存为无密码的标准 .xlsx 或 UTF-8 CSV 后重新导入。');
    }
    const isPkZip = u8.length >= 4 && u8[0] === 0x50 && u8[1] === 0x4B && (u8[2] === 0x03 || u8[2] === 0x05);
    if (isPkZip) {
      const { grid, is1904, sheetName, sheetCount } = await parseXlsxGrid(u8);
      return gridToSparseRows(grid, is1904, { sheetName, sheetCount, isCsv: false });
    }
    if (fname.endsWith('.xlsx') || fname.endsWith('.xlsm')) {
      throw new Error('文件扩展名为 .xlsx 但缺少有效的 ZIP/PK 文件头（0x504B），文件可能已损坏或实为旧版/网页导出格式，请用 Excel 另存为标准 .xlsx 或 .csv 后重试。');
    }
    const text = decodeCsvBytes(u8);
    const grid = parseCsvTextToGrid(text);
    return gridToSparseRows(grid, false, { sheetName: '', sheetCount: 1, isCsv: true });
  }

  function simulateMerge(existingRecords, parsedRows, options) {
    const preserveManualParent = !(options && options.preserveManualParent === false);
    const protectExistingRegion = !(options && options.refreshAutoGeo === true);
    const skippedInvalidInit = (options && Number(options.skippedInvalid)) || 0;
    const geoMap = (options && options.geoMap && typeof options.geoMap === 'object') ? options.geoMap : {};

    // Last-wins dedup of incoming rows by phone (100% parity with Code.gs)
    const dedupMap = new Map();
    let dedupCount = 0;
    for (const row of parsedRows) {
      if (!row || !row.phone) continue;
      if (dedupMap.has(row.phone)) dedupCount++;
      dedupMap.set(row.phone, row);
    }
    const uniqueIncoming = Array.from(dedupMap.values());

    const cloned = existingRecords.map((r) => Object.assign({}, r));
    const existingMap = new Map();
    const workingParentMap = new Map();
    const existingRoots = new Set();
    for (const r of cloned) {
      if (r.topAgency) existingRoots.add(r.topAgency);
      if (r.phone && !existingMap.has(r.phone)) {
        existingMap.set(r.phone, r);
        workingParentMap.set(r.phone, r.parent || '');
      }
    }

    const stats = {
      added: 0,
      updated: 0,
      preservedProfiles: 0,
      parentUpdated: 0,
      skippedCycles: 0,
      skippedInvalid: skippedInvalidInit,
      deduped: dedupCount,
      geoTagged: 0,
      geoLockedProtected: 0,
      geoExistingProtected: 0
    };

    const pendingParents = [];
    const addedPhoneSet = new Set();
    const parentChanges = [];
    const nowStr = nowDateTimeStr();

    for (const inc of uniqueIncoming) {
      const hasOwn = (k) => Object.prototype.hasOwnProperty.call(inc, k) && inc[k] !== undefined;
      const rawIp = hasOwn('lastLoginIp') ? String(inc.lastLoginIp || '').trim() : '';
      const geoLabel = rawIp ? (geoMap[rawIp] || geoMap[rawIp.split(',')[0].trim()] || '') : '';
      if (existingMap.has(inc.phone)) {
        const cur = existingMap.get(inc.phone);
        stats.updated++;
        if (cur.id || cur.name || cur.note) stats.preservedProfiles++;

        // 100% preserve existing non-empty id / name / note & 📌/📍 existing regions
        if (!cur.id && hasOwn('id') && inc.id) cur.id = inc.id;
        if (!cur.name && hasOwn('name') && inc.name) cur.name = inc.name;
        const regInfo = getNodeRegionInfo(cur.note || '');
        const hadLockedRegion = regInfo.locked;
        const hadAnyRegion = !!regInfo.region;
        if (rawIp || geoLabel) {
          if (hadLockedRegion) {
            stats.geoLockedProtected++;
            stats.geoExistingProtected++;
          } else if (protectExistingRegion && hadAnyRegion) {
            stats.geoExistingProtected++;
          } else if (geoLabel) {
            stats.geoTagged++;
          }
        }
        cur.note = mergeNoteWithIpRegionJs(
          cur.note || '',
          hasOwn('note') ? (inc.note || '') : '',
          geoLabel,
          { protectExistingRegion }
        );

        // Preserve existing non-empty regTime; update firstDeposit/lastLogin only if incoming non-empty
        if (!cur.regTime && hasOwn('regTime') && inc.regTime) cur.regTime = inc.regTime;
        if (hasOwn('firstDepositTime') && inc.firstDepositTime) cur.firstDepositTime = inc.firstDepositTime;
        if (hasOwn('lastLoginTime') && inc.lastLoginTime) cur.lastLoginTime = inc.lastLoginTime;

        // Update ONLY present money keys (partial CSV never zeroes omitted cols!)
        for (const mk of MONEY_KEYS) {
          if (hasOwn(mk)) cur[mk] = round2(inc[mk]);
        }
        cur.cashflow = calcCashflow(cur.deposit, cur.actualWithdraw);

        if (!preserveManualParent && hasOwn('parent')) {
          const proposed = inc.parent === UNASSIGNED_ROOT ? '' : (inc.parent || '');
          if (proposed !== (cur.parent || '')) {
            pendingParents.push({ rec: cur, oldParent: cur.parent || '', proposed, isNew: false });
          }
        }
      } else {
        const proposedParent = hasOwn('parent') ? (inc.parent === UNASSIGNED_ROOT ? '' : (inc.parent || '')) : '';
        if (geoLabel) stats.geoTagged++;
        const initNote = mergeNoteWithIpRegionJs('', hasOwn('note') ? (inc.note || '') : '', geoLabel, { protectExistingRegion: false });
        const rec = {
          phone: inc.phone,
          parent: '',
          id: hasOwn('id') ? (inc.id || '') : '',
          name: hasOwn('name') ? (inc.name || '') : '',
          regTime: (hasOwn('regTime') && inc.regTime) ? inc.regTime : nowStr,
          deposit: hasOwn('deposit') ? round2(inc.deposit) : 0,
          actualWithdraw: hasOwn('actualWithdraw') ? round2(inc.actualWithdraw) : 0,
          cashflow: 0,
          balance: hasOwn('balance') ? round2(inc.balance) : 0,
          basePosition: hasOwn('basePosition') ? round2(inc.basePosition) : 0,
          rawWithdraw: hasOwn('rawWithdraw') ? round2(inc.rawWithdraw) : 0,
          totalAssets: hasOwn('totalAssets') ? round2(inc.totalAssets) : 0,
          note: initNote,
          firstDepositTime: hasOwn('firstDepositTime') ? (inc.firstDepositTime || '') : '',
          lastLoginTime: hasOwn('lastLoginTime') ? (inc.lastLoginTime || '') : '',
          topAgency: '',
          depth: 1,
          directCount: 0,
          fullPath: ''
        };
        rec.cashflow = calcCashflow(rec.deposit, rec.actualWithdraw);
        cloned.push(rec);
        existingMap.set(rec.phone, rec);
        workingParentMap.set(rec.phone, '');
        addedPhoneSet.add(rec.phone);
        stats.added++;
        if (proposedParent) {
          pendingParents.push({ rec, oldParent: '', proposed: proposedParent, isNew: true });
        }
      }
    }

    // Bounded fixed-point cycle-safe parent resolver (parity with Code.gs:976-995)
    let queue = pendingParents;
    while (queue.length > 0) {
      let applied = 0;
      const deferred = [];
      for (const item of queue) {
        if (!wouldCreateCycle(workingParentMap, item.rec.phone, item.proposed)) {
          item.rec.parent = item.proposed;
          workingParentMap.set(item.rec.phone, item.proposed);
          if (!item.isNew) {
            stats.parentUpdated++;
            parentChanges.push({
              phone: item.rec.phone,
              oldParent: item.oldParent || UNASSIGNED_ROOT,
              newParent: item.proposed || UNASSIGNED_ROOT
            });
          }
          applied++;
        } else {
          deferred.push(item);
        }
      }
      if (applied === 0) {
        stats.skippedCycles += deferred.length;
        break;
      }
      queue = deferred;
    }

    enrichTopology(cloned);
    const addedBranches = [];
    const newRootNameSet = new Set();
    for (const r of cloned) {
      if (!addedPhoneSet.has(r.phone)) continue;
      const isNewRoot = !!(r.topAgency && !existingRoots.has(r.topAgency));
      if (isNewRoot) newRootNameSet.add(r.topAgency);
      addedBranches.push({
        phone: r.phone,
        parent: r.parent || UNASSIGNED_ROOT,
        topAgency: r.topAgency || UNASSIGNED_ROOT,
        depth: r.depth || 1,
        deposit: r.deposit || 0,
        region: getNodeRegionInfo(r.note || '').region || '',
        isNewRoot,
        isCascadedChild: addedPhoneSet.has(r.parent)
      });
    }
    return {
      records: cloned,
      stats,
      incomingRows: uniqueIncoming,
      addedBranches,
      parentChanges,
      newRootNames: Array.from(newRootNameSet)
    };
  }

  /* =========================================================================
   * 4. Application State & Dual-Runtime Persistence / GAS RPC Adapter
   * ========================================================================= */
  const APP_MODE = window.__APP_MODE__ || window.__RUNTIME_MODE__ || 'artifact';
  const IS_WEB_SERVER = !!(typeof window !== 'undefined' && window.__WEB_SERVER_MODE__);
  const IS_WEB_ROLE = (typeof window !== 'undefined' && window.__WEB_ROLE__) ? String(window.__WEB_ROLE__) : (IS_WEB_SERVER ? 'admin' : '');
  const IS_WEB_READONLY = !!(typeof window !== 'undefined' && window.__WEB_READONLY__);

  const state = {
    mode: APP_MODE,
    records: [],
    metrics: null,
    activeView: 'tree',          // 'tree' | 'radar' | 'region-radar' | 'outline'
    activeLens: 'full',          // 'full' | 'growth' | 'cashflow' | 'stagnation'
    stagnantThreshold: 60,       // 14 | 30 | 60 | 90
    cardDensity: 'mindmap',      // 'mindmap' | 'full' | 'compact'
    agencyFilter: 'ALL',
    tagFilter: 'ALL',            // 'ALL' | 'ANY_TAG' | 'SUSPECT_VPN' | 'TAG:<label>' | 'PROV:<prov>' | 'CITY:<reg>'
    rainbowBranches: true,
    focusRootPhone: null,
    expandedSet: new Set(),      // stores rootName (for L0) or member phone (for L1..L11)
    currentLevel: 12,
    selectedPhone: null,
    selectedKey: null,
    selectedIsRoot: false,
    multiSelectedPhones: new Set(),
    cutBranchPhones: [],         // minimal independent roots waiting for Ctrl+V
    draftNode: null,             // { parentKey, parentIsRoot, mode: 'child'|'sibling' }
    drawerPhone: null,
    drawerCustomTags: [],
    drawerTagColor: 'blue',
    inlineEdit: null,            // { phone, tags: [...], color: 'blue', origNote, origSnapshot }
    ctxMenuTarget: null,
    ctxTagColor: 'blue',
    dragSession: null,
    minimapOpen: typeof window !== 'undefined' ? (window.innerWidth >= 900) : true,
    deleteModalBatchPhones: null, // null = single mode, Array<string> = batch multi-select mode
    regionRadar: {
      granularity: 'province',   // 'province' | 'city'
      sortBy: 'power',           // 'power' | 'paidNew30d' | 'cashflow' | 'members' | 'deposit'
      selectedKeys: [],          // up to 5 region keys overlaid on spider radar
      drillKey: '',
      vpnTab: 'overseas'         // 'overseas' | 'diffparent' | 'empty'
    },
    highlightedLineage: new Set(),
    drawerMode: 'edit',          // 'edit' | 'add'
    isDrawerOpen: false,
    isDrawerDirty: false,
    drawerSessionSeq: 0,
    drawerOpenSeq: 0,
    radarSelectedAgency: '',
    radarDrillFilter: 'all',     // 'all' | 'l1' | 'l2'
    radarStagTab: 'dormant',     // 'dormant' | 'lying' | 'bleeder'
    outlineExpanded: new Set(),
    outlineSearch: '',
    outlineSortCol: 'default',
    outlineSortDir: 'desc',
    outlineInlineEditPhone: null,
    outlineInlineSeq: 0,
    viewport: { tx: 24, ty: 20, scale: 1.0 },
    lastLayout: null,
    renderedNodeCount: null,
    cullAnchor: { tx: 0, ty: 0, scale: 1 },
    cullRaf: 0,
    mergeParsed: null,
    mergeParseSeq: 0,
    pendingDropFile: null,
    newBranchNav: { items: [], index: -1 },
    batchProfileSeq: 0,
    initialRecordsCount: 0,
    // Desktop EXE document & update state
    docFilePath: '',
    docFileName: '空白工作区',
    isDocDirty: false,
    isSelfUpdating: false,
    appVersion: (typeof window !== 'undefined' && window.__APP_VERSION__) ? String(window.__APP_VERSION__) : 'v1.2.5',
    ghAppUpdate: null,
    ghDataUpdate: null,
    pendingGhMerge: null,
    bgUpdateTimer: null,
    updProgressTimer: null,
    // v3/v4 Unlimited Zoom / LOD, 50-step Branch-Scoped Undo/Redo & Real-Time Collab state
    lodMode: 'detail',           // 'detail' | 'overview'
    undoStack: [],
    redoStack: [],
    flashPhones: new Map(),      // phone -> expireTsMs
    flashTimer: null,
    collab: {
      active: false,
      mode: '',                  // '' | 'gsheet' | 'lan' | 'web_server'
      url: '',
      key: '',
      nickname: '',
      clientId: 'cli_' + Math.random().toString(36).slice(2, 10) + '_' + Date.now().toString(36),
      version: 0,
      onlineUsers: [],
      eventSource: null,
      pollTimer: null,
      heartbeatInFlight: false,
      supportsShare: false,
      isAdmin: false,
      isReadOnly: IS_WEB_READONLY,
      lastMirrorTs: 0,
      shareInfo: null
    },
    // Apps Script runtime state
    version: null,
    lastPollRowCount: null,
    lastPollLogRows: null,
    spreadsheetUrl: '',
    currentUser: '',
    isSaving: false,
    mutationEpoch: 0,
    peerPollTimer: null,
    toastTimer: null
  };

  const MIN_ZOOM = 0.015;
  const MAX_ZOOM = 8.0;
  const LOD_OVERVIEW_THRESHOLD = 0.08;
  const LOD_SUMMARY_THRESHOLD = 0.28;
  const LOD_THRESHOLD = LOD_OVERVIEW_THRESHOLD;
  const MAX_UNDO_STEPS = 50;

  function getLodModeForScale(scale) {
    if (scale < LOD_OVERVIEW_THRESHOLD) return 'overview';
    if (scale < LOD_SUMMARY_THRESHOLD) return 'summary';
    return 'detail';
  }

  /* v4 Topology, Subtree Pruning & Tag/Region Filter Helpers */
  function collectSubtreePhones(rootPhones) {
    const kidsByP = new Map();
    for (const r of state.records) {
      if (r.phone && r.parent) {
        if (!kidsByP.has(r.parent)) kidsByP.set(r.parent, []);
        kidsByP.get(r.parent).push(r.phone);
      }
    }
    const out = new Set();
    const queue = [];
    for (const rp of (rootPhones || [])) {
      if (rp && !out.has(rp)) {
        out.add(rp);
        queue.push(rp);
      }
    }
    while (queue.length > 0) {
      const cur = queue.shift();
      const kids = kidsByP.get(cur) || [];
      for (const kp of kids) {
        if (!out.has(kp)) {
          out.add(kp);
          queue.push(kp);
        }
      }
    }
    return out;
  }

  function pruneSubtreeRoots(phones) {
    const set = new Set((phones || []).filter((p) => p && state.metrics && state.metrics.byPhone[p]));
    const parentOf = new Map();
    for (const r of state.records) {
      if (r.phone) parentOf.set(r.phone, r.parent || '');
    }
    const roots = [];
    for (const p of set) {
      let cur = parentOf.get(p) || '';
      let hasAncInSet = false;
      const seen = new Set([p]);
      while (cur && !seen.has(cur)) {
        seen.add(cur);
        if (set.has(cur)) { hasAncInSet = true; break; }
        cur = parentOf.get(cur) || '';
      }
      if (!hasAncInSet) roots.push(p);
    }
    return roots;
  }

  function wouldCreateCycleLocal(records, childPhone, newParent) {
    if (!newParent) return false;
    if (childPhone === newParent) return true;
    const parentOf = new Map();
    for (const r of records) {
      if (r.phone) parentOf.set(r.phone, r.parent || '');
    }
    parentOf.set(childPhone, newParent);
    let cur = newParent;
    const seen = new Set([childPhone]);
    while (cur) {
      if (seen.has(cur)) return true;
      seen.add(cur);
      cur = parentOf.get(cur) || '';
    }
    return false;
  }

  function collectAllTagsAndRegions(records) {
    const customTags = new Map(); // label -> { color, count }
    const provinces = new Map();  // prov -> count
    const cities = new Map();     // reg -> count
    let anyTagCount = 0;
    let suspectVpnCount = 0;
    const byPhone = new Map();
    for (const r of (records || [])) {
      if (r.phone) byPhone.set(r.phone, r);
    }
    for (const r of (records || [])) {
      const regInfo = getNodeRegionInfo(r.note);
      const nonReg = getNonRegionTags(r.note);
      if (nonReg.length > 0) anyTagCount++;
      for (const t of nonReg) {
        const prev = customTags.get(t.label);
        if (prev) prev.count++;
        else customTags.set(t.label, { color: t.color, count: 1 });
      }
      if (regInfo.region) {
        provinces.set(regInfo.province, (provinces.get(regInfo.province) || 0) + 1);
        cities.set(regInfo.region, (cities.get(regInfo.region) || 0) + 1);
        if (!regInfo.locked && regInfo.isOverseas) suspectVpnCount++;
      }
    }
    return { customTags, provinces, cities, anyTagCount, suspectVpnCount };
  }

  function recordMatchesTagFilter(rec, filterVal) {
    if (!filterVal || filterVal === 'ALL') return true;
    if (!rec) return false;
    const regInfo = getNodeRegionInfo(rec.note);
    const nonReg = getNonRegionTags(rec.note);
    if (filterVal === 'ANY_TAG') return nonReg.length > 0;
    if (filterVal === 'SUSPECT_VPN') return !regInfo.locked && regInfo.isOverseas;
    if (filterVal === 'EMPTY_REGION') return !regInfo.region;
    if (filterVal.startsWith('TAG:')) {
      const target = filterVal.slice(4);
      return nonReg.some((t) => t.label === target);
    }
    if (filterVal.startsWith('PROV:')) {
      const target = filterVal.slice(5);
      return regInfo.province === target;
    }
    if (filterVal.startsWith('CITY:')) {
      const target = filterVal.slice(5);
      return regInfo.region === target;
    }
    return true;
  }

  function refreshTagFilterSelect() {
    const sel = document.getElementById('tag-filter');
    if (!sel) return;
    const agg = collectAllTagsAndRegions(state.records);
    const curVal = state.tagFilter || 'ALL';
    const html = ['<option value="ALL">🏷️ 全部地区与标签</option>'];

    // Group 1: Custom & preset tags + VPN shortcut
    const g1 = [];
    if (agg.anyTagCount > 0) g1.push('<option value="ANY_TAG">🏷️ 全部已贴业务标签 (' + agg.anyTagCount + ')</option>');
    if (agg.suspectVpnCount > 0) g1.push('<option value="SUSPECT_VPN">🛡️ 疑似 VPN / 海外未锁定 (' + agg.suspectVpnCount + ')</option>');
    const sortedTags = Array.from(agg.customTags.entries()).sort((a, b) => b[1].count - a[1].count);
    for (const [lbl, info] of sortedTags) {
      g1.push('<option value="TAG:' + escHtml(lbl) + '">🏷️ ' + escHtml(lbl) + ' (' + info.count + ')</option>');
    }
    if (g1.length > 0) html.push('<optgroup label="🏷️ 快捷与自定义标签">' + g1.join('') + '</optgroup>');

    // Group 2: Provinces / Countries
    const sortedProvs = Array.from(agg.provinces.entries()).sort((a, b) => b[1] - a[1]);
    if (sortedProvs.length > 0) {
      html.push('<optgroup label="📍 按省份 / 国家筛选">' +
        sortedProvs.map(([p, c]) => '<option value="PROV:' + escHtml(p) + '">📍 ' + escHtml(p) + ' (全部 · ' + c + '人)</option>').join('') +
        '<option value="EMPTY_REGION">❓ 未标注地区</option></optgroup>');
    }

    // Group 3: Specific Cities (top 40)
    const sortedCities = Array.from(agg.cities.entries()).sort((a, b) => b[1] - a[1]).slice(0, 40);
    if (sortedCities.length > 0) {
      html.push('<optgroup label="🏙️ 按具体城市筛选">' +
        sortedCities.map(([ct, c]) => '<option value="CITY:' + escHtml(ct) + '">🏙️ ' + escHtml(ct) + ' (' + c + '人)</option>').join('') +
        '</optgroup>');
    }

    sel.innerHTML = html.join('');
    const valid = Array.from(sel.options).some((o) => o.value === curVal);
    sel.value = valid ? curVal : 'ALL';
    if (!valid) state.tagFilter = 'ALL';
  }

  function getGasRun() {
    return window.google && window.google.script && window.google.script.run ? window.google.script.run : null;
  }

  function callGas(method, ...args) {
    return new Promise((resolve, reject) => {
      const runner = getGasRun();
      if (!runner || typeof runner.withSuccessHandler !== 'function') {
        reject({ ok: false, errorCode: 'GAS_UNAVAILABLE', message: '未检测到 Google Apps Script 运行环境' });
        return;
      }
      try {
        runner
          .withSuccessHandler((res) => resolve(res))
          .withFailureHandler((err) => reject({
            ok: false,
            errorCode: 'INTERNAL_ERROR',
            message: err && err.message ? String(err.message) : String(err || '服务端调用失败')
          }))[method](...args);
      } catch (ex) {
        reject({ ok: false, errorCode: 'INTERNAL_ERROR', message: String(ex && ex.message || ex) });
      }
    });
  }

  async function desktopApi(path, bodyObj) {
    const opts = bodyObj !== undefined
      ? { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(bodyObj) }
      : { method: 'GET', credentials: 'same-origin' };
    const resp = await window.fetch(path, opts);
    if (IS_WEB_SERVER && resp.status === 401) {
      showToast('登录会话已失效，正在返回登录页…', true);
      window.setTimeout(() => { window.location.replace('/'); }, 450);
      return { ok: false, unauthorized: true, message: '登录会话已失效' };
    }
    const data = await resp.json();
    return data;
  }

  function markDocDirty(dirty, fileName, filePath) {
    if (IS_WEB_SERVER) {
      state.isDocDirty = false;
      state.docFileName = fileName || '云端权威主库';
      state.docFilePath = '';
      const dot = document.getElementById('doc-dirty-dot');
      if (dot) dot.classList.add('hidden');
      document.title = '云端实时工作台 - 会员层级树状图 (' + state.appVersion + ')';
      return;
    }
    state.isDocDirty = !!dirty;
    if (!state.isDocDirty) {
      const rb = document.getElementById('pending-recovery-banner');
      if (rb) rb.classList.add('hidden');
    }
    if (fileName !== undefined) state.docFileName = fileName || '空白工作区';
    if (filePath !== undefined) state.docFilePath = filePath || '';
    const badge = document.getElementById('doc-filename-badge');
    const dot = document.getElementById('doc-dirty-dot');
    if (badge) {
      if (state.collab && state.collab.active) {
        badge.textContent = state.docFilePath ? state.docFileName : '实时协作房间';
      } else {
        badge.textContent = state.docFilePath
          ? state.docFileName
          : (state.records.length > 0 ? (state.docFileName + '（未保存）') : '空白工作区');
      }
      badge.title = state.docFilePath || '点击「保存」或「另存为」保存为本地 Excel / JSON 文件';
    }
    if (dot) dot.classList.toggle('hidden', !state.isDocDirty);
    if (state.mode === 'desktop_exe') {
      document.title = (state.isDocDirty ? '● ' : '') + state.docFileName + ' - 会员层级树状图 (' + state.appVersion + ')';
      try {
        window.fetch('/api/dirty', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ dirty: state.isDocDirty, fileName: state.docFileName })
        }).catch(() => {});
      } catch (_e) {}
    }
  }

  /* =========================================================================
   * 4B. 50-Step Branch-Scoped Undo / Redo Engine (Multi-User Safe)
   * ========================================================================= */
  function cloneRecord(r) {
    return {
      phone: String(r.phone || ''),
      parent: String(r.parent || ''),
      id: String(r.id || ''),
      name: String(r.name || ''),
      regTime: String(r.regTime || ''),
      deposit: round2(r.deposit || 0),
      actualWithdraw: round2(r.actualWithdraw || 0),
      balance: round2(r.balance || 0),
      basePosition: round2(r.basePosition || 0),
      rawWithdraw: round2(r.rawWithdraw || 0),
      totalAssets: round2(r.totalAssets || 0),
      note: String(r.note || ''),
      firstDepositTime: String(r.firstDepositTime || ''),
      lastLoginTime: String(r.lastLoginTime || '')
    };
  }

  function recordsEqualCanonical(a, b) {
    if (!a || !b) return false;
    return (
      String(a.phone || '') === String(b.phone || '') &&
      String(a.parent || '') === String(b.parent || '') &&
      String(a.id || '') === String(b.id || '') &&
      String(a.name || '') === String(b.name || '') &&
      String(a.regTime || '') === String(b.regTime || '') &&
      String(a.note || '') === String(b.note || '') &&
      String(a.firstDepositTime || '') === String(b.firstDepositTime || '') &&
      String(a.lastLoginTime || '') === String(b.lastLoginTime || '') &&
      toCents(a.deposit) === toCents(b.deposit) &&
      toCents(a.actualWithdraw) === toCents(b.actualWithdraw) &&
      toCents(a.balance) === toCents(b.balance) &&
      toCents(a.basePosition) === toCents(b.basePosition) &&
      toCents(a.rawWithdraw) === toCents(b.rawWithdraw) &&
      toCents(a.totalAssets) === toCents(b.totalAssets)
    );
  }

  function diffAffectedRecords(prevRecords, nextRecords) {
    const prevMap = new Map();
    for (const r of (prevRecords || [])) {
      if (r && r.phone && !prevMap.has(r.phone)) prevMap.set(r.phone, cloneRecord(r));
    }
    const nextMap = new Map();
    for (const r of (nextRecords || [])) {
      if (r && r.phone && !nextMap.has(r.phone)) nextMap.set(r.phone, cloneRecord(r));
    }
    const undoUpsert = [];
    const undoDelete = [];
    const redoUpsert = [];
    const redoDelete = [];
    const allPhones = new Set([...prevMap.keys(), ...nextMap.keys()]);
    for (const ph of allPhones) {
      const p = prevMap.get(ph);
      const n = nextMap.get(ph);
      if (p && !n) {
        undoUpsert.push(p);
        redoDelete.push(ph);
      } else if (!p && n) {
        undoDelete.push(ph);
        redoUpsert.push(n);
      } else if (p && n && !recordsEqualCanonical(p, n)) {
        undoUpsert.push(p);
        redoUpsert.push(n);
      }
    }
    return { undoUpsert, undoDelete, redoUpsert, redoDelete };
  }

  function syncUndoRedoButtons() {
    const uBtn = document.getElementById('btn-undo');
    const rBtn = document.getElementById('btn-redo');
    const uLen = state.undoStack.length;
    const rLen = state.redoStack.length;
    if (uBtn) {
      uBtn.disabled = uLen === 0;
      uBtn.textContent = uLen > 0 ? ('↩️ 撤销 (' + uLen + ')') : '↩️ 撤销';
      uBtn.title = uLen > 0 ? ('撤销：' + state.undoStack[uLen - 1].label + ' (Ctrl+Z)') : '撤销上一步 (Ctrl+Z)';
    }
    if (rBtn) {
      rBtn.disabled = rLen === 0;
      rBtn.textContent = rLen > 0 ? ('↪️ 重做 (' + rLen + ')') : '↪️ 重做';
      rBtn.title = rLen > 0 ? ('重做：' + state.redoStack[rLen - 1].label + ' (Ctrl+Y)') : '重做 (Ctrl+Y)';
    }
  }

  function pushUndoEntry(label, prevRecords, nextRecords, focusAfterUndo, focusAfterRedo) {
    const diff = diffAffectedRecords(prevRecords, nextRecords);
    if (!diff.undoUpsert.length && !diff.undoDelete.length) return;
    state.undoStack.push({
      label: label || '编辑操作',
      undoUpsert: diff.undoUpsert,
      undoDelete: diff.undoDelete,
      redoUpsert: diff.redoUpsert,
      redoDelete: diff.redoDelete,
      focusAfterUndo: focusAfterUndo || null,
      focusAfterRedo: focusAfterRedo || null
    });
    if (state.undoStack.length > MAX_UNDO_STEPS) {
      state.undoStack.shift();
    }
    state.redoStack = [];
    syncUndoRedoButtons();
  }

  function applyLocalPatch(upsertRecords, deletePhones) {
    const delSet = new Set((deletePhones || []).map((p) => String(p || '').trim()).filter(Boolean));
    const upMap = new Map();
    for (const u of (upsertRecords || [])) {
      const c = cloneRecord(u);
      if (c.phone) {
        delSet.delete(c.phone);
        upMap.set(c.phone, c);
      }
    }
    const next = [];
    const seen = new Set();
    for (const cur of state.records) {
      if (delSet.has(cur.phone)) continue;
      if (upMap.has(cur.phone)) {
        next.push(upMap.get(cur.phone));
        seen.add(cur.phone);
      } else {
        next.push(cur);
        seen.add(cur.phone);
      }
    }
    for (const [ph, rec] of upMap.entries()) {
      if (!seen.has(ph)) {
        next.push(rec);
        seen.add(ph);
      }
    }
    state.records = normalizeIncomingRecords(next);
  }

  async function applyHistoryPatch(upsertRecords, deletePhones, opLabel, focusPhone) {
    if (state.mode === 'desktop_exe' && state.collab.active) {
      const res = await collabDispatchMutation('restorePatch', {
        upsertRecords,
        deletePhones,
        opLabel
      });
      if (!res || !res.ok) {
        showToast('同步撤销/重做失败：' + (res && res.message ? res.message : '未知错误'), true);
        return false;
      }
      if (res.version) state.collab.version = Number(res.version) || state.collab.version;
      applyLocalPatch(upsertRecords, deletePhones);
      markDocDirty(true);
      recomputeAndRenderAll();
    } else if (state.mode === 'apps_script' && getGasRun()) {
      const res = await callGas('restorePatch', { upsertRecords, deletePhones, opLabel });
      if (!res || !res.ok) {
        showToast('云端撤销/重做失败：' + (res && res.message ? res.message : '未知错误'), true);
        return false;
      }
      applyServerRecords(res.records, res.version);
    } else {
      applyLocalPatch(upsertRecords, deletePhones);
      saveArtifactLocalStorage();
      recomputeAndRenderAll();
    }

    if (focusPhone && state.metrics && state.metrics.byPhone[focusPhone]) {
      const anc = getAncestorPhones(focusPhone);
      const fm = state.metrics.byPhone[focusPhone];
      state.expandedSet.add(fm.topAgency);
      for (const ap of anc) state.expandedSet.add(ap);
      state.selectedPhone = focusPhone;
      state.selectedKey = focusPhone;
      state.selectedIsRoot = false;
      state.highlightedLineage = new Set([fm.topAgency, ...anc, focusPhone]);
      if (state.activeView === 'tree') renderTreeSvg(true);
    }
    return true;
  }

  async function performUndo() {
    if (state.isSaving || state.undoStack.length === 0) return false;
    const entry = state.undoStack.pop();
    state.isSaving = true;
    try {
      const ok = await applyHistoryPatch(entry.undoUpsert, entry.undoDelete, '撤销：' + entry.label, entry.focusAfterUndo);
      if (ok) {
        state.redoStack.push(entry);
        syncUndoRedoButtons();
        showToast('↩️ 已撤销：' + entry.label);
        return true;
      }
      state.undoStack.push(entry);
      syncUndoRedoButtons();
      return false;
    } catch (err) {
      state.undoStack.push(entry);
      syncUndoRedoButtons();
      showToast('撤销异常：' + (err && err.message ? err.message : err), true);
      return false;
    } finally {
      state.isSaving = false;
    }
  }

  async function performRedo() {
    if (state.isSaving || state.redoStack.length === 0) return false;
    const entry = state.redoStack.pop();
    state.isSaving = true;
    try {
      const ok = await applyHistoryPatch(entry.redoUpsert, entry.redoDelete, '重做：' + entry.label, entry.focusAfterRedo);
      if (ok) {
        state.undoStack.push(entry);
        syncUndoRedoButtons();
        showToast('↪️ 已重做：' + entry.label);
        return true;
      }
      state.redoStack.push(entry);
      syncUndoRedoButtons();
      return false;
    } catch (err) {
      state.redoStack.push(entry);
      syncUndoRedoButtons();
      showToast('重做异常：' + (err && err.message ? err.message : err), true);
      return false;
    } finally {
      state.isSaving = false;
    }
  }

  /* =========================================================================
   * 4C. Multi-User Real-Time Collaboration Client (Google Sheets 3s + Go SSE 50ms)
   * ========================================================================= */
  function encodeCollabInviteCode(obj) {
    try {
      const json = JSON.stringify({ m: obj.mode, u: obj.url, k: obj.key });
      const bytes = new TextEncoder().encode(json);
      let bin = '';
      for (const b of bytes) bin += String.fromCharCode(b);
      return 'MHT-ROOM-' + window.btoa(bin).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
    } catch (_e) {
      return '';
    }
  }

  function decodeCollabInviteCode(raw) {
    const s = String(raw || '').trim();
    if (!s.startsWith('MHT-ROOM-')) return null;
    try {
      let b64 = s.slice('MHT-ROOM-'.length).replace(/-/g, '+').replace(/_/g, '/');
      while (b64.length % 4) b64 += '=';
      const bin = window.atob(b64);
      const bytes = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
      const parsed = JSON.parse(new TextDecoder().decode(bytes));
      if (!parsed || !parsed.m || !parsed.u) return null;
      return { mode: String(parsed.m), url: String(parsed.u), key: String(parsed.k || '') };
    } catch (_e) {
      return null;
    }
  }

  function getEditingPeersByPhone() {
    const map = new Map();
    if (!state.collab.active || !Array.isArray(state.collab.onlineUsers)) return map;
    for (const u of state.collab.onlineUsers) {
      if (!u || !u.activePhone || u.clientId === state.collab.clientId) continue;
      if (!map.has(u.activePhone)) map.set(u.activePhone, []);
      map.get(u.activePhone).push(u.nickname || '同事');
    }
    return map;
  }

  function flashRemotePhones(phones) {
    const exp = Date.now() + 1850;
    let added = false;
    for (const ph of (phones || [])) {
      if (ph) {
        state.flashPhones.set(String(ph), exp);
        added = true;
      }
    }
    if (!added) return;
    if (state.flashTimer) window.clearTimeout(state.flashTimer);
    state.flashTimer = window.setTimeout(() => {
      const now = Date.now();
      for (const [k, v] of state.flashPhones.entries()) {
        if (v <= now) state.flashPhones.delete(k);
      }
      if (state.activeView === 'tree') renderTreeSvg(false);
    }, 1950);
  }

  function isReadOnlySession() {
    return !!(IS_WEB_READONLY || (state.collab && state.collab.active && state.collab.isReadOnly));
  }

  function guardWritable(actionLabel) {
    if (isReadOnlySession()) {
      showToast('👁️ 当前为仅查看只读链接，禁止' + (actionLabel || '修改数据'), true);
      return false;
    }
    return true;
  }

  function applyReadOnlyUiState() {
    const ro = isReadOnlySession();
    const roBadge = document.getElementById('web-readonly-badge');
    if (roBadge) {
      roBadge.textContent = '👁️ 仅查看只读模式 · 50ms 实时跟随';
      roBadge.classList.toggle('hidden', !ro);
    }
    const webBadge = document.getElementById('web-server-badge');
    if (webBadge && IS_WEB_SERVER) {
      webBadge.classList.toggle('hidden', ro);
    }
    const writeControlIds = [
      'btn-topbar-import-backend', 'btn-add-member', 'btn-open-merge',
      'btn-open-batch-profile', 'btn-export-csv',
      'btn-undo', 'btn-redo', 'btn-paste-branch',
      'btn-batch-reparent', 'btn-batch-tag', 'btn-batch-lock-region', 'btn-batch-delete',
      'btn-drawer-save', 'btn-drawer-delete', 'btn-drawer-add-child'
    ];
    for (const id of writeControlIds) {
      const el = document.getElementById(id);
      if (el) el.classList.toggle('hidden', ro);
    }
    if (IS_WEB_SERVER) {
      const adminOrEditOnlyWebIds = ['btn-web-download-xlsx', 'btn-web-backups', 'btn-web-copy-invite'];
      for (const id of adminOrEditOnlyWebIds) {
        const el = document.getElementById(id);
        if (el) el.classList.toggle('hidden', ro);
      }
    }
    const shareBtn = document.getElementById('btn-share-collab-link');
    if (shareBtn && IS_WEB_SERVER) {
      shareBtn.textContent = ro ? '🔗 分享只读链接' : '🔗 分享链接';
    }
  }

  function syncWebNicknameButton() {
    const btn = document.getElementById('btn-web-change-nick');
    if (!btn) return;
    if (IS_WEB_SERVER) {
      btn.classList.remove('hidden');
      const nick = state.collab.nickname || (window.__WEB_NICKNAME__ || '协作成员');
      btn.textContent = '👤 ' + nick + ' ✎';
    } else {
      btn.classList.add('hidden');
    }
  }

  function mirrorCloudSnapshotToLocal(records, force) {
    if (state.mode !== 'desktop_exe' || IS_WEB_SERVER) return;
    if (!Array.isArray(records) || records.length === 0) return;
    const now = Date.now();
    if (!force && (now - (state.collab.lastMirrorTs || 0)) < 4000) return;
    state.collab.lastMirrorTs = now;
    desktopApi('/api/doc/mirror-cloud', { records }).catch(() => {});
  }

  function handleShareSessionRevoked() {
    collabDisconnect(true);
    if (IS_WEB_SERVER) {
      showToast('🔒 管理员已重置或暂停此分享链接，请向管理员获取最新链接', true);
      window.setTimeout(() => { window.location.replace('/'); }, 1400);
    } else {
      showToast('🔒 该分享链接已被管理员重置或暂停，已切换回本地模式（请重新粘贴最新链接）', true);
    }
  }

  function renderCollabPresenceUi() {
    const pill = document.getElementById('collab-presence-pill');
    const stEl = document.getElementById('collab-modal-status');
    const listEl = document.getElementById('collab-online-list');
    const shareModalBtn = document.getElementById('btn-collab-open-share');
    const copyBtn = document.getElementById('btn-collab-copy-invite');
    const discBtn = document.getElementById('btn-collab-disconnect');
    const invDisp = document.getElementById('collab-invite-display');
    const active = state.collab.active;
    const users = Array.isArray(state.collab.onlineUsers) ? state.collab.onlineUsers : [];
    const count = Math.max(active ? 1 : 0, users.length);
    const names = users.map((u) => (u.nickname || '协作成员') + (u.activePhone ? ('[' + u.activePhone.slice(-4) + ']') : ''));
    const shortNames = users.map((u) => u.nickname || '协作成员');

    if (pill) {
      if (active) {
        pill.classList.remove('hidden');
        pill.setAttribute('data-online-count', String(count));
        const suffix = shortNames.length ? ('：' + shortNames.slice(0, 3).join('、') + (shortNames.length > 3 ? '…' : '')) : '';
        const prefix = isReadOnlySession() ? '👁️ 只读同步中 · ' : '🟢 实时同步中 · ';
        pill.textContent = prefix + count + '人在线' + suffix;
        const modeDesc = state.collab.mode === 'web_server'
          ? '云端主库 50ms SSE'
          : (state.collab.mode === 'lan' ? (state.collab.supportsShare ? '专属云服务器 50ms SSE' : '局域网 50ms SSE') : 'Google Sheets 云端 3秒同步');
        pill.title = '当前房间（' + modeDesc + ' · v' + state.collab.version + '）\n在线成员：' + (names.join('、') || state.collab.nickname);
      } else {
        pill.classList.add('hidden');
        pill.setAttribute('data-online-count', '0');
      }
    }
    if (stEl) {
      if (active) {
        const modeTxt = state.collab.mode === 'web_server'
          ? '云端服务器 50ms SSE 实时工作台'
          : (state.collab.mode === 'lan'
            ? (state.collab.supportsShare ? '专属云服务器 50ms 实时同步（' + state.collab.url + '）' : '局域网/自建 50ms SSE 房间')
            : 'Google Sheets 云端实时房间');
        stEl.textContent = (isReadOnlySession() ? '👁️ 只读连接 ' : '🟢 已连接 ') + modeTxt + '（v' + state.collab.version + ' · ' + count + ' 人在线）';
      } else {
        stEl.textContent = '⚪ 当前未加入协作房间（单机离线模式）';
      }
    }
    if (listEl) {
      listEl.textContent = active ? ('在线成员：' + (names.length ? names.join(' · ') : (state.collab.nickname || '我'))) : '';
    }
    if (shareModalBtn) shareModalBtn.classList.toggle('hidden', !(active && (state.collab.supportsShare || state.collab.mode === 'web_server')));
    if (copyBtn) copyBtn.classList.toggle('hidden', !active || isReadOnlySession());
    if (discBtn) discBtn.classList.toggle('hidden', !active);
    if (invDisp && active && state.collab.mode !== 'web_server' && !state.collab.supportsShare) {
      const code = encodeCollabInviteCode(state.collab);
      invDisp.textContent = '房间邀请码：' + code;
      invDisp.classList.remove('hidden');
    } else if (invDisp) {
      invDisp.classList.add('hidden');
    }
    syncWebNicknameButton();
    applyReadOnlyUiState();
  }

  async function notifyCollabActivePhone(activePhone) {
    if (!state.collab.active || state.mode !== 'desktop_exe') return;
    const ap = activePhone ? String(activePhone) : '';
    try {
      if (state.collab.mode === 'web_server') {
        await desktopApi('/collab/op', {
          action: 'heartbeat',
          clientId: state.collab.clientId,
          nickname: state.collab.nickname || '协作成员',
          activePhone: ap
        });
      } else if (state.collab.mode === 'lan') {
        await desktopApi('/api/collab/proxy-op', {
          serverUrl: state.collab.url,
          body: {
            action: 'heartbeat',
            key: state.collab.key,
            clientId: state.collab.clientId,
            nickname: state.collab.nickname,
            activePhone: ap
          }
        });
      } else if (state.collab.mode === 'gsheet') {
        await desktopApi('/api/gsheet/sync', {
          action: 'heartbeat',
          url: state.collab.url,
          syncKey: state.collab.key,
          clientId: state.collab.clientId,
          nickname: state.collab.nickname,
          activePhone: ap
        });
      }
    } catch (_e) {}
  }

  function applyRemoteCollabPayload(msg) {
    if (!msg) return;
    if (Array.isArray(msg.onlineUsers)) {
      state.collab.onlineUsers = msg.onlineUsers;
      renderCollabPresenceUi();
    }
    const incomingVer = Number(msg.version || 0);
    if (msg.clientId && msg.clientId === state.collab.clientId && incomingVer <= state.collab.version) {
      return;
    }
    if (incomingVer > state.collab.version) {
      state.collab.version = incomingVer;
    }
    const touchedPhones = [];
    if (msg.type === 'hello' || msg.type === 'full' || (Array.isArray(msg.records) && !Array.isArray(msg.upsertRecords))) {
      state.records = normalizeIncomingRecords(msg.records || []);
      if (msg.type === 'hello') {
        state.metrics = computeThreeLens(state.records, state.stagnantThreshold);
        initDefaultExpansion();
      }
    } else {
      const ups = Array.isArray(msg.upsertRecords) ? msg.upsertRecords : [];
      const dels = Array.isArray(msg.deletePhones) ? msg.deletePhones : [];
      for (const u of ups) { if (u && u.phone) touchedPhones.push(u.phone); }
      applyLocalPatch(ups, dels);
    }
    if (touchedPhones.length > 0) flashRemotePhones(touchedPhones);
    recomputeAndRenderAll();
    renderCollabPresenceUi();
    mirrorCloudSnapshotToLocal(state.records, msg.type === 'hello' || msg.type === 'full');
    if (msg.type === 'hello') {
      resetViewportToOrigin();
    } else if (msg.clientId !== state.collab.clientId) {
      const who = msg.operator || '同事';
      const what = msg.opLabel || '同步了修改';
      if (state.isDrawerDirty) {
        showToast('🔔 ' + who + '：' + what + '（已同步主图，您的编辑抽屉草稿已安全保留）');
      } else {
        showToast('🟢 ' + who + '：' + what);
      }
    }
  }

  async function collabDispatchMutation(action, extra) {
    if (isReadOnlySession()) {
      return { ok: false, errorCode: 'READ_ONLY', message: '当前为仅查看只读链接，禁止修改数据' };
    }
    const baseBody = Object.assign({
      action,
      key: state.collab.key,
      syncKey: state.collab.key,
      clientId: state.collab.clientId,
      nickname: state.collab.nickname || '协作成员',
      operator: state.collab.nickname || '协作成员',
      activePhone: state.isDrawerOpen && state.drawerPhone ? state.drawerPhone : (state.selectedPhone || '')
    }, extra || {});
    let res = { ok: false, message: '未连接到协作房间' };
    if (state.collab.mode === 'web_server') {
      res = await desktopApi('/collab/op', baseBody);
    } else if (state.collab.mode === 'lan') {
      res = await desktopApi('/api/collab/proxy-op', {
        serverUrl: state.collab.url,
        body: baseBody
      });
    } else if (state.collab.mode === 'gsheet') {
      res = await desktopApi('/api/gsheet/sync', Object.assign({
        url: state.collab.url,
        syncKey: state.collab.key
      }, baseBody));
    }
    if (res && res.ok && state.mode === 'desktop_exe' && !IS_WEB_SERVER && Array.isArray(res.records)) {
      mirrorCloudSnapshotToLocal(res.records, false);
    }
    return res;
  }

  function collabDisconnect(silent) {
    if (state.collab.eventSource) {
      try { state.collab.eventSource.close(); } catch (_e) {}
      state.collab.eventSource = null;
    }
    if (state.collab.pollTimer) {
      window.clearInterval(state.collab.pollTimer);
      state.collab.pollTimer = null;
    }
    state.collab.active = false;
    state.collab.mode = '';
    state.collab.onlineUsers = [];
    state.collab.supportsShare = false;
    state.collab.isAdmin = false;
    state.collab.isReadOnly = IS_WEB_READONLY;
    state.collab.shareInfo = null;
    renderCollabPresenceUi();
    if (state.activeView === 'tree') renderTreeSvg(false);
    if (!silent) {
      if (state.mode === 'desktop_exe' && !IS_WEB_SERVER) {
        desktopApi('/api/collab/config', { autoConnectDisabled: true }).catch(() => {});
      }
      showToast('已断开多人实时协作房间，回到单机模式');
    }
  }

  async function collabConnectWebServer(nickname) {
    const nick = String(nickname || '').trim() || '协作成员';
    collabDisconnect(true);
    const pullRes = await desktopApi('/collab/op', {
      action: 'pull',
      clientId: state.collab.clientId,
      nickname: nick
    });
    if (!pullRes || !pullRes.ok) {
      showToast('连接云端主库失败：' + (pullRes && pullRes.message ? pullRes.message : '请刷新重试'), true);
      return false;
    }
    state.collab.active = true;
    state.collab.mode = 'web_server';
    state.collab.url = window.location.origin;
    state.collab.key = '';
    state.collab.nickname = nick;
    state.collab.supportsShare = true;
    state.collab.isAdmin = !!pullRes.isAdmin || IS_WEB_ROLE === 'admin';
    state.collab.isReadOnly = !!pullRes.isReadOnly || IS_WEB_READONLY;
    state.collab.version = Number(pullRes.version || 1);
    state.collab.onlineUsers = Array.isArray(pullRes.onlineUsers)
      ? pullRes.onlineUsers
      : [{ clientId: state.collab.clientId, nickname: nick, activePhone: '' }];
    state.undoStack = [];
    state.redoStack = [];
    syncUndoRedoButtons();
    applyRemoteCollabPayload({
      type: 'hello',
      version: state.collab.version,
      records: pullRes.records || [],
      onlineUsers: state.collab.onlineUsers
    });

    const qs = new URLSearchParams({
      clientId: state.collab.clientId,
      nickname: nick
    });
    const es = new window.EventSource('/collab/events?' + qs.toString());
    es.addEventListener('hello', (ev) => {
      try {
        const d = JSON.parse(ev.data);
        if (Array.isArray(d.onlineUsers)) state.collab.onlineUsers = d.onlineUsers;
        if (Number(d.version || 0) > state.collab.version) applyRemoteCollabPayload(d);
        else renderCollabPresenceUi();
      } catch (_e) {}
    });
    es.addEventListener('presence', (ev) => {
      try {
        const d = JSON.parse(ev.data);
        if (Array.isArray(d.onlineUsers)) {
          state.collab.onlineUsers = d.onlineUsers;
          renderCollabPresenceUi();
          if (state.activeView === 'tree') renderTreeSvg(false);
        }
      } catch (_e) {}
    });
    es.addEventListener('patch', (ev) => {
      try { applyRemoteCollabPayload(JSON.parse(ev.data)); } catch (_e) {}
    });
    es.addEventListener('full', (ev) => {
      try { applyRemoteCollabPayload(JSON.parse(ev.data)); } catch (_e) {}
    });
    es.addEventListener('revoked', () => {
      handleShareSessionRevoked();
    });
    state.collab.eventSource = es;
    state.collab.pollTimer = window.setInterval(() => {
      if (!document.hidden && state.collab.active && state.collab.mode === 'web_server') {
        notifyCollabActivePhone(state.isDrawerOpen && state.drawerPhone ? state.drawerPhone : (state.selectedPhone || ''));
      }
    }, 25000);
    markDocDirty(false, state.collab.isReadOnly ? '云端只读主库' : '云端权威主库', '');
    renderCollabPresenceUi();
    showToast(state.collab.isReadOnly
      ? ('👁️ 已进入云端实时只读视图（' + state.records.length + ' 人 · 50ms 实时跟随更新）')
      : ('🟢 已接入云端主库 50ms 实时同步（昵称：' + nick + ' · ' + state.records.length + ' 人）'));
    return true;
  }

  async function collabJoinLanRoom(serverUrl, roomKey, nickname, opts) {
    const silentAuto = !!(opts && opts.silentAuto);
    const cleanUrl = String(serverUrl || '').trim().replace(/\/+$/, '');
    const cleanKey = String(roomKey || '').trim();
    const nick = String(nickname || '').trim() || '协作成员';
    if (!cleanUrl) {
      if (!silentAuto) showToast('请填写云服务器或局域网主机地址', true);
      return false;
    }

    collabDisconnect(true);
    // Validate connectivity & room key with pull first
    let pullRes = null;
    try {
      pullRes = await desktopApi('/api/collab/proxy-op', {
        serverUrl: cleanUrl,
        body: { action: 'pull', key: cleanKey, clientId: state.collab.clientId, nickname: nick }
      });
    } catch (_err) {
      pullRes = null;
    }
    if (!pullRes || !pullRes.ok) {
      if (silentAuto) {
        showToast('⚠️ 暂未连上云服务器（当前离线浏览本地缓存数据，恢复网络后可点顶栏「🌐 多人协作」重连）');
      } else {
        showToast('连接 50ms 实时服务器失败：' + (pullRes && pullRes.message ? pullRes.message : '地址或口令无效'), true);
      }
      return false;
    }
    state.collab.active = true;
    state.collab.mode = 'lan';
    state.collab.url = cleanUrl;
    state.collab.key = cleanKey;
    state.collab.nickname = nick;
    state.collab.supportsShare = !!pullRes.supportsShare;
    state.collab.isAdmin = !!pullRes.isAdmin;
    state.collab.isReadOnly = !!pullRes.isReadOnly;
    state.collab.version = Number(pullRes.version || 1);
    state.collab.onlineUsers = Array.isArray(pullRes.onlineUsers) ? pullRes.onlineUsers : [{ clientId: state.collab.clientId, nickname: nick, activePhone: '' }];
    state.undoStack = [];
    state.redoStack = [];
    syncUndoRedoButtons();
    applyRemoteCollabPayload({
      type: 'hello',
      version: state.collab.version,
      records: pullRes.records || [],
      onlineUsers: state.collab.onlineUsers
    });

    // Save config cleanly (and re-enable auto-connect for next launch)
    desktopApi('/api/collab/config', {
      mode: 'lan',
      url: cleanUrl,
      key: cleanKey,
      nickname: nick,
      autoConnectDisabled: false
    }).catch(() => {});

    // Open persistent SSE stream via local Go proxy
    const qs = new URLSearchParams({
      serverUrl: cleanUrl,
      key: cleanKey,
      clientId: state.collab.clientId,
      nickname: nick
    });
    const es = new window.EventSource('/api/collab/proxy-events?' + qs.toString());
    es.addEventListener('hello', (ev) => {
      try {
        const d = JSON.parse(ev.data);
        if (Array.isArray(d.onlineUsers)) state.collab.onlineUsers = d.onlineUsers;
        if (Number(d.version || 0) > state.collab.version) applyRemoteCollabPayload(d);
        else renderCollabPresenceUi();
      } catch (_e) {}
    });
    es.addEventListener('presence', (ev) => {
      try {
        const d = JSON.parse(ev.data);
        if (Array.isArray(d.onlineUsers)) {
          state.collab.onlineUsers = d.onlineUsers;
          renderCollabPresenceUi();
          if (state.activeView === 'tree') renderTreeSvg(false);
        }
      } catch (_e) {}
    });
    es.addEventListener('patch', (ev) => {
      try { applyRemoteCollabPayload(JSON.parse(ev.data)); } catch (_e) {}
    });
    es.addEventListener('full', (ev) => {
      try { applyRemoteCollabPayload(JSON.parse(ev.data)); } catch (_e) {}
    });
    es.addEventListener('revoked', () => {
      handleShareSessionRevoked();
    });
    state.collab.eventSource = es;
    state.collab.pollTimer = window.setInterval(() => {
      if (!document.hidden && state.collab.active && state.collab.mode === 'lan') {
        notifyCollabActivePhone(state.isDrawerOpen && state.drawerPhone ? state.drawerPhone : (state.selectedPhone || ''));
      }
    }, 25000);
    markDocDirty(false, state.collab.supportsShare ? '云端实时同步主库' : '实时协作房间', state.docFilePath);
    renderCollabPresenceUi();
    showToast(state.collab.isReadOnly
      ? ('👁️ 已以只读模式连上云服务器（' + state.records.length + ' 人 · 50ms 实时跟随）')
      : (state.collab.supportsShare
        ? ('🟢 已自动连接专属云服务器 50ms 实时同步（' + state.records.length + ' 人 · 点顶栏「🔗 分享链接」可邀请同事）')
        : ('🟢 已加入 50ms 实时协作房间（昵称：' + nick + '）')));
    return true;
  }

  async function collabJoinGsheetRoom(webAppUrl, roomKey, nickname) {
    const cleanUrl = String(webAppUrl || '').trim();
    const cleanKey = String(roomKey || '').trim();
    const nick = String(nickname || '').trim() || '协作成员';
    if (!cleanUrl) { showToast('请填写 Google Apps Script Web App 链接', true); return false; }

    collabDisconnect(true);
    const pullRes = await desktopApi('/api/gsheet/sync', {
      action: 'pull',
      url: cleanUrl,
      syncKey: cleanKey,
      clientId: state.collab.clientId,
      nickname: nick
    });
    if (!pullRes || !pullRes.ok) {
      showToast('加入 Google Sheets 实时房间失败：' + (pullRes && pullRes.message ? pullRes.message : '链接或口令错误'), true);
      return false;
    }
    state.collab.active = true;
    state.collab.mode = 'gsheet';
    state.collab.url = cleanUrl;
    state.collab.key = cleanKey;
    state.collab.nickname = nick;
    state.collab.version = Number(pullRes.version || 1);
    state.collab.onlineUsers = Array.isArray(pullRes.onlineUsers) ? pullRes.onlineUsers : [{ clientId: state.collab.clientId, nickname: nick, activePhone: '' }];
    state.undoStack = [];
    state.redoStack = [];
    syncUndoRedoButtons();
    applyRemoteCollabPayload({
      type: 'hello',
      version: state.collab.version,
      records: pullRes.records || [],
      onlineUsers: state.collab.onlineUsers
    });

    desktopApi('/api/collab/config', { mode: 'gsheet', url: cleanUrl, key: cleanKey, nickname: nick }).catch(() => {});

    // 3-second real-time heartbeat + delta check
    state.collab.pollTimer = window.setInterval(async () => {
      if (!state.collab.active || state.collab.mode !== 'gsheet' || state.collab.heartbeatInFlight || state.isSaving || document.hidden) return;
      state.collab.heartbeatInFlight = true;
      try {
        const hb = await desktopApi('/api/gsheet/sync', {
          action: 'heartbeat',
          url: state.collab.url,
          syncKey: state.collab.key,
          clientId: state.collab.clientId,
          nickname: state.collab.nickname,
          activePhone: state.isDrawerOpen && state.drawerPhone ? state.drawerPhone : (state.selectedPhone || '')
        });
        if (hb && hb.ok) {
          if (Array.isArray(hb.onlineUsers)) {
            state.collab.onlineUsers = hb.onlineUsers;
            renderCollabPresenceUi();
          }
          const remoteVer = Number(hb.version || 0);
          if (remoteVer > state.collab.version) {
            const fresh = await desktopApi('/api/gsheet/sync', {
              action: 'pull',
              url: state.collab.url,
              syncKey: state.collab.key,
              clientId: state.collab.clientId,
              nickname: state.collab.nickname
            });
            if (fresh && fresh.ok && Array.isArray(fresh.records)) {
              applyRemoteCollabPayload({
                type: 'full',
                version: fresh.version || remoteVer,
                operator: hb.updatedBy || '同事',
                opLabel: 'Google Sheets 云端已同步更新 (v' + (fresh.version || remoteVer) + ')',
                records: fresh.records,
                onlineUsers: fresh.onlineUsers || state.collab.onlineUsers
              });
            }
          }
        }
      } catch (_e) {
      } finally {
        state.collab.heartbeatInFlight = false;
      }
    }, 3000);

    markDocDirty(false, 'Google Sheets 实时房间', state.docFilePath);
    renderCollabPresenceUi();
    showToast('🟢 已加入 Google Sheets 实时协作房间（3秒自动同步，昵称：' + nick + '）');
    return true;
  }

  function saveArtifactLocalStorage() {
    if (state.mode === 'desktop_exe') {
      markDocDirty(true);
      return;
    }
    if (state.mode !== 'artifact') return;
    try {
      const compact = state.records.map((r) => [
        r.phone, r.parent, r.id, r.name, r.regTime,
        r.deposit, r.actualWithdraw, r.balance, r.basePosition,
        r.rawWithdraw, r.totalAssets, r.note, r.firstDepositTime, r.lastLoginTime
      ]);
      window.localStorage.setItem(LOCAL_STORAGE_KEY, JSON.stringify(compact));
    } catch (_err) {
      // Ignore storage quota or sandbox restrictions
    }
  }

  function loadArtifactInitialRecords() {
    try {
      const saved = window.localStorage.getItem(LOCAL_STORAGE_KEY);
      if (saved) {
        const parsed = JSON.parse(saved);
        if (Array.isArray(parsed) && parsed.length > 0 && Array.isArray(parsed[0])) {
          return hydrateCompactRecords(parsed);
        }
      }
    } catch (_err) {
      // Fall back to embedded initial compact array
    }
    return hydrateCompactRecords(window.__INITIAL_COMPACT__ || []);
  }

  function showToast(msg, isError) {
    const el = document.getElementById('app-toast');
    if (!el) return;
    el.textContent = msg;
    el.style.borderColor = isError ? 'var(--error, #dc2626)' : 'var(--primary, #2563eb)';
    el.classList.remove('hidden');
    if (state.toastTimer) clearTimeout(state.toastTimer);
    state.toastTimer = setTimeout(() => el.classList.add('hidden'), 4200);
  }

  function maskPhoneDisplay(phone, maskFlag) {
    const s = String(phone || '');
    if (!maskFlag) return s;
    if (/^\d{11}$/.test(s)) return s.slice(0, 3) + '****' + s.slice(7);
    if (s.length >= 6) return s.slice(0, 2) + '***' + s.slice(-2);
    return s;
  }

  function formatCompactMoneyInline(val) {
    return fmtMoney(val);
  }

  function buildMindMapMemberSpec(m, maskPhone) {
    const phoneTxt = maskPhoneDisplay(m.phone, maskPhone);
    const regTxt = m.regDate || '—';
    const medal = m.directCount > 0 ? '🏅 ' : '';
    const idParts = [medal + '[L' + m.depth + '] ' + regTxt];
    if (m.id) idParts.push('ID:' + m.id);
    if (m.name) idParts.push(m.name);
    idParts.push(phoneTxt);
    const mainLeft = idParts.join(' · ');
    const finPart = '充' + formatCompactMoneyInline(m._selfDepositBig) +
      ' · 提' + formatCompactMoneyInline(m._selfActualWithdrawBig) +
      ' · 余' + formatCompactMoneyInline(m._selfBalanceBig) +
      ' · 仓' + formatCompactMoneyInline(m._selfBaseBig);
    const cfPart = '差' + fmtSignedMoney(m._selfCashflowBig);

    // Inline colored Region (📍 auto / 📌 locked) + Custom Tag pills (up to 3 inline + overflow count)
    const parsed = parseNoteTags(m.note);
    const displayTags = [];
    for (const t of parsed.tags) {
      if (displayTags.length >= 3) break;
      const spec = getTagColorSpec(t.color);
      const pillW = Math.ceil(measureSvgTextPx(t.label, 10.5, 600) * 1.08) + 12;
      displayTags.push({ label: t.label, color: t.color, hex: spec.hex, bg: spec.bg, w: Math.max(36, pillW) });
    }
    const extraTagCount = Math.max(0, parsed.tags.length - displayTags.length);
    let tagsTotalW = 0;
    for (const dt of displayTags) tagsTotalW += dt.w + 5;
    if (extraTagCount > 0) tagsTotalW += 28;
    if (tagsTotalW > 0) tagsTotalW += 6;

    const hasTeam = m.directCount > 0;
    const teamPill = hasTeam
      ? ('团队 ' + m.teamSize + '人 · 团充 ' + fmtMoney(m._teamDepositBig) + ' · 团提 ' + fmtMoney(m._teamActualWithdrawBig) + ' · 团队现金流 ' + fmtSignedMoney(m._teamCashflowBig))
      : '';
    const leftCombinedW = Math.ceil(measureSvgTextPx(mainLeft, 12.5, 600) * 1.08) +
      Math.ceil(measureSvgTextPx(finPart, 12, 400) * 1.08) +
      Math.ceil(measureSvgTextPx(cfPart, 12, 700) * 1.08) + 34;
    const row1W = leftCombinedW + tagsTotalW;
    const teamPillW = teamPill ? (Math.ceil(measureSvgTextPx(teamPill, 12, 700) * 1.08) + 26) : 0;
    const expW = hasTeam ? 40 : 12;
    // Two-row stacked layout for team leaders: width = max(row1, row2), ~45% narrower!
    const contentW = hasTeam ? Math.max(row1W, teamPillW) : row1W;
    const totalW = 14 + contentW + expW;
    return {
      mainLeft, finPart, cfPart, teamPill,
      displayTags, extraTagCount, tagsTotalW,
      leftCombinedW, row1W, teamPillW,
      isTwoRow: hasTeam,
      w: Math.max(340, totalW),
      h: hasTeam ? MINDMAP_GEO.teamCardH : MINDMAP_GEO.cardH
    };
  }

  function buildMindMapRootSpec(r) {
    const prefix = r.isAnomalyRoot ? '⚠️ ' : '🏢 ';
    const title = prefix + r.rootName + (r.isAnomalyRoot ? ' [异常根]' : ' [顶层代理]');
    const meta = '直推 ' + r.directCount + ' · 最深 L' + r.subDepth;
    const summary = '团队 ' + r.teamSize + '人 · 团充 ' + fmtRootMoney(r.teamDeposit) +
      ' · 团提 ' + fmtRootMoney(r.teamActualWithdraw) +
      ' · 团队现金流 ' + fmtRootSigned(r.teamCashflow) +
      ' · 团余 ' + fmtWan(r.teamBalance) + ' · 团仓 ' + fmtWan(r.teamBase);
    const titleW = Math.ceil(measureSvgTextPx(title, 13.5, 700) * 1.08) + 18;
    const metaW = Math.ceil(measureSvgTextPx(meta, 11.5, 600) * 1.08) + 16;
    const sumW = Math.ceil(measureSvgTextPx(summary, 12, 700) * 1.08) + 24;
    const expW = r.directCount > 0 ? 48 : 14;
    const row1W = titleW + metaW + 8;
    return {
      title, meta, summary, titleW, metaW, sumW,
      isTwoRow: true,
      w: Math.max(420, 16 + Math.max(row1W, sumW) + expW),
      h: MINDMAP_GEO.rootH
    };
  }

  /* =========================================================================
   * 5. Tree Layout Engine (XMind Centered Mind-Map & Full/Compact Card Modes)
   * ========================================================================= */
  function getGeo() {
    if (state.cardDensity === 'mindmap') return MINDMAP_GEO;
    return state.cardDensity === 'compact' ? COMPACT_GEO : FULL_GEO;
  }

  function cmpByRegDateAsc(a, b) {
    const ar = (a && a.regTime) ? String(a.regTime) : '';
    const br = (b && b.regTime) ? String(b.regTime) : '';
    if (ar && !br) return -1;
    if (!ar && br) return 1;
    if (ar !== br) return ar < br ? -1 : 1;
    return a.phone < b.phone ? -1 : a.phone > b.phone ? 1 : 0;
  }

  function compareForActiveLens(a, b) {
    if (state.activeLens === 'full') {
      return cmpByRegDateAsc(a, b);
    }
    if (state.activeLens === 'cashflow') {
      const tcCmp = cmpBig(b._teamCashflowBig, a._teamCashflowBig);
      if (tcCmp !== 0) return tcCmp;
      const scCmp = cmpBig(b._subCashflowBig, a._subCashflowBig);
      if (scCmp !== 0) return scCmp;
      if (b.teamSize !== a.teamSize) return b.teamSize - a.teamSize;
      return a.phone < b.phone ? -1 : 1;
    }
    if (state.activeLens === 'stagnation') {
      const aWarn = (a.isDormant || a.isLyingFlat || a.isShellFission || a.isZeroFissionBleeder) ? 1 : 0;
      const bWarn = (b.isDormant || b.isLyingFlat || b.isShellFission || b.isZeroFissionBleeder) ? 1 : 0;
      if (bWarn !== aWarn) return bWarn - aWarn;
      if (b.stagnantDays !== a.stagnantDays) return b.stagnantDays - a.stagnantDays;
      if (b.teamSize !== a.teamSize) return b.teamSize - a.teamSize;
      return a.phone < b.phone ? -1 : 1;
    }
    return cmpMembersCanonical(a, b);
  }

  function getSortedChildren(key, isRoot) {
    const m = state.metrics;
    if (!m) return [];
    const list = isRoot ? (m.rootChildren[key] || []) : (m.childrenByPhone[key] || []);
    if (state.activeLens === 'growth') return list;
    return list.slice().sort((a, b) => compareForActiveLens(m.byPhone[a], m.byPhone[b]));
  }

  function initDefaultExpansion() {
    const m = state.metrics;
    state.expandedSet = new Set();
    state.outlineExpanded = new Set();
    if (!m) return;

    // Default: 100% expand ALL roots and ALL members across ALL 12 levels
    for (const r of m.roots) {
      if (r.directCount > 0) {
        state.expandedSet.add(r.rootName);
        state.outlineExpanded.add(r.rootName);
      }
    }
    for (const xm of getUniqueMetricsList(m)) {
      if (xm.directCount > 0) {
        state.expandedSet.add(xm.phone);
        state.outlineExpanded.add(xm.phone);
      }
    }
    state.currentLevel = getEffectiveMaxDepth();
    syncExpandLevelControls();
  }

  function computeTreeLayout(opts) {
    const m = state.metrics;
    const isMindmap = state.cardDensity === 'mindmap';
    const geo = getGeo();
    const forceExpandAll = !!(opts && opts.forceExpandAll);
    const maskPhone = !!(opts && opts.maskPhone);
    const includeDraft = !(opts && opts.excludeDraft);
    const nodes = [];
    const links = [];
    const dividers = [];
    const colXs = {};
    const colWs = {};
    if (!m) return { nodes, links, dividers, colXs, colWs, minX: 0, minY: 0, maxX: geo.cardW, maxY: geo.cardH, maxCol: 0, baseDepth: 0 };

    let cursorY = 0;
    let maxCol = 0;
    let baseDepth = 0;

    function recordCol(col, x, w) {
      if (col > maxCol) maxCol = col;
      if (colXs[col] === undefined || x < colXs[col]) colXs[col] = x;
      if (colWs[col] === undefined || w > colWs[col]) colWs[col] = w;
    }

    function shiftSubtreeY(childNodes, delta) {
      if (!delta || !childNodes || !childNodes.length) return;
      for (const ch of childNodes) {
        ch.y += delta;
        if (ch._placedKids && ch._placedKids.length) {
          shiftSubtreeY(ch._placedKids, delta);
        }
      }
    }

    function placeDraft(parentKey, parentIsRoot, col, x, depth) {
      const w = isMindmap ? 310 : geo.cardW;
      const h = isMindmap ? geo.cardH : Math.min(geo.cardH, 96);
      const y = cursorY;
      cursorY += h + geo.rowGap;
      recordCol(col, x, w);
      const node = {
        key: '__DRAFT__',
        isRoot: false,
        isDraft: true,
        parentKey,
        parentIsRoot,
        col,
        depth,
        x,
        y,
        w,
        h,
        metric: null,
        expanded: false,
        _placedKids: []
      };
      nodes.push(node);
      return node;
    }

    function placeMember(phone, col, x, pathVisited) {
      if (pathVisited.has(phone)) return null;
      const metric = m.byPhone[phone];
      if (!metric) return null;
      pathVisited.add(phone);
      const mmSpec = isMindmap ? buildMindMapMemberSpec(metric, maskPhone) : null;
      const w = isMindmap ? mmSpec.w : geo.cardW;
      const h = isMindmap ? mmSpec.h : geo.cardH;
      recordCol(col, x, w);

      const subtreeStartY = cursorY;
      const hasDraftChild = includeDraft && state.draftNode && !state.draftNode.parentIsRoot && state.draftNode.parentKey === phone;
      const expanded = forceExpandAll || state.expandedSet.has(phone) || hasDraftChild;
      const kidPhones = expanded ? getSortedChildren(phone, false) : [];
      const placedKids = [];
      const nextX = isMindmap ? (x + w + geo.colGap) : ((col + 1) * geo.colStep);

      if (kidPhones.length > 0) {
        for (const kp of kidPhones) {
          const kn = placeMember(kp, col + 1, nextX, pathVisited);
          if (kn) placedKids.push(kn);
        }
      }
      if (hasDraftChild) {
        placedKids.push(placeDraft(phone, false, col + 1, nextX, metric.depth + 1));
      }

      let y;
      if (placedKids.length > 0) {
        if (isMindmap) {
          const firstMid = placedKids[0].y + placedKids[0].h / 2;
          const lastMid = placedKids[placedKids.length - 1].y + placedKids[placedKids.length - 1].h / 2;
          y = Math.round((firstMid + lastMid) / 2 - h / 2);
          // Prevent taller 2-row parent from overlapping above subtreeStartY while keeping exact 0px centering!
          if (y < subtreeStartY) {
            const delta = subtreeStartY - y;
            shiftSubtreeY(placedKids, delta);
            y = subtreeStartY;
            cursorY += delta;
          }
          if (cursorY < y + h + geo.rowGap) {
            cursorY = y + h + geo.rowGap;
          }
        } else {
          y = placedKids[0].y;
          if (cursorY < y + h + geo.rowGap) cursorY = y + h + geo.rowGap;
        }
      } else {
        y = cursorY;
        cursorY += h + geo.rowGap;
      }

      const node = { key: phone, isRoot: false, isDraft: false, col, depth: metric.depth, x, y, w, h, mmSpec, metric, expanded, _placedKids: placedKids };
      nodes.push(node);
      for (const kn of placedKids) {
        links.push({ parent: node, child: kn });
      }
      pathVisited.delete(phone);
      return node;
    }

    function placeRoot(rootMetric) {
      const mmSpec = isMindmap ? buildMindMapRootSpec(rootMetric) : null;
      const w = isMindmap ? mmSpec.w : geo.cardW;
      const h = isMindmap ? mmSpec.h : geo.cardH;
      recordCol(0, 0, w);

      const subtreeStartY = cursorY;
      const hasDraftChild = includeDraft && state.draftNode && state.draftNode.parentIsRoot && state.draftNode.parentKey === rootMetric.rootName;
      const expanded = forceExpandAll || state.expandedSet.has(rootMetric.rootName) || hasDraftChild;
      const kidPhones = expanded ? getSortedChildren(rootMetric.rootName, true) : [];
      const placedKids = [];
      const nextX = isMindmap ? (w + geo.colGap) : geo.colStep;

      if (kidPhones.length > 0) {
        for (const kp of kidPhones) {
          const kn = placeMember(kp, 1, nextX, new Set());
          if (kn) placedKids.push(kn);
        }
      }
      if (hasDraftChild) {
        placedKids.push(placeDraft(rootMetric.rootName, true, 1, nextX, 1));
      }

      let y;
      if (placedKids.length > 0) {
        if (isMindmap) {
          const firstMid = placedKids[0].y + placedKids[0].h / 2;
          const lastMid = placedKids[placedKids.length - 1].y + placedKids[placedKids.length - 1].h / 2;
          y = Math.round((firstMid + lastMid) / 2 - h / 2);
          if (y < subtreeStartY) {
            const delta = subtreeStartY - y;
            shiftSubtreeY(placedKids, delta);
            y = subtreeStartY;
            cursorY += delta;
          }
          if (cursorY < y + h + geo.rowGap) {
            cursorY = y + h + geo.rowGap;
          }
        } else {
          y = placedKids[0].y;
          if (cursorY < y + h + geo.rowGap) cursorY = y + h + geo.rowGap;
        }
      } else {
        y = cursorY;
        cursorY += h + geo.rowGap;
      }
      const node = { key: rootMetric.rootName, isRoot: true, isDraft: false, col: 0, depth: 0, x: 0, y, w, h, mmSpec, metric: rootMetric, expanded, _placedKids: placedKids };
      nodes.push(node);
      for (const kn of placedKids) {
        links.push({ parent: node, child: kn });
      }
      cursorY += Math.max(0, geo.rootGap - geo.rowGap);
      return node;
    }

    if (state.focusRootPhone && m.byPhone[state.focusRootPhone]) {
      baseDepth = m.byPhone[state.focusRootPhone].depth;
      placeMember(state.focusRootPhone, 0, 0, new Set());
    } else if (state.agencyFilter !== 'ALL' && m.byRoot[state.agencyFilter]) {
      placeRoot(m.byRoot[state.agencyFilter]);
    } else {
      for (const sr of m.standardRoots) placeRoot(sr);
      if (m.anomalyRoots.length > 0) {
        if (m.standardRoots.length > 0) {
          dividers.push({ y: cursorY + 4, label: '⚠️ 待归属异常根（非标准代理线，支持点击右侧编辑调线归属）', count: m.anomalyRoots.length });
          cursorY += geo.dividerH + 14;
        }
        for (const ar of m.anomalyRoots) placeRoot(ar);
      }
    }

    let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
    for (const n of nodes) {
      if (n.x < minX) minX = n.x;
      if (n.y < minY) minY = n.y;
      if (n.x + n.w > maxX) maxX = n.x + n.w;
      if (n.y + n.h > maxY) maxY = n.y + n.h;
    }
    if (!Number.isFinite(minX)) { minX = 0; minY = 0; maxX = geo.cardW; maxY = geo.cardH; }

    return { nodes, links, dividers, colXs, colWs, minX, minY, maxX, maxY, maxCol, baseDepth };
  }

  /* =========================================================================
   * 6. SVG Big-Card (352x176), Compact (260x84), L0 Root & Synced Ruler
   * ========================================================================= */
  function svgEl(tag, attrs, textContent) {
    const el = document.createElementNS(SVG_NS, tag);
    if (attrs) {
      for (const [k, v] of Object.entries(attrs)) {
        if (v !== null && v !== undefined) el.setAttribute(k, String(v));
      }
    }
    if (textContent !== undefined && textContent !== null) {
      el.textContent = String(textContent);
    }
    return el;
  }

  function accentTextColor(varName, fallbackHex) {
    return 'color-mix(in srgb, var(' + varName + ', ' + fallbackHex + ') 50%, var(--foreground, #0f172a))';
  }

  function mutedTextColor() {
    return 'color-mix(in srgb, var(--muted-foreground, #64748b) 78%, var(--foreground, #0f172a))';
  }

  function getAccentColorForMetric(m) {
    if (state.activeLens === 'full') {
      if (state.rainbowBranches && m && m.topAgency) {
        return getAgencyRainbowColor(m.topAgency);
      }
      return m && m.directCount > 0 ? '#10b981' : 'var(--card-border, #cbd5e1)';
    }
    if (state.activeLens === 'cashflow') {
      if (m._teamCashflowBig >= CASH_COW_BIG) return 'var(--success, #16a34a)';
      if (m._teamCashflowBig > 0n) return 'var(--chart-2, #16a34a)';
      if (m._teamCashflowBig < 0n) return 'var(--error, #dc2626)';
      return 'var(--muted-foreground, #64748b)';
    }
    if (state.activeLens === 'stagnation') {
      if (m.isZeroFissionBleeder) return 'var(--error, #dc2626)';
      if (m.isDormant) return 'var(--muted-foreground, #64748b)';
      if (m.isLyingFlat || m.isShellFission) return 'var(--warning, #d97706)';
      return 'var(--success, #16a34a)';
    }
    // Growth lens
    if (m.isShellFission) return 'var(--error, #dc2626)';
    if (m.paidNew30d >= 10) return 'var(--success, #16a34a)';
    if (m.paidNew30d >= 1) return 'var(--primary, #2563eb)';
    if (m.new30d >= 1) return 'var(--warning, #d97706)';
    return 'var(--muted-foreground, #64748b)';
  }

  function getAccentTextColorForMetric(m) {
    if (state.activeLens === 'full') {
      return mutedTextColor();
    }
    if (state.activeLens === 'cashflow') {
      if (m._teamCashflowBig >= CASH_COW_BIG) return accentTextColor('--success', '#16a34a');
      if (m._teamCashflowBig > 0n) return accentTextColor('--chart-2', '#16a34a');
      if (m._teamCashflowBig < 0n) return accentTextColor('--error', '#dc2626');
      return mutedTextColor();
    }
    if (state.activeLens === 'stagnation') {
      if (m.isZeroFissionBleeder) return accentTextColor('--error', '#dc2626');
      if (m.isDormant) return mutedTextColor();
      if (m.isLyingFlat || m.isShellFission) return accentTextColor('--warning', '#d97706');
      return accentTextColor('--success', '#16a34a');
    }
    // Growth lens
    if (m.isShellFission) return accentTextColor('--error', '#dc2626');
    if (m.paidNew30d >= 10) return accentTextColor('--success', '#16a34a');
    if (m.paidNew30d >= 1) return accentTextColor('--primary', '#2563eb');
    if (m.new30d >= 1) return accentTextColor('--warning', '#d97706');
    return mutedTextColor();
  }

  function getLinkStyle(childNode) {
    if (childNode.isDraft) {
      return { stroke: 'var(--primary, #2563eb)', width: 2.2, dash: '6,3', opacity: 0.95 };
    }
    const m = childNode.metric;
    const isHi = state.highlightedLineage.has(childNode.key);
    if (isHi) {
      return { stroke: 'var(--primary, #2563eb)', width: state.cardDensity === 'mindmap' ? 2.6 : 3.5, dash: '', opacity: 1 };
    }
    if (state.activeLens === 'full') {
      const stroke = (state.rainbowBranches && m && m.topAgency) ? getAgencyRainbowColor(m.topAgency) : '#10b981';
      return { stroke, width: state.cardDensity === 'mindmap' ? 1.75 : 1.9, dash: '', opacity: 0.88 };
    }
    if (state.activeLens === 'cashflow') {
      const absBig = m._teamCashflowBig < 0n ? -m._teamCashflowBig : m._teamCashflowBig;
      const w = absBig >= 10000000n ? 4 : absBig >= 2000000n ? 3 : absBig > 0n ? 2.2 : 1.5;
      const stroke = m._teamCashflowBig >= CASH_COW_BIG
        ? 'var(--success, #16a34a)'
        : m._teamCashflowBig > 0n
          ? 'var(--chart-2, #16a34a)'
          : m._teamCashflowBig < 0n
            ? 'var(--error, #dc2626)'
            : 'var(--border, #cbd5e1)';
      return { stroke, width: w, dash: '', opacity: 0.85 };
    }
    if (state.activeLens === 'stagnation') {
      const warn = m.isDormant || m.isLyingFlat || m.isShellFission || m.isZeroFissionBleeder;
      const stroke = m.isZeroFissionBleeder
        ? 'var(--error, #dc2626)'
        : (m.isLyingFlat || m.isShellFission)
          ? 'var(--warning, #d97706)'
          : m.isDormant
            ? 'var(--muted-foreground, #64748b)'
            : 'var(--border, #cbd5e1)';
      return { stroke, width: warn ? 2.6 : 1.4, dash: m.isShellFission ? '5,3' : '', opacity: warn ? 0.95 : 0.35 };
    }
    // Growth lens
    const w = m.paidNew30d >= 15 ? 4 : m.paidNew30d >= 5 ? 3 : m.paidNew30d >= 1 ? 2.2 : 1.5;
    const stroke = m.isShellFission
      ? 'var(--error, #dc2626)'
      : m.paidNew30d >= 10
        ? 'var(--success, #16a34a)'
        : m.paidNew30d >= 1
          ? 'var(--primary, #2563eb)'
          : m.new30d >= 1
            ? 'var(--warning, #d97706)'
            : 'var(--border, #cbd5e1)';
    return { stroke, width: w, dash: m.isShellFission ? '5,3' : '', opacity: 0.85 };
  }

  function compactCardBadgesRaw(m) {
    const parts = [];
    if (state.activeLens === 'stagnation') {
      if (m.isZeroFissionBleeder) parts.push('🚫抽血');
      if (m.isDormant) parts.push('💀休眠');
      else if (m.isLyingFlat) parts.push('🛋️躺平');
      if (m.isShellFission) parts.push('🫧空壳');
      if (parts.length === 0) parts.push('✅活跃');
      return parts.slice(0, 2).join(' ');
    }
    const gShort = m.growthTier === '🔥 爆发' ? '🔥爆发'
      : m.growthTier === '📈 增长' ? '📈增长'
      : m.growthTier === '🌱 萌芽' ? '🌱萌芽'
      : m.growthTier === '🫧 空壳裂变' ? '🫧空壳'
      : '🧊无新';
    const cShort = m.cashflowTier === '💎 现金牛' ? '💎现金牛'
      : m.cashflowTier === '💰 正现金流' ? '💰正现金流'
      : m.cashflowTier === '➖ 持平' ? '➖持平'
      : '🩸失血';
    parts.push(gShort, cShort);
    return parts.join(' ');
  }

  function formatCardStagText(m) {
    if (m.isZeroFissionBleeder) return '🚫零裂变抽血';
    const st = m.isDormant ? '💀休眠' : m.isLyingFlat ? '🛋️躺平' : '✅活跃';
    return '停滞' + m.stagnantDays + '天·' + st;
  }

  function moneyColor(val) {
    if (typeof val === 'bigint') {
      if (val > 0n) return accentTextColor('--success', '#16a34a');
      if (val < 0n) return accentTextColor('--error', '#dc2626');
      return mutedTextColor();
    }
    const n = round2Unbounded(val);
    if (n > 0) return accentTextColor('--success', '#16a34a');
    if (n < 0) return accentTextColor('--error', '#dc2626');
    return mutedTextColor();
  }

  function buildFullMemberCard(node) {
    const m = node.metric;
    const isHi = state.highlightedLineage.has(m.phone);
    const isSel = state.selectedPhone === m.phone;
    const dimStag = state.activeLens === 'stagnation' && !isHi && !isSel &&
      !(m.isDormant || m.isLyingFlat || m.isShellFission || m.isZeroFissionBleeder);

    const g = svgEl('g', {
      class: 'tree-card-group',
      transform: 'translate(' + node.x + ',' + node.y + ')',
      'data-node-phone': m.phone,
      'data-depth': m.depth,
      'data-highlighted': isHi ? 'true' : 'false',
      'data-selected': isSel ? 'true' : 'false',
      'data-density': 'full',
      opacity: dimStag ? '0.38' : '1'
    });

    const titleText = m.phone + ' [L' + m.depth + '] ' + (m.name || '') + (m.id ? ' ID:' + m.id : '') +
      ' | 上级:' + (m.parent || UNASSIGNED_ROOT) +
      ' | 充值:' + fmtMoney(m._selfDepositBig) + ' 实提:' + fmtMoney(m._selfActualWithdrawBig) + ' 存取差:' + fmtSignedMoney(m._selfCashflowBig) +
      ' | 余额:' + fmtMoney(m._selfBalanceBig) + ' 底仓:' + fmtMoney(m._selfBaseBig) +
      ' | 团队:' + m.teamSize + '人 有效+' + m.paidNew30d + '(总+' + m.new30d + ') 现金流:' + fmtSignedMoney(m._teamCashflowBig) +
      ' 下级纯流:' + fmtSignedMoney(m._subCashflowBig) + ' 团余:' + fmtMoney(m._teamBalanceBig) + ' 团仓:' + fmtMoney(m._teamBaseBig) +
      (m.note ? ' | 备注:' + m.note : '');
    g.appendChild(svgEl('title', null, titleText));

    const accent = getAccentColorForMetric(m);
    const strokeCol = (isHi || isSel) ? 'var(--primary, #2563eb)' : 'var(--card-border, var(--border, #cbd5e1))';
    const strokeW = (isHi || isSel) ? '2.4' : '1.2';

    g.appendChild(svgEl('rect', {
      class: 'card-bg-rect',
      x: 0, y: 0, width: 352, height: 176, rx: 10,
      fill: 'var(--card, #ffffff)',
      stroke: strokeCol,
      'stroke-width': strokeW
    }));
    g.appendChild(svgEl('rect', { x: 0, y: 0, width: 4, height: 176, rx: 2, fill: accent }));

    // Row 1: Phone | L# | Badges | Expand Pill
    const isWideLvl = m.depth >= 100;
    const lvlX = isWideLvl ? 114 : 116;
    const lvlW = isWideLvl ? 36 : 32;
    g.appendChild(svgEl('text', {
      x: 10, y: 24, 'font-size': 13, 'font-weight': 700,
      fill: 'var(--foreground, #0f172a)', 'clip-path': 'url(#cp-m-phone)'
    }, truncateSvgText(m.phone, { maxPx: 102, fontSize: 13, fontWeight: 700, fallbackUnits: 7.05 })));

    g.appendChild(svgEl('rect', {
      x: lvlX, y: 9, width: lvlW, height: 20, rx: 5,
      fill: 'var(--secondary, var(--background, #f1f5f9))', stroke: 'var(--border, #e2e8f0)', 'stroke-width': 1
    }));
    g.appendChild(svgEl('text', {
      x: 132, y: 23, 'text-anchor': 'middle', 'font-size': 12, 'font-weight': 600,
      fill: 'var(--foreground, #0f172a)', 'clip-path': 'url(#cp-m-lvl)'
    }, truncateSvgText('L' + m.depth, { maxPx: lvlW - 1, fontSize: 12, fontWeight: 600, fallbackUnits: 4.5, safetyPx: 0.25 })));

    g.appendChild(svgEl('text', {
      x: 152, y: 23, 'font-size': 12, 'font-weight': 600,
      fill: getAccentTextColorForMetric(m), 'clip-path': 'url(#cp-m-badges)'
    }, truncateSvgText(compactCardBadgesRaw(m), { maxPx: 114, fontSize: 12, fontWeight: 600, fallbackUnits: 9.4 })));

    if (m.directCount > 0) {
      const expG = svgEl('g', {
        'data-expand-phone': m.phone,
        'data-expanded': node.expanded ? 'true' : 'false',
        role: 'button',
        style: 'cursor:pointer'
      });
      expG.appendChild(svgEl('rect', {
        x: 268, y: 8, width: 79, height: 22, rx: 6,
        fill: node.expanded ? 'var(--primary, #2563eb)' : 'var(--secondary, var(--background, #f1f5f9))',
        stroke: node.expanded ? 'var(--primary, #2563eb)' : 'var(--card-border, var(--border, #cbd5e1))',
        'stroke-width': 1
      }));
      expG.appendChild(svgEl('text', {
        x: 307.5, y: 23, 'text-anchor': 'middle', 'font-size': 12, 'font-weight': 600,
        fill: node.expanded ? 'var(--primary-foreground, var(--background, #ffffff))' : 'var(--foreground, #0f172a)',
        'clip-path': 'url(#cp-m-expand)'
      }, truncateSvgText(formatExpandPillText(node.expanded, m.directCount, m.teamSize), { maxPx: 77.5, fontSize: 12, fontWeight: 600, fallbackUnits: 9.2, safetyPx: 0.25 })));
      g.appendChild(expG);
    }

    // Row 2: ID/Name/Note | Parent | RegDate
    const safeId = isolateBidi(m.id);
    const safeName = isolateBidi(m.name);
    const safeNote = isolateBidi(m.note);
    let idNameLabel;
    if (!safeId && !safeName && safeNote) {
      idNameLabel = 'ID:— 备注:' + safeNote;
    } else if (safeName) {
      idNameLabel = 'ID:' + (safeId || '—') + ' ' + safeName + (safeNote ? ' 📝' : '');
    } else {
      idNameLabel = 'ID:' + (safeId || '—') + ' 姓名:—' + (safeNote ? ' 📝' : '');
    }
    g.appendChild(svgEl('text', {
      x: 8, y: 47, 'font-size': 12, fill: mutedTextColor(),
      'clip-path': 'url(#cp-m-idname)'
    }, truncateSvgText(idNameLabel, { maxPx: 150, fontSize: 12, fontWeight: 400, fallbackUnits: 12.0 })));

    g.appendChild(svgEl('text', {
      x: 160, y: 47, 'font-size': 12, fill: mutedTextColor(),
      'clip-path': 'url(#cp-m-parent)'
    }, truncateSvgText(m.parent || UNASSIGNED_ROOT, { maxPx: 114, fontSize: 12, fontWeight: 400, prefix: '上级:', fallbackUnits: 9.50 })));

    g.appendChild(svgEl('text', {
      x: 345, y: 47, 'text-anchor': 'end', 'font-size': 12, fill: mutedTextColor(),
      'clip-path': 'url(#cp-m-reg)'
    }, m.regDate || '—'));

    // Divider 1
    g.appendChild(svgEl('line', { x1: 10, y1: 57, x2: 344, y2: 57, stroke: 'var(--border, #e2e8f0)', 'stroke-width': 1 }));

    // Row 3: Personal Deposit | ActualWithdraw | SelfCashflow
    g.appendChild(svgEl('text', {
      x: 8, y: 77, 'font-size': 12, fill: 'var(--foreground, #0f172a)', 'clip-path': 'url(#cp-m-r3a)'
    }, truncateSvgText('充值 ' + fmtCardMoney(m.deposit), { maxPx: 100, fontSize: 12, fontWeight: 400, fallbackUnits: 9.8 })));
    g.appendChild(svgEl('text', {
      x: 112, y: 77, 'font-size': 12, fill: 'var(--foreground, #0f172a)', 'clip-path': 'url(#cp-m-r3b)'
    }, truncateSvgText('实提 ' + fmtCardMoney(m.actualWithdraw), { maxPx: 99, fontSize: 12, fontWeight: 400, fallbackUnits: 9.8 })));
    g.appendChild(svgEl('text', {
      x: 345, y: 77, 'text-anchor': 'end', 'font-size': 12, 'font-weight': 700,
      fill: moneyColor(m._selfCashflowBig), 'clip-path': 'url(#cp-m-r3c)'
    }, truncateSvgText('存取差 ' + fmtCardSigned(m.selfCashflow), { maxPx: 132, fontSize: 12, fontWeight: 700, fallbackUnits: 12.2 })));

    // Row 4: Balance | Base | Stagnation
    g.appendChild(svgEl('text', {
      x: 8, y: 100, 'font-size': 12, fill: 'var(--foreground, #0f172a)', 'clip-path': 'url(#cp-m-r4a)'
    }, truncateSvgText('余额 ' + fmtCardMoney(m.balance), { maxPx: 100, fontSize: 12, fontWeight: 400, fallbackUnits: 9.8 })));
    g.appendChild(svgEl('text', {
      x: 112, y: 100, 'font-size': 12, fill: 'var(--foreground, #0f172a)', 'clip-path': 'url(#cp-m-r4b)'
    }, truncateSvgText('底仓 ' + fmtCardMoney(m.basePosition), { maxPx: 99, fontSize: 12, fontWeight: 400, fallbackUnits: 9.8 })));
    g.appendChild(svgEl('text', {
      x: 345, y: 100, 'text-anchor': 'end', 'font-size': 12,
      fill: m.isZeroFissionBleeder ? accentTextColor('--error', '#dc2626') : (m.isLyingFlat ? accentTextColor('--warning', '#d97706') : mutedTextColor()),
      'clip-path': 'url(#cp-m-r4c)'
    }, truncateSvgText(formatCardStagText(m), { maxPx: 133, fontSize: 12, fontWeight: 400, fallbackUnits: 9.6 })));

    // Divider 2
    g.appendChild(svgEl('line', { x1: 10, y1: 111, x2: 344, y2: 111, stroke: 'var(--border, #e2e8f0)', 'stroke-width': 1 }));

    // Row 5: Team Growth & Team Cashflow
    g.appendChild(svgEl('text', {
      x: 10, y: 135, 'font-size': 12, fill: 'var(--foreground, #0f172a)', 'clip-path': 'url(#cp-m-r5l)'
    }, truncateSvgText('团队(' + m.teamSize + '人) 有效+' + m.paidNew30d + '(总+' + m.new30d + ')', { maxPx: 194, fontSize: 12, fontWeight: 400, fallbackUnits: 15.5 })));
    g.appendChild(svgEl('text', {
      x: 344, y: 135, 'text-anchor': 'end', 'font-size': 12, 'font-weight': 700,
      fill: moneyColor(m._teamCashflowBig), 'clip-path': 'url(#cp-m-r5r)'
    }, truncateSvgText('现金流 ' + fmtCardSigned(m.teamCashflow), { maxPx: 139, fontSize: 12, fontWeight: 700, fallbackUnits: 12.2 })));

    // Row 6: Sub Cashflow & Team Balance/Base
    g.appendChild(svgEl('text', {
      x: 10, y: 160, 'font-size': 12, fill: mutedTextColor(), 'clip-path': 'url(#cp-m-r6l)'
    }, truncateSvgText('下级纯现金流 ' + fmtCardSigned(m.subCashflow), { maxPx: 177, fontSize: 12, fontWeight: 400, fallbackUnits: 14.5 })));
    g.appendChild(svgEl('text', {
      x: 344, y: 160, 'text-anchor': 'end', 'font-size': 12, fill: mutedTextColor(),
      'clip-path': 'url(#cp-m-r6r)'
    }, truncateSvgText('团队余' + fmtWan(m.teamBalance) + '/仓' + fmtWan(m.teamBase), { maxPx: 156, fontSize: 12, fontWeight: 400, fallbackUnits: 12.6 })));

    return g;
  }

  function buildFullRootCard(node) {
    const r = node.metric;
    const isHi = state.highlightedLineage.has(r.rootName);
    const isAnom = r.isAnomalyRoot;

    const g = svgEl('g', {
      class: 'tree-card-group',
      transform: 'translate(' + node.x + ',' + node.y + ')',
      'data-root-name': r.rootName,
      'data-depth': '0',
      'data-anomaly': isAnom ? 'true' : 'false',
      'data-highlighted': isHi ? 'true' : 'false',
      'data-density': 'full'
    });

    g.appendChild(svgEl('title', null,
      r.rootName + ' (' + r.category + ') | 直推:' + r.directCount + ' 团队:' + r.teamSize + ' 最深:L' + r.subDepth +
      ' | 总存取差:' + fmtSignedMoney(r._teamCashflowBig) + ' 团队余额:' + fmtMoney(r._teamBalanceBig) + ' 团队底仓:' + fmtMoney(r._teamBaseBig) +
      ' | 30天有效+' + r.paidNew30d + '(总+' + r.new30d + ') 停滞' + r.stagnantDays + '天'
    ));

    const borderColor = isHi
      ? 'var(--primary, #2563eb)'
      : isAnom
        ? 'var(--warning, #d97706)'
        : 'var(--primary, #2563eb)';

    g.appendChild(svgEl('rect', {
      class: 'card-bg-rect',
      x: 0, y: 0, width: 352, height: 176, rx: 10,
      fill: 'var(--card, #ffffff)',
      stroke: borderColor,
      'stroke-width': isHi ? '2.6' : '1.8',
      'stroke-dasharray': isAnom ? '6,3' : null
    }));
    g.appendChild(svgEl('rect', {
      x: 0, y: 0, width: 6, height: 176, rx: 3,
      fill: isAnom ? 'var(--warning, #d97706)' : 'var(--primary, #2563eb)'
    }));

    // R1: Root Title | Category Pill | Expand Pill
    g.appendChild(svgEl('text', {
      x: 14, y: 25, 'font-size': 14, 'font-weight': 700,
      fill: 'var(--foreground, #0f172a)', 'clip-path': 'url(#cp-r-title)'
    }, truncateSvgText(r.rootName, { maxPx: 144, fontSize: 14, fontWeight: 700, fallbackUnits: 8.4 })));

    g.appendChild(svgEl('rect', {
      x: 160, y: 9, width: 107, height: 20, rx: 6,
      fill: isAnom ? 'var(--warning, #d97706)' : 'var(--primary, #2563eb)',
      'fill-opacity': '0.14'
    }));
    g.appendChild(svgEl('text', {
      x: 214, y: 23, 'text-anchor': 'middle', 'font-size': 12, 'font-weight': 600,
      fill: isAnom ? accentTextColor('--warning', '#d97706') : accentTextColor('--primary', '#2563eb')
    }, isAnom ? '⚠待归属异常根' : '顶层标准代理线'));

    if (r.directCount > 0) {
      const expG = svgEl('g', {
        'data-expand-root': r.rootName,
        'data-expanded': node.expanded ? 'true' : 'false',
        role: 'button',
        style: 'cursor:pointer'
      });
      expG.appendChild(svgEl('rect', {
        x: 268, y: 8, width: 79, height: 22, rx: 6,
        fill: node.expanded ? 'var(--primary, #2563eb)' : 'var(--secondary, var(--background, #f1f5f9))',
        stroke: node.expanded ? 'var(--primary, #2563eb)' : 'var(--card-border, var(--border, #cbd5e1))',
        'stroke-width': 1
      }));
      expG.appendChild(svgEl('text', {
        x: 307.5, y: 23, 'text-anchor': 'middle', 'font-size': 12, 'font-weight': 600,
        fill: node.expanded ? 'var(--primary-foreground, var(--background, #ffffff))' : 'var(--foreground, #0f172a)',
        'clip-path': 'url(#cp-m-expand)'
      }, truncateSvgText(formatExpandPillText(node.expanded, r.directCount, r.teamSize), { maxPx: 77.5, fontSize: 12, fontWeight: 600, fallbackUnits: 9.2, safetyPx: 0.25 })));
      g.appendChild(expG);
    }

    // R2: Structure & Badges
    g.appendChild(svgEl('text', {
      x: 14, y: 49, 'font-size': 12, fill: mutedTextColor(),
      'clip-path': 'url(#cp-r-struct)'
    }, truncateSvgText('直推' + r.directCount + ' · 团队' + r.teamSize + '人 · 深L' + r.subDepth, { maxPx: 206, fontSize: 12, fontWeight: 400, fallbackUnits: 16.5 })));
    g.appendChild(svgEl('text', {
      x: 344, y: 49, 'text-anchor': 'end', 'font-size': 12, 'font-weight': 600,
      fill: getAccentTextColorForMetric(r), 'clip-path': 'url(#cp-r-badges)'
    }, truncateSvgText(compactCardBadgesRaw(r), { maxPx: 122, fontSize: 12, fontWeight: 600, fallbackUnits: 9.8 })));

    g.appendChild(svgEl('line', { x1: 14, y1: 59, x2: 344, y2: 59, stroke: 'var(--border, #e2e8f0)', 'stroke-width': 1 }));

    // R3: Hero Team Cashflow
    g.appendChild(svgEl('text', { x: 14, y: 80, 'font-size': 12, fill: mutedTextColor() }, '团队总存取差(真实盈亏)'));
    g.appendChild(svgEl('text', {
      x: 344, y: 80, 'text-anchor': 'end', 'font-size': 14, 'font-weight': 700,
      fill: moneyColor(r._teamCashflowBig), 'clip-path': 'url(#cp-r-hero)'
    }, truncateSvgText(fmtRootSigned(r.teamCashflow), { maxPx: 179, fontSize: 14, fontWeight: 700, fallbackUnits: 14.0 })));

    // R4: Total Deposit & ActualWithdraw
    g.appendChild(svgEl('text', {
      x: 14, y: 104, 'font-size': 12, fill: 'var(--foreground, #0f172a)', 'clip-path': 'url(#cp-r-r4l)'
    }, truncateSvgText('总充值 ' + fmtRootMoney(r.teamDeposit), { maxPx: 160, fontSize: 12, fontWeight: 400, fallbackUnits: 14.0 })));
    g.appendChild(svgEl('text', {
      x: 344, y: 104, 'text-anchor': 'end', 'font-size': 12, fill: 'var(--foreground, #0f172a)', 'clip-path': 'url(#cp-r-r4r)'
    }, truncateSvgText('总实提 ' + fmtRootMoney(r.teamActualWithdraw), { maxPx: 164, fontSize: 12, fontWeight: 400, fallbackUnits: 14.0 })));

    g.appendChild(svgEl('line', { x1: 14, y1: 115, x2: 344, y2: 115, stroke: 'var(--border, #e2e8f0)', 'stroke-width': 1 }));

    // R5: Growth & Stagnation
    g.appendChild(svgEl('text', {
      x: 14, y: 137, 'font-size': 12, fill: 'var(--foreground, #0f172a)', 'clip-path': 'url(#cp-r-r5l)'
    }, truncateSvgText('30天有效+' + r.paidNew30d + '(总+' + r.new30d + ') · 活跃' + r.activeLogin30d, { maxPx: 202, fontSize: 12, fontWeight: 400, fallbackUnits: 15.8 })));
    g.appendChild(svgEl('text', {
      x: 344, y: 137, 'text-anchor': 'end', 'font-size': 12, fill: mutedTextColor(),
      'clip-path': 'url(#cp-r-r5r)'
    }, truncateSvgText(formatCardStagText(r), { maxPx: 128, fontSize: 12, fontWeight: 400, fallbackUnits: 9.6 })));

    // R6: Team Balance & Base
    g.appendChild(svgEl('text', {
      x: 14, y: 161, 'font-size': 12, fill: mutedTextColor(), 'clip-path': 'url(#cp-r-r6l)'
    }, truncateSvgText('团队余额 ' + fmtWan(r.teamBalance), { maxPx: 160, fontSize: 12, fontWeight: 400, fallbackUnits: 14.0 })));
    g.appendChild(svgEl('text', {
      x: 344, y: 161, 'text-anchor': 'end', 'font-size': 12, fill: mutedTextColor(),
      'clip-path': 'url(#cp-r-r6r)'
    }, truncateSvgText('团队底仓 ' + fmtWan(r.teamBase), { maxPx: 164, fontSize: 12, fontWeight: 400, fallbackUnits: 14.0 })));

    return g;
  }

  function buildCompactCard(node) {
    const m = node.metric;
    const isRoot = node.isRoot;
    const isHi = state.highlightedLineage.has(node.key);
    const isSel = !isRoot && state.selectedPhone === m.phone;
    const dimStag = !isRoot && state.activeLens === 'stagnation' && !isHi && !isSel &&
      !(m.isDormant || m.isLyingFlat || m.isShellFission || m.isZeroFissionBleeder);

    const attrs = {
      class: 'tree-card-group',
      transform: 'translate(' + node.x + ',' + node.y + ')',
      'data-depth': isRoot ? '0' : String(m.depth),
      'data-highlighted': isHi ? 'true' : 'false',
      'data-density': 'compact',
      opacity: dimStag ? '0.38' : '1'
    };
    if (isRoot) {
      attrs['data-root-name'] = m.rootName;
      attrs['data-anomaly'] = m.isAnomalyRoot ? 'true' : 'false';
    } else {
      attrs['data-node-phone'] = m.phone;
      attrs['data-selected'] = isSel ? 'true' : 'false';
    }
    const g = svgEl('g', attrs);
    const accent = isRoot
      ? (m.isAnomalyRoot ? 'var(--warning, #d97706)' : 'var(--primary, #2563eb)')
      : getAccentColorForMetric(m);

    g.appendChild(svgEl('rect', {
      class: 'card-bg-rect',
      x: 0, y: 0, width: 260, height: 84, rx: 8,
      fill: 'var(--card, #ffffff)',
      stroke: (isHi || isSel) ? 'var(--primary, #2563eb)' : (isRoot && m.isAnomalyRoot ? 'var(--warning, #d97706)' : 'var(--card-border, var(--border, #cbd5e1))'),
      'stroke-width': (isHi || isSel) ? '2.2' : '1.3',
      'stroke-dasharray': isRoot && m.isAnomalyRoot ? '5,3' : null
    }));
    g.appendChild(svgEl('rect', { x: 0, y: 0, width: 4, height: 84, rx: 2, fill: accent }));

    g.appendChild(svgEl('text', {
      x: 9, y: 22, 'font-size': 13, 'font-weight': 700,
      fill: 'var(--foreground, #0f172a)', 'clip-path': 'url(#cp-c-phone)'
    }, truncateSvgText(isRoot ? m.rootName : m.phone, { maxPx: 103, fontSize: 13, fontWeight: 700, fallbackUnits: 7.05 })));

    g.appendChild(svgEl('text', {
      x: 118, y: 22, 'font-size': 12, 'font-weight': 600,
      fill: isRoot && m.isAnomalyRoot ? accentTextColor('--warning', '#d97706') : mutedTextColor(),
      'clip-path': 'url(#cp-c-lvl)'
    }, truncateSvgText(isRoot ? (m.isAnomalyRoot ? '异常根' : 'L0代理') : ('L' + m.depth), { maxPx: 53, fontSize: 12, fontWeight: 600, fallbackUnits: 4.8 })));

    if (m.directCount > 0) {
      const expAttrs = {
        'data-expanded': node.expanded ? 'true' : 'false',
        role: 'button',
        style: 'cursor:pointer'
      };
      if (isRoot) expAttrs['data-expand-root'] = m.rootName;
      else expAttrs['data-expand-phone'] = m.phone;
      const expG = svgEl('g', expAttrs);
      expG.appendChild(svgEl('rect', {
        x: 174, y: 7, width: 80, height: 20, rx: 5,
        fill: node.expanded ? 'var(--primary, #2563eb)' : 'var(--secondary, var(--background, #f1f5f9))',
        stroke: node.expanded ? 'var(--primary, #2563eb)' : 'var(--card-border, var(--border, #cbd5e1))'
      }));
      expG.appendChild(svgEl('text', {
        x: 214, y: 21, 'text-anchor': 'middle', 'font-size': 12, 'font-weight': 600,
        fill: node.expanded ? 'var(--primary-foreground, var(--background, #ffffff))' : 'var(--foreground, #0f172a)',
        'clip-path': 'url(#cp-c-expand)'
      }, truncateSvgText(formatExpandPillText(node.expanded, m.directCount, m.teamSize), { maxPx: 78, fontSize: 12, fontWeight: 600, fallbackUnits: 9.2, safetyPx: 0.5 })));
      g.appendChild(expG);
    }

    g.appendChild(svgEl('text', {
      x: 10, y: 48, 'font-size': 12, fill: 'var(--foreground, #0f172a)', 'clip-path': 'url(#cp-c-r2l)'
    }, truncateSvgText(m.teamSize + '人 有效+' + m.paidNew30d, { maxPx: 136, fontSize: 12, fontWeight: 400, fallbackUnits: 10.6 })));
    g.appendChild(svgEl('text', {
      x: 252, y: 48, 'text-anchor': 'end', 'font-size': 12, 'font-weight': 700,
      fill: moneyColor(m._teamCashflowBig), 'clip-path': 'url(#cp-c-r2r)'
    }, truncateSvgText(fmtCardSigned(m.teamCashflow), { maxPx: 105, fontSize: 12, fontWeight: 700, fallbackUnits: 9.5 })));

    const badgeTextColor = isRoot
      ? (m.isAnomalyRoot ? accentTextColor('--warning', '#d97706') : accentTextColor('--primary', '#2563eb'))
      : getAccentTextColorForMetric(m);
    g.appendChild(svgEl('text', {
      x: 10, y: 72, 'font-size': 12, fill: badgeTextColor, 'clip-path': 'url(#cp-c-r3l)'
    }, truncateSvgText(compactCardBadgesRaw(m), { maxPx: 158, fontSize: 12, fontWeight: 400, fallbackUnits: 11.8 })));
    g.appendChild(svgEl('text', {
      x: 252, y: 72, 'text-anchor': 'end', 'font-size': 12, fill: mutedTextColor(),
      'clip-path': 'url(#cp-c-r3r)'
    }, truncateSvgText('停滞' + m.stagnantDays + '天', { maxPx: 83, fontSize: 12, fontWeight: 400, fallbackUnits: 7.5 })));

    return g;
  }

  function buildMindMapMemberNode(node, opts) {
    const m = node.metric;
    const maskPhone = !!(opts && opts.maskPhone);
    const sp = node.mmSpec || buildMindMapMemberSpec(m, maskPhone);
    const isHi = state.highlightedLineage.has(m.phone);
    const isSel = !state.selectedIsRoot && (state.selectedKey === m.phone || state.selectedPhone === m.phone);
    const isMultiSel = state.multiSelectedPhones && state.multiSelectedPhones.has(m.phone);
    const cutSet = opts && opts.cutSubtreeSet;
    const isCutPending = !!(cutSet && cutSet.has(m.phone));
    const tagMatchSet = opts && opts.tagMatchSet;
    const dimTag = !!(tagMatchSet && !tagMatchSet.has(m.phone) && !isSel && !isMultiSel);
    const dimStag = state.activeLens === 'stagnation' && !isHi && !isSel && !isMultiSel &&
      !(m.isDormant || m.isLyingFlat || m.isShellFission || m.isZeroFissionBleeder);

    const isFlashing = state.flashPhones && state.flashPhones.has(m.phone) && state.flashPhones.get(m.phone) > Date.now();
    const editingPeers = (opts && opts.editingPeersByPhone) ? opts.editingPeersByPhone.get(m.phone) : null;
    const accentCol = getAccentColorForMetric(m);

    const g = svgEl('g', {
      class: 'tree-card-group' + (isFlashing ? ' remote-flash-card' : '') + (isCutPending ? ' cut-pending-card' : ''),
      'data-node-phone': m.phone,
      'data-depth': String(m.depth),
      'data-selected': (isSel || isMultiSel) ? 'true' : 'false',
      'data-multi-selected': isMultiSel ? 'true' : 'false',
      'data-highlighted': isHi ? 'true' : 'false',
      'data-two-row': sp.isTwoRow ? 'true' : 'false',
      'data-density': 'mindmap',
      transform: 'translate(' + node.x + ',' + node.y + ')',
      opacity: dimTag ? '0.22' : (dimStag ? '0.35' : '1')
    });

    const borderStroke = (editingPeers && editingPeers.length)
      ? '#f59e0b'
      : ((isSel || isMultiSel || isHi)
        ? 'var(--primary, #2563eb)'
        : (state.activeLens === 'full' ? 'var(--card-border, var(--border, #cbd5e1))' : accentCol));
    g.appendChild(svgEl('rect', {
      class: 'card-bg-rect',
      x: 0, y: 0, width: node.w, height: node.h, rx: 7,
      fill: 'var(--card, #ffffff)',
      stroke: borderStroke,
      'stroke-width': isMultiSel ? '2.6' : ((isSel || isHi || (editingPeers && editingPeers.length)) ? '2.2' : '1.15')
    }));

    if (m.directCount > 0 || state.rainbowBranches || state.activeLens !== 'full') {
      g.appendChild(svgEl('rect', {
        x: 0, y: 0, width: 4, height: node.h, rx: 2,
        fill: accentCol
      }));
    }

    const row1BaselineY = sp.isTwoRow ? 21 : (Math.round(node.h / 2) + 4.5);

    const mainText = svgEl('text', { x: 11, y: row1BaselineY });
    mainText.appendChild(svgEl('tspan', {
      'font-size': 12.5, 'font-weight': 600, fill: 'var(--foreground, #0f172a)'
    }, sp.mainLeft));
    mainText.appendChild(svgEl('tspan', {
      dx: 10, 'font-size': 12, 'font-weight': 400, fill: mutedTextColor()
    }, sp.finPart));
    mainText.appendChild(svgEl('tspan', {
      dx: 10, 'font-size': 12, 'font-weight': 700, fill: moneyColor(m._selfCashflowBig)
    }, sp.cfPart));
    g.appendChild(mainText);

    // Inline colored Region (📍 auto / 📌 locked) + Custom Tag pills on Row 1
    if (sp.displayTags && sp.displayTags.length > 0) {
      let tagX = 11 + sp.leftCombinedW;
      const tagY = sp.isTwoRow ? 7 : Math.round((node.h - 19) / 2);
      const maxTagRight = node.w - (m.directCount > 0 ? 38 : 8);
      for (const dt of sp.displayTags) {
        if (tagX + dt.w > maxTagRight) break;
        g.appendChild(svgEl('rect', {
          x: tagX, y: tagY, width: dt.w, height: 19, rx: 9.5,
          fill: dt.bg, stroke: dt.hex, 'stroke-opacity': '0.55', 'stroke-width': 1
        }));
        g.appendChild(svgEl('text', {
          x: tagX + dt.w / 2, y: tagY + 13.2, 'text-anchor': 'middle',
          'font-size': 10.5, 'font-weight': 600, fill: dt.hex,
          'data-card-tag': dt.label
        }, dt.label));
        tagX += dt.w + 5;
      }
      if (sp.extraTagCount > 0 && tagX + 24 <= maxTagRight) {
        g.appendChild(svgEl('rect', {
          x: tagX, y: tagY, width: 24, height: 19, rx: 9.5,
          fill: 'var(--secondary, #f1f5f9)', stroke: 'var(--card-border, #cbd5e1)', 'stroke-width': 1
        }));
        g.appendChild(svgEl('text', {
          x: tagX + 12, y: tagY + 13.2, 'text-anchor': 'middle',
          'font-size': 10, 'font-weight': 700, fill: mutedTextColor()
        }, '+' + sp.extraTagCount));
      }
    }

    // Row 2: Stacked Full-Width Team Summary Pill (for Team Leaders only, ~45% narrower card!)
    if (sp.teamPill) {
      const pillX = 11;
      const pillY = 33;
      const pillH = 23;
      const pillW = Math.max(sp.teamPillW, node.w - 49);
      const pillBg = m._teamCashflowBig > 0n
        ? 'var(--success, #16a34a)'
        : m._teamCashflowBig < 0n
          ? 'var(--error, #dc2626)'
          : 'var(--primary, #2563eb)';
      g.appendChild(svgEl('rect', {
        x: pillX, y: pillY, width: pillW, height: pillH, rx: 5,
        fill: pillBg, 'fill-opacity': '0.12',
        stroke: pillBg, 'stroke-opacity': '0.42', 'stroke-width': 1
      }));
      g.appendChild(svgEl('text', {
        x: pillX + 10, y: pillY + 15.5, 'text-anchor': 'start', 'font-size': 12, 'font-weight': 700,
        'data-team-rollup-pill': m.phone,
        fill: m._teamCashflowBig > 0n
          ? accentTextColor('--success', '#16a34a')
          : m._teamCashflowBig < 0n
            ? accentTextColor('--error', '#dc2626')
            : accentTextColor('--primary', '#2563eb')
      }, sp.teamPill));
    }

    if (isMultiSel) {
      g.appendChild(svgEl('circle', { cx: 2, cy: 2, r: 7.5, fill: '#2563eb', stroke: '#ffffff', 'stroke-width': 1.5 }));
      g.appendChild(svgEl('text', { x: 2, y: 5.5, 'text-anchor': 'middle', 'font-size': 10, 'font-weight': 700, fill: '#ffffff' }, '✓'));
    }

    if (editingPeers && editingPeers.length) {
      const tagTxt = '✏️ ' + editingPeers.slice(0, 2).join('、');
      const tagW = Math.max(54, Math.min(130, tagTxt.length * 10 + 14));
      g.appendChild(svgEl('rect', {
        x: node.w - tagW - 6, y: -13, width: tagW, height: 17, rx: 8,
        fill: '#f59e0b', stroke: '#ffffff', 'stroke-width': 1
      }));
      g.appendChild(svgEl('text', {
        x: node.w - tagW / 2 - 6, y: -1, 'text-anchor': 'middle', 'font-size': 10.5, 'font-weight': 700,
        fill: '#ffffff', 'data-peer-editing': m.phone
      }, tagTxt));
    }

    if (m.directCount > 0) {
      const expX = node.w - 30;
      const expH = 24;
      const expY = Math.round((node.h - expH) / 2);
      const expFill = (state.activeLens === 'full' && state.rainbowBranches) ? accentCol : '#10b981';
      const expG = svgEl('g', {
        'data-expand-phone': m.phone,
        'data-expanded': node.expanded ? 'true' : 'false',
        role: 'button',
        style: 'cursor:pointer'
      });
      expG.appendChild(svgEl('rect', {
        x: expX, y: expY, width: 24, height: expH, rx: 12,
        fill: node.expanded ? expFill : 'var(--secondary, #f1f5f9)',
        stroke: node.expanded ? expFill : 'var(--card-border, #cbd5e1)',
        'stroke-width': 1
      }));
      expG.appendChild(svgEl('text', {
        x: expX + 12, y: expY + 16, 'text-anchor': 'middle', 'font-size': 12, 'font-weight': 700,
        fill: node.expanded ? '#ffffff' : 'var(--foreground, #0f172a)'
      }, node.expanded ? '−' : ('+' + m.directCount)));
      g.appendChild(expG);
    }

    return g;
  }

  function buildMindMapRootNode(node, opts) {
    const r = node.metric;
    const sp = node.mmSpec || buildMindMapRootSpec(r);
    const isAnom = r.isAnomalyRoot;
    const isHi = state.highlightedLineage.has(r.rootName);
    const isSel = state.selectedIsRoot && state.selectedKey === r.rootName;
    const tagMatchSet = opts && opts.tagMatchSet;
    const dimTag = !!(tagMatchSet && !tagMatchSet.has(r.rootName) && !isSel);
    const rainbowCol = (state.activeLens === 'full' && state.rainbowBranches && !isAnom)
      ? getAgencyRainbowColor(r.rootName)
      : (isAnom ? 'var(--warning, #d97706)' : '#10b981');

    const g = svgEl('g', {
      class: 'tree-card-group',
      'data-root-name': r.rootName,
      'data-anomaly': isAnom ? 'true' : 'false',
      'data-depth': '0',
      'data-selected': isSel ? 'true' : 'false',
      'data-highlighted': isHi ? 'true' : 'false',
      'data-two-row': 'true',
      'data-density': 'mindmap',
      transform: 'translate(' + node.x + ',' + node.y + ')',
      opacity: dimTag ? '0.28' : '1'
    });

    const stroke = (isSel || isHi) ? 'var(--primary, #2563eb)' : rainbowCol;
    g.appendChild(svgEl('rect', {
      class: 'card-bg-rect',
      x: 0, y: 0, width: node.w, height: node.h, rx: 8,
      fill: 'var(--card, #ffffff)',
      stroke,
      'stroke-width': (isSel || isHi) ? '2.5' : '1.9',
      'stroke-dasharray': isAnom ? '5,3' : null
    }));
    g.appendChild(svgEl('rect', {
      x: 0, y: 0, width: 5, height: node.h, rx: 2,
      fill: isAnom ? 'var(--warning, #d97706)' : rainbowCol
    }));

    // Row 1: Agency Title + Structural Meta
    const r1Text = svgEl('text', { x: 13, y: 22 });
    r1Text.appendChild(svgEl('tspan', {
      'font-size': 13.5, 'font-weight': 700, fill: 'var(--foreground, #0f172a)'
    }, sp.title));
    if (sp.meta) {
      r1Text.appendChild(svgEl('tspan', {
        dx: 10, 'font-size': 11.5, 'font-weight': 600, fill: mutedTextColor()
      }, sp.meta));
    }
    g.appendChild(r1Text);

    // Row 2: Stacked Team Summary Pill
    const sumX = 13;
    const sumY = 33;
    const sumH = 24;
    const sumW = Math.max(sp.sumW, node.w - (r.directCount > 0 ? 58 : 24));
    const sumBg = r._teamCashflowBig >= 0n ? 'var(--success, #16a34a)' : 'var(--error, #dc2626)';
    g.appendChild(svgEl('rect', {
      x: sumX, y: sumY, width: sumW, height: sumH, rx: 5,
      fill: sumBg, 'fill-opacity': '0.12',
      stroke: sumBg, 'stroke-opacity': '0.40', 'stroke-width': 1
    }));
    g.appendChild(svgEl('text', {
      x: sumX + 10, y: sumY + 16, 'text-anchor': 'start', 'font-size': 12, 'font-weight': 700,
      fill: r._teamCashflowBig >= 0n ? accentTextColor('--success', '#16a34a') : accentTextColor('--error', '#dc2626')
    }, sp.summary));

    if (r.directCount > 0) {
      const expX = node.w - 38;
      const expH = 26;
      const expY = Math.round((node.h - expH) / 2);
      const expG = svgEl('g', {
        'data-expand-root': r.rootName,
        'data-expanded': node.expanded ? 'true' : 'false',
        role: 'button',
        style: 'cursor:pointer'
      });
      expG.appendChild(svgEl('rect', {
        x: expX, y: expY, width: 32, height: expH, rx: 12,
        fill: node.expanded ? rainbowCol : 'var(--secondary, #f1f5f9)',
        stroke: node.expanded ? rainbowCol : 'var(--card-border, #cbd5e1)',
        'stroke-width': 1
      }));
      expG.appendChild(svgEl('text', {
        x: expX + 16, y: expY + 17, 'text-anchor': 'middle', 'font-size': 11.5, 'font-weight': 700,
        fill: node.expanded ? '#ffffff' : 'var(--foreground, #0f172a)'
      }, node.expanded ? ('−' + r.directCount) : ('+' + r.directCount)));
      g.appendChild(expG);
    }

    return g;
  }

  function buildDraftNodeEl(node) {
    const g = svgEl('g', {
      class: 'tree-card-group',
      'data-draft-node': 'true',
      'data-depth': String(node.depth),
      transform: 'translate(' + node.x + ',' + node.y + ')'
    });
    g.appendChild(svgEl('rect', {
      x: 0, y: 0, width: node.w, height: node.h, rx: 8,
      fill: 'var(--primary, #2563eb)', 'fill-opacity': '0.10',
      stroke: 'var(--primary, #2563eb)', 'stroke-width': 2, 'stroke-dasharray': '6,3'
    }));
    const baselineY = Math.round(node.h / 2) + 4.5;
    g.appendChild(svgEl('text', {
      x: 12, y: baselineY, 'font-size': 12.5, 'font-weight': 700,
      fill: accentTextColor('--primary', '#2563eb')
    }, '✨ [L' + node.depth + '] 新下级卡片（在上方录入后按 Enter 保存）'));
    return g;
  }

  function buildTreeLinkPath(parentNode, childNode, isMindmap) {
    const x1 = parentNode.x + parentNode.w;
    const y1 = parentNode.y + parentNode.h / 2;
    const x2 = childNode.x;
    const y2 = childNode.y + childNode.h / 2;
    if (!isMindmap) {
      const mx = x1 + (x2 - x1) / 2;
      return 'M ' + x1 + ' ' + y1 + ' C ' + mx + ' ' + y1 + ', ' + mx + ' ' + y2 + ', ' + x2 + ' ' + y2;
    }
    const dy = y2 - y1;
    if (Math.abs(dy) < 1) {
      return 'M ' + x1 + ' ' + y1 + ' L ' + x2 + ' ' + y2;
    }
    const mx = x1 + Math.min(18, Math.max(10, (x2 - x1) * 0.45));
    const r = Math.min(6, Math.abs(dy) / 2, (x2 - mx) / 2);
    const dir = dy > 0 ? 1 : -1;
    return 'M ' + x1 + ' ' + y1 +
      ' L ' + mx + ' ' + y1 +
      ' L ' + mx + ' ' + (y2 - dir * r) +
      ' Q ' + mx + ' ' + y2 + ', ' + (mx + r) + ' ' + y2 +
      ' L ' + x2 + ' ' + y2;
  }

  function buildOverviewLodNode(node, opts) {
    const isRoot = !!node.isRoot;
    const m = node.metric;
    const isSel = isRoot
      ? (state.selectedIsRoot && state.selectedKey === m.rootName)
      : (!state.selectedIsRoot && (state.selectedKey === m.phone || state.selectedPhone === m.phone));
    const isMultiSel = !isRoot && state.multiSelectedPhones && state.multiSelectedPhones.has(m.phone);
    const isHi = isRoot ? state.highlightedLineage.has(m.rootName) : state.highlightedLineage.has(m.phone);
    const tagMatchSet = opts && opts.tagMatchSet;
    const key = isRoot ? m.rootName : m.phone;
    const dimTag = !!(tagMatchSet && !tagMatchSet.has(key) && !isSel && !isMultiSel);
    const fillCol = isRoot
      ? (m.isAnomalyRoot ? '#d97706' : (state.activeLens === 'full' && state.rainbowBranches ? getAgencyRainbowColor(m.rootName) : '#2563eb'))
      : (state.activeLens !== 'full'
        ? getAccentColorForMetric(m)
        : (state.rainbowBranches ? getAgencyRainbowColor(m.topAgency) : (m.directCount > 0 ? '#10b981' : '#64748b')));

    const attrs = {
      class: 'tree-card-group',
      'data-depth': String(node.depth),
      'data-selected': (isSel || isMultiSel) ? 'true' : 'false',
      'data-multi-selected': isMultiSel ? 'true' : 'false',
      'data-lod-node': 'overview',
      transform: 'translate(' + node.x + ',' + node.y + ')',
      opacity: dimTag ? '0.18' : '1'
    };
    if (isRoot) attrs['data-root-name'] = m.rootName;
    else attrs['data-node-phone'] = m.phone;
    const g = svgEl('g', attrs);
    const strokeW = (isSel || isMultiSel || isHi) ? Math.max(4, Math.min(28, 3.0 / Math.max(state.viewport.scale, 0.015))) : 0;
    g.appendChild(svgEl('rect', {
      class: 'card-bg-rect',
      x: 0,
      y: 0,
      width: node.w,
      height: Math.max(node.h, isRoot ? 56 : 30),
      rx: 6,
      fill: fillCol,
      'fill-opacity': isRoot ? '0.94' : (m.directCount > 0 ? '0.84' : '0.62'),
      stroke: (isSel || isMultiSel || isHi) ? '#2563eb' : 'none',
      'stroke-width': strokeW
    }));
    return g;
  }

  function fmtCompactWan(val) {
    const num = Number(val || 0);
    if (!Number.isFinite(num) || Math.abs(num) < 0.01) return '0';
    const sign = num > 0 ? '+' : '-';
    const abs = Math.abs(num);
    if (abs >= 10000) return sign + (abs / 10000).toFixed(1) + '万';
    return sign + Math.round(abs).toLocaleString('en-US');
  }

  // v4.1 (v1.2.1): Mid-Zoom White-BG Large-Font Summary Card (8% ~ 28%)
  // Keeps cards crisp, pure white/dark, rainbow-accented, and instantly readable even when zoomed out 4x-12x!
  function buildSummaryLodNode(node, opts) {
    const isRoot = !!node.isRoot;
    const m = node.metric;
    const isSel = isRoot
      ? (state.selectedIsRoot && state.selectedKey === m.rootName)
      : (!state.selectedIsRoot && (state.selectedKey === m.phone || state.selectedPhone === m.phone));
    const isMultiSel = !isRoot && state.multiSelectedPhones && state.multiSelectedPhones.has(m.phone);
    const isHi = isRoot ? state.highlightedLineage.has(m.rootName) : state.highlightedLineage.has(m.phone);
    const tagMatchSet = opts && opts.tagMatchSet;
    const cutSubtreeSet = opts && opts.cutSubtreeSet;
    const key = isRoot ? m.rootName : m.phone;
    const dimTag = !!(tagMatchSet && !tagMatchSet.has(key) && !isSel && !isMultiSel);
    const isCut = !!(cutSubtreeSet && !isRoot && cutSubtreeSet.has(m.phone));

    const accentCol = isRoot
      ? (m.isAnomalyRoot ? '#d97706' : (state.activeLens === 'full' && state.rainbowBranches ? getAgencyRainbowColor(m.rootName) : '#2563eb'))
      : (state.activeLens !== 'full'
        ? getAccentColorForMetric(m)
        : (state.rainbowBranches ? getAgencyRainbowColor(m.topAgency) : (m.directCount > 0 ? '#10b981' : '#64748b')));

    const isTeam = !isRoot && m.directCount > 0;
    const cardH = Math.max(node.h, isRoot ? 64 : (isTeam ? 62 : 34));
    const curScale = Math.max(state.viewport.scale, LOD_OVERVIEW_THRESHOLD);
    const borderW = (isSel || isMultiSel || isHi)
      ? Math.max(3.2, Math.min(9, 2.2 / curScale))
      : Math.max(1.8, Math.min(4.8, 0.9 / curScale));

    const attrs = {
      class: 'tree-card-group' + (isCut ? ' cut-source-node' : ''),
      'data-depth': String(node.depth),
      'data-selected': (isSel || isMultiSel) ? 'true' : 'false',
      'data-multi-selected': isMultiSel ? 'true' : 'false',
      'data-highlighted': isHi ? 'true' : 'false',
      'data-lod-node': 'summary',
      transform: 'translate(' + node.x + ',' + node.y + ')',
      opacity: dimTag ? '0.18' : (isCut ? '0.52' : '1')
    };
    if (isRoot) attrs['data-root-name'] = m.rootName;
    else attrs['data-node-phone'] = m.phone;
    const g = svgEl('g', attrs);

    // Pure crisp white/dark card background (zero solid-green wall!)
    g.appendChild(svgEl('rect', {
      class: 'card-bg-rect',
      x: 0,
      y: 0,
      width: node.w,
      height: cardH,
      rx: 8,
      fill: 'var(--card, #ffffff)',
      stroke: (isSel || isMultiSel || isHi) ? '#2563eb' : accentCol,
      'stroke-opacity': (isSel || isMultiSel || isHi) ? '1' : '0.78',
      'stroke-width': borderW,
      'stroke-dasharray': isCut ? '10,6' : null
    }));

    // Left rainbow / lens accent stripe for instant branch identity
    const stripeW = isRoot ? 16 : (isTeam ? 14 : 10);
    g.appendChild(svgEl('rect', {
      x: 0,
      y: 0,
      width: stripeW,
      height: cardH,
      rx: 4,
      fill: accentCol,
      'fill-opacity': isRoot ? '0.96' : (isTeam ? '0.90' : '0.72')
    }));

    // High-contrast large world-space summary label (stays crisp & legible at 8% ~ 28%)
    const fontSize = isRoot ? 42 : (isTeam ? 38 : 25);
    const fontWeight = isRoot ? 800 : (isTeam ? 700 : 600);
    const textX = stripeW + 14;
    const baselineY = Math.round(cardH * 0.5 + fontSize * 0.36);

    let mainLabel = '';
    let suffixText = '';
    let suffixColor = 'var(--muted-foreground, #64748b)';
    if (isRoot) {
      mainLabel = m.rootName + ' · ' + m.teamSize + '人';
      const cf = Number(m.teamCashflow || 0);
      if (Math.abs(cf) >= 1) {
        suffixText = fmtCompactWan(cf);
        suffixColor = cf >= 0 ? '#059669' : '#dc2626';
      }
    } else if (isTeam) {
      const idStr = m.name ? (m.name + ' ' + m.phone) : m.phone;
      const ri = getNodeRegionInfo(m.note);
      const regShort = ri.region ? (' · ' + ri.region.split('·')[0]) : '';
      mainLabel = idStr + ' · ' + m.teamSize + '人' + regShort;
      const cf = Number(m.teamCashflow || 0);
      if (Math.abs(cf) >= 1) {
        suffixText = fmtCompactWan(cf);
        suffixColor = cf >= 0 ? '#059669' : '#dc2626';
      }
    } else {
      const idStr = m.name ? (m.name + ' ' + m.phone) : m.phone;
      const ri = getNodeRegionInfo(m.note);
      mainLabel = idStr + (ri.region ? (' · ' + ri.region) : '');
    }

    let suffixW = 0;
    const suffixFontSize = isRoot ? 34 : 30;
    if (suffixText && node.w >= 340) {
      suffixW = measureSvgTextPx(suffixText, suffixFontSize, 700) + 18;
    } else {
      suffixText = '';
    }

    const availW = Math.max(40, node.w - textX - 12 - suffixW);
    const fittedMain = truncateSvgText(mainLabel, { maxPx: availW, fontSize, fontWeight });
    g.appendChild(svgEl('text', {
      x: textX,
      y: baselineY,
      'font-size': fontSize,
      'font-weight': fontWeight,
      fill: 'var(--foreground, #0f172a)'
    }, fittedMain));

    if (suffixText) {
      g.appendChild(svgEl('text', {
        x: node.w - 14,
        y: Math.round(cardH * 0.5 + suffixFontSize * 0.35),
        'text-anchor': 'end',
        'font-size': suffixFontSize,
        'font-weight': 700,
        fill: suffixColor
      }, suffixText));
    }

    return g;
  }

  // M4: High-DPI 60fps Bottom-Right Radar Minimap
  let minimapTransform = null;
  function syncMinimapVisibility() {
    const box = document.getElementById('tree-minimap-box');
    const btn = document.getElementById('tree-minimap-toggle-btn');
    if (!box || !btn) return;
    const hasData = state.records.length > 0;
    if (!hasData) {
      box.classList.add('hidden');
      btn.classList.add('hidden');
      return;
    }
    box.classList.toggle('hidden', !state.minimapOpen);
    btn.classList.toggle('hidden', state.minimapOpen);
    if (state.minimapOpen) renderTreeMinimap();
  }

  function renderTreeMinimap() {
    if (!state.minimapOpen || !state.lastLayout || state.records.length === 0) return;
    const canvas = document.getElementById('tree-minimap-canvas');
    const svg = document.getElementById('tree-svg');
    if (!canvas || !svg) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const dpr = Math.max(2, Math.min(4, Number(window.devicePixelRatio) || 1));
    const targetW = Math.round(212 * dpr);
    const targetH = Math.round(136 * dpr);
    if (canvas.width !== targetW || canvas.height !== targetH) {
      canvas.width = targetW;
      canvas.height = targetH;
    }
    const cw = canvas.width;
    const ch = canvas.height;
    const layout = state.lastLayout;
    const pad = Math.round(6 * dpr);
    const worldW = Math.max(100, layout.maxX - layout.minX);
    const worldH = Math.max(100, layout.maxY - layout.minY);
    const scale = Math.min((cw - pad * 2) / worldW, (ch - pad * 2) / worldH);
    const ox = pad + (cw - pad * 2 - worldW * scale) / 2 - layout.minX * scale;
    const oy = pad + (ch - pad * 2 - worldH * scale) / 2 - layout.minY * scale;
    minimapTransform = { scale, ox, oy, cw, ch };

    ctx.clearRect(0, 0, cw, ch);
    const isDark = document.documentElement.classList.contains('dark') || document.body.classList.contains('dark');
    ctx.fillStyle = isDark ? '#0f172a' : '#f8fafc';
    ctx.fillRect(0, 0, cw, ch);

    // Draw nodes as crisp colored micro-blocks
    for (const n of layout.nodes) {
      if (n.isDraft) continue;
      const mx = ox + n.x * scale;
      const my = oy + n.y * scale;
      const mw = Math.max(2.5, n.w * scale);
      const mh = Math.max(1.8, n.h * scale);
      if (n.isRoot) {
        ctx.fillStyle = n.metric.isAnomalyRoot ? '#d97706' : (state.rainbowBranches ? getAgencyRainbowColor(n.metric.rootName) : '#2563eb');
      } else if (state.multiSelectedPhones && state.multiSelectedPhones.has(n.key)) {
        ctx.fillStyle = '#2563eb';
      } else if (state.activeLens === 'full' && state.rainbowBranches && n.metric) {
        ctx.fillStyle = getAgencyRainbowColor(n.metric.topAgency);
      } else {
        ctx.fillStyle = (n.metric && n.metric.directCount > 0) ? '#10b981' : '#94a3b8';
      }
      ctx.globalAlpha = n.isRoot ? 0.95 : (n.metric && n.metric.directCount > 0 ? 0.8 : 0.55);
      ctx.fillRect(mx, my, mw, mh);
    }
    ctx.globalAlpha = 1;

    // Draw current viewport rectangle in translucent royal blue
    const rect = svg.getBoundingClientRect();
    const vw = rect.width || 1200;
    const vh = rect.height || 700;
    const curK = Math.max(state.viewport.scale, 0.005);
    const visX = -state.viewport.tx / curK;
    const visY = -state.viewport.ty / curK;
    const visW = vw / curK;
    const visH = vh / curK;

    const rx = Math.max(1, Math.min(cw - 6, ox + visX * scale));
    const ry = Math.max(1, Math.min(ch - 6, oy + visY * scale));
    const rw = Math.max(10, Math.min(cw - rx - 1, visW * scale));
    const rh = Math.max(8, Math.min(ch - ry - 1, visH * scale));
    ctx.fillStyle = 'rgba(37, 99, 235, 0.16)';
    ctx.strokeStyle = '#2563eb';
    ctx.lineWidth = 2;
    ctx.fillRect(rx, ry, rw, rh);
    ctx.strokeRect(rx, ry, rw, rh);
  }

  function panViewportFromMinimapEvent(e) {
    if (!minimapTransform) return;
    const canvas = document.getElementById('tree-minimap-canvas');
    const svg = document.getElementById('tree-svg');
    if (!canvas || !svg) return;
    const cRect = canvas.getBoundingClientRect();
    const cx = (e.clientX - cRect.left) * (canvas.width / Math.max(cRect.width, 1));
    const cy = (e.clientY - cRect.top) * (canvas.height / Math.max(cRect.height, 1));
    const wx = (cx - minimapTransform.ox) / minimapTransform.scale;
    const wy = (cy - minimapTransform.oy) / minimapTransform.scale;
    const sRect = svg.getBoundingClientRect();
    const vw = sRect.width || 1200;
    const vh = sRect.height || 700;
    state.viewport.tx = vw / 2 - wx * state.viewport.scale;
    state.viewport.ty = vh / 2 - wy * state.viewport.scale;
    applyViewportTransformOnly();
    scheduleCullIfNeeded();
  }

  function updateTreeStatusText() {
    const statusEl = document.getElementById('tree-status-text');
    if (statusEl && state.metrics && state.lastLayout) {
      const rendered = (state.renderedNodeCount !== null && state.renderedNodeCount !== undefined)
        ? state.renderedNodeCount
        : state.lastLayout.nodes.length;
      const pct = state.viewport.scale < 0.1
        ? (state.viewport.scale * 100).toFixed(1) + '%'
        : Math.round(state.viewport.scale * 100) + '%';
      const lodTag = state.lodMode === 'overview'
        ? ' · 🔭 全景鸟瞰'
        : (state.lodMode === 'summary' ? ' · 🔍 大字概览' : '');
      statusEl.textContent = '已展开 ' + state.lastLayout.nodes.length + ' 节点（渲染 ' + rendered + '） · 全表 ' +
        state.metrics.summary.totalMembers + ' 人 · 缩放 ' + pct + lodTag;
    }
  }

  function applyViewportTransformOnly() {
    const vpG = document.getElementById('tree-viewport-g');
    const vpBox = document.getElementById('tree-viewport-box');
    const svg = document.getElementById('tree-svg');
    const { tx, ty, scale } = state.viewport;
    const txStr = tx.toFixed(2);
    const tyStr = ty.toFixed(2);
    const scaleStr = scale.toFixed(4);
    if (vpG) {
      vpG.setAttribute('transform', 'translate(' + txStr + ', ' + tyStr + ') scale(' + scaleStr + ')');
      vpG.setAttribute('data-tx', txStr);
      vpG.setAttribute('data-ty', tyStr);
      vpG.setAttribute('data-scale', scaleStr);
    }
    if (vpBox) {
      vpBox.setAttribute('data-tx', txStr);
      vpBox.setAttribute('data-ty', tyStr);
      vpBox.setAttribute('data-scale', scaleStr);
      vpBox.setAttribute('data-lod', state.lodMode);
    }
    if (svg) {
      svg.setAttribute('data-lod', state.lodMode);
    }
    syncLevelRuler();
    updateTreeStatusText();
    renderTreeMinimap();
  }

  function syncLevelRuler() {
    const ruler = document.getElementById('level-ruler');
    if (!ruler || !state.lastLayout) return;
    if (state.records.length === 0) {
      ruler.innerHTML = '';
      return;
    }
    const isMindmap = state.cardDensity === 'mindmap';
    const geo = getGeo();
    const { tx, scale } = state.viewport;
    const { maxCol, baseDepth, colXs, colWs } = state.lastLayout;

    ruler.innerHTML = '';
    let lastRightPx = -1e9;
    for (let c = 0; c <= maxCol; c++) {
      const actualDepth = baseDepth + c;
      const baseX = (isMindmap && colXs && colXs[c] !== undefined) ? colXs[c] : (c * geo.colStep);
      const rawW = (isMindmap && colWs && colWs[c] !== undefined) ? Math.min(colWs[c], 260) : geo.cardW;
      const left = tx + baseX * scale;
      const colW = Math.max(46, Math.min(240, rawW * scale));
      // Anti-overlap sparse thinning at panoramic low zoom levels
      if (left < lastRightPx + 4) continue;
      lastRightPx = left + colW;
      const shortMode = colW < 115;
      let label;
      if (state.focusRootPhone) {
        label = c === 0 ? (shortMode ? 'L' + actualDepth : '聚焦根 (L' + actualDepth + ')') : ('L' + actualDepth);
      } else if (actualDepth === 0) {
        label = shortMode ? 'L0' : '顶层代理 (L0)';
      } else if (actualDepth === 1) {
        label = shortMode ? 'L1' : 'L1 直推';
      } else if (actualDepth === 2) {
        label = shortMode ? 'L2' : 'L2 下下级';
      } else {
        label = 'L' + actualDepth;
      }
      const div = document.createElement('div');
      div.className = 'ruler-col-label';
      div.setAttribute('data-ruler-level', String(actualDepth));
      div.style.transform = 'translate3d(' + left.toFixed(2) + 'px, 0, 0)';
      div.style.width = colW.toFixed(2) + 'px';
      div.textContent = label;
      ruler.appendChild(div);
    }
  }

  function computeTagFilterMatchSet() {
    if (!state.tagFilter || state.tagFilter === 'ALL' || !state.metrics) return null;
    const set = new Set();
    for (const r of state.records) {
      if (recordMatchesTagFilter(r, state.tagFilter)) {
        set.add(r.phone);
        const xm = state.metrics.byPhone[r.phone];
        if (xm) {
          set.add(xm.topAgency);
          for (const anc of getAncestorPhones(r.phone)) set.add(anc);
        }
      }
    }
    return set;
  }

  function renderTreeSvg(recomputeLayout) {
    const emptyCard = document.getElementById('empty-workspace-card');
    if (emptyCard) {
      emptyCard.classList.toggle('hidden', state.records.length > 0);
    }
    if (recomputeLayout !== false || !state.lastLayout) {
      state.lastLayout = computeTreeLayout();
    }
    const layout = state.lastLayout;
    const isMindmap = state.cardDensity === 'mindmap';
    const geo = getGeo();
    const svg = document.getElementById('tree-svg');
    const linksLayer = document.getElementById('tree-links-layer');
    const nodesLayer = document.getElementById('tree-nodes-layer');
    if (!svg || !linksLayer || !nodesLayer) return;
    syncMeasureFontFamily(true);

    const curLod = getLodModeForScale(state.viewport.scale);
    const isOverviewLod = curLod === 'overview';
    const isSummaryLod = curLod === 'summary';
    state.lodMode = curLod;

    // In extreme panoramic LOD overview mode (<8%), disable culling so the ENTIRE tree renders seamlessly at 60fps
    const useCulling = !isOverviewLod && layout.nodes.length > 250;
    let visMinX = -Infinity, visMaxX = Infinity, visMinY = -Infinity, visMaxY = Infinity;
    if (useCulling) {
      const rect = svg.getBoundingClientRect();
      const vw = rect.width || 1200;
      const vh = rect.height || 700;
      const { tx, ty, scale } = state.viewport;
      const overscanY = 700;
      const overscanX = Math.max(600, Math.min(layout.maxCol || 0, 14) * geo.colStep * scale);
      visMinX = (-tx - overscanX) / scale;
      visMaxX = (vw - tx + overscanX) / scale;
      visMinY = (-ty - overscanY) / scale;
      visMaxY = (vh - ty + overscanY) / scale;
      state.cullAnchor = { tx, ty, scale };
    } else {
      state.cullAnchor = { tx: state.viewport.tx, ty: state.viewport.ty, scale: state.viewport.scale };
    }

    const visibleKeySet = new Set();
    const nodesToRender = [];
    for (const n of layout.nodes) {
      const forced = n.isDraft || state.highlightedLineage.has(n.key) || state.selectedPhone === n.key || state.selectedKey === n.key || state.focusRootPhone === n.key || (state.multiSelectedPhones && state.multiSelectedPhones.has(n.key));
      const inBounds = !useCulling || forced || (
        n.x + n.w >= visMinX && n.x <= visMaxX && n.y + n.h >= visMinY && n.y <= visMaxY
      );
      if (inBounds) {
        visibleKeySet.add(n.key);
        nodesToRender.push(n);
      }
    }

    const tagMatchSet = computeTagFilterMatchSet();
    const cutSubtreeSet = (state.cutBranchPhones && state.cutBranchPhones.length > 0) ? collectSubtreePhones(state.cutBranchPhones) : null;

    const linksFrag = document.createDocumentFragment();
    const lodStrokeW = isOverviewLod
      ? Math.max(2.5, Math.min(18, 1.35 / Math.max(state.viewport.scale, 0.015)))
      : (isSummaryLod ? Math.max(2.0, Math.min(5.5, 1.15 / Math.max(state.viewport.scale, 0.08))) : 0);
    for (const lk of layout.links) {
      if (useCulling && !visibleKeySet.has(lk.parent.key) && !visibleKeySet.has(lk.child.key)) continue;
      const st = getLinkStyle(lk.child);
      const d = buildTreeLinkPath(lk.parent, lk.child, isMindmap);
      const dimLink = tagMatchSet && !tagMatchSet.has(lk.child.key);
      linksFrag.appendChild(svgEl('path', {
        d,
        fill: 'none',
        stroke: st.stroke,
        'stroke-width': (isOverviewLod || isSummaryLod) ? Math.max(st.width, lodStrokeW) : st.width,
        'stroke-dasharray': isOverviewLod ? null : (st.dash || null),
        opacity: dimLink ? 0.14 : (isOverviewLod ? 0.85 : (isSummaryLod ? 0.92 : st.opacity))
      }));
    }

    const nodesFrag = document.createDocumentFragment();
    if (!isOverviewLod) {
      for (const div of layout.dividers) {
        if (useCulling && (div.y + geo.dividerH < visMinY || div.y > visMaxY)) continue;
        const dg = svgEl('g', { transform: 'translate(0,' + div.y + ')' });
        dg.appendChild(svgEl('rect', {
          x: 0, y: 0, width: Math.max(geo.cardW, 560), height: geo.dividerH, rx: 8,
          fill: 'var(--warning, #d97706)', 'fill-opacity': '0.13',
          stroke: 'var(--warning, #d97706)', 'stroke-dasharray': '5,3'
        }));
        dg.appendChild(svgEl('text', {
          x: 12, y: 20, 'font-size': isSummaryLod ? 20 : 12, 'font-weight': 700, fill: accentTextColor('--warning', '#d97706')
        }, div.label + ' (' + div.count + ')'));
        nodesFrag.appendChild(dg);
      }
    }

    const editingPeersByPhone = getEditingPeersByPhone();
    const cardOpts = { editingPeersByPhone, tagMatchSet, cutSubtreeSet };
    for (const n of nodesToRender) {
      let cardEl;
      if (n.isDraft) {
        cardEl = buildDraftNodeEl(n);
      } else if (isOverviewLod) {
        cardEl = buildOverviewLodNode(n, cardOpts);
      } else if (isSummaryLod) {
        cardEl = buildSummaryLodNode(n, cardOpts);
      } else if (isMindmap) {
        cardEl = n.isRoot ? buildMindMapRootNode(n, cardOpts) : buildMindMapMemberNode(n, cardOpts);
      } else if (state.cardDensity === 'compact') {
        cardEl = buildCompactCard(n);
      } else {
        cardEl = n.isRoot ? buildFullRootCard(n) : buildFullMemberCard(n);
      }
      nodesFrag.appendChild(cardEl);
    }

    linksLayer.innerHTML = '';
    nodesLayer.innerHTML = '';
    linksLayer.appendChild(linksFrag);
    nodesLayer.appendChild(nodesFrag);

    state.renderedNodeCount = nodesToRender.length;
    applyViewportTransformOnly();
    syncMinimapVisibility();

    const legendEl = document.getElementById('tree-legend-text');
    if (legendEl) {
      if (state.activeLens === 'full') {
        legendEl.textContent = '🖱️ 右键长按拖画布 · 短点右键菜单 · 左键框选/长按拖至目标右侧连线换上级 · 左键双击原位编辑 · Tab 建下级 · Backspace 删 · Ctrl+X/V 剪贴 · ↑↓←→ 导航';
      } else if (state.activeLens === 'growth') {
        legendEl.textContent = '🚀 发展最快透镜：绿=爆发(有效≥10) · 蓝=增长 · 橙=萌芽 · 红虚线=🫧空壳裂变';
      } else if (state.activeLens === 'cashflow') {
        legendEl.textContent = '💰 现金流透镜：深绿=💎现金牛(≥5万) · 绿=正现金流 · 红=🩸失血 · 线宽∝现金流绝对值';
      } else {
        legendEl.textContent = '🧊 长期不发展透镜（≥' + state.stagnantThreshold + '天）：灰=💀彻底休眠 · 橙=🛋️在线躺平 · 红=🚫零裂变抽血';
      }
    }
    updateTreeStatusText();
  }

  function scheduleCullIfNeeded() {
    if (!state.lastLayout) return;
    const wantsLod = getLodModeForScale(state.viewport.scale);
    const crossedLod = wantsLod !== state.lodMode;
    if (!crossedLod && (wantsLod === 'overview' || state.lastLayout.nodes.length <= 250)) return;
    if (!crossedLod) {
      const dx = Math.abs(state.viewport.tx - state.cullAnchor.tx);
      const dy = Math.abs(state.viewport.ty - state.cullAnchor.ty);
      const relDs = Math.abs(state.viewport.scale - state.cullAnchor.scale) / Math.max(state.cullAnchor.scale, 0.01);
      if (dx < 140 && dy < 140 && relDs < 0.14) return;
    }
    if (state.cullRaf) return;
    state.cullRaf = window.requestAnimationFrame(() => {
      state.cullRaf = 0;
      renderTreeSvg(false);
    });
  }

  function resetViewportToOrigin() {
    const mobile = window.innerWidth < 640;
    const tx = mobile ? 12 : 24;
    let ty = mobile ? 12 : 20;
    if (state.cardDensity === 'mindmap' && state.lastLayout && state.lastLayout.nodes.length > 0) {
      const svg = document.getElementById('tree-svg');
      const rect = svg ? svg.getBoundingClientRect() : { height: 680 };
      const vh = rect.height || 680;
      const firstRoot = state.lastLayout.nodes.find((n) => n.col === 0);
      if (firstRoot) {
        const treeH = state.lastLayout.maxY - state.lastLayout.minY;
        if (treeH > vh - 40 && firstRoot.y > vh * 0.35) {
          ty = Math.round(vh / 2 - (firstRoot.y + firstRoot.h / 2));
        }
      }
    }
    state.viewport = { tx, ty, scale: 1.0 };
    renderTreeSvg(false);
  }

  function fitTreeView() {
    const svg = document.getElementById('tree-svg');
    if (!svg || !state.lastLayout || !state.lastLayout.nodes.length) return;
    const rect = svg.getBoundingClientRect();
    const vw = rect.width || 1200;
    const vh = rect.height || 680;
    const { minX, minY, maxX, maxY } = state.lastLayout;
    const bw = Math.max(100, maxX - minX);
    const bh = Math.max(100, maxY - minY);
    const k = Math.max(MIN_ZOOM, Math.min(1.0, Math.min((vw - 48) / bw, (vh - 40) / bh)));
    const tx = (vw - bw * k) / 2 - minX * k;
    const ty = (vh - bh * k) / 2 - minY * k;
    state.viewport = { tx, ty, scale: k };
    renderTreeSvg(false);
  }

  /* =========================================================================
   * 7. Unified Locate Flow (Search / Radar / Outline / Breadcrumb -> Tree)
   * ========================================================================= */
  function getAncestorPhones(phone) {
    const m = state.metrics;
    const chain = [];
    if (!m || !m.byPhone[phone] || m.byPhone[phone]._isCycle) return chain;
    const seen = new Set([phone]);
    let cur = m.byPhone[phone].parent;
    while (cur && m.byPhone[cur] && !m.byPhone[cur]._isCycle && !seen.has(cur)) {
      seen.add(cur);
      chain.push(cur);
      cur = m.byPhone[cur].parent;
    }
    chain.reverse();
    return chain;
  }

  function locateMember(phone, openDrawer) {
    const m = state.metrics;
    if (!m || !m.byPhone[phone]) return;
    const target = m.byPhone[phone];

    if (state.activeView !== 'tree') switchView('tree');
    if (state.focusRootPhone) {
      const anc = getAncestorPhones(phone);
      if (phone !== state.focusRootPhone && !anc.includes(state.focusRootPhone)) {
        exitFocusSubtree(false);
      }
    }
    if (state.agencyFilter !== 'ALL' && state.agencyFilter !== target.topAgency) {
      state.agencyFilter = 'ALL';
      const af = document.getElementById('agency-filter');
      if (af) af.value = 'ALL';
    }

    const ancestors = getAncestorPhones(phone);
    state.expandedSet.add(target.topAgency);
    for (const ap of ancestors) state.expandedSet.add(ap);

    state.highlightedLineage = new Set([target.topAgency, ...ancestors, phone]);
    state.selectedPhone = phone;
    state.selectedKey = phone;
    state.selectedIsRoot = false;

    state.lastLayout = computeTreeLayout();
    const placed = state.lastLayout.nodes.find((n) => !n.isRoot && !n.isDraft && n.key === phone);
    if (placed) {
      const svg = document.getElementById('tree-svg');
      const rect = svg ? svg.getBoundingClientRect() : { width: 1200, height: 680 };
      const vw = rect.width || 1200;
      const vh = rect.height || 680;
      const k = Math.max(0.75, Math.min(1.0, state.viewport.scale || 1.0));
      const txVal = (state.cardDensity === 'mindmap' && target.directCount > 0)
        ? Math.round(32 - placed.x * k)
        : (vw / 2 - (placed.x + placed.w / 2) * k);
      state.viewport = {
        tx: txVal,
        ty: vh / 2 - (placed.y + placed.h / 2) * k,
        scale: k
      };
    }
    renderTreeSvg(false);
    if (openDrawer) openEditDrawer(phone);
    focusCanvasViewport();
  }

  function locateRoot(rootName) {
    const m = state.metrics;
    if (!m || !m.byRoot[rootName]) return;
    if (state.activeView !== 'tree') switchView('tree');
    if (state.focusRootPhone) exitFocusSubtree(false);
    if (state.agencyFilter !== 'ALL' && state.agencyFilter !== rootName) {
      state.agencyFilter = 'ALL';
      const af = document.getElementById('agency-filter');
      if (af) af.value = 'ALL';
    }
    state.expandedSet.add(rootName);
    state.selectedKey = rootName;
    state.selectedIsRoot = true;
    state.selectedPhone = null;
    state.highlightedLineage = new Set([rootName]);
    state.lastLayout = computeTreeLayout();
    const placed = state.lastLayout.nodes.find((n) => n.isRoot && n.key === rootName);
    if (placed) {
      const svg = document.getElementById('tree-svg');
      const rect = svg ? svg.getBoundingClientRect() : { height: 680 };
      const vh = rect.height || 680;
      const k = Math.max(0.85, Math.min(1.0, state.viewport.scale || 1.0));
      state.viewport = { tx: 24 - placed.x * k, ty: Math.round(vh / 2 - (placed.y + placed.h / 2) * k), scale: k };
    }
    renderTreeSvg(false);
  }

  /* =========================================================================
   * 8. View 2: Agency Radar & 3-Lens Leaderboards
   * ========================================================================= */
  function renderTagBadgesHtml(tags) {
    return (tags || []).map((t) => {
      let cls = 'badge-neutral';
      if (t.includes('爆发') || t.includes('现金牛') || t.includes('正现金流') || t.includes('活跃')) cls = 'badge-success';
      else if (t.includes('增长')) cls = 'badge-primary';
      else if (t.includes('失血') || t.includes('抽血') || t.includes('空壳')) cls = 'badge-error';
      else if (t.includes('躺平') || t.includes('萌芽')) cls = 'badge-warning';
      return '<span class="badge ' + cls + '">' + escHtml(t) + '</span>';
    }).join(' ');
  }

  function renderRadarView() {
    const m = state.metrics;
    if (!m) return;
    const s = m.summary;

    const kpiBox = document.getElementById('radar-kpi-cards');
    if (kpiBox) {
      kpiBox.innerHTML = [
        { label: '全表唯一会员 / 付费率', val: s.totalMembers + ' 人', sub: '付费 ' + s.paidMembers + ' 人 (' + (s.paidRate * 100).toFixed(1) + '%) · 最深 L' + s.maxDepth, color: 'text-prim' },
        { label: '全表真实存取差（充−实提）', val: fmtSignedMoney(s._totalCashflowBig), sub: '充 ' + fmtWan(s.totalDeposit) + ' / 实提 ' + fmtWan(s.totalActualWithdraw), color: s._totalCashflowBig >= 0n ? 'text-pos' : 'text-neg' },
        { label: '近30天有效充值新增', val: '+' + s.paidNew30d + ' 人', sub: '30天总新增 +' + s.new30d + ' · 空壳分支 ' + s.shellFissionCount + ' 组', color: 'text-pos' },
        { label: '停滞诊断（≥' + m.stagnantThreshold + '天）', val: '💀' + s.dormantCoreCount + ' / 🛋️' + s.lyingFlatCoreCount, sub: '零裂变抽血 ' + s.zeroFissionBleederCount + ' 人 (' + fmtSignedMoney(s._zeroFissionBleederCashflowBig) + ')', color: 'text-warn' }
      ].map((c) =>
        '<div class="surface-card rounded-xl p-3 tabular-nums min-w-0">' +
          '<div class="text-xs text-muted">' + escHtml(c.label) + '</div>' +
          '<div class="text-lg font-bold mt-0.5 ' + c.color + '">' + escHtml(c.val) + '</div>' +
          '<div class="text-xs text-muted mt-0.5">' + escHtml(c.sub) + '</div>' +
        '</div>'
      ).join('');
    }

    const refMeta = document.getElementById('radar-ref-meta');
    if (refMeta) {
      refMeta.textContent = '基准日 ' + m.refDate + ' · 代理线 ' + s.standardRootCount + ' 条 + 异常根 ' + s.anomalyRootCount + ' 组';
    }

    if (!state.radarSelectedAgency || !m.byRoot[state.radarSelectedAgency]) {
      state.radarSelectedAgency = m.roots[0] ? m.roots[0].rootName : '';
    }

    // 1. Agency Table
    const tbody = document.getElementById('radar-agency-tbody');
    if (tbody) {
      tbody.innerHTML = m.roots.map((r) => {
        const selected = r.rootName === state.radarSelectedAgency;
        const catBadge = r.isAnomalyRoot
          ? '<span class="badge badge-warning">⚠️ 待归属异常根</span>'
          : '<span class="badge badge-primary">标准代理线</span>';
        const cfCls = r._teamCashflowBig > 0n ? 'text-pos font-bold' : r._teamCashflowBig < 0n ? 'text-neg font-bold' : 'text-muted';
        return '<tr data-agency-row="' + escHtml(r.rootName) + '" data-selected="' + (selected ? 'true' : 'false') + '" class="cursor-pointer tabular-nums">' +
          '<td class="font-bold">' + (r.isAnomalyRoot ? '⚠️ ' : '🏢 ') + escHtml(r.rootName) + '</td>' +
          '<td>' + catBadge + '</td>' +
          '<td class="font-bold">' + r.teamSize + '</td>' +
          '<td>' + r.directCount + ' / L' + r.subDepth + '</td>' +
          '<td><strong class="text-pos">+' + r.paidNew30d + '</strong> <span class="text-muted">(总+' + r.new30d + ')</span></td>' +
          '<td class="' + cfCls + '">' + fmtSignedMoney(r._teamCashflowBig) + '</td>' +
          '<td>' + fmtMoney(r._teamBalanceBig) + ' / ' + fmtMoney(r._teamBaseBig) + '</td>' +
          '<td>' + r.stagnantDays + '天 / 活跃' + r.activeLogin30d + '</td>' +
          '<td><div class="flex flex-wrap gap-1">' + renderTagBadgesHtml(r.tags) + '</div></td>' +
          '<td><button type="button" class="pill-btn" data-locate-root="' + escHtml(r.rootName) + '">🎯 定位树</button></td>' +
        '</tr>';
      }).join('');
    }

    // 2. Drilldown Panel (L1 & L2 internal branches of selected agency)
    renderRadarDrilldown();

    // 3. Growth Leaderboard + Shell Fission Warning Section
    const growthEl = document.getElementById('radar-growth-list');
    if (growthEl) {
      const topGrowth = m.coreSubteams.slice(0, 15);
      const shells = m.shellFissionMembers.slice(0, 8);
      const shellRoots = m.roots.filter((r) => r.isShellFission);

      let html = topGrowth.map((t, idx) =>
        '<button type="button" data-locate-phone="' + escHtml(t.phone) + '" class="w-full text-left p-2 rounded-lg border border-[var(--border,#e2e8f0)] hover:border-[var(--primary,#2563eb)] flex flex-col gap-1 text-xs tabular-nums cursor-pointer surface-content text-[var(--foreground,#0f172a)]">' +
          '<div class="flex items-center justify-between gap-2">' +
            '<span class="font-bold truncate">#' + (idx + 1) + ' ' + escHtml(t.phone) + ' <span class="text-muted">[L' + t.depth + ' · ' + escHtml(t.topAgency) + ']</span></span>' +
            '<span class="font-bold text-pos shrink-0">有效+' + t.paidNew30d + ' (总+' + t.new30d + ')</span>' +
          '</div>' +
          '<div class="flex flex-wrap items-center justify-between gap-1 text-muted">' +
            '<span>团队 ' + t.teamSize + '人 · 现金流 <strong class="' + (t._teamCashflowBig >= 0n ? 'text-pos' : 'text-neg') + '">' + fmtSignedMoney(t._teamCashflowBig) + '</strong></span>' +
            '<span class="flex flex-wrap gap-1">' + renderTagBadgesHtml(t.tags) + '</span>' +
          '</div>' +
        '</button>'
      ).join('');

      if (shells.length > 0 || shellRoots.length > 0) {
        html += '<div class="pt-2 mt-1 border-t border-[var(--border,#e2e8f0)] space-y-1.5">' +
          '<div class="text-xs font-bold text-neg">🫧 空壳裂变预警（成员分支 ' + m.shellFissionMembers.length + ' 组' +
          (shellRoots.length > 0 ? ' + 异常根 ' + shellRoots.length + ' 组' : '') + '）</div>';
        for (const sr of shellRoots) {
          html += '<button type="button" data-locate-root="' + escHtml(sr.rootName) + '" class="w-full text-left p-2 rounded-lg border flex items-center justify-between gap-2 text-xs tabular-nums cursor-pointer surface-content text-[var(--foreground,#0f172a)]" style="border-color: color-mix(in srgb, var(--error,#dc2626) 45%, var(--border,#e2e8f0));">' +
            '<span class="min-w-0 truncate"><strong>⚠️ ' + escHtml(sr.rootName) + '</strong> <span class="badge badge-error">🫧 空壳裂变</span></span>' +
            '<span class="shrink-0 text-muted">团队' + sr.teamSize + '人 · 0充值</span>' +
          '</button>';
        }
        for (const sh of shells) {
          html += '<button type="button" data-locate-phone="' + escHtml(sh.phone) + '" class="w-full text-left p-2 rounded-lg border flex items-center justify-between gap-2 text-xs tabular-nums cursor-pointer surface-content text-[var(--foreground,#0f172a)]" style="border-color: color-mix(in srgb, var(--error,#dc2626) 45%, var(--border,#e2e8f0));">' +
            '<span class="truncate"><strong>' + escHtml(sh.phone) + '</strong> [L' + sh.depth + '] <span class="badge badge-error">🫧 空壳裂变</span></span>' +
            '<span class="shrink-0 text-muted">团' + sh.teamSize + '人 · 30天+' + sh.new30d + ' · 0充</span>' +
          '</button>';
        }
        html += '</div>';
      }
      growthEl.innerHTML = html || '<div class="text-xs text-muted p-2">暂无核心增长团队</div>';
    }

    // 4. Cashflow Top & Bleeding Top
    const cfEl = document.getElementById('radar-cashflow-list');
    if (cfEl) {
      const topCf = m.coreSubteams
        .filter((t) => t._teamCashflowBig > 0n)
        .sort((a, b) => cmpBig(b._teamCashflowBig, a._teamCashflowBig) || (b.paidNew30d - a.paidNew30d) || (b.teamSize - a.teamSize) || (a.phone < b.phone ? -1 : 1))
        .slice(0, 25);
      cfEl.innerHTML = topCf.map((t, idx) =>
        '<button type="button" data-locate-phone="' + escHtml(t.phone) + '" class="w-full text-left p-2 rounded-lg border border-[var(--border,#e2e8f0)] hover:border-[var(--primary,#2563eb)] flex flex-col gap-0.5 text-xs tabular-nums cursor-pointer surface-content text-[var(--foreground,#0f172a)]">' +
          '<div class="flex items-center justify-between gap-2">' +
            '<span class="font-bold truncate">#' + (idx + 1) + ' ' + escHtml(t.phone) + ' <span class="text-muted">[L' + t.depth + ' · ' + t.teamSize + '人]</span></span>' +
            '<span class="font-bold text-pos shrink-0">' + fmtSignedMoney(t._teamCashflowBig) + '</span>' +
          '</div>' +
          '<div class="flex flex-wrap items-center justify-between gap-1 text-muted">' +
            '<span>下级纯流 ' + fmtSignedMoney(t._subCashflowBig) + '</span>' +
            '<span>余' + fmtWan(t.teamBalance) + ' / 仓' + fmtWan(t.teamBase) + '</span>' +
          '</div>' +
        '</button>'
      ).join('') || '<div class="text-xs text-muted p-2">暂无正现金流核心团队</div>';
    }

    const bleedEl = document.getElementById('radar-bleeding-list');
    if (bleedEl) {
      const topBleed = m.coreSubteams
        .filter((t) => t._teamCashflowBig < 0n)
        .sort((a, b) => cmpBig(a._teamCashflowBig, b._teamCashflowBig) || (b.teamSize - a.teamSize) || (a.phone < b.phone ? -1 : 1))
        .slice(0, 10);
      bleedEl.innerHTML = topBleed.map((t, idx) =>
        '<button type="button" data-locate-phone="' + escHtml(t.phone) + '" class="w-full text-left p-2 rounded-lg border border-[var(--border,#e2e8f0)] hover:border-[var(--error,#dc2626)] flex flex-col gap-0.5 text-xs tabular-nums cursor-pointer surface-content text-[var(--foreground,#0f172a)]">' +
          '<div class="flex items-center justify-between gap-2">' +
            '<span class="font-bold truncate">#' + (idx + 1) + ' ' + escHtml(t.phone) + ' <span class="text-muted">[L' + t.depth + ' · ' + t.teamSize + '人]</span></span>' +
            '<span class="font-bold text-neg shrink-0">' + fmtSignedMoney(t._teamCashflowBig) + '</span>' +
          '</div>' +
          '<div class="flex flex-wrap items-center justify-between gap-1 text-muted">' +
            '<span>个差 ' + fmtSignedMoney(t._selfCashflowBig) + ' · 下级 ' + fmtSignedMoney(t._subCashflowBig) + '</span>' +
            '<span>' + renderTagBadgesHtml(t.tags.slice(0, 2)) + '</span>' +
          '</div>' +
        '</button>'
      ).join('') || '<div class="text-xs text-muted p-2">暂无失血核心团队</div>';
    }

    // 5. Stagnation 3 Sub-Tabs
    renderRadarStagnation();
  }

  function renderRadarDrilldown() {
    const panel = document.getElementById('radar-drilldown-panel');
    const m = state.metrics;
    if (!panel || !m) return;
    const rootName = state.radarSelectedAgency || (m.roots[0] ? m.roots[0].rootName : '');
    const rm = m.byRoot[rootName];
    panel.setAttribute('data-agency', rootName);
    if (!rm) {
      panel.innerHTML = '<div class="text-xs text-muted">暂无可下钻的代理线</div>';
      return;
    }

    const l1Phones = m.rootChildren[rootName] || [];
    const branches = [];
    for (const p1 of l1Phones) {
      if (m.byPhone[p1]) branches.push({ metric: m.byPhone[p1], tier: 'l1' });
      for (const p2 of (m.childrenByPhone[p1] || [])) {
        if (m.byPhone[p2]) branches.push({ metric: m.byPhone[p2], tier: 'l2' });
      }
    }
    const l1Count = branches.filter((entry) => entry.tier === 'l1').length;
    const l2Count = branches.length - l1Count;
    const filtered = branches.filter((entry) => {
      if (state.radarDrillFilter === 'l1') return entry.tier === 'l1';
      if (state.radarDrillFilter === 'l2') return entry.tier === 'l2';
      return true;
    }).map((entry) => entry.metric)
      .sort((a, b) => (b.teamSize - a.teamSize) || (b.paidNew30d - a.paidNew30d) || cmpBig(b._teamCashflowBig, a._teamCashflowBig));

    panel.innerHTML =
      '<div class="flex flex-wrap items-center justify-between gap-2">' +
        '<div class="min-w-0 max-w-full">' +
          '<h3 class="text-sm font-bold">🔎 内部核心分支下钻：' + escHtml(rootName) + ' ' +
            (rm.isAnomalyRoot ? '<span class="badge badge-warning">待归属异常根</span>' : '<span class="badge badge-primary">标准代理线</span>') +
          '</h3>' +
          '<p class="text-xs text-muted tabular-nums">团队 ' + rm.teamSize + ' 人 · L1直推 ' + rm.directCount +
            ' · 现金流 ' + fmtSignedMoney(rm._teamCashflowBig) + ' · 停滞 ' + rm.stagnantDays + ' 天 · 点击任意分支定位到树状图</p>' +
        '</div>' +
        '<div class="flex items-center gap-1.5">' +
          '<button type="button" class="pill-btn" data-drill-filter="all" data-active="' + (state.radarDrillFilter === 'all') + '">L1+L2 (' + branches.length + ')</button>' +
          '<button type="button" class="pill-btn" data-drill-filter="l1" data-active="' + (state.radarDrillFilter === 'l1') + '">仅L1 (' + l1Count + ')</button>' +
          '<button type="button" class="pill-btn" data-drill-filter="l2" data-active="' + (state.radarDrillFilter === 'l2') + '">仅L2 (' + l2Count + ')</button>' +
        '</div>' +
      '</div>' +
      '<div class="radar-grid-2">' +
        (filtered.slice(0, 24).map((b) =>
          '<button type="button" data-locate-phone="' + escHtml(b.phone) + '" class="w-full text-left p-2.5 rounded-lg border border-[var(--border,#e2e8f0)] hover:border-[var(--primary,#2563eb)] flex flex-col gap-1 text-xs tabular-nums cursor-pointer surface-content text-[var(--foreground,#0f172a)]">' +
            '<div class="flex items-center justify-between gap-2">' +
              '<span class="font-bold truncate">' + escHtml(b.phone) + ' <span class="badge badge-neutral">L' + b.depth + '</span> ' + (b.name ? escHtml(b.name) : '') + '</span>' +
              '<span class="font-bold ' + (b._teamCashflowBig >= 0n ? 'text-pos' : 'text-neg') + ' shrink-0">' + fmtSignedMoney(b._teamCashflowBig) + '</span>' +
            '</div>' +
            '<div class="flex flex-wrap items-center justify-between gap-1 text-muted">' +
              '<span>直推' + b.directCount + ' · 团' + b.teamSize + '人 · 有效+' + b.paidNew30d + '(总+' + b.new30d + ') · 停滞' + b.stagnantDays + '天</span>' +
              '<span>下级纯流 ' + fmtSignedMoney(b._subCashflowBig) + '</span>' +
            '</div>' +
            '<div class="flex flex-wrap gap-1">' + renderTagBadgesHtml(b.tags) + '</div>' +
          '</button>'
        ).join('') || '<div class="text-xs text-muted p-2">该筛选条件下无分支</div>') +
      '</div>';
  }

  function renderRadarStagnation() {
    const m = state.metrics;
    if (!m) return;
    const badge = document.getElementById('radar-stag-threshold-badge');
    if (badge) badge.textContent = '阈值 ' + m.stagnantThreshold + '天';

    const tabD = document.getElementById('radar-stagnation-tab-dormant');
    const tabL = document.getElementById('radar-stagnation-tab-lying');
    const tabB = document.getElementById('radar-stagnation-tab-bleeder');
    const listEl = document.getElementById('radar-stagnation-list');
    const sumEl = document.getElementById('radar-stagnation-summary');

    const dCount = m.dormantCoreTeams.length;
    const lCount = m.lyingFlatCoreTeams.length;
    const bCount = m.zeroFissionBleeders.length;

    if (tabD) {
      tabD.textContent = '💀 彻底休眠 (' + dCount + ')';
      tabD.setAttribute('data-count', String(dCount));
      tabD.setAttribute('aria-selected', String(state.radarStagTab === 'dormant'));
      tabD.setAttribute('data-active', String(state.radarStagTab === 'dormant'));
    }
    if (tabL) {
      tabL.textContent = '🛋️ 在线躺平 (' + lCount + ')';
      tabL.setAttribute('data-count', String(lCount));
      tabL.setAttribute('aria-selected', String(state.radarStagTab === 'lying'));
      tabL.setAttribute('data-active', String(state.radarStagTab === 'lying'));
    }
    if (tabB) {
      tabB.textContent = '🚫 零裂变抽血 (' + bCount + ')';
      tabB.setAttribute('data-count', String(bCount));
      tabB.setAttribute('aria-selected', String(state.radarStagTab === 'bleeder'));
      tabB.setAttribute('data-active', String(state.radarStagTab === 'bleeder'));
    }

    let items = [];
    if (state.radarStagTab === 'dormant') {
      items = m.dormantCoreTeams;
      if (sumEl) sumEl.textContent = '核心团队(≥3人) 连续 ≥' + m.stagnantThreshold + ' 天无新增下级且近30天0登录：共 ' + dCount + ' 支团队';
    } else if (state.radarStagTab === 'lying') {
      items = m.lyingFlatCoreTeams;
      if (sumEl) sumEl.textContent = '核心团队(≥3人) 连续 ≥' + m.stagnantThreshold + ' 天无新增下级但近30天仍有登录：共 ' + lCount + ' 支团队';
    } else {
      items = m.zeroFissionBleeders;
      if (sumEl) sumEl.textContent = '直推=0、注册≥' + m.stagnantThreshold + '天且个人净提现抽血：共 ' + bCount + ' 人，合计 ' + fmtSignedMoney(m.summary._zeroFissionBleederCashflowBig);
    }

    if (listEl) {
      listEl.setAttribute('data-stagnation-tab', state.radarStagTab);
      listEl.setAttribute('data-count', String(items.length));
      listEl.setAttribute('data-threshold', String(m.stagnantThreshold));

      if (items.length === 0) {
        listEl.innerHTML = '<div class="text-xs text-muted p-3 text-center">当前阈值（' + m.stagnantThreshold + '天）下无符合条件的记录</div>';
      } else {
        listEl.innerHTML = items.map((t, idx) => {
          const isBleeder = state.radarStagTab === 'bleeder';
          const metricVal = isBleeder ? fmtSignedMoney(t._selfCashflowBig) : ('停滞 ' + t.stagnantDays + '天');
          const metricCls = isBleeder ? 'text-neg font-bold' : 'text-warn font-bold';
          const detail = isBleeder
            ? ('注册 ' + t.selfRegAgeDays + '天 · 充 ' + fmtMoney(t._selfDepositBig) + ' / 实提 ' + fmtMoney(t._selfActualWithdrawBig) + ' · 活跃' + t.selfActiveLogin30d)
            : ('团队 ' + t.teamSize + '人 · 活跃登录 ' + t.activeLogin30d + ' · 团队流 ' + fmtSignedMoney(t._teamCashflowBig));
          return '<button type="button" data-locate-phone="' + escHtml(t.phone) + '" class="w-full text-left p-2 rounded-lg border border-[var(--border,#e2e8f0)] hover:border-[var(--primary,#2563eb)] flex flex-col gap-0.5 text-xs tabular-nums cursor-pointer surface-content text-[var(--foreground,#0f172a)]">' +
            '<div class="flex items-center justify-between gap-2">' +
              '<span class="font-bold truncate">#' + (idx + 1) + ' ' + escHtml(t.phone) + ' <span class="text-muted">[L' + t.depth + ' · ' + escHtml(t.topAgency) + ']</span></span>' +
              '<span class="' + metricCls + ' shrink-0">' + escHtml(metricVal) + '</span>' +
            '</div>' +
            '<div class="text-muted truncate">' + escHtml(detail) + '</div>' +
          '</button>';
        }).join('');
      }
    }
  }

  function getUniqueMetricsList(m) {
    if (!m || !m.byPhone) return [];
    const seen = new Set();
    const out = [];
    for (const r of state.records) {
      if (!r.phone || seen.has(r.phone)) continue;
      const xm = m.byPhone[r.phone];
      if (xm) {
        seen.add(r.phone);
        out.push(xm);
      }
    }
    return out;
  }

  /* =========================================================================
   * 8B. View 2B: Dedicated Region Power Radar & 3-Category Anti-VPN Audit (M13)
   * ========================================================================= */
  const REGION_RADAR_COLORS = ['#2563eb', '#10b981', '#f59e0b', '#ec4899', '#8b5cf6'];

  function computeRegionPowerMetrics(granularity) {
    const m = state.metrics;
    const gran = granularity === 'city' ? 'city' : 'province';
    if (!m) {
      return {
        granularity: gran, buckets: [], totalMembers: 0, totalLocked: 0, totalDepositBig: 0n, totalCashflowBig: 0n,
        vpnAudit: { overseas: [], diffparent: [], empty: [] }
      };
    }
    const refMs = parseDateUtcMs(m.refDate) || Date.now();
    const DAY_MS = 86400000;
    const bucketMap = new Map();
    const vpnAudit = { overseas: [], diffparent: [], empty: [] };

    let totalMembers = 0;
    let totalLocked = 0;
    let totalDepositBig = 0n;
    let totalCashflowBig = 0n;

    const allMembers = getUniqueMetricsList(m);
    const regInfoByPhone = new Map();
    for (const xm of allMembers) {
      regInfoByPhone.set(xm.phone, getNodeRegionInfo(xm.note));
    }

    for (const xm of allMembers) {
      totalMembers++;
      const ri = regInfoByPhone.get(xm.phone);
      if (ri.locked) totalLocked++;
      totalDepositBig += xm._selfDepositBig;
      totalCashflowBig += xm._selfCashflowBig;

      const key = gran === 'city' ? (ri.region || '(未标注地区)') : (ri.province || '(未标注地区)');
      if (!bucketMap.has(key)) {
        bucketMap.set(key, {
          key,
          isUnknown: !ri.region,
          isOverseas: ri.isOverseas,
          members: 0,
          lockedCount: 0,
          leaderCount: 0,
          new30d: 0,
          paidNew30d: 0,
          active30d: 0,
          _depositBig: 0n,
          _actualWithdrawBig: 0n,
          _cashflowBig: 0n,
          _balanceBig: 0n,
          _baseBig: 0n,
          leaders: [],
          memberPhones: []
        });
      }
      const b = bucketMap.get(key);
      b.members++;
      if (ri.locked) b.lockedCount++;
      if (xm.directCount > 0) {
        b.leaderCount++;
        b.leaders.push(xm);
      }
      const regMs = parseDateUtcMs(xm.regTime);
      const loginMs = parseDateUtcMs(xm.lastLoginTime);
      const selfNew30 = regMs !== null && (refMs - regMs) >= 0 && (refMs - regMs) <= 30 * DAY_MS;
      if (selfNew30) {
        b.new30d++;
        if (xm._selfDepositBig > 0n) b.paidNew30d++;
      }
      if (loginMs !== null && (refMs - loginMs) >= 0 && (refMs - loginMs) <= 30 * DAY_MS) {
        b.active30d++;
      }
      b._depositBig += xm._selfDepositBig;
      b._actualWithdrawBig += xm._selfActualWithdrawBig;
      b._cashflowBig += xm._selfCashflowBig;
      b._balanceBig += xm._selfBalanceBig;
      b._baseBig += xm._selfBaseBig;
      b.memberPhones.push(xm.phone);

      // 3-category Suspected VPN / Region Audit classification
      const parentXm = xm.parent && m.byPhone[xm.parent] ? m.byPhone[xm.parent] : null;
      const parentRi = parentXm ? regInfoByPhone.get(parentXm.phone) : null;
      const parentRegion = parentRi ? parentRi.region : '';
      const parentProvince = parentRi ? parentRi.province : '';
      if (!ri.region) {
        vpnAudit.empty.push({ xm, ri, parentPhone: parentXm ? parentXm.phone : '', parentRegion, parentProvince });
      } else if (!ri.locked && ri.isOverseas) {
        vpnAudit.overseas.push({ xm, ri, parentPhone: parentXm ? parentXm.phone : '', parentRegion, parentProvince });
      } else if (!ri.locked && parentProvince && ri.province && ri.province !== parentProvince) {
        vpnAudit.diffparent.push({ xm, ri, parentPhone: parentXm ? parentXm.phone : '', parentRegion, parentProvince });
      }
    }

    const buckets = Array.from(bucketMap.values());
    // Compute normalization denominators across known regions
    const known = buckets.filter((b) => !b.isUnknown);
    const refSet = known.length > 0 ? known : buckets;
    let maxMembers = 1, maxPaidNew = 1, maxPosCf = 1, maxDep = 1, maxLeaders = 1;
    for (const b of refSet) {
      if (b.members > maxMembers) maxMembers = b.members;
      if (b.paidNew30d > maxPaidNew) maxPaidNew = b.paidNew30d;
      const cfNum = bigCentsToNumber(b._cashflowBig);
      if (cfNum > maxPosCf) maxPosCf = cfNum;
      const depNum = bigCentsToNumber(b._depositBig);
      if (depNum > maxDep) maxDep = depNum;
      if (b.leaderCount > maxLeaders) maxLeaders = b.leaderCount;
    }

    for (const b of buckets) {
      b.deposit = bigCentsToNumber(b._depositBig);
      b.actualWithdraw = bigCentsToNumber(b._actualWithdrawBig);
      b.cashflow = bigCentsToNumber(b._cashflowBig);
      b.activeRate = b.members > 0 ? Math.round((b.active30d / b.members) * 100) : 0;
      const sMem = Math.min(100, Math.round((b.members / maxMembers) * 100));
      const sNew = Math.min(100, Math.round((b.paidNew30d / maxPaidNew) * 100));
      const sCf = b.cashflow > 0 ? Math.min(100, Math.round((b.cashflow / maxPosCf) * 100)) : 0;
      const sDep = Math.min(100, Math.round((b.deposit / maxDep) * 100));
      const sLead = Math.min(100, Math.round((b.leaderCount / maxLeaders) * 100));
      const sAct = b.activeRate;
      b.axes = [sMem, sNew, sCf, sDep, sLead, sAct];
      b.powerScore = b.isUnknown
        ? 0
        : Math.round(sNew * 0.28 + sCf * 0.26 + sMem * 0.16 + sDep * 0.12 + sLead * 0.10 + sAct * 0.08);
      b.leaders.sort((a, x) => cmpBig(x._teamCashflowBig, a._teamCashflowBig));
    }

    const sortAudit = (arr) => arr.sort((a, b) => cmpBig(b.xm._teamCashflowBig, a.xm._teamCashflowBig));
    sortAudit(vpnAudit.overseas);
    sortAudit(vpnAudit.diffparent);
    sortAudit(vpnAudit.empty);

    return {
      granularity: gran,
      buckets,
      totalMembers,
      totalLocked,
      totalDepositBig,
      totalCashflowBig,
      vpnAudit
    };
  }

  function buildRegionSpiderSvg(selectedBuckets) {
    const W = 380, H = 316, cx = 190, cy = 158, R = 104;
    const axisLabels = ['会员规模', '30天有效拉新', '净现金流', '总充值额', '团队长密度', '30天活跃率'];
    const N = 6;
    const angleFor = (i) => (-Math.PI / 2) + (i * 2 * Math.PI / N);
    const pt = (i, frac) => {
      const a = angleFor(i);
      return [cx + Math.cos(a) * R * frac, cy + Math.sin(a) * R * frac];
    };

    const parts = [];
    parts.push('<svg data-testid="region-spider-svg" viewBox="0 0 ' + W + ' ' + H + '" style="width:100%;max-width:400px;height:auto;display:block">');

    // 5 concentric hexagonal grid rings
    for (const frac of [0.2, 0.4, 0.6, 0.8, 1.0]) {
      const pts = [];
      for (let i = 0; i < N; i++) {
        const [x, y] = pt(i, frac);
        pts.push(x.toFixed(1) + ',' + y.toFixed(1));
      }
      parts.push('<polygon points="' + pts.join(' ') + '" fill="none" stroke="var(--border,#cbd5e1)" stroke-width="' + (frac === 1 ? '1.3' : '0.8') + '" stroke-dasharray="' + (frac === 1 ? '' : '3,3') + '" />');
    }
    // 6 radial axes + labels
    for (let i = 0; i < N; i++) {
      const [x, y] = pt(i, 1.0);
      parts.push('<line x1="' + cx + '" y1="' + cy + '" x2="' + x.toFixed(1) + '" y2="' + y.toFixed(1) + '" stroke="var(--border,#cbd5e1)" stroke-width="0.9" />');
      const [lx, ly] = pt(i, 1.24);
      const anchor = Math.abs(lx - cx) < 10 ? 'middle' : (lx > cx ? 'start' : 'end');
      parts.push('<text x="' + lx.toFixed(1) + '" y="' + (ly + 4).toFixed(1) + '" text-anchor="' + anchor + '" font-size="11.5" font-weight="700" fill="var(--foreground,#0f172a)">' + axisLabels[i] + '</text>');
    }

    // Overlaid region polygons (up to 5)
    selectedBuckets.forEach((b, idx) => {
      const col = REGION_RADAR_COLORS[idx % REGION_RADAR_COLORS.length];
      const polyPts = [];
      const dots = [];
      for (let i = 0; i < N; i++) {
        const score = Math.max(4, Math.min(100, b.axes[i] || 0));
        const [px, py] = pt(i, score / 100);
        polyPts.push(px.toFixed(1) + ',' + py.toFixed(1));
        const rawTip = i === 0 ? (b.members + '人')
          : i === 1 ? ('30天有效+' + b.paidNew30d + '(总+' + b.new30d + ')')
          : i === 2 ? ('净现金流 ' + fmtSignedMoney(b._cashflowBig))
          : i === 3 ? ('总充值 ' + fmtMoney(b._depositBig))
          : i === 4 ? ('团队长 ' + b.leaderCount + '人')
          : ('30天活跃 ' + b.activeRate + '%');
        dots.push('<circle cx="' + px.toFixed(1) + '" cy="' + py.toFixed(1) + '" r="3.6" fill="' + col + '" stroke="#ffffff" stroke-width="1.2"><title>' + escHtml(b.key + ' · ' + axisLabels[i] + '：' + rawTip + '（' + b.axes[i] + '分）') + '</title></circle>');
      }
      parts.push('<polygon data-radar-region="' + escHtml(b.key) + '" points="' + polyPts.join(' ') + '" fill="' + col + '" fill-opacity="0.18" stroke="' + col + '" stroke-width="2.2" stroke-linejoin="round" />');
      parts.push(dots.join(''));
    });

    parts.push('</svg>');
    return parts.join('');
  }

  function renderRegionRadarView() {
    const kpiEl = document.getElementById('region-kpi-cards');
    const tbody = document.getElementById('region-rank-tbody');
    const spiderWrap = document.getElementById('region-spider-svg-wrap');
    const legendEl = document.getElementById('region-spider-legend');
    const drillEl = document.getElementById('region-drilldown-panel');
    const vpnListEl = document.getElementById('vpn-audit-list');
    if (!kpiEl || !tbody || !spiderWrap) return;

    const rm = computeRegionPowerMetrics(state.regionRadar.granularity);
    const sortBy = state.regionRadar.sortBy || 'power';
    const sorted = rm.buckets.slice().sort((a, b) => {
      if (a.isUnknown !== b.isUnknown) return a.isUnknown ? 1 : -1;
      if (sortBy === 'paidNew30d') return (b.paidNew30d - a.paidNew30d) || (b.new30d - a.new30d) || cmpBig(b._cashflowBig, a._cashflowBig);
      if (sortBy === 'cashflow') return cmpBig(b._cashflowBig, a._cashflowBig) || (b.members - a.members);
      if (sortBy === 'members') return (b.members - a.members) || cmpBig(b._cashflowBig, a._cashflowBig);
      if (sortBy === 'deposit') return cmpBig(b._depositBig, a._depositBig) || (b.members - a.members);
      return (b.powerScore - a.powerScore) || cmpBig(b._cashflowBig, a._cashflowBig);
    });

    const knownSorted = sorted.filter((b) => !b.isUnknown);
    const topPower = knownSorted[0] || null;
    const topCashflow = knownSorted.slice().sort((a, b) => cmpBig(b._cashflowBig, a._cashflowBig))[0] || null;
    const vpnTotal = rm.vpnAudit.overseas.length + rm.vpnAudit.diffparent.length + rm.vpnAudit.empty.length;

    // Top 4 KPI Cards
    kpiEl.innerHTML = [
      '<div class="surface-card rounded-xl p-3 space-y-1">' +
        '<div class="text-xs text-muted">📍 覆盖地区数 / 人工锁定率</div>' +
        '<div class="text-lg font-bold tabular-nums">' + knownSorted.length + ' 个' + (rm.granularity === 'city' ? '城市' : '省/区') + '</div>' +
        '<div class="text-xs text-muted tabular-nums">已人工 📌 锁定 ' + rm.totalLocked + ' / ' + rm.totalMembers + ' 人</div>' +
      '</div>',
      '<div class="surface-card rounded-xl p-3 space-y-1">' +
        '<div class="text-xs text-muted">🔥 综合战力最猛地区</div>' +
        '<div class="text-lg font-bold text-prim truncate">' + escHtml(topPower ? topPower.key : '—') + '</div>' +
        '<div class="text-xs text-muted tabular-nums">' + (topPower ? ('战力 ' + topPower.powerScore + '分 · ' + topPower.members + '人 · 30天有效+' + topPower.paidNew30d) : '暂无数据') + '</div>' +
      '</div>',
      '<div class="surface-card rounded-xl p-3 space-y-1">' +
        '<div class="text-xs text-muted">💰 净现金流冠军地区</div>' +
        '<div class="text-lg font-bold text-pos truncate">' + escHtml(topCashflow ? topCashflow.key : '—') + '</div>' +
        '<div class="text-xs text-pos font-semibold tabular-nums">' + (topCashflow ? (fmtSignedMoney(topCashflow._cashflowBig) + ' · 总充 ' + fmtMoney(topCashflow._depositBig)) : '—') + '</div>' +
      '</div>',
      '<div class="surface-card rounded-xl p-3 space-y-1">' +
        '<div class="text-xs text-muted">🛡️ 疑似 VPN / 待人工核对</div>' +
        '<div class="text-lg font-bold text-warn tabular-nums">' + vpnTotal + ' 人</div>' +
        '<div class="text-xs text-muted tabular-nums">海外/港澳台 ' + rm.vpnAudit.overseas.length + ' · 异地 ' + rm.vpnAudit.diffparent.length + ' · 空白 ' + rm.vpnAudit.empty.length + '</div>' +
      '</div>'
    ].join('');

    const recBadge = document.getElementById('region-reconcile-badge');
    if (recBadge) {
      recBadge.textContent = '精确汇总：' + rm.totalMembers + ' 人 · 净现金流 ' + fmtSignedMoney(rm.totalCashflowBig) + '（0 重复）';
    }
    const cntBadge = document.getElementById('region-total-count-badge');
    if (cntBadge) {
      cntBadge.textContent = '共 ' + sorted.length + ' 个分组（按' + (rm.granularity === 'city' ? '城市' : '省份/国家') + '）';
    }

    // Sync granularity button active states
    const btnProv = document.getElementById('region-gran-province');
    const btnCity = document.getElementById('region-gran-city');
    if (btnProv) btnProv.setAttribute('data-active', rm.granularity === 'province' ? 'true' : 'false');
    if (btnCity) btnCity.setAttribute('data-active', rm.granularity === 'city' ? 'true' : 'false');

    // Maintain default Top-3 overlaid regions on radar chart
    const validKeySet = new Set(knownSorted.map((b) => b.key));
    state.regionRadar.selectedKeys = (state.regionRadar.selectedKeys || []).filter((k) => validKeySet.has(k)).slice(0, 5);
    if (state.regionRadar.selectedKeys.length === 0) {
      state.regionRadar.selectedKeys = knownSorted.slice(0, 3).map((b) => b.key);
    }
    const selectedBuckets = state.regionRadar.selectedKeys
      .map((k) => sorted.find((b) => b.key === k))
      .filter(Boolean);

    spiderWrap.innerHTML = buildRegionSpiderSvg(selectedBuckets);
    if (legendEl) {
      legendEl.innerHTML = selectedBuckets.map((b, idx) => {
        const col = REGION_RADAR_COLORS[idx % REGION_RADAR_COLORS.length];
        return '<span class="inline-flex items-center gap-1 font-semibold">' +
          '<span style="width:10px;height:10px;border-radius:3px;background:' + col + ';display:inline-block"></span>' +
          escHtml(b.key) + ' <span class="text-muted">(' + b.powerScore + '分)</span></span>';
      }).join('');
    }

    // Leaderboard rows
    const selSet = new Set(state.regionRadar.selectedKeys);
    tbody.innerHTML = sorted.map((b, idx) => {
      const medal = idx === 0 ? '🥇' : (idx === 1 ? '🥈' : (idx === 2 ? '🥉' : String(idx + 1)));
      const checked = selSet.has(b.key) ? ' checked' : '';
      const cfCls = b._cashflowBig > 0n ? 'text-pos' : (b._cashflowBig < 0n ? 'text-neg' : 'text-muted');
      const ovBadge = b.isOverseas ? ' <span class="badge badge-warning">海外/VPN?</span>' : '';
      const activeDrill = state.regionRadar.drillKey === b.key ? ' style="background-color:color-mix(in srgb,var(--primary,#2563eb) 9%,transparent)"' : '';
      return '<tr' + activeDrill + '>' +
        '<td>' + (b.isUnknown ? '' : ('<input type="checkbox" data-region-compare="' + escHtml(b.key) + '"' + checked + ' aria-label="对比 ' + escHtml(b.key) + '" />')) + '</td>' +
        '<td class="font-semibold whitespace-nowrap">' + medal + ' ' + escHtml(b.key) + ovBadge + '</td>' +
        '<td class="tabular-nums">' + b.members + ' <span class="text-muted text-xs">(📌' + b.lockedCount + ')</span></td>' +
        '<td class="tabular-nums">' + b.leaderCount + '</td>' +
        '<td class="tabular-nums"><strong class="text-pos">+' + b.paidNew30d + '</strong> <span class="text-muted">(总+' + b.new30d + ')</span></td>' +
        '<td class="tabular-nums">' + fmtMoney(b._depositBig) + '</td>' +
        '<td class="tabular-nums font-bold ' + cfCls + '">' + fmtSignedMoney(b._cashflowBig) + '</td>' +
        '<td class="tabular-nums">' + b.activeRate + '%</td>' +
        '<td class="tabular-nums whitespace-nowrap"><span class="power-bar-track"><span class="power-bar-fill" style="width:' + b.powerScore + '%"></span></span> <strong>' + b.powerScore + '</strong></td>' +
        '<td class="whitespace-nowrap">' +
          '<button type="button" class="pill-btn text-xs" style="padding:2px 6px" data-region-tree-jump="' + escHtml(b.key) + '" data-region-gran="' + rm.granularity + '">🌳 树上高亮</button> ' +
          '<button type="button" class="pill-btn text-xs" style="padding:2px 6px" data-region-drill="' + escHtml(b.key) + '">📋 明细</button>' +
        '</td>' +
      '</tr>';
    }).join('');

    // Selected Region Drilldown Panel
    if (!state.regionRadar.drillKey || !sorted.some((b) => b.key === state.regionRadar.drillKey)) {
      state.regionRadar.drillKey = topPower ? topPower.key : (sorted[0] ? sorted[0].key : '');
    }
    const drillBucket = sorted.find((b) => b.key === state.regionRadar.drillKey);
    if (drillEl) {
      if (!drillBucket) {
        drillEl.innerHTML = '<div class="text-xs text-muted">暂无地区明细数据。</div>';
      } else {
        const topLeaders = drillBucket.leaders.slice(0, 8);
        const leaderCards = topLeaders.length > 0
          ? topLeaders.map((lm) => {
            const ri = getNodeRegionInfo(lm.note);
            const locBadge = ri.locked ? ('📌' + ri.region) : ('📍' + (ri.region || '未标注'));
            return '<div class="rounded-lg p-2 border border-[var(--border,#e2e8f0)] surface-secondary flex flex-wrap items-center justify-between gap-2 text-xs">' +
              '<div class="min-w-0">' +
                '<div class="font-bold truncate">🏅 ' + escHtml(lm.name ? (lm.name + ' · ' + lm.phone) : lm.phone) + ' <span class="text-muted">[L' + lm.depth + ' · ' + escHtml(lm.topAgency) + ']</span> <span class="badge ' + (ri.locked ? 'badge-primary' : 'badge-neutral') + '">' + escHtml(locBadge) + '</span></div>' +
                '<div class="text-muted tabular-nums">直推 ' + lm.directCount + ' · 团队 ' + lm.teamSize + '人 · 团队净现金流 <strong class="' + (lm._teamCashflowBig >= 0n ? 'text-pos' : 'text-neg') + '">' + fmtSignedMoney(lm._teamCashflowBig) + '</strong> · 个人存取差 ' + fmtSignedMoney(lm._selfCashflowBig) + '</div>' +
              '</div>' +
              '<button type="button" class="pill-btn text-xs" data-locate-phone="' + escHtml(lm.phone) + '">定位到树</button>' +
            '</div>';
          }).join('')
          : '<div class="text-xs text-muted">该地区暂无带下级的团队长。</div>';
        drillEl.innerHTML =
          '<div class="flex flex-wrap items-center justify-between gap-2">' +
            '<h3 class="text-sm font-bold">📍 地区核心团队长明细：' + escHtml(drillBucket.key) + '（共 ' + drillBucket.members + ' 人 · 团队长 ' + drillBucket.leaderCount + ' 人 · 净现金流 ' + fmtSignedMoney(drillBucket._cashflowBig) + '）</h3>' +
            '<button type="button" class="pill-btn btn-primary text-xs" data-region-tree-jump="' + escHtml(drillBucket.key) + '" data-region-gran="' + rm.granularity + '">🌳 在树状图高亮该地区全员</button>' +
          '</div>' +
          '<div class="grid grid-cols-1 md:grid-cols-2 gap-2">' + leaderCards + '</div>';
      }
    }

    // 3-Category Suspected VPN Audit Center
    const tOver = document.getElementById('vpn-tab-overseas');
    const tDiff = document.getElementById('vpn-tab-diffparent');
    const tEmpty = document.getElementById('vpn-tab-empty');
    if (tOver) { tOver.textContent = '🌐 海外 / 港澳台 IP (' + rm.vpnAudit.overseas.length + ')'; tOver.setAttribute('data-active', state.regionRadar.vpnTab === 'overseas' ? 'true' : 'false'); }
    if (tDiff) { tDiff.textContent = '🔀 与直属上级不同省 (' + rm.vpnAudit.diffparent.length + ')'; tDiff.setAttribute('data-active', state.regionRadar.vpnTab === 'diffparent' ? 'true' : 'false'); }
    if (tEmpty) { tEmpty.textContent = '❓ 缺失 IP 空白地区 (' + rm.vpnAudit.empty.length + ')'; tEmpty.setAttribute('data-active', state.regionRadar.vpnTab === 'empty' ? 'true' : 'false'); }

    if (vpnListEl) {
      const activeList = rm.vpnAudit[state.regionRadar.vpnTab] || [];
      if (activeList.length === 0) {
        vpnListEl.innerHTML = '<div class="p-3 text-xs text-pos font-semibold">✅ 当前分类已全部核对完毕，无待处理账号！</div>';
      } else {
        const shown = activeList.slice(0, 60);
        const rowsHtml = shown.map((item) => {
          const xm = item.xm;
          const curReg = item.ri.region || '(空白)';
          const pReg = item.parentRegion || '';
          const inheritBtn = pReg
            ? ('<button type="button" class="pill-btn btn-primary text-xs" style="padding:2px 7px" data-testid="vpn-inherit-parent-' + escHtml(xm.phone) + '" data-vpn-set-phone="' + escHtml(xm.phone) + '" data-vpn-set-region="' + escHtml(pReg) + '">↳ 同上级 (' + escHtml(pReg) + ') 📌</button>')
            : '';
          const confirmRealBtn = item.ri.region
            ? ('<button type="button" class="pill-btn text-xs" style="padding:2px 7px" data-testid="vpn-confirm-real-' + escHtml(xm.phone) + '" data-vpn-set-phone="' + escHtml(xm.phone) + '" data-vpn-set-region="' + escHtml(item.ri.region) + '">✓ 确认真实 📌</button>')
            : '';
          return '<tr data-vpn-row="' + escHtml(xm.phone) + '">' +
            '<td class="font-semibold tabular-nums whitespace-nowrap">' + escHtml(xm.phone) + (xm.name ? (' <span class="text-muted">(' + escHtml(xm.name) + ')</span>') : '') + '</td>' +
            '<td class="text-xs whitespace-nowrap">[L' + xm.depth + '] ' + escHtml(xm.topAgency) + '</td>' +
            '<td class="whitespace-nowrap"><span class="badge badge-warning">📍 ' + escHtml(curReg) + '</span></td>' +
            '<td class="text-xs whitespace-nowrap">' + (item.parentPhone ? (escHtml(item.parentPhone) + (pReg ? (' · ' + escHtml(pReg)) : '')) : '—') + '</td>' +
            '<td class="tabular-nums font-semibold ' + (xm._teamCashflowBig >= 0n ? 'text-pos' : 'text-neg') + '">' + fmtSignedMoney(xm._teamCashflowBig) + '</td>' +
            '<td class="whitespace-nowrap">' +
              '<div class="flex flex-wrap items-center gap-1">' +
                inheritBtn +
                '<input type="text" class="field-input text-xs py-0.5 px-1.5" style="width:108px" data-vpn-input="' + escHtml(xm.phone) + '" placeholder="手填 省·市" value="' + escHtml(pReg || '') + '" />' +
                '<button type="button" class="pill-btn text-xs" style="padding:2px 7px" data-vpn-manual-lock="' + escHtml(xm.phone) + '">📌 锁定</button>' +
                confirmRealBtn +
              '</div>' +
            '</td>' +
          '</tr>';
        }).join('');
        vpnListEl.innerHTML =
          '<table class="data-table"><thead><tr>' +
          '<th>会员手机号</th><th>代理线</th><th>当前推算地区</th><th>直属上级地区</th><th>团队现金流</th><th>一键核对校正（锁定后永不被VPN覆盖）</th>' +
          '</tr></thead><tbody>' + rowsHtml + '</tbody></table>' +
          (activeList.length > 60 ? ('<div class="text-xs text-muted pt-1.5">已展示前 60 条（按团队现金流排序，共 ' + activeList.length + ' 条）。核对锁定一条将立即移出队列。</div>') : '');
      }
    }
  }

  /* =========================================================================
   * 9. View 3: Hierarchical Outline Tree Table
   * ========================================================================= */
  function renderOutlineView() {
    const m = state.metrics;
    const tbody = document.getElementById('outline-tbody');
    const metaEl = document.getElementById('outline-count-meta');
    if (!m || !tbody) return;

    if (state.outlineInlineEditPhone && !m.byPhone[state.outlineInlineEditPhone]) {
      state.outlineInlineEditPhone = null;
      state.outlineInlineSeq++;
    }

    let preservedInlineDraft = null;
    if (state.outlineInlineEditPhone) {
      const activePhone = state.outlineInlineEditPhone;
      const existingIdInp = Array.from(tbody.querySelectorAll('[data-inline-id]')).find((el) => el.getAttribute('data-inline-id') === activePhone);
      const existingNameInp = Array.from(tbody.querySelectorAll('[data-inline-name]')).find((el) => el.getAttribute('data-inline-name') === activePhone);
      if (existingIdInp || existingNameInp) {
        const activeEl = document.activeElement;
        preservedInlineDraft = {
          phone: activePhone,
          idVal: existingIdInp ? existingIdInp.value : null,
          nameVal: existingNameInp ? existingNameInp.value : null,
          activeField: (activeEl === existingIdInp) ? 'id' : (activeEl === existingNameInp ? 'name' : null),
          selStart: (activeEl === existingIdInp || activeEl === existingNameInp) ? activeEl.selectionStart : null,
          selEnd: (activeEl === existingIdInp || activeEl === existingNameInp) ? activeEl.selectionEnd : null
        };
      }
    }

    const q = state.outlineSearch.trim().toLowerCase();
    const rows = [];

    if (q || state.outlineSortCol !== 'default') {
      let list = getUniqueMetricsList(m);
      if (state.agencyFilter !== 'ALL' && m.byRoot[state.agencyFilter]) {
        list = list.filter((x) => x.topAgency === state.agencyFilter);
      }
      if (q) {
        list = list.filter((x) =>
          x.phone.toLowerCase().includes(q) ||
          (x.id && x.id.toLowerCase().includes(q)) ||
          (x.name && x.name.toLowerCase().includes(q)) ||
          (x.note && x.note.toLowerCase().includes(q)) ||
          (x.parent && x.parent.toLowerCase().includes(q)) ||
          (x.topAgency && x.topAgency.toLowerCase().includes(q))
        );
      }
      if (state.outlineSortCol !== 'default') {
        const dir = state.outlineSortDir === 'asc' ? 1 : -1;
        const col = state.outlineSortCol;
        const OUTLINE_BIG_COL = {
          teamCashflow: '_teamCashflowBig',
          selfCashflow: '_selfCashflowBig',
          subCashflow: '_subCashflowBig',
          deposit: '_selfDepositBig',
          actualWithdraw: '_selfActualWithdrawBig',
          balance: '_selfBalanceBig',
          basePosition: '_selfBaseBig',
          teamDeposit: '_teamDepositBig',
          teamActualWithdraw: '_teamActualWithdrawBig',
          teamBalance: '_teamBalanceBig',
          teamBase: '_teamBaseBig'
        };
        const bigKey = OUTLINE_BIG_COL[col];
        list = list.slice().sort((a, b) => {
          if (col === 'regTime') return dir * ((a.regTime || '').localeCompare(b.regTime || ''));
          if (bigKey && typeof a[bigKey] === 'bigint' && typeof b[bigKey] === 'bigint') {
            const bc = cmpBig(a[bigKey], b[bigKey]);
            if (bc !== 0) return dir * bc;
            return a.phone < b.phone ? -1 : 1;
          }
          const av = Number(a[col] || 0);
          const bv = Number(b[col] || 0);
          if (av !== bv) return dir * (av - bv);
          return a.phone < b.phone ? -1 : 1;
        });
      }
      for (const x of list.slice(0, 400)) {
        rows.push({ isRoot: false, depth: x.depth, metric: x });
      }
      if (metaEl) {
        metaEl.textContent = '匹配 ' + list.length + ' 条记录' + (list.length > 400 ? '（展示前 400 条，请缩小关键词）' : '') +
          (state.outlineSortCol !== 'default' ? ' · 排序: ' + state.outlineSortCol + ' (' + state.outlineSortDir + ')' : '');
      }
    } else {
      function walkMember(phone, pathVisited) {
        if (pathVisited.has(phone)) return;
        const xm = m.byPhone[phone];
        if (!xm) return;
        pathVisited.add(phone);
        rows.push({ isRoot: false, depth: xm.depth, metric: xm });
        if (state.outlineExpanded.has(phone)) {
          for (const cp of (m.childrenByPhone[phone] || [])) walkMember(cp, pathVisited);
        }
        pathVisited.delete(phone);
      }
      const targetRoots = (state.agencyFilter !== 'ALL' && m.byRoot[state.agencyFilter])
        ? [m.byRoot[state.agencyFilter]]
        : m.roots;
      for (const r of targetRoots) {
        rows.push({ isRoot: true, depth: 0, metric: r });
        if (state.outlineExpanded.has(r.rootName)) {
          for (const l1 of (m.rootChildren[r.rootName] || [])) walkMember(l1, new Set());
        }
      }
      if (metaEl) {
        metaEl.textContent = '树形展示 ' + rows.length + ' 行 · 全表共 ' + m.summary.totalMembers + ' 名会员';
      }
    }

    tbody.innerHTML = rows.map((row) => {
      const x = row.metric;
      const indentPx = (q || state.outlineSortCol !== 'default') ? 0 : (row.depth * 18);
      if (row.isRoot) {
        const exp = state.outlineExpanded.has(x.rootName);
        const toggleBtn = x.directCount > 0
          ? '<button type="button" class="pill-btn py-0.5 px-1.5 mr-1" data-outline-toggle-root="' + escHtml(x.rootName) + '">' + (exp ? '▾' : '▸') + '</button>'
          : '<span class="inline-block w-6"></span>';
        return '<tr class="tabular-nums font-semibold" style="background-color: color-mix(in srgb, var(--secondary, var(--background, #f1f5f9)) 60%, transparent);">' +
          '<td>' + toggleBtn + (x.isAnomalyRoot ? '⚠️ ' : '🏢 ') + escHtml(x.rootName) + ' <span class="badge ' + (x.isAnomalyRoot ? 'badge-warning' : 'badge-primary') + '">' + escHtml(x.category) + '</span></td>' +
          '<td class="text-muted">—</td>' +
          '<td class="text-muted">顶层根 (L0)</td>' +
          '<td class="text-muted">—</td>' +
          '<td class="text-muted">总充 ' + fmtWan(x.teamDeposit) + ' / 提 ' + fmtWan(x.teamActualWithdraw) + '</td>' +
          '<td>' + fmtWan(x.teamBalance) + ' / ' + fmtWan(x.teamBase) + '</td>' +
          '<td>' + x.teamSize + '人 · <span class="text-pos">有效+' + x.paidNew30d + '</span>(总+' + x.new30d + ')</td>' +
          '<td class="' + (x._teamCashflowBig >= 0n ? 'text-pos' : 'text-neg') + '">' + fmtSignedMoney(x._teamCashflowBig) + '</td>' +
          '<td>停滞' + x.stagnantDays + '天 · ' + renderTagBadgesHtml(x.tags.slice(0, 2)) + '</td>' +
          '<td><button type="button" class="pill-btn" data-locate-root="' + escHtml(x.rootName) + '">🎯 定位树</button></td>' +
        '</tr>';
      }

      const exp = state.outlineExpanded.has(x.phone);
      const toggleBtn = x.directCount > 0 && !q && state.outlineSortCol === 'default'
        ? '<button type="button" class="pill-btn py-0.5 px-1.5 mr-1" data-outline-toggle="' + escHtml(x.phone) + '">' + (exp ? '▾' : '▸') + '</button>'
        : '<span class="inline-block w-5"></span>';
      const selfCfCls = x._selfCashflowBig > 0n ? 'text-pos' : x._selfCashflowBig < 0n ? 'text-neg' : 'text-muted';
      const teamCfCls = x._teamCashflowBig > 0n ? 'text-pos font-bold' : x._teamCashflowBig < 0n ? 'text-neg font-bold' : 'text-muted';

      const isInlineEdit = state.outlineInlineEditPhone === x.phone;
      const idNameCell = isInlineEdit
        ? '<div class="flex items-center gap-1">' +
            '<input type="text" data-inline-id="' + escHtml(x.phone) + '" value="' + escHtml(x.id || '') + '" placeholder="ID" class="field-input text-xs py-0.5 px-1.5 w-20" />' +
            '<input type="text" data-inline-name="' + escHtml(x.phone) + '" value="' + escHtml(x.name || '') + '" placeholder="姓名" class="field-input text-xs py-0.5 px-1.5 w-24" />' +
          '</div>'
        : '<span>' + escHtml(x.id || '—') + '</span> / <strong>' + escHtml(x.name || '—') + '</strong>';
      const actionCell = isInlineEdit
        ? '<div class="flex items-center gap-1">' +
            '<button type="button" class="pill-btn btn-primary" data-outline-inline-save="' + escHtml(x.phone) + '">✓ 保存</button>' +
            '<button type="button" class="pill-btn" data-outline-inline-cancel="1">✕</button>' +
          '</div>'
        : '<div class="flex items-center gap-1">' +
            '<button type="button" class="pill-btn" data-outline-inline="' + escHtml(x.phone) + '">⚡ 快编</button>' +
            '<button type="button" class="pill-btn" data-outline-edit="' + escHtml(x.phone) + '">✏️ 编辑</button>' +
            '<button type="button" class="pill-btn" data-locate-phone="' + escHtml(x.phone) + '">🎯 树</button>' +
          '</div>';

      return '<tr data-outline-phone="' + escHtml(x.phone) + '" class="tabular-nums">' +
        '<td><div class="flex items-center" style="padding-left:' + indentPx + 'px;">' + toggleBtn +
          '<span class="badge badge-neutral mr-1">L' + x.depth + '</span><strong>' + escHtml(x.phone) + '</strong>' +
          (x.note ? ' <span class="badge badge-warning ml-1" title="' + escHtml(x.note) + '">📝 ' + escHtml(truncateDisplay(x.note, 6)) + '</span>' : '') +
        '</div></td>' +
        '<td>' + idNameCell + '</td>' +
        '<td class="text-muted">' + escHtml(x.parent || UNASSIGNED_ROOT) + ' <span class="badge badge-neutral">' + escHtml(x.topAgency) + '</span></td>' +
        '<td>' + escHtml(x.regDate || '—') + '</td>' +
        '<td>充 ' + fmtMoney(x._selfDepositBig) + ' / 提 ' + fmtMoney(x._selfActualWithdrawBig) + ' / <strong class="' + selfCfCls + '">' + fmtSignedMoney(x._selfCashflowBig) + '</strong></td>' +
        '<td>' + fmtMoney(x._selfBalanceBig) + ' / ' + fmtMoney(x._selfBaseBig) + '</td>' +
        '<td><strong>' + x.teamSize + '人</strong> (直' + x.directCount + ') · <span class="text-pos">+' + x.paidNew30d + '</span>/+' + x.new30d + '</td>' +
        '<td><span class="' + teamCfCls + '">' + fmtSignedMoney(x._teamCashflowBig) + '</span> <span class="text-muted">(下级 ' + fmtSignedMoney(x._subCashflowBig) + ')</span></td>' +
        '<td>停滞' + x.stagnantDays + '天 · ' + renderTagBadgesHtml(x.tags.slice(0, 2)) + '</td>' +
        '<td>' + actionCell + '</td>' +
      '</tr>';
    }).join('') || '<tr><td colspan="10" class="text-center text-muted py-6">未找到匹配的会员记录</td></tr>';

    if (preservedInlineDraft && state.outlineInlineEditPhone === preservedInlineDraft.phone) {
      const newIdInp = Array.from(tbody.querySelectorAll('[data-inline-id]')).find((el) => el.getAttribute('data-inline-id') === preservedInlineDraft.phone);
      const newNameInp = Array.from(tbody.querySelectorAll('[data-inline-name]')).find((el) => el.getAttribute('data-inline-name') === preservedInlineDraft.phone);
      if (newIdInp && preservedInlineDraft.idVal !== null) newIdInp.value = preservedInlineDraft.idVal;
      if (newNameInp && preservedInlineDraft.nameVal !== null) newNameInp.value = preservedInlineDraft.nameVal;
      const targetFocus = preservedInlineDraft.activeField === 'id' ? newIdInp : (preservedInlineDraft.activeField === 'name' ? newNameInp : null);
      if (targetFocus) {
        targetFocus.focus();
        if (preservedInlineDraft.selStart !== null && preservedInlineDraft.selEnd !== null) {
          try { targetFocus.setSelectionRange(preservedInlineDraft.selStart, preservedInlineDraft.selEnd); } catch (_e) {}
        }
      }
    }
  }

  /* =========================================================================
   * 10. Edit Drawer, Live Cashflow Preview, Cycle Guard, Add & Safe Delete
   * ========================================================================= */
  function clearDrawerError() {
    const err = document.getElementById('drawer-error');
    if (err) { err.textContent = ''; err.classList.add('hidden'); }
  }

  function showDrawerError(msg) {
    const err = document.getElementById('drawer-error');
    if (err) { err.textContent = msg; err.classList.remove('hidden'); }
  }

  function computeAncestorRollupPreviewText(parentRaw, isAdd, oldRec, newDepC, newAwdC) {
    const m = state.metrics;
    if (!m) return '';
    const parentKey = String(parentRaw || '').trim();
    const targetParent = parentKey && m.byPhone[parentKey]
      ? { label: parentKey, isRoot: false, depBig: m.byPhone[parentKey]._teamDepositBig, cfBig: m.byPhone[parentKey]._teamCashflowBig }
      : (parentKey && m.byRoot[parentKey]
        ? { label: parentKey, isRoot: true, depBig: m.byRoot[parentKey]._teamDepositBig, cfBig: m.byRoot[parentKey]._teamCashflowBig }
        : (!parentKey && m.byRoot[UNASSIGNED_ROOT]
          ? { label: UNASSIGNED_ROOT, isRoot: true, depBig: m.byRoot[UNASSIGNED_ROOT]._teamDepositBig, cfBig: m.byRoot[UNASSIGNED_ROOT]._teamCashflowBig }
          : (parentKey ? { label: parentKey + '（新顶层）', isRoot: true, depBig: 0n, cfBig: 0n } : null)));
    if (!targetParent) return '';
    const oldDepC = (!isAdd && oldRec) ? BigInt(toCents(oldRec.deposit || 0)) : 0n;
    const oldAwdC = (!isAdd && oldRec) ? BigInt(toCents(oldRec.actualWithdraw || 0)) : 0n;
    const sameParent = !isAdd && oldRec && ((oldRec.parent || '') === parentKey);
    const deltaDep = sameParent ? (newDepC - oldDepC) : newDepC;
    const deltaCf = sameParent ? ((newDepC - newAwdC) - (oldDepC - oldAwdC)) : (newDepC - newAwdC);
    const nextDep = targetParent.depBig + deltaDep;
    const nextCf = targetParent.cfBig + deltaCf;
    return '⚡ 自动累加预览：保存后上级 [' + targetParent.label + '] 及所有祖先将自动更新 → 团队总充值 ' +
      fmtMoney(nextDep) + ' (' + fmtSignedMoney(deltaDep) + ') · 团队现金流 ' +
      fmtSignedMoney(nextCf) + ' (' + fmtSignedMoney(deltaCf) + ')，无需人工相加';
  }

  function updateDrawerCashflowPreview() {
    const depEl = document.getElementById('field-deposit');
    const awdEl = document.getElementById('field-actual-withdraw');
    const prevEl = document.getElementById('drawer-cashflow-preview');
    const ancEl = document.getElementById('drawer-ancestor-preview');
    if (!depEl || !awdEl || !prevEl) return;
    const depC = BigInt(toCents(depEl.value === '' ? 0 : depEl.value));
    const awdC = BigInt(toCents(awdEl.value === '' ? 0 : awdEl.value));
    const cfBig = depC - awdC;
    prevEl.setAttribute('data-cashflow', formatBigCentsFixed2(cfBig));
    prevEl.textContent = '存取差预览（充值 − 实提）: ' + fmtSignedMoney(cfBig);
    prevEl.style.color = cfBig > 0n
      ? accentTextColor('--success', '#16a34a')
      : cfBig < 0n
        ? accentTextColor('--error', '#dc2626')
        : 'var(--foreground, #0f172a)';
    if (ancEl) {
      const parentVal = document.getElementById('field-parent') ? document.getElementById('field-parent').value : '';
      const isAdd = state.drawerMode === 'add';
      const oldRec = (!isAdd && state.drawerPhone && state.metrics) ? state.metrics.byPhone[state.drawerPhone] : null;
      const msg = computeAncestorRollupPreviewText(parentVal, isAdd, oldRec, depC, awdC);
      if (msg) {
        ancEl.textContent = msg;
        ancEl.classList.remove('hidden');
      } else {
        ancEl.classList.add('hidden');
      }
    }
  }

  function setDrawerDirty(flag) {
    state.isDrawerDirty = !!flag;
    const dr = document.getElementById('edit-drawer');
    if (dr) dr.setAttribute('data-dirty', flag ? 'true' : 'false');
  }

  function refreshParentDatalist() {
    const dl = document.getElementById('parent-options-datalist');
    const m = state.metrics;
    if (!dl || !m) return;
    const opts = [];
    for (const r of m.roots) {
      if (r.rootName !== UNASSIGNED_ROOT && r.rootName !== CYCLE_ROOT) {
        opts.push('<option value="' + escHtml(r.rootName) + '">');
      }
    }
    for (const xm of getUniqueMetricsList(m)) {
      opts.push('<option value="' + escHtml(xm.phone) + '">');
    }
    dl.innerHTML = opts.join('');
  }

  function populateEditDrawerChrome(rec) {
    const phone = rec.phone;
    const drawer = document.getElementById('edit-drawer');
    drawer.setAttribute('data-mode', 'edit');
    drawer.classList.remove('hidden');

    document.getElementById('drawer-title').textContent = '编辑会员：' + rec.phone;
    document.getElementById('drawer-subtitle').textContent = rec.topAgency + ' · L' + rec.depth + ' · 直推 ' + rec.directCount + ' / 团队 ' + rec.teamSize + '人';

    // Breadcrumb
    const bc = document.getElementById('drawer-breadcrumb');
    const anc = getAncestorPhones(phone);
    const bcParts = [];
    bcParts.push('<button type="button" class="pill-btn py-0.5 px-1.5" data-bc-root="' + escHtml(rec.topAgency) + '">' + escHtml(rec.topAgency) + '</button>');
    for (const ap of anc) {
      bcParts.push('<span class="text-muted">›</span>');
      bcParts.push('<button type="button" class="pill-btn py-0.5 px-1.5" data-bc-phone="' + escHtml(ap) + '">' + escHtml(ap) + '</button>');
    }
    bcParts.push('<span class="text-muted">›</span>');
    bcParts.push('<span class="font-bold text-prim">' + escHtml(phone) + ' (L' + rec.depth + ')</span>');
    bc.innerHTML = bcParts.join(' ');

    // 3-Lens Snapshot Box
    const mb = document.getElementById('drawer-metrics-box');
    mb.classList.remove('hidden');
    mb.innerHTML =
      '<div class="flex flex-wrap gap-1">' + renderTagBadgesHtml(rec.tags) + '</div>' +
      '<div class="grid grid-cols-2 gap-1">' +
        '<div>团队总存取差：<strong class="' + (rec._teamCashflowBig >= 0n ? 'text-pos' : 'text-neg') + '">' + fmtSignedMoney(rec._teamCashflowBig) + '</strong></div>' +
        '<div>下级纯现金流：<strong>' + fmtSignedMoney(rec._subCashflowBig) + '</strong></div>' +
        '<div>团队余额：<strong>' + fmtMoney(rec._teamBalanceBig) + '</strong></div>' +
        '<div>团队底仓：<strong>' + fmtMoney(rec._teamBaseBig) + '</strong></div>' +
        '<div>30天有效新增：<strong>+' + rec.paidNew30d + '</strong> (总+' + rec.new30d + ')</div>' +
        '<div>停滞/最近拉新：<strong>' + rec.stagnantDays + '天</strong> (' + escHtml(rec.lastRecruitDate || '从未拉新') + ')</div>' +
      '</div>';

    document.getElementById('btn-save-member').textContent = '💾 保存修改';
    document.getElementById('drawer-edit-actions').classList.remove('hidden');
    const focusBtn = document.getElementById('btn-focus-subtree');
    const isFocused = state.focusRootPhone === phone;
    focusBtn.setAttribute('aria-pressed', isFocused ? 'true' : 'false');
    focusBtn.textContent = isFocused ? '✕ 退出聚焦' : '🎯 聚焦团队';
  }

  function renderTagPickerHtml(activeTags, selectedColor, prefix) {
    const activeHtml = (activeTags || []).map((t, idx) => {
      const sp = getTagColorSpec(t.color);
      return '<span class="tag-chip" style="background:' + sp.bg + ';border-color:' + sp.border + ';color:' + sp.fg + '">' +
        escHtml(t.label) +
        '<button type="button" data-' + prefix + '-rm-tag="' + idx + '" aria-label="移除标签" style="border:none;background:none;color:inherit;cursor:pointer;padding:0 1px;font-weight:700">×</button>' +
      '</span>';
    }).join('') || '<span class="text-xs text-muted">暂无业务标签</span>';

    const activeSet = new Set((activeTags || []).map((t) => t.label));
    const presetHtml = PRESET_TAGS.map((pt) => {
      const sp = getTagColorSpec(pt.color);
      const on = activeSet.has(pt.label);
      return '<button type="button" class="tag-chip cursor-pointer" data-' + prefix + '-preset-label="' + escHtml(pt.label) + '" data-' + prefix + '-preset-color="' + escHtml(pt.color) + '" style="background:' + (on ? sp.fg : sp.bg) + ';border-color:' + sp.border + ';color:' + (on ? '#ffffff' : sp.fg) + ';opacity:' + (on ? '1' : '0.88') + '">' +
        (on ? '✓ ' : '＋') + escHtml(pt.label) + '</button>';
    }).join('');

    const dotsHtml = TAG_COLORS.map((c) =>
      '<button type="button" class="tag-color-dot" data-' + prefix + '-color="' + c.key + '" data-selected="' + (selectedColor === c.key ? 'true' : 'false') + '" style="background:' + c.fg + '" title="' + escHtml(c.name) + '"></button>'
    ).join('');

    return { activeHtml, presetHtml, dotsHtml };
  }

  function renderDrawerTagWidgets() {
    const actEl = document.getElementById('drawer-active-tags');
    const preEl = document.getElementById('drawer-preset-tags');
    const dotEl = document.getElementById('drawer-tag-colors');
    if (!actEl || !preEl || !dotEl) return;
    const h = renderTagPickerHtml(state.drawerCustomTags, state.drawerTagColor, 'drawer');
    actEl.innerHTML = h.activeHtml;
    preEl.innerHTML = h.presetHtml;
    dotEl.innerHTML = h.dotsHtml;
  }

  function syncDrawerRegionStatusBadge() {
    const st = document.getElementById('drawer-region-status');
    const regEl = document.getElementById('field-region');
    const lockEl = document.getElementById('field-region-locked');
    if (!st || !regEl || !lockEl) return;
    const reg = String(regEl.value || '').trim();
    if (!reg) {
      st.textContent = '空白（未标注）';
      st.className = 'text-xs font-semibold text-muted';
    } else if (lockEl.checked) {
      st.textContent = '📌 已人工锁定（防VPN覆盖）';
      st.className = 'text-xs font-semibold text-prim';
    } else {
      st.textContent = '📍 IP自动推算';
      st.className = 'text-xs font-semibold text-pos';
    }
  }

  function openEditDrawer(phone, opts) {
    const m = state.metrics;
    if (!m || !m.byPhone[phone]) return;
    const rec = m.byPhone[phone];

    state.drawerSessionSeq++;
    state.drawerOpenSeq++;
    state.drawerMode = 'edit';
    state.drawerPhone = phone;
    if (!(opts && opts.preserveSelection)) state.selectedPhone = phone;
    state.isDrawerOpen = true;
    setDrawerDirty(false);
    clearDrawerError();

    populateEditDrawerChrome(rec);

    const parsed = parseNoteTags(rec.note);
    const regInfo = getNodeRegionInfo(rec.note);
    const nonRegTags = getNonRegionTags(rec.note);

    const fPhone = document.getElementById('field-phone');
    fPhone.value = rec.phone;
    fPhone.readOnly = true;
    document.getElementById('field-parent').value = rec.parent || '';
    document.getElementById('field-id').value = rec.id || '';
    document.getElementById('field-name').value = rec.name || '';
    document.getElementById('field-deposit').value = rec.deposit;
    document.getElementById('field-actual-withdraw').value = rec.actualWithdraw;
    document.getElementById('field-balance').value = rec.balance;
    document.getElementById('field-base').value = rec.basePosition;
    document.getElementById('field-note').value = parsed.cleanNote || '';
    const fReg = document.getElementById('field-region');
    const fLock = document.getElementById('field-region-locked');
    if (fReg) fReg.value = regInfo.region || '';
    if (fLock) fLock.checked = !!regInfo.locked;
    state.drawerCustomTags = nonRegTags.map((t) => ({ color: t.color, label: t.label }));
    renderDrawerTagWidgets();
    syncDrawerRegionStatusBadge();
    document.getElementById('field-reg-time').value = rec.regTime || '';
    document.getElementById('field-raw-withdraw').value = rec.rawWithdraw;
    document.getElementById('field-total-assets').value = rec.totalAssets;
    document.getElementById('field-first-deposit').value = rec.firstDepositTime || '';
    document.getElementById('field-last-login').value = rec.lastLoginTime || '';

    updateDrawerCashflowPreview();
    if (state.activeView === 'tree') renderTreeSvg(false);
    if (!opts || !opts.preserveSelection) notifyCollabActivePhone(phone);
  }

  function openAddDrawer(prefillParent) {
    if (!guardWritable('新增会员')) return;
    state.drawerSessionSeq++;
    state.drawerOpenSeq++;
    state.drawerMode = 'add';
    state.drawerPhone = null;
    state.isDrawerOpen = true;
    setDrawerDirty(false);
    clearDrawerError();

    const drawer = document.getElementById('edit-drawer');
    drawer.setAttribute('data-mode', 'add');
    drawer.classList.remove('hidden');

    document.getElementById('drawer-title').textContent = '＋ 新增会员';
    document.getElementById('drawer-subtitle').textContent = prefillParent ? ('直推挂靠在 ' + prefillParent + ' 名下') : '新增后自动重排树状图与三透镜汇总';
    document.getElementById('drawer-breadcrumb').innerHTML = '<span class="font-semibold">新增会员</span>' + (prefillParent ? ' <span class="text-muted">› 所属上级：' + escHtml(prefillParent) + '</span>' : '');
    document.getElementById('drawer-metrics-box').classList.add('hidden');

    const fPhone = document.getElementById('field-phone');
    fPhone.value = '';
    fPhone.readOnly = false;
    const defaultParent = prefillParent !== undefined
      ? prefillParent
      : (state.agencyFilter !== 'ALL' && state.agencyFilter !== UNASSIGNED_ROOT && state.agencyFilter !== CYCLE_ROOT ? state.agencyFilter : '');
    document.getElementById('field-parent').value = defaultParent;
    document.getElementById('field-id').value = '';
    document.getElementById('field-name').value = '';
    document.getElementById('field-deposit').value = '0';
    document.getElementById('field-actual-withdraw').value = '0';
    document.getElementById('field-balance').value = '0';
    document.getElementById('field-base').value = '0';
    document.getElementById('field-note').value = '';
    const fReg = document.getElementById('field-region');
    const fLock = document.getElementById('field-region-locked');
    if (fReg) fReg.value = '';
    if (fLock) fLock.checked = false;
    state.drawerCustomTags = [];
    renderDrawerTagWidgets();
    syncDrawerRegionStatusBadge();
    document.getElementById('field-reg-time').value = nowDateTimeStr();
    document.getElementById('field-raw-withdraw').value = '0';
    document.getElementById('field-total-assets').value = '0';
    document.getElementById('field-first-deposit').value = '';
    document.getElementById('field-last-login').value = '';

    document.getElementById('btn-save-member').textContent = '💾 确认新增会员';
    document.getElementById('drawer-edit-actions').classList.add('hidden');
    updateDrawerCashflowPreview();
    fPhone.focus();
  }

  function closeEditDrawer() {
    state.drawerSessionSeq++;
    state.drawerOpenSeq++;
    state.isDrawerOpen = false;
    state.drawerPhone = null;
    setDrawerDirty(false);
    clearDrawerError();
    const drawer = document.getElementById('edit-drawer');
    if (drawer) drawer.classList.add('hidden');
    notifyCollabActivePhone('');
  }

  async function saveDrawerForm() {
    if (state.isSaving) return;
    clearDrawerError();
    const phoneRes = normalizePhoneValue(document.getElementById('field-phone').value);
    if (!phoneRes.ok) {
      showDrawerError('[INVALID_INPUT] ' + phoneRes.reason);
      return;
    }
    const parentRes = normalizeParentValue(document.getElementById('field-parent').value);
    if (!parentRes.ok) {
      showDrawerError('[INVALID_INPUT] ' + parentRes.reason);
      return;
    }

    const moneyFields = [
      ['field-deposit', '充值金额'],
      ['field-actual-withdraw', '实际提现金额'],
      ['field-balance', '会员余额'],
      ['field-base', '固定底仓'],
      ['field-raw-withdraw', '原始提现金额'],
      ['field-total-assets', '总资产']
    ];
    const parsedMoney = {};
    for (const [fid, label] of moneyFields) {
      const el = document.getElementById(fid);
      if (el && el.validity && el.validity.badInput) {
        showDrawerError('[INVALID_INPUT] ' + label + ' 格式无效（请输入有效数字）');
        return;
      }
      const mr = parseMoneyInput(el ? el.value : '');
      if (!mr.ok) {
        showDrawerError('[INVALID_INPUT] ' + label + ' ' + mr.reason);
        return;
      }
      parsedMoney[fid] = mr.value;
    }

    const dateFields = [
      ['field-reg-time', '注册时间'],
      ['field-first-deposit', '首次充值时间'],
      ['field-last-login', '最近登录时间']
    ];
    const parsedDates = {};
    for (const [fid, label] of dateFields) {
      const el = document.getElementById(fid);
      const dr = parseDateTimeStrict(el ? el.value : '', false);
      if (!dr.ok) {
        showDrawerError('[INVALID_INPUT] ' + label + ' ' + dr.reason + '（请使用 YYYY-MM-DD HH:MM:SS）');
        return;
      }
      parsedDates[fid] = dr.value;
    }

    const phone = phoneRes.value;
    const parent = parentRes.value;
    const fReg = document.getElementById('field-region');
    const fLock = document.getElementById('field-region-locked');
    const cleanNoteText = cleanText(document.getElementById('field-note').value);
    const composedNote = buildNoteWithRegionAndTags(
      cleanNoteText,
      fReg ? fReg.value : '',
      fLock ? !!fLock.checked : false,
      state.drawerCustomTags
    );

    const payload = {
      phone,
      parent,
      id: document.getElementById('field-id').value.replace(ILLEGAL_CTRL_RE, '').replace(/[\r\n]/g, ' ').trim(),
      name: cleanText(document.getElementById('field-name').value),
      deposit: parsedMoney['field-deposit'],
      actualWithdraw: parsedMoney['field-actual-withdraw'],
      balance: parsedMoney['field-balance'],
      basePosition: parsedMoney['field-base'],
      rawWithdraw: parsedMoney['field-raw-withdraw'],
      totalAssets: parsedMoney['field-total-assets'],
      note: composedNote,
      regTime: parsedDates['field-reg-time'],
      firstDepositTime: parsedDates['field-first-deposit'],
      lastLoginTime: parsedDates['field-last-login']
    };

    const wasAdd = state.drawerMode === 'add';

    // Pre-flight duplicate & DFS cycle check BEFORE any state mutation
    const parentMap = new Map();
    for (const r of state.records) {
      if (!parentMap.has(r.phone)) parentMap.set(r.phone, r.parent || '');
    }

    if (wasAdd) {
      if (parentMap.has(phone)) {
        showDrawerError('[DUPLICATE_PHONE] 手机号 ' + phone + ' 已存在，请勿重复新增');
        return;
      }
      if (wouldCreateCycle(parentMap, phone, parent)) {
        showDrawerError('[CYCLE_DETECTED] 不能将所属上级设为本人或已有下级，否则会形成层级环路');
        return;
      }
    } else {
      if (!parentMap.has(phone)) {
        showDrawerError('[NOT_FOUND] 未找到该会员记录：' + phone);
        return;
      }
      if (wouldCreateCycle(parentMap, phone, parent)) {
        showDrawerError('[CYCLE_DETECTED] 检测到层级环路：不能将 ' + phone + ' 的所属上级设为本人或其下级 ' + parent);
        return;
      }
    }

    const prevSnapshot = state.records.map(cloneRecord);

    if (state.mode === 'apps_script' && getGasRun()) {
      const saveBtn = document.getElementById('btn-save-member');
      const saveDrawerSeq = ++state.drawerSessionSeq;
      const saveOpenSeq = state.drawerOpenSeq;
      state.isSaving = true;
      state.mutationEpoch++;
      if (saveBtn) saveBtn.disabled = true;
      try {
        const rpc = wasAdd ? 'addMember' : 'updateMember';
        const res = await callGas(rpc, payload);
        const sameDrawerSession = state.isDrawerOpen && state.drawerSessionSeq === saveDrawerSeq;
        if (!res || !res.ok) {
          const errMsg = '[' + (res && res.errorCode ? res.errorCode : 'INTERNAL_ERROR') + '] ' + (res && res.message ? res.message : '保存失败');
          if (sameDrawerSession) showDrawerError(errMsg);
          else showToast(errMsg, true);
          return;
        }
        const sameOpenAddDrawer = wasAdd && !sameDrawerSession &&
          state.isDrawerOpen && state.drawerMode === 'add' &&
          state.drawerOpenSeq === saveOpenSeq &&
          normalizePhoneValue(document.getElementById('field-phone').value).value === phone;
        if (sameDrawerSession) setDrawerDirty(false);
        applyServerRecords(res.records, res.version);
        pushUndoEntry(wasAdd ? ('新增会员 ' + phone) : ('修改会员 ' + phone), prevSnapshot, state.records, phone, phone);
        const anc = getAncestorPhones(phone);
        if (state.metrics && state.metrics.byPhone[phone]) {
          state.expandedSet.add(state.metrics.byPhone[phone].topAgency);
          for (const ap of anc) state.expandedSet.add(ap);
          state.highlightedLineage = new Set([state.metrics.byPhone[phone].topAgency, ...anc, phone]);
        }
        if (sameDrawerSession) {
          openEditDrawer(phone);
        } else if (sameOpenAddDrawer && state.metrics && state.metrics.byPhone[phone]) {
          const rec = state.metrics.byPhone[phone];
          state.drawerMode = 'edit';
          state.drawerPhone = phone;
          state.selectedPhone = phone;
          populateEditDrawerChrome(rec);
          const fPhone = document.getElementById('field-phone');
          fPhone.value = rec.phone;
          fPhone.readOnly = true;
        }
        if (state.activeView === 'tree') renderTreeSvg(true);
        showToast(wasAdd ? ('已新增会员 ' + phone) : ('已保存修改：' + phone));
      } catch (err) {
        const sameDrawerSession = state.isDrawerOpen && state.drawerSessionSeq === saveDrawerSeq;
        const errMsg = '[' + (err.errorCode || 'INTERNAL_ERROR') + '] ' + (err.message || '保存异常');
        if (sameDrawerSession) showDrawerError(errMsg);
        else showToast(errMsg, true);
      } finally {
        state.isSaving = false;
        state.mutationEpoch++;
        if (saveBtn) saveBtn.disabled = false;
      }
      return;
    }

    const nowStr = nowDateTimeStr();
    let finalRecord = null;
    if (wasAdd) {
      finalRecord = Object.assign({
        topAgency: '', depth: 1, directCount: 0, fullPath: ''
      }, payload, {
        regTime: payload.regTime || nowStr,
        firstDepositTime: payload.firstDepositTime || (payload.deposit > 0 ? nowStr : ''),
        cashflow: calcCashflow(payload.deposit, payload.actualWithdraw)
      });
    } else {
      const target = state.records.find((r) => r.phone === phone);
      finalRecord = Object.assign({}, target || {}, payload, {
        firstDepositTime: payload.firstDepositTime || (payload.deposit > 0 && target && !target.firstDepositTime ? nowStr : payload.firstDepositTime),
        cashflow: calcCashflow(payload.deposit, payload.actualWithdraw)
      });
    }

    if (state.mode === 'desktop_exe' && state.collab.active) {
      const saveBtn = document.getElementById('btn-save-member');
      state.isSaving = true;
      if (saveBtn) saveBtn.disabled = true;
      try {
        const res = await collabDispatchMutation(wasAdd ? 'addMember' : 'updateMember', { payload: finalRecord });
        if (!res || !res.ok) {
          showDrawerError('[' + (res && res.errorCode ? res.errorCode : 'SYNC_ERROR') + '] ' + (res && res.message ? res.message : '实时同步失败'));
          return;
        }
        if (res.version) state.collab.version = Number(res.version) || state.collab.version;
      } catch (err) {
        showDrawerError('实时同步异常：' + (err && err.message ? err.message : err));
        return;
      } finally {
        state.isSaving = false;
        if (saveBtn) saveBtn.disabled = false;
      }
    }

    // Artifact / Desktop EXE local commit
    if (wasAdd) {
      state.records.push(finalRecord);
    } else {
      const target = state.records.find((r) => r.phone === phone);
      if (target) Object.assign(target, finalRecord);
    }
    pushUndoEntry(wasAdd ? ('新增会员 ' + phone) : ('修改会员 ' + phone), prevSnapshot, state.records, wasAdd ? parent : phone, phone);
    saveArtifactLocalStorage();
    recomputeAndRenderAll();
    setDrawerDirty(false);
    // Ensure newly added or moved node is expanded/visible
    const anc = getAncestorPhones(phone);
    let rollupToast = '';
    if (state.metrics && state.metrics.byPhone[phone]) {
      const savedM = state.metrics.byPhone[phone];
      state.expandedSet.add(savedM.topAgency);
      for (const ap of anc) state.expandedSet.add(ap);
      state.highlightedLineage = new Set([savedM.topAgency, ...anc, phone]);
      const pNode = savedM.parent && state.metrics.byPhone[savedM.parent]
        ? state.metrics.byPhone[savedM.parent]
        : state.metrics.byRoot[savedM.topAgency];
      if (pNode) {
        const pLabel = savedM.parent && state.metrics.byPhone[savedM.parent] ? savedM.parent : savedM.topAgency;
        rollupToast = ' · 上级 ' + pLabel + ' 团队现金流已自动更新为 ' + fmtSignedMoney(pNode._teamCashflowBig);
      }
    }
    openEditDrawer(phone);
    if (state.activeView === 'tree') renderTreeSvg(true);
    showToast((wasAdd ? ('✅ 已新增下级 ' + phone) : ('✅ 已保存修改：' + phone)) + rollupToast);
  }

  /* =========================================================================
   * 10B. Unified Atomic Mutation Helpers (Single / Batch Region Lock / Tags)
   *      & M10 Left Double-Click In-Place Floating Card Editor
   * ========================================================================= */
  async function commitMemberFields(phone, fieldUpdates, undoLabel) {
    if (state.isSaving || !phone) return false;
    const target = state.records.find((r) => r.phone === phone);
    if (!target) return false;

    const updated = Object.assign(cloneRecord(target), fieldUpdates || {});
    updated.deposit = round2(updated.deposit);
    updated.actualWithdraw = round2(updated.actualWithdraw);
    updated.balance = round2(updated.balance);
    updated.basePosition = round2(updated.basePosition);
    updated.rawWithdraw = round2(updated.rawWithdraw);
    updated.totalAssets = round2(updated.totalAssets);
    updated.cashflow = calcCashflow(updated.deposit, updated.actualWithdraw);
    if (updated.parent === UNASSIGNED_ROOT) updated.parent = '';

    if (updated.parent !== target.parent && wouldCreateCycleLocal(state.records, phone, updated.parent)) {
      showToast('🚫 不能将所属上级设为自身或其下级，已拦截环路', true);
      return false;
    }
    if (recordsEqualCanonical(target, updated)) return true;

    const prevSnapshot = state.records.map(cloneRecord);
    const lbl = undoLabel || ('编辑会员 ' + phone);

    if (state.mode === 'apps_script' && getGasRun()) {
      state.isSaving = true;
      state.mutationEpoch++;
      try {
        const res = await callGas('updateMember', updated);
        if (!res || !res.ok) {
          showToast('保存失败：' + (res && res.message ? res.message : '未知错误'), true);
          return false;
        }
        applyServerRecords(res.records, res.version);
        pushUndoEntry(lbl, prevSnapshot, state.records, phone, phone);
      } catch (err) {
        showToast('保存异常：' + (err && err.message ? err.message : err), true);
        return false;
      } finally {
        state.isSaving = false;
        state.mutationEpoch++;
      }
    } else {
      if (state.mode === 'desktop_exe' && state.collab.active) {
        state.isSaving = true;
        try {
          const res = await collabDispatchMutation('updateMember', { payload: updated, opLabel: lbl });
          if (!res || !res.ok) {
            showToast('实时同步失败：' + (res && res.message ? res.message : '未知错误'), true);
            return false;
          }
          if (res.version) state.collab.version = Number(res.version) || state.collab.version;
        } catch (err) {
          showToast('实时同步异常：' + (err && err.message ? err.message : err), true);
          return false;
        } finally {
          state.isSaving = false;
        }
      }
      Object.assign(target, updated);
      pushUndoEntry(lbl, prevSnapshot, state.records, phone, phone);
      saveArtifactLocalStorage();
      recomputeAndRenderAll();
    }

    flashRemotePhones([phone]);
    if (state.activeView === 'tree') renderTreeSvg(true);
    return true;
  }

  async function commitBatchRecordPatch(upsertRecords, undoLabel, focusPhone) {
    if (state.isSaving || !upsertRecords || upsertRecords.length === 0) return false;
    const prevSnapshot = state.records.map(cloneRecord);
    const lbl = undoLabel || ('批量更新 ' + upsertRecords.length + ' 条记录');

    if (state.mode === 'apps_script' && getGasRun()) {
      state.isSaving = true;
      state.mutationEpoch++;
      try {
        const res = await callGas('restorePatch', { upsertRecords, deletePhones: [], opLabel: lbl });
        if (!res || !res.ok) {
          showToast('批量保存失败：' + (res && res.message ? res.message : '未知错误'), true);
          return false;
        }
        applyServerRecords(res.records, res.version);
        pushUndoEntry(lbl, prevSnapshot, state.records, focusPhone || null, focusPhone || null);
      } catch (err) {
        showToast('批量保存异常：' + (err && err.message ? err.message : err), true);
        return false;
      } finally {
        state.isSaving = false;
        state.mutationEpoch++;
      }
    } else {
      if (state.mode === 'desktop_exe' && state.collab.active) {
        state.isSaving = true;
        try {
          const res = await collabDispatchMutation('restorePatch', { upsertRecords, deletePhones: [], opLabel: lbl });
          if (!res || !res.ok) {
            showToast('实时同步批量保存失败：' + (res && res.message ? res.message : '未知错误'), true);
            return false;
          }
          if (res.version) state.collab.version = Number(res.version) || state.collab.version;
        } catch (err) {
          showToast('实时同步批量保存异常：' + (err && err.message ? err.message : err), true);
          return false;
        } finally {
          state.isSaving = false;
        }
      }
      applyLocalPatch(upsertRecords, []);
      pushUndoEntry(lbl, prevSnapshot, state.records, focusPhone || null, focusPhone || null);
      saveArtifactLocalStorage();
      recomputeAndRenderAll();
    }

    flashRemotePhones(upsertRecords.map((r) => r.phone));
    if (state.activeView === 'tree') renderTreeSvg(true);
    return true;
  }

  async function setMembersRegionLocked(phones, regionStr, locked) {
    const cleanReg = String(regionStr || '').replace(/^[📍📌\s]+/, '').replace(/[\[\]]/g, '').trim();
    const list = Array.from(new Set((phones || []).filter(Boolean)));
    if (list.length === 0) return false;
    const upserts = [];
    for (const ph of list) {
      const rec = state.records.find((r) => r.phone === ph);
      if (!rec) continue;
      const parsed = parseNoteTags(rec.note);
      const nonReg = getNonRegionTags(rec.note);
      const nextNote = buildNoteWithRegionAndTags(parsed.cleanNote, cleanReg, locked !== false, nonReg);
      if (nextNote !== rec.note) {
        const copy = cloneRecord(rec);
        copy.note = nextNote;
        upserts.push(copy);
      }
    }
    if (upserts.length === 0) {
      showToast('地区无变化');
      return true;
    }
    const lbl = list.length === 1
      ? ('锁定地区 ' + list[0] + ' → ' + (cleanReg || '清空'))
      : ('批量锁定 ' + upserts.length + ' 人地区 → ' + (cleanReg || '清空'));
    const ok = await commitBatchRecordPatch(upserts, lbl, list[0]);
    if (ok) {
      showToast('✅ ' + lbl + (cleanReg && locked !== false ? ' 📌（后续导表永不覆盖）' : ''));
    }
    return ok;
  }

  async function toggleMembersCustomTag(phones, color, label, forceAdd) {
    const cleanLbl = String(label || '').replace(/[\[\]]/g, '').trim();
    const list = Array.from(new Set((phones || []).filter(Boolean)));
    if (!cleanLbl || list.length === 0) return false;
    const upserts = [];
    let addedCount = 0;
    let removedCount = 0;
    for (const ph of list) {
      const rec = state.records.find((r) => r.phone === ph);
      if (!rec) continue;
      const parsed = parseNoteTags(rec.note);
      const regInfo = getNodeRegionInfo(rec.note);
      let nonReg = getNonRegionTags(rec.note).slice();
      const idx = nonReg.findIndex((t) => t.label === cleanLbl);
      if (idx >= 0 && !forceAdd) {
        nonReg.splice(idx, 1);
        removedCount++;
      } else if (idx < 0) {
        nonReg.push({ color: color || 'blue', label: cleanLbl });
        addedCount++;
      }
      const nextNote = buildNoteWithRegionAndTags(parsed.cleanNote, regInfo.region, regInfo.locked, nonReg);
      if (nextNote !== rec.note) {
        const copy = cloneRecord(rec);
        copy.note = nextNote;
        upserts.push(copy);
      }
    }
    if (upserts.length === 0) return true;
    const lbl = addedCount >= removedCount
      ? ('打标「' + cleanLbl + '」(' + upserts.length + '人)')
      : ('移除标签「' + cleanLbl + '」(' + upserts.length + '人)');
    const ok = await commitBatchRecordPatch(upserts, lbl, list[0]);
    if (ok) showToast('🏷️ 已' + lbl);
    return ok;
  }

  /* M10: Left Double-Click In-Place Floating Card Editor */
  function renderInlineTagWidgets() {
    if (!state.inlineEdit) return;
    const actEl = document.getElementById('ie-active-tags');
    const preEl = document.getElementById('ie-preset-tags');
    const dotEl = document.getElementById('ie-color-dots');
    if (!actEl || !preEl || !dotEl) return;
    const h = renderTagPickerHtml(state.inlineEdit.tags, state.inlineEdit.color, 'ie');
    actEl.innerHTML = h.activeHtml;
    preEl.innerHTML = h.presetHtml;
    dotEl.innerHTML = h.dotsHtml;
  }

  function updateInlineCashflowPreview() {
    const depEl = document.getElementById('ie-deposit');
    const awdEl = document.getElementById('ie-actual-withdraw');
    const pvEl = document.getElementById('ie-cashflow-preview');
    if (!depEl || !awdEl || !pvEl) return;
    const depC = BigInt(toCents(depEl.value === '' ? 0 : depEl.value));
    const awdC = BigInt(toCents(awdEl.value === '' ? 0 : awdEl.value));
    const cf = depC - awdC;
    pvEl.textContent = '个人存取差 ' + fmtSignedMoney(cf);
    pvEl.className = 'font-bold tabular-nums text-xs ' + (cf > 0n ? 'text-pos' : (cf < 0n ? 'text-neg' : 'text-muted'));
  }

  function syncInlineRegionLockBadge() {
    const badge = document.getElementById('ie-region-lock-badge');
    const regEl = document.getElementById('ie-region');
    if (!badge || !regEl || !state.inlineEdit) return;
    const cur = String(regEl.value || '').trim();
    if (!cur) {
      badge.textContent = '空白';
      badge.className = 'text-xs font-semibold text-muted';
    } else if (cur !== state.inlineEdit.origRegion || state.inlineEdit.origLocked) {
      badge.textContent = '📌 人工锁定';
      badge.className = 'text-xs font-semibold text-prim';
    } else {
      badge.textContent = '📍 IP推算';
      badge.className = 'text-xs font-semibold text-pos';
    }
  }

  async function openInlineCardEditor(phone) {
    if (!guardWritable('编辑会员资料')) return;
    const m = state.metrics;
    if (!m || !m.byPhone[phone]) return;
    if (state.inlineEdit && state.inlineEdit.phone === phone) {
      const nInp = document.getElementById('ie-name');
      if (nInp) { nInp.focus(); nInp.select(); }
      return;
    }
    if (state.inlineEdit) {
      await closeInlineCardEditor(true);
    }
    closeCanvasContextMenu();
    cancelQuickDraft(false);

    const rec = m.byPhone[phone];
    const parsed = parseNoteTags(rec.note);
    const regInfo = getNodeRegionInfo(rec.note);
    const nonReg = getNonRegionTags(rec.note);

    state.selectedPhone = phone;
    state.selectedKey = phone;
    state.selectedIsRoot = false;
    const anc = getAncestorPhones(phone);
    state.highlightedLineage = new Set([rec.topAgency, ...anc, phone]);

    state.inlineEdit = {
      phone,
      tags: nonReg.map((t) => ({ color: t.color, label: t.label })),
      color: 'blue',
      origRegion: regInfo.region || '',
      origLocked: !!regInfo.locked
    };

    const editor = document.getElementById('inline-card-editor');
    const vpBox = document.getElementById('tree-viewport-box');
    if (!editor || !vpBox) return;

    document.getElementById('ie-title').textContent = '✏️ 原位编辑 · ' + rec.phone + ' [L' + rec.depth + ']';
    document.getElementById('ie-name').value = rec.name || '';
    document.getElementById('ie-region').value = regInfo.region || '';
    document.getElementById('ie-id').value = rec.id || '';
    document.getElementById('ie-deposit').value = rec.deposit;
    document.getElementById('ie-actual-withdraw').value = rec.actualWithdraw;
    document.getElementById('ie-balance').value = rec.balance;
    document.getElementById('ie-base').value = rec.basePosition;
    document.getElementById('ie-note').value = parsed.cleanNote || '';
    document.getElementById('ie-parent').value = rec.parent || '';
    document.getElementById('ie-reg-time').value = rec.regTime || '';
    const customInp = document.getElementById('ie-custom-tag-input');
    if (customInp) customInp.value = '';
    const moreDet = document.getElementById('ie-more-details');
    if (moreDet) moreDet.open = false;

    renderInlineTagWidgets();
    updateInlineCashflowPreview();
    syncInlineRegionLockBadge();

    editor.setAttribute('data-phone', phone);
    editor.classList.remove('hidden');

    // Anchor near the card without covering the card itself (below -> above -> right -> left)
    const vpRect = vpBox.getBoundingClientRect();
    const placed = state.lastLayout && state.lastLayout.nodes.find((n) => !n.isRoot && !n.isDraft && n.key === phone);
    const edW = Math.min(430, Math.max(320, vpRect.width - 24));
    const edH = Math.min(editor.offsetHeight || 360, vpRect.height - 24);
    let left = 24;
    let top = 24;
    if (placed) {
      const k = state.viewport.scale;
      const cx1 = state.viewport.tx + placed.x * k;
      const cy1 = state.viewport.ty + placed.y * k;
      const cx2 = cx1 + placed.w * k;
      const cy2 = cy1 + placed.h * k;
      if (cy2 + 8 + edH <= vpRect.height - 12) {
        left = Math.max(12, Math.min(vpRect.width - edW - 12, cx1));
        top = cy2 + 8;
      } else if (cy1 - 8 - edH >= 12) {
        left = Math.max(12, Math.min(vpRect.width - edW - 12, cx1));
        top = cy1 - 8 - edH;
      } else if (cx2 + 16 + edW <= vpRect.width - 12) {
        left = cx2 + 16;
        top = Math.max(12, Math.min(vpRect.height - edH - 12, cy1 - 24));
      } else if (cx1 - 16 - edW >= 12) {
        left = cx1 - 16 - edW;
        top = Math.max(12, Math.min(vpRect.height - edH - 12, cy1 - 24));
      } else {
        left = Math.max(12, Math.min(vpRect.width - edW - 12, cx1));
        top = Math.max(12, Math.min(vpRect.height - edH - 12, cy2 + 8));
      }
    } else {
      left = Math.max(12, (vpRect.width - edW) / 2);
      top = Math.max(12, (vpRect.height - edH) / 2);
    }
    editor.style.left = Math.round(left) + 'px';
    editor.style.top = Math.round(top) + 'px';

    renderTreeSvg(false);
    const nInp = document.getElementById('ie-name');
    if (nInp) {
      nInp.focus();
      nInp.select();
    }
  }

  async function commitInlineCardEditor() {
    if (!state.inlineEdit) return true;
    const sess = state.inlineEdit;
    const phone = sess.phone;
    const target = state.records.find((r) => r.phone === phone);
    if (!target) {
      closeInlineCardEditor(false);
      return false;
    }

    const parentRes = normalizeParentValue(document.getElementById('ie-parent').value);
    if (!parentRes.ok) {
      showToast('所属上级格式无效：' + parentRes.reason, true);
      return false;
    }
    const regDateRes = parseDateTimeStrict(document.getElementById('ie-reg-time').value, false);
    if (!regDateRes.ok) {
      showToast('注册时间格式无效：' + regDateRes.reason, true);
      return false;
    }
    const depRes = parseMoneyInput(document.getElementById('ie-deposit').value);
    const awdRes = parseMoneyInput(document.getElementById('ie-actual-withdraw').value);
    const balRes = parseMoneyInput(document.getElementById('ie-balance').value);
    const baseRes = parseMoneyInput(document.getElementById('ie-base').value);
    if (!depRes.ok || !awdRes.ok || !balRes.ok || !baseRes.ok) {
      showToast('金额字段格式无效，请输入有效数字', true);
      return false;
    }

    const newRegion = String(document.getElementById('ie-region').value || '').replace(/^[📍📌\s]+/, '').trim();
    const regionChanged = newRegion !== sess.origRegion;
    const locked = newRegion ? (regionChanged ? true : sess.origLocked) : false;
    const composedNote = buildNoteWithRegionAndTags(
      cleanText(document.getElementById('ie-note').value),
      newRegion,
      locked,
      sess.tags
    );

    const updates = {
      name: cleanText(document.getElementById('ie-name').value),
      id: String(document.getElementById('ie-id').value || '').replace(ILLEGAL_CTRL_RE, '').replace(/[\r\n]/g, ' ').trim(),
      deposit: depRes.value,
      actualWithdraw: awdRes.value,
      balance: balRes.value,
      basePosition: baseRes.value,
      parent: parentRes.value,
      regTime: regDateRes.value,
      note: composedNote
    };

    // Hide editor immediately before async commit to prevent re-entrant outside-click loops
    state.inlineEdit = null;
    const editor = document.getElementById('inline-card-editor');
    if (editor) editor.classList.add('hidden');

    const probe = Object.assign(cloneRecord(target), updates);
    probe.cashflow = calcCashflow(probe.deposit, probe.actualWithdraw);
    if (recordsEqualCanonical(target, probe)) {
      focusCanvasViewport();
      return true;
    }

    const okPromise = commitMemberFields(phone, updates, '原位编辑 ' + phone);
    state.pendingInlineCommitPromise = okPromise;
    let ok = false;
    try {
      ok = await okPromise;
    } finally {
      if (state.pendingInlineCommitPromise === okPromise) state.pendingInlineCommitPromise = null;
    }
    if (ok) {
      let rollupNote = '';
      if (state.metrics && state.metrics.byPhone[phone]) {
        const sm = state.metrics.byPhone[phone];
        const pNode = sm.parent && state.metrics.byPhone[sm.parent] ? state.metrics.byPhone[sm.parent] : state.metrics.byRoot[sm.topAgency];
        if (pNode) {
          const pLbl = sm.parent && state.metrics.byPhone[sm.parent] ? sm.parent : sm.topAgency;
          rollupNote = ' · 上级 ' + pLbl + ' 团队现金流 ' + fmtSignedMoney(pNode._teamCashflowBig);
        }
      }
      showToast('✅ 已保存 ' + phone + (regionChanged && newRegion ? ('（地区 ' + newRegion + ' 已 📌 锁定）') : '') + rollupNote);
    }
    focusCanvasViewport();
    return ok;
  }

  async function closeInlineCardEditor(autoSave) {
    if (!state.inlineEdit) {
      const editor = document.getElementById('inline-card-editor');
      if (editor) editor.classList.add('hidden');
      return;
    }
    if (autoSave) {
      await commitInlineCardEditor();
      return;
    }
    state.inlineEdit = null;
    const editor = document.getElementById('inline-card-editor');
    if (editor) editor.classList.add('hidden');
    focusCanvasViewport();
  }

  /* Safe Delete Modal (Single & Multi-Select Batch Mode) */
  function openDeleteModal(phone) {
    if (!guardWritable('删除会员')) return;
    const m = state.metrics;
    if (!m || !m.byPhone[phone]) return;
    state.deleteModalBatchPhones = null;
    const rec = m.byPhone[phone];
    const modal = document.getElementById('delete-modal');
    modal.setAttribute('data-target-phone', phone);
    modal.setAttribute('data-mode', 'single');
    modal.classList.remove('hidden');

    // Compute exact raw-parent direct count & cycle-safe BFS cascade count matching executeDeleteMember / Code.gs
    const rawChildMap = new Map();
    const seenRawPhones = new Set();
    for (const r of state.records) {
      if (!r.phone || seenRawPhones.has(r.phone)) continue;
      seenRawPhones.add(r.phone);
      const rp = r.parent || '';
      if (!rawChildMap.has(rp)) rawChildMap.set(rp, []);
      rawChildMap.get(rp).push(r.phone);
    }
    const actualDirectCount = new Set((rawChildMap.get(phone) || []).filter((ch) => ch !== phone)).size;
    const cascadeVisited = new Set([phone]);
    const bfsQueue = [phone];
    for (let qi = 0; qi < bfsQueue.length; qi++) {
      const cur = bfsQueue[qi];
      for (const ch of (rawChildMap.get(cur) || [])) {
        if (!cascadeVisited.has(ch)) {
          cascadeVisited.add(ch);
          bfsQueue.push(ch);
        }
      }
    }
    const actualCascadeCount = cascadeVisited.size;

    document.getElementById('delete-modal-info').innerHTML =
      '<div>目标会员：<strong>' + escHtml(rec.phone) + '</strong>' + (rec.name ? ' (' + escHtml(rec.name) + ')' : '') + '</div>' +
      '<div>当前所属上级：<strong>' + escHtml(rec.parent || UNASSIGNED_ROOT) + '</strong> · 直推下级 <strong>' + actualDirectCount + '</strong> 人 · 整个子团队共 <strong>' + actualCascadeCount + '</strong> 人（含本人）</div>';

    const rRep = document.getElementById('delete-strategy-reparent');
    const rCas = document.getElementById('delete-strategy-cascade');
    const cRow = document.getElementById('delete-cascade-confirm-row');
    const cBox = document.getElementById('delete-cascade-confirm');
    const cLbl = document.getElementById('delete-cascade-confirm-label');
    const btnOk = document.getElementById('btn-confirm-delete');

    rRep.checked = true;
    rCas.checked = false;
    cBox.checked = false;
    cRow.classList.add('hidden');
    cLbl.textContent = '我已确认永久级联删除 ' + rec.phone + ' 及全部 ' + (actualCascadeCount - 1) + ' 名下级成员（共 ' + actualCascadeCount + ' 人）';
    btnOk.disabled = false;
  }

  function openBatchDeleteModal(phones) {
    const valid = Array.from(new Set((phones || []).filter((p) => state.metrics && state.metrics.byPhone[p])));
    if (valid.length === 0) return;
    if (valid.length === 1) {
      openDeleteModal(valid[0]);
      return;
    }
    state.deleteModalBatchPhones = valid;
    const modal = document.getElementById('delete-modal');
    modal.setAttribute('data-target-phone', valid.join(','));
    modal.setAttribute('data-mode', 'batch');
    modal.classList.remove('hidden');

    const cascadeAll = collectSubtreePhones(valid);
    const branchCount = valid.filter((p) => state.records.some((r) => r.phone !== p && r.parent === p)).length;
    const extraDesc = Math.max(0, cascadeAll.size - valid.length);

    document.getElementById('delete-modal-info').innerHTML =
      '<div>批量删除已选中的 <strong>' + valid.length + '</strong> 个节点（其中 <strong>' + branchCount + '</strong> 个节点带有下级分支）</div>' +
      '<div>若选「安全防断链删除」：仅删这 <strong>' + valid.length + '</strong> 个节点，其存活下级自动上移挂靠原上级；若选「级联删除」：将删除整个子树共 <strong>' + cascadeAll.size + '</strong> 人（含 <strong>' + extraDesc + '</strong> 名下级）。</div>';

    const rRep = document.getElementById('delete-strategy-reparent');
    const rCas = document.getElementById('delete-strategy-cascade');
    const cRow = document.getElementById('delete-cascade-confirm-row');
    const cBox = document.getElementById('delete-cascade-confirm');
    const cLbl = document.getElementById('delete-cascade-confirm-label');
    const btnOk = document.getElementById('btn-confirm-delete');

    rRep.checked = true;
    rCas.checked = false;
    cBox.checked = false;
    cRow.classList.add('hidden');
    cLbl.textContent = '我已确认批量级联删除这 ' + valid.length + ' 个分支及全部下级（共 ' + cascadeAll.size + ' 人）';
    btnOk.disabled = false;
  }

  async function executeBatchDeletePhones(phones, strategy) {
    if (state.isSaving) return false;
    const targetList = Array.from(new Set((phones || []).filter((p) => state.records.some((r) => r.phone === p))));
    if (targetList.length === 0) return false;

    const prevSnapshot = state.records.map(cloneRecord);
    const origParentByPhone = new Map();
    for (const r of state.records) {
      if (r.phone && !origParentByPhone.has(r.phone)) origParentByPhone.set(r.phone, r.parent || '');
    }

    let deletedSet = new Set(targetList);
    let nextRecords = [];
    let reparentedCount = 0;

    if (strategy === 'cascade') {
      deletedSet = collectSubtreePhones(targetList);
      nextRecords = state.records.filter((r) => !deletedSet.has(r.phone)).map(cloneRecord);
    } else {
      const remaining = state.records.filter((r) => !deletedSet.has(r.phone)).map(cloneRecord);
      const findSurvivingAncestor = (startParent) => {
        let cur = startParent || '';
        const seen = new Set();
        while (cur && deletedSet.has(cur) && !seen.has(cur)) {
          seen.add(cur);
          cur = origParentByPhone.get(cur) || '';
        }
        return deletedSet.has(cur) ? '' : cur;
      };
      const remParentMap = new Map();
      for (const r of remaining) {
        if (r.phone && !remParentMap.has(r.phone)) {
          remParentMap.set(r.phone, deletedSet.has(r.parent) ? '' : (r.parent || ''));
        }
      }
      for (const r of remaining) {
        if (r.parent && deletedSet.has(r.parent)) {
          const cand = findSurvivingAncestor(r.parent);
          const nextP = (cand === r.phone || wouldCreateCycle(remParentMap, r.phone, cand)) ? '' : cand;
          r.parent = nextP;
          remParentMap.set(r.phone, nextP);
          reparentedCount++;
        }
      }
      nextRecords = remaining;
    }

    const diff = diffAffectedRecords(prevSnapshot, nextRecords);
    const lbl = (strategy === 'cascade' ? '批量级联删除 ' : '批量删除 ') + deletedSet.size + ' 人';

    if (state.mode === 'apps_script' && getGasRun()) {
      state.isSaving = true;
      state.mutationEpoch++;
      try {
        const res = await callGas('restorePatch', {
          upsertRecords: diff.redoUpsert,
          deletePhones: diff.redoDelete,
          opLabel: lbl
        });
        if (!res || !res.ok) {
          showToast('批量删除失败：' + (res && res.message ? res.message : '未知错误'), true);
          return false;
        }
        applyServerRecords(res.records, res.version);
        pushUndoEntry(lbl, prevSnapshot, state.records, targetList[0], null);
      } catch (err) {
        showToast('批量删除异常：' + (err && err.message ? err.message : err), true);
        return false;
      } finally {
        state.isSaving = false;
        state.mutationEpoch++;
      }
    } else {
      if (state.mode === 'desktop_exe' && state.collab.active) {
        state.isSaving = true;
        try {
          const res = await collabDispatchMutation('restorePatch', {
            upsertRecords: diff.redoUpsert,
            deletePhones: diff.redoDelete,
            opLabel: lbl
          });
          if (!res || !res.ok) {
            showToast('实时同步批量删除失败：' + (res && res.message ? res.message : '未知错误'), true);
            return false;
          }
          if (res.version) state.collab.version = Number(res.version) || state.collab.version;
        } catch (err) {
          showToast('实时同步批量删除异常：' + (err && err.message ? err.message : err), true);
          return false;
        } finally {
          state.isSaving = false;
        }
      }
      state.records = nextRecords;
      pushUndoEntry(lbl, prevSnapshot, state.records, targetList[0], null);
      saveArtifactLocalStorage();
    }

    if (state.focusRootPhone && deletedSet.has(state.focusRootPhone)) exitFocusSubtree(false);
    if (state.selectedPhone && deletedSet.has(state.selectedPhone)) state.selectedPhone = null;
    if (state.selectedKey && !state.selectedIsRoot && deletedSet.has(state.selectedKey)) state.selectedKey = null;
    if (state.isDrawerOpen && state.drawerMode === 'edit' && state.drawerPhone && deletedSet.has(state.drawerPhone)) {
      closeEditDrawer();
    }
    if (state.inlineEdit && deletedSet.has(state.inlineEdit.phone)) {
      closeInlineCardEditor(false);
    }
    for (const dp of deletedSet) {
      state.expandedSet.delete(dp);
      state.highlightedLineage.delete(dp);
      state.multiSelectedPhones.delete(dp);
    }
    state.deleteModalBatchPhones = null;
    closeDeleteModal();
    recomputeAndRenderAll();
    updateMultiSelectBar();
    focusCanvasViewport();
    showToast(strategy === 'cascade'
      ? ('🗑️ 已批量级联删除 ' + deletedSet.size + ' 名成员（按 Ctrl+Z 或点「↩️ 撤销」可完整恢复）')
      : ('🗑️ 已批量删除 ' + deletedSet.size + ' 名成员' + (reparentedCount > 0 ? ('，' + reparentedCount + ' 名下级已自动上移防断链') : '') + '（Ctrl+Z 可恢复）'));
    return true;
  }

  async function deleteMultiSelectedBranches() {
    const phones = Array.from(state.multiSelectedPhones || []).filter((p) => state.metrics && state.metrics.byPhone[p]);
    if (phones.length === 0) return false;
    if (phones.length === 1) {
      const p = phones[0];
      const hasChild = state.records.some((r) => r.phone !== p && r.parent === p);
      if (hasChild) {
        openDeleteModal(p);
        return false;
      }
      state.multiSelectedPhones.clear();
      updateMultiSelectBar();
      return deleteLeafDirectly(p);
    }
    const selSet = new Set(phones);
    // Check if ANY selected node has a child (even outside selection or inside selection)
    const anyHasChild = phones.some((p) => state.records.some((r) => r.phone !== p && r.parent === p));
    if (!anyHasChild) {
      return executeBatchDeletePhones(phones, 'reparent');
    }
    openBatchDeleteModal(phones);
    return false;
  }

  function syncDeleteModalControls() {
    const isCascade = document.getElementById('delete-strategy-cascade').checked;
    const cRow = document.getElementById('delete-cascade-confirm-row');
    const cBox = document.getElementById('delete-cascade-confirm');
    const btnOk = document.getElementById('btn-confirm-delete');
    if (isCascade) {
      cRow.classList.remove('hidden');
      btnOk.disabled = !cBox.checked;
    } else {
      cRow.classList.add('hidden');
      cBox.checked = false;
      btnOk.disabled = false;
    }
  }

  function closeDeleteModal() {
    state.deleteModalBatchPhones = null;
    document.getElementById('delete-modal').classList.add('hidden');
  }

  async function deleteLeafDirectly(phone) {
    if (state.isSaving || !phone) return;
    const target = state.records.find((r) => r.phone === phone);
    if (!target) return;
    const hasChild = state.records.some((r) => r.phone !== phone && r.parent === phone);
    if (hasChild) {
      openDeleteModal(phone);
      return;
    }
    const parentKey = target.parent || '';
    const prevSnapshot = state.records.map(cloneRecord);

    if (state.mode === 'apps_script' && getGasRun()) {
      state.isSaving = true;
      state.mutationEpoch++;
      try {
        const res = await callGas('deleteMember', phone, 'reparent');
        if (!res || !res.ok) {
          showToast('删除失败：' + (res && res.message ? res.message : '未知错误'), true);
          return;
        }
        applyServerRecords(res.records, res.version);
        pushUndoEntry('删除节点 ' + phone, prevSnapshot, state.records, phone, parentKey);
      } catch (err) {
        showToast('删除异常：' + (err && err.message ? err.message : err), true);
        return;
      } finally {
        state.isSaving = false;
        state.mutationEpoch++;
      }
    } else {
      if (state.mode === 'desktop_exe' && state.collab.active) {
        state.isSaving = true;
        try {
          const res = await collabDispatchMutation('deleteMember', { phone, childStrategy: 'reparent' });
          if (!res || !res.ok) {
            showToast('实时同步删除失败：' + (res && res.message ? res.message : '未知错误'), true);
            return;
          }
          if (res.version) state.collab.version = Number(res.version) || state.collab.version;
        } catch (err) {
          showToast('实时同步删除异常：' + (err && err.message ? err.message : err), true);
          return;
        } finally {
          state.isSaving = false;
        }
      }
      state.records = state.records.filter((r) => r.phone !== phone);
      pushUndoEntry('删除节点 ' + phone, prevSnapshot, state.records, phone, parentKey);
      if (state.focusRootPhone === phone) exitFocusSubtree(false);
      if (state.isDrawerOpen && state.drawerMode === 'edit' && state.drawerPhone === phone) {
        closeEditDrawer();
      }
      state.expandedSet.delete(phone);
      state.highlightedLineage.delete(phone);
      state.multiSelectedPhones.delete(phone);
      saveArtifactLocalStorage();
      recomputeAndRenderAll();
    }

    // Auto-select parent card for smooth keyboard flow
    if (parentKey && state.metrics && state.metrics.byPhone[parentKey]) {
      state.selectedPhone = parentKey;
      state.selectedKey = parentKey;
      state.selectedIsRoot = false;
      const anc = getAncestorPhones(parentKey);
      state.highlightedLineage = new Set([state.metrics.byPhone[parentKey].topAgency, ...anc, parentKey]);
    } else if (parentKey && state.metrics && state.metrics.byRoot[parentKey]) {
      state.selectedPhone = null;
      state.selectedKey = parentKey;
      state.selectedIsRoot = true;
      state.highlightedLineage = new Set([parentKey]);
    } else {
      state.selectedPhone = null;
      state.selectedKey = null;
      state.selectedIsRoot = false;
    }
    if (state.activeView === 'tree') renderTreeSvg(true);
    focusCanvasViewport();
    showToast('🗑️ 已删除叶子节点 ' + phone + '（按 Ctrl+Z 或点「↩️ 撤销」可立即恢复）');
  }

  async function executeDeleteMember() {
    if (state.isSaving) return;
    const modal = document.getElementById('delete-modal');
    const strategy = document.getElementById('delete-strategy-cascade').checked ? 'cascade' : 'reparent';
    if (strategy === 'cascade' && !document.getElementById('delete-cascade-confirm').checked) return;

    if (Array.isArray(state.deleteModalBatchPhones) && state.deleteModalBatchPhones.length > 0) {
      await executeBatchDeletePhones(state.deleteModalBatchPhones.slice(), strategy);
      return;
    }

    const phone = modal.getAttribute('data-target-phone');
    if (!phone) return;
    const prevSnapshot = state.records.map(cloneRecord);
    const reparentedPhones = [];
    if (strategy === 'reparent') {
      const seenRepPhones = new Set();
      for (const r of state.records) {
        if (!r.phone || seenRepPhones.has(r.phone)) continue;
        seenRepPhones.add(r.phone);
        if (r.phone !== phone && r.parent === phone) {
          reparentedPhones.push(r.phone);
        }
      }
    }

    if (state.mode === 'apps_script' && getGasRun()) {
      const btnOk = document.getElementById('btn-confirm-delete');
      state.isSaving = true;
      state.mutationEpoch++;
      if (btnOk) btnOk.disabled = true;
      try {
        const res = await callGas('deleteMember', phone, strategy);
        if (!res || !res.ok) {
          showToast('删除失败：' + (res && res.message ? res.message : '未知错误'), true);
          return;
        }
        const deletedSet = new Set(Array.isArray(res.deletedPhones) && res.deletedPhones.length ? res.deletedPhones : [phone]);
        const editingSurvivingMember = state.isDrawerOpen && (
          state.drawerMode === 'add' ||
          (state.drawerMode === 'edit' && !!state.drawerPhone && !deletedSet.has(state.drawerPhone))
        );
        if (state.focusRootPhone && deletedSet.has(state.focusRootPhone)) exitFocusSubtree(false);
        if (state.selectedPhone && deletedSet.has(state.selectedPhone)) {
          state.selectedPhone = null;
        }
        if (state.isDrawerOpen && state.drawerMode === 'edit' && state.drawerPhone && deletedSet.has(state.drawerPhone)) {
          closeEditDrawer();
        }
        for (const dp of deletedSet) {
          state.expandedSet.delete(dp);
          state.highlightedLineage.delete(dp);
          state.multiSelectedPhones.delete(dp);
        }
        const modalTarget = modal.getAttribute('data-target-phone');
        if (modalTarget && deletedSet.has(modalTarget)) {
          closeDeleteModal();
        }
        applyServerRecords(res.records, res.version);
        pushUndoEntry((strategy === 'cascade' ? '级联删除分支 ' : '删除节点 ') + phone + '（' + deletedSet.size + '人）', prevSnapshot, state.records, phone, null);
        const firstSurvivingReparented = reparentedPhones.find((p) => state.metrics && state.metrics.byPhone[p]);
        if (state.activeView === 'tree' && firstSurvivingReparented && !editingSurvivingMember) {
          locateMember(firstSurvivingReparented, false);
        }
        showToast('已删除 ' + deletedSet.size + ' 名成员（点「↩️ 撤销」可恢复）');
      } catch (err) {
        showToast('删除异常：' + (err.message || err), true);
      } finally {
        state.isSaving = false;
        state.mutationEpoch++;
        if (btnOk) syncDeleteModalControls();
      }
      return;
    }

    // Artifact / Desktop EXE safe delete
    const target = state.records.find((r) => r.phone === phone);
    if (!target) return;
    const origParent = target.parent || '';
    if (state.mode === 'desktop_exe' && state.collab.active) {
      const btnOk = document.getElementById('btn-confirm-delete');
      state.isSaving = true;
      if (btnOk) btnOk.disabled = true;
      try {
        const res = await collabDispatchMutation('deleteMember', { phone, childStrategy: strategy });
        if (!res || !res.ok) {
          showToast('实时同步删除失败：' + (res && res.message ? res.message : '未知错误'), true);
          return;
        }
        if (res.version) state.collab.version = Number(res.version) || state.collab.version;
      } catch (err) {
        showToast('实时同步删除异常：' + (err && err.message ? err.message : err), true);
        return;
      } finally {
        state.isSaving = false;
        if (btnOk) syncDeleteModalControls();
      }
    }

    let deletedSet = new Set([phone]);
    let reparentedCount = 0;

    if (strategy === 'cascade') {
      const childMap = new Map();
      const seenCasPhones = new Set();
      for (const r of state.records) {
        if (!r.phone || seenCasPhones.has(r.phone)) continue;
        seenCasPhones.add(r.phone);
        if (!childMap.has(r.parent)) childMap.set(r.parent, []);
        childMap.get(r.parent).push(r.phone);
      }
      const q = [phone];
      for (let qi = 0; qi < q.length; qi++) {
        const cur = q[qi];
        for (const ch of (childMap.get(cur) || [])) {
          if (!deletedSet.has(ch)) {
            deletedSet.add(ch);
            q.push(ch);
          }
        }
      }
      state.records = state.records.filter((r) => !deletedSet.has(r.phone));
    } else {
      const newParent = target.parent === phone ? '' : (target.parent || '');
      const remaining = state.records.filter((r) => r.phone !== phone);
      const remParentMap = new Map();
      for (const r of remaining) {
        if (r.phone && !remParentMap.has(r.phone)) {
          remParentMap.set(r.phone, r.parent === phone ? '' : (r.parent || ''));
        }
      }
      const seenCanonReparent = new Set();
      for (const r of remaining) {
        const isFirstForPhone = !!(r.phone && !seenCanonReparent.has(r.phone));
        if (r.phone) seenCanonReparent.add(r.phone);
        if (r.parent === phone) {
          const nextParent = (newParent === r.phone || wouldCreateCycle(remParentMap, r.phone, newParent))
            ? ''
            : newParent;
          r.parent = nextParent;
          if (isFirstForPhone) {
            remParentMap.set(r.phone, nextParent);
            reparentedCount++;
          }
        }
      }
      state.records = remaining;
    }

    pushUndoEntry(
      strategy === 'cascade' ? ('级联删除分支 ' + phone + '（' + deletedSet.size + '人）') : ('删除节点 ' + phone),
      prevSnapshot,
      state.records,
      phone,
      origParent
    );

    const editingSurvivingMember = state.isDrawerOpen && (
      state.drawerMode === 'add' ||
      (state.drawerMode === 'edit' && !!state.drawerPhone && !deletedSet.has(state.drawerPhone))
    );
    if (state.focusRootPhone && deletedSet.has(state.focusRootPhone)) exitFocusSubtree(false);
    if (state.selectedPhone && deletedSet.has(state.selectedPhone)) state.selectedPhone = null;
    if (state.selectedKey && !state.selectedIsRoot && deletedSet.has(state.selectedKey)) state.selectedKey = null;
    if (state.isDrawerOpen && state.drawerMode === 'edit' && state.drawerPhone && deletedSet.has(state.drawerPhone)) {
      closeEditDrawer();
    }
    for (const dp of deletedSet) {
      state.expandedSet.delete(dp);
      state.highlightedLineage.delete(dp);
      state.multiSelectedPhones.delete(dp);
    }

    closeDeleteModal();
    saveArtifactLocalStorage();
    recomputeAndRenderAll();
    const firstSurvivingReparented = reparentedPhones.find((p) => state.metrics && state.metrics.byPhone[p]);
    if (state.activeView === 'tree' && firstSurvivingReparented && !editingSurvivingMember) {
      locateMember(firstSurvivingReparented, false);
    }
    focusCanvasViewport();
    showToast(strategy === 'cascade'
      ? ('🗑️ 已级联删除 ' + deletedSet.size + ' 名成员（按 Ctrl+Z 或点「↩️ 撤销」可完整恢复整支）')
      : ('🗑️ 已删除 ' + phone + '，' + reparentedCount + ' 名直推下级已自动上移（点「↩️ 撤销」可恢复）'));
  }

  /* M7: Subtree Focus with Clickable Drill-Down Breadcrumbs */
  function syncFocusBanner() {
    const fb = document.getElementById('focus-banner');
    const ft = document.getElementById('focus-banner-text');
    if (!fb || !ft) return;
    if (state.focusRootPhone && state.metrics && state.metrics.byPhone[state.focusRootPhone]) {
      const m = state.metrics.byPhone[state.focusRootPhone];
      const anc = getAncestorPhones(state.focusRootPhone);
      const crumbs = [
        '<button type="button" class="crumb-btn" data-crumb-action="exit">🏠 全表</button>',
        '<span class="text-muted">›</span>',
        '<button type="button" class="crumb-btn" data-crumb-root="' + escHtml(m.topAgency) + '">🏢 ' + escHtml(m.topAgency) + '</button>'
      ];
      for (const ap of anc) {
        const am = state.metrics.byPhone[ap];
        const aLbl = am && am.name ? (am.name + '·' + ap.slice(-4)) : ap;
        crumbs.push('<span class="text-muted">›</span>');
        crumbs.push('<button type="button" class="crumb-btn" data-crumb-focus="' + escHtml(ap) + '">🏅 ' + escHtml(aLbl) + '</button>');
      }
      crumbs.push('<span class="text-muted">›</span>');
      crumbs.push('<span class="font-bold text-prim">🎯 ' + escHtml(m.name ? (m.name + ' · ' + m.phone) : m.phone) + ' (L' + m.depth + ' · 团队 ' + m.teamSize + '人 · 现金流 ' + fmtSignedMoney(m._teamCashflowBig) + ')</span>');
      ft.innerHTML = '<div class="flex flex-wrap items-center gap-1">' + crumbs.join('') + '</div>';
      fb.classList.remove('hidden');
    } else {
      fb.classList.add('hidden');
    }
  }

  function toggleFocusSubtree(phone) {
    if (state.focusRootPhone === phone) {
      exitFocusSubtree(true);
      return;
    }
    state.focusRootPhone = phone;
    state.expandedSet.add(phone);
    if (state.metrics && state.metrics.byPhone[phone]) {
      const fm = state.metrics.byPhone[phone];
      const maxD = getEffectiveMaxDepth();
      if (state.currentLevel <= fm.depth) {
        state.currentLevel = Math.min(maxD, fm.depth + (fm.directCount > 0 ? 1 : 0));
        syncExpandLevelControls();
      }
    }
    syncFocusBanner();
    const focusBtn = document.getElementById('btn-focus-subtree');
    if (focusBtn) {
      const isDrawerFocused = state.isDrawerOpen && state.drawerMode === 'edit' && state.drawerPhone === phone;
      focusBtn.setAttribute('aria-pressed', isDrawerFocused ? 'true' : 'false');
      focusBtn.textContent = isDrawerFocused ? '✕ 退出聚焦' : '🎯 聚焦团队';
    }
    if (state.activeView !== 'tree') switchView('tree');
    renderTreeSvg(true);
    fitTreeView();
  }

  function exitFocusSubtree(reRender) {
    const prevFocus = state.focusRootPhone;
    state.focusRootPhone = null;
    syncFocusBanner();
    const focusBtn = document.getElementById('btn-focus-subtree');
    if (focusBtn) {
      focusBtn.setAttribute('aria-pressed', 'false');
      focusBtn.textContent = '🎯 聚焦团队';
    }
    if (reRender) {
      if (prevFocus && state.metrics && state.metrics.byPhone[prevFocus]) {
        locateMember(prevFocus, false);
      } else {
        renderTreeSvg(true);
        resetViewportToOrigin();
      }
    }
  }

  /* =========================================================================
   * 11. Incremental Merge Modal (with M12 Auto IP Geo + Anti-VPN 📌 Guard),
   *     Batch Profile Modal & CSV Export
   * ========================================================================= */
  function openMergeModal() {
    if (!guardWritable('导入后台表格')) return;
    state.mergeParseSeq++;
    state.mergeParsed = null;
    const modal = document.getElementById('merge-modal');
    modal.classList.remove('hidden');
    document.getElementById('merge-file-input').value = '';
    document.getElementById('merge-paste-textarea').value = '';
    document.getElementById('merge-preserve-parent').checked = false;
    const geoBox = document.getElementById('merge-auto-geo');
    if (geoBox) geoBox.checked = true;
    const refreshGeoBox = document.getElementById('merge-refresh-auto-geo');
    if (refreshGeoBox) refreshGeoBox.checked = false;
    const skipBtn = document.getElementById('btn-merge-skip-geo');
    if (skipBtn) skipBtn.classList.add('hidden');
    const sum = document.getElementById('merge-preview-summary');
    sum.textContent = '请选择 .xlsx / .csv / .tsv 文件查看增量合并与新增分支预览。';
    setMergeSummaryAttrs(sum, { added: 0, updated: 0, preservedProfiles: 0, parentUpdated: 0, skippedCycles: 0, errors: 0 });
    document.getElementById('btn-confirm-merge').disabled = true;
  }

  function openMergeModalWithFile(file, noticeToast) {
    if (!guardWritable('导入后台表格')) return;
    openMergeModal();
    if (noticeToast) showToast(noticeToast);
    if (file) handleMergeFileChange(file);
  }

  function openMergeModalWithParsed(parsed, sourceLabel, noticeToast) {
    if (!guardWritable('导入后台表格')) return;
    openMergeModal();
    const seq = ++state.mergeParseSeq;
    state.mergeParsed = Object.assign({ sourceLabel: sourceLabel || '导入表格', geoMap: {}, geoResolvedIps: new Set(), geoLoading: false, geoSkipped: false }, parsed);
    if (noticeToast) showToast(noticeToast);
    refreshMergePreview();
    resolveMergeIpsIfEnabled(seq);
  }

  function closeMergeModal() {
    state.mergeParseSeq++;
    const skipBtn = document.getElementById('btn-merge-skip-geo');
    if (skipBtn) skipBtn.classList.add('hidden');
    document.getElementById('merge-modal').classList.add('hidden');
  }

  function closeNewBranchNavBar() {
    state.newBranchNav = { items: [], index: -1 };
    const bar = document.getElementById('new-branch-nav-bar');
    if (bar) bar.classList.add('hidden');
  }

  function renderNewBranchNavBar() {
    const bar = document.getElementById('new-branch-nav-bar');
    const txt = document.getElementById('new-branch-nav-text');
    const nextBtn = document.getElementById('btn-new-branch-next');
    const items = (state.newBranchNav && Array.isArray(state.newBranchNav.items)) ? state.newBranchNav.items : [];
    if (!bar || !txt || items.length === 0) {
      if (bar) bar.classList.add('hidden');
      return;
    }
    const idx = state.newBranchNav.index;
    if (idx >= 0 && idx < items.length) {
      const cur = items[idx];
      const tag = cur.isNewRoot ? ' [✨ 新建顶层分支]' : (cur.isCascadedChild ? ' [🌱 级联子分支]' : '');
      const reg = cur.region ? (' · 📍' + cur.region) : '';
      txt.textContent = '🌱 已自动新增 ' + items.length + ' 个分支 · 当前定位 (' + (idx + 1) + '/' + items.length + ')：' +
        cur.phone + ' → 挂入 ' + cur.parent + '（L' + cur.depth + reg + '）' + tag;
    } else {
      txt.textContent = '🌱 本次导入已自动新增 ' + items.length + ' 个分支并全部展开（绿色高亮），点击右侧按钮可逐个定位查看';
    }
    if (nextBtn) {
      const disp = idx >= 0 ? (((idx + 1) % items.length) + 1) : 1;
      nextBtn.textContent = '🎯 定位下一位 (' + disp + '/' + items.length + ')';
    }
    bar.classList.remove('hidden');
  }

  function showNewBranchNavBar(addedBranches) {
    const items = Array.isArray(addedBranches) ? addedBranches.slice() : [];
    if (items.length === 0) {
      closeNewBranchNavBar();
      return;
    }
    state.newBranchNav = { items, index: -1 };
    renderNewBranchNavBar();
  }

  function stepNewBranchNav(delta) {
    const items = (state.newBranchNav && Array.isArray(state.newBranchNav.items)) ? state.newBranchNav.items : [];
    if (items.length === 0) return;
    let nextIdx;
    if (state.newBranchNav.index < 0) {
      nextIdx = delta < 0 ? (items.length - 1) : 0;
    } else {
      nextIdx = (state.newBranchNav.index + delta + items.length) % items.length;
    }
    state.newBranchNav.index = nextIdx;
    const item = items[nextIdx];
    renderNewBranchNavBar();
    if (item && item.phone) {
      flashRemotePhones([item.phone]);
      locateMember(item.phone, false);
    }
  }

  function openDropActionModal(file, parsed) {
    state.pendingDropFile = { file, parsed };
    const modal = document.getElementById('drop-action-modal');
    const desc = document.getElementById('drop-action-desc');
    if (desc) {
      desc.textContent = '检测到您拖入了标准工作表「' + (file ? file.name : '') + '」（共 ' +
        ((parsed && parsed.rows) ? parsed.rows.length : 0) + ' 条），当前画布已有 ' + state.records.length +
        ' 位会员。推荐使用「增量合并」保留当前所有备注/地区/标签，或选择整表切换打开。';
    }
    if (modal) modal.classList.remove('hidden');
  }

  function closeDropActionModal() {
    state.pendingDropFile = null;
    const modal = document.getElementById('drop-action-modal');
    if (modal) modal.classList.add('hidden');
  }

  async function handleSmartDroppedFile(file) {
    if (!file) return;
    const fname = String(file.name || '').toLowerCase();
    // In Web Server Mode, ALL dropped spreadsheet files go safely into incremental merge!
    if (IS_WEB_SERVER) {
      if (fname.endsWith('.xlsx') || fname.endsWith('.xlsm') || fname.endsWith('.csv') || fname.endsWith('.tsv')) {
        openMergeModalWithFile(file, '🛡️ 已载入文件进入云端安全增量合并预览（100% 保护原姓名/地区/标签）');
      } else {
        showToast('云端模式仅支持拖入 .xlsx / .csv / .tsv 表格进行安全增量合并', true);
      }
      return;
    }
    if (state.mode !== 'desktop_exe') return;
    // Empty workspace in Desktop EXE: open directly as initial workspace
    if (state.records.length === 0) {
      return desktopOpenDroppedFile(file);
    }
    // Non-spreadsheet (.json): fall back to standard open
    if (fname.endsWith('.json')) {
      return desktopOpenDroppedFile(file);
    }
    try {
      const buf = await file.arrayBuffer();
      const parsed = await parseUploadBytes(new Uint8Array(buf), file.name);
      if (parsed.isBackendExport) {
        openMergeModalWithParsed(
          parsed,
          file.name,
          '🛡️ 已自动识别为后台导出表，已为您切换至安全增量合并（100% 保护原姓名/地区/标签）'
        );
      } else {
        openDropActionModal(file, parsed);
      }
    } catch (_err) {
      // Fallback to standard drop handler if unreadable by JS parser
      return desktopOpenDroppedFile(file);
    }
  }

  function setMergeSummaryAttrs(el, st) {
    el.setAttribute('data-added', String(st.added || 0));
    el.setAttribute('data-updated', String(st.updated || 0));
    el.setAttribute('data-preserved', String(st.preservedProfiles || 0));
    el.setAttribute('data-parent-updated', String(st.parentUpdated || 0));
    el.setAttribute('data-skipped-cycles', String(st.skippedCycles || 0));
    el.setAttribute('data-errors', String(st.errors || 0));
  }

  async function resolveMergeIpsIfEnabled(seq) {
    const geoBox = document.getElementById('merge-auto-geo');
    const refreshGeoBox = document.getElementById('merge-refresh-auto-geo');
    if (!state.mergeParsed || !geoBox || !geoBox.checked || state.mergeParsed.geoSkipped) return;
    if (state.mode !== 'desktop_exe') return;
    const refreshAutoGeo = !!(refreshGeoBox && refreshGeoBox.checked);

    // Build fast lookup of existing region status so we ONLY resolve IPs that actually need lookup!
    const existingByPhone = new Map();
    for (const r of state.records) {
      if (r && r.phone) existingByPhone.set(r.phone, getNodeRegionInfo(r.note || ''));
    }
    const alreadyResolved = state.mergeParsed.geoResolvedIps instanceof Set ? state.mergeParsed.geoResolvedIps : new Set();
    const ipsNeeded = [];
    const seen = new Set();
    for (const row of (state.mergeParsed.rows || [])) {
      const rawIp = String(row.lastLoginIp || '').trim();
      if (!rawIp) continue;
      const exInfo = existingByPhone.get(row.phone);
      let needsGeo = false;
      if (!exInfo) {
        needsGeo = true; // Brand-new member
      } else if (exInfo.locked) {
        needsGeo = false; // Human 📌 locked -> NEVER overwrite
      } else if (!exInfo.region) {
        needsGeo = true; // Blank region -> auto-fill
      } else if (refreshAutoGeo) {
        needsGeo = true; // User explicitly opted in to refresh unlocked 📍
      }
      if (!needsGeo) continue;
      if (!seen.has(rawIp) && !alreadyResolved.has(rawIp)) {
        seen.add(rawIp);
        ipsNeeded.push(rawIp);
      }
    }
    if (ipsNeeded.length === 0) return;

    state.mergeParsed.geoLoading = true;
    state.mergeParsed.geoPendingCount = ipsNeeded.length;
    refreshMergePreview();
    try {
      const res = await desktopApi('/api/geo/resolve-ips', { ips: ipsNeeded });
      if (seq !== state.mergeParseSeq || !state.mergeParsed || state.mergeParsed.geoSkipped) return;
      state.mergeParsed.geoLoading = false;
      const regionMap = res && (res.regions || res.results);
      if (res && res.ok && regionMap) {
        state.mergeParsed.geoMap = Object.assign({}, state.mergeParsed.geoMap || {}, regionMap);
        if (!(state.mergeParsed.geoResolvedIps instanceof Set)) state.mergeParsed.geoResolvedIps = new Set();
        for (const ip of ipsNeeded) state.mergeParsed.geoResolvedIps.add(ip);
        state.mergeParsed.geoResolvedCount = Object.values(state.mergeParsed.geoMap).filter(Boolean).length;
      }
      refreshMergePreview();
    } catch (_err) {
      if (seq !== state.mergeParseSeq || !state.mergeParsed) return;
      state.mergeParsed.geoLoading = false;
      state.mergeParsed.geoError = '部分 IP 归属地联网查询超时，可直接继续合并（不影响会员与资金导入）';
      refreshMergePreview();
    }
  }

  function refreshMergePreview() {
    const sum = document.getElementById('merge-preview-summary');
    const btn = document.getElementById('btn-confirm-merge');
    const skipBtn = document.getElementById('btn-merge-skip-geo');
    if (!state.mergeParsed) {
      btn.disabled = true;
      if (skipBtn) skipBtn.classList.add('hidden');
      return;
    }
    const preserve = document.getElementById('merge-preserve-parent').checked;
    const autoGeoEl = document.getElementById('merge-auto-geo');
    const refreshGeoEl = document.getElementById('merge-refresh-auto-geo');
    const autoGeo = !autoGeoEl || autoGeoEl.checked;
    const refreshAutoGeo = !!(refreshGeoEl && refreshGeoEl.checked);
    const sim = simulateMerge(state.records, state.mergeParsed.rows, {
      preserveManualParent: preserve,
      refreshAutoGeo,
      skippedInvalid: state.mergeParsed.skippedInvalid,
      geoMap: (autoGeo && !state.mergeParsed.geoSkipped) ? (state.mergeParsed.geoMap || null) : null
    });
    const st = sim.stats;
    setMergeSummaryAttrs(sum, {
      added: st.added,
      updated: st.updated,
      preservedProfiles: st.preservedProfiles,
      parentUpdated: st.parentUpdated,
      skippedCycles: st.skippedCycles,
      errors: st.skippedInvalid
    });

    const lines = [
      '<div><strong>预览差异汇总（' + escHtml(state.mergeParsed.sourceLabel) +
        (state.mergeParsed.sheetName ? (' · 表「' + escHtml(state.mergeParsed.sheetName) + '」') : '') +
        '，识别列：' + escHtml(state.mergeParsed.mappedColumns.join(', ')) + '）</strong></div>',
      '<div class="grid grid-cols-2 sm:grid-cols-3 gap-1.5 pt-1">' +
        '<div>🌱 新增会员/分支：<strong class="text-pos">' + st.added + '</strong></div>' +
        '<div>🔄 更新已有会员：<strong class="text-prim">' + st.updated + '</strong></div>' +
        '<div>🛡️ 100%保护原标注：<strong class="text-pos">' + st.preservedProfiles + '</strong></div>' +
        '<div>🔀 上级调线：<strong class="text-warn">' + st.parentUpdated + '</strong></div>' +
        '<div>🚫 拦截环路跳过：<strong class="text-warn">' + st.skippedCycles + '</strong></div>' +
        '<div>⚠️ 跳过无效行：<strong class="text-neg">' + st.skippedInvalid + '</strong></div>' +
      '</div>'
    ];
    if (state.mergeParsed.geoLoading) {
      lines.push('<div class="text-prim font-semibold pt-1">📍 正在极速解析 <strong>' + (state.mergeParsed.geoPendingCount || 0) + '</strong> 个新增/空白地区成员 IP（已保护全部老会员 📌/📍 地区）…</div>');
    } else if (autoGeo && ((st.geoTagged || 0) > 0 || (st.geoExistingProtected || 0) > 0 || (st.geoLockedProtected || 0) > 0)) {
      lines.push('<div class="text-pos font-semibold pt-1">📍 IP 地区推算：拟为新/空白成员标注 <strong>' + (st.geoTagged || 0) + '</strong> 人 · 🛡️ 已保护人工 📌 与已有 📍 地区共 <strong>' + (st.geoExistingProtected || st.geoLockedProtected || 0) + '</strong> 人（绝不覆写）</div>');
    }
    if (state.mergeParsed.geoError) {
      lines.push('<div class="text-warn">' + escHtml(state.mergeParsed.geoError) + '</div>');
    }
    if (sim.newRootNames && sim.newRootNames.length > 0) {
      lines.push('<div class="text-pos font-semibold pt-1">✨ 检测到新建顶层分支：' + sim.newRootNames.map((n) => '<span class="badge badge-pos">' + escHtml(n) + '</span>').join(' ') + '</div>');
    }
    if (sim.addedBranches && sim.addedBranches.length > 0) {
      const shown = sim.addedBranches.slice(0, 20);
      lines.push(
        '<div class="pt-1.5 border-t border-[var(--border,#e2e8f0)]">' +
          '<div class="font-semibold text-pos mb-1">🌱 自动识别新增分支明细（共 ' + sim.addedBranches.length + ' 人，合并后自动展开高亮）：</div>' +
          '<div class="space-y-0.5 text-[11px]" data-testid="merge-added-branches-list">' +
            shown.map((b) => {
              const badge = b.isNewRoot
                ? '<span class="badge badge-pos">✨ 新顶层分支</span>'
                : (b.isCascadedChild ? '<span class="badge badge-primary">🌱 级联子分支</span>' : '');
              const depTxt = b.deposit > 0 ? (' · 充 ' + fmtMoney(b.deposit)) : '';
              const regTxt = b.region ? (' · 📍' + escHtml(b.region)) : '';
              return '<div class="flex flex-wrap items-center gap-1">' +
                '<span class="font-mono font-semibold">' + escHtml(b.phone) + '</span>' +
                '<span class="text-muted">→ 挂入</span>' +
                '<span class="font-mono">' + escHtml(b.parent) + '</span>' +
                '<span class="text-muted">(' + escHtml(b.topAgency) + ' · L' + b.depth + depTxt + regTxt + ')</span> ' + badge +
              '</div>';
            }).join('') +
            (sim.addedBranches.length > 20 ? '<div class="text-muted">…其余 ' + (sim.addedBranches.length - 20) + ' 个新增分支已省略</div>' : '') +
          '</div>' +
        '</div>'
      );
    }
    if (sim.parentChanges && sim.parentChanges.length > 0) {
      const shownP = sim.parentChanges.slice(0, 10);
      lines.push(
        '<div class="pt-1.5 border-t border-[var(--border,#e2e8f0)]">' +
          '<div class="font-semibold text-warn mb-1">🔀 按新后台表自动调线明细（共 ' + sim.parentChanges.length + ' 人，可勾选上方「锁定现有上级」跳过）：</div>' +
          '<div class="space-y-0.5 text-[11px]" data-testid="merge-parent-changes-list">' +
            shownP.map((pc) => '<div><span class="font-mono font-semibold">' + escHtml(pc.phone) + '</span>：' + escHtml(pc.oldParent) + ' → <strong>' + escHtml(pc.newParent) + '</strong></div>').join('') +
            (sim.parentChanges.length > 10 ? '<div class="text-muted">…其余 ' + (sim.parentChanges.length - 10) + ' 条调线已省略</div>' : '') +
          '</div>' +
        '</div>'
      );
    }
    if (st.deduped > 0) {
      lines.push('<div class="text-warn">提示：导入文件内存在 ' + st.deduped + ' 条重复手机号，已按最后一行覆盖去重。</div>');
    }
    if (state.mergeParsed.warnings && state.mergeParsed.warnings.length > 0) {
      lines.push('<div class="text-neg space-y-0.5 pt-1">' +
        state.mergeParsed.warnings.slice(0, 6).map((w) => '<div>⚠ ' + escHtml(w) + '</div>').join('') +
        (state.mergeParsed.warnings.length > 6 ? '<div>…其余 ' + (state.mergeParsed.warnings.length - 6) + ' 条警告已省略</div>' : '') +
      '</div>');
    }
    sum.innerHTML = lines.join('');
    if (skipBtn) skipBtn.classList.toggle('hidden', !state.mergeParsed.geoLoading);
    btn.disabled = (st.added + st.updated) === 0 || !!state.mergeParsed.geoLoading;
  }

  async function handleMergeFileChange(file) {
    const seq = ++state.mergeParseSeq;
    const sum = document.getElementById('merge-preview-summary');
    const btn = document.getElementById('btn-confirm-merge');
    state.mergeParsed = null;
    btn.disabled = true;
    if (!file) return;

    sum.textContent = '解析中：正在本地解析文件 ' + file.name + ' …';
    try {
      const buf = await file.arrayBuffer();
      if (seq !== state.mergeParseSeq) return;
      const parsed = await parseUploadBytes(new Uint8Array(buf), file.name);
      if (seq !== state.mergeParseSeq) return;
      state.mergeParsed = Object.assign({ sourceLabel: file.name, geoMap: {}, geoResolvedIps: new Set(), geoLoading: false, geoSkipped: false }, parsed);
      refreshMergePreview();
      resolveMergeIpsIfEnabled(seq);
    } catch (err) {
      if (seq !== state.mergeParseSeq) return;
      setMergeSummaryAttrs(sum, { added: 0, updated: 0, preservedProfiles: 0, parentUpdated: 0, skippedCycles: 0, errors: 1 });
      sum.innerHTML = '<div class="text-neg font-semibold">❌ 解析失败：' + escHtml(err && err.message ? err.message : String(err)) + '</div>';
      btn.disabled = true;
    }
  }

  function handleMergePasteParse() {
    const seq = ++state.mergeParseSeq;
    const text = document.getElementById('merge-paste-textarea').value;
    const sum = document.getElementById('merge-preview-summary');
    const btn = document.getElementById('btn-confirm-merge');
    state.mergeParsed = null;
    btn.disabled = true;
    try {
      const grid = parseCsvTextToGrid(text);
      const parsed = gridToSparseRows(grid, false, { sheetName: '', sheetCount: 1, isCsv: true });
      state.mergeParsed = Object.assign({ sourceLabel: '粘贴文本', geoMap: {}, geoResolvedIps: new Set(), geoLoading: false, geoSkipped: false }, parsed);
      refreshMergePreview();
      resolveMergeIpsIfEnabled(seq);
    } catch (err) {
      setMergeSummaryAttrs(sum, { added: 0, updated: 0, preservedProfiles: 0, parentUpdated: 0, skippedCycles: 0, errors: 1 });
      sum.innerHTML = '<div class="text-neg font-semibold">❌ 解析失败：' + escHtml(err && err.message ? err.message : String(err)) + '</div>';
    }
  }

  async function confirmMerge() {
    if (state.isSaving) return;
    if (!state.mergeParsed || !state.mergeParsed.rows.length) return;
    const preserve = document.getElementById('merge-preserve-parent').checked;
    const autoGeoEl = document.getElementById('merge-auto-geo');
    const refreshGeoEl = document.getElementById('merge-refresh-auto-geo');
    const autoGeo = !autoGeoEl || autoGeoEl.checked;
    const refreshAutoGeo = !!(refreshGeoEl && refreshGeoEl.checked);

    if (state.mode === 'apps_script' && getGasRun()) {
      const btn = document.getElementById('btn-confirm-merge');
      const mergeSeq = state.mergeParseSeq;
      const rowsToMerge = state.mergeParsed.rows;
      state.isSaving = true;
      state.mutationEpoch++;
      if (btn) btn.disabled = true;
      try {
        const res = await callGas('mergeBackendExport', rowsToMerge, { preserveManualParent: preserve });
        if (!res || !res.ok) {
          showToast('增量合并失败：' + (res && res.message ? res.message : '未知错误'), true);
          return;
        }
        applyServerRecords(res.records, res.version);
        if (state.mergeParseSeq === mergeSeq) {
          closeMergeModal();
        } else if (state.mergeParsed && !document.getElementById('merge-modal').classList.contains('hidden')) {
          refreshMergePreview();
        }
        const st = res.stats || {};
        showToast('增量合并完成：新增 ' + (st.added || 0) + '，更新 ' + (st.updated || 0) + '，保护资料 ' + (st.preservedProfiles || 0) + '，跳环 ' + (st.skippedCycles || 0));
      } catch (err) {
        showToast('增量合并异常：' + (err.message || err), true);
      } finally {
        state.isSaving = false;
        state.mutationEpoch++;
        if (btn && state.mergeParseSeq === mergeSeq) {
          btn.disabled = !(state.mergeParsed && state.mergeParsed.rows.length > 0);
        }
      }
      return;
    }

    const prevSnapshot = state.records.map(cloneRecord);
    const res = simulateMerge(state.records, state.mergeParsed.rows, {
      preserveManualParent: preserve,
      refreshAutoGeo,
      skippedInvalid: state.mergeParsed.skippedInvalid,
      geoMap: (autoGeo && !state.mergeParsed.geoSkipped) ? (state.mergeParsed.geoMap || null) : null
    });
    if (state.mode === 'desktop_exe' && state.collab.active) {
      const diff = diffAffectedRecords(prevSnapshot, res.records);
      if (diff.redoUpsert.length || diff.redoDelete.length) {
        const syncRes = await collabDispatchMutation('restorePatch', {
          upsertRecords: diff.redoUpsert,
          deletePhones: diff.redoDelete,
          opLabel: '后台新表增量合并（新增 ' + res.stats.added + ' / 更新 ' + res.stats.updated + '）'
        });
        if (!syncRes || !syncRes.ok) {
          showToast('实时同步合并失败：' + (syncRes && syncRes.message ? syncRes.message : '未知错误'), true);
          return;
        }
        if (syncRes.version) state.collab.version = Number(syncRes.version) || state.collab.version;
      }
    }
    state.records = res.records;
    pushUndoEntry('后台新表合并（新增' + res.stats.added + '/更新' + res.stats.updated + '）', prevSnapshot, state.records, null, null);
    saveArtifactLocalStorage();

    // Auto-expand all ancestors & top agencies of newly added branches and re-parented members so they are immediately visible!
    const byPh = new Map();
    for (const r of state.records) { if (r && r.phone) byPh.set(r.phone, r); }
    const expandTargets = [];
    for (const b of (res.addedBranches || [])) expandTargets.push(b.phone);
    for (const pc of (res.parentChanges || [])) expandTargets.push(pc.phone);
    for (const ph of expandTargets) {
      let cur = byPh.get(ph);
      const guard = new Set();
      while (cur && !guard.has(cur.phone)) {
        guard.add(cur.phone);
        if (cur.topAgency) state.expandedSet.add(cur.topAgency);
        if (cur.parent) state.expandedSet.add(cur.parent);
        cur = byPh.get(cur.parent);
      }
    }
    const addedPhones = (res.addedBranches || []).map((b) => b.phone);
    if (addedPhones.length > 0) flashRemotePhones(addedPhones);

    recomputeAndRenderAll();
    closeMergeModal();
    showNewBranchNavBar(res.addedBranches || []);
    const st = res.stats;
    showToast('✅ 增量合并完成：新增分支 ' + st.added + '，更新 ' + st.updated + '，保护原标注 ' + st.preservedProfiles +
      ((st.geoTagged || 0) > 0 ? ('，新推算 IP 地区 ' + st.geoTagged + ' 人') : '') +
      ((st.geoExistingProtected || 0) > 0 ? ('，已保护已有地区 ' + st.geoExistingProtected + ' 人') : '') +
      '，调线 ' + st.parentUpdated + '，跳环 ' + st.skippedCycles);
  }

  /* Batch Profile Modal */
  function openBatchProfileModal() {
    state.batchProfileSeq++;
    document.getElementById('batch-profile-modal').classList.remove('hidden');
    const resEl = document.getElementById('batch-profile-result');
    resEl.classList.add('hidden');
    resEl.innerHTML = '';
    const btn = document.getElementById('btn-confirm-batch-profile');
    if (btn) btn.disabled = false;
    document.getElementById('batch-profile-textarea').focus();
  }

  function closeBatchProfileModal() {
    state.batchProfileSeq++;
    document.getElementById('batch-profile-modal').classList.add('hidden');
  }

  function parseBatchProfileLines(text) {
    const grid = parseCsvTextToGrid(text);
    const out = [];
    for (let i = 0; i < grid.length; i++) {
      const cells = grid[i].map((c) => cleanText(c.val));
      if (!cells[0]) continue;
      if (i === 0 && mapHeaderToCanonical(cells[0]) === 'phone') continue;
      const pn = normalizePhoneValue(cells[0]);
      if (!pn.ok) continue;
      out.push({
        phone: pn.value,
        id: (cells[1] || '').replace(ILLEGAL_CTRL_RE, '').replace(/[\r\n]/g, ' ').trim(),
        name: cells[2] || '',
        note: cells[3] || ''
      });
    }
    return out;
  }

  async function confirmBatchProfile() {
    if (state.isSaving) return;
    const raw = document.getElementById('batch-profile-textarea').value;
    const rows = parseBatchProfileLines(raw);
    const resEl = document.getElementById('batch-profile-result');
    if (rows.length === 0) {
      resEl.classList.remove('hidden');
      resEl.innerHTML = '<span class="text-neg font-semibold">未解析到有效行，请按“手机号,ID,姓名,备注”格式输入。</span>';
      return;
    }

    if (state.mode === 'apps_script' && getGasRun()) {
      const btn = document.getElementById('btn-confirm-batch-profile');
      const batchSeq = state.batchProfileSeq;
      state.isSaving = true;
      state.mutationEpoch++;
      if (btn) btn.disabled = true;
      try {
        const res = await callGas('batchImportProfiles', rows);
        const sameModal = state.batchProfileSeq === batchSeq;
        if (!res || !res.ok) {
          const errMsg = '批量补录失败：' + (res && res.message ? res.message : '未知错误');
          if (sameModal) {
            resEl.classList.remove('hidden');
            resEl.innerHTML = '<span class="text-neg font-semibold">' + escHtml(errMsg) + '</span>';
          } else {
            showToast(errMsg, true);
          }
          return;
        }
        applyServerRecords(res.records, res.version);
        const st = res.stats || { matched: 0, updated: 0, notFoundPhones: [] };
        if (sameModal) {
          resEl.classList.remove('hidden');
          resEl.innerHTML = '<div>匹配 <strong>' + st.matched + '</strong> 人，实际更新 <strong>' + st.updated + '</strong> 人' +
            (st.notFoundPhones && st.notFoundPhones.length ? '；未找到手机号：<strong>' + escHtml(st.notFoundPhones.join(', ')) + '</strong>' : '；全部命中') + '</div>';
        }
        showToast('批量补录完成：更新 ' + st.updated + ' 条');
      } catch (err) {
        const sameModal = state.batchProfileSeq === batchSeq;
        const errMsg = '异常：' + (err.message || err);
        if (sameModal) {
          resEl.classList.remove('hidden');
          resEl.innerHTML = '<span class="text-neg font-semibold">' + escHtml(errMsg) + '</span>';
        } else {
          showToast('批量补录' + errMsg, true);
        }
      } finally {
        state.isSaving = false;
        state.mutationEpoch++;
        if (btn && state.batchProfileSeq === batchSeq) btn.disabled = false;
      }
      return;
    }

    const prevSnapshot = state.records.map(cloneRecord);
    const byPhone = new Map();
    for (const r of state.records) {
      if (!byPhone.has(r.phone)) byPhone.set(r.phone, r);
    }
    const matchedSet = new Set();
    const updatedSet = new Set();
    const notFoundSet = new Set();
    const notFoundPhones = [];
    for (const item of rows) {
      const rec = byPhone.get(item.phone);
      if (!rec) {
        if (!notFoundSet.has(item.phone)) {
          notFoundSet.add(item.phone);
          notFoundPhones.push(item.phone);
        }
        continue;
      }
      matchedSet.add(item.phone);
      let changed = false;
      if (item.id && item.id !== rec.id) { rec.id = item.id; changed = true; }
      if (item.name && item.name !== rec.name) { rec.name = item.name; changed = true; }
      if (item.note && item.note !== rec.note) { rec.note = item.note; changed = true; }
      if (changed) updatedSet.add(item.phone);
    }
    const matched = matchedSet.size;
    const updated = updatedSet.size;
    if (updated > 0 && state.mode === 'desktop_exe' && state.collab.active) {
      const diff = diffAffectedRecords(prevSnapshot, state.records);
      const syncRes = await collabDispatchMutation('restorePatch', {
        upsertRecords: diff.redoUpsert,
        deletePhones: [],
        opLabel: '批量补录资料（' + updated + '人）'
      });
      if (!syncRes || !syncRes.ok) {
        state.records = prevSnapshot;
        showToast('实时同步批量补录失败：' + (syncRes && syncRes.message ? syncRes.message : '未知错误'), true);
        return;
      }
      if (syncRes.version) state.collab.version = Number(syncRes.version) || state.collab.version;
    }
    if (updated > 0) {
      pushUndoEntry('批量补录资料（' + updated + '人）', prevSnapshot, state.records, null, null);
    }
    saveArtifactLocalStorage();
    recomputeAndRenderAll();
    resEl.classList.remove('hidden');
    resEl.innerHTML = '<div>匹配 <strong>' + matched + '</strong> 人，更新 <strong>' + updated + '</strong> 人' +
      (notFoundPhones.length ? '；未找到手机号：<strong>' + escHtml(notFoundPhones.join(', ')) + '</strong>' : '；全部命中') + '</div>';
    showToast('批量补录完成：更新 ' + updated + ' 条，未找到 ' + notFoundPhones.length + ' 条');
  }

  /* UTF-8 BOM RFC-4180 CSV Export (with CSV Formula-Injection Neutralization on Text Columns) */
  function csvCell(val) {
    const s = String(val == null ? '' : val);
    if (/[",\r\n]/.test(s)) return '"' + s.replace(/"/g, '""') + '"';
    return s;
  }

  function csvTextCell(val) {
    let s = String(val == null ? '' : val).replace(ILLEGAL_CTRL_RE, '');
    if (s && /^[\t\r\n ]*[=+\-@]/.test(s)) {
      s = "'" + s;
    }
    return csvCell(s);
  }

  function exportDiagnosticCsv() {
    const m = state.metrics;
    if (!m) return;
    const headers = [
      '手机号', '所属上级', 'ID', '姓名', '注册日期',
      '充值金额', '实际提现金额', '个人存取差', '会员余额', '固定底仓', '原始提现金额', '总资产',
      '备注', '首次充值时间', '最近登录时间',
      '所属顶层代理', '层级深度', '直推人数', '团队人数', '付费人数',
      '30天新增', '30天有效新增', '团队总存取差', '下级纯现金流', '团队余额', '团队底仓',
      '最近拉新日期', '停滞天数', '近30天活跃登录', '增长分层', '现金流分层', '停滞状态', '诊断标签', '完整上级链路'
    ];
    const uniqueList = getUniqueMetricsList(m);
    const lines = [headers.map(csvTextCell).join(',')];
    for (const x of uniqueList) {
      lines.push([
        csvTextCell(x.phone), csvTextCell(x.parent), csvTextCell(x.id), csvTextCell(x.name), csvTextCell(x.regTime),
        csvCell(fmtFixed2(x._selfDepositBig)), csvCell(fmtFixed2(x._selfActualWithdrawBig)), csvCell(fmtFixed2(x._selfCashflowBig)),
        csvCell(fmtFixed2(x._selfBalanceBig)), csvCell(fmtFixed2(x._selfBaseBig)), csvCell(fmtFixed2(x._selfRawWithdrawBig)), csvCell(fmtFixed2(x._selfTotalAssetsBig)),
        csvTextCell(x.note), csvTextCell(x.firstDepositTime), csvTextCell(x.lastLoginTime),
        csvTextCell(x.topAgency), csvCell(x.depth), csvCell(x.directCount), csvCell(x.teamSize), csvCell(x.paidCount),
        csvCell(x.new30d), csvCell(x.paidNew30d), csvCell(fmtFixed2(x._teamCashflowBig)), csvCell(fmtFixed2(x._subCashflowBig)),
        csvCell(fmtFixed2(x._teamBalanceBig)), csvCell(fmtFixed2(x._teamBaseBig)),
        csvTextCell(x.lastRecruitDate || '从未拉新'), csvCell(x.stagnantDays), csvCell(x.activeLogin30d),
        csvTextCell(x.growthTier), csvTextCell(x.cashflowTier), csvTextCell(x.stagnationStatus), csvTextCell(x.tagsText), csvTextCell(x.fullPath)
      ].join(','));
    }
    const blob = new Blob(['\uFEFF' + lines.join('\r\n')], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = '会员层级三透镜诊断导出_' + (m.refDate || 'export') + '.csv';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    showToast('已导出诊断 CSV（' + uniqueList.length + ' 条会员，UTF-8 BOM）');
  }

  /* =========================================================================
   * 12. Header KPIs, Controls Sync, Search, Pan/Zoom & 15s GAS Peer Polling
   * ========================================================================= */
  function renderHeaderKpis() {
    const m = state.metrics;
    if (!m) return;
    const s = m.summary;
    const kpiStrip = document.getElementById('header-kpi-strip');
    if (kpiStrip) {
      kpiStrip.innerHTML =
        '<span>总 <strong>' + s.totalMembers + '</strong>人</span>' +
        '<span>·</span>' +
        '<span>存取差 <strong class="' + (s._totalCashflowBig >= 0n ? 'text-pos' : 'text-neg') + '">' + fmtSignedMoney(s._totalCashflowBig) + '</strong></span>' +
        '<span>·</span>' +
        '<span>30天有效 <strong class="text-pos">+' + s.paidNew30d + '</strong>(总+' + s.new30d + ')</span>' +
        '<span>·</span>' +
        '<span>≥' + m.stagnantThreshold + '天 💀' + s.dormantCoreCount + '/🛋️' + s.lyingFlatCoreCount + '/🚫' + s.zeroFissionBleederCount + '</span>';
    }
    const mobLine = document.getElementById('mobile-kpi-line');
    if (mobLine) {
      mobLine.textContent = s.totalMembers + '人 · 存取差 ' + fmtSignedMoney(s._totalCashflowBig) + ' · 有效+' + s.paidNew30d + ' · 💀' + s.dormantCoreCount + '/🛋️' + s.lyingFlatCoreCount + '/🚫' + s.zeroFissionBleederCount;
    }
  }

  function refreshAgencyFilterSelect() {
    const sel = document.getElementById('agency-filter');
    const m = state.metrics;
    if (!sel || !m) return;
    const prev = state.agencyFilter;
    let html = '<option value="ALL">全部代理线 (' + m.summary.totalMembers + '人)</option>';
    if (m.standardRoots.length > 0) {
      html += '<optgroup label="标准代理线">';
      for (const r of m.standardRoots) {
        html += '<option value="' + escHtml(r.rootName) + '">' + escHtml(r.rootName) + ' (' + r.teamSize + '人)</option>';
      }
      html += '</optgroup>';
    }
    if (m.anomalyRoots.length > 0) {
      html += '<optgroup label="待归属异常根">';
      for (const r of m.anomalyRoots) {
        html += '<option value="' + escHtml(r.rootName) + '">⚠ ' + escHtml(r.rootName) + ' (' + r.teamSize + '人)</option>';
      }
      html += '</optgroup>';
    }
    sel.innerHTML = html;
    if (prev !== 'ALL' && m.byRoot[prev]) sel.value = prev;
    else { state.agencyFilter = 'ALL'; sel.value = 'ALL'; }
  }

  function getEffectiveMaxDepth() {
    if (state.metrics && state.metrics.summary && Number.isFinite(state.metrics.summary.maxDepth)) {
      return Math.max(0, state.metrics.summary.maxDepth);
    }
    return 12;
  }

  function syncExpandLevelControls() {
    const maxD = getEffectiveMaxDepth();
    if (state.currentLevel > maxD) state.currentLevel = maxD;
    const btn = document.getElementById('btn-expand-level');
    if (btn) {
      btn.setAttribute('data-current-level', String(state.currentLevel));
      btn.textContent = state.currentLevel < maxD
        ? ('展开+1层 (L' + state.currentLevel + '→L' + (state.currentLevel + 1) + ')')
        : ('已展全层 (L' + state.currentLevel + ')');
    }
    const sel = document.getElementById('expand-level-select');
    if (sel) {
      let opts = '<option value="0">仅L0顶层</option>';
      for (let d = 1; d <= maxD; d++) opts += '<option value="' + d + '">展开至 L' + d + '</option>';
      sel.innerHTML = opts;
      sel.value = String(Math.min(state.currentLevel, maxD));
    }
  }

  function expandToDepth(targetLevel) {
    const m = state.metrics;
    if (!m) return;
    const maxD = getEffectiveMaxDepth();
    let lvl = Math.max(0, Math.min(maxD, Number(targetLevel) || 0));

    if (state.focusRootPhone && m.byPhone[state.focusRootPhone]) {
      const focusNode = m.byPhone[state.focusRootPhone];
      const focusDepth = focusNode.depth;
      const focusMaxDepth = Math.min(maxD, focusDepth + focusNode.subDepth);
      if (lvl > 0 && lvl <= focusDepth) {
        lvl = Math.min(focusMaxDepth, Math.max(focusDepth + 1, lvl));
      }
      state.currentLevel = lvl;
      state.expandedSet = new Set();
      if (lvl > 0) {
        const queue = [state.focusRootPhone];
        const seen = new Set([state.focusRootPhone]);
        while (queue.length > 0) {
          const cur = queue.shift();
          const xm = m.byPhone[cur];
          if (!xm) continue;
          if (xm.directCount > 0 && (cur === state.focusRootPhone || xm.depth < lvl)) {
            state.expandedSet.add(cur);
            for (const cp of (m.childrenByPhone[cur] || [])) {
              if (!seen.has(cp)) {
                seen.add(cp);
                queue.push(cp);
              }
            }
          }
        }
      }
      syncExpandLevelControls();
      renderTreeSvg(true);
      return;
    }

    state.currentLevel = lvl;
    state.expandedSet = new Set();

    if (lvl > 0) {
      const targetRoots = state.agencyFilter !== 'ALL' && m.byRoot[state.agencyFilter]
        ? [m.byRoot[state.agencyFilter]]
        : m.roots;
      for (const r of targetRoots) {
        if (r.directCount > 0) state.expandedSet.add(r.rootName);
      }
      for (const xm of getUniqueMetricsList(m)) {
        if (state.agencyFilter !== 'ALL' && xm.topAgency !== state.agencyFilter) continue;
        if (xm.depth < lvl && xm.directCount > 0) state.expandedSet.add(xm.phone);
      }
    }
    syncExpandLevelControls();
    renderTreeSvg(true);
  }

  function switchView(viewName) {
    if (viewName !== 'tree') {
      if (state.inlineEdit) closeInlineCardEditor(true);
      closeCanvasContextMenu();
    }
    state.activeView = viewName;
    for (const v of ['tree', 'radar', 'region-radar', 'outline']) {
      const tab = document.getElementById('tab-' + v);
      const sec = document.getElementById('view-' + v);
      const active = v === viewName;
      if (tab) {
        tab.setAttribute('aria-selected', String(active));
        tab.setAttribute('data-active', String(active));
      }
      if (sec) sec.classList.toggle('hidden', !active);
    }
    renderActiveView();
  }

  function switchLens(lensName) {
    state.activeLens = lensName;
    for (const l of ['full', 'growth', 'cashflow', 'stagnation']) {
      const btn = document.getElementById('lens-' + l);
      const active = l === lensName;
      if (btn) {
        btn.setAttribute('aria-pressed', String(active));
        btn.setAttribute('data-active', String(active));
      }
    }
    if (state.activeView === 'tree') renderTreeSvg(true);
  }

  function switchStagnantThreshold(days) {
    state.stagnantThreshold = Number(days) || 60;
    for (const d of [14, 30, 60, 90]) {
      const btn = document.getElementById('stagnant-' + d);
      const active = d === state.stagnantThreshold;
      if (btn) {
        btn.setAttribute('aria-pressed', String(active));
        btn.setAttribute('data-active', String(active));
      }
    }
    recomputeAndRenderAll();
  }

  function toggleCardDensity() {
    const order = ['mindmap', 'full', 'compact'];
    const idx = order.indexOf(state.cardDensity);
    state.cardDensity = order[(idx + 1) % order.length];
    const btn = document.getElementById('density-toggle');
    if (btn) {
      btn.setAttribute('data-density', state.cardDensity);
      btn.setAttribute('aria-pressed', state.cardDensity !== 'mindmap' ? 'true' : 'false');
      btn.textContent = state.cardDensity === 'mindmap'
        ? '🌿 导图模式'
        : (state.cardDensity === 'full' ? '🗂️ 大卡片' : '🗜️ 精简卡');
    }
    renderTreeSvg(true);
  }

  function renderActiveView() {
    if (state.activeView === 'tree') renderTreeSvg(true);
    else if (state.activeView === 'radar') renderRadarView();
    else if (state.activeView === 'region-radar') renderRegionRadarView();
    else if (state.activeView === 'outline') renderOutlineView();
  }

  function recomputeAndRenderAll() {
    state.metrics = computeThreeLens(state.records, state.stagnantThreshold);
    if (state.outlineInlineEditPhone && !state.metrics.byPhone[state.outlineInlineEditPhone]) {
      state.outlineInlineEditPhone = null;
      state.outlineInlineSeq++;
    }
    if (state.focusRootPhone && !state.metrics.byPhone[state.focusRootPhone]) {
      exitFocusSubtree(false);
    } else if (state.focusRootPhone) {
      syncFocusBanner();
    }
    if (state.isDrawerOpen && state.drawerMode === 'edit' && !state.isDrawerDirty && state.drawerPhone && !state.metrics.byPhone[state.drawerPhone]) {
      closeEditDrawer();
    }
    if (state.selectedPhone && !state.metrics.byPhone[state.selectedPhone]) {
      state.selectedPhone = null;
    }
    if (state.selectedKey && !state.selectedIsRoot && !state.metrics.byPhone[state.selectedKey]) {
      state.selectedKey = null;
    }
    if (state.multiSelectedPhones && state.multiSelectedPhones.size > 0) {
      for (const p of Array.from(state.multiSelectedPhones)) {
        if (!state.metrics.byPhone[p]) state.multiSelectedPhones.delete(p);
      }
      updateMultiSelectBar();
    }
    if (Array.isArray(state.cutBranchPhones) && state.cutBranchPhones.length > 0) {
      state.cutBranchPhones = state.cutBranchPhones.filter((p) => !!state.metrics.byPhone[p]);
      updateCutClipboardBar();
    }
    renderHeaderKpis();
    refreshAgencyFilterSelect();
    refreshTagFilterSelect();
    refreshParentDatalist();
    syncExpandLevelControls();
    renderActiveView();
    if (state.isDrawerOpen && state.drawerMode === 'edit' && state.drawerPhone && state.metrics.byPhone[state.drawerPhone] && !state.isDrawerDirty) {
      openEditDrawer(state.drawerPhone, { preserveSelection: true });
    }
  }

  /* Search (Synchronous) */
  function runSearch(query) {
    const box = document.getElementById('search-results');
    const m = state.metrics;
    const q = String(query || '').trim().toLowerCase();
    if (!box || !m || !q) {
      if (box) { box.classList.add('hidden'); box.innerHTML = ''; }
      return;
    }

    const matches = [];
    for (const xm of getUniqueMetricsList(m)) {
      const hitPhone = xm.phone.toLowerCase().includes(q);
      const hitExact = xm.phone.toLowerCase() === q;
      const hitOther =
        (xm.id && xm.id.toLowerCase().includes(q)) ||
        (xm.name && xm.name.toLowerCase().includes(q)) ||
        (xm.note && xm.note.toLowerCase().includes(q)) ||
        (xm.parent && xm.parent.toLowerCase().includes(q)) ||
        (xm.topAgency && xm.topAgency.toLowerCase().includes(q));
      if (hitPhone || hitOther) {
        matches.push({ score: hitExact ? 0 : hitPhone ? 1 : 2, item: xm });
      }
    }
    matches.sort((a, b) => (a.score - b.score) || (b.item.teamSize - a.item.teamSize) || (a.item.phone < b.item.phone ? -1 : 1));

    box.classList.remove('hidden');
    if (matches.length === 0) {
      box.innerHTML = '<div class="p-3 text-xs text-muted text-center">未找到匹配会员</div>';
      return;
    }
    box.innerHTML = matches.slice(0, 30).map(({ item }) =>
      '<button type="button" role="option" class="search-row-btn tabular-nums" data-search-phone="' + escHtml(item.phone) + '">' +
        '<div class="flex items-center justify-between gap-2">' +
          '<span class="font-bold">' + escHtml(item.phone) + ' <span class="badge badge-neutral">L' + item.depth + '</span> ' +
            (item.name ? escHtml(item.name) : '') + (item.id ? ' (' + escHtml(item.id) + ')' : '') +
          '</span>' +
          '<span class="font-semibold shrink-0 ' + (item._teamCashflowBig >= 0n ? 'text-pos' : 'text-neg') + '">' + fmtSignedMoney(item._teamCashflowBig) + '</span>' +
        '</div>' +
        '<div class="text-xs text-muted truncate">' + escHtml(item.topAgency) + ' · 上级:' + escHtml(item.parent || UNASSIGNED_ROOT) +
          (item.note ? ' · 备注:' + escHtml(item.note) : '') + '</div>' +
      '</button>'
    ).join('');
  }

  /* 15-Second Peer Polling (Apps Script mode, F35) */
  function applyServerRecords(serverRecords, version) {
    state.records = normalizeIncomingRecords(serverRecords || []);
    if (version !== undefined && version !== null) state.version = Number(version);
    state.lastPollRowCount = null;
    state.lastPollLogRows = null;
    const banner = document.getElementById('peer-update-banner');
    if (banner) banner.classList.add('hidden');
    recomputeAndRenderAll();
  }

  async function pollPeerVersion() {
    if (state.mode !== 'apps_script' || !getGasRun() || state.isSaving) return null;
    const epoch = state.mutationEpoch;
    try {
      const res = await callGas('getVersion');
      if (!res || !res.ok) return res;
      if (state.isSaving || state.mutationEpoch !== epoch) return null;
      const remoteVer = Number(res.version);
      const remoteRows = Number(res.rowCount);
      const remoteLogs = Number(res.logRows);
      if (state.version !== null && Number.isFinite(remoteVer) && remoteVer < state.version) {
        return res;
      }
      const failedBootRecover =
        state.version === null &&
        Number.isFinite(remoteVer) &&
        ((Number.isFinite(remoteRows) && remoteRows > 0) || remoteVer >= 1);
      const changed =
        failedBootRecover ||
        (state.version !== null && Number.isFinite(remoteVer) && remoteVer > state.version) ||
        ((state.version === null || (Number.isFinite(remoteVer) && remoteVer >= state.version)) && (
          (state.lastPollRowCount !== null && Number.isFinite(remoteRows) && remoteRows !== state.lastPollRowCount) ||
          (state.lastPollLogRows !== null && Number.isFinite(remoteLogs) && remoteLogs > state.lastPollLogRows)
        ));

      if (state.lastPollRowCount === null && Number.isFinite(remoteRows)) state.lastPollRowCount = remoteRows;
      if (state.lastPollLogRows === null && Number.isFinite(remoteLogs)) state.lastPollLogRows = remoteLogs;

      if (changed) {
        const banner = document.getElementById('peer-update-banner');
        const txt = document.getElementById('peer-update-text');
        if (banner && txt) {
          const pausedMsg = (state.isDrawerOpen || state.isDrawerDirty)
            ? '（当前编辑抽屉有未保存修改，已暂停自动刷新）'
            : '';
          txt.textContent = '🔔 检测到协作成员更新：' + (res.updatedBy || '协作成员') + ' 于 ' + (res.updatedAt || '刚刚') +
            ' 更新至 v' + remoteVer + '（共 ' + remoteRows + ' 条）' + pausedMsg;
          banner.classList.remove('hidden');
        }
      }
      return res;
    } catch (_err) {
      return null;
    }
  }

  async function syncFromServerPeer() {
    if (state.mode !== 'apps_script' || !getGasRun() || state.isSaving) return;
    const syncBtn = document.getElementById('btn-peer-sync');
    const syncDrawerSeq = state.drawerSessionSeq;
    state.isSaving = true;
    state.mutationEpoch++;
    if (syncBtn) syncBtn.disabled = true;
    try {
      const prevCount = state.records.length;
      const res = await callGas('getTreeState');
      if (!res || !res.ok) {
        showToast('同步失败：' + (res && res.message ? res.message : '未知错误'), true);
        return;
      }
      if (state.isDrawerOpen && state.isDrawerDirty && state.drawerSessionSeq === syncDrawerSeq) {
        setDrawerDirty(false);
      }
      state.currentUser = res.currentUser || '';
      state.spreadsheetUrl = res.spreadsheetUrl || '';
      applyServerRecords(res.records, res.version);
      if (state.lastLayout === null || (prevCount === 0 && state.records.length > 0)) {
        initDefaultExpansion();
        recomputeAndRenderAll();
        resetViewportToOrigin();
      }
      const banner = document.getElementById('peer-update-banner');
      if (banner) banner.classList.add('hidden');
      const linkEl = document.getElementById('link-spreadsheet');
      if (linkEl && state.spreadsheetUrl && /^https?:\/\//i.test(state.spreadsheetUrl)) {
        linkEl.href = state.spreadsheetUrl;
        linkEl.classList.remove('hidden');
      }
      showToast('已同步最新协作数据（v' + state.version + '，' + state.records.length + ' 条）');
    } catch (err) {
      showToast('同步异常：' + (err.message || err), true);
    } finally {
      state.isSaving = false;
      state.mutationEpoch++;
      if (syncBtn) syncBtn.disabled = false;
    }
  }

  /* Standalone Theme Toggle (Apps Script & Desktop EXE Modes) */
  function initAppsScriptTheme() {
    if (state.mode !== 'apps_script' && state.mode !== 'desktop_exe') return;
    let saved = '';
    try { saved = window.localStorage.getItem(THEME_STORAGE_KEY) || ''; } catch (_e) {}
    if (saved === 'dark' || saved === 'light') {
      document.documentElement.setAttribute('data-theme', saved);
    } else if (state.mode === 'desktop_exe') {
      document.documentElement.setAttribute('data-theme', 'light');
    }
    updateThemeToggleLabel();
  }

  function getEffectiveAppsScriptTheme() {
    const attr = document.documentElement.getAttribute('data-theme');
    if (attr === 'dark' || attr === 'light') return attr;
    return window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  }

  function updateThemeToggleLabel() {
    const btn = document.getElementById('btn-theme-toggle');
    if (!btn) return;
    const cur = getEffectiveAppsScriptTheme();
    btn.textContent = cur === 'dark' ? '☀️ 浅色' : '🌙 深色';
  }

  function toggleAppsScriptTheme() {
    const next = getEffectiveAppsScriptTheme() === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', next);
    try { window.localStorage.setItem(THEME_STORAGE_KEY, next); } catch (_e) {}
    updateThemeToggleLabel();
    window.dispatchEvent(new Event('themechange'));
  }

  /* =========================================================================
   * 12B. XMind Tab / Enter Quick-Add Workflow (Live Canvas Draft + Rollup)
   * ========================================================================= */
  function isTypingInForm(el) {
    if (!el) return false;
    const tag = (el.tagName || '').toUpperCase();
    return tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || !!el.isContentEditable;
  }

  function hasOpenModal() {
    const ids = [
      'delete-modal', 'merge-modal', 'batch-profile-modal', 'png-export-modal',
      'gh-settings-modal', 'gh-conflict-modal', 'collab-room-modal', 'gh-update-progress-modal',
      'web-backups-modal', 'web-invite-modal', 'drop-action-modal'
    ];
    for (const id of ids) {
      const el = document.getElementById(id);
      if (el && !el.classList.contains('hidden')) return true;
    }
    return false;
  }

  function generateAutoPlaceholderPhone() {
    const used = new Set(state.records.map((r) => r.phone));
    for (let i = 1; i <= 99999; i++) {
      const cand = '待补号_' + String(i).padStart(3, '0');
      if (!used.has(cand)) return cand;
    }
    return '待补号_' + Date.now();
  }

  function updateQuickRollupPreview() {
    const prevEl = document.getElementById('quick-rollup-preview');
    if (!prevEl || !state.draftNode) return;
    const depEl = document.getElementById('quick-deposit');
    const awdEl = document.getElementById('quick-actual-withdraw');
    const depC = BigInt(toCents(depEl && depEl.value !== '' ? depEl.value : 0));
    const awdC = BigInt(toCents(awdEl && awdEl.value !== '' ? awdEl.value : 0));
    const parentRaw = state.draftNode.parentKey === UNASSIGNED_ROOT ? '' : state.draftNode.parentKey;
    const msg = computeAncestorRollupPreviewText(parentRaw, true, null, depC, awdC);
    prevEl.textContent = msg || '填写充值/实提后，按 Enter 保存即可自动累加各级上级团队现金流';
  }

  function focusCanvasViewport() {
    const vp = document.getElementById('tree-viewport-box');
    if (vp && typeof vp.focus === 'function') {
      try { vp.focus({ preventScroll: true }); } catch (_e) { vp.focus(); }
    }
  }

  function openQuickBarForDraft(parentKey, parentIsRoot, mode) {
    const m = state.metrics;
    if (!m) return;
    if (parentIsRoot) {
      if (!m.byRoot[parentKey]) return;
      state.expandedSet.add(parentKey);
    } else {
      if (!m.byPhone[parentKey]) return;
      state.expandedSet.add(parentKey);
    }
    state.draftNode = { parentKey, parentIsRoot, mode: mode || 'child' };
    renderTreeSvg(true);

    // Ensure draft node is scrolled into view cleanly
    const draftLayoutNode = state.lastLayout && state.lastLayout.nodes.find((n) => n.isDraft);
    const svg = document.getElementById('tree-svg');
    if (draftLayoutNode && svg) {
      const rect = svg.getBoundingClientRect();
      const vw = rect.width || 1100;
      const vh = rect.height || 640;
      const k = state.viewport.scale;
      const sx = state.viewport.tx + draftLayoutNode.x * k;
      const sy = state.viewport.ty + draftLayoutNode.y * k;
      if (sx < 40 || sx + draftLayoutNode.w * k > vw - 40 || sy < 110 || sy + draftLayoutNode.h * k > vh - 40) {
        state.viewport.tx = Math.round(vw * 0.45 - draftLayoutNode.x * k);
        state.viewport.ty = Math.round(vh * 0.56 - draftLayoutNode.y * k);
        renderTreeSvg(false);
      }
    }

    const bar = document.getElementById('tab-quick-bar');
    const titleEl = document.getElementById('quick-bar-title');
    if (titleEl) {
      const actionTxt = mode === 'sibling' ? 'Enter 快捷新增同级卡片' : 'Tab 快捷新增下级卡片';
      titleEl.textContent = '✨ ' + actionTxt + ' → 上级：' + parentKey;
    }
    const clearIds = ['quick-phone', 'quick-name', 'quick-id', 'quick-deposit', 'quick-actual-withdraw', 'quick-balance', 'quick-base'];
    for (const id of clearIds) {
      const inp = document.getElementById(id);
      if (inp) inp.value = '';
    }
    if (bar) bar.classList.remove('hidden');
    updateQuickRollupPreview();
    const phoneInp = document.getElementById('quick-phone');
    if (phoneInp) {
      phoneInp.focus();
      phoneInp.select();
    }
  }

  function spawnTabDraftChild() {
    if (state.activeView !== 'tree' || !state.metrics) return false;
    let targetKey = state.selectedKey || state.selectedPhone;
    let targetIsRoot = state.selectedIsRoot;
    if (!targetKey && state.focusRootPhone && state.metrics.byPhone[state.focusRootPhone]) {
      targetKey = state.focusRootPhone;
      targetIsRoot = false;
    }
    if (!targetKey) {
      showToast('请先在树状图中单击选中任意代理或会员卡片，再按 Tab 新增下级');
      return false;
    }
    openQuickBarForDraft(targetKey, !!targetIsRoot, 'child');
    return true;
  }

  function spawnEnterDraftSibling() {
    if (state.activeView !== 'tree' || !state.metrics) return false;
    if (state.selectedIsRoot) return false;
    const phone = state.selectedKey || state.selectedPhone;
    if (!phone || !state.metrics.byPhone[phone]) return false;
    const rec = state.metrics.byPhone[phone];
    const parentVal = rec.parent || UNASSIGNED_ROOT;
    const parentIsRoot = !state.metrics.byPhone[parentVal];
    if (state.focusRootPhone && phone === state.focusRootPhone) {
      showToast('当前聚焦根节点无法在聚焦视图内新增同级，请按 Tab 新增其下级');
      return false;
    }
    openQuickBarForDraft(parentVal, parentIsRoot, 'sibling');
    return true;
  }

  function cancelQuickDraft(returnFocus) {
    const hadDraft = !!state.draftNode;
    state.draftNode = null;
    const bar = document.getElementById('tab-quick-bar');
    if (bar) bar.classList.add('hidden');
    if (hadDraft && state.activeView === 'tree') {
      renderTreeSvg(true);
    }
    if (returnFocus !== false) focusCanvasViewport();
  }

  async function commitQuickDraft() {
    if (!state.draftNode || state.isSaving) return;
    const draft = state.draftNode;
    const rawInput = String(document.getElementById('quick-phone').value || '').trim();
    let phone = '';
    if (!rawInput) {
      phone = generateAutoPlaceholderPhone();
    } else {
      const normRes = normalizePhoneValue(rawInput);
      if (!normRes.ok) {
        showToast('手机号无效：' + (normRes.reason || '格式错误'), true);
        const phoneInp = document.getElementById('quick-phone');
        if (phoneInp) phoneInp.focus();
        return;
      }
      phone = normRes.value;
    }
    if (state.metrics && state.metrics.byPhone[phone]) {
      showToast('手机号 ' + phone + ' 已存在，请更换手机号或留空自动编号', true);
      const phoneInp = document.getElementById('quick-phone');
      if (phoneInp) phoneInp.focus();
      return;
    }
    const nameVal = cleanText(document.getElementById('quick-name').value);
    const idVal = String(document.getElementById('quick-id').value || '').replace(ILLEGAL_CTRL_RE, '').replace(/[\r\n]/g, ' ').trim();
    const deposit = round2(document.getElementById('quick-deposit').value || 0);
    const actualWithdraw = round2(document.getElementById('quick-actual-withdraw').value || 0);
    const balance = round2(document.getElementById('quick-balance').value || 0);
    const basePosition = round2(document.getElementById('quick-base').value || 0);
    const parentVal = draft.parentKey === UNASSIGNED_ROOT ? '' : draft.parentKey;
    const nowStr = nowDateTimeStr();

    const payload = {
      phone,
      parent: parentVal,
      id: idVal,
      name: nameVal,
      regTime: nowStr,
      deposit,
      actualWithdraw,
      balance,
      basePosition,
      rawWithdraw: actualWithdraw,
      totalAssets: round2(balance + basePosition),
      note: '',
      firstDepositTime: deposit > 0 ? nowStr : '',
      lastLoginTime: nowStr
    };

    const prevSnapshot = state.records.map(cloneRecord);
    const saveBtn = document.getElementById('btn-quick-save');
    if (state.mode === 'apps_script' && getGasRun()) {
      state.isSaving = true;
      state.mutationEpoch++;
      if (saveBtn) saveBtn.disabled = true;
      try {
        const res = await callGas('addMember', payload);
        if (!res || !res.ok) {
          showToast('快捷新增失败：' + (res && res.message ? res.message : '未知错误'), true);
          return;
        }
        state.draftNode = null;
        const bar = document.getElementById('tab-quick-bar');
        if (bar) bar.classList.add('hidden');
        applyServerRecords(res.records, res.version);
        pushUndoEntry('快捷新增 ' + phone, prevSnapshot, state.records, parentVal, phone);
      } catch (err) {
        showToast('快捷新增异常：' + (err && err.message ? err.message : err), true);
        return;
      } finally {
        state.isSaving = false;
        state.mutationEpoch++;
        if (saveBtn) saveBtn.disabled = false;
      }
    } else {
      if (state.mode === 'desktop_exe' && state.collab.active) {
        state.isSaving = true;
        if (saveBtn) saveBtn.disabled = true;
        try {
          const res = await collabDispatchMutation('addMember', { payload });
          if (!res || !res.ok) {
            showToast('实时同步新增失败：' + (res && res.message ? res.message : '未知错误'), true);
            return;
          }
          if (res.version) state.collab.version = Number(res.version) || state.collab.version;
        } catch (err) {
          showToast('实时同步新增异常：' + (err && err.message ? err.message : err), true);
          return;
        } finally {
          state.isSaving = false;
          if (saveBtn) saveBtn.disabled = false;
        }
      }
      state.records.push(payload);
      pushUndoEntry('快捷新增 ' + phone, prevSnapshot, state.records, parentVal, phone);
      state.draftNode = null;
      const bar = document.getElementById('tab-quick-bar');
      if (bar) bar.classList.add('hidden');
      saveArtifactLocalStorage();
      recomputeAndRenderAll();
    }

    // Select the newly created card and keep canvas focused so another Tab chains L2->L3->L4!
    state.selectedPhone = phone;
    state.selectedKey = phone;
    state.selectedIsRoot = false;
    const anc = getAncestorPhones(phone);
    const nm = state.metrics && state.metrics.byPhone[phone];
    if (nm) {
      state.expandedSet.add(nm.topAgency);
      for (const ap of anc) state.expandedSet.add(ap);
      state.highlightedLineage = new Set([nm.topAgency, ...anc, phone]);
    }
    renderTreeSvg(true);
    focusCanvasViewport();

    let rollupNote = '';
    if (parentVal && state.metrics && state.metrics.byPhone[parentVal]) {
      const pm = state.metrics.byPhone[parentVal];
      rollupNote = ' · 上级[' + parentVal + ']团队现金流已自动更新为 ' + fmtSignedMoney(pm._teamCashflowBig);
    } else if (parentVal && state.metrics && state.metrics.byRoot[parentVal]) {
      const rm = state.metrics.byRoot[parentVal];
      rollupNote = ' · 代理线[' + parentVal + ']团队现金流已自动更新为 ' + fmtRootSigned(rm.teamCashflow);
    }
    showToast('已快捷新增 ' + phone + rollupNote + '（继续按 Tab 可连锁建下级）');
  }

  /* =========================================================================
   * 12C. Focused Sub-Team HD PNG Export Engine (Off-Screen Unculled SVG -> Canvas)
   * ========================================================================= */
  function openPngExportModal() {
    const modal = document.getElementById('png-export-modal');
    const info = document.getElementById('png-export-scope-info');
    const st = document.getElementById('png-export-status');
    const prevWrap = document.getElementById('png-preview-wrap');
    if (!modal || !state.metrics) return;
    if (st) { st.classList.add('hidden'); st.textContent = ''; }
    if (prevWrap) prevWrap.classList.add('hidden');

    if (state.focusRootPhone && state.metrics.byPhone[state.focusRootPhone]) {
      const fm = state.metrics.byPhone[state.focusRootPhone];
      info.innerHTML = '<strong>导出范围：聚焦子团队 [' + escHtml(fm.phone) + ']</strong>' +
        (fm.name ? (' · ' + escHtml(fm.name)) : '') +
        ' · L' + fm.depth + ' · 团队 <strong>' + fm.teamSize + '人</strong> · 团充 <strong>' +
        fmtMoney(fm._teamDepositBig) + '</strong> · 团提 <strong>' + fmtMoney(fm._teamActualWithdrawBig) +
        '</strong> · 团队现金流 <strong class="' + (fm._teamCashflowBig >= 0n ? 'text-pos' : 'text-neg') + '">' +
        fmtSignedMoney(fm._teamCashflowBig) + '</strong>';
    } else if (state.agencyFilter !== 'ALL' && state.metrics.byRoot[state.agencyFilter]) {
      const rm = state.metrics.byRoot[state.agencyFilter];
      info.innerHTML = '<strong>导出范围：当前代理线 [' + escHtml(rm.rootName) + ']</strong>' +
        ' · 团队 <strong>' + rm.teamSize + '人</strong> · 团队现金流 <strong class="' +
        (rm._teamCashflowBig >= 0n ? 'text-pos' : 'text-neg') + '">' + fmtRootSigned(rm.teamCashflow) + '</strong>';
    } else {
      info.innerHTML = '<strong>导出范围：当前树状图视图（全部代理线）</strong> · 共 <strong>' +
        state.metrics.summary.totalMembers + '人</strong> · 建议先点击任意队长并「🎯 聚焦团队」，导出该子团队图片更清晰。';
    }
    modal.classList.remove('hidden');
  }

  function closePngExportModal() {
    const modal = document.getElementById('png-export-modal');
    if (modal) modal.classList.add('hidden');
  }

  function resolveExportPalette(bgMode) {
    let theme = bgMode;
    if (theme === 'current') {
      theme = getEffectiveAppsScriptTheme();
    }
    if (theme === 'dark') {
      return {
        theme: 'dark',
        bg: '#0f172a',
        card: '#1e293b',
        secondary: '#263348',
        fg: '#f1f5f9',
        muted: '#94a3b8',
        mutedText: '#cbd5e1',
        border: '#334155',
        cardBorder: '#475569',
        primary: '#3b82f6',
        primaryText: '#93c5fd',
        primaryFg: '#ffffff',
        success: '#22c55e',
        successText: '#86efac',
        error: '#ef4444',
        errorText: '#fca5a5',
        warning: '#f59e0b',
        warningText: '#fcd34d',
        headerBg: '#162033'
      };
    }
    return {
      theme: 'light',
      bg: '#ffffff',
      card: '#ffffff',
      secondary: '#f1f5f9',
      fg: '#0f172a',
      muted: '#64748b',
      mutedText: '#475569',
      border: '#e2e8f0',
      cardBorder: '#cbd5e1',
      primary: '#2563eb',
      primaryText: '#1d4ed8',
      primaryFg: '#ffffff',
      success: '#16a34a',
      successText: '#15803d',
      error: '#dc2626',
      errorText: '#b91c1c',
      warning: '#d97706',
      warningText: '#b45309',
      headerBg: '#f8fafc'
    };
  }

  function resolveSvgCssVars(svgStr, pal) {
    let s = svgStr;
    // Replace color-mix expressions first
    s = s.replace(/color-mix\(in srgb,\s*var\(--success[^)]*\)\s*50%,\s*var\(--foreground[^)]*\)\)/g, pal.successText);
    s = s.replace(/color-mix\(in srgb,\s*var\(--error[^)]*\)\s*50%,\s*var\(--foreground[^)]*\)\)/g, pal.errorText);
    s = s.replace(/color-mix\(in srgb,\s*var\(--primary[^)]*\)\s*50%,\s*var\(--foreground[^)]*\)\)/g, pal.primaryText);
    s = s.replace(/color-mix\(in srgb,\s*var\(--warning[^)]*\)\s*50%,\s*var\(--foreground[^)]*\)\)/g, pal.warningText);
    s = s.replace(/color-mix\(in srgb,\s*var\(--muted-foreground[^)]*\)\s*78%,\s*var\(--foreground[^)]*\)\)/g, pal.mutedText);
    // Replace nested / direct var(--...) tokens
    s = s.replace(/var\(--card-border,\s*var\(--border,\s*#cbd5e1\)\)/g, pal.cardBorder);
    s = s.replace(/var\(--secondary,\s*var\(--background,\s*#f1f5f9\)\)/g, pal.secondary);
    s = s.replace(/var\(--primary-foreground,\s*var\(--background,\s*#ffffff\)\)/g, pal.primaryFg);
    s = s.replace(/var\(--card-border[^)]*\)/g, pal.cardBorder);
    s = s.replace(/var\(--background[^)]*\)/g, pal.bg);
    s = s.replace(/var\(--card[^)]*\)/g, pal.card);
    s = s.replace(/var\(--foreground[^)]*\)/g, pal.fg);
    s = s.replace(/var\(--muted-foreground[^)]*\)/g, pal.muted);
    s = s.replace(/var\(--border[^)]*\)/g, pal.border);
    s = s.replace(/var\(--secondary[^)]*\)/g, pal.secondary);
    s = s.replace(/var\(--primary-foreground[^)]*\)/g, pal.primaryFg);
    s = s.replace(/var\(--primary[^)]*\)/g, pal.primary);
    s = s.replace(/var\(--success[^)]*\)/g, pal.success);
    s = s.replace(/var\(--error[^)]*\)/g, pal.error);
    s = s.replace(/var\(--warning[^)]*\)/g, pal.warning);
    return s;
  }

  function buildExportSvgString(opts) {
    const pal = resolveExportPalette(opts.bgTheme || 'light');
    const forceExpandAll = !!opts.forceExpandAll;
    const maskPhone = !!opts.maskPhone;
    const includeHeader = !!opts.includeHeader;
    const isMindmap = state.cardDensity === 'mindmap';

    // Temporarily clear selection/highlight visual noise only? Keep clean layout without draft
    const layout = computeTreeLayout({ forceExpandAll, maskPhone, excludeDraft: true });
    const padX = 28;
    const padBottom = 28;
    const headerH = includeHeader ? 72 : 16;
    const rulerH = 26;
    const contentW = Math.max(480, Math.ceil(layout.maxX - layout.minX));
    const contentH = Math.max(120, Math.ceil(layout.maxY - layout.minY));
    const totalW = contentW + padX * 2;
    const totalH = headerH + rulerH + contentH + padBottom;

    const exportFf = cachedMeasureFontFamily || resolveTreeFontFamily() || "'Microsoft YaHei', 'PingFang SC', 'Noto Sans CJK SC', system-ui, -apple-system, sans-serif";
    const rootSvg = svgEl('svg', {
      xmlns: SVG_NS,
      width: totalW,
      height: totalH,
      viewBox: '0 0 ' + totalW + ' ' + totalH,
      style: 'font-family: ' + exportFf + '; font-variant-numeric: tabular-nums;'
    });

    // Copy shared clipPaths defs for full/compact modes
    const origDefs = document.getElementById('tree-svg-defs');
    if (origDefs) {
      rootSvg.appendChild(origDefs.cloneNode(true));
    }

    // Solid background
    rootSvg.appendChild(svgEl('rect', { x: 0, y: 0, width: totalW, height: totalH, fill: pal.bg }));

    // Optional Title Banner
    let scopeSlug = '全部代理线';
    if (includeHeader && state.metrics) {
      rootSvg.appendChild(svgEl('rect', {
        x: 0, y: 0, width: totalW, height: headerH,
        fill: pal.headerBg
      }));
      rootSvg.appendChild(svgEl('line', {
        x1: 0, y1: headerH, x2: totalW, y2: headerH,
        stroke: pal.border, 'stroke-width': 1
      }));
      let titleLine = '🌳 会员层级树状图（完整视图）';
      let statsLine = '总人数 ' + state.metrics.summary.totalMembers + '人 · 总充值 ' +
        fmtMoney(state.metrics.summary.totalDeposit) + ' · 总实提 ' +
        fmtMoney(state.metrics.summary.totalActualWithdraw) + ' · 净现金流 ' +
        fmtSignedMoney(state.metrics.summary.totalCashflow);
      if (state.focusRootPhone && state.metrics.byPhone[state.focusRootPhone]) {
        const fm = state.metrics.byPhone[state.focusRootPhone];
        const dispPhone = maskPhoneDisplay(fm.phone, maskPhone);
        scopeSlug = '子团队_' + dispPhone;
        titleLine = '🎯 聚焦子团队：' + dispPhone + (fm.name ? (' · ' + fm.name) : '') +
          (fm.id ? (' (ID:' + fm.id + ')') : '') + ' · [L' + fm.depth + '] · ' + fm.topAgency;
        statsLine = '团队 ' + fm.teamSize + '人 (直推 ' + fm.directCount + ' · 最深+' + fm.subDepth + '层) · 团队总充值 ' +
          fmtMoney(fm._teamDepositBig) + ' · 团队总实提 ' + fmtMoney(fm._teamActualWithdrawBig) +
          ' · 团队净现金流 ' + fmtSignedMoney(fm._teamCashflowBig) + ' · 团余 ' + fmtMoney(fm._teamBalanceBig);
      } else if (state.agencyFilter !== 'ALL' && state.metrics.byRoot[state.agencyFilter]) {
        const rm = state.metrics.byRoot[state.agencyFilter];
        scopeSlug = '代理线_' + rm.rootName;
        titleLine = '🏢 顶层代理线：' + rm.rootName;
        statsLine = '团队 ' + rm.teamSize + '人 (直推 ' + rm.directCount + ' · 最深L' + rm.subDepth + ') · 团队总充值 ' +
          fmtRootMoney(rm.teamDeposit) + ' · 团队总实提 ' + fmtRootMoney(rm.teamActualWithdraw) +
          ' · 团队净现金流 ' + fmtRootSigned(rm.teamCashflow);
      }
      rootSvg.appendChild(svgEl('text', {
        x: padX, y: 28, 'font-size': 16, 'font-weight': 700, fill: pal.fg
      }, titleLine));
      rootSvg.appendChild(svgEl('text', {
        x: padX, y: 52, 'font-size': 12.5, 'font-weight': 600, fill: pal.primaryText
      }, statsLine));
      rootSvg.appendChild(svgEl('text', {
        x: totalW - padX, y: 28, 'text-anchor': 'end', 'font-size': 11.5, fill: pal.mutedText
      }, '导出时间：' + nowDateTimeStr() + (maskPhone ? ' · 🔒已脱敏' : '')));
    } else if (state.focusRootPhone) {
      scopeSlug = '子团队_' + maskPhoneDisplay(state.focusRootPhone, maskPhone);
    } else if (state.agencyFilter !== 'ALL') {
      scopeSlug = '代理线_' + state.agencyFilter;
    }

    // Level Ruler Header Strip
    const rulerG = svgEl('g', { transform: 'translate(' + (padX - layout.minX) + ',' + headerH + ')' });
    const geo = getGeo();
    for (let c = 0; c <= layout.maxCol; c++) {
      const actualDepth = layout.baseDepth + c;
      const colX = (isMindmap && layout.colXs && layout.colXs[c] !== undefined) ? layout.colXs[c] : (c * geo.colStep);
      const lbl = state.focusRootPhone
        ? (c === 0 ? ('聚焦根 (L' + actualDepth + ')') : ('L' + actualDepth))
        : (actualDepth === 0 ? '顶层代理 (L0)' : actualDepth === 1 ? 'L1 直推' : ('L' + actualDepth));
      rulerG.appendChild(svgEl('text', {
        x: colX + 4, y: 17, 'font-size': 11.5, 'font-weight': 700, fill: pal.mutedText
      }, lbl));
    }
    rootSvg.appendChild(rulerG);

    // Tree content group (100% unculled)
    const contentG = svgEl('g', {
      transform: 'translate(' + (padX - layout.minX) + ',' + (headerH + rulerH - layout.minY) + ')'
    });
    const linksG = svgEl('g', null);
    for (const lk of layout.links) {
      const st = getLinkStyle(lk.child);
      linksG.appendChild(svgEl('path', {
        d: buildTreeLinkPath(lk.parent, lk.child, isMindmap),
        fill: 'none',
        stroke: st.stroke,
        'stroke-width': st.width,
        'stroke-dasharray': st.dash || null,
        opacity: st.opacity
      }));
    }
    contentG.appendChild(linksG);

    const nodesG = svgEl('g', null);
    for (const n of layout.nodes) {
      if (n.isDraft) continue;
      let cardEl;
      if (isMindmap) {
        cardEl = n.isRoot ? buildMindMapRootNode(n) : buildMindMapMemberNode(n, { maskPhone });
      } else if (state.cardDensity === 'compact') {
        cardEl = buildCompactCard(n);
      } else {
        cardEl = n.isRoot ? buildFullRootCard(n) : buildFullMemberCard(n);
      }
      nodesG.appendChild(cardEl);
    }
    contentG.appendChild(nodesG);
    rootSvg.appendChild(contentG);

    let serialized = new XMLSerializer().serializeToString(rootSvg);
    serialized = resolveSvgCssVars(serialized, pal);
    if (maskPhone) {
      // Mask any remaining 11-digit mainland mobile numbers inside text content across all card modes
      serialized = serialized.replace(/>([^<]*)</g, (_m, txt) =>
        '>' + txt.replace(/\b(1[3-9]\d)\d{4}(\d{4})\b/g, '$1****$2') + '<'
      );
    }
    return { svgString: serialized, width: totalW, height: totalH, nodeCount: layout.nodes.length, scopeSlug };
  }

  async function exportSubtreeToPng() {
    const btn = document.getElementById('btn-confirm-export-png');
    const st = document.getElementById('png-export-status');
    const prevWrap = document.getElementById('png-preview-wrap');
    const prevImg = document.getElementById('png-preview-img');
    if (btn) btn.disabled = true;
    try {
      const bgThemeEl = document.querySelector('input[name="png-bg-theme"]:checked');
      const bgTheme = bgThemeEl ? bgThemeEl.value : 'light';
      const reqScale = Number(document.getElementById('png-opt-scale').value) || 2;
      const includeHeader = !!document.getElementById('png-opt-header').checked;
      const forceExpandAll = !!document.getElementById('png-opt-expand-all').checked;
      const maskPhone = !!document.getElementById('png-opt-mask-phone').checked;

      const built = buildExportSvgString({ bgTheme, includeHeader, forceExpandAll, maskPhone });
      // Respect browser Canvas maximum dimension (16384px) & safe pixel budget (~160M px)
      const maxDim = 15800;
      const maxArea = 160000000;
      let scale = reqScale;
      if (built.width * scale > maxDim) scale = Math.min(scale, maxDim / built.width);
      if (built.height * scale > maxDim) scale = Math.min(scale, maxDim / built.height);
      if (built.width * built.height * scale * scale > maxArea) {
        scale = Math.min(scale, Math.sqrt(maxArea / (built.width * built.height)));
      }
      scale = Math.max(0.5, Math.round(scale * 100) / 100);
      const canvasW = Math.max(1, Math.round(built.width * scale));
      const canvasH = Math.max(1, Math.round(built.height * scale));

      const svgBlob = new Blob([built.svgString], { type: 'image/svg+xml;charset=utf-8' });
      const svgUrl = URL.createObjectURL(svgBlob);
      const img = new Image();
      await new Promise((resolve, reject) => {
        img.onload = () => resolve();
        img.onerror = () => reject(new Error('SVG 渲染为图像失败'));
        img.src = svgUrl;
      });

      const canvas = document.createElement('canvas');
      canvas.width = canvasW;
      canvas.height = canvasH;
      const ctx = canvas.getContext('2d');
      ctx.scale(scale, scale);
      ctx.drawImage(img, 0, 0);
      URL.revokeObjectURL(svgUrl);

      const dataUrl = canvas.toDataURL('image/png');
      const stamp = nowDateTimeStr().slice(0, 16).replace(/[: ]/g, '').replace(/-/g, '');
      const fileName = built.scopeSlug.replace(/[\\/:*?"<>|]/g, '_') + (maskPhone ? '_脱敏' : '') + '_' + stamp + '.png';

      if (prevImg && prevWrap) {
        prevImg.src = dataUrl;
        prevWrap.classList.remove('hidden');
      }

      if (state.mode === 'desktop_exe' && !IS_WEB_SERVER) {
        const res = await desktopApi('/api/save-png', {
          filename: fileName,
          dataBase64: dataUrl.split(',')[1] || ''
        });
        if (res && res.canceled) {
          if (st) {
            st.textContent = '已取消保存（图片已生成：' + canvasW + '×' + canvasH + ' px，' + built.nodeCount + ' 节点）';
            st.classList.remove('hidden');
          }
          return;
        }
        if (res && res.ok) {
          if (st) {
            st.innerHTML = '✅ 已保存高清 PNG：<strong>' + escHtml(res.path || fileName) + '</strong>（' +
              canvasW + '×' + canvasH + ' px · ' + scale + 'x · ' + built.nodeCount + ' 节点）';
            st.classList.remove('hidden');
          }
          showToast('高清 PNG 已保存：' + (res.path || fileName));
        } else {
          showToast('保存 PNG 失败：' + (res && res.message ? res.message : '未知错误'), true);
        }
      } else {
        const a = document.createElement('a');
        a.href = dataUrl;
        a.download = fileName;
        document.body.appendChild(a);
        a.click();
        a.remove();
        if (st) {
          st.textContent = '✅ 已触发下载高清 PNG：' + fileName + '（' + canvasW + '×' + canvasH + ' px · ' + scale + 'x · ' + built.nodeCount + ' 节点，若浏览器拦截可右键下方预览图另存为）';
          st.classList.remove('hidden');
        }
        showToast('已导出高清 PNG：' + fileName);
      }
    } catch (err) {
      showToast('导出高清 PNG 失败：' + (err && err.message ? err.message : err), true);
    } finally {
      if (btn) btn.disabled = false;
    }
  }

  /* =========================================================================
   * 12D. Desktop EXE Manual Document (Open / Drop / Save / Save As),
   *      Hardened Split-Repo Updater, 4-Stage Progress Modal, Backups & Collab Modal
   * ========================================================================= */
  async function desktopOpenFile(forceReplace) {
    if (state.mode !== 'desktop_exe') return;
    if (state.isDocDirty) {
      const ok = window.confirm('当前有尚未保存的修改，继续打开新文件将放弃当前未保存更改。是否继续？');
      if (!ok) return;
    }
    try {
      const res = await desktopApi('/api/open-file', {
        hasExisting: state.records.length > 0,
        forceReplace: forceReplace === true
      });
      if (!res || res.canceled) return;
      if (!res.ok) {
        showToast('打开文件失败：' + (res.message || '未知错误'), true);
        return;
      }
      if (res.interceptAsBackendMerge && res.fileBase64) {
        const bin = window.atob(res.fileBase64);
        const u8 = new Uint8Array(bin.length);
        for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
        const f = new File([u8], res.fileName || 'backend_export.xlsx');
        openMergeModalWithFile(
          f,
          '🛡️ 已自动识别为后台导出表，已为您切换至安全增量合并（100% 保护原姓名/地区/标签）'
        );
        return;
      }
      state.records = normalizeIncomingRecords(res.records || []);
      state.undoStack = [];
      state.redoStack = [];
      syncUndoRedoButtons();
      state.agencyFilter = 'ALL';
      if (state.focusRootPhone) exitFocusSubtree(false);
      cancelQuickDraft(false);
      closeEditDrawer();
      markDocDirty(false, res.fileName || '已打开文件', res.filePath || '');
      state.metrics = computeThreeLens(state.records, state.stagnantThreshold);
      initDefaultExpansion();
      recomputeAndRenderAll();
      resetViewportToOrigin();
      showToast('已打开文件：' + (res.fileName || res.filePath) + '（共 ' + state.records.length + ' 人，已自动记住）');
    } catch (err) {
      showToast('打开文件异常：' + (err.message || err), true);
    }
  }

  async function desktopOpenDroppedFile(file) {
    if (state.mode !== 'desktop_exe' || !file) return;
    if (state.isDocDirty) {
      const ok = window.confirm('当前有尚未保存的修改，载入拖入文件将替换当前未保存更改。是否继续？');
      if (!ok) return;
    }
    try {
      const dataUrl = await new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = () => resolve(String(reader.result || ''));
        reader.onerror = () => reject(new Error('读取本地文件失败'));
        reader.readAsDataURL(file);
      });
      const b64 = dataUrl.includes(',') ? dataUrl.split(',')[1] : dataUrl;
      const res = await desktopApi('/api/open-dropped-file', {
        fileName: file.name,
        dataBase64: b64
      });
      if (!res || !res.ok) {
        showToast('载入拖入文件失败：' + (res && res.message ? res.message : '格式不支持'), true);
        return;
      }
      state.records = normalizeIncomingRecords(res.records || []);
      state.undoStack = [];
      state.redoStack = [];
      syncUndoRedoButtons();
      state.agencyFilter = 'ALL';
      if (state.focusRootPhone) exitFocusSubtree(false);
      cancelQuickDraft(false);
      closeEditDrawer();
      markDocDirty(false, res.fileName || file.name, '');
      state.metrics = computeThreeLens(state.records, state.stagnantThreshold);
      initDefaultExpansion();
      recomputeAndRenderAll();
      resetViewportToOrigin();
      showToast('✅ 已载入：' + (res.fileName || file.name) + '（共 ' + state.records.length + ' 人）');
    } catch (err) {
      showToast('载入文件异常：' + (err && err.message ? err.message : err), true);
    }
  }

  async function desktopSaveFile() {
    if (state.mode !== 'desktop_exe') return;
    if (!state.docFilePath) {
      return desktopSaveAsFile();
    }
    try {
      const res = await desktopApi('/api/save-file', {
        filePath: state.docFilePath,
        records: state.records
      });
      if (!res || !res.ok) {
        showToast('保存失败：' + (res && res.message ? res.message : '未知错误'), true);
        return;
      }
      markDocDirty(false, res.fileName || state.docFileName, res.filePath || state.docFilePath);
      showToast('已保存：' + (res.fileName || state.docFilePath));
    } catch (err) {
      showToast('保存异常：' + (err.message || err), true);
    }
  }

  async function desktopSaveAsFile() {
    if (state.mode !== 'desktop_exe') return;
    try {
      const res = await desktopApi('/api/save-as', {
        suggestedName: (state.docFileName && state.docFileName !== '空白工作区' && state.docFileName !== '实时协作房间')
          ? state.docFileName
          : '会员层级树状图数据.xlsx',
        records: state.records
      });
      if (!res || res.canceled) return;
      if (!res.ok) {
        showToast('另存为失败：' + (res.message || '未知错误'), true);
        return;
      }
      markDocDirty(false, res.fileName || '已保存文件', res.filePath || '');
      showToast('已另存为：' + (res.filePath || res.fileName));
    } catch (err) {
      showToast('另存为异常：' + (err.message || err), true);
    }
  }

  async function refreshBackupsList() {
    const box = document.getElementById('backup-list-box');
    if (!box || state.mode !== 'desktop_exe') return;
    try {
      const res = await desktopApi('/api/backups/list');
      const list = (res && res.ok && Array.isArray(res.backups)) ? res.backups : [];
      if (list.length === 0) {
        box.innerHTML = '<div class="text-muted">暂无历史自动备份（每次在线更新或三方合并前会自动创建）</div>';
        return;
      }
      box.innerHTML = list.map((b) => {
        const reasonLabel = b.reason === 'pre_update' ? '更新前备份' : (b.reason === 'pre_merge' ? '合并前备份' : (b.reason || '自动备份'));
        return '<div class="backup-row" data-backup-name="' + escHtml(b.name) + '">' +
          '<div class="min-w-0">' +
            '<div class="font-semibold truncate">' + escHtml(reasonLabel) + ' · ' + escHtml(b.savedAt || b.name) + '</div>' +
            '<div class="text-muted truncate">' + escHtml(b.docName || '工作区') + ' · ' + (b.recordCount || 0) + ' 人</div>' +
          '</div>' +
          '<button type="button" class="pill-btn shrink-0" data-restore-backup="' + escHtml(b.name) + '">⏪ 恢复此备份</button>' +
        '</div>';
      }).join('');
    } catch (_e) {
      box.innerHTML = '<div class="text-neg">读取备份列表失败</div>';
    }
  }

  async function restoreLocalBackup(name) {
    if (state.mode !== 'desktop_exe' || !name) return;
    try {
      const res = await desktopApi('/api/backups/restore', { name });
      if (!res || !res.ok || !Array.isArray(res.records)) {
        showToast('恢复历史备份失败：' + (res && res.message ? res.message : '文件损坏'), true);
        return;
      }
      const prevSnapshot = state.records.map(cloneRecord);
      state.records = normalizeIncomingRecords(res.records);
      pushUndoEntry('恢复备份 ' + (res.savedAt || name), prevSnapshot, state.records, null, null);
      markDocDirty(true);
      state.metrics = computeThreeLens(state.records, state.stagnantThreshold);
      initDefaultExpansion();
      recomputeAndRenderAll();
      closeGhSettingsModal();
      showToast('⏪ 已恢复历史备份（' + (res.savedAt || name) + ' · ' + state.records.length + ' 人），按 Ctrl+S 可保存覆盖');
    } catch (err) {
      showToast('恢复历史备份异常：' + (err && err.message ? err.message : err), true);
    }
  }

  function copyTextWithFallback(text) {
    const val = String(text || '');
    if (!val) return Promise.resolve(false);
    if (navigator.clipboard && typeof navigator.clipboard.writeText === 'function') {
      return navigator.clipboard.writeText(val).then(() => true).catch(() => {
        try {
          const ta = document.createElement('textarea');
          ta.value = val;
          ta.style.position = 'fixed';
          ta.style.opacity = '0';
          document.body.appendChild(ta);
          ta.select();
          const ok = document.execCommand('copy');
          ta.remove();
          return !!ok;
        } catch (_e) {
          return false;
        }
      });
    }
    try {
      const ta = document.createElement('textarea');
      ta.value = val;
      ta.style.position = 'fixed';
      ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.select();
      const ok = document.execCommand('copy');
      ta.remove();
      return Promise.resolve(!!ok);
    } catch (_e) {
      return Promise.resolve(false);
    }
  }

  function webDownloadLatestXlsx() {
    if (!IS_WEB_SERVER) return;
    const a = document.createElement('a');
    a.href = '/api/export-xlsx?_ts=' + Date.now();
    a.download = '';
    document.body.appendChild(a);
    a.click();
    a.remove();
    showToast('📥 正在下载服务器最新完整 5 工作表 Excel 主表…');
  }

  async function openWebInviteModal() {
    if (!IS_WEB_SERVER) return;
    const modal = document.getElementById('web-invite-modal');
    const inp = document.getElementById('web-invite-code-input');
    const sumEl = document.getElementById('web-invite-online-summary');
    if (!modal || !inp) return;
    try {
      const res = await desktopApi('/api/server/invite-info');
      if (!res || !res.ok || !res.inviteCode) {
        showToast('获取桌面版邀请码失败：' + (res && res.message ? res.message : '未知错误'), true);
        return;
      }
      inp.value = res.inviteCode;
      if (sumEl) {
        const users = Array.isArray(state.collab.onlineUsers) ? state.collab.onlineUsers : [];
        const names = users.map((u) => u.nickname || '协作成员');
        sumEl.textContent = '当前服务器地址：' + (res.url || window.location.origin) + ' · 当前在线（' + Math.max(1, users.length) + '人）：' + (names.join('、') || state.collab.nickname);
      }
      modal.classList.remove('hidden');
      inp.focus();
      inp.select();
      const copied = await copyTextWithFallback(res.inviteCode);
      if (copied) {
        showToast('📋 已自动复制 Windows 桌面版邀请码，直接粘贴到桌面 EXE 的「多人协作」即可接入！');
      }
    } catch (err) {
      showToast('获取邀请码异常：' + (err && err.message ? err.message : err), true);
    }
  }

  function closeWebInviteModal() {
    const modal = document.getElementById('web-invite-modal');
    if (modal) modal.classList.add('hidden');
  }

  async function refreshWebBackupsList() {
    const box = document.getElementById('web-backup-list-box');
    if (!box || !IS_WEB_SERVER) return;
    box.innerHTML = '<div class="text-muted">正在加载服务器快照列表…</div>';
    try {
      const res = await desktopApi('/api/backups/list');
      const list = (res && res.ok && Array.isArray(res.backups)) ? res.backups : [];
      if (list.length === 0) {
        box.innerHTML = '<div class="text-muted">暂无历史自动快照（系统每 15 分钟发生编辑后自动创建快照，也可随时点击顶部「下载最新 Excel」本地归档）</div>';
        return;
      }
      box.innerHTML = list.map((b) => {
        const reasonLabel = b.reason === 'server_auto' ? '服务器定时快照' : (b.reason || '自动备份');
        return '<div class="backup-row" data-backup-name="' + escHtml(b.name) + '">' +
          '<div class="min-w-0">' +
            '<div class="font-semibold truncate">' + escHtml(reasonLabel) + ' · ' + escHtml(b.savedAt || b.name) + '</div>' +
            '<div class="text-muted truncate">' + escHtml(b.docName || 'master.xlsx') + ' · ' + (b.recordCount || 0) + ' 人</div>' +
          '</div>' +
          '<button type="button" class="pill-btn shrink-0" data-web-restore-backup="' + escHtml(b.name) + '">⏪ 恢复此快照</button>' +
        '</div>';
      }).join('');
    } catch (_e) {
      box.innerHTML = '<div class="text-neg">读取服务器备份列表失败</div>';
    }
  }

  async function openWebBackupsModal() {
    if (!IS_WEB_SERVER) return;
    const modal = document.getElementById('web-backups-modal');
    if (!modal) return;
    modal.classList.remove('hidden');
    await refreshWebBackupsList();
  }

  function closeWebBackupsModal() {
    const modal = document.getElementById('web-backups-modal');
    if (modal) modal.classList.add('hidden');
  }

  async function restoreWebBackup(name) {
    if (!IS_WEB_SERVER || !name) return;
    const ok = window.confirm('确认将服务器主表回滚到快照「' + name + '」？\n恢复后将实时推送同步给所有在线网页端与桌面端同事！');
    if (!ok) return;
    try {
      const res = await desktopApi('/api/backups/restore', { name });
      if (!res || !res.ok || !Array.isArray(res.records)) {
        showToast('恢复服务器快照失败：' + (res && res.message ? res.message : '未知错误'), true);
        return;
      }
      if (res.version) state.collab.version = Number(res.version) || state.collab.version;
      state.records = normalizeIncomingRecords(res.records);
      state.metrics = computeThreeLens(state.records, state.stagnantThreshold);
      initDefaultExpansion();
      recomputeAndRenderAll();
      closeWebBackupsModal();
      showToast('⏪ 服务器主表已回滚至 ' + (res.savedAt || name) + '（' + state.records.length + ' 人）并已全员实时同步！');
    } catch (err) {
      showToast('恢复服务器快照异常：' + (err && err.message ? err.message : err), true);
    }
  }

  async function webServerLogout() {
    if (!IS_WEB_SERVER) return;
    try {
      collabDisconnect(true);
      await desktopApi('/auth/logout', {});
    } catch (_e) {}
    window.location.replace('/');
  }

  async function openGhSettingsModal() {
    const modal = document.getElementById('gh-settings-modal');
    if (!modal || state.mode !== 'desktop_exe') return;
    try {
      const res = await desktopApi('/api/github/config');
      if (res && res.ok && res.config) {
        const c = res.config;
        const appRepoEl = document.getElementById('gh-cfg-app-repo');
        if (appRepoEl) appRepoEl.value = c.appUpdateRepo || '';
        document.getElementById('gh-cfg-repo').value = c.dataRepo || c.githubRepo || '';
        document.getElementById('gh-cfg-datapath').value = c.githubDataPath || 'data/latest.xlsx';
        document.getElementById('gh-cfg-token').value = c.hasToken ? '********' : '';
        document.getElementById('gsheet-cfg-url').value = c.gsheetUrl || '';
        document.getElementById('gsheet-cfg-key').value = c.hasGsheetKey ? '********' : '';
        const st = document.getElementById('gh-cfg-status');
        if (st) st.textContent = '当前软件版本：' + (res.appVersion || state.appVersion) + (c.lastDataSha ? (' · 源表基准 ' + c.lastDataSha.slice(0, 7)) : '');
      }
    } catch (_e) {}
    refreshBackupsList();
    modal.classList.remove('hidden');
  }

  function closeGhSettingsModal() {
    const modal = document.getElementById('gh-settings-modal');
    if (modal) modal.classList.add('hidden');
  }

  async function saveGhSettings() {
    if (state.mode !== 'desktop_exe') return;
    const tokenRaw = document.getElementById('gh-cfg-token').value.trim();
    const gKeyRaw = document.getElementById('gsheet-cfg-key').value.trim();
    const appRepoEl = document.getElementById('gh-cfg-app-repo');
    const dataRepoVal = document.getElementById('gh-cfg-repo').value.trim();
    const body = {
      appUpdateRepo: appRepoEl ? appRepoEl.value.trim() : '',
      dataRepo: dataRepoVal,
      githubRepo: dataRepoVal,
      githubDataPath: document.getElementById('gh-cfg-datapath').value.trim() || 'data/latest.xlsx',
      gsheetUrl: document.getElementById('gsheet-cfg-url').value.trim()
    };
    if (tokenRaw !== '********') body.githubToken = tokenRaw;
    if (gKeyRaw !== '********') body.gsheetSyncKey = gKeyRaw;
    try {
      const res = await desktopApi('/api/github/config', body);
      if (res && res.ok) {
        const st = document.getElementById('gh-cfg-status');
        if (st) st.textContent = '✅ 配置已加密保存至本机 AppData';
        showToast('更新与云端配置已保存');
      } else {
        showToast('保存配置失败：' + (res && res.message ? res.message : '未知错误'), true);
      }
    } catch (err) {
      showToast('保存配置异常：' + (err.message || err), true);
    }
  }

  async function desktopTestGithubConnection() {
    if (state.mode !== 'desktop_exe') return;
    const st = document.getElementById('gh-cfg-status');
    if (st) st.textContent = '🧪 正在测试公开软件库与私有源表库连通性…';
    await saveGhSettings();
    try {
      const res = await desktopApi('/api/github/test-connection', {});
      const appMsg = res.appAuthStatus === 'ok'
        ? ('✅ 软件库连通正常（最新 ' + (res.appUpdate && res.appUpdate.latestVersion ? res.appUpdate.latestVersion : res.currentVersion) + '）')
        : ('⚠️ 软件库检查失败（' + (res.appAuthStatus || 'error') + '）');
      let dataMsg = '';
      if (res.dataAuthStatus === 'ok') {
        dataMsg = '✅ 私有源表库连通正常（SHA ' + String((res.dataUpdate && res.dataUpdate.remoteSha) || '').slice(0, 7) + '）';
      } else if (res.dataAuthStatus === 'needs_token') {
        dataMsg = 'ℹ️ 私有源表库未填只读 Token（不影响免 Token 软件更新）';
      } else if (res.dataAuthStatus === 'auth_error') {
        dataMsg = '❌ 私有源表库 Token 无效或缺少 Contents 只读权限';
      } else if (res.dataAuthStatus === 'unconfigured') {
        dataMsg = 'ℹ️ 未配置私有源表库';
      } else {
        dataMsg = '⚠️ 私有源表库网络异常';
      }
      const combined = appMsg + ' ｜ ' + dataMsg;
      if (st) st.textContent = combined;
      showToast(combined, res.appAuthStatus !== 'ok' || res.dataAuthStatus === 'auth_error');
    } catch (err) {
      if (st) st.textContent = '❌ 测试连接异常：' + (err && err.message ? err.message : err);
    }
  }

  async function desktopCheckGithubUpdates(isManual) {
    if (state.mode !== 'desktop_exe') return;
    try {
      const res = await desktopApi('/api/github/check', {});
      if (!res || !res.ok) {
        if (isManual) showToast(res && res.message ? res.message : '检查更新失败，请检查网络连接', true);
        return;
      }
      state.ghAppUpdate = res.appUpdate && res.appUpdate.hasUpdate ? res.appUpdate : null;
      state.ghDataUpdate = res.dataUpdate && res.dataUpdate.hasUpdate ? res.dataUpdate : null;

      const appBanner = document.getElementById('gh-app-update-banner');
      const appTxt = document.getElementById('gh-app-update-text');
      if (state.ghAppUpdate && appBanner && appTxt) {
        appTxt.textContent = '🚀 发现软件新版本 ' + state.ghAppUpdate.latestVersion + '（当前 ' + res.currentVersion + '，免 Token 一键更新且零影响本地数据）：' +
          (state.ghAppUpdate.releaseNotes || '包含性能优化与新功能');
        appBanner.classList.remove('hidden');
      } else if (appBanner) {
        appBanner.classList.add('hidden');
      }

      const dataBanner = document.getElementById('gh-data-update-banner');
      const dataTxt = document.getElementById('gh-data-update-text');
      if (state.ghDataUpdate && dataBanner && dataTxt) {
        dataTxt.textContent = '📊 GitHub 私有仓库发现新版源表格（' + (state.ghDataUpdate.path || 'data/latest.xlsx') +
          ' · SHA ' + String(state.ghDataUpdate.remoteSha || '').slice(0, 7) + '），可一键拉取并三方智能合并（绝不丢失您本地手工修改）';
        dataBanner.classList.remove('hidden');
      } else if (dataBanner) {
        dataBanner.classList.add('hidden');
      }

      const tokenHint = document.getElementById('gh-token-hint-banner');
      const tokenTxt = document.getElementById('gh-token-hint-text');
      if (isManual && (res.dataAuthStatus === 'needs_token' || res.dataAuthStatus === 'auth_error')) {
        if (tokenHint && tokenTxt) {
          tokenTxt.textContent = res.dataAuthStatus === 'auth_error'
            ? '⚠️ 私有业务表格仓库 Token 无效或已过期，无法拉取最新源表格（公开软件本体更新仍免 Token 正常工作）'
            : 'ℹ️ 软件更新检测已正常完成；如需一键同步私有仓库最新源表格，可在设置中填写只读 Token';
          tokenHint.classList.remove('hidden');
        }
      } else if (tokenHint && res.dataAuthStatus === 'ok') {
        tokenHint.classList.add('hidden');
      }

      if (isManual && !state.ghAppUpdate && !state.ghDataUpdate) {
        if (res.appAuthStatus !== 'ok') {
          showToast('⚠️ 无法连接公开软件更新库（' + (res.appAuthStatus || 'network_error') + '）', true);
        } else if (res.dataAuthStatus === 'ok') {
          showToast('✅ 当前已是最新软件版本（' + res.currentVersion + '）且私有源表格已同步');
        } else if (res.dataAuthStatus === 'needs_token') {
          showToast('✅ 软件本体已是最新版（' + res.currentVersion + '）；私有源表尚未配置只读 Token');
        } else if (res.dataAuthStatus === 'auth_error') {
          showToast('⚠️ 软件已是最新版（' + res.currentVersion + '），但私有源表 Token 鉴权失败', true);
        } else {
          showToast('✅ 当前软件版本 ' + res.currentVersion + ' 已是最新');
        }
      }
    } catch (err) {
      if (isManual) showToast('检查更新异常：' + (err.message || err), true);
    }
  }

  function renderUpdateProgressUi(prog) {
    if (!prog) return;
    const bar = document.getElementById('gh-upd-bar');
    const pct = document.getElementById('gh-upd-pct');
    const msg = document.getElementById('gh-upd-msg');
    const detail = document.getElementById('gh-upd-detail');
    const closeBtn = document.getElementById('btn-close-upd-progress');
    const order = ['backup', 'downloading', 'verifying', 'restarting', 'done'];
    const curIdx = order.indexOf(prog.stage || 'backup');
    document.querySelectorAll('#gh-upd-stage-badges [data-upd-stage]').forEach((el) => {
      const s = el.getAttribute('data-upd-stage');
      const idx = order.indexOf(s);
      el.className = 'badge ' + (
        prog.stage === 'error'
          ? 'badge-error'
          : (idx < curIdx || prog.stage === 'done' ? 'badge-success' : (idx === curIdx ? 'badge-primary' : 'badge-neutral'))
      );
    });
    const p = Math.max(0, Math.min(100, Number(prog.percent || 0)));
    if (bar) bar.style.width = p + '%';
    if (pct) pct.textContent = p + '%';
    if (msg) msg.textContent = prog.message || '正在执行在线更新…';
    if (detail) {
      if (prog.error) {
        detail.textContent = '❌ ' + prog.error + '（本地数据已完整保留，未受任何影响）';
      } else if (prog.totalBytes > 0) {
        const dlMB = (prog.downloadedBytes / 1048576).toFixed(2);
        const totMB = (prog.totalBytes / 1048576).toFixed(2);
        detail.textContent = '已下载 ' + dlMB + ' MB / ' + totMB + ' MB · 更新前已完成双备份，完成后将自动重启恢复当前编辑进度';
      } else {
        detail.textContent = '更新前将强制落盘双重本地备份，绝不丢失您当前未保存的修改。';
      }
    }
    if (closeBtn) closeBtn.disabled = !!prog.active;
  }

  async function desktopRunSelfUpdate() {
    if (state.mode !== 'desktop_exe' || !state.ghAppUpdate) return;
    const btn = document.getElementById('btn-gh-do-self-update');
    const modal = document.getElementById('gh-update-progress-modal');
    if (btn) btn.disabled = true;
    state.isSelfUpdating = true;
    if (modal) modal.classList.remove('hidden');
    renderUpdateProgressUi({ active: true, stage: 'backup', percent: 5, message: '1/4 正在保存当前编辑并创建双重本地备份…' });

    // Flush any in-progress inline card editor (including mousedown-triggered async collab commit) or dirty drawer!
    try {
      if (state.inlineEdit) {
        await closeInlineCardEditor(true);
      }
      if (state.pendingInlineCommitPromise) {
        await state.pendingInlineCommitPromise;
      }
      if (state.isDrawerOpen && state.isDrawerDirty) {
        await saveDrawerForm();
      }
    } catch (_flushErr) {}

    if (state.updProgressTimer) window.clearInterval(state.updProgressTimer);
    state.updProgressTimer = window.setInterval(async () => {
      try {
        const p = await desktopApi('/api/github/update-progress');
        renderUpdateProgressUi(p);
        if (p && p.done) {
          window.clearInterval(state.updProgressTimer);
          state.updProgressTimer = null;
        }
      } catch (_e) {}
    }, 200);

    try {
      const res = await desktopApi('/api/github/self-update', {
        downloadUrl: state.ghAppUpdate.downloadUrl || '',
        sha256: state.ghAppUpdate.sha256 || '',
        targetVersion: state.ghAppUpdate.latestVersion || '',
        unsavedRecords: state.records,
        isDocDirty: state.isDocDirty,
        docFilePath: state.docFilePath,
        docFileName: state.docFileName
      });
      try {
        const finalProg = await desktopApi('/api/github/update-progress');
        renderUpdateProgressUi(finalProg);
      } catch (_e) {}
      if (res && res.ok) {
        renderUpdateProgressUi({ active: false, stage: 'done', percent: 100, done: true, message: '✅ 更新完成，正在自动重启并 100% 恢复您的编辑进度…' });
        showToast('✅ 更新完成，程序正在自动重启恢复您的全部编辑进度…');
      } else {
        state.isSelfUpdating = false;
        renderUpdateProgressUi({ active: false, stage: 'error', percent: 0, done: true, message: '在线更新失败（已安全回滚）', error: (res && res.message) || '未知错误' });
        showToast('自动更新失败（已安全回滚）：' + (res && res.message ? res.message : '未知错误'), true);
      }
    } catch (err) {
      state.isSelfUpdating = false;
      renderUpdateProgressUi({ active: false, stage: 'error', percent: 0, done: true, message: '在线更新异常（已安全回滚）', error: String(err && err.message || err) });
      showToast('自动更新异常：' + (err.message || err), true);
    } finally {
      if (state.updProgressTimer) {
        window.clearInterval(state.updProgressTimer);
        state.updProgressTimer = null;
      }
      if (btn) btn.disabled = false;
    }
  }

  const FIELD_LABELS_CN = {
    parent: '所属上级',
    id: '会员ID',
    name: '姓名',
    regTime: '注册时间',
    deposit: '充值金额',
    actualWithdraw: '实际提现金额',
    balance: '会员余额',
    basePosition: '固定底仓',
    rawWithdraw: '原始提现金额',
    totalAssets: '总资产',
    note: '备注',
    firstDepositTime: '首次充值时间',
    lastLoginTime: '最近登录时间'
  };

  async function desktopPullGithubData() {
    if (state.mode !== 'desktop_exe') return;
    const btn = document.getElementById('btn-gh-pull-merge');
    if (btn) btn.disabled = true;
    try {
      const res = await desktopApi('/api/github/pull-data', {
        localRecords: state.records
      });
      if (!res || !res.ok) {
        showToast('拉取 GitHub 源表格失败：' + (res && res.message ? res.message : '未知错误'), true);
        return;
      }
      state.pendingGhMerge = res;
      openGhConflictModal(res);
    } catch (err) {
      showToast('拉取 GitHub 源表格异常：' + (err.message || err), true);
    } finally {
      if (btn) btn.disabled = false;
    }
  }

  function openGhConflictModal(mergeRes) {
    const modal = document.getElementById('gh-conflict-modal');
    const sumEl = document.getElementById('gh-conflict-summary');
    const tbody = document.getElementById('gh-conflict-tbody');
    const batchBar = document.getElementById('gh-conflict-batch-bar');
    if (!modal || !sumEl || !tbody) return;
    const conflicts = Array.isArray(mergeRes.conflicts) ? mergeRes.conflicts : [];
    sumEl.innerHTML =
      '<strong>三方智能合并分析结果：</strong>' +
      ' 自动新增 <strong class="text-pos">' + (mergeRes.autoAdded || 0) + '</strong> 人 ·' +
      ' 自动采纳云端更新 <strong class="text-prim">' + (mergeRes.autoUpdated || 0) + '</strong> 项 ·' +
      ' 无冲突自动保留本地修改 <strong class="text-pos">' + (mergeRes.preservedLocal || 0) + '</strong> 项 ·' +
      ' 待人工确认冲突 <strong class="' + (conflicts.length > 0 ? 'text-neg' : 'text-pos') + '">' + conflicts.length + '</strong> 项';
    if (batchBar) batchBar.classList.toggle('hidden', conflicts.length === 0);

    if (conflicts.length === 0) {
      tbody.innerHTML = '<tr><td colspan="6" class="text-center text-pos py-5 font-semibold">🎉 零冲突！所有本地手工修改均已自动保留，点击下方按钮即可应用合并。</td></tr>';
    } else {
      tbody.innerHTML = conflicts.map((c, idx) =>
        '<tr data-conflict-idx="' + idx + '">' +
          '<td class="font-bold tabular-nums">' + escHtml(c.phone) + '</td>' +
          '<td>' + escHtml(FIELD_LABELS_CN[c.field] || c.field) + '</td>' +
          '<td class="text-muted tabular-nums">' + escHtml(c.baseValue === '' ? '—' : c.baseValue) + '</td>' +
          '<td class="font-semibold text-prim tabular-nums">' + escHtml(c.localValue === '' ? '—' : c.localValue) + '</td>' +
          '<td class="font-semibold text-pos tabular-nums">' + escHtml(c.remoteValue === '' ? '—' : c.remoteValue) + '</td>' +
          '<td>' +
            '<div class="flex items-center gap-2">' +
              '<label class="flex items-center gap-1 cursor-pointer"><input type="radio" name="gh-conflict-' + idx + '" value="local" data-conflict-choice="' + idx + '" checked /> 保留本地</label>' +
              '<label class="flex items-center gap-1 cursor-pointer"><input type="radio" name="gh-conflict-' + idx + '" value="remote" data-conflict-choice="' + idx + '" /> 用GitHub</label>' +
            '</div>' +
          '</td>' +
        '</tr>'
      ).join('');
    }
    modal.classList.remove('hidden');
  }

  function closeGhConflictModal() {
    const modal = document.getElementById('gh-conflict-modal');
    if (modal) modal.classList.add('hidden');
    state.pendingGhMerge = null;
  }

  async function applyGhConflictMerge() {
    if (!state.pendingGhMerge) return;
    const prevSnapshot = state.records.map(cloneRecord);
    const mergeRes = state.pendingGhMerge;
    const conflicts = Array.isArray(mergeRes.conflicts) ? mergeRes.conflicts : [];
    const choices = {};
    for (let i = 0; i < conflicts.length; i++) {
      const checked = document.querySelector('input[name="gh-conflict-' + i + '"]:checked');
      choices[conflicts[i].phone + '::' + conflicts[i].field] = checked ? checked.value : 'local';
    }
    const merged = normalizeIncomingRecords(mergeRes.mergedRecords || []);
    const byPhone = new Map();
    for (const r of merged) byPhone.set(r.phone, r);
    const numFields = new Set(['deposit', 'actualWithdraw', 'balance', 'basePosition', 'rawWithdraw', 'totalAssets']);
    for (const c of conflicts) {
      const rec = byPhone.get(c.phone);
      if (!rec) continue;
      const pick = choices[c.phone + '::' + c.field] || 'local';
      const val = pick === 'remote' ? c.remoteValue : c.localValue;
      rec[c.field] = numFields.has(c.field) ? round2(val) : String(val || '');
    }

    try {
      await desktopApi('/api/github/apply-merge', {
        remoteSha: mergeRes.remoteSha || '',
        remoteRecords: mergeRes.remoteRecords || [],
        beforeRecords: prevSnapshot,
        docName: state.docFileName
      });
    } catch (_e) {}

    state.records = merged;
    pushUndoEntry('GitHub 三方源表合并', prevSnapshot, state.records, null, null);
    closeGhConflictModal();
    const dataBanner = document.getElementById('gh-data-update-banner');
    if (dataBanner) dataBanner.classList.add('hidden');
    markDocDirty(true);
    state.metrics = computeThreeLens(state.records, state.stagnantThreshold);
    initDefaultExpansion();
    recomputeAndRenderAll();
    showToast('✅ 已完成三方智能合并并重算各级团队现金流（已自动保留合并前备份，按 Ctrl+S 可保存）');
  }

  async function desktopSyncGoogleSheets(action, mode) {
    if (state.mode !== 'desktop_exe') return;
    const st = document.getElementById('gsheet-sync-status');
    if (st) st.textContent = '⏳ 正在与私有 Google Sheets 通信…';
    try {
      await saveGhSettings();
      const res = await desktopApi('/api/gsheet/sync', {
        action,
        mode: mode || 'merge',
        records: action === 'push' ? state.records : undefined
      });
      if (!res || !res.ok) {
        const msg = res && res.message ? res.message : '同步失败，请检查 Apps Script 网址与权限';
        if (st) st.textContent = '❌ ' + msg;
        showToast(msg, true);
        return;
      }
      if (action === 'pull' && Array.isArray(res.records)) {
        const prevSnapshot = state.records.map(cloneRecord);
        state.records = normalizeIncomingRecords(res.records);
        pushUndoEntry('从 Google Sheets 拉取', prevSnapshot, state.records, null, null);
        markDocDirty(true);
        recomputeAndRenderAll();
        if (st) st.textContent = '✅ 已从 Google Sheets 拉取 ' + state.records.length + ' 条记录';
        showToast('已从 Google Sheets 拉取最新数据（' + state.records.length + ' 条）');
      } else {
        const txt = '✅ 已同步推送至 Google Sheets（v' + (res.version || '?') + '，共 ' + (res.totalMembers || state.records.length) + ' 人）';
        if (st) st.textContent = txt;
        showToast(txt);
      }
    } catch (err) {
      if (st) st.textContent = '❌ 同步异常：' + (err.message || err);
      showToast('Google Sheets 同步异常：' + (err.message || err), true);
    }
  }

  /* Collab Room Modal Controls */
  function switchCollabModalTab(tab) {
    const isLan = tab === 'lan';
    const tGs = document.getElementById('collab-tab-gsheet');
    const tLan = document.getElementById('collab-tab-lan');
    const pGs = document.getElementById('collab-panel-gsheet');
    const pLan = document.getElementById('collab-panel-lan');
    if (tGs) tGs.setAttribute('data-active', String(!isLan));
    if (tLan) tLan.setAttribute('data-active', String(isLan));
    if (pGs) pGs.classList.toggle('hidden', isLan);
    if (pLan) pLan.classList.toggle('hidden', !isLan);
  }

  function renderLocalHostStatus(hostInfo) {
    const startBtn = document.getElementById('btn-collab-host-start');
    const stopBtn = document.getElementById('btn-collab-host-stop');
    const infoEl = document.getElementById('collab-host-info');
    const running = !!(hostInfo && hostInfo.running);
    if (startBtn) startBtn.classList.toggle('hidden', running);
    if (stopBtn) stopBtn.classList.toggle('hidden', !running);
    if (infoEl) {
      if (running) {
        const invite = encodeCollabInviteCode({ mode: 'lan', url: hostInfo.primaryUrl || hostInfo.localUrl, key: hostInfo.roomKey || '' });
        infoEl.innerHTML =
          '<div class="text-pos font-semibold">🟢 本机 50ms 实时协作主机运行中</div>' +
          '<div>局域网地址：<strong>' + escHtml((hostInfo.lanUrls || [hostInfo.localUrl]).join(' / ')) + '</strong> · 房间口令：<strong>' + escHtml(hostInfo.roomKey || '') + '</strong></div>' +
          '<div class="mt-1">本机邀请码：<code class="text-prim break-all">' + escHtml(invite) + '</code></div>';
      } else {
        infoEl.textContent = '未开启本机协作主机。点击上方按钮后，同一局域网同事粘贴邀请码即可 50ms 毫秒级多人协作。';
      }
    }
  }

  function formatShareStatusBadge(active, rawEnable, expiresAt) {
    if (!rawEnable) return { text: '⏸️ 已暂停访问', cls: 'badge badge-neg' };
    const exp = Number(expiresAt || 0);
    if (exp > 0) {
      const nowSec = Math.floor(Date.now() / 1000);
      if (nowSec > exp) return { text: '⌛ 已过期', cls: 'badge badge-neg' };
      const d = new Date(exp * 1000);
      const pad = (n) => String(n).padStart(2, '0');
      const untilStr = (d.getMonth() + 1) + '/' + d.getDate() + ' ' + pad(d.getHours()) + ':' + pad(d.getMinutes());
      return { text: '✅ 生效中 · 截至 ' + untilStr, cls: 'badge badge-pos' };
    }
    return { text: active ? '✅ 生效中 · 长期有效' : '⏸️ 已暂停访问', cls: active ? 'badge badge-pos' : 'badge badge-neg' };
  }

  async function callCloudShareApi(endpoint, payload) {
    const body = Object.assign({}, payload || {});
    if (IS_WEB_SERVER) {
      return desktopApi('/api/share/' + endpoint, body);
    }
    if (!state.collab.active || state.collab.mode !== 'lan' || !state.collab.url) {
      return { ok: false, message: '尚未连接到专属云服务器' };
    }
    body.key = state.collab.key;
    return desktopApi('/api/collab/proxy-share', {
      serverUrl: state.collab.url,
      endpoint,
      body
    });
  }

  function renderShareModalState(res) {
    if (!res || !res.ok) return;
    state.collab.shareInfo = res;
    const isAdmin = !!res.isAdmin;
    const isRO = !!res.isReadOnly;

    const sumEl = document.getElementById('share-modal-online-summary');
    if (sumEl) {
      const users = Array.isArray(state.collab.onlineUsers) ? state.collab.onlineUsers : [];
      const names = users.map((u) => u.nickname || '协作成员');
      const srv = res.serverUrl || state.collab.url || window.location.origin;
      sumEl.textContent = '云服务器：' + srv + ' · 当前在线（' + Math.max(1, users.length) + '人）：' + (names.join('、') || state.collab.nickname || '我');
    }

    const editCard = document.getElementById('share-edit-card');
    if (editCard) editCard.classList.toggle('hidden', isRO || !res.editUrl);

    const editInp = document.getElementById('share-edit-url');
    if (editInp) editInp.value = res.editUrl || '';
    const editSt = document.getElementById('share-edit-status');
    if (editSt) {
      const st = formatShareStatusBadge(!!res.editEnabled, res.editRawEnable !== false, res.editExpiresAt);
      editSt.textContent = st.text;
      editSt.className = st.cls;
    }
    const editAdminBox = document.getElementById('share-edit-admin-controls');
    if (editAdminBox) editAdminBox.classList.toggle('hidden', !isAdmin);
    const editToggleBtn = document.getElementById('btn-share-toggle-edit');
    if (editToggleBtn) {
      const on = res.editRawEnable !== false;
      editToggleBtn.textContent = on ? '⏸️ 暂停此链接' : '▶️ 恢复此链接';
      editToggleBtn.setAttribute('data-next-enabled', on ? 'false' : 'true');
    }

    const viewInp = document.getElementById('share-view-url');
    if (viewInp) viewInp.value = res.viewUrl || '';
    const viewSt = document.getElementById('share-view-status');
    if (viewSt) {
      const st = formatShareStatusBadge(!!res.viewEnabled, res.viewRawEnable !== false, res.viewExpiresAt);
      viewSt.textContent = st.text;
      viewSt.className = st.cls;
    }
    const viewAdminBox = document.getElementById('share-view-admin-controls');
    if (viewAdminBox) viewAdminBox.classList.toggle('hidden', !isAdmin);
    const viewToggleBtn = document.getElementById('btn-share-toggle-view');
    if (viewToggleBtn) {
      const on = res.viewRawEnable !== false;
      viewToggleBtn.textContent = on ? '⏸️ 暂停此链接' : '▶️ 恢复此链接';
      viewToggleBtn.setAttribute('data-next-enabled', on ? 'false' : 'true');
    }

    const guestHint = document.getElementById('share-guest-hint');
    if (guestHint) guestHint.classList.toggle('hidden', isAdmin);
  }

  async function openShareLinkModal() {
    if (!IS_WEB_SERVER) {
      if (!state.collab.active || state.collab.mode !== 'lan') {
        showToast('请先在「🌐 多人协作」中连接您的专属云服务器，再一键生成分享链接');
        return openCollabRoomModal();
      }
      if (!state.collab.supportsShare) {
        showToast('当前连接的是临时局域网主机，已打开协作房间供复制邀请码');
        return openCollabRoomModal();
      }
    }
    const modal = document.getElementById('share-link-modal');
    if (!modal) return;
    closeCollabRoomModal();
    modal.classList.remove('hidden');
    const sumEl = document.getElementById('share-modal-online-summary');
    if (sumEl) sumEl.textContent = '⏳ 正在向云服务器获取最新分享链接…';
    try {
      const res = await callCloudShareApi('info', {});
      if (!res || !res.ok) {
        if (sumEl) sumEl.textContent = '❌ 获取分享链接失败：' + (res && res.message ? res.message : '服务器未响应');
        showToast('获取分享链接失败：' + (res && res.message ? res.message : '请检查服务器连接'), true);
        return;
      }
      renderShareModalState(res);
      // Auto-copy primary link immediately on click (edit link by default; view link if read-only guest)
      const primaryUrl = res.editUrl || res.viewUrl || '';
      if (primaryUrl) {
        const primaryInp = document.getElementById(res.editUrl ? 'share-edit-url' : 'share-view-url');
        if (primaryInp) { primaryInp.focus(); primaryInp.select(); }
        const copied = await copyTextWithFallback(primaryUrl);
        if (copied) {
          showToast(res.editUrl
            ? '🔗 已自动复制「✏️ 同步编辑链接」，发给微信/电脑同事点开即刻同步编辑！'
            : '🔗 已自动复制「👁️ 仅查看只读链接」！');
        }
      }
    } catch (err) {
      if (sumEl) sumEl.textContent = '❌ 请求异常：' + (err && err.message ? err.message : err);
      showToast('获取分享链接异常：' + (err && err.message ? err.message : err), true);
    }
  }

  function closeShareLinkModal() {
    const modal = document.getElementById('share-link-modal');
    if (modal) modal.classList.add('hidden');
  }

  async function shareResetLink(kind) {
    const isView = kind === 'view';
    const label = isView ? '仅查看只读链接' : '同步编辑链接';
    if (!window.confirm('确定作废当前的「' + label + '」并生成新链接吗？\n\n所有通过旧链接进入的网页和桌面端访客将被立即踢下线。')) {
      return;
    }
    const ttlEl = document.getElementById(isView ? 'share-view-ttl' : 'share-edit-ttl');
    const ttlHours = ttlEl ? Number(ttlEl.value || 0) : 0;
    try {
      const res = await callCloudShareApi('reset', { kind: isView ? 'view' : 'edit', ttlHours });
      if (!res || !res.ok) {
        showToast('重置链接失败：' + (res && res.message ? res.message : '权限不足'), true);
        return;
      }
      renderShareModalState(res);
      const newUrl = isView ? res.viewUrl : res.editUrl;
      if (newUrl) await copyTextWithFallback(newUrl);
      const kicked = Number(res.kickedCount || 0);
      showToast('🔄 已作废旧「' + label + '」并复制新链接' + (kicked > 0 ? ('（已踢下线 ' + kicked + ' 个旧访客）') : '！'));
    } catch (err) {
      showToast('重置链接异常：' + (err && err.message ? err.message : err), true);
    }
  }

  async function shareToggleLink(kind) {
    const isView = kind === 'view';
    const btn = document.getElementById(isView ? 'btn-share-toggle-view' : 'btn-share-toggle-edit');
    const nextEnabled = btn ? btn.getAttribute('data-next-enabled') === 'true' : false;
    try {
      const res = await callCloudShareApi('toggle', { kind: isView ? 'view' : 'edit', enabled: nextEnabled });
      if (!res || !res.ok) {
        showToast('切换链接状态失败：' + (res && res.message ? res.message : '权限不足'), true);
        return;
      }
      renderShareModalState(res);
      const label = isView ? '仅查看只读链接' : '同步编辑链接';
      const kicked = Number(res.kickedCount || 0);
      showToast(nextEnabled
        ? ('▶️ 已恢复「' + label + '」访问')
        : ('⏸️ 已暂停「' + label + '」访问' + (kicked > 0 ? ('（已断开 ' + kicked + ' 个在线访客）') : '')));
    } catch (err) {
      showToast('切换链接状态异常：' + (err && err.message ? err.message : err), true);
    }
  }

  async function webChangeNickname() {
    if (!IS_WEB_SERVER) return;
    const cur = state.collab.nickname || (window.__WEB_NICKNAME__ || '协作成员');
    const next = window.prompt('请输入您的协作显示昵称（在线同事可见）：', cur);
    if (next === null) return;
    const clean = String(next || '').trim();
    if (!clean) return;
    try {
      const res = await desktopApi('/auth/nickname', { nickname: clean });
      if (!res || !res.ok) {
        showToast('修改昵称失败：' + (res && res.message ? res.message : '请重试'), true);
        return;
      }
      state.collab.nickname = res.nickname || clean;
      window.__WEB_NICKNAME__ = state.collab.nickname;
      try { localStorage.setItem('mht_web_nick', state.collab.nickname); } catch (_e) {}
      syncWebNicknameButton();
      await notifyCollabActivePhone(state.isDrawerOpen && state.drawerPhone ? state.drawerPhone : (state.selectedPhone || ''));
      renderCollabPresenceUi();
      showToast('✅ 协作昵称已更新为：' + state.collab.nickname);
    } catch (err) {
      showToast('修改昵称异常：' + (err && err.message ? err.message : err), true);
    }
  }

  async function openCollabRoomModal() {
    if (IS_WEB_SERVER) {
      return openShareLinkModal();
    }
    const modal = document.getElementById('collab-room-modal');
    if (!modal || state.mode !== 'desktop_exe') return;
    try {
      const res = await desktopApi('/api/collab/config');
      if (res && res.ok) {
        const c = res.config || {};
        const nickEl = document.getElementById('collab-nickname');
        if (nickEl && !nickEl.value) nickEl.value = state.collab.nickname || c.nickname || '';
        const gsUrlEl = document.getElementById('collab-gsheet-url');
        const gsKeyEl = document.getElementById('collab-gsheet-key');
        const lanUrlEl = document.getElementById('collab-lan-url');
        const lanKeyEl = document.getElementById('collab-lan-key');
        if (c.mode === 'gsheet') {
          if (gsUrlEl && !gsUrlEl.value) gsUrlEl.value = c.url || '';
          if (gsKeyEl && !gsKeyEl.value) gsKeyEl.value = c.key || '';
        } else {
          if (lanUrlEl && !lanUrlEl.value) lanUrlEl.value = c.url || '';
          if (lanKeyEl && !lanKeyEl.value) lanKeyEl.value = c.key || '';
        }
        renderLocalHostStatus(res.hostStatus);
      }
    } catch (_e) {}
    renderCollabPresenceUi();
    modal.classList.remove('hidden');
  }

  function closeCollabRoomModal() {
    const modal = document.getElementById('collab-room-modal');
    if (modal) modal.classList.add('hidden');
  }

  async function collabStartLocalHost() {
    if (state.mode !== 'desktop_exe') return;
    const nick = (document.getElementById('collab-nickname').value || '').trim() || '房主';
    try {
      const info = await desktopApi('/api/collab/host-start', {
        port: 0,
        records: state.records,
        persistPath: state.docFilePath || ''
      });
      if (!info || !info.ok) {
        showToast('开启本机协作主机失败：' + (info && info.message ? info.message : '未知错误'), true);
        return;
      }
      renderLocalHostStatus(info);
      const lanUrlEl = document.getElementById('collab-lan-url');
      const lanKeyEl = document.getElementById('collab-lan-key');
      if (lanUrlEl) lanUrlEl.value = info.localUrl || info.primaryUrl || '';
      if (lanKeyEl) lanKeyEl.value = info.roomKey || '';
      await collabJoinLanRoom(info.localUrl || info.primaryUrl, info.roomKey, nick);
      renderCollabPresenceUi();
    } catch (err) {
      showToast('开启本机协作主机异常：' + (err && err.message ? err.message : err), true);
    }
  }

  async function collabStopLocalHost() {
    if (state.mode !== 'desktop_exe') return;
    try {
      await desktopApi('/api/collab/host-stop', {});
      if (state.collab.active && state.collab.mode === 'lan') collabDisconnect(true);
      renderLocalHostStatus({ running: false });
      showToast('已停止本机实时协作主机');
    } catch (_e) {}
  }

  async function collabApplyInviteFromInput() {
    const raw = (document.getElementById('collab-invite-input').value || '').trim();
    const nick = (document.getElementById('collab-nickname').value || '').trim() || '协作成员';
    // Support direct paste of share URL: http(s)://host:port/s/<token>
    const shareMatch = raw.match(/^(https?:\/\/[^/\s]+)\/s\/([A-Za-z0-9_-]{12,})\/?(?:[?#].*)?$/i);
    if (shareMatch) {
      const origin = shareMatch[1];
      const tok = shareMatch[2];
      try {
        const rd = await desktopApi('/api/collab/proxy-share', {
          serverUrl: origin,
          endpoint: 'redeem',
          body: { token: tok, shareUrl: raw }
        });
        if (!rd || !rd.ok || !rd.shareKey) {
          showToast('分享链接无效或已被重置：' + (rd && rd.message ? rd.message : '请联系管理员获取新链接'), true);
          return;
        }
        const srvUrl = rd.serverUrl || origin;
        document.getElementById('collab-lan-url').value = srvUrl;
        document.getElementById('collab-lan-key').value = rd.shareKey;
        switchCollabModalTab('lan');
        const ok = await collabJoinLanRoom(srvUrl, rd.shareKey, nick);
        if (ok) closeCollabRoomModal();
      } catch (err) {
        showToast('解析分享链接失败：' + (err && err.message ? err.message : err), true);
      }
      return;
    }
    const parsed = decodeCollabInviteCode(raw);
    if (!parsed) {
      showToast('格式无效：请粘贴完整的分享链接（http://.../s/...）或 MHT-ROOM- 邀请码', true);
      return;
    }
    let ok = false;
    if (parsed.mode === 'lan') {
      document.getElementById('collab-lan-url').value = parsed.url;
      document.getElementById('collab-lan-key').value = parsed.key;
      switchCollabModalTab('lan');
      ok = await collabJoinLanRoom(parsed.url, parsed.key, nick);
    } else {
      document.getElementById('collab-gsheet-url').value = parsed.url;
      document.getElementById('collab-gsheet-key').value = parsed.key;
      switchCollabModalTab('gsheet');
      ok = await collabJoinGsheetRoom(parsed.url, parsed.key, nick);
    }
    if (ok) closeCollabRoomModal();
  }

  function collabCopyInviteCode(customObj) {
    const target = customObj || state.collab;
    const code = encodeCollabInviteCode(target);
    if (!code) { showToast('请先填写房间链接后再生成邀请码', true); return; }
    const disp = document.getElementById('collab-invite-display');
    if (disp) {
      disp.textContent = '房间邀请码：' + code;
      disp.classList.remove('hidden');
    }
    if (navigator.clipboard && typeof navigator.clipboard.writeText === 'function') {
      navigator.clipboard.writeText(code).then(() => {
        showToast('📋 已复制协作邀请码，直接发给同事粘贴即可一键加入！');
      }).catch(() => {
        showToast('已生成邀请码（请从上方蓝色文字手动复制）');
      });
    } else {
      showToast('已生成邀请码（请从上方蓝色文字手动复制）');
    }
  }

  /* =========================================================================
   * 12E. v4 XMind Pro Engines: Atomic Reparent, Multi-Select Bar,
   *      Cut/Paste Branches (M5), Custom Context Menu (M3) & Arrow Nav (M6)
   * ========================================================================= */
  async function reparentBranches(rootPhones, targetKey, targetIsRoot) {
    if (!guardWritable('拖拽改上级')) return false;
    if (state.isSaving || !state.metrics) return false;
    const pruned = pruneSubtreeRoots(rootPhones);
    if (pruned.length === 0) return false;

    const validTarget = targetIsRoot
      ? !!state.metrics.byRoot[targetKey]
      : !!state.metrics.byPhone[targetKey];
    if (!validTarget) return false;

    const newParent = (targetIsRoot && targetKey === UNASSIGNED_ROOT) ? '' : String(targetKey || '');
    const subtreeSet = collectSubtreePhones(pruned);
    if (!targetIsRoot && subtreeSet.has(newParent)) {
      showToast('🚫 不能连接到自身或下级分支，已拦截环路', true);
      return false;
    }

    const prevSnapshot = state.records.map(cloneRecord);
    const cloned = state.records.map(cloneRecord);
    const upserts = [];
    for (const rp of pruned) {
      const rec = cloned.find((r) => r.phone === rp);
      if (!rec) continue;
      if ((rec.parent || '') === newParent) continue;
      if (wouldCreateCycleLocal(cloned, rp, newParent)) {
        showToast('🚫 检测到层级环路，已阻止将 ' + rp + ' 挂接到 ' + (newParent || UNASSIGNED_ROOT), true);
        return false;
      }
      rec.parent = newParent;
      upserts.push(cloneRecord(rec));
    }
    if (upserts.length === 0) {
      showToast('目标已是当前直属上级，无需移动');
      return false;
    }

    const targetLabel = newParent || UNASSIGNED_ROOT;
    const opLabel = upserts.length === 1
      ? ('改上级 ' + upserts[0].phone + ' → ' + targetLabel)
      : ('批量改上级 ' + upserts.length + ' 支 → ' + targetLabel);

    if (state.mode === 'apps_script' && getGasRun()) {
      state.isSaving = true;
      state.mutationEpoch++;
      try {
        const res = await callGas('restorePatch', { upsertRecords: upserts, deletePhones: [], opLabel });
        if (!res || !res.ok) {
          showToast('改上级失败：' + (res && res.message ? res.message : '未知错误'), true);
          return false;
        }
        applyServerRecords(res.records, res.version);
        pushUndoEntry(opLabel, prevSnapshot, state.records, upserts[0].phone, upserts[0].phone);
      } catch (err) {
        showToast('改上级异常：' + (err && err.message ? err.message : err), true);
        return false;
      } finally {
        state.isSaving = false;
        state.mutationEpoch++;
      }
    } else {
      if (state.mode === 'desktop_exe' && state.collab.active) {
        state.isSaving = true;
        try {
          const res = await collabDispatchMutation('restorePatch', { upsertRecords: upserts, deletePhones: [], opLabel });
          if (!res || !res.ok) {
            showToast('实时同步改上级失败：' + (res && res.message ? res.message : '未知错误'), true);
            return false;
          }
          if (res.version) state.collab.version = Number(res.version) || state.collab.version;
        } catch (err) {
          showToast('实时同步改上级异常：' + (err && err.message ? err.message : err), true);
          return false;
        } finally {
          state.isSaving = false;
        }
      }
      applyLocalPatch(upserts, []);
      pushUndoEntry(opLabel, prevSnapshot, state.records, upserts[0].phone, upserts[0].phone);
      saveArtifactLocalStorage();
      recomputeAndRenderAll();
    }

    // Clear cut clipboard if moved roots matched
    if (state.cutBranchPhones && state.cutBranchPhones.length > 0) {
      state.cutBranchPhones = [];
      updateCutClipboardBar();
    }
    // Expand target & ancestors so moved branch lands visibly
    if (targetIsRoot) {
      state.expandedSet.add(targetKey);
    } else if (state.metrics && state.metrics.byPhone[targetKey]) {
      const tm = state.metrics.byPhone[targetKey];
      state.expandedSet.add(tm.topAgency);
      for (const ap of getAncestorPhones(targetKey)) state.expandedSet.add(ap);
      state.expandedSet.add(targetKey);
    }
    const leadPhone = upserts[0].phone;
    state.selectedPhone = leadPhone;
    state.selectedKey = leadPhone;
    state.selectedIsRoot = false;
    if (state.metrics && state.metrics.byPhone[leadPhone]) {
      const lm = state.metrics.byPhone[leadPhone];
      state.highlightedLineage = new Set([lm.topAgency, ...getAncestorPhones(leadPhone), leadPhone]);
    }
    flashRemotePhones(upserts.map((u) => u.phone).concat(targetIsRoot ? [] : [targetKey]));
    if (state.activeView === 'tree') renderTreeSvg(true);

    let rollupStr = '';
    if (!targetIsRoot && state.metrics && state.metrics.byPhone[targetKey]) {
      const tm = state.metrics.byPhone[targetKey];
      rollupStr = ' · 新上级团队 ' + tm.teamSize + '人 / 现金流 ' + fmtSignedMoney(tm._teamCashflowBig);
    } else if (targetIsRoot && state.metrics && state.metrics.byRoot[targetKey]) {
      const rm = state.metrics.byRoot[targetKey];
      rollupStr = ' · 代理线团队 ' + rm.teamSize + '人 / 现金流 ' + fmtRootSigned(rm.teamCashflow);
    }
    showToast('✅ 已将 ' + upserts.length + ' 个分支（共 ' + subtreeSet.size + ' 人）连接为 ' + targetLabel + ' 下级' + rollupStr + '（Ctrl+Z 可一键还原）');
    focusCanvasViewport();
    return true;
  }

  function updateMultiSelectBar() {
    const bar = document.getElementById('multi-select-bar');
    const sumEl = document.getElementById('multi-select-summary');
    if (!bar || !sumEl) return;
    const count = state.multiSelectedPhones ? state.multiSelectedPhones.size : 0;
    if (count === 0) {
      bar.classList.add('hidden');
      return;
    }
    const roots = pruneSubtreeRoots(Array.from(state.multiSelectedPhones));
    const subSize = collectSubtreePhones(roots).size;
    sumEl.textContent = '已框选 ' + count + ' 个节点（' + roots.length + ' 支独立分支 · 含下级共 ' + subSize + ' 人）';
    bar.classList.remove('hidden');
  }

  function clearMultiSelection(reRender) {
    if (!state.multiSelectedPhones || state.multiSelectedPhones.size === 0) return;
    state.multiSelectedPhones.clear();
    updateMultiSelectBar();
    if (reRender && state.activeView === 'tree') renderTreeSvg(false);
  }

  function updateCutClipboardBar() {
    const bar = document.getElementById('cut-clipboard-bar');
    const txt = document.getElementById('cut-clipboard-text');
    if (!bar || !txt) return;
    const roots = state.cutBranchPhones || [];
    if (roots.length === 0) {
      bar.classList.add('hidden');
      return;
    }
    const total = collectSubtreePhones(roots).size;
    txt.textContent = '✂️ 已剪切 ' + roots.length + ' 个分支（共 ' + total + ' 人）';
    bar.classList.remove('hidden');
  }

  function startCutBranches(phones) {
    const roots = pruneSubtreeRoots(phones);
    if (roots.length === 0) {
      showToast('请先选中至少一个会员分支再剪切');
      return false;
    }
    state.cutBranchPhones = roots;
    updateCutClipboardBar();
    if (state.activeView === 'tree') renderTreeSvg(false);
    const total = collectSubtreePhones(roots).size;
    showToast('✂️ 已剪切 ' + roots.length + ' 个分支（共 ' + total + ' 人），选中或搜索目标上级后按 Ctrl+V 粘贴');
    return true;
  }

  function clearCutBranches(silent) {
    if (!state.cutBranchPhones || state.cutBranchPhones.length === 0) return;
    state.cutBranchPhones = [];
    updateCutClipboardBar();
    if (state.activeView === 'tree') renderTreeSvg(false);
    if (!silent) showToast('已取消剪切分支');
  }

  async function pasteCutBranchesTo(targetKey, targetIsRoot) {
    if (!state.cutBranchPhones || state.cutBranchPhones.length === 0) return false;
    return reparentBranches(state.cutBranchPhones.slice(), targetKey, !!targetIsRoot);
  }

  function ensureNodeVisibleInViewport(node) {
    if (!node) return;
    const svg = document.getElementById('tree-svg');
    if (!svg) return;
    const rect = svg.getBoundingClientRect();
    const vw = rect.width || 1100;
    const vh = rect.height || 640;
    const k = state.viewport.scale;
    const sx = state.viewport.tx + node.x * k;
    const sy = state.viewport.ty + node.y * k;
    const ex = sx + node.w * k;
    const ey = sy + node.h * k;
    const margin = 56;
    let changed = false;
    if (sx < margin) { state.viewport.tx += (margin - sx); changed = true; }
    else if (ex > vw - margin) { state.viewport.tx -= (ex - (vw - margin)); changed = true; }
    if (sy < margin) { state.viewport.ty += (margin - sy); changed = true; }
    else if (ey > vh - margin) { state.viewport.ty -= (ey - (vh - margin)); changed = true; }
    if (changed) {
      applyViewportTransformOnly();
      scheduleCullIfNeeded();
    }
  }

  function selectCardPure(key, isRoot) {
    if (!state.metrics) return;
    if (isRoot) {
      if (!state.metrics.byRoot[key]) return;
      state.selectedKey = key;
      state.selectedIsRoot = true;
      state.selectedPhone = null;
      state.highlightedLineage = new Set([key]);
    } else {
      if (!state.metrics.byPhone[key]) return;
      const m = state.metrics.byPhone[key];
      state.selectedKey = key;
      state.selectedIsRoot = false;
      state.selectedPhone = key;
      state.highlightedLineage = new Set([m.topAgency, ...getAncestorPhones(key), key]);
      if (state.isDrawerOpen && state.drawerMode === 'edit' && !state.isDrawerDirty) {
        openEditDrawer(key, { preserveSelection: true });
      }
    }
    renderTreeSvg(false);
    const placed = state.lastLayout && state.lastLayout.nodes.find((n) => !!n.isRoot === !!isRoot && !n.isDraft && n.key === key);
    if (placed) ensureNodeVisibleInViewport(placed);
  }

  function navigateTreeByArrow(dir) {
    const m = state.metrics;
    if (!m || state.activeView !== 'tree') return;
    let curKey = state.selectedKey || state.selectedPhone;
    let curIsRoot = state.selectedIsRoot;

    if (!curKey) {
      const firstRoot = m.roots && m.roots[0];
      if (firstRoot) selectCardPure(firstRoot.rootName, true);
      return;
    }

    if (dir === 'ArrowLeft') {
      if (curIsRoot) return;
      const xm = m.byPhone[curKey];
      if (!xm) return;
      if (xm.parent && m.byPhone[xm.parent]) {
        selectCardPure(xm.parent, false);
      } else if (m.byRoot[xm.topAgency]) {
        selectCardPure(xm.topAgency, true);
      }
      return;
    }

    if (dir === 'ArrowRight') {
      const kids = curIsRoot ? (m.rootChildren[curKey] || []) : (m.childrenByPhone[curKey] || []);
      if (kids.length === 0) return;
      if (!state.expandedSet.has(curKey)) {
        state.expandedSet.add(curKey);
        renderTreeSvg(true);
      }
      selectCardPure(kids[0], false);
      return;
    }

    if (dir === 'ArrowUp' || dir === 'ArrowDown') {
      const delta = dir === 'ArrowUp' ? -1 : 1;
      if (curIsRoot) {
        const list = (state.agencyFilter !== 'ALL' && m.byRoot[state.agencyFilter])
          ? [m.byRoot[state.agencyFilter].rootName]
          : m.roots.map((r) => r.rootName);
        const idx = list.indexOf(curKey);
        if (idx >= 0 && list[idx + delta]) selectCardPure(list[idx + delta], true);
      } else {
        const xm = m.byPhone[curKey];
        if (!xm) return;
        const sibs = (xm.parent && m.byPhone[xm.parent])
          ? (m.childrenByPhone[xm.parent] || [])
          : (m.rootChildren[xm.topAgency] || []);
        const idx = sibs.indexOf(curKey);
        if (idx >= 0 && sibs[idx + delta]) selectCardPure(sibs[idx + delta], false);
      }
    }
  }

  /* M3: Custom Right-Click Context Menu (Zero native browser menu) */
  function closeCanvasContextMenu() {
    const menu = document.getElementById('canvas-context-menu');
    if (menu) menu.classList.add('hidden');
    state.ctxMenuTarget = null;
  }

  function openCanvasContextMenu(clientX, clientY, targetInfo) {
    const menu = document.getElementById('canvas-context-menu');
    if (!menu) return;
    state.ctxMenuTarget = targetInfo || { kind: 'blank' };
    const t = state.ctxMenuTarget;
    const hasCut = Array.isArray(state.cutBranchPhones) && state.cutBranchPhones.length > 0;
    const rows = [];

    if (t.kind === 'member' && state.metrics && state.metrics.byPhone[t.phone]) {
      const xm = state.metrics.byPhone[t.phone];
      const ri = getNodeRegionInfo(xm.note);
      const nonReg = getNonRegionTags(xm.note);
      const activeSet = new Set(nonReg.map((x) => x.label));
      const targets = (state.multiSelectedPhones.has(t.phone) && state.multiSelectedPhones.size > 1)
        ? Array.from(state.multiSelectedPhones)
        : [t.phone];
      const batchNote = targets.length > 1 ? (' (' + targets.length + '人)') : '';

      rows.push('<div class="px-2.5 py-1 text-xs font-bold text-prim truncate">' + escHtml(xm.name ? (xm.name + ' · ' + xm.phone) : xm.phone) + ' [L' + xm.depth + ']</div>');
      rows.push('<div class="ctx-menu-sep"></div>');
      if (isReadOnlySession()) {
        rows.push('<button type="button" class="ctx-menu-item" data-ctx-action="open-drawer"><span>📄 查看右侧完整详情</span><span class="ctx-kbd">只读</span></button>');
        rows.push('<button type="button" class="ctx-menu-item" data-ctx-action="focus-subtree"><span>' + (state.focusRootPhone === t.phone ? '✕ 退出聚焦子团队' : '🎯 聚焦此子团队') + '</span><span class="ctx-kbd">Ctrl+Enter</span></button>');
        if (xm.directCount > 0) {
          rows.push('<button type="button" class="ctx-menu-item" data-ctx-action="toggle-expand"><span>' + (state.expandedSet.has(t.phone) ? '⊟ 折叠下级分支' : '⊞ 展开下级分支') + '</span><span class="ctx-kbd">Space</span></button>');
        }
        menu.innerHTML = rows.join('');
        menu.classList.remove('hidden');
        const mw = menu.offsetWidth || 220;
        const mh = menu.offsetHeight || 120;
        menu.style.left = Math.max(8, Math.min(clientX, window.innerWidth - mw - 12)) + 'px';
        menu.style.top = Math.max(8, Math.min(clientY, window.innerHeight - mh - 12)) + 'px';
        return;
      }
      rows.push('<button type="button" class="ctx-menu-item" data-ctx-action="inline-edit"><span>✏️ 原位编辑信息</span><span class="ctx-kbd">双击</span></button>');
      rows.push('<button type="button" class="ctx-menu-item" data-ctx-action="open-drawer"><span>📄 打开右侧完整抽屉</span><span class="ctx-kbd">F2</span></button>');
      rows.push('<button type="button" class="ctx-menu-item" data-ctx-action="add-child"><span>＋ 新增直推下级</span><span class="ctx-kbd">Tab</span></button>');
      rows.push('<button type="button" class="ctx-menu-item" data-ctx-action="add-sibling"><span>＋ 新增同级卡片</span><span class="ctx-kbd">Enter</span></button>');
      rows.push('<div class="ctx-menu-sep"></div>');
      rows.push('<button type="button" class="ctx-menu-item" data-ctx-action="focus-subtree"><span>' + (state.focusRootPhone === t.phone ? '✕ 退出聚焦子团队' : '🎯 聚焦此子团队') + '</span><span class="ctx-kbd">Ctrl+Enter</span></button>');
      if (xm.directCount > 0) {
        rows.push('<button type="button" class="ctx-menu-item" data-ctx-action="toggle-expand"><span>' + (state.expandedSet.has(t.phone) ? '⊟ 折叠下级分支' : '⊞ 展开下级分支') + '</span><span class="ctx-kbd">Space</span></button>');
      }
      rows.push('<button type="button" class="ctx-menu-item" data-ctx-action="cut-branch"><span>✂️ 剪切分支' + batchNote + '</span><span class="ctx-kbd">Ctrl+X</span></button>');
      if (hasCut) {
        rows.push('<button type="button" class="ctx-menu-item text-pos font-bold" data-ctx-action="paste-branch"><span>📋 粘贴已剪切的 ' + state.cutBranchPhones.length + ' 支至此下级</span><span class="ctx-kbd">Ctrl+V</span></button>');
      }
      rows.push('<div class="ctx-menu-sep"></div>');
      // Inline region correction + 📌 anti-VPN lock
      rows.push('<div class="px-2 py-1 space-y-1">' +
        '<div class="text-xs font-semibold text-muted">📍 校正并锁定地区' + batchNote + '（防VPN覆盖）</div>' +
        '<div class="flex items-center gap-1">' +
          '<input type="text" id="ctx-region-input" class="ie-inp flex-1" placeholder="如 江苏·南京" value="' + escHtml(ri.region || '') + '" />' +
          '<button type="button" class="pill-btn btn-primary" style="padding:2px 7px;font-size:11px" data-ctx-action="lock-region">📌锁定</button>' +
        '</div>' +
      '</div>');
      // Quick colored tag chips + free custom tag creator
      const presetHtml = PRESET_TAGS.map((pt) => {
        const sp = getTagColorSpec(pt.color);
        const on = activeSet.has(pt.label);
        return '<button type="button" class="tag-chip cursor-pointer" data-ctx-preset-label="' + escHtml(pt.label) + '" data-ctx-preset-color="' + escHtml(pt.color) + '" style="background:' + (on ? sp.fg : sp.bg) + ';border-color:' + sp.border + ';color:' + (on ? '#ffffff' : sp.fg) + '">' + (on ? '✓ ' : '＋') + escHtml(pt.label) + '</button>';
      }).join('');
      const dotsHtml = TAG_COLORS.map((c) =>
        '<button type="button" class="tag-color-dot" data-ctx-color="' + c.key + '" data-selected="' + (state.ctxTagColor === c.key ? 'true' : 'false') + '" style="background:' + c.fg + '" title="' + escHtml(c.name) + '"></button>'
      ).join('');
      rows.push('<div class="px-2 py-1 space-y-1">' +
        '<div class="text-xs font-semibold text-muted">🏷️ 快捷/自定义标签' + batchNote + '</div>' +
        '<div class="flex flex-wrap gap-1">' + presetHtml + '</div>' +
        '<div class="flex items-center gap-1 pt-0.5">' +
          '<div class="flex items-center gap-1">' + dotsHtml + '</div>' +
        '</div>' +
        '<div class="flex items-center gap-1">' +
          '<input type="text" id="ctx-custom-tag-input" class="ie-inp flex-1" placeholder="输入自定义标签回车" />' +
          '<button type="button" class="pill-btn" style="padding:2px 7px;font-size:11px" data-ctx-action="add-custom-tag">＋贴标</button>' +
        '</div>' +
      '</div>');
      rows.push('<div class="ctx-menu-sep"></div>');
      rows.push('<button type="button" class="ctx-menu-item" data-ctx-action="export-png"><span>📸 导出此团队高清 PNG</span><span class="ctx-kbd"></span></button>');
      rows.push('<button type="button" class="ctx-menu-item danger" data-ctx-action="delete-node"><span>🗑️ 删除节点 / 分支' + batchNote + '</span><span class="ctx-kbd">Backspace</span></button>');
    } else if (t.kind === 'root' && state.metrics && state.metrics.byRoot[t.rootName]) {
      const rm = state.metrics.byRoot[t.rootName];
      rows.push('<div class="px-2.5 py-1 text-xs font-bold text-prim truncate">🏢 ' + escHtml(rm.rootName) + '（' + rm.teamSize + '人）</div>');
      rows.push('<div class="ctx-menu-sep"></div>');
      rows.push('<button type="button" class="ctx-menu-item" data-ctx-action="add-child"><span>＋ 新增 L1 直推会员</span><span class="ctx-kbd">Tab</span></button>');
      if (hasCut) {
        rows.push('<button type="button" class="ctx-menu-item text-pos font-bold" data-ctx-action="paste-branch"><span>📋 粘贴已剪切分支到此代理线</span><span class="ctx-kbd">Ctrl+V</span></button>');
      }
      rows.push('<button type="button" class="ctx-menu-item" data-ctx-action="toggle-expand"><span>' + (state.expandedSet.has(t.rootName) ? '⊟ 折叠代理线' : '⊞ 展开代理线') + '</span><span class="ctx-kbd">Space</span></button>');
      rows.push('<button type="button" class="ctx-menu-item" data-ctx-action="export-png"><span>📸 导出此代理线高清 PNG</span><span class="ctx-kbd"></span></button>');
    } else {
      rows.push('<button type="button" class="ctx-menu-item" data-ctx-action="add-member"><span>＋ 新增会员</span><span class="ctx-kbd"></span></button>');
      rows.push('<button type="button" class="ctx-menu-item" data-ctx-action="fit-view"><span>⊡ 全貌总览</span><span class="ctx-kbd"></span></button>');
      rows.push('<button type="button" class="ctx-menu-item" data-ctx-action="expand-all"><span>⊞ 全展开层级</span><span class="ctx-kbd"></span></button>');
      rows.push('<button type="button" class="ctx-menu-item" data-ctx-action="back-roots"><span>⇤ 折叠回顶层代理</span><span class="ctx-kbd"></span></button>');
      rows.push('<div class="ctx-menu-sep"></div>');
      rows.push('<button type="button" class="ctx-menu-item" data-ctx-action="toggle-rainbow"><span>🌈 ' + (state.rainbowBranches ? '关闭' : '开启') + '彩虹分支配色</span><span class="ctx-kbd"></span></button>');
      rows.push('<button type="button" class="ctx-menu-item" data-ctx-action="toggle-minimap"><span>🧭 ' + (state.minimapOpen ? '收起' : '展开') + '全景导航小地图</span><span class="ctx-kbd"></span></button>');
      rows.push('<button type="button" class="ctx-menu-item" data-ctx-action="export-png"><span>📸 导出高清 PNG</span><span class="ctx-kbd"></span></button>');
    }

    menu.innerHTML = rows.join('');
    menu.classList.remove('hidden');

    const mw = menu.offsetWidth || 245;
    const mh = menu.offsetHeight || 280;
    const left = Math.max(8, Math.min(window.innerWidth - mw - 8, clientX));
    const top = Math.max(8, Math.min(window.innerHeight - mh - 8, clientY));
    menu.style.left = Math.round(left) + 'px';
    menu.style.top = Math.round(top) + 'px';
  }

  /* =========================================================================
   * 13. Event Wiring (v4 4-State XMind Pointer Machine, Pan/Zoom, Clicks, Modals)
   * ========================================================================= */
  function wireSvgPanZoomAndClicks() {
    const svg = document.getElementById('tree-svg');
    if (!svg) return;

    // Suppress native browser right-click menu on canvas ALWAYS so right-drag pan & custom menu never conflict
    svg.addEventListener('contextmenu', (e) => {
      e.preventDefault();
    });

    let mode = 'IDLE'; // 'IDLE' | 'PANNING' | 'MARQUEE_ARMED' | 'MARQUEE_SELECTING' | 'NODE_ARMED' | 'NODE_DRAGGING'
    let pointerId = null;
    let button = -1;
    let startX = 0, startY = 0;
    let lastClientX = 0, lastClientY = 0;
    let origTx = 0, origTy = 0;
    let panMoved = false;
    let suppressNextClick = false;
    let rightTargetInfo = null;
    let marqueeAdditive = false;
    let marqueeBaseSet = null;
    let marqueeStartWorld = null;
    let armedPhone = null;
    let holdTimer = null;
    let dragRoots = [];
    let dragSubtreeSet = null;
    let currentDropTarget = null;
    let edgePanRaf = 0;

    function clientToWorld(cx, cy) {
      const rect = svg.getBoundingClientRect();
      const sx = cx - rect.left;
      const sy = cy - rect.top;
      return {
        x: (sx - state.viewport.tx) / state.viewport.scale,
        y: (sy - state.viewport.ty) / state.viewport.scale,
        sx,
        sy,
        vw: rect.width || 1200,
        vh: rect.height || 700
      };
    }

    function clearInteractionLayer() {
      const layer = document.getElementById('tree-interaction-layer');
      if (layer) layer.innerHTML = '';
    }

    function stopEdgeAutoPan() {
      if (edgePanRaf) {
        window.cancelAnimationFrame(edgePanRaf);
        edgePanRaf = 0;
      }
    }

    function setSourceDimmed(subtreeSet, on) {
      if (!subtreeSet) return;
      const nodesLayer = document.getElementById('tree-nodes-layer');
      if (!nodesLayer) return;
      nodesLayer.querySelectorAll('[data-node-phone]').forEach((el) => {
        const ph = el.getAttribute('data-node-phone');
        if (subtreeSet.has(ph)) el.classList.toggle('drag-source-dimmed', !!on);
      });
    }

    function findDropTarget(wx, wy, roots, subtreeSet) {
      if (!state.lastLayout || !state.lastLayout.nodes) return null;
      let best = null;
      let bestScore = Infinity;
      const trailZoneW = Math.max(150, 110 / Math.max(state.viewport.scale, 0.35));

      for (const n of state.lastLayout.nodes) {
        if (n.isDraft) continue;
        const padY = 14;
        if (wy < n.y - padY || wy > n.y + n.h + padY) continue;
        if (wx < n.x - 10 || wx > n.x + n.w + trailZoneW) continue;

        const cy = n.y + n.h / 2;
        const dy = Math.abs(wy - cy);
        const rightEdge = n.x + n.w;
        // Prefer cards where cursor is directly over the card OR in the right-side trailing zone ("放在分支后面一点")
        const dx = wx < n.x ? (n.x - wx) : (wx > rightEdge ? (wx - rightEdge) * 0.45 : 0);
        const score = dy * 2.1 + dx;
        if (score < bestScore) {
          bestScore = score;
          best = n;
        }
      }
      if (!best) return null;

      if (!best.isRoot && subtreeSet && subtreeSet.has(best.key)) {
        return { node: best, valid: false, reason: '🚫 不能连接到自身或下级' };
      }
      const proposedParent = (best.isRoot && best.key === UNASSIGNED_ROOT) ? '' : best.key;
      const allSameParent = roots.every((rp) => {
        const r = state.records.find((x) => x.phone === rp);
        return r && (r.parent || '') === proposedParent;
      });
      if (allSameParent) {
        return { node: best, valid: false, isSameParent: true, reason: '已是当前直属上级' };
      }
      return { node: best, valid: true };
    }

    function renderNodeDragOverlay(wx, wy) {
      const layer = document.getElementById('tree-interaction-layer');
      if (!layer) return;
      layer.innerHTML = '';

      currentDropTarget = findDropTarget(wx, wy, dragRoots, dragSubtreeSet);

      if (currentDropTarget && currentDropTarget.node) {
        const tn = currentDropTarget.node;
        const valid = currentDropTarget.valid;
        const sameP = !!currentDropTarget.isSameParent;
        if (valid) {
          const strokeCol = '#10b981';
          layer.appendChild(svgEl('rect', {
            x: tn.x - 3, y: tn.y - 3, width: tn.w + 6, height: tn.h + 6, rx: 10,
            fill: strokeCol, 'fill-opacity': '0.10',
            stroke: strokeCol, 'stroke-width': 2.6
          }));
          const px1 = tn.x + tn.w;
          const py1 = tn.y + tn.h / 2;
          const gx = px1 + 48;
          const gy = py1 - 17;
          const gw = 156;
          const gh = 34;
          const mx = px1 + 22;
          layer.appendChild(svgEl('path', {
            d: 'M ' + px1 + ' ' + py1 + ' C ' + mx + ' ' + py1 + ', ' + mx + ' ' + py1 + ', ' + gx + ' ' + py1,
            fill: 'none', stroke: strokeCol, 'stroke-width': 2.6, 'stroke-dasharray': '5,3'
          }));
          const previewG = svgEl('g', { 'data-testid': 'drop-preview-valid', transform: 'translate(' + gx + ',' + gy + ')' });
          previewG.appendChild(svgEl('rect', {
            x: 0, y: 0, width: gw, height: gh, rx: 8,
            fill: '#ecfdf5', stroke: strokeCol, 'stroke-width': 2, 'stroke-dasharray': '5,3'
          }));
          previewG.appendChild(svgEl('text', {
            x: gw / 2, y: 21, 'text-anchor': 'middle', 'font-size': 12, 'font-weight': 700, fill: '#047857'
          }, '↳ 松开连接为下级'));
          layer.appendChild(previewG);
        } else if (!sameP) {
          const errCol = '#ef4444';
          layer.appendChild(svgEl('rect', {
            x: tn.x - 3, y: tn.y - 3, width: tn.w + 6, height: tn.h + 6, rx: 10,
            fill: errCol, 'fill-opacity': '0.12',
            stroke: errCol, 'stroke-width': 2.5, 'stroke-dasharray': '5,3'
          }));
          const badG = svgEl('g', { 'data-testid': 'drop-preview-invalid', transform: 'translate(' + (tn.x + tn.w + 12) + ',' + (tn.y + tn.h / 2 - 15) + ')' });
          badG.appendChild(svgEl('rect', {
            x: 0, y: 0, width: 174, height: 30, rx: 7,
            fill: '#fef2f2', stroke: errCol, 'stroke-width': 1.8
          }));
          badG.appendChild(svgEl('text', {
            x: 87, y: 19, 'text-anchor': 'middle', 'font-size': 11.5, 'font-weight': 700, fill: '#b91c1c'
          }, currentDropTarget.reason || '🚫 禁止循环连接'));
          layer.appendChild(badG);
        }
      }

      // Floating drag ghost pill following cursor
      const leadM = state.metrics && state.metrics.byPhone[dragRoots[0]];
      const subTotal = dragSubtreeSet ? dragSubtreeSet.size : dragRoots.length;
      const ghostLabel = dragRoots.length > 1
        ? ('📦 移动 ' + dragRoots.length + ' 支分支 (共 ' + subTotal + '人)')
        : ('🌿 ' + (leadM && leadM.name ? (leadM.name + '·' + dragRoots[0].slice(-4)) : dragRoots[0]) + (subTotal > 1 ? (' (整支 ' + subTotal + '人)') : ''));
      const ghostW = Math.max(150, Math.min(260, measureSvgTextPx(ghostLabel, 12, 700) + 28));
      const ghostG = svgEl('g', {
        'data-testid': 'drag-ghost',
        transform: 'translate(' + (wx + 14) + ',' + (wy + 22) + ')',
        opacity: '0.94'
      });
      ghostG.appendChild(svgEl('rect', {
        x: 0, y: 0, width: ghostW, height: 34, rx: 9,
        fill: '#ffffff', stroke: '#2563eb', 'stroke-width': 2.2
      }));
      ghostG.appendChild(svgEl('text', {
        x: 12, y: 21, 'font-size': 12, 'font-weight': 700, fill: '#1d4ed8'
      }, ghostLabel));
      layer.appendChild(ghostG);
    }

    function tickEdgeAutoPan() {
      if (mode !== 'NODE_DRAGGING') { edgePanRaf = 0; return; }
      const rect = svg.getBoundingClientRect();
      const sx = lastClientX - rect.left;
      const sy = lastClientY - rect.top;
      const edge = 48;
      let vx = 0, vy = 0;
      if (sx < edge) vx = ((edge - sx) / edge) * 14;
      else if (sx > rect.width - edge) vx = -((sx - (rect.width - edge)) / edge) * 14;
      if (sy < edge) vy = ((edge - sy) / edge) * 14;
      else if (sy > rect.height - edge) vy = -((sy - (rect.height - edge)) / edge) * 14;
      if (vx !== 0 || vy !== 0) {
        state.viewport.tx += vx;
        state.viewport.ty += vy;
        applyViewportTransformOnly();
        scheduleCullIfNeeded();
        const w = clientToWorld(lastClientX, lastClientY);
        renderNodeDragOverlay(w.x, w.y);
      }
      edgePanRaf = window.requestAnimationFrame(tickEdgeAutoPan);
    }

    function activateNodeDragging() {
      if (mode !== 'NODE_ARMED' || !armedPhone) return;
      if (holdTimer) { window.clearTimeout(holdTimer); holdTimer = null; }
      mode = 'NODE_DRAGGING';
      suppressNextClick = true;
      closeCanvasContextMenu();
      if (state.inlineEdit) closeInlineCardEditor(true);

      const candidates = (state.multiSelectedPhones && state.multiSelectedPhones.has(armedPhone) && state.multiSelectedPhones.size > 1)
        ? Array.from(state.multiSelectedPhones)
        : [armedPhone];
      dragRoots = pruneSubtreeRoots(candidates);
      dragSubtreeSet = collectSubtreePhones(dragRoots);
      state.dragSession = { roots: dragRoots.slice(), active: true };

      svg.classList.add('dragging-node');
      try { if (pointerId !== null) svg.setPointerCapture(pointerId); } catch (_e) {}
      setSourceDimmed(dragSubtreeSet, true);
      const w = clientToWorld(lastClientX, lastClientY);
      renderNodeDragOverlay(w.x, w.y);
      if (!edgePanRaf) edgePanRaf = window.requestAnimationFrame(tickEdgeAutoPan);
    }

    function cancelActivePointerOp() {
      if (holdTimer) { window.clearTimeout(holdTimer); holdTimer = null; }
      stopEdgeAutoPan();
      setSourceDimmed(dragSubtreeSet, false);
      clearInteractionLayer();
      svg.classList.remove('panning', 'marquee-selecting', 'dragging-node', 'dragging');
      try { if (pointerId !== null) svg.releasePointerCapture(pointerId); } catch (_e) {}
      mode = 'IDLE';
      pointerId = null;
      button = -1;
      armedPhone = null;
      dragRoots = [];
      dragSubtreeSet = null;
      currentDropTarget = null;
      state.dragSession = null;
    }

    // Expose cancel callback for Esc key
    svg.__cancelDrag = cancelActivePointerOp;

    function updateMarqueeSelectionLive(curW) {
      const layer = document.getElementById('tree-interaction-layer');
      if (!layer || !marqueeStartWorld) return;
      const x1 = Math.min(marqueeStartWorld.x, curW.x);
      const y1 = Math.min(marqueeStartWorld.y, curW.y);
      const x2 = Math.max(marqueeStartWorld.x, curW.x);
      const y2 = Math.max(marqueeStartWorld.y, curW.y);

      layer.innerHTML = '';
      layer.appendChild(svgEl('rect', {
        'data-testid': 'marquee-rect',
        x: x1, y: y1, width: Math.max(2, x2 - x1), height: Math.max(2, y2 - y1), rx: 4,
        fill: '#2563eb', 'fill-opacity': '0.12',
        stroke: '#2563eb', 'stroke-width': 1.6 / Math.max(state.viewport.scale, 0.2),
        'stroke-dasharray': (5 / Math.max(state.viewport.scale, 0.2)).toFixed(1) + ',' + (3 / Math.max(state.viewport.scale, 0.2)).toFixed(1)
      }));

      const nextSet = new Set(marqueeAdditive && marqueeBaseSet ? marqueeBaseSet : []);
      if (state.lastLayout && state.lastLayout.nodes) {
        for (const n of state.lastLayout.nodes) {
          if (n.isRoot || n.isDraft) continue;
          const overlap = !(n.x + n.w < x1 || n.x > x2 || n.y + n.h < y1 || n.y > y2);
          if (overlap) nextSet.add(n.key);
        }
      }
      state.multiSelectedPhones = nextSet;
      // Fast 60fps direct attribute toggle on rendered cards
      const nodesLayer = document.getElementById('tree-nodes-layer');
      if (nodesLayer) {
        nodesLayer.querySelectorAll('[data-node-phone]').forEach((el) => {
          const ph = el.getAttribute('data-node-phone');
          const hit = nextSet.has(ph);
          el.setAttribute('data-multi-selected', hit ? 'true' : 'false');
          el.setAttribute('data-selected', (hit || state.selectedPhone === ph) ? 'true' : 'false');
        });
      }
      updateMultiSelectBar();
    }

    svg.addEventListener('pointerdown', (e) => {
      if (mode === 'NODE_DRAGGING' && e.button === 2) {
        // Right-click during drag cancels drag immediately
        e.preventDefault();
        cancelActivePointerOp();
        showToast('已取消拖动');
        return;
      }

      lastClientX = e.clientX;
      lastClientY = e.clientY;
      startX = e.clientX;
      startY = e.clientY;
      pointerId = e.pointerId;
      button = e.button;

      // State 1: Right-click (2), Middle-click (1), or Touch -> PANNING (with short right-click menu fallback)
      if (e.button === 2 || e.button === 1 || e.pointerType !== 'mouse') {
        mode = 'PANNING';
        panMoved = false;
        origTx = state.viewport.tx;
        origTy = state.viewport.ty;
        if (e.button === 2) {
          const cardEl = e.target.closest('[data-node-phone]');
          const rootEl = e.target.closest('[data-root-name]');
          if (cardEl) rightTargetInfo = { kind: 'member', phone: cardEl.getAttribute('data-node-phone') };
          else if (rootEl) rightTargetInfo = { kind: 'root', rootName: rootEl.getAttribute('data-root-name') };
          else rightTargetInfo = { kind: 'blank' };
        } else {
          rightTargetInfo = null;
        }
        return;
      }

      // Only handle primary left-click (button 0) below
      if (e.button !== 0) return;

      closeCanvasContextMenu();

      // Ignore expand buttons and draft node for drag/marquee
      if (e.target.closest('[data-expand-phone]') || e.target.closest('[data-expand-root]') || e.target.closest('[data-draft-node]')) {
        return;
      }

      const cardEl = e.target.closest('[data-node-phone]');
      if (cardEl) {
        const phone = cardEl.getAttribute('data-node-phone');
        armedPhone = phone;
        mode = 'NODE_ARMED';
        if (holdTimer) window.clearTimeout(holdTimer);
        holdTimer = window.setTimeout(() => {
          if (mode === 'NODE_ARMED' && armedPhone === phone) {
            activateNodeDragging();
          }
        }, 250);
        return;
      }

      const rootEl = e.target.closest('[data-root-name]');
      if (rootEl) return; // Root cards handle normal click

      // Left-click on blank canvas -> MARQUEE_ARMED
      mode = 'MARQUEE_ARMED';
      marqueeAdditive = !!(e.ctrlKey || e.metaKey || e.shiftKey);
      marqueeBaseSet = new Set(state.multiSelectedPhones);
      marqueeStartWorld = clientToWorld(e.clientX, e.clientY);
    });

    svg.addEventListener('pointermove', (e) => {
      if (mode === 'IDLE' || (pointerId !== null && e.pointerId !== pointerId)) return;
      lastClientX = e.clientX;
      lastClientY = e.clientY;
      const dx = e.clientX - startX;
      const dy = e.clientY - startY;
      const dist = Math.hypot(dx, dy);

      if (mode === 'PANNING') {
        if (!panMoved && dist > 4) {
          panMoved = true;
          closeCanvasContextMenu();
          svg.classList.add('panning');
          try { svg.setPointerCapture(pointerId); } catch (_err) {}
        }
        if (panMoved) {
          state.viewport.tx = origTx + dx;
          state.viewport.ty = origTy + dy;
          applyViewportTransformOnly();
          scheduleCullIfNeeded();
        }
        return;
      }

      if (mode === 'MARQUEE_ARMED') {
        if (dist > 5) {
          mode = 'MARQUEE_SELECTING';
          suppressNextClick = true;
          if (state.inlineEdit) closeInlineCardEditor(true);
          svg.classList.add('marquee-selecting');
          try { svg.setPointerCapture(pointerId); } catch (_err) {}
          updateMarqueeSelectionLive(clientToWorld(e.clientX, e.clientY));
        }
        return;
      }

      if (mode === 'MARQUEE_SELECTING') {
        updateMarqueeSelectionLive(clientToWorld(e.clientX, e.clientY));
        return;
      }

      if (mode === 'NODE_ARMED') {
        if (dist > 8) {
          activateNodeDragging();
        }
        return;
      }

      if (mode === 'NODE_DRAGGING') {
        const w = clientToWorld(e.clientX, e.clientY);
        renderNodeDragOverlay(w.x, w.y);
      }
    });

    function finishPointer(e) {
      if (mode === 'IDLE') return;
      if (pointerId !== null && e && e.pointerId !== pointerId) return;

      const curMode = mode;
      const curButton = button;
      const wasPanMoved = panMoved;
      const savedRightInfo = rightTargetInfo;
      const savedDrop = currentDropTarget;
      const savedRoots = dragRoots.slice();

      if (holdTimer) { window.clearTimeout(holdTimer); holdTimer = null; }
      stopEdgeAutoPan();
      setSourceDimmed(dragSubtreeSet, false);
      clearInteractionLayer();
      svg.classList.remove('panning', 'marquee-selecting', 'dragging-node', 'dragging');
      try { if (pointerId !== null) svg.releasePointerCapture(pointerId); } catch (_err) {}

      mode = 'IDLE';
      pointerId = null;
      button = -1;
      armedPhone = null;
      dragRoots = [];
      dragSubtreeSet = null;
      currentDropTarget = null;
      state.dragSession = null;

      if (curMode === 'PANNING') {
        if (wasPanMoved) {
          scheduleCullIfNeeded();
        } else if (curButton === 2 && savedRightInfo && e) {
          // Short right-click (<=4px) -> select node if applicable & open custom context menu!
          if (savedRightInfo.kind === 'member' && state.metrics && state.metrics.byPhone[savedRightInfo.phone]) {
            if (!state.multiSelectedPhones.has(savedRightInfo.phone)) {
              selectCardPure(savedRightInfo.phone, false);
            }
          } else if (savedRightInfo.kind === 'root' && state.metrics && state.metrics.byRoot[savedRightInfo.rootName]) {
            selectCardPure(savedRightInfo.rootName, true);
          }
          openCanvasContextMenu(e.clientX, e.clientY, savedRightInfo);
        }
        return;
      }

      if (curMode === 'MARQUEE_SELECTING') {
        updateMultiSelectBar();
        renderTreeSvg(false);
        focusCanvasViewport();
        setTimeout(() => { suppressNextClick = false; }, 0);
        return;
      }

      if (curMode === 'NODE_DRAGGING') {
        if (savedDrop && savedDrop.valid && savedDrop.node) {
          reparentBranches(savedRoots, savedDrop.node.key, !!savedDrop.node.isRoot);
        } else if (savedDrop && !savedDrop.valid && !savedDrop.isSameParent) {
          showToast(savedDrop.reason || '🚫 不能连接到自身或下级分支', true);
        }
        setTimeout(() => { suppressNextClick = false; }, 0);
      }
    }

    svg.addEventListener('pointerup', finishPointer);
    svg.addEventListener('pointercancel', cancelActivePointerOp);

    svg.addEventListener('wheel', (e) => {
      e.preventDefault();
      const rect = svg.getBoundingClientRect();
      const mx = e.clientX - rect.left;
      const my = e.clientY - rect.top;
      const delta = Math.max(-180, Math.min(180, e.deltaY));
      const factor = Math.exp(-delta * 0.0016);
      const oldK = state.viewport.scale;
      const newK = Math.max(MIN_ZOOM, Math.min(MAX_ZOOM, oldK * factor));
      if (newK === oldK) return;
      const wx = (mx - state.viewport.tx) / oldK;
      const wy = (my - state.viewport.ty) / oldK;
      const crossedLod = getLodModeForScale(oldK) !== getLodModeForScale(newK);
      state.viewport.scale = newK;
      state.viewport.tx = mx - wx * newK;
      state.viewport.ty = my - wy * newK;
      if (crossedLod) {
        renderTreeSvg(false);
      } else {
        applyViewportTransformOnly();
        scheduleCullIfNeeded();
      }
    }, { passive: false });

    // M10: Left single-click = pure select + lineage highlight (NO auto-open 400px right drawer!)
    // Also detect rapid double-click (<=380ms on same card) directly so DOM re-render on click 1 never swallows dblclick!
    let lastCardClickPhone = null;
    let lastCardClickTs = 0;

    svg.addEventListener('click', (e) => {
      if (suppressNextClick) {
        suppressNextClick = false;
        return;
      }
      closeCanvasContextMenu();

      const draftEl = e.target.closest('[data-draft-node]');
      if (draftEl) {
        const phoneInp = document.getElementById('quick-phone');
        if (phoneInp) phoneInp.focus();
        return;
      }
      const expMember = e.target.closest('[data-expand-phone]');
      if (expMember) {
        e.stopPropagation();
        const phone = expMember.getAttribute('data-expand-phone');
        if (state.expandedSet.has(phone)) state.expandedSet.delete(phone);
        else state.expandedSet.add(phone);
        renderTreeSvg(true);
        focusCanvasViewport();
        return;
      }
      const expRoot = e.target.closest('[data-expand-root]');
      if (expRoot) {
        e.stopPropagation();
        const rName = expRoot.getAttribute('data-expand-root');
        if (state.expandedSet.has(rName)) state.expandedSet.delete(rName);
        else state.expandedSet.add(rName);
        renderTreeSvg(true);
        focusCanvasViewport();
        return;
      }
      const cardNode = e.target.closest('[data-node-phone]');
      if (cardNode) {
        const phone = cardNode.getAttribute('data-node-phone');
        if (state.inlineEdit && state.inlineEdit.phone === phone) {
          const nInp = document.getElementById('ie-name');
          if (nInp) { nInp.focus(); nInp.select(); }
          return;
        }
        const now = Date.now();
        if (!e.ctrlKey && !e.metaKey && !e.shiftKey && lastCardClickPhone === phone && (now - lastCardClickTs) <= 420) {
          lastCardClickPhone = null;
          lastCardClickTs = 0;
          openInlineCardEditor(phone);
          return;
        }
        lastCardClickPhone = phone;
        lastCardClickTs = now;

        if (state.inlineEdit && state.inlineEdit.phone !== phone) {
          closeInlineCardEditor(true);
        }
        if (e.ctrlKey || e.metaKey || e.shiftKey) {
          if (state.multiSelectedPhones.has(phone)) state.multiSelectedPhones.delete(phone);
          else {
            if (state.selectedPhone && !state.selectedIsRoot && state.selectedPhone !== phone && state.multiSelectedPhones.size === 0) {
              state.multiSelectedPhones.add(state.selectedPhone);
            }
            state.multiSelectedPhones.add(phone);
          }
          state.selectedKey = phone;
          state.selectedPhone = phone;
          state.selectedIsRoot = false;
          updateMultiSelectBar();
          renderTreeSvg(false);
          focusCanvasViewport();
          return;
        }
        clearMultiSelection(false);
        state.selectedKey = phone;
        state.selectedIsRoot = false;
        state.selectedPhone = phone;
        const anc = getAncestorPhones(phone);
        const top = state.metrics && state.metrics.byPhone[phone] ? state.metrics.byPhone[phone].topAgency : '';
        state.highlightedLineage = new Set([top, ...anc, phone]);
        // Only sync drawer if user ALREADY opened it & has no unsaved edits
        if (state.isDrawerOpen && state.drawerMode === 'edit' && !state.isDrawerDirty) {
          openEditDrawer(phone, { preserveSelection: true });
        } else {
          renderTreeSvg(false);
        }
        notifyCollabActivePhone(phone);
        focusCanvasViewport();
        return;
      }
      lastCardClickPhone = null;
      lastCardClickTs = 0;

      const rootNode = e.target.closest('[data-root-name]');
      if (rootNode) {
        if (state.inlineEdit) closeInlineCardEditor(true);
        clearMultiSelection(false);
        const rName = rootNode.getAttribute('data-root-name');
        state.selectedKey = rName;
        state.selectedIsRoot = true;
        state.selectedPhone = null;
        if (!state.expandedSet.has(rName)) state.expandedSet.add(rName);
        state.highlightedLineage = new Set([rName]);
        renderTreeSvg(true);
        focusCanvasViewport();
        return;
      }

      // Blank canvas tap: auto-save inline editor & clear multi-select
      if (state.inlineEdit) closeInlineCardEditor(true);
      clearMultiSelection(true);
      focusCanvasViewport();
    });

    // M10: Left double-click fallback listener on member card -> In-Place Floating Card Editor!
    svg.addEventListener('dblclick', (e) => {
      if (e.target.closest('[data-expand-phone]') || e.target.closest('[data-expand-root]') || e.target.closest('[data-draft-node]')) return;
      const cardNode = e.target.closest('[data-node-phone]');
      if (cardNode) {
        e.preventDefault();
        e.stopPropagation();
        lastCardClickPhone = null;
        lastCardClickTs = 0;
        const phone = cardNode.getAttribute('data-node-phone');
        openInlineCardEditor(phone);
      }
    });
  }

  function wireAllUiEvents() {
    // Tabs (4 top-level views including dedicated Region Power Radar)
    document.getElementById('tab-tree').addEventListener('click', () => switchView('tree'));
    document.getElementById('tab-radar').addEventListener('click', () => switchView('radar'));
    const tabRegionRadar = document.getElementById('tab-region-radar');
    if (tabRegionRadar) tabRegionRadar.addEventListener('click', () => switchView('region-radar'));
    document.getElementById('tab-outline').addEventListener('click', () => switchView('outline'));

    // Undo / Redo buttons (always visible in header row 2)
    const undoBtn = document.getElementById('btn-undo');
    if (undoBtn) undoBtn.addEventListener('click', () => performUndo());
    const redoBtn = document.getElementById('btn-redo');
    if (redoBtn) redoBtn.addEventListener('click', () => performRedo());

    // Lenses & M8 Rainbow Branches toggle
    const lensFullBtn = document.getElementById('lens-full');
    if (lensFullBtn) lensFullBtn.addEventListener('click', () => switchLens('full'));
    const rainbowBtn = document.getElementById('btn-rainbow-toggle');
    if (rainbowBtn) {
      rainbowBtn.addEventListener('click', () => {
        state.rainbowBranches = !state.rainbowBranches;
        rainbowBtn.setAttribute('aria-pressed', String(state.rainbowBranches));
        rainbowBtn.setAttribute('data-active', String(state.rainbowBranches));
        if (state.activeView === 'tree') renderTreeSvg(false);
      });
    }
    document.getElementById('lens-growth').addEventListener('click', () => switchLens('growth'));
    document.getElementById('lens-cashflow').addEventListener('click', () => switchLens('cashflow'));
    document.getElementById('lens-stagnation').addEventListener('click', () => switchLens('stagnation'));

    // Stagnation Thresholds
    for (const d of [14, 30, 60, 90]) {
      document.getElementById('stagnant-' + d).addEventListener('click', () => switchStagnantThreshold(d));
    }

    // Mobile secondary controls toggle
    document.getElementById('btn-mobile-controls').addEventListener('click', () => {
      const panel = document.getElementById('secondary-controls');
      const btn = document.getElementById('btn-mobile-controls');
      const open = panel.classList.toggle('mobile-open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });

    // Density toggle
    document.getElementById('density-toggle').addEventListener('click', toggleCardDensity);

    // Agency filter
    document.getElementById('agency-filter').addEventListener('change', (e) => {
      state.agencyFilter = e.target.value;
      if (state.focusRootPhone) exitFocusSubtree(false);
      if (state.agencyFilter !== 'ALL') {
        state.expandedSet.add(state.agencyFilter);
      }
      renderActiveView();
      if (state.activeView === 'tree') resetViewportToOrigin();
    });

    // M9/M12 Grouped Region & Tag filter
    const tagFilterEl = document.getElementById('tag-filter');
    if (tagFilterEl) {
      tagFilterEl.addEventListener('change', (e) => {
        state.tagFilter = e.target.value || 'ALL';
        if (state.activeView === 'tree') renderTreeSvg(false);
      });
    }

    // M7 Clickable Drill-Down Breadcrumbs on Focus Banner
    const focusBannerText = document.getElementById('focus-banner-text');
    if (focusBannerText) {
      focusBannerText.addEventListener('click', (e) => {
        const exitBtn = e.target.closest('[data-crumb-action="exit"]');
        if (exitBtn) { exitFocusSubtree(true); return; }
        const rootBtn = e.target.closest('[data-crumb-root]');
        if (rootBtn) {
          const rn = rootBtn.getAttribute('data-crumb-root');
          exitFocusSubtree(false);
          locateRoot(rn);
          return;
        }
        const focusBtn = e.target.closest('[data-crumb-focus]');
        if (focusBtn) {
          const ph = focusBtn.getAttribute('data-crumb-focus');
          if (ph && state.focusRootPhone !== ph) toggleFocusSubtree(ph);
        }
      });
    }

    // Expand All & Expand level button & select
    const expandAllBtn = document.getElementById('btn-expand-all');
    if (expandAllBtn) {
      expandAllBtn.addEventListener('click', () => {
        initDefaultExpansion();
        renderTreeSvg(true);
      });
    }
    document.getElementById('btn-expand-level').addEventListener('click', () => {
      const maxD = getEffectiveMaxDepth();
      if (maxD === 0) {
        expandToDepth(0);
        return;
      }
      const next = state.currentLevel < maxD ? state.currentLevel + 1 : 1;
      expandToDepth(next);
    });
    document.getElementById('expand-level-select').addEventListener('change', (e) => {
      expandToDepth(Number(e.target.value));
    });

    // Back to roots & Fit view & Unlimited Zoom +/- (viewport-centered)
    document.getElementById('btn-back-roots').addEventListener('click', () => {
      if (state.focusRootPhone) exitFocusSubtree(false);
      state.expandedSet = new Set();
      state.currentLevel = 0;
      state.highlightedLineage = new Set();
      syncExpandLevelControls();
      renderTreeSvg(true);
      resetViewportToOrigin();
    });
    document.getElementById('btn-fit-view').addEventListener('click', fitTreeView);
    function zoomByStep(mult) {
      const svg = document.getElementById('tree-svg');
      const rect = svg ? svg.getBoundingClientRect() : { width: 1200, height: 680 };
      const cx = (rect.width || 1200) / 2;
      const cy = (rect.height || 680) / 2;
      const oldK = state.viewport.scale;
      const newK = Math.max(MIN_ZOOM, Math.min(MAX_ZOOM, oldK * mult));
      if (newK === oldK) return;
      const wx = (cx - state.viewport.tx) / oldK;
      const wy = (cy - state.viewport.ty) / oldK;
      const crossed = getLodModeForScale(oldK) !== getLodModeForScale(newK);
      state.viewport.scale = newK;
      state.viewport.tx = cx - wx * newK;
      state.viewport.ty = cy - wy * newK;
      if (crossed) renderTreeSvg(false);
      else {
        applyViewportTransformOnly();
        scheduleCullIfNeeded();
      }
    }
    document.getElementById('btn-zoom-in').addEventListener('click', () => zoomByStep(1.25));
    document.getElementById('btn-zoom-out').addEventListener('click', () => zoomByStep(1 / 1.25));

    // Search input & results (with ↑/↓/Enter/Esc keyboard navigation)
    const searchInput = document.getElementById('search-input');
    const searchResults = document.getElementById('search-results');
    let searchActiveIdx = -1;
    searchInput.addEventListener('input', (e) => {
      searchActiveIdx = -1;
      runSearch(e.target.value);
    });
    searchInput.addEventListener('keydown', (e) => {
      const rows = Array.from(searchResults.querySelectorAll('[data-search-phone]'));
      if (e.key === 'ArrowDown' && rows.length > 0) {
        e.preventDefault();
        searchActiveIdx = (searchActiveIdx + 1) % rows.length;
        rows.forEach((r, i) => r.style.backgroundColor = i === searchActiveIdx ? 'color-mix(in srgb, var(--primary, #2563eb) 14%, transparent)' : '');
        rows[searchActiveIdx].scrollIntoView({ block: 'nearest' });
        return;
      }
      if (e.key === 'ArrowUp' && rows.length > 0) {
        e.preventDefault();
        searchActiveIdx = (searchActiveIdx <= 0 ? rows.length - 1 : searchActiveIdx - 1);
        rows.forEach((r, i) => r.style.backgroundColor = i === searchActiveIdx ? 'color-mix(in srgb, var(--primary, #2563eb) 14%, transparent)' : '');
        rows[searchActiveIdx].scrollIntoView({ block: 'nearest' });
        return;
      }
      if (e.key === 'Escape') {
        e.preventDefault();
        e.stopPropagation();
        searchResults.classList.add('hidden');
        searchInput.blur();
        focusCanvasViewport();
      } else if (e.key === 'Enter') {
        e.preventDefault();
        e.stopPropagation();
        const targetBtn = (searchActiveIdx >= 0 && rows[searchActiveIdx]) ? rows[searchActiveIdx] : rows[0];
        if (targetBtn) {
          const p = targetBtn.getAttribute('data-search-phone');
          searchResults.classList.add('hidden');
          locateMember(p, false);
          searchInput.blur();
          focusCanvasViewport();
        }
      }
    });
    searchResults.addEventListener('click', (e) => {
      const btn = e.target.closest('[data-search-phone]');
      if (!btn) return;
      const p = btn.getAttribute('data-search-phone');
      searchResults.classList.add('hidden');
      locateMember(p, false);
    });
    document.addEventListener('click', (e) => {
      if (!e.target.closest('#search-input') && !e.target.closest('#search-results')) {
        searchResults.classList.add('hidden');
      }
    });

    // Toolbar actions
    document.getElementById('btn-add-member').addEventListener('click', () => openAddDrawer());
    document.getElementById('btn-open-merge').addEventListener('click', openMergeModal);
    document.getElementById('btn-open-batch-profile').addEventListener('click', openBatchProfileModal);
    document.getElementById('btn-export-csv').addEventListener('click', exportDiagnosticCsv);
    document.getElementById('btn-exit-focus').addEventListener('click', () => exitFocusSubtree(true));

    // HD PNG Export triggers & modal controls
    const pngBtnFocus = document.getElementById('btn-export-png');
    if (pngBtnFocus) pngBtnFocus.addEventListener('click', openPngExportModal);
    const pngBtnTop = document.getElementById('btn-export-png-top');
    if (pngBtnTop) pngBtnTop.addEventListener('click', openPngExportModal);
    const pngClose = document.getElementById('btn-close-png-modal');
    if (pngClose) pngClose.addEventListener('click', closePngExportModal);
    const pngCancel = document.getElementById('btn-cancel-png');
    if (pngCancel) pngCancel.addEventListener('click', closePngExportModal);
    const pngConfirm = document.getElementById('btn-confirm-export-png');
    if (pngConfirm) pngConfirm.addEventListener('click', exportSubtreeToPng);

    // Tab Quick-Add floating bar events
    const quickBar = document.getElementById('tab-quick-bar');
    if (quickBar) {
      for (const qid of ['quick-deposit', 'quick-actual-withdraw']) {
        const qel = document.getElementById(qid);
        if (qel) qel.addEventListener('input', updateQuickRollupPreview);
      }
      quickBar.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
          e.preventDefault();
          e.stopPropagation();
          commitQuickDraft();
        } else if (e.key === 'Escape') {
          e.preventDefault();
          e.stopPropagation();
          cancelQuickDraft(true);
        }
      });
    }
    const quickSaveBtn = document.getElementById('btn-quick-save');
    if (quickSaveBtn) quickSaveBtn.addEventListener('click', commitQuickDraft);
    const quickCancelBtn = document.getElementById('btn-quick-cancel');
    if (quickCancelBtn) quickCancelBtn.addEventListener('click', () => cancelQuickDraft(true));

    // Desktop EXE file, GitHub updater, backups, conflict resolver, drag-drop & Collab Room controls
    const bindClick = (id, fn) => {
      const el = document.getElementById(id);
      if (el) el.addEventListener('click', fn);
    };
    bindClick('btn-file-open', desktopOpenFile);
    bindClick('btn-file-save', desktopSaveFile);
    bindClick('btn-file-save-as', desktopSaveAsFile);
    bindClick('btn-empty-open-file', desktopOpenFile);
    bindClick('btn-empty-join-collab', openCollabRoomModal);
    bindClick('btn-empty-pull-github', desktopPullGithubData);
    bindClick('btn-empty-add-first', () => openAddDrawer());
    bindClick('btn-open-collab', openCollabRoomModal);
    bindClick('collab-presence-pill', openCollabRoomModal);
    bindClick('btn-share-collab-link', openShareLinkModal);
    bindClick('btn-collab-open-share', openShareLinkModal);
    bindClick('btn-web-change-nick', webChangeNickname);
    bindClick('btn-close-share-modal', closeShareLinkModal);
    bindClick('btn-cancel-share-modal', closeShareLinkModal);
    bindClick('btn-share-copy-edit', async () => {
      const inp = document.getElementById('share-edit-url');
      const val = inp ? inp.value : '';
      if (!val) return;
      if (inp) { inp.focus(); inp.select(); }
      const ok = await copyTextWithFallback(val);
      showToast(ok ? '📋 已复制「✏️ 同步编辑链接」，发给同事点开即刻同步编辑！' : '请按 Ctrl+C 复制上方编辑链接');
    });
    bindClick('btn-share-copy-view', async () => {
      const inp = document.getElementById('share-view-url');
      const val = inp ? inp.value : '';
      if (!val) return;
      if (inp) { inp.focus(); inp.select(); }
      const ok = await copyTextWithFallback(val);
      showToast(ok ? '📋 已复制「👁️ 仅查看只读链接」，对方点开只能实时看图不可修改！' : '请按 Ctrl+C 复制上方只读链接');
    });
    bindClick('btn-share-reset-edit', () => shareResetLink('edit'));
    bindClick('btn-share-reset-view', () => shareResetLink('view'));
    bindClick('btn-share-toggle-edit', () => shareToggleLink('edit'));
    bindClick('btn-share-toggle-view', () => shareToggleLink('view'));
    bindClick('btn-close-collab-modal', closeCollabRoomModal);
    bindClick('btn-cancel-collab-modal', closeCollabRoomModal);
    bindClick('collab-tab-gsheet', () => switchCollabModalTab('gsheet'));
    bindClick('collab-tab-lan', () => switchCollabModalTab('lan'));
    bindClick('btn-collab-apply-invite', collabApplyInviteFromInput);
    bindClick('btn-collab-copy-invite', () => collabCopyInviteCode(state.collab));
    bindClick('btn-collab-disconnect', () => collabDisconnect(false));
    bindClick('btn-collab-join-gsheet', async () => {
      const ok = await collabJoinGsheetRoom(
        document.getElementById('collab-gsheet-url').value,
        document.getElementById('collab-gsheet-key').value,
        document.getElementById('collab-nickname').value
      );
      if (ok) closeCollabRoomModal();
    });
    bindClick('btn-collab-gsheet-gen-invite', () => {
      const u = (document.getElementById('collab-gsheet-url').value || '').trim();
      const k = (document.getElementById('collab-gsheet-key').value || '').trim();
      collabCopyInviteCode({ mode: 'gsheet', url: u, key: k });
    });
    bindClick('btn-collab-host-start', collabStartLocalHost);
    bindClick('btn-collab-host-stop', collabStopLocalHost);
    bindClick('btn-collab-join-lan', async () => {
      const ok = await collabJoinLanRoom(
        document.getElementById('collab-lan-url').value,
        document.getElementById('collab-lan-key').value,
        document.getElementById('collab-nickname').value
      );
      if (ok) closeCollabRoomModal();
    });

    bindClick('btn-gh-check-update', () => desktopCheckGithubUpdates(true));
    bindClick('btn-open-gh-settings', openGhSettingsModal);
    bindClick('btn-open-gsheet-sync', openGhSettingsModal);
    bindClick('btn-gh-open-settings-from-hint', openGhSettingsModal);
    bindClick('btn-gh-dismiss-token-hint', () => {
      const b = document.getElementById('gh-token-hint-banner');
      if (b) b.classList.add('hidden');
    });
    bindClick('btn-gh-do-self-update', desktopRunSelfUpdate);
    bindClick('btn-close-upd-progress', () => {
      const m = document.getElementById('gh-update-progress-modal');
      if (m) m.classList.add('hidden');
    });
    bindClick('btn-gh-dismiss-app', () => {
      const b = document.getElementById('gh-app-update-banner');
      if (b) b.classList.add('hidden');
    });
    bindClick('btn-recovery-save-now', () => desktopSaveFile());
    bindClick('btn-recovery-save-as', () => desktopSaveAsFile());
    bindClick('btn-recovery-dismiss', async () => {
      try { await desktopApi('/api/recovery/dismiss', {}); } catch (_e) {}
      const b = document.getElementById('pending-recovery-banner');
      if (b) b.classList.add('hidden');
      showToast('已忽略本次更新恢复草稿提醒（历史自动备份仍永久保留在设置中）');
    });
    bindClick('btn-gh-pull-merge', desktopPullGithubData);
    bindClick('btn-gh-dismiss-data', () => {
      const b = document.getElementById('gh-data-update-banner');
      if (b) b.classList.add('hidden');
    });
    bindClick('btn-close-gh-settings', closeGhSettingsModal);
    bindClick('btn-cancel-gh-settings', closeGhSettingsModal);
    bindClick('btn-save-gh-config', saveGhSettings);
    bindClick('btn-test-gh-conn', desktopTestGithubConnection);
    bindClick('btn-modal-check-update', async () => {
      await saveGhSettings();
      await desktopCheckGithubUpdates(true);
    });
    bindClick('btn-refresh-backups', refreshBackupsList);
    const backupBox = document.getElementById('backup-list-box');
    if (backupBox) {
      backupBox.addEventListener('click', (e) => {
        const rb = e.target.closest('[data-restore-backup]');
        if (rb) restoreLocalBackup(rb.getAttribute('data-restore-backup'));
      });
    }
    // Web Server Mode toolbar & modal bindings
    bindClick('btn-web-download-xlsx', webDownloadLatestXlsx);
    bindClick('btn-web-copy-invite', openWebInviteModal);
    bindClick('btn-web-backups', openWebBackupsModal);
    bindClick('btn-web-logout', webServerLogout);
    bindClick('btn-close-web-backups', closeWebBackupsModal);
    bindClick('btn-cancel-web-backups', closeWebBackupsModal);
    bindClick('btn-refresh-web-backups', refreshWebBackupsList);
    const webBackupBox = document.getElementById('web-backup-list-box');
    if (webBackupBox) {
      webBackupBox.addEventListener('click', (e) => {
        const rb = e.target.closest('[data-web-restore-backup]');
        if (rb) restoreWebBackup(rb.getAttribute('data-web-restore-backup'));
      });
    }
    bindClick('btn-close-web-invite', closeWebInviteModal);
    bindClick('btn-cancel-web-invite', closeWebInviteModal);
    bindClick('btn-copy-web-invite-now', async () => {
      const inp = document.getElementById('web-invite-code-input');
      const val = inp ? inp.value : '';
      if (!val) return;
      if (inp) { inp.focus(); inp.select(); }
      const ok = await copyTextWithFallback(val);
      showToast(ok ? '📋 已复制 Windows 桌面版邀请码！' : '请按 Ctrl+C 复制上方选中的邀请码');
    });
    bindClick('btn-gsheet-pull', () => desktopSyncGoogleSheets('pull', 'merge'));
    bindClick('btn-gsheet-push-merge', () => desktopSyncGoogleSheets('push', 'merge'));
    bindClick('btn-gsheet-push-replace', () => desktopSyncGoogleSheets('push', 'replace'));
    bindClick('btn-close-conflict-modal', closeGhConflictModal);
    bindClick('btn-cancel-conflict', closeGhConflictModal);
    bindClick('btn-apply-gh-merge', applyGhConflictMerge);
    bindClick('btn-conflicts-all-local', () => {
      document.querySelectorAll('input[data-conflict-choice][value="local"]').forEach((r) => { r.checked = true; });
    });
    bindClick('btn-conflicts-all-remote', () => {
      document.querySelectorAll('input[data-conflict-choice][value="remote"]').forEach((r) => { r.checked = true; });
    });

    bindClick('btn-topbar-import-backend', openMergeModal);
    bindClick('btn-new-branch-prev', () => stepNewBranchNav(-1));
    bindClick('btn-new-branch-next', () => stepNewBranchNav(1));
    bindClick('btn-new-branch-close', closeNewBranchNavBar);
    bindClick('btn-close-drop-action', closeDropActionModal);
    bindClick('btn-cancel-drop-action', closeDropActionModal);
    bindClick('btn-drop-as-merge', () => {
      const pend = state.pendingDropFile;
      closeDropActionModal();
      if (pend && pend.parsed) {
        openMergeModalWithParsed(pend.parsed, pend.file ? pend.file.name : '导入表格', '🔄 已进入增量合并预览（100% 保护原有姓名/地区/标签）');
      } else if (pend && pend.file) {
        openMergeModalWithFile(pend.file);
      }
    });
    bindClick('btn-drop-as-open', () => {
      const pend = state.pendingDropFile;
      closeDropActionModal();
      if (pend && pend.file) desktopOpenDroppedFile(pend.file);
    });

    // Smart Window drag-and-drop .xlsx/.csv/.tsv/.json across BOTH Desktop EXE and Web Server Mode
    if (state.mode === 'desktop_exe') {
      let dragDepth = 0;
      const overlay = document.getElementById('drop-file-overlay');
      window.addEventListener('dragenter', (e) => {
        if (e.dataTransfer && Array.from(e.dataTransfer.types || []).includes('Files')) {
          e.preventDefault();
          dragDepth++;
          if (overlay) overlay.classList.remove('hidden');
        }
      });
      window.addEventListener('dragover', (e) => {
        if (e.dataTransfer && Array.from(e.dataTransfer.types || []).includes('Files')) {
          e.preventDefault();
        }
      });
      window.addEventListener('dragleave', () => {
        dragDepth = Math.max(0, dragDepth - 1);
        if (dragDepth === 0 && overlay) overlay.classList.add('hidden');
      });
      window.addEventListener('drop', (e) => {
        dragDepth = 0;
        if (overlay) overlay.classList.add('hidden');
        if (e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files.length > 0) {
          e.preventDefault();
          handleSmartDroppedFile(e.dataTransfer.files[0]);
        }
      });
    }

    // Mode-specific actions
    const resetBtn = document.getElementById('btn-reset-demo');
    if (resetBtn) {
      resetBtn.addEventListener('click', () => {
        try { window.localStorage.removeItem(LOCAL_STORAGE_KEY); } catch (_e) {}
        state.records = hydrateCompactRecords(window.__INITIAL_COMPACT__ || []);
        state.agencyFilter = 'ALL';
        if (state.focusRootPhone) exitFocusSubtree(false);
        state.selectedPhone = null;
        state.selectedKey = null;
        state.selectedIsRoot = false;
        state.highlightedLineage = new Set();
        cancelQuickDraft(false);
        closeEditDrawer();
        state.metrics = computeThreeLens(state.records, state.stagnantThreshold);
        initDefaultExpansion();
        recomputeAndRenderAll();
        resetViewportToOrigin();
        showToast('已恢复初始数据（共 ' + state.initialRecordsCount + ' 条）');
      });
    }

    const themeBtn = document.getElementById('btn-theme-toggle');
    if (themeBtn) themeBtn.addEventListener('click', toggleAppsScriptTheme);

    const syncDerBtn = document.getElementById('btn-sync-derived');
    if (syncDerBtn) {
      syncDerBtn.addEventListener('click', async () => {
        if (state.isSaving) return;
        if (!getGasRun()) return showToast('未连接 Apps Script 服务端', true);
        const prevVer = state.version;
        state.isSaving = true;
        state.mutationEpoch++;
        syncDerBtn.disabled = true;
        const handleDirtyDerivedSync = (res, remoteVer, fetchedStRes, fetchFailed) => {
          const curUniqueMembers = state.metrics ? state.metrics.summary.totalMembers : state.records.length;
          const curTotalCfCents = state.metrics ? toCents(state.metrics.summary.totalCashflow, false) : 0;
          const normRemote = (fetchedStRes && Array.isArray(fetchedStRes.records))
            ? normalizeIncomingRecords(fetchedStRes.records)
            : null;
          const remoteByPhone = new Map();
          if (normRemote) {
            for (const sr of normRemote) {
              if (sr.phone && !remoteByPhone.has(sr.phone)) remoteByPhone.set(sr.phone, sr);
            }
          }
          const sumMembers = res.summary && Number.isFinite(Number(res.summary.totalMembers))
            ? Number(res.summary.totalMembers)
            : (normRemote ? remoteByPhone.size : curUniqueMembers);
          const sumCfCents = res.summary && Number.isFinite(Number(res.summary.totalCashflow))
            ? toCents(res.summary.totalCashflow, false)
            : curTotalCfCents;
          const stVer = (fetchedStRes && fetchedStRes.version !== undefined && fetchedStRes.version !== null)
            ? Number(fetchedStRes.version)
            : remoteVer;
          const effectiveVer = (stVer !== null && Number.isFinite(stVer)) ? stVer : remoteVer;
          let recordsDiffer = false;
          if (normRemote) {
            const localByPhone = new Map();
            for (const lr of state.records) {
              if (lr.phone && !localByPhone.has(lr.phone)) localByPhone.set(lr.phone, lr);
            }
            if (remoteByPhone.size !== localByPhone.size || normRemote.length !== state.records.length) {
              recordsDiffer = true;
            } else {
              for (const [ph, sr] of remoteByPhone.entries()) {
                const lr = localByPhone.get(ph);
                if (!lr ||
                    (lr.parent || '') !== (sr.parent || '') ||
                    (lr.id || '') !== (sr.id || '') ||
                    (lr.name || '') !== (sr.name || '') ||
                    (lr.note || '') !== (sr.note || '') ||
                    (lr.regTime || '') !== (sr.regTime || '') ||
                    (lr.firstDepositTime || '') !== (sr.firstDepositTime || '') ||
                    (lr.lastLoginTime || '') !== (sr.lastLoginTime || '') ||
                    toCents(lr.deposit) !== toCents(sr.deposit) ||
                    toCents(lr.actualWithdraw) !== toCents(sr.actualWithdraw) ||
                    toCents(lr.balance) !== toCents(sr.balance) ||
                    toCents(lr.basePosition) !== toCents(sr.basePosition) ||
                    toCents(lr.rawWithdraw) !== toCents(sr.rawWithdraw) ||
                    toCents(lr.totalAssets) !== toCents(sr.totalAssets)) {
                  recordsDiffer = true;
                  break;
                }
              }
            }
          }
          const diverged =
            recordsDiffer ||
            (effectiveVer !== null && prevVer !== null && effectiveVer > prevVer + 1) ||
            sumMembers !== curUniqueMembers ||
            sumCfCents !== curTotalCfCents;
          if (diverged) {
            state.version = prevVer;
            const banner = document.getElementById('peer-update-banner');
            const txt = document.getElementById('peer-update-text');
            if (banner && txt) {
              txt.textContent = '🔔 派生表同步完成，检测到云端已有协作成员更新至 v' +
                (effectiveVer !== null ? effectiveVer : '') + '（共 ' + sumMembers + ' 条）（当前编辑抽屉有未保存修改，已暂停自动刷新）';
              banner.classList.remove('hidden');
            }
            showToast('派生表同步完成；检测到云端变更，已保留您的未保存草稿');
          } else if (fetchFailed) {
            state.version = prevVer;
            showToast('派生表已同步，但拉取最新主表失败，已保留本地草稿，请稍后刷新核对', true);
          } else {
            if (effectiveVer !== null) state.version = effectiveVer;
            state.lastPollLogRows = null;
            state.lastPollRowCount = null;
            showToast('派生表同步完成：' + (res.updatedSheets ? res.updatedSheets.join('、') : 'Sheet2-4'));
          }
        };
        try {
          const res = await callGas('syncDerivedSheets');
          if (res && res.ok) {
            const remoteVer = (res.version !== undefined && res.version !== null) ? Number(res.version) : null;
            try {
              const stRes = await callGas('getTreeState');
              if (stRes && stRes.ok) {
                if (state.isDrawerDirty) {
                  handleDirtyDerivedSync(res, remoteVer, stRes, false);
                } else {
                  applyServerRecords(stRes.records, stRes.version);
                  const banner = document.getElementById('peer-update-banner');
                  if (banner) banner.classList.add('hidden');
                  showToast('派生表同步完成并已刷新：' + (res.updatedSheets ? res.updatedSheets.join('、') : 'Sheet2-4'));
                }
              } else {
                state.version = prevVer;
                if (state.isDrawerDirty) {
                  handleDirtyDerivedSync(res, remoteVer, null, true);
                } else {
                  showToast('派生表已同步，但拉取最新主表失败：' + (stRes && stRes.message ? stRes.message : '请点击刷新重试'), true);
                }
              }
            } catch (stErr) {
              state.version = prevVer;
              if (state.isDrawerDirty) {
                handleDirtyDerivedSync(res, remoteVer, null, true);
              } else {
                showToast('派生表已同步，但拉取最新主表异常：' + (stErr && stErr.message ? stErr.message : stErr), true);
              }
            }
          } else {
            showToast('同步派生表失败：' + (res && res.message ? res.message : '未知错误'), true);
          }
        } catch (err) {
          showToast('同步异常：' + (err.message || err), true);
        } finally {
          state.isSaving = false;
          state.mutationEpoch++;
          syncDerBtn.disabled = false;
        }
      });
    }

    const chkIntBtn = document.getElementById('btn-check-integrity');
    if (chkIntBtn) {
      chkIntBtn.addEventListener('click', async () => {
        if (!getGasRun()) return showToast('未连接 Apps Script 服务端', true);
        try {
          const res = await callGas('checkIntegrity');
          if (res && res.ok) {
            showToast('体检完成：总计 ' + res.totalMembers + ' 人，重复 ' + (res.duplicates || []).length +
              '，环路 ' + (res.cycles || []).length + '，异常根 ' + (res.anomalyRoots || []).length);
          } else {
            showToast('完整性体检失败：' + (res && res.message ? res.message : '未知错误'), true);
          }
        } catch (err) {
          showToast('体检异常：' + (err.message || err), true);
        }
      });
    }

    // Peer update banner
    document.getElementById('btn-peer-sync').addEventListener('click', syncFromServerPeer);
    document.getElementById('btn-peer-dismiss').addEventListener('click', () => {
      document.getElementById('peer-update-banner').classList.add('hidden');
    });

    // Radar delegated clicks
    document.getElementById('view-radar').addEventListener('click', (e) => {
      const locPhone = e.target.closest('[data-locate-phone]');
      if (locPhone) {
        e.stopPropagation();
        locateMember(locPhone.getAttribute('data-locate-phone'), false);
        return;
      }
      const locRoot = e.target.closest('[data-locate-root]');
      if (locRoot) {
        e.stopPropagation();
        locateRoot(locRoot.getAttribute('data-locate-root'));
        return;
      }
      const df = e.target.closest('[data-drill-filter]');
      if (df) {
        state.radarDrillFilter = df.getAttribute('data-drill-filter');
        renderRadarDrilldown();
        return;
      }
      const row = e.target.closest('[data-agency-row]');
      if (row) {
        state.radarSelectedAgency = row.getAttribute('data-agency-row');
        renderRadarView();
      }
    });
    document.getElementById('radar-stagnation-tab-dormant').addEventListener('click', () => {
      state.radarStagTab = 'dormant';
      renderRadarStagnation();
    });
    document.getElementById('radar-stagnation-tab-lying').addEventListener('click', () => {
      state.radarStagTab = 'lying';
      renderRadarStagnation();
    });
    document.getElementById('radar-stagnation-tab-bleeder').addEventListener('click', () => {
      state.radarStagTab = 'bleeder';
      renderRadarStagnation();
    });

    // Outline controls
    document.getElementById('outline-search').addEventListener('input', (e) => {
      state.outlineSearch = e.target.value;
      renderOutlineView();
    });
    document.getElementById('btn-outline-expand-all').addEventListener('click', () => {
      if (!state.metrics) return;
      for (const r of state.metrics.roots) state.outlineExpanded.add(r.rootName);
      for (const xm of getUniqueMetricsList(state.metrics)) {
        if (xm.directCount > 0) {
          state.outlineExpanded.add(xm.phone);
        }
      }
      state.outlineSortCol = 'default';
      renderOutlineView();
    });
    document.getElementById('btn-outline-collapse-all').addEventListener('click', () => {
      state.outlineExpanded = new Set();
      state.outlineSortCol = 'default';
      renderOutlineView();
    });
    document.getElementById('btn-outline-reset-sort').addEventListener('click', () => {
      state.outlineSortCol = 'default';
      renderOutlineView();
    });
    document.getElementById('outline-table').addEventListener('click', (e) => {
      const th = e.target.closest('th[data-sort-col]');
      if (th) {
        const col = th.getAttribute('data-sort-col');
        if (col === 'default') {
          state.outlineSortCol = 'default';
        } else if (state.outlineSortCol === col) {
          state.outlineSortDir = state.outlineSortDir === 'desc' ? 'asc' : 'desc';
        } else {
          state.outlineSortCol = col;
          state.outlineSortDir = 'desc';
        }
        renderOutlineView();
        return;
      }
      const togRoot = e.target.closest('[data-outline-toggle-root]');
      if (togRoot) {
        const rn = togRoot.getAttribute('data-outline-toggle-root');
        if (state.outlineExpanded.has(rn)) state.outlineExpanded.delete(rn);
        else state.outlineExpanded.add(rn);
        renderOutlineView();
        return;
      }
      const tog = e.target.closest('[data-outline-toggle]');
      if (tog) {
        const p = tog.getAttribute('data-outline-toggle');
        if (state.outlineExpanded.has(p)) state.outlineExpanded.delete(p);
        else state.outlineExpanded.add(p);
        renderOutlineView();
        return;
      }
      const inlineBtn = e.target.closest('[data-outline-inline]');
      if (inlineBtn) {
        state.outlineInlineSeq++;
        state.outlineInlineEditPhone = inlineBtn.getAttribute('data-outline-inline');
        renderOutlineView();
        return;
      }
      const inlineCancel = e.target.closest('[data-outline-inline-cancel]');
      if (inlineCancel) {
        state.outlineInlineSeq++;
        state.outlineInlineEditPhone = null;
        renderOutlineView();
        return;
      }
      const inlineSave = e.target.closest('[data-outline-inline-save]');
      if (inlineSave) {
        if (state.isSaving) return;
        const phone = inlineSave.getAttribute('data-outline-inline-save');
        const tr = inlineSave.closest('tr');
        const newId = tr ? (tr.querySelector('[data-inline-id]').value || '').replace(ILLEGAL_CTRL_RE, '').replace(/[\r\n]/g, ' ').trim() : '';
        const newName = tr ? cleanText(tr.querySelector('[data-inline-name]').value || '') : '';
        const prevSnapshot = state.records.map(cloneRecord);
        if (state.mode === 'apps_script' && getGasRun()) {
          const inlineSaveSeq = ++state.outlineInlineSeq;
          state.isSaving = true;
          state.mutationEpoch++;
          inlineSave.disabled = true;
          callGas('updateMember', { phone, id: newId, name: newName }).then((res) => {
            if (res && res.ok) {
              if (state.outlineInlineEditPhone === phone && state.outlineInlineSeq === inlineSaveSeq) {
                state.outlineInlineEditPhone = null;
              }
              applyServerRecords(res.records, res.version);
              pushUndoEntry('行内修改 ' + phone, prevSnapshot, state.records, phone, phone);
              showToast('已行内保存 ' + phone);
            } else {
              showToast('行内保存失败：' + (res && res.message ? res.message : '未知错误'), true);
            }
          }).catch((err) => {
            showToast('行内保存异常：' + (err.message || err), true);
          }).finally(() => {
            state.isSaving = false;
            state.mutationEpoch++;
            if (inlineSave) inlineSave.disabled = false;
          });
        } else {
          const rec = state.records.find((r) => r.phone === phone);
          if (rec) {
            const updatedCopy = Object.assign(cloneRecord(rec), { id: newId, name: newName });
            const finishLocal = () => {
              state.outlineInlineSeq++;
              state.outlineInlineEditPhone = null;
              rec.id = newId;
              rec.name = newName;
              pushUndoEntry('行内修改 ' + phone, prevSnapshot, state.records, phone, phone);
              saveArtifactLocalStorage();
              recomputeAndRenderAll();
              showToast('已行内保存 ' + phone);
            };
            if (state.mode === 'desktop_exe' && state.collab.active) {
              state.isSaving = true;
              inlineSave.disabled = true;
              collabDispatchMutation('updateMember', { payload: updatedCopy }).then((res) => {
                if (!res || !res.ok) {
                  showToast('实时同步行内修改失败：' + (res && res.message ? res.message : '未知错误'), true);
                  return;
                }
                if (res.version) state.collab.version = Number(res.version) || state.collab.version;
                finishLocal();
              }).catch((err) => {
                showToast('实时同步异常：' + (err && err.message ? err.message : err), true);
              }).finally(() => {
                state.isSaving = false;
                if (inlineSave) inlineSave.disabled = false;
              });
            } else {
              finishLocal();
            }
          }
        }
        return;
      }
      const editBtn = e.target.closest('[data-outline-edit]');
      if (editBtn) {
        openEditDrawer(editBtn.getAttribute('data-outline-edit'));
        return;
      }
      const locBtn = e.target.closest('[data-locate-phone]');
      if (locBtn) {
        locateMember(locBtn.getAttribute('data-locate-phone'), false);
        return;
      }
      const locRoot = e.target.closest('[data-locate-root]');
      if (locRoot) {
        locateRoot(locRoot.getAttribute('data-locate-root'));
      }
    });
    document.getElementById('outline-tbody').addEventListener('input', (e) => {
      if (e.target && e.target.matches('[data-inline-id], [data-inline-name]')) {
        state.outlineInlineSeq++;
      }
    });

    // Edit Drawer events (including Region 📌 Lock & Custom Colored Tag Editor)
    document.getElementById('btn-close-drawer').addEventListener('click', closeEditDrawer);
    document.getElementById('edit-drawer').addEventListener('click', (e) => {
      if (e.target === e.currentTarget) { closeEditDrawer(); return; }
      const rmIdx = e.target.closest('[data-drawer-rm-tag]');
      if (rmIdx) {
        const idx = Number(rmIdx.getAttribute('data-drawer-rm-tag'));
        if (idx >= 0 && idx < state.drawerCustomTags.length) {
          state.drawerCustomTags.splice(idx, 1);
          setDrawerDirty(true);
          renderDrawerTagWidgets();
        }
        return;
      }
      const preBtn = e.target.closest('[data-drawer-preset-label]');
      if (preBtn) {
        const lbl = preBtn.getAttribute('data-drawer-preset-label');
        const col = preBtn.getAttribute('data-drawer-preset-color') || 'blue';
        const idx = state.drawerCustomTags.findIndex((t) => t.label === lbl);
        if (idx >= 0) state.drawerCustomTags.splice(idx, 1);
        else state.drawerCustomTags.push({ color: col, label: lbl });
        setDrawerDirty(true);
        renderDrawerTagWidgets();
        return;
      }
      const dotBtn = e.target.closest('[data-drawer-color]');
      if (dotBtn) {
        state.drawerTagColor = dotBtn.getAttribute('data-drawer-color') || 'blue';
        renderDrawerTagWidgets();
      }
    });
    const drawerRegInp = document.getElementById('field-region');
    const drawerRegLock = document.getElementById('field-region-locked');
    if (drawerRegInp) {
      drawerRegInp.addEventListener('input', () => {
        state.drawerSessionSeq++;
        setDrawerDirty(true);
        if (drawerRegLock && drawerRegInp.value.trim()) drawerRegLock.checked = true;
        syncDrawerRegionStatusBadge();
      });
    }
    if (drawerRegLock) {
      drawerRegLock.addEventListener('change', () => {
        state.drawerSessionSeq++;
        setDrawerDirty(true);
        syncDrawerRegionStatusBadge();
      });
    }
    function addDrawerCustomTagFromInput() {
      const inp = document.getElementById('drawer-custom-tag-input');
      if (!inp) return;
      const lbl = inp.value.replace(/[\[\]]/g, '').trim();
      if (!lbl) return;
      if (!state.drawerCustomTags.some((t) => t.label === lbl)) {
        state.drawerCustomTags.push({ color: state.drawerTagColor || 'blue', label: lbl });
        setDrawerDirty(true);
        renderDrawerTagWidgets();
      }
      inp.value = '';
    }
    bindClick('btn-drawer-add-tag', addDrawerCustomTagFromInput);
    const drawerTagInp = document.getElementById('drawer-custom-tag-input');
    if (drawerTagInp) {
      drawerTagInp.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
          e.preventDefault();
          e.stopPropagation();
          addDrawerCustomTagFromInput();
        }
      });
    }

    document.getElementById('drawer-breadcrumb').addEventListener('click', (e) => {
      const bp = e.target.closest('[data-bc-phone]');
      if (bp) { locateMember(bp.getAttribute('data-bc-phone'), true); return; }
      const br = e.target.closest('[data-bc-root]');
      if (br) { locateRoot(br.getAttribute('data-bc-root')); }
    });
    const drawerFields = [
      'field-phone', 'field-parent', 'field-id', 'field-name',
      'field-deposit', 'field-actual-withdraw', 'field-balance', 'field-base',
      'field-note', 'field-reg-time', 'field-raw-withdraw', 'field-total-assets',
      'field-first-deposit', 'field-last-login'
    ];
    for (const fid of drawerFields) {
      const el = document.getElementById(fid);
      if (el) {
        el.addEventListener('input', () => {
          state.drawerSessionSeq++;
          setDrawerDirty(true);
          if (fid === 'field-deposit' || fid === 'field-actual-withdraw' || fid === 'field-parent') updateDrawerCashflowPreview();
        });
      }
    }
    document.getElementById('btn-save-member').addEventListener('click', saveDrawerForm);
    document.getElementById('btn-add-child').addEventListener('click', () => {
      if (state.isDrawerOpen && state.drawerMode === 'edit' && state.drawerPhone) openAddDrawer(state.drawerPhone);
    });
    document.getElementById('btn-focus-subtree').addEventListener('click', () => {
      if (state.isDrawerOpen && state.drawerMode === 'edit' && state.drawerPhone) toggleFocusSubtree(state.drawerPhone);
    });
    document.getElementById('btn-delete-member').addEventListener('click', () => {
      if (state.isDrawerOpen && state.drawerMode === 'edit' && state.drawerPhone) openDeleteModal(state.drawerPhone);
    });

    // Safe Delete Modal events
    document.getElementById('btn-close-delete-modal').addEventListener('click', closeDeleteModal);
    document.getElementById('btn-cancel-delete').addEventListener('click', closeDeleteModal);
    document.getElementById('delete-strategy-reparent').addEventListener('change', syncDeleteModalControls);
    document.getElementById('delete-strategy-cascade').addEventListener('change', syncDeleteModalControls);
    document.getElementById('delete-cascade-confirm').addEventListener('change', syncDeleteModalControls);
    document.getElementById('btn-confirm-delete').addEventListener('click', executeDeleteMember);

    // Incremental Merge Modal events (with M12 Auto IP Geo toggle)
    document.getElementById('btn-close-merge-modal').addEventListener('click', closeMergeModal);
    document.getElementById('btn-cancel-merge').addEventListener('click', closeMergeModal);
    document.getElementById('merge-file-input').addEventListener('change', (e) => {
      const f = e.target.files && e.target.files[0];
      if (f) handleMergeFileChange(f);
    });
    document.getElementById('btn-parse-merge-paste').addEventListener('click', handleMergePasteParse);
    document.getElementById('merge-preserve-parent').addEventListener('change', refreshMergePreview);
    const mergeAutoGeoEl = document.getElementById('merge-auto-geo');
    if (mergeAutoGeoEl) {
      mergeAutoGeoEl.addEventListener('change', () => {
        if (mergeAutoGeoEl.checked && state.mergeParsed) {
          state.mergeParsed.geoSkipped = false;
          resolveMergeIpsIfEnabled(state.mergeParseSeq);
        }
        refreshMergePreview();
      });
    }
    const mergeRefreshGeoEl = document.getElementById('merge-refresh-auto-geo');
    if (mergeRefreshGeoEl) {
      mergeRefreshGeoEl.addEventListener('change', () => {
        if (mergeRefreshGeoEl.checked && state.mergeParsed) {
          state.mergeParsed.geoSkipped = false;
          if (mergeAutoGeoEl) mergeAutoGeoEl.checked = true;
          resolveMergeIpsIfEnabled(state.mergeParseSeq);
        }
        refreshMergePreview();
      });
    }
    const skipGeoBtn = document.getElementById('btn-merge-skip-geo');
    if (skipGeoBtn) {
      skipGeoBtn.addEventListener('click', () => {
        if (!state.mergeParsed) return;
        state.mergeParsed.geoSkipped = true;
        state.mergeParsed.geoLoading = false;
        refreshMergePreview();
        showToast('⏭️ 已跳过联网 IP 解析，可直接点击「确认增量合并」');
      });
    }
    document.getElementById('btn-confirm-merge').addEventListener('click', confirmMerge);

    // Batch Profile Modal events
    document.getElementById('btn-close-batch-modal').addEventListener('click', closeBatchProfileModal);
    document.getElementById('btn-cancel-batch').addEventListener('click', closeBatchProfileModal);
    document.getElementById('btn-confirm-batch-profile').addEventListener('click', confirmBatchProfile);

    // M2 Multi-Select Bar events (batch lock region, batch tag, cut, delete, clear)
    function openMultiBatchPopover(anchorEl, modeType) {
      const menu = document.getElementById('canvas-context-menu');
      if (!menu || !state.multiSelectedPhones.size) return;
      const count = state.multiSelectedPhones.size;
      state.ctxMenuTarget = { kind: 'multi', phones: Array.from(state.multiSelectedPhones) };
      if (modeType === 'region') {
        menu.innerHTML =
          '<div class="px-2.5 py-1 text-xs font-bold text-prim">📌 批量锁定 ' + count + ' 人归属地区（防VPN覆盖）</div>' +
          '<div class="px-2 py-1.5 flex items-center gap-1">' +
            '<input type="text" id="ctx-region-input" class="ie-inp flex-1" placeholder="输入 省·市（如 江苏·南京）" />' +
            '<button type="button" class="pill-btn btn-primary" style="padding:2px 8px;font-size:11px" data-ctx-action="lock-region">📌确认</button>' +
          '</div>';
      } else {
        const presetHtml = PRESET_TAGS.map((pt) => {
          const sp = getTagColorSpec(pt.color);
          return '<button type="button" class="tag-chip cursor-pointer" data-ctx-preset-label="' + escHtml(pt.label) + '" data-ctx-preset-color="' + escHtml(pt.color) + '" style="background:' + sp.bg + ';border-color:' + sp.border + ';color:' + sp.fg + '">＋' + escHtml(pt.label) + '</button>';
        }).join('');
        const dotsHtml = TAG_COLORS.map((c) =>
          '<button type="button" class="tag-color-dot" data-ctx-color="' + c.key + '" data-selected="' + (state.ctxTagColor === c.key ? 'true' : 'false') + '" style="background:' + c.fg + '" title="' + escHtml(c.name) + '"></button>'
        ).join('');
        menu.innerHTML =
          '<div class="px-2.5 py-1 text-xs font-bold text-prim">🏷️ 为已选 ' + count + ' 人批量贴彩色标签</div>' +
          '<div class="px-2 py-1 space-y-1.5">' +
            '<div class="flex flex-wrap gap-1">' + presetHtml + '</div>' +
            '<div class="flex items-center gap-1">' + dotsHtml + '</div>' +
            '<div class="flex items-center gap-1">' +
              '<input type="text" id="ctx-custom-tag-input" class="ie-inp flex-1" placeholder="自定义标签回车批量贴标" />' +
              '<button type="button" class="pill-btn btn-primary" style="padding:2px 8px;font-size:11px" data-ctx-action="add-custom-tag">＋贴标</button>' +
            '</div>' +
          '</div>';
      }
      menu.classList.remove('hidden');
      const r = anchorEl.getBoundingClientRect();
      menu.style.left = Math.max(8, Math.min(window.innerWidth - 260, r.left)) + 'px';
      menu.style.top = Math.max(8, Math.min(window.innerHeight - 180, r.bottom + 6)) + 'px';
      const inp = menu.querySelector('input');
      if (inp) inp.focus();
    }
    bindClick('btn-ms-lock-region', (e) => openMultiBatchPopover(e.currentTarget, 'region'));
    bindClick('btn-ms-add-tag', (e) => openMultiBatchPopover(e.currentTarget, 'tag'));
    bindClick('btn-ms-cut', () => startCutBranches(Array.from(state.multiSelectedPhones)));
    bindClick('btn-ms-delete', () => deleteMultiSelectedBranches());
    bindClick('btn-ms-clear', () => clearMultiSelection(true));

    // M5 Cut Clipboard Bar events
    bindClick('btn-cut-paste-now', () => {
      const targetKey = state.selectedKey || state.selectedPhone;
      if (!targetKey) {
        showToast('请先单击选中要挂接的目标上级（会员或顶层代理线）');
        return;
      }
      pasteCutBranchesTo(targetKey, !!state.selectedIsRoot);
    });
    bindClick('btn-cut-cancel', () => clearCutBranches(false));

    // M3 Custom Context Menu delegated events
    const ctxMenu = document.getElementById('canvas-context-menu');
    if (ctxMenu) {
      ctxMenu.addEventListener('contextmenu', (e) => e.preventDefault());
      ctxMenu.addEventListener('click', async (e) => {
        const t = state.ctxMenuTarget;
        if (!t) return;
        const targetPhones = t.kind === 'multi'
          ? t.phones
          : (t.kind === 'member'
            ? ((state.multiSelectedPhones.has(t.phone) && state.multiSelectedPhones.size > 1) ? Array.from(state.multiSelectedPhones) : [t.phone])
            : []);

        const dotBtn = e.target.closest('[data-ctx-color]');
        if (dotBtn) {
          state.ctxTagColor = dotBtn.getAttribute('data-ctx-color') || 'blue';
          ctxMenu.querySelectorAll('[data-ctx-color]').forEach((d) => {
            d.setAttribute('data-selected', d.getAttribute('data-ctx-color') === state.ctxTagColor ? 'true' : 'false');
          });
          return;
        }
        const presetBtn = e.target.closest('[data-ctx-preset-label]');
        if (presetBtn && targetPhones.length > 0) {
          const lbl = presetBtn.getAttribute('data-ctx-preset-label');
          const col = presetBtn.getAttribute('data-ctx-preset-color') || 'blue';
          closeCanvasContextMenu();
          await toggleMembersCustomTag(targetPhones, col, lbl, targetPhones.length > 1);
          return;
        }
        const actBtn = e.target.closest('[data-ctx-action]');
        if (!actBtn) return;
        const act = actBtn.getAttribute('data-ctx-action');

        if (act === 'lock-region' && targetPhones.length > 0) {
          const inp = document.getElementById('ctx-region-input');
          const val = inp ? inp.value.trim() : '';
          closeCanvasContextMenu();
          await setMembersRegionLocked(targetPhones, val, true);
          return;
        }
        if (act === 'add-custom-tag' && targetPhones.length > 0) {
          const inp = document.getElementById('ctx-custom-tag-input');
          const val = inp ? inp.value.trim() : '';
          if (!val) { showToast('请输入标签文字'); return; }
          closeCanvasContextMenu();
          await toggleMembersCustomTag(targetPhones, state.ctxTagColor || 'blue', val, true);
          return;
        }

        closeCanvasContextMenu();
        if (act === 'inline-edit' && t.kind === 'member') openInlineCardEditor(t.phone);
        else if (act === 'open-drawer' && t.kind === 'member') openEditDrawer(t.phone);
        else if (act === 'add-child') {
          if (t.kind === 'member') openQuickBarForDraft(t.phone, false, 'child');
          else if (t.kind === 'root') openQuickBarForDraft(t.rootName, true, 'child');
        } else if (act === 'add-sibling' && t.kind === 'member') {
          selectCardPure(t.phone, false);
          spawnEnterDraftSibling();
        } else if (act === 'focus-subtree' && t.kind === 'member') toggleFocusSubtree(t.phone);
        else if (act === 'toggle-expand') {
          const key = t.kind === 'root' ? t.rootName : t.phone;
          if (state.expandedSet.has(key)) state.expandedSet.delete(key);
          else state.expandedSet.add(key);
          renderTreeSvg(true);
        } else if (act === 'cut-branch' && targetPhones.length > 0) {
          startCutBranches(targetPhones);
        } else if (act === 'paste-branch') {
          if (t.kind === 'member') pasteCutBranchesTo(t.phone, false);
          else if (t.kind === 'root') pasteCutBranchesTo(t.rootName, true);
        } else if (act === 'export-png') {
          if (t.kind === 'member' && state.focusRootPhone !== t.phone) {
            toggleFocusSubtree(t.phone);
          }
          openPngExportModal();
        } else if (act === 'delete-node') {
          if (targetPhones.length > 1) {
            state.multiSelectedPhones = new Set(targetPhones);
            deleteMultiSelectedBranches();
          } else if (t.kind === 'member') {
            const hasChild = state.records.some((r) => r.phone !== t.phone && r.parent === t.phone);
            if (hasChild) openDeleteModal(t.phone);
            else deleteLeafDirectly(t.phone);
          }
        } else if (act === 'add-member') openAddDrawer();
        else if (act === 'fit-view') fitTreeView();
        else if (act === 'expand-all') { initDefaultExpansion(); renderTreeSvg(true); }
        else if (act === 'back-roots') document.getElementById('btn-back-roots').click();
        else if (act === 'toggle-rainbow') {
          const rb = document.getElementById('btn-rainbow-toggle');
          if (rb) rb.click();
        } else if (act === 'toggle-minimap') {
          state.minimapOpen = !state.minimapOpen;
          syncMinimapVisibility();
        }
      });
      ctxMenu.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
          if (e.target && e.target.id === 'ctx-region-input') {
            e.preventDefault();
            const b = ctxMenu.querySelector('[data-ctx-action="lock-region"]');
            if (b) b.click();
          } else if (e.target && e.target.id === 'ctx-custom-tag-input') {
            e.preventDefault();
            const b = ctxMenu.querySelector('[data-ctx-action="add-custom-tag"]');
            if (b) b.click();
          }
        } else if (e.key === 'Escape') {
          e.preventDefault();
          closeCanvasContextMenu();
        }
      });
    }
    document.addEventListener('pointerdown', (e) => {
      if (ctxMenu && !ctxMenu.classList.contains('hidden')) {
        if (!e.target.closest('#canvas-context-menu') && !e.target.closest('#btn-ms-lock-region') && !e.target.closest('#btn-ms-add-tag')) {
          closeCanvasContextMenu();
        }
      }
      // M10 Outside-click auto-save for Inline Card Editor (outside editor & outside SVG which handles its own click/dblclick)
      if (state.inlineEdit && !e.target.closest('#inline-card-editor') && !e.target.closest('#tree-svg')) {
        closeInlineCardEditor(true);
      }
    });

    // M10 Inline Card Editor events
    const inlineEd = document.getElementById('inline-card-editor');
    if (inlineEd) {
      function addInlineCustomTagFromInput() {
        if (!state.inlineEdit) return;
        const inp = document.getElementById('ie-custom-tag-input');
        if (!inp) return;
        const lbl = inp.value.replace(/[\[\]]/g, '').trim();
        if (!lbl) return;
        if (!state.inlineEdit.tags.some((t) => t.label === lbl)) {
          state.inlineEdit.tags.push({ color: state.inlineEdit.color || 'blue', label: lbl });
          renderInlineTagWidgets();
        }
        inp.value = '';
      }
      bindClick('btn-ie-save', () => commitInlineCardEditor());
      bindClick('btn-ie-cancel', () => closeInlineCardEditor(false));
      bindClick('btn-ie-add-tag', addInlineCustomTagFromInput);
      bindClick('btn-ie-open-drawer', async () => {
        const ph = state.inlineEdit ? state.inlineEdit.phone : null;
        if (state.inlineEdit) await commitInlineCardEditor();
        if (ph) openEditDrawer(ph);
      });
      for (const id of ['ie-deposit', 'ie-actual-withdraw']) {
        const el = document.getElementById(id);
        if (el) el.addEventListener('input', updateInlineCashflowPreview);
      }
      const ieReg = document.getElementById('ie-region');
      if (ieReg) ieReg.addEventListener('input', syncInlineRegionLockBadge);

      inlineEd.addEventListener('click', (e) => {
        if (!state.inlineEdit) return;
        const rm = e.target.closest('[data-ie-rm-tag]');
        if (rm) {
          const idx = Number(rm.getAttribute('data-ie-rm-tag'));
          if (idx >= 0 && idx < state.inlineEdit.tags.length) {
            state.inlineEdit.tags.splice(idx, 1);
            renderInlineTagWidgets();
          }
          return;
        }
        const pre = e.target.closest('[data-ie-preset-label]');
        if (pre) {
          const lbl = pre.getAttribute('data-ie-preset-label');
          const col = pre.getAttribute('data-ie-preset-color') || 'blue';
          const idx = state.inlineEdit.tags.findIndex((t) => t.label === lbl);
          if (idx >= 0) state.inlineEdit.tags.splice(idx, 1);
          else state.inlineEdit.tags.push({ color: col, label: lbl });
          renderInlineTagWidgets();
          return;
        }
        const dot = e.target.closest('[data-ie-color]');
        if (dot) {
          state.inlineEdit.color = dot.getAttribute('data-ie-color') || 'blue';
          renderInlineTagWidgets();
        }
      });
      inlineEd.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
          e.preventDefault();
          e.stopPropagation();
          closeInlineCardEditor(false);
          return;
        }
        if (e.key === 'Enter') {
          e.preventDefault();
          e.stopPropagation();
          if (e.target && e.target.id === 'ie-custom-tag-input') {
            addInlineCustomTagFromInput();
          } else {
            commitInlineCardEditor();
          }
        }
      });
    }

    // M4 Radar Minimap drag-to-pan & hide/show controls
    const mmCanvas = document.getElementById('tree-minimap-canvas');
    if (mmCanvas) {
      let mmDrag = false;
      mmCanvas.addEventListener('pointerdown', (e) => {
        if (e.button !== 0 && e.pointerType === 'mouse') return;
        mmDrag = true;
        try { mmCanvas.setPointerCapture(e.pointerId); } catch (_e) {}
        panViewportFromMinimapEvent(e);
      });
      mmCanvas.addEventListener('pointermove', (e) => {
        if (!mmDrag) return;
        panViewportFromMinimapEvent(e);
      });
      const endMm = (e) => {
        if (!mmDrag) return;
        mmDrag = false;
        try { mmCanvas.releasePointerCapture(e.pointerId); } catch (_e) {}
      };
      mmCanvas.addEventListener('pointerup', endMm);
      mmCanvas.addEventListener('pointercancel', endMm);
    }
    bindClick('btn-minimap-hide', () => {
      state.minimapOpen = false;
      syncMinimapVisibility();
    });
    bindClick('tree-minimap-toggle-btn', () => {
      state.minimapOpen = true;
      syncMinimapVisibility();
    });

    // M13 Dedicated Region Power Radar & 3-Category Anti-VPN Audit Center events
    bindClick('region-gran-province', () => {
      state.regionRadar.granularity = 'province';
      state.regionRadar.selectedKeys = [];
      state.regionRadar.drillKey = '';
      renderRegionRadarView();
    });
    bindClick('region-gran-city', () => {
      state.regionRadar.granularity = 'city';
      state.regionRadar.selectedKeys = [];
      state.regionRadar.drillKey = '';
      renderRegionRadarView();
    });
    const regSortEl = document.getElementById('region-sort-select');
    if (regSortEl) {
      regSortEl.addEventListener('change', (e) => {
        state.regionRadar.sortBy = e.target.value || 'power';
        renderRegionRadarView();
      });
    }
    bindClick('btn-scroll-vpn-audit', () => {
      const p = document.getElementById('vpn-audit-panel');
      if (p && typeof p.scrollIntoView === 'function') p.scrollIntoView({ behavior: 'auto', block: 'start' });
    });
    bindClick('vpn-tab-overseas', () => { state.regionRadar.vpnTab = 'overseas'; renderRegionRadarView(); });
    bindClick('vpn-tab-diffparent', () => { state.regionRadar.vpnTab = 'diffparent'; renderRegionRadarView(); });
    bindClick('vpn-tab-empty', () => { state.regionRadar.vpnTab = 'empty'; renderRegionRadarView(); });

    const viewRegRadar = document.getElementById('view-region-radar');
    if (viewRegRadar) {
      viewRegRadar.addEventListener('change', (e) => {
        const chk = e.target.closest('[data-region-compare]');
        if (!chk) return;
        const key = chk.getAttribute('data-region-compare');
        const list = (state.regionRadar.selectedKeys || []).slice();
        if (chk.checked) {
          if (!list.includes(key)) {
            if (list.length >= 5) {
              chk.checked = false;
              showToast('雷达图最多同时叠加对比 5 个地区，请先取消勾选一个地区');
              return;
            }
            list.push(key);
          }
        } else {
          const idx = list.indexOf(key);
          if (idx >= 0) list.splice(idx, 1);
        }
        state.regionRadar.selectedKeys = list;
        renderRegionRadarView();
      });

      viewRegRadar.addEventListener('click', async (e) => {
        const jumpBtn = e.target.closest('[data-region-tree-jump]');
        if (jumpBtn) {
          const key = jumpBtn.getAttribute('data-region-tree-jump');
          const gran = jumpBtn.getAttribute('data-region-gran') || 'province';
          const filterVal = key === '(未标注地区)' ? 'EMPTY_REGION' : ((gran === 'city' ? 'CITY:' : 'PROV:') + key);
          state.tagFilter = filterVal;
          refreshTagFilterSelect();
          const sel = document.getElementById('tag-filter');
          if (sel) sel.value = filterVal;
          // Ensure matching members are expanded so they glow brightly in the tree!
          if (state.metrics) {
            for (const r of state.records) {
              if (recordMatchesTagFilter(r, filterVal)) {
                const xm = state.metrics.byPhone[r.phone];
                if (xm) {
                  state.expandedSet.add(xm.topAgency);
                  for (const ap of getAncestorPhones(r.phone)) state.expandedSet.add(ap);
                }
              }
            }
          }
          switchView('tree');
          renderTreeSvg(true);
          showToast('🌳 已在树状图高亮「' + key + '」全部成员（下拉框切回「全部」可取消高亮）');
          return;
        }
        const drillBtn = e.target.closest('[data-region-drill]');
        if (drillBtn) {
          state.regionRadar.drillKey = drillBtn.getAttribute('data-region-drill') || '';
          renderRegionRadarView();
          const dp = document.getElementById('region-drilldown-panel');
          if (dp && typeof dp.scrollIntoView === 'function') dp.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
          return;
        }
        const locBtn = e.target.closest('[data-locate-phone]');
        if (locBtn) {
          locateMember(locBtn.getAttribute('data-locate-phone'), false);
          return;
        }
        const vpnQuick = e.target.closest('[data-vpn-set-phone]');
        if (vpnQuick) {
          const ph = vpnQuick.getAttribute('data-vpn-set-phone');
          const reg = vpnQuick.getAttribute('data-vpn-set-region');
          await setMembersRegionLocked([ph], reg, true);
          return;
        }
        const vpnMan = e.target.closest('[data-vpn-manual-lock]');
        if (vpnMan) {
          const ph = vpnMan.getAttribute('data-vpn-manual-lock');
          const tr = vpnMan.closest('tr');
          const inp = tr ? tr.querySelector('[data-vpn-input]') : null;
          const val = inp ? inp.value.trim() : '';
          if (!val) { showToast('请输入真实省·市（如 江苏·南京）'); return; }
          await setMembersRegionLocked([ph], val, true);
        }
      });

      viewRegRadar.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && e.target && e.target.matches('[data-vpn-input]')) {
          e.preventDefault();
          const ph = e.target.getAttribute('data-vpn-input');
          const val = e.target.value.trim();
          if (ph && val) setMembersRegionLocked([ph], val, true);
        }
      });
    }

    // Global Keyboard Shortcuts (XMind Pro Complete Set):
    // ↑↓←→ = tree nav (no forced drawer) | Space = fold/unfold | F2 = full drawer | Ctrl+Enter = focus subtree
    // Tab = add child | Enter = add sibling (or confirm delete modal) | Backspace/Delete = delete leaf/branch/multi
    // Ctrl+X/V = cut/paste branches | Ctrl+F = search | Ctrl+Z/Y = Undo/Redo | Esc = priority cancel cascade
    document.addEventListener('keydown', (e) => {
      const mod = e.ctrlKey || e.metaKey;
      const k = String(e.key || '').toLowerCase();

      // Ctrl+F: Focus top search box instead of browser Find bar
      if (mod && k === 'f' && !hasOpenModal()) {
        const sInp = document.getElementById('search-input');
        if (sInp) {
          e.preventDefault();
          sInp.focus();
          sInp.select();
          return;
        }
      }

      if (mod && !isTypingInForm(document.activeElement) && !hasOpenModal()) {
        if (k === 'z') {
          e.preventDefault();
          if (e.shiftKey) performRedo();
          else performUndo();
          return;
        }
        if (k === 'y') {
          e.preventDefault();
          performRedo();
          return;
        }
        if (k === 'x' && state.activeView === 'tree' && !state.inlineEdit) {
          const targets = state.multiSelectedPhones.size > 0
            ? Array.from(state.multiSelectedPhones)
            : ((!state.selectedIsRoot && (state.selectedKey || state.selectedPhone)) ? [state.selectedKey || state.selectedPhone] : []);
          if (targets.length > 0) {
            e.preventDefault();
            startCutBranches(targets);
            return;
          }
        }
        if (k === 'v' && state.activeView === 'tree' && !state.inlineEdit && state.cutBranchPhones && state.cutBranchPhones.length > 0) {
          const tKey = state.selectedKey || state.selectedPhone;
          if (tKey) {
            e.preventDefault();
            pasteCutBranchesTo(tKey, !!state.selectedIsRoot);
            return;
          }
        }
        if (e.key === 'Enter' && state.activeView === 'tree' && !state.inlineEdit) {
          const ph = !state.selectedIsRoot ? (state.selectedKey || state.selectedPhone) : null;
          if (ph && state.metrics && state.metrics.byPhone[ph]) {
            e.preventDefault();
            toggleFocusSubtree(ph);
            return;
          }
        }
      }

      if (state.mode === 'desktop_exe' && mod) {
        if (k === 'o') {
          if (IS_WEB_SERVER) return;
          e.preventDefault();
          desktopOpenFile();
          return;
        }
        if (k === 's') {
          e.preventDefault();
          if (IS_WEB_SERVER) {
            showToast('☁️ 云端模式每次编辑已实时写入服务器主表（点击顶部「下载最新 Excel」可导出备份）');
            return;
          }
          if (e.shiftKey) desktopSaveAsFile();
          else desktopSaveFile();
          return;
        }
      }

      if (e.key === 'Escape') {
        const svgElRef = document.getElementById('tree-svg');
        if (state.dragSession && state.dragSession.active && svgElRef && typeof svgElRef.__cancelDrag === 'function') {
          e.preventDefault();
          svgElRef.__cancelDrag();
          showToast('已取消拖动');
          return;
        }
        if (ctxMenu && !ctxMenu.classList.contains('hidden')) {
          e.preventDefault();
          closeCanvasContextMenu();
          return;
        }
        if (state.inlineEdit) {
          e.preventDefault();
          closeInlineCardEditor(false);
          return;
        }
        if (state.draftNode) {
          e.preventDefault();
          cancelQuickDraft(true);
          return;
        }
        if (document.getElementById('drop-action-modal') && !document.getElementById('drop-action-modal').classList.contains('hidden')) closeDropActionModal();
        else if (document.getElementById('web-invite-modal') && !document.getElementById('web-invite-modal').classList.contains('hidden')) closeWebInviteModal();
        else if (document.getElementById('web-backups-modal') && !document.getElementById('web-backups-modal').classList.contains('hidden')) closeWebBackupsModal();
        else if (document.getElementById('collab-room-modal') && !document.getElementById('collab-room-modal').classList.contains('hidden')) closeCollabRoomModal();
        else if (document.getElementById('png-export-modal') && !document.getElementById('png-export-modal').classList.contains('hidden')) closePngExportModal();
        else if (document.getElementById('gh-conflict-modal') && !document.getElementById('gh-conflict-modal').classList.contains('hidden')) closeGhConflictModal();
        else if (document.getElementById('gh-settings-modal') && !document.getElementById('gh-settings-modal').classList.contains('hidden')) closeGhSettingsModal();
        else if (!document.getElementById('delete-modal').classList.contains('hidden')) closeDeleteModal();
        else if (!document.getElementById('merge-modal').classList.contains('hidden')) closeMergeModal();
        else if (!document.getElementById('batch-profile-modal').classList.contains('hidden')) closeBatchProfileModal();
        else if (state.cutBranchPhones && state.cutBranchPhones.length > 0) clearCutBranches(false);
        else if (state.multiSelectedPhones && state.multiSelectedPhones.size > 0) clearMultiSelection(true);
        else if (state.isDrawerOpen) closeEditDrawer();
        return;
      }

      // F2: Open full right-side Edit Drawer for currently selected member
      if (e.key === 'F2' && !mod && !e.altKey) {
        if (state.activeView === 'tree' && !hasOpenModal() && !isTypingInForm(document.activeElement)) {
          const ph = !state.selectedIsRoot ? (state.selectedKey || state.selectedPhone) : null;
          if (ph && state.metrics && state.metrics.byPhone[ph]) {
            e.preventDefault();
            if (state.inlineEdit) closeInlineCardEditor(true);
            openEditDrawer(ph);
            return;
          }
        }
      }

      // Space: Toggle fold / unfold on currently selected card or L0 root
      if (e.key === ' ' && !mod && !e.altKey) {
        if (state.activeView === 'tree' && !state.draftNode && !state.inlineEdit && !hasOpenModal() && !isTypingInForm(document.activeElement)) {
          const curKey = state.selectedKey || state.selectedPhone;
          if (curKey && state.metrics) {
            const hasKids = state.selectedIsRoot
              ? ((state.metrics.rootChildren[curKey] || []).length > 0)
              : ((state.metrics.childrenByPhone[curKey] || []).length > 0);
            if (hasKids) {
              e.preventDefault();
              if (state.expandedSet.has(curKey)) state.expandedSet.delete(curKey);
              else state.expandedSet.add(curKey);
              renderTreeSvg(true);
              return;
            }
          }
        }
      }

      // Arrow keys: Pure XMind tree navigation (NEVER forces right drawer open!)
      if ((e.key === 'ArrowUp' || e.key === 'ArrowDown' || e.key === 'ArrowLeft' || e.key === 'ArrowRight') && !mod && !e.altKey) {
        if (state.activeView === 'tree' && !state.draftNode && !state.inlineEdit && !hasOpenModal() && !isTypingInForm(document.activeElement)) {
          e.preventDefault();
          navigateTreeByArrow(e.key);
          return;
        }
      }

      // Enter confirms delete modal when open and button enabled
      if (e.key === 'Enter' && !mod && !e.altKey) {
        const delModal = document.getElementById('delete-modal');
        if (delModal && !delModal.classList.contains('hidden')) {
          const btnOk = document.getElementById('btn-confirm-delete');
          if (btnOk && !btnOk.disabled) {
            e.preventDefault();
            executeDeleteMember();
          }
          return;
        }
      }

      // Backspace / Delete: Multi-select batch delete OR single leaf/branch delete
      if ((e.key === 'Backspace' || e.key === 'Delete') && !mod && !e.altKey) {
        if (state.activeView === 'tree' && !state.draftNode && !state.inlineEdit && !hasOpenModal() && !isTypingInForm(document.activeElement)) {
          if (state.multiSelectedPhones && state.multiSelectedPhones.size > 0) {
            e.preventDefault();
            deleteMultiSelectedBranches();
            return;
          }
          const targetPhone = !state.selectedIsRoot ? (state.selectedKey || state.selectedPhone) : null;
          if (targetPhone && state.metrics && state.metrics.byPhone[targetPhone]) {
            e.preventDefault();
            const hasChild = state.records.some((r) => r.phone !== targetPhone && r.parent === targetPhone);
            if (!hasChild) {
              deleteLeafDirectly(targetPhone);
            } else {
              openDeleteModal(targetPhone);
            }
            return;
          }
        }
      }

      if (e.key === 'Tab' && !e.ctrlKey && !e.metaKey && !e.altKey) {
        if (state.activeView === 'tree' && !state.draftNode && !state.inlineEdit && !hasOpenModal() && !isTypingInForm(document.activeElement)) {
          if (state.selectedKey || state.selectedPhone || state.focusRootPhone) {
            e.preventDefault();
            spawnTabDraftChild();
            return;
          }
        }
      }

      if (e.key === 'Enter' && !e.ctrlKey && !e.metaKey && !e.altKey && !e.shiftKey) {
        const active = document.activeElement;
        const vpBox = document.getElementById('tree-viewport-box');
        const canvasFocused = active === vpBox || active === document.body;
        if (state.activeView === 'tree' && !state.draftNode && !state.inlineEdit && !hasOpenModal() && canvasFocused && !isTypingInForm(active)) {
          if (!state.selectedIsRoot && (state.selectedKey || state.selectedPhone)) {
            e.preventDefault();
            spawnEnterDraftSibling();
            return;
          }
        }
      }
    });

    // Unsaved document exit guard in Desktop EXE mode (bypassed in Web Server Mode & during intentional self-update restart)
    window.addEventListener('beforeunload', (e) => {
      if (state.mode === 'desktop_exe' && !IS_WEB_SERVER && state.isDocDirty && !state.isSelfUpdating) {
        e.preventDefault();
        e.returnValue = '';
      }
    });

    // Live themechange listener (generative_ui host & TreeApp/Desktop theme toggle)
    window.addEventListener('themechange', () => {
      if (state.activeView === 'tree') renderTreeSvg(false);
    });

    // Resize updates ruler & minimap cleanly
    window.addEventListener('resize', () => {
      if (state.activeView === 'tree') {
        syncLevelRuler();
        renderTreeMinimap();
      }
    });
  }

  /* =========================================================================
   * 14. Read-Only Diagnostic Hook & Boot
   * ========================================================================= */
  window.__TREE_APP__ = {
    getMetrics(thresholdOverride) {
      if (thresholdOverride !== undefined && thresholdOverride !== null) {
        return computeThreeLens(state.records.map((r) => Object.assign({}, r)), Number(thresholdOverride));
      }
      return state.metrics;
    },
    getRegionMetrics(granularity) {
      return computeRegionPowerMetrics(granularity || state.regionRadar.granularity);
    },
    getState() {
      return {
        mode: state.mode,
        isWebServer: IS_WEB_SERVER,
        version: state.version,
        appVersion: state.appVersion,
        activeView: state.activeView,
        activeLens: state.activeLens,
        stagnantThreshold: state.stagnantThreshold,
        cardDensity: state.cardDensity,
        lodMode: state.lodMode,
        agencyFilter: state.agencyFilter,
        tagFilter: state.tagFilter,
        rainbowBranches: state.rainbowBranches,
        minimapOpen: state.minimapOpen,
        focusRootPhone: state.focusRootPhone,
        selectedPhone: state.selectedPhone,
        selectedKey: state.selectedKey,
        selectedIsRoot: state.selectedIsRoot,
        multiSelectedPhones: Array.from(state.multiSelectedPhones || []),
        cutBranchPhones: (state.cutBranchPhones || []).slice(),
        inlineEditPhone: state.inlineEdit ? state.inlineEdit.phone : null,
        hasDraftNode: !!state.draftNode,
        drawerPhone: state.drawerPhone,
        recordCount: state.records.length,
        visibleNodeCount: state.lastLayout ? state.lastLayout.nodes.length : 0,
        viewport: Object.assign({}, state.viewport),
        expandedCount: state.expandedSet.size,
        undoCount: state.undoStack.length,
        redoCount: state.redoStack.length,
        collabActive: state.collab.active,
        collabMode: state.collab.mode,
        collabVersion: state.collab.version,
        collabOnlineCount: state.collab.onlineUsers ? state.collab.onlineUsers.length : 0,
        collabSupportsShare: !!state.collab.supportsShare,
        collabIsAdmin: !!state.collab.isAdmin,
        collabIsReadOnly: isReadOnlySession(),
        isDrawerOpen: state.isDrawerOpen,
        isDrawerDirty: state.isDrawerDirty,
        isDocDirty: state.isDocDirty,
        isSelfUpdating: state.isSelfUpdating,
        docFileName: state.docFileName,
        docFilePath: state.docFilePath
      };
    },
    getRecords() {
      return state.records.map((r) => Object.assign({}, r));
    },
    performUndo() {
      return performUndo();
    },
    performRedo() {
      return performRedo();
    },
    triggerPeerPoll() {
      return pollPeerVersion();
    },
    handleSmartDroppedFile(file) {
      return handleSmartDroppedFile(file);
    }
  };

  async function boot() {
    initAppsScriptTheme();
    wireSvgPanZoomAndClicks();
    wireAllUiEvents();
    syncUndoRedoButtons();

    const modeBadge = document.getElementById('mode-badge');
    if (state.mode === 'desktop_exe' && IS_WEB_SERVER) {
      // Dedicated Server Unified Web + 50ms Sync Hub Mode
      state.appVersion = (typeof window !== 'undefined' && window.__APP_VERSION__) ? String(window.__APP_VERSION__) : state.appVersion;
      if (modeBadge) modeBadge.textContent = (IS_WEB_READONLY ? '云端只读版 ' : '云端实时版 ') + state.appVersion;
      const hideIds = [
        'btn-file-open', 'btn-file-save', 'btn-file-save-as',
        'doc-filename-badge', 'doc-dirty-dot',
        'btn-open-collab', 'btn-gh-check-update', 'btn-open-gsheet-sync', 'btn-open-gh-settings'
      ];
      for (const hid of hideIds) {
        const el = document.getElementById(hid);
        if (el) el.classList.add('hidden');
      }
      const showIds = [
        'web-server-badge', 'btn-web-change-nick', 'btn-share-collab-link',
        'btn-web-download-xlsx', 'btn-web-copy-invite', 'btn-web-backups', 'btn-web-logout'
      ];
      for (const sid of showIds) {
        const el = document.getElementById(sid);
        if (el) el.classList.remove('hidden');
      }
      const webNick = (typeof window !== 'undefined' && window.__WEB_NICKNAME__) ? String(window.__WEB_NICKNAME__) : '协作成员';
      applyReadOnlyUiState();
      syncWebNicknameButton();
      await collabConnectWebServer(webNick);
    } else if (state.mode === 'desktop_exe') {
      if (modeBadge) modeBadge.textContent = '桌面独立版';
      state.initialRecordsCount = Array.isArray(window.__INITIAL_COMPACT__) ? window.__INITIAL_COMPACT__.length : 0;
      let loaded = false;
      let autoCollabCfg = null;
      let hasRecoveryDraft = false;
      try {
        const res = await desktopApi('/api/state');
        if (res && res.ok) {
          state.appVersion = res.appVersion || state.appVersion;
          if (modeBadge) modeBadge.textContent = '桌面独立版 ' + state.appVersion;
          if (res.collabConfig && res.collabConfig.nickname) {
            state.collab.nickname = res.collabConfig.nickname;
          }
          if (res.collabConfig && res.collabConfig.autoConnect && res.collabConfig.url && res.collabConfig.key) {
            autoCollabCfg = res.collabConfig;
          }
          if (Array.isArray(res.records) && res.records.length > 0) {
            state.records = normalizeIncomingRecords(res.records);
            loaded = true;
          } else {
            state.records = hydrateCompactRecords(window.__INITIAL_COMPACT__ || []);
            loaded = true;
          }
          const defaultDocName = state.records.length > 0 ? '内置初始数据' : '空白工作区';
          markDocDirty(!!res.isDirty, res.fileName || defaultDocName, res.filePath || '');
          // Private preloaded EXE: bootstrap embedded records to persistent %APPDATA% workspace
          // so future public auto-updates never lose user data!
          if (!res.filePath && state.records.length > 0 && state.initialRecordsCount > 0) {
            try {
              const bootRes = await desktopApi('/api/doc/bootstrap-embedded', { records: state.records });
              if (bootRes && bootRes.ok && bootRes.filePath) {
                markDocDirty(false, bootRes.fileName || 'local_workspace.xlsx', bootRes.filePath);
              }
            } catch (_be) {}
          }
          if (res.hasPendingRecovery) {
            hasRecoveryDraft = true;
            const rb = document.getElementById('pending-recovery-banner');
            const rt = document.getElementById('pending-recovery-text');
            if (rt) {
              rt.textContent = '🛡️ 已从更新前持久快照完整恢复 ' + state.records.length + ' 条会员数据' +
                (res.isDirty ? '（含未保存修改，重复重启亦不丢失，请按 Ctrl+S 保存到本地表格）' : '（当前来自更新前工作区副本，可点「另存为」保存到您指定的目录）');
            }
            if (rb) rb.classList.remove('hidden');
          }
          if (res.recoveredAfterUpdate) {
            showToast(res.isDirty
              ? ('🎉 软件已自动更新至 ' + state.appVersion + '，并已完整恢复您更新前未保存的编辑进度（请按 Ctrl+S 保存）！')
              : ('🎉 软件已自动更新至 ' + state.appVersion + '，原有 ' + state.records.length + ' 条数据已完整载入！'));
          }
        }
      } catch (_err) {}
      if (!loaded) {
        state.records = hydrateCompactRecords(window.__INITIAL_COMPACT__ || []);
        markDocDirty(false, state.records.length > 0 ? '内置初始数据' : '空白工作区', '');
      }
      if (state.records.length > 0) {
        desktopApi('/api/init-baseline', { records: state.records }).catch(() => {});
      }
      state.metrics = computeThreeLens(state.records, state.stagnantThreshold);
      initDefaultExpansion();
      recomputeAndRenderAll();
      resetViewportToOrigin();
      // Auto-connect to dedicated cloud server on launch (preserving unsaved recovery drafts first!)
      if (autoCollabCfg && !hasRecoveryDraft) {
        await collabJoinLanRoom(
          autoCollabCfg.url,
          autoCollabCfg.key,
          autoCollabCfg.nickname || state.collab.nickname || '管理员',
          { silentAuto: true }
        );
      }
      window.setTimeout(() => desktopCheckGithubUpdates(false), 700);
      // 15-minute quiet background update checker (never interrupts user work)
      state.bgUpdateTimer = window.setInterval(() => {
        if (!document.hidden && !state.isSelfUpdating) desktopCheckGithubUpdates(false);
      }, 15 * 60 * 1000);
    } else if (state.mode === 'apps_script') {
      if (modeBadge) modeBadge.textContent = 'Google Sheets 协作版';
      if (getGasRun()) {
        const bootEpoch = state.mutationEpoch;
        let staleBoot = false;
        try {
          const res = await callGas('getTreeState');
          if (res && res.ok) {
            const incomingVer = Number(res.version || 1);
            staleBoot = state.mutationEpoch !== bootEpoch || (state.version !== null && incomingVer < state.version);
            if (!state.currentUser && res.currentUser) state.currentUser = res.currentUser;
            if (!state.spreadsheetUrl && res.spreadsheetUrl) state.spreadsheetUrl = res.spreadsheetUrl;
            const linkEl = document.getElementById('link-spreadsheet');
            if (linkEl && state.spreadsheetUrl && /^https?:\/\//i.test(state.spreadsheetUrl)) {
              linkEl.href = state.spreadsheetUrl;
              linkEl.classList.remove('hidden');
            }
            if (!staleBoot) {
              state.version = incomingVer;
              state.records = normalizeIncomingRecords(res.records || []);
              state.lastPollRowCount = null;
            }
          } else {
            staleBoot = state.mutationEpoch !== bootEpoch;
            showToast('加载初始协作数据失败：' + (res && res.message ? res.message : '未知错误'), true);
          }
        } catch (err) {
          staleBoot = state.mutationEpoch !== bootEpoch;
          showToast('连接 Apps Script 失败：' + (err && err.message ? err.message : err), true);
        }
        if (!staleBoot) {
          state.metrics = computeThreeLens(state.records, state.stagnantThreshold);
          initDefaultExpansion();
          recomputeAndRenderAll();
          resetViewportToOrigin();
        }
        state.peerPollTimer = window.setInterval(() => {
          if (!document.hidden) pollPeerVersion();
        }, 15000);
      } else {
        const offline = document.getElementById('gas-offline-banner');
        const offlineTxt = document.getElementById('gas-offline-text');
        if (offline && offlineTxt) {
          offlineTxt.textContent = 'ℹ️ 当前未运行在 Google Apps Script Web App 容器内（未检测到 google.script.run）。请将本页粘贴至 Google Sheets → 扩展程序 → Apps Script 的 TreeApp.html 中运行，或打开独立 Windows EXE / 交互预览版。';
          offline.classList.remove('hidden');
        }
        state.records = [];
        state.metrics = computeThreeLens(state.records, state.stagnantThreshold);
        recomputeAndRenderAll();
        resetViewportToOrigin();
      }
    } else {
      if (modeBadge) modeBadge.textContent = '交互预览版';
      state.initialRecordsCount = Array.isArray(window.__INITIAL_COMPACT__) ? window.__INITIAL_COMPACT__.length : 0;
      const resetBtnEl = document.getElementById('btn-reset-demo');
      if (resetBtnEl) {
        resetBtnEl.title = '清除本地修改恢复初始数据（共 ' + state.initialRecordsCount + ' 条）';
      }
      state.records = loadArtifactInitialRecords();
      state.metrics = computeThreeLens(state.records, state.stagnantThreshold);
      initDefaultExpansion();
      recomputeAndRenderAll();
      resetViewportToOrigin();
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})();
</script>"""


def render_html(
    mode: str,
    compact_records: list[list[Any]] | None = None,
) -> str:
    """Render 'artifact', 'apps_script', or 100%-offline 'desktop_exe' HTML from the shared template core."""
    if mode not in ("artifact", "apps_script", "desktop_exe"):
        raise ValueError(f"Unsupported mode: {mode!r}")

    if mode == "desktop_exe":
        if compact_records is None:
            compact_records = []
        compact_json = _escape_json_for_script(compact_records)
        head_extra = f"{_build_standalone_theme_style()}\n  {_build_offline_tailwind_css()}"
        tailwind_tag = ""
        initial_data_script = (
            "<script>\n"
            "window.__APP_MODE__ = 'desktop_exe';\n"
            "window.__RUNTIME_MODE__ = 'desktop_exe';\n"
            f"window.__INITIAL_COMPACT__ = {compact_json};\n"
            "</script>"
        )
    elif mode == "artifact":
        if compact_records is None:
            raise ValueError("compact_records is required for artifact mode")
        compact_json = _escape_json_for_script(compact_records)
        head_extra = ""
        tailwind_tag = f'  <script src="{TAILWIND_CDN_URL}"></script>\n'
        initial_data_script = (
            "<script>\n"
            "window.__APP_MODE__ = 'artifact';\n"
            "window.__RUNTIME_MODE__ = 'artifact';\n"
            f"window.__INITIAL_COMPACT__ = {compact_json};\n"
            "</script>"
        )
    else:
        head_extra = _build_standalone_theme_style()
        tailwind_tag = f'  <script src="{TAILWIND_CDN_URL}"></script>\n'
        initial_data_script = (
            "<script>\n"
            "window.__APP_MODE__ = 'apps_script';\n"
            "window.__RUNTIME_MODE__ = 'apps_script';\n"
            "window.__INITIAL_COMPACT__ = null;\n"
            "</script>"
        )

    body_html = _build_html_body(mode)
    shared_css = _build_shared_css()
    app_js = _build_app_js()

    html = (
        "<!DOCTYPE html>\n"
        '<html lang="zh-CN">\n'
        "<head>\n"
        '  <meta charset="UTF-8" />\n'
        '  <meta name="viewport" content="width=device-width, initial-scale=1.0" />\n'
        "  <title>会员层级树状图与团队战力诊断系统</title>\n"
        f"{tailwind_tag}"
        f"  {head_extra}\n"
        f"  {shared_css}\n"
        "</head>\n"
        '<body class="bg-[var(--background,#f8fafc)] text-[var(--foreground,#0f172a)] antialiased p-0 m-0">\n'
        f"{body_html}\n"
        f"{initial_data_script}\n"
        f"{app_js}\n"
        "</body>\n"
        "</html>\n"
    )
    return html


def _sanity_check_generated(
    tree_html: str,
    artifact_html: str,
    desktop_html: str,
    row_count: int,
    *,
    zero_data_desktop: bool = True,
    pii_phones: list[str] | None = None,
) -> None:
    """Fast self-check on generated outputs to catch template regressions and PII leaks immediately."""
    if re.search(r"(?<![\w-]):root\b", artifact_html):
        raise AssertionError("Artifact HTML must NOT contain any `:root` rule or comment")
    if "--vscode-" in artifact_html or "--app-" in artifact_html:
        raise AssertionError("Artifact HTML must NOT reference host-internal --vscode- or --app- tokens")
    if "<agent-embed" in artifact_html or "<agent-embed" in tree_html or "<agent-embed" in desktop_html:
        raise AssertionError("HTML outputs must NOT contain <agent-embed>")
    if "window.__INITIAL_COMPACT__ = null;" not in tree_html:
        raise AssertionError("TreeApp.html must omit embedded compact dataset")
    if row_count > 0 and "window.__INITIAL_COMPACT__ = [" not in artifact_html:
        raise AssertionError("Artifact HTML must embed compact dataset")
    if zero_data_desktop:
        if "window.__INITIAL_COMPACT__ = [];" not in desktop_html:
            raise AssertionError("Public zero-data desktop_app.html MUST have window.__INITIAL_COMPACT__ = [];")
        if pii_phones:
            leaked = [p for p in pii_phones if p and len(p) >= 7 and p in desktop_html]
            if leaked:
                raise AssertionError(f"ZERO-PII VIOLATION: {len(leaked)} customer phones leaked in desktop_app.html: {leaked[:5]}")
            leaked_tree = [p for p in pii_phones if p and len(p) >= 7 and p in tree_html]
            if leaked_tree:
                raise AssertionError(f"ZERO-PII VIOLATION: {len(leaked_tree)} customer phones leaked in TreeApp.html: {leaked_tree[:5]}")
    else:
        if row_count > 0 and "window.__INITIAL_COMPACT__ = [" not in desktop_html:
            raise AssertionError("Desktop HTML must embed initial compact dataset")
    if re.search(r"<script[^>]+src=[\"']https?://", desktop_html, re.IGNORECASE):
        raise AssertionError("Desktop EXE HTML must have ZERO external <script src=http...> dependencies")
    if re.search(r"<link[^>]+href=[\"']https?://", desktop_html, re.IGNORECASE):
        raise AssertionError("Desktop EXE HTML must have ZERO external <link href=http...> dependencies")


def build_all(
    records: list[dict[str, Any]],
    metrics: dict[str, Any],
    compact_records: list[list[Any]],
    *,
    tree_app_path: Path | str = DEFAULT_TREE_APP_PATH,
    artifact_path: Path | str = DEFAULT_ARTIFACT_PATH,
    desktop_html_path: Path | str = DEFAULT_DESKTOP_HTML_PATH,
    zero_data_desktop: bool = True,
) -> dict[str, Path]:
    """Build TreeApp.html, member_hierarchy_tree.html, and 100%-offline zero-PII desktop_app.html atomically."""
    tree_path = Path(tree_app_path)
    art_path = Path(artifact_path)
    desk_path = Path(desktop_html_path)

    tree_html = render_html("apps_script", compact_records=None)
    artifact_html = render_html("artifact", compact_records=compact_records)
    desktop_compact = [] if zero_data_desktop else compact_records
    desktop_html = render_html("desktop_exe", compact_records=desktop_compact)
    pii_phones = [str(r.get("phone", "")).strip() for r in records if r.get("phone")]
    _sanity_check_generated(
        tree_html,
        artifact_html,
        desktop_html,
        len(compact_records),
        zero_data_desktop=zero_data_desktop,
        pii_phones=pii_phones,
    )

    _atomic_write_text(tree_path, tree_html)
    _atomic_write_text(art_path, artifact_html)
    _atomic_write_text(desk_path, desktop_html)

    ref_date = metrics.get("refDate", "") if isinstance(metrics, dict) else ""
    print(
        f"[M3 FRONTEND OK] TreeApp.html ({len(tree_html.encode('utf-8')):,} B) | "
        f"member_hierarchy_tree.html ({len(artifact_html.encode('utf-8')):,} B) | "
        f"desktop_app.html ({len(desktop_html.encode('utf-8')):,} B, zero_data={zero_data_desktop}) | "
        f"rows={len(records)} refDate={ref_date}"
    )
    return {"tree_app": tree_path, "artifact": art_path, "desktop_html": desk_path}


def main() -> int:
    """Standalone entrypoint: load dataset via build_collab_workspace and generate all 3 UIs."""
    import argparse
    parser = argparse.ArgumentParser(description="Build TreeApp.html, artifact preview HTML, and zero-PII desktop_app.html")
    parser.add_argument("--embedded-desktop", action="store_true", help="Embed dataset into desktop_app.html instead of zero-data public mode")
    parser.add_argument("--zero-data-only", action="store_true", help="Build ONLY zero-data desktop_app.html and TreeApp.html without reading any Excel")
    args = parser.parse_args()

    if args.zero_data_only:
        repo_root = Path(__file__).resolve().parent
        tree_out = repo_root / "apps_script" / "TreeApp.html"
        desk_out = repo_root / "desktop_exe" / "assets" / "desktop_app.html"
        tree_html = render_html("apps_script", compact_records=None)
        desktop_html = render_html("desktop_exe", compact_records=[])
        if "window.__INITIAL_COMPACT__ = [];" not in desktop_html:
            raise AssertionError("desktop_app.html must be zero-data")
        if re.search(r"<script[^>]+src=[\"']https?://", desktop_html, re.IGNORECASE):
            raise AssertionError("desktop_app.html must have zero external scripts")
        _atomic_write_text(tree_out, tree_html)
        _atomic_write_text(desk_out, desktop_html)
        print(
            f"[ZERO-DATA BUILD OK] {tree_out} ({len(tree_html.encode('utf-8')):,} B) | "
            f"{desk_out} ({len(desktop_html.encode('utf-8')):,} B)"
        )
        return 0

    import build_collab_workspace as bcw

    source_path = bcw.DEFAULT_OUTPUT_XLSX if Path(bcw.DEFAULT_OUTPUT_XLSX).exists() else bcw.DEFAULT_SOURCE_XLSX
    records = bcw.validate_and_enrich(bcw.load_source_xlsx(source_path))
    metrics = bcw.compute_three_lens(records, stagnant_threshold=bcw.DEFAULT_STAGNANT_THRESHOLD)
    compact = bcw.export_compact_records(records)
    build_all(records=records, metrics=metrics, compact_records=compact, zero_data_desktop=not args.embedded_desktop)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
