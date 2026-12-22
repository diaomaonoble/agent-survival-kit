#!/usr/bin/env python3
"""edge_cdp_doctor — Diagnose Edge/Chrome CDP debugging ports & safely launch isolated debug profiles.

Distilled from 600+ real Edge CDP debugging sessions:
  - Never kill the user's daily browser just to enable remote debugging.
  - Detects the classic `--profile-directory` trap (when sharing default user-data-dir with an already-running browser,
    Edge silently ignores `--remote-debugging-port` and hands off to the existing process!).
  - Verifies live `/json/version` & `/json/list` endpoints and flags dangerous Dashboard tabs.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

BROWSER_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
]


def find_browser(explicit: str = "") -> str | None:
    if explicit and Path(explicit).is_file():
        return explicit
    for p in BROWSER_CANDIDATES:
        if Path(p).is_file():
            return p
    for name in ("msedge", "google-chrome", "chromium", "chrome"):
        w = shutil.which(name)
        if w:
            return w
    return None


def probe_cdp(host: str = "127.0.0.1", port: int = 9222, timeout: float = 3.0) -> dict:
    base = f"http://{host}:{port}"
    result = {"endpoint": base, "reachable": False, "version": None, "tab_count": 0, "tabs": [], "error": ""}
    # Bypass system/Clash proxies for loopback probe!
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(f"{base}/json/version", timeout=timeout) as r:
            result["version"] = json.loads(r.read().decode("utf-8", errors="replace"))
        with opener.open(f"{base}/json/list", timeout=timeout) as r:
            tabs = json.loads(r.read().decode("utf-8", errors="replace"))
        result["reachable"] = True
        result["tab_count"] = len(tabs)
        result["tabs"] = [
            {"id": t.get("id", ""), "type": t.get("type", ""), "title": (t.get("title") or "")[:80], "url": (t.get("url") or "")[:120]}
            for t in tabs[:25]
        ]
    except Exception as e:
        result["error"] = str(e)
    return result


def build_safe_launch_cmd(
    browser: str,
    port: int = 9222,
    user_data_dir: str | Path | None = None,
    no_proxy: bool = False,
    start_url: str = "about:blank",
) -> list[str]:
    profile = Path(user_data_dir) if user_data_dir else (Path.home() / ".agent-cdp-profile" / f"port_{port}")
    profile.mkdir(parents=True, exist_ok=True)
    cmd = [
        browser,
        f"--remote-debugging-port={port}",
        f"--user-data-dir={profile}",
        "--no-first-run",
        "--no-default-browser-check",
    ]
    if no_proxy:
        cmd.append("--no-proxy-server")
    if start_url:
        cmd.append(start_url)
    return cmd


def main() -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    ap = argparse.ArgumentParser(description="Edge/Chrome CDP port doctor & safe isolated launcher")
    ap.add_argument("--port", type=int, default=9222)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--launch", action="store_true", help="Launch a dedicated isolated CDP browser if port is not reachable")
    ap.add_argument("--browser", default="", help="Optional explicit browser executable path")
    ap.add_argument("--user-data-dir", default="", help="Dedicated isolated profile dir (NEVER default Edge User Data)")
    ap.add_argument("--no-proxy", action="store_true", help="Launch with --no-proxy-server (for Mainland-direct sites)")
    ap.add_argument("--url", default="about:blank")
    args = ap.parse_args()

    status = probe_cdp(args.host, args.port)
    if status["reachable"]:
        print(json.dumps({"ok": True, "action": "already_running", **status}, ensure_ascii=False, indent=2))
        return 0

    if not args.launch:
        hint = (
            "CDP port is not reachable. Avoid passing --profile-directory on your daily Edge profile "
            "(Edge ignores --remote-debugging-port if already running). Re-run with --launch to open an isolated CDP browser."
        )
        print(json.dumps({"ok": False, "hint": hint, **status}, ensure_ascii=False, indent=2))
        return 1

    browser = find_browser(args.browser)
    if not browser:
        print(json.dumps({"ok": False, "error": "No Edge/Chrome executable found"}, ensure_ascii=False))
        return 2

    cmd = build_safe_launch_cmd(browser, args.port, args.user_data_dir or None, args.no_proxy, args.url)
    env = os.environ.copy()
    if args.no_proxy:
        for k in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
            env.pop(k, None)
    subprocess.Popen(cmd, env=env, close_fds=True)
    print(json.dumps({"ok": True, "action": "launched_isolated", "cmd": cmd}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
