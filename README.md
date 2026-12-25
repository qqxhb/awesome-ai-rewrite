# Awesome AI Rewrite

> 聚合全网 AI 逆向 / clean-room 重写的开源项目，一个索引，跟进行业最新动态。

聚合 AI 辅助逆向工程、clean-room 重写和闭源 AI API 逆向项目。每日自动搜索新项目，按明确规则分类收录，并同步 Star、语言、License 和最近代码推送时间；无法确认的项目进入候选列表。

![项目数](https://img.shields.io/badge/项目数-41-brightgreen) ![总 Stars](https://img.shields.io/badge/总_Stars-1.2M-yellow) ![更新时间](https://img.shields.io/badge/更新-2026-12-25%2004:38%20UTC-blue) [![自动更新](https://github.com/qqxhb/awesome-ai-rewrite/actions/workflows/update.yml/badge.svg)](https://github.com/qqxhb/awesome-ai-rewrite/actions/workflows/update.yml)

**GitHub 仓库**：[qqxhb/awesome-ai-rewrite](https://github.com/qqxhb/awesome-ai-rewrite)

## 📊 数据概览

- 📦 收录项目：**41**
- ⭐ 累计 Stars：**1.2M**
- 🔠 主流语言：Rust (14), Python (12), TypeScript (6), Go (4), Java (2)
- 🕒 表格时间为最近代码推送时间（UTC）；已归档项目单独标注。

## 🔥 热门 TOP 10（按 Stars）

| # | 项目 | ⭐ | 语言 | 对标 |
| ---: | --- | ---: | --- | --- |
| 1 | [`morluto/rea`](https://github.com/morluto/rea) | 510.1k | TypeScript | 通用逆向框架 (REA) |
| 2 | [`openclaw/openclaw`](https://github.com/openclaw/openclaw) | 396.8k | TypeScript | Claude Code / AI Gateway |
| 3 | [`storytold/photocraft`](https://github.com/storytold/photocraft) | 85.9k | Rust | Adobe Photoshop |
| 4 | [`storytold/pdfcraft`](https://github.com/storytold/pdfcraft) | 24.4k | Rust | Adobe Acrobat |
| 5 | [`storytold/filmcraft`](https://github.com/storytold/filmcraft) | 20.3k | Rust | Adobe Premiere Pro |
| 6 | [`storytold/wordcraft`](https://github.com/storytold/wordcraft) | 19.7k | Rust | Microsoft Word |
| 7 | [`storytold/lightcraft`](https://github.com/storytold/lightcraft) | 17.2k | Rust | Adobe Lightroom |
| 8 | [`mrexodia/ida-pro-mcp`](https://github.com/mrexodia/ida-pro-mcp) | 13.9k | Python | IDA Pro + AI MCP |
| 9 | [`Jakeschincariol/replica-skill`](https://github.com/Jakeschincariol/replica-skill) | 12.9k | Python | 任意应用 clean-room 克隆 |
| 10 | [`storytold/vectorcraft`](https://github.com/storytold/vectorcraft) | 12.7k | Rust | Adobe Illustrator |

## 📚 分类索引

- [🎨 创意设计工具](#category-creative)（10）
- [🤖 AI Agent / 编码助手逆向](#category-agent)（3）
- [🔧 AI 辅助逆向工程](#category-re-tooling)（12）
- [🧬 通用复制/克隆框架](#category-replication)（4）
- [🔓 闭源 AI API 逆向](#category-api-reverse)（11）
- [🎵 音频/音乐生成逆向](#category-audio-gen)（1）

<a id="category-creative"></a>

## 🎨 创意设计工具

> 对标 Photoshop / Illustrator / Premiere 等商业软件的 clean-room 重写。

共 **10** 个项目。

| 项目 | 对标 | 简介 | ⭐ | 语言 | License | 最近代码推送 |
| --- | --- | --- | ---: | --- | --- | --- |
| [`storytold/photocraft`](https://github.com/storytold/photocraft) | Adobe Photoshop | PhotoCraft: An open-source photo editor written from scratch in pure Rust | 85.9k | Rust | Apache-2.0 | 2026-12-25 |
| [`storytold/pdfcraft`](https://github.com/storytold/pdfcraft) | Adobe Acrobat | PdfCraft: An open-source PDF reader and editor written from scratch in pure Rust | 24.4k | Rust | Apache-2.0 | 2026-12-25 |
| [`storytold/filmcraft`](https://github.com/storytold/filmcraft) | Adobe Premiere Pro | FilmCraft: An open-source, nonlinear video editor written from scratch in pure Rust | 20.3k | Rust | Apache-2.0 | 2026-12-25 |
| [`storytold/wordcraft`](https://github.com/storytold/wordcraft) | Microsoft Word | WordCraft: an open-source, clean-room word processor in pure Rust | 19.7k | Rust | Apache-2.0 | 2026-12-24 |
| [`storytold/lightcraft`](https://github.com/storytold/lightcraft) | Adobe Lightroom | LightCraft: An open-source non-destructive photo editor written from scratch in pure Rust | 17.2k | Rust | Apache-2.0 | 2026-12-25 |
| [`storytold/vectorcraft`](https://github.com/storytold/vectorcraft) | Adobe Illustrator | VectorCraft: An open-source vector art tool written from scratch in pure Rust | 12.7k | Rust | Apache-2.0 | 2026-12-25 |
| [`storytold/effectcraft`](https://github.com/storytold/effectcraft) | Adobe After Effects | EffectCraft: An open-source motion graphics and compositing tool written from scratch in pure Rust | 10.2k | Rust | Apache-2.0 | 2026-12-25 |
| [`storytold/designcraft`](https://github.com/storytold/designcraft) | Adobe InDesign | DesignCraft: An open-source page and layout design editor written from scratch in pure Rust | 5.7k | Rust | Apache-2.0 | 2026-12-25 |
| [`storytold/deckcraft`](https://github.com/storytold/deckcraft) | Microsoft PowerPoint | DeckCraft: presentations and slide shows; an open-source, clean-room presentation app in pure Rust. Part of the ArtCraft Crafting Apps. | 5.3k | Rust | Apache-2.0 | 2026-12-25 |
| [`storytold/soundcraft`](https://github.com/storytold/soundcraft) | Avid Pro Tools | SoundCraft: an open-source, clean-room digital audio workstation (DAW) in pure Rust | 4.9k | Rust | Apache-2.0 | 2026-12-25 |

<a id="category-agent"></a>

## 🤖 AI Agent / 编码助手逆向

> 对标 Claude Code / Cursor 等闭源 AI 编码产品的开源重写。

共 **3** 个项目。

| 项目 | 对标 | 简介 | ⭐ | 语言 | License | 最近代码推送 |
| --- | --- | --- | ---: | --- | --- | --- |
| [`openclaw/openclaw`](https://github.com/openclaw/openclaw) | Claude Code / AI Gateway | The AI that really does things. Any OS. Any Platform. The lobster way. 🦞 | 396.8k | TypeScript | MIT | 2026-12-25 |
| [`alejandrobalderas/claude-code-from-source`](https://github.com/alejandrobalderas/claude-code-from-source) | Claude Code 架构逆向 | Architecture, patterns &amp; internals of Anthropic's AI coding agent — reverse-engineered from source maps | 3.0k | TypeScript | - | 2026-04-04 |
| [`Enderfga/claw-orchestrator`](https://github.com/Enderfga/claw-orchestrator) | Claude Code / 多 Agent 编排 | Run Claude Code, Codex, Antigravity, Grok Build and OpenCode behind one runtime, and a run only counts as done when checks it didn't write… | 678 | TypeScript | MIT | 2026-12-24 |

<a id="category-re-tooling"></a>

## 🔧 AI 辅助逆向工程

> 以 AI / LLM / MCP 辅助软件逆向工程的工具；不收录通用安全资源合集。

共 **12** 个项目。

| 项目 | 对标 | 简介 | ⭐ | 语言 | License | 最近代码推送 |
| --- | --- | --- | ---: | --- | --- | --- |
| [`mrexodia/ida-pro-mcp`](https://github.com/mrexodia/ida-pro-mcp) | IDA Pro + AI MCP | AI-powered reverse engineering assistant that bridges IDA Pro with language models through MCP. | 13.9k | Python | MIT | 2026-12-02 |
| [`bethington/ghidra-mcp`](https://github.com/bethington/ghidra-mcp) | Ghidra + AI MCP | Ghidra MCP Server — 200+ MCP tools for AI-powered reverse engineering. GUI plugin + headless server, lazy tool loading, convention enforcem… | 6.6k | Java | Apache-2.0 | 2026-12-25 |
| [`sai2fast/zword`](https://github.com/sai2fast/zword) | AI 辅助逆向工程 | The reverse engineering engine built for AI agents. Decompile whole binaries in seconds; every answer is backed by the original bytes. | 6.4k | Rust | Apache-2.0 | 2026-12-22 |
| [`vmoranv/jshookmcp`](https://github.com/vmoranv/jshookmcp) | AI 辅助逆向工程 | A search-first, profile-aware reverse-engineering workspace for AI agents — 735 tools across 36 domains in one MCP server. | 2.2k | TypeScript | AGPL-3.0 | 2026-12-24 |
| [`LING71671/open-reverselab`](https://github.com/LING71671/open-reverselab) | AI 辅助逆向工程 | Open-source AI reverse-engineering workspace with a desktop app, red / blue / both analysis, parallel Goals, a security knowledge base, and… | 1.4k | Python | Apache-2.0 | 2026-12-16 |
| [`lkimuk/ReArk`](https://github.com/lkimuk/ReArk) | AI 辅助逆向工程 | An intelligent reverse engineering and AI-assisted analysis tool for HarmonyOS NEXT (HAP/APP/ABC), Android (APK/AAB), iOS (IPA), and native… | 1.1k | C++ | Apache-2.0 | 2026-12-08 |
| [`symgraph/IDAssist`](https://github.com/symgraph/IDAssist) | AI 辅助逆向工程 | AI-Powered Reverse Engineering Plugin for IDA Pro | 925 | Python | MIT | 2026-12-04 |
| [`weirdmachine64/GhidraGPT`](https://github.com/weirdmachine64/GhidraGPT) | AI 辅助逆向工程 | Integrate LLM models directly into Ghidra for AI-enhanced reverse engineering. | 862 | Java | Apache-2.0 | 2026-07-22 |
| [`index-login/MobileRE-Skill`](https://github.com/index-login/MobileRE-Skill) | AI 辅助逆向工程 | AI Agent 驱动的移动端逆向技能集：Frida hook、一键脱壳、反检测绕过、内存 DEX dump、Ghidra MCP 符号/结构恢复。AI-agent skill system for mobile reverse engineering. | 319 | JavaScript | MIT | 2026-11-08 |
| [`akiselev/ghidra-cli`](https://github.com/akiselev/ghidra-cli) | AI 辅助逆向工程 | Automate Ghidra reverse engineering from the command line — headless analysis, decompilation, and structured JSON output for AI agents like… | 282 | Rust | GPL-3.0 | 2026-10-18 |
| [`haiou-666/Haiou-workshop`](https://github.com/haiou-666/Haiou-workshop) | AI 辅助逆向工程 | 海鸥工坊（Haiou Workshop）｜面向逆向工程、授权渗透测试与安全研发的 AI 专业工作台。内置rea逆向流程，融合 Codex、Claude Code 与 DeepSeek Harness，整合专业技能库、REA 分析能力及按需工具链，辅助开展二进制分析、Web/AP… | 259 | - | MIT | 2026-10-25 |
| [`sjkim1127/Reversecore_MCP`](https://github.com/sjkim1127/Reversecore_MCP) | AI 辅助逆向工程 | A security-first MCP server that empowers AI agents to perform automated reverse engineering, malware analysis, forensics, vulnerability re… | 234 | Python | MIT | 2026-12-24 |

<a id="category-replication"></a>

## 🧬 通用复制/克隆框架

> 不针对特定产品，而是提供「逆向并重写任意应用」能力的框架。

共 **4** 个项目。

| 项目 | 对标 | 简介 | ⭐ | 语言 | License | 最近代码推送 |
| --- | --- | --- | ---: | --- | --- | --- |
| [`morluto/rea`](https://github.com/morluto/rea) | 通用逆向框架 (REA) | Reverse engineer anything, Reimagine everything. RE anything from app behavior down to native binaries. Discord: https:/… | 510.1k | TypeScript | MIT | 2026-12-25 |
| [`Jakeschincariol/replica-skill`](https://github.com/Jakeschincariol/replica-skill) | 任意应用 clean-room 克隆 | Eleven free Claude skills that clone any app: reverse-engineer it, rebuild it, test it for bugs, then fix what its users hate. Free, MIT. | 12.9k | Python | MIT | 2026-10-03 |
| [`kalil0321/reverse-api-engineer`](https://github.com/kalil0321/reverse-api-engineer) | 网站逆向成 API | Reverse engineer any website into a typed API client. Works with Claude Code, Codex, Cursor and OpenCode. | 10.3k | Python | MIT | 2026-12-24 |
| [`Integuru-AI/Integuru`](https://github.com/Integuru-AI/Integuru) | 逆向构建任意 API 集成 | Integuru builds customer-permissioned API integrations for platforms without open APIs, in minutes. This repo is the 2024 v0 prototype. Use… | 4.8k | Python | AGPL-3.0 | 2026-12-22 |

<a id="category-api-reverse"></a>

## 🔓 闭源 AI API 逆向

> 逆向闭源 AI 产品的 Web/客户端 API，封装成可调用的开源接口。

共 **11** 个项目。

| 项目 | 对标 | 简介 | ⭐ | 语言 | License | 最近代码推送 |
| --- | --- | --- | ---: | --- | --- | --- |
| [`acheong08/EdgeGPT`](https://github.com/acheong08/EdgeGPT) · 已归档 | Bing Chat | Reverse engineered API of Microsoft's Bing Chat AI | 7.8k | Python | Unlicense | 2023-08-03 |
| [`basketikun/chatgpt2api`](https://github.com/basketikun/chatgpt2api) | 闭源 AI API | ChatGPT 官网接口纯协议逆向实现，Go 语言编写，高并发、低内存、高性能。指纹级请求还原，支持 GPT-Image-2.6 生图/改图、GIF 动图、文本模型与语音合成/转写，兼容 OpenAI 接口协议，在线批量生图，号池管理，支持导入 CPA、sub2api 号池，可… | 7.2k | Go | MIT | 2026-12-20 |
| [`HanaokaYuzu/Gemini-API`](https://github.com/HanaokaYuzu/Gemini-API) | Google Gemini | ✨ Reverse-engineered Python API for Google Gemini web app | 3.9k | Python | AGPL-3.0 | 2026-11-16 |
| [`0x676e67/ninja`](https://github.com/0x676e67/ninja) · 已归档 | ChatGPT 代理 | Reverse engineered ChatGPT proxy | 1.7k | Rust | GPL-3.0 | 2025-06-01 |
| [`sums001/Windows-Copilot-API`](https://github.com/sums001/Windows-Copilot-API) | Windows Copilot | An unofficial, OpenAI-compatible REST wrapper for the Windows Copilot interface, for experimentation and research. Access to GPT-4 and GPT-… | 1.3k | Python | MIT | 2026-10-30 |
| [`xllm-go/bypass`](https://github.com/xllm-go/bypass) | 闭源 AI API | 集成了openai-api、coze、deepseek、cursor、windsurf、qodo、blackbox、you、grok、bing 绘画 多款AI的聊天逆向接口适配到 OpenAI API 标准接口服务端。 | 1.3k | Go | GPL-3.0 | 2026-06-24 |
| [`RockChinQ/free-one-api`](https://github.com/RockChinQ/free-one-api) | 闭源 AI API | LLM 逆向工程接口管理 &#124; 通过标准 OpenAI API 访问 ChatGPT / gpt4free / Bard / Claude / HuggingChat / 通义千问 等 AI 的破解版 &#124;&#124; ChatGPT reverse engineering API mana… | 973 | Rust | AGPL-3.0 | 2026-11-21 |
| [`ntthanh2603/gemini-web-to-api`](https://github.com/ntthanh2603/gemini-web-to-api) | 闭源 AI API | ✨Reverse-engineered API for Gemini web app. It can be used as a genuine API key from OpenAI, Gemini, and Claude. | 750 | Go | MIT | 2026-12-24 |
| [`juzeon/poe-openai-proxy`](https://github.com/juzeon/poe-openai-proxy) | 闭源 AI API | A wrapper that lets you use the reverse-engineered Python library poe-api library as if it was the OpenAI API for ChatGPT. You can connect… | 452 | Go | GPL-3.0 | 2025-06-07 |
| [`PawanOsman/GoogleBard`](https://github.com/PawanOsman/GoogleBard) | 闭源 AI API | GoogleBard - A reverse engineered API for Google Bard chatbot for NodeJS | 414 | TypeScript | MIT | 2024-01-11 |
| [`Strvm/meta-ai-api`](https://github.com/Strvm/meta-ai-api) | Meta AI | Llama 3 API 70B &amp; 405B (MetaAI Reverse Engineered) | 410 | Python | - | 2024-11-12 |

<a id="category-audio-gen"></a>

## 🎵 音频/音乐生成逆向

> 对标 Suno / Udio 等闭源音乐生成服务的开源实现。

共 **1** 个项目。

| 项目 | 对标 | 简介 | ⭐ | 语言 | License | 最近代码推送 |
| --- | --- | --- | ---: | --- | --- | --- |
| [`yihong0618/SunoSongsCreator`](https://github.com/yihong0618/SunoSongsCreator) | Suno 音乐 | About High quality songs generation by https://www.suno.ai/. Reverse engineered API. | 371 | Python | GPL-3.0 | 2024-08-09 |

## ⚙️ 工作原理

本仓库**不部署任何服务**，一切基于 GitHub 原生能力：

1. **`config.json`** — 仓库清单、分类、搜索关键词与自动收录规则；人工收录和自动收录共用这份清单。
2. **`update.py`** — 纯 Python 标准库脚本，搜索新项目、按规则收录，并拉取仓库元数据。
3. **`projects.json`** — 机器可读的数据源（脚本自动生成）。
4. **`candidates.json`** — 待审核候选；保留历史候选、搜索来源和发现时间，已收录项目自动移出。
5. **`README.md`** — 由脚本根据数据自动重写，呈现给人看。
6. **`.github/workflows/update.yml`** — 每日 UTC 00:00（北京时间 08:00）搜索并自动收录项目、提交索引；修改脚本或配置时先运行检查，也支持手动触发。

## 🔄 手动更新

```bash
# 可选：设置 token 提高速率限制（未认证 60 次/小时，认证 5000 次/小时）
# export GITHUB_TOKEN=ghp_xxx

python3 update.py                 # 更新已有仓库 + 重写 README
python3 update.py --discover      # 搜索候选，暂不自动收录
python3 update.py --auto-add      # 搜索并收录符合规则的新项目，更新 config 与索引
python3 update.py --check         # 离线检查配置与已生成的数据
python3 -m unittest discover -s tests -v
```

## 🔎 自动收录与候选审核

定时任务运行 `python3 update.py --auto-add`，同时按 Stars 和最近更新时间搜索。只有简介本身明确匹配 `discovery.auto_add_rules`、达到 `min_stars`、有可识别开源 License 的非 Fork、非归档项目才会自动收录；每轮最多 `max_auto_add` 个。规则匹配是启发式筛选，不能保证项目质量或 clean-room 声明的真实性。

异常超长简介、资源合集会被过滤；`auto_exclude_patterns` 可阻止教程、反逆向防护等用途不符的项目自动收录。

未满足规则的项目保留在 [`candidates.json`](./candidates.json) 中，人工确认分类和对标后加入 `repos`；不想再次看到的项目加入 `discovery.exclude_repos`，也可通过 `exclude_owners` 排除作者。候选的 `discovery_status: cached` 表示本轮搜索未重新命中；自动收录仅处理本轮命中且重新验证成功的项目。

搜索失败或所有仓库拉取失败时，脚本返回非零状态并保留原索引；部分仓库失败时使用缓存并明确标注。GitHub Search 有独立速率限制，脚本会控制请求间隔并有限重试。

## 🙋 贡献

想新增一个项目？只需两步：

1. 在 [`config.json`](./config.json) 的 `repos` 数组里追加一项：
   ```json
   { "full_name": "owner/repo", "category": "creative", "target": "对标产品" }
   ```
   `category` 取值见 `categories` 字段；`target` 写它逆向/重写的对象。
2. 运行 `python3 update.py` 重新生成 `projects.json` 与 `README.md`，然后提交 PR。

收录标准：AI 辅助软件逆向工具、clean-room 软件重写、应用复制框架及闭源 AI API 逆向实现。不收录通用安全资源合集、纯模型权重仓库或无关传统克隆项目。

## ⚠️ 免责声明

本仓库仅做**信息聚合索引**，不托管任何被逆向项目的源码或二进制。所列项目均为其作者的开源成果，请遵守各项目自身的 License 与适用法律。clean-room 重写不等于侵权，但使用者应自行评估法律风险。
