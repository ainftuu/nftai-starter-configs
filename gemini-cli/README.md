# Gemini CLI 接入模板

> 官方完整教程：[https://nftai.fun/docs/gemini/](https://nftai.fun/docs/gemini/)

## 1. 安装 Gemini CLI

```bash
npm install -g @google/gemini-cli
gemini --version
```

## 2. 设置环境变量

```bash
# macOS / Linux / WSL
export GOOGLE_GEMINI_BASE_URL="https://api.nftai.fun"
export GEMINI_API_KEY="YOUR_NFTAI_KEY"
export GEMINI_MODEL="gemini-4-neon"
```

```powershell
# Windows PowerShell
$env:GOOGLE_GEMINI_BASE_URL = "https://api.nftai.fun"
$env:GEMINI_API_KEY = "YOUR_NFTAI_KEY"
$env:GEMINI_MODEL = "gemini-4-neon"
```

> **注意**：`GOOGLE_GEMINI_BASE_URL` 填根地址 `https://api.nftai.fun`，**不要加 `/v1` 或 `/v1beta`**；请使用 Gemini 文本分组密钥（如 `Gemini（特价渠道）`），常用模型包括 `gemini-4-neon`、`gemini-4-carbon`、`gemini-3.8-flash`、`gemini-2.5-pro`。

## 3. 解决单次无头模式（`gemini -p`）报错 `Invalid auth method selected`

将本目录的 [`settings.json`](settings.json) 复制到 `~/.gemini/settings.json`（Windows 为 `%USERPROFILE%\.gemini\settings.json`；若已有文件请先备份并仅合并 `security.auth.selectedType` 字段）：

```json
{
  "security": {
    "auth": {
      "selectedType": "gemini-api-key"
    }
  }
}
```

## 4. 运行验证

```bash
# 单次非交互验证
gemini -p "只回复：连接成功"

# 交互式终端
gemini
```

## 5. 常见排坑

| 现象 | 原因 | 解决方法 |
| :--- | :--- | :--- |
| `Invalid auth method selected` | 未完成首次交互就直接调用 `gemini -p` | 写入 `~/.gemini/settings.json` 中的 `selectedType: "gemini-api-key"` |
| `API key group platform is not gemini` | 密钥绑定在 Claude / GPT 等非 Gemini 分组 | 在控制台换用 Gemini 分组密钥 |
| `404` / `model_not_found` | `GOOGLE_GEMINI_BASE_URL` 多写了 `/v1`，或模型名拼写错误 | 根地址改为 `https://api.nftai.fun` 并核对 [价格页](https://nftai.fun/pricing.html) |
| 仍弹出 Google 账号登录 | 当前终端未读取到 `GEMINI_API_KEY` | 在同一终端检查 `GEMINI_API_KEY` 非空 |
