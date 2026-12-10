# Claude Code 接入模板

> 官方完整教程：[https://nftai.fun/docs/claude/](https://nftai.fun/docs/claude/)

## 1. 安装 Claude Code

```bash
npm install -g @anthropic-ai/claude-code
claude --version
```

## 2. 推荐配置方式：`~/.claude/settings.json`（CLI 与 VS Code 插件共用）

将本目录的 [`settings.json`](settings.json) 复制到用户目录并替换 `YOUR_NFTAI_KEY`：

- **macOS / Linux / WSL**：`~/.claude/settings.json`
- **Windows**：`%USERPROFILE%\.claude\settings.json`

```json
{
  "env": {
    "ANTHROPIC_BASE_URL": "https://api.nftai.fun",
    "ANTHROPIC_AUTH_TOKEN": "YOUR_NFTAI_KEY",
    "ANTHROPIC_MODEL": "claude-sonnet-5-5",
    "ANTHROPIC_DEFAULT_HAIKU_MODEL": "claude-sonnet-5-5",
    "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1"
  }
}
```

### 字段说明

- `ANTHROPIC_BASE_URL`：填写根地址 `https://api.nftai.fun`，**不要加 `/v1` 或 `/v1/messages`**（客户端会自动补全路径）。
- `ANTHROPIC_MODEL`：填写所选 Claude 分组支持的模型 ID（如 `claude-opus-5-5`、`claude-sonnet-5-5`、`claude-sonnet-4-6`）。
- `ANTHROPIC_DEFAULT_HAIKU_MODEL`：用于标题生成等后台轻量任务；如果当前分组支持 `claude-haiku-5-5` 可填 Haiku 省费，若分组不含 Haiku 则填当前分组主模型避免报错。
- `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC`：设为 `"1"` 关闭非必要遥测流量。
- **VS Code 插件**：在扩展设置中勾选 `Disable Login Prompt` 以跳过官方账号登录提示。

## 3. 附：Claude Desktop 桌面端第三方推理

1. 准备允许外接的 Claude 分组密钥（**Claude Plus（精品）** / **Claude Max（外接版）** / **Claude 官渠（官方直连）**；注意「Claude Max（仅限CC）」仅限命令行 CLI，桌面端会返回 403）。
2. 打开 `Help → Troubleshooting → Enable Developer Mode` 并完全重启。
3. 打开 `Developer → Configure third-party inference`，地址填 `https://api.nftai.fun`（不带 `/v1`），填入密钥与模型名称并重启。

## 4. 常见排坑

| 现象 | 原因 | 解决方法 |
| :--- | :--- | :--- |
| `404` 或路径出现 `/v1/v1/messages` | `ANTHROPIC_BASE_URL` 末尾多写了 `/v1` | 改为 `https://api.nftai.fun` |
| 修改 `settings.json` 不生效 | JSON 语法错误，或系统残留旧的 `ANTHROPIC_*` 环境变量 | 运行 `python scripts/doctor.py` 检测 JSON 与环境变量冲突 |
| Cursor / Cline 用此密钥报 `403` | 使用了「Claude Max（仅限CC）」分组密钥 | 外接客户端换用「Claude Plus（精品）」或「Claude Max（外接版）」密钥 |
| `model_not_found` | 模型 ID 不在当前分组内 | 运行 `python python-sdk/check_usage.py` 或对照 [价格页](https://nftai.fun/pricing.html) 核对 |
