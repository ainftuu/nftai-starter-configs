# NFTAI Starter Configs

> 企业 AI 研发与编码团队专线｜原厂直出 Codex / Claude Code / Gemini CLI，长上下文高稳不断链。

本仓库提供 **[NFTAI](https://nftai.fun/)** 的开箱即用客户端配置模板、Python SDK 示例代码与跨平台一键排错脚本，帮助个人开发者与企业研发团队在 3 分钟内完成 **Claude Code、Codex CLI、Gemini CLI、Python SDK** 及主流开源 AI 客户端的规范接入。

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Website](https://img.shields.io/badge/Website-nftai.fun-0f172a.svg)](https://nftai.fun/)
[![Docs](https://img.shields.io/badge/Docs-接入文档-2563eb.svg)](https://nftai.fun/docs.html)
[![Status](https://img.shields.io/badge/Status-模型状态监控-16a34a.svg)](https://nftai.fun/status.html)

---

## 目录导航

```text
nftai-starter-configs/
├── .env.example                 # 统一环境变量模板（复制为 .env 后填入密钥）
├── claude-code/
│   ├── README.md                # Claude Code CLI / VS Code / Desktop 接入与排坑
│   └── settings.json            # ~/.claude/settings.json 持久化配置模板
├── codex/
│   ├── README.md                # Codex CLI / 桌面端接入与 BOM/顶层键排坑
│   └── config.toml              # ~/.codex/config.toml（UTF-8 无 BOM 模板）
├── gemini-cli/
│   ├── README.md                # Gemini CLI 交互与 -p 单次无头模式配置
│   └── settings.json            # ~/.gemini/settings.json（解决 Invalid auth method）
├── python-sdk/
│   ├── README.md                # Python SDK 接入说明
│   ├── requirements.txt         # openai / anthropic / google-genai 依赖
│   ├── openai_responses_demo.py # OpenAI SDK：Responses API + Chat Completions 流式
│   ├── anthropic_cache_demo.py  # Anthropic SDK：Messages + Prompt Cache 写入/命中验证
│   ├── gemini_demo.py           # Gemini SDK 与零依赖原生 REST 调用示例
│   └── check_usage.py           # 零依赖查询可用模型与免费余额接口（GET /v1/usage）
├── scripts/
│   ├── doctor.py                # 跨平台一键体检：环境变量冲突 / BOM / /v1 拼接 / 连通性
│   ├── doctor.sh                # macOS / Linux / WSL 终端快速排错脚本
│   └── doctor.ps1               # Windows PowerShell 排错 + config.toml 去 BOM 修复
└── clients/
    └── README.md                # CC Switch / Cherry Studio / Cline / Roo Code / OpenCode / Cursor 速查
```

---

## 一、核心接口地址速查（最常见 404 原因）

不同客户端与 SDK 对 `/v1` 路径的拼接规则不同，**请严格按协议填写**：

| 客户端 / 协议 | Base URL | 是否带 `/v1` | 鉴权请求头 | 推荐示例模型 ID |
| :--- | :--- | :---: | :--- | :--- |
| **Claude Code / Anthropic SDK** | `https://api.nftai.fun` | **不带** | `x-api-key` / `ANTHROPIC_AUTH_TOKEN` | `claude-sonnet-5-5` / `claude-opus-5-5` |
| **Codex CLI（Responses API）** | `https://api.nftai.fun/v1` | **必须带** | `Authorization: Bearer` | `gpt-6.2-sol` / `gpt-6.2-astra` |
| **OpenAI SDK（Responses / Chat）** | `https://api.nftai.fun/v1` | **必须带** | `Authorization: Bearer` | `gpt-6.2-sol` / `deepseek-v4-pro` |
| **Gemini CLI / Google GenAI** | `https://api.nftai.fun` | **不带** | `x-goog-api-key` / `GEMINI_API_KEY` | `gemini-4-neon` / `gemini-3.8-flash` |
| **OpenCode（Gemini 分组）** | `https://api.nftai.fun/v1beta` | **带 `/v1beta`** | `x-goog-api-key` | `gemini-3.8-flash` |
| **模型列表 / 免费用量查询** | `https://api.nftai.fun/v1/models`<br>`https://api.nftai.fun/v1/usage` | **带 `/v1`** | `Authorization: Bearer` | 免费查询，不扣额度 |

> **如何获取密钥与可用模型 ID**：登录 [NFTAI 控制台 · 密钥管理](https://api.nftai.fun/keys) 创建对应分组密钥，并在 [模型价格页](https://nftai.fun/pricing.html) 核对分组所支持的精确模型 ID。

---

## 二、3 分钟快速开始

### 1. 克隆本仓库

```bash
git clone https://github.com/ainftuu/nftai-starter-configs.git
cd nftai-starter-configs
```

### 2. 按需选用客户端模板

- **Claude Code**：复制 [`claude-code/settings.json`](claude-code/settings.json) 到 `~/.claude/settings.json`（Windows 为 `%USERPROFILE%\.claude\settings.json`），详见 [`claude-code/README.md`](claude-code/README.md)。
- **Codex CLI**：复制 [`codex/config.toml`](codex/config.toml) 到 `~/.codex/config.toml`（确保 UTF-8 无 BOM），并设置环境变量 `NFTAI_API_KEY`，详见 [`codex/README.md`](codex/README.md)。
- **Gemini CLI**：复制 [`gemini-cli/settings.json`](gemini-cli/settings.json) 到 `~/.gemini/settings.json`，设置 `GOOGLE_GEMINI_BASE_URL` 与 `GEMINI_API_KEY`，详见 [`gemini-cli/README.md`](gemini-cli/README.md)。
- **Python SDK**：进入 [`python-sdk/`](python-sdk/README.md) 安装依赖并运行 Responses / Prompt Cache / Gemini / 余额查询示例。

### 3. 一键体检与排错（推荐）

遇到 401、403、404、配置不生效或 Windows 编码报错时，直接运行零依赖体检脚本：

```bash
# macOS / Linux / WSL / Windows（需 Python 3.8+）
python scripts/doctor.py

# 启用在线连通性与免费余额体检（不扣费）
export NFTAI_API_KEY="sk-your-key"
python scripts/doctor.py --live

# 生成脱敏诊断报告（已自动隐藏密钥，可直接提交工单或 Issue）
python scripts/doctor.py --live --export-redacted
```

Windows PowerShell 用户也可直接运行：

```powershell
# 检查环境与配置文件，遇到 Codex config.toml 含 UTF-8 BOM 时自动修复
.\scripts\doctor.ps1 -FixCodexBom
```

---

## 三、高频报错速查

| HTTP / 报错现象 | 常见根因 | 排查建议 |
| :--- | :--- | :--- |
| `401 INVALID_API_KEY` | 密钥复制不全、含空格/换行，或旧环境变量覆盖 | 运行 `python scripts/doctor.py` 检查残留环境变量 |
| `403`（仅限 CC / 仅限 Codex） | 将「仅限 CC / 仅限 Codex」专用分组密钥用于 Cursor / Cline 等外接工具 | 改用允许外接的分组密钥（如 `Claude Plus（精品）`、`Claude Max（外接版）`、`Codex Pro（外接版）`） |
| `404` / `/v1/v1/messages` | Claude Code / Gemini CLI 末尾多写了 `/v1`，或 Codex 漏写了 `/v1` | 对照上方「接口地址速查」表修正 Base URL |
| `404 model_not_found` | 模型 ID 不在当前密钥绑定分组内 | 运行 `python python-sdk/check_usage.py` 查看该密钥可用模型列表 |
| `Invalid auth method selected` | Gemini CLI 未做首次交互就直接执行 `gemini -p` | 写入 [`gemini-cli/settings.json`](gemini-cli/settings.json) |
| `codex` 仍弹出 OpenAI 登录 | `model_provider` 写在了 `[section]` 下方，或文件含 UTF-8 BOM | 运行 `.\scripts\doctor.ps1 -FixCodexBom` 或对照 [`codex/config.toml`](codex/config.toml) |
| `429` 限流 / 并发超限 | 客户端并发过高或触发周期配额 | 降低并发数并采用指数退避重试，详情见 [错误码说明](https://nftai.fun/docs/errors/) |
| `502 / 503` | 上游通道波动，或 Python `urllib` 默认 UA 被边缘防火墙拦截 | Python stdlib 请显式设置 `User-Agent`；确认无用量后再退避重试 |

> 完整交互式报错排查：[https://nftai.fun/docs/errors/](https://nftai.fun/docs/errors/) ｜ [https://nftai.fun/docs/troubleshooting/](https://nftai.fun/docs/troubleshooting/)

---

## 四、关于 NFTAI

**企业 AI 研发与编码团队专线**｜原厂直出 Codex / Claude Code / Gemini CLI，长上下文高稳不断链。

- 聚合 Claude、ChatGPT、Gemini、DeepSeek、Grok、Seedream 等 13+ 家满血原版模型（低至官价 0.9 折起），国内高速直连免代理。
- 面向研发团队支持按成员签发独立子 Key、预算限额与消耗明细导出；人民币 1:1 账本，余额永不过期、失败零扣费、零代码内容留存。
- 成立时间 `2026年11月`；`¥10` 起充，`@gmail.com` 快捷注册赠 `¥2.88`；支持企业公对公转账、技术服务合同与科技类公司数电普票（单笔满 `¥200`）/ 数电专票（企业对公满 `¥1,000`），无开票手续费。

### 常用链接

- 官网首页：[https://nftai.fun/](https://nftai.fun/)
- 开发者文档：[https://nftai.fun/docs.html](https://nftai.fun/docs.html)
- 模型价格表：[https://nftai.fun/pricing.html](https://nftai.fun/pricing.html)
- 实时状态页：[https://nftai.fun/status.html](https://nftai.fun/status.html)
- 企业团队与开票：[https://nftai.fun/enterprise/](https://nftai.fun/enterprise/)
- 密钥管理控制台：[https://api.nftai.fun/keys](https://api.nftai.fun/keys)

---

## 安全提醒

- **切勿将真实 `sk-...` 密钥提交到 Git 仓库或贴到公开 Issue 中。**
- 所有示例脚本均通过环境变量读取密钥，提交问题前可使用 `python scripts/doctor.py --export-redacted` 自动脱敏。

## License

[MIT License](LICENSE)
