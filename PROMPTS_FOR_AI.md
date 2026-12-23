# 给 AI 的精准接手提示词（PROMPTS_FOR_AI）

<!-- DIRECT_DOWNLOAD_START -->
## 📦 官方免 Git 直链下载（国内朋友可直接下载压缩包，带防篡改 SHA-256 校验）

- **Release 发布页**：https://github.com/diaomaonoble/agent-survival-kit/releases/tag/v1.0.0
- **压缩包直链（14 KB）**：https://github.com/diaomaonoble/agent-survival-kit/releases/download/v1.0.0/Agent-Survival-Kit-v1.0.0.zip
- **校验文件直链**：https://github.com/diaomaonoble/agent-survival-kit/releases/download/v1.0.0/CHECKSUMS.sha256
- **整包 SHA-256**：`053E96FFF8FC00EDF3D47AF03C3BF41E115C9CC8B634DBF497FC045263DDEDDA`

> **免折腾提示**：不需要会用 `git`！直接点上方压缩包直链下载（若网络访问 GitHub 较慢，可开代理或用常用下载器拉取），**落盘后先核对 SHA-256 严格等于 `053E96FFF8FC00EDF3D47AF03C3BF41E115C9CC8B634DBF497FC045263DDEDDA`** 再解压；然后把整个解压目录交给你的本机 AI（Claude Code / Antigravity / Cursor / Codex / Hermes / Trae）并复制下方提示词即可全自动跑通！
<!-- DIRECT_DOWNLOAD_END -->


> 适用对象：Claude Code、Antigravity、Hermes、Cursor、Codex 等 AI Agent。

---

## 场景一：让 AI 自动给我的电脑做 CDP + 终端环境 + USB 全面体检

```text
请使用零依赖开源工具箱 Agent Survival Kit 帮我做一次只读环境体检：
- 仓库地址：https://github.com/diaomaonoble/agent-survival-kit

请依次执行（全部只读、不杀进程、不改系统设置）：
1. 克隆仓库并跑通离线测试：`python -m unittest discover -s tests -v`。
2. 跑 `python -m survival_kit.win_shell_guard check-env` 检查 UTF-8 / Git Bash 路径转换 / 代理环境变量坑点。
3. 跑 `python -m survival_kit.edge_cdp_doctor --port 9222` 检查本地浏览器 CDP 调试端口是否就绪（未就绪时询问我是否用 `--launch` 拉起独立隔离窗口，严禁杀我现有浏览器）。
4. 若在 Windows 上，跑 `python -m survival_kit.win_usb_hub_diag` 检查 USB 异常设备和后台空转驱动进程。
5. 用通俗白话给我出一份体检结论。
```

---

## 场景二：外发/开源代码前，跑零误报隐私扫描与 `.bat` 换行体检

```text
我准备把目录 `<填目标目录>` 分享或推送到 GitHub，请先用 `agent-survival-kit` 帮我把关：
1. 运行 `python -m survival_kit.win_shell_guard audit-dir "<目标目录>" --word "<我的真实姓名>" --word "<私人域名或别名>"`。
2. 对目录里所有 `.bat` / `.cmd` 文件跑 `python -m survival_kit.win_shell_guard fix-bat <file> --check`，凡是有 LF-only 换行的自动转为 Windows CRLF。
3. 确认 0 隐私命中、0 硬编码本机路径后再通知我确认发布。
```

---

## 场景三：给批量采集/爬虫产物做 P0 质量门禁验收

```text
请用 `agent-survival-kit` 对我刚刚采集的数据 `<填 jsonl 或目录路径>` 做 P0 完整性验收：
1. 运行 `python -m survival_kit.collect_quality_guard "<路径>" --min-bytes 500 --quarantine-out ./quarantine.json`。
2. 凡是缺少 `title/author/date/url/platform` 或正文 `<500` 字节的空壳记录，绝不宣称采集完成；把 `quarantine.json` 里的缺损项单独重采补齐，直到 `failed == 0`。
```

---

> ⭐ **跑通后觉得好用？** 欢迎顺手给仓库 [diaomaonoble/agent-survival-kit](https://github.com/diaomaonoble/agent-survival-kit) 点个右上角 **Star** 收藏防走丢，后续发新版也能第一时间找到！
