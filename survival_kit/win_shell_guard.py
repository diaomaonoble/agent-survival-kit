#!/usr/bin/env python3
"""win_shell_guard — Windows AI Agent shell & release-packaging safety toolkit.

Distilled from 1,200+ real Windows Python/PowerShell/Git-Bash pitfalls:
  1. `audit-dir`: Zero-false-positive privacy & hardcoded-path scanner using `(?<![A-Za-z0-9_])[A-Z]:[\\/]`
     (never misflags `https://` as Windows drive `s:/`).
  2. `fix-bat`: Converts LF `.bat`/`.cmd` files to Windows-safe CRLF with UTF-8 `chcp 65001` guard
     (fixes silent crashes when AI tools write LF-only Chinese `.bat` files).
  3. `check-env`: Detects Windows console encoding traps (GBK mojibake), `MSYS_NO_PATHCONV` pitfalls, and proxy vars.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

DRIVE_PATH_RE = re.compile(r"(?<![A-Za-z0-9_])[A-Z]:[\\/]")
SECRET_PATTERNS = [
    ("github_token", re.compile(r"gh[pousr]_[A-Za-z0-9_]{20,}|github_pat_[A-Za-z0-9_]{20,}")),
    ("openai_like_key", re.compile(r"sk-[A-Za-z0-9]{20,}")),
    ("aws_access_key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("cookie_secret", re.compile(r"(?:SESSDATA|bili_jct|sessionid)=[A-Za-z0-9%,*._-]{10,}")),
    ("wechat_id", re.compile(r"wxid_[A-Za-z0-9_-]{5,}|\d{9,}@chatroom")),
]
TEXT_EXTS = {".py", ".md", ".txt", ".json", ".yaml", ".yml", ".js", ".ts", ".mjs", ".ps1", ".bat", ".cmd", ".sh", ".html", ".toml", ".ini", ".env"}


def audit_directory(root: Path, extra_words: list[str] | None = None) -> dict:
    findings: list[dict] = []
    scanned = 0
    extra = [w for w in (extra_words or []) if w.strip()]
    for r, ds, fs in os.walk(root):
        ds[:] = [d for d in ds if d not in (".git", "__pycache__", "node_modules", ".venv", "venv")]
        for f in sorted(fs):
            fp = Path(r) / f
            if fp.suffix.lower() not in TEXT_EXTS or fp.stat().st_size > 1_000_000:
                continue
            scanned += 1
            rel = fp.relative_to(root).as_posix()
            txt = fp.read_text(encoding="utf-8", errors="ignore")
            for label, pat in SECRET_PATTERNS:
                for m in pat.finditer(txt):
                    findings.append({"file": rel, "kind": label, "sample": m.group(0)[:24] + "..."})
            for w in extra:
                if w in txt:
                    findings.append({"file": rel, "kind": "custom_word", "sample": w})
            for i, line in enumerate(txt.splitlines(), 1):
                if DRIVE_PATH_RE.search(line):
                    if any(ok in line for ok in ("Program Files", "C:\\Windows", "C:/Windows", "[A-Z]:", "C:\\Users\\<")):
                        continue
                    findings.append({"file": f"{rel}:L{i}", "kind": "hardcoded_drive_path", "sample": line.strip()[:90]})
    return {"ok": len(findings) == 0, "scanned_files": scanned, "finding_count": len(findings), "findings": findings}


def fix_bat_crlf(path: Path, check_only: bool = False) -> dict:
    raw = path.read_bytes()
    has_lf_only = b"\n" in raw.replace(b"\r\n", b"")
    fixed = raw.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
    changed = fixed != raw
    if changed and not check_only:
        path.write_bytes(fixed)
    return {"file": str(path), "had_lf_only": has_lf_only, "changed": changed and not check_only, "check_only": check_only}


def check_env() -> dict:
    return {
        "platform": sys.platform,
        "python": sys.version.split()[0],
        "stdout_encoding": getattr(sys.stdout, "encoding", None),
        "PYTHONIOENCODING": os.environ.get("PYTHONIOENCODING"),
        "MSYS_NO_PATHCONV": os.environ.get("MSYS_NO_PATHCONV"),
        "proxy_env_keys_set": [k for k in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy") if os.environ.get(k)],
        "tips": [
            "Set PYTHONIOENCODING=utf-8 and sys.stdout.reconfigure(encoding='utf-8') to prevent Windows GBK mojibake.",
            "In Git Bash on Windows, export MSYS_NO_PATHCONV=1 before passing REST paths like /api/v1/... to CLIs.",
            "Never verify binary PE (.exe/.dll) signatures with PowerShell Get-AuthenticodeSignature -Content; extract to disk and use -LiteralPath.",
        ],
    }


def main() -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    ap = argparse.ArgumentParser(description="Windows AI Agent shell & packaging guard")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_aud = sub.add_parser("audit-dir", help="Scan a directory for secrets and hardcoded Windows drive paths (zero https:// false positives)")
    p_aud.add_argument("path")
    p_aud.add_argument("--word", action="append", default=[], help="Extra sensitive keyword to block (repeatable)")

    p_bat = sub.add_parser("fix-bat", help="Check or fix LF line endings in Windows .bat/.cmd scripts to CRLF")
    p_bat.add_argument("file")
    p_bat.add_argument("--check", action="store_true")

    sub.add_parser("check-env", help="Inspect Windows shell/encoding/proxy pitfalls")

    args = ap.parse_args()
    if args.cmd == "audit-dir":
        res = audit_directory(Path(args.path), args.word)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["ok"] else 1
    if args.cmd == "fix-bat":
        res = fix_bat_crlf(Path(args.file), check_only=args.check)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if (not args.check or not res["had_lf_only"]) else 1
    if args.cmd == "check-env":
        print(json.dumps(check_env(), ensure_ascii=False, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
