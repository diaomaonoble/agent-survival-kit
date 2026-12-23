# Agent Survival Kit (AI Agent 实战避坑生存工具箱)

<!-- DIRECT_DOWNLOAD_START -->
## 📦 官方免 Git 直链下载（国内朋友可直接下载压缩包，带防篡改 SHA-256 校验）

- **Release 发布页**：https://github.com/diaomaonoble/agent-survival-kit/releases/tag/v1.0.0
- **压缩包直链（14 KB）**：https://github.com/diaomaonoble/agent-survival-kit/releases/download/v1.0.0/Agent-Survival-Kit-v1.0.0.zip
- **校验文件直链**：https://github.com/diaomaonoble/agent-survival-kit/releases/download/v1.0.0/CHECKSUMS.sha256
- **整包 SHA-256**：`053E96FFF8FC00EDF3D47AF03C3BF41E115C9CC8B634DBF497FC045263DDEDDA`

> **免折腾提示**：不需要会用 `git`！直接点上方压缩包直链下载（若网络访问 GitHub 较慢，可开代理或用常用下载器拉取），**落盘后先核对 SHA-256 严格等于 `053E96FFF8FC00EDF3D47AF03C3BF41E115C9CC8B634DBF497FC045263DDEDDA`** 再解压；然后把整个解压目录交给你的本机 AI（Claude Code / Antigravity / Cursor / Codex / Hermes / Trae）并复制下方提示词即可全自动跑通！
<!-- DIRECT_DOWNLOAD_END -->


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

## ⭐ 支持与交流

如果这个工具帮你省下了时间，欢迎顺手点一下右上角的 **⭐ Star** 收藏防走丢，也让更多有需要的朋友看到！  
遇到问题或有改进想法，欢迎直接提 [Issue](https://github.com/diaomaonoble/agent-survival-kit/issues) 或 PR。

## License
MIT
