# Codex CLI 接入模板

> 官方完整教程：[https://nftai.fun/docs/codex/](https://nftai.fun/docs/codex/)

## 1. 安装 Codex CLI

```bash
npm install -g @openai/codex
codex --version
```

## 2. 设置密钥环境变量

```bash
# macOS / Linux / WSL
export NFTAI_API_KEY="YOUR_NFTAI_KEY"
```

```powershell
# Windows PowerShell（当前窗口）
$env:NFTAI_API_KEY = "YOUR_NFTAI_KEY"

# 如需持久化到当前用户环境（桌面端也需持久化后重启应用）
[System.Environment]::SetEnvironmentVariable("NFTAI_API_KEY", "YOUR_NFTAI_KEY", "User")
```

## 3. 写入 `~/.codex/config.toml`（必须 UTF-8 无 BOM）

将本目录的 [`config.toml`](config.toml) 复制到用户目录（若已有配置请先备份再合并，勿重复添加同名 TOML 段）：

- **macOS / Linux / WSL**：`~/.codex/config.toml`
- **Windows**：`%USERPROFILE%\.codex\config.toml`

```toml
model_provider = "nftai"
model = "gpt-6.2-sol"

[model_providers.nftai]
name = "NFTAI"
base_url = "https://api.nftai.fun/v1"
env_key = "NFTAI_API_KEY"
wire_api = "responses"
requires_openai_auth = false
```

## 4. 启动验证

```bash
cd your-project-dir
codex
```

## 5. 常见排坑

| 现象 | 原因 | 解决方法 |
| :--- | :--- | :--- |
| 运行 `codex` 仍要求登录 OpenAI | `model_provider` 写在了 `[section]` 下面，或文件带有 **UTF-8 BOM** | 确保 `model_provider` 与 `model` 在文件最顶部；Windows 下运行 `.\scripts\doctor.ps1 -FixCodexBom` 自动去除 BOM |
| `404 Not Found` / `model_not_found` | `base_url` 漏写 `/v1`，或模型 ID 不在当前分组 | 确认 `base_url = "https://api.nftai.fun/v1"`，常用模型如 `gpt-6.2-sol`、`gpt-6.2-astra` |
| `401` 认证失败 | 启动 `codex` 的终端未读取到 `NFTAI_API_KEY` | 在同一终端执行 `echo $NFTAI_API_KEY` 或 `$env:NFTAI_API_KEY` 检查 |
| 其他客户端使用该密钥报 `403` | 密钥绑定在「Codex Pro（仅限Codex）」专用分组 | 外接客户端改用「Codex Lite（特价福利）」「Codex Pro（外接版）」或「GPT 官方直连」分组 |
