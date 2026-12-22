#!/usr/bin/env python3
"""collect_quality_guard — P0 completeness & metadata gate for multi-source AI scraping / collection.

Distilled from 480+ multi-source collection logs:
  - Rejects "shell-only" files (titles/abstracts masquerading as full content; default floor >= 500 UTF-8 bytes).
  - Enforces P0 metadata presence (`title`, `author`, `date`, `url`, `platform`).
  - Produces machine-readable X/Y acceptance manifests + quarantine list of degraded items for targeted retry.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REQUIRED_META = ("title", "author", "date", "url", "platform")


def inspect_record(item: dict, min_body_bytes: int = 500) -> dict:
    missing_meta = [k for k in REQUIRED_META if not str(item.get(k) or "").strip()]
    body = str(item.get("content") or item.get("body") or item.get("transcript") or "").strip()
    body_bytes = len(body.encode("utf-8"))
    reasons: list[str] = []
    if missing_meta:
        reasons.append(f"missing_meta:{','.join(missing_meta)}")
    if body_bytes < min_body_bytes:
        reasons.append(f"body_too_short:{body_bytes}B<{min_body_bytes}B")
    return {
        "id": item.get("id") or item.get("url") or item.get("title") or "unknown",
        "ok": len(reasons) == 0,
        "body_bytes": body_bytes,
        "reasons": reasons,
    }


def audit_jsonl_or_dir(target: Path, min_body_bytes: int = 500) -> dict:
    records: list[dict] = []
    if target.is_file():
        if target.suffix.lower() == ".jsonl":
            for line in target.read_text(encoding="utf-8", errors="replace").splitlines():
                if line.strip():
                    records.append(json.loads(line))
        elif target.suffix.lower() == ".json":
            data = json.loads(target.read_text(encoding="utf-8", errors="replace"))
            records = data if isinstance(data, list) else [data]
    elif target.is_dir():
        for p in sorted(target.rglob("*.json")):
            try:
                data = json.loads(p.read_text(encoding="utf-8", errors="replace"))
                if isinstance(data, dict):
                    data.setdefault("id", p.name)
                    records.append(data)
            except Exception as e:
                records.append({"id": p.name, "content": "", "error": str(e)})

    checked = [inspect_record(r, min_body_bytes=min_body_bytes) for r in records]
    passed = [c for c in checked if c["ok"]]
    failed = [c for c in checked if not c["ok"]]
    return {
        "ok": len(records) > 0 and len(failed) == 0,
        "total": len(records),
        "passed": len(passed),
        "failed": len(failed),
        "pass_rate": round(len(passed) / len(records), 4) if records else 0.0,
        "min_body_bytes": min_body_bytes,
        "quarantine": failed,
    }


def main() -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    ap = argparse.ArgumentParser(description="P0 content & metadata quality gate for multi-source collection")
    ap.add_argument("target", help="Path to .jsonl, .json, or directory of JSON item files")
    ap.add_argument("--min-bytes", type=int, default=500, help="Minimum UTF-8 body byte threshold (default: 500)")
    ap.add_argument("--quarantine-out", default="", help="Optional path to write failed items JSON for retry")
    args = ap.parse_args()

    report = audit_jsonl_or_dir(Path(args.target), min_body_bytes=args.min_bytes)
    if args.quarantine_out:
        Path(args.quarantine_out).write_text(json.dumps(report["quarantine"], ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
