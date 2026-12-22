# Agent Survival Kit (AI Agent 实战避坑生存工具箱)

> **Distilled from 4,400+ real-world AI Agent debugging sessions — stop rediscovering the same Windows/CDP/Scraping/USB pitfalls every week.**  
> **把 4,400+ 条真实 AI Agent 踩坑经验直接炼成 4 个零依赖、开箱即用的硬核命令行工具，装上就能替你的 AI 挡掉 80% 经典翻车现场！**

## The 4 Battle-Tested Tools (Zero External Dependencies — Pure Python Stdlib!)

| Tool | Module | Pitfall Cluster It Eliminates |
|---|---|---|
| **Edge/Chrome CDP Doctor** | `survival_kit/edge_cdp_doctor.py` | Fixes the silent `--profile-directory` CDP trap, bypasses system proxies on loopback probes, and launches an isolated debug browser without killing your daily tabs |
| **Windows Agent Shell Guard** | `survival_kit/win_shell_guard.py` | Zero-false-positive release privacy/drive-path scanner (`https://` won't trigger false alerts), fixes AI-written LF `.bat` crashes into CRLF, and checks GBK/MSYS traps |
| **Multi-Source Collection Gate** | `survival_kit/collect_quality_guard.py` | Blocks thin `<500B` title-only "fake scrapes", enforces P0 metadata (`title/author/date/url/platform`), and outputs a retry quarantine manifest |
| **Windows USB Hub & Peripheral Diag** | `survival_kit/win_usb_hub_diag.py` | Read-only `pnputil` problem-device check (never hits CIM timeouts) + detects runaway peripheral driver bloat (`RazerAppEngine`, zombie `Photos.exe`) without resetting live USB ports |

## Quick Start

```bash
git clone https://github.com/diaomaonoble/agent-survival-kit.git
cd agent-survival-kit

# Run all offline unit tests
python -m unittest discover -s tests -v

# 1. Diagnose Edge/Chrome CDP (add --launch to open an isolated debug browser safely)
python -m survival_kit.edge_cdp_doctor --port 9222

# 2. Scan any folder before sharing/open-sourcing (0 https:// false positives!)
python -m survival_kit.win_shell_guard audit-dir ./my_release_folder

# 3. Fix LF line endings in AI-generated Windows .bat scripts
python -m survival_kit.win_shell_guard fix-bat ./start.bat

# 4. Enforce P0 collection completeness (>= 500B body + full metadata)
python -m survival_kit.collect_quality_guard ./scraped_items.jsonl --min-bytes 500

# 5. Read-only Windows USB / runaway driver check
python -m survival_kit.win_usb_hub_diag
```

> **交给你的 AI 直接调用？** 复制 [PROMPTS_FOR_AI.md](./PROMPTS_FOR_AI.md) 里的现成提示词即可。

## License
MIT
