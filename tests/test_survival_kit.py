"""Offline unit tests for all 4 tools in Agent Survival Kit."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from survival_kit import collect_quality_guard, edge_cdp_doctor, win_shell_guard, win_usb_hub_diag


class TestAgentSurvivalKit(unittest.TestCase):
    def test_win_shell_guard_zero_https_false_positive(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            (p / "clean.md").write_text("See https://github.com/example/repo and https://example.org/docs\n", encoding="utf-8")
            res = win_shell_guard.audit_directory(p)
            self.assertTrue(res["ok"], res)
            (p / "leak.txt").write_text(r"Path is D:\PrivateProject\secret.txt", encoding="utf-8")
            res2 = win_shell_guard.audit_directory(p)
            self.assertFalse(res2["ok"])
            self.assertEqual(res2["findings"][0]["kind"], "hardcoded_drive_path")

    def test_fix_bat_crlf(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            bat = Path(td) / "demo.bat"
            bat.write_bytes(b"@echo off\necho hello\n")
            r1 = win_shell_guard.fix_bat_crlf(bat, check_only=True)
            self.assertTrue(r1["had_lf_only"])
            r2 = win_shell_guard.fix_bat_crlf(bat, check_only=False)
            self.assertTrue(r2["changed"])
            self.assertEqual(bat.read_bytes(), b"@echo off\r\necho hello\r\n")

    def test_collect_quality_guard_p0_gate(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            jl = Path(td) / "items.jsonl"
            good = {"id": "1", "title": "Good", "author": "Alice", "date": "2026-01-01", "url": "https://a.test/1", "platform": "web", "content": "x" * 600}
            bad = {"id": "2", "title": "Thin", "author": "", "date": "2026-01-01", "url": "https://a.test/2", "platform": "web", "content": "too short"}
            jl.write_text(json.dumps(good) + "\n" + json.dumps(bad) + "\n", encoding="utf-8")
            rep = collect_quality_guard.audit_jsonl_or_dir(jl, min_body_bytes=500)
            self.assertFalse(rep["ok"])
            self.assertEqual(rep["passed"], 1)
            self.assertEqual(rep["failed"], 1)

    def test_edge_cdp_launch_cmd_builder(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            cmd = edge_cdp_doctor.build_safe_launch_cmd("msedge", port=9333, user_data_dir=td, no_proxy=True)
            self.assertIn("--remote-debugging-port=9333", cmd)
            self.assertIn("--no-proxy-server", cmd)

    def test_usb_diag_parsers(self) -> None:
        sample = "Instance ID: USB\\VID_1234&PID_5678\\001\nDevice Description: USB Hub\nStatus: Problem\n"
        devs = win_usb_hub_diag.parse_pnputil_problems(sample)
        self.assertEqual(len(devs), 1)
        bloat = win_usb_hub_diag.detect_duplicate_processes(["RazerAppEngine"] * 6 + ["chrome"] * 10)
        self.assertEqual(bloat.get("razerappengine"), 6)


if __name__ == "__main__":
    unittest.main()
