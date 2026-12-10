# Python SDK 接入模板

> 官方接口与脚本教程：[https://nftai.fun/docs/api-scripts/](https://nftai.fun/docs/api-scripts/)

## 1. 安装依赖

```bash
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows PowerShell
# .\.venv\Scripts\Activate.ps1

pip install -r python-sdk/requirements.txt
```

> `check_usage.py` 与 `gemini_demo.py --rest` 仅依赖 Python 3 标准库，无需额外安装包。

## 2. 设置密钥

```bash
export NFTAI_API_KEY="YOUR_NFTAI_KEY"
```

```powershell
$env:NFTAI_API_KEY = "YOUR_NFTAI_KEY"
```

## 3. 运行示例

| 脚本 | 说明 | 运行命令 |
| :--- | :--- | :--- |
| [`check_usage.py`](check_usage.py) | 零依赖查询当前密钥可用模型（`/v1/models`）与**免费余额/用量**（`/v1/usage`） | `python python-sdk/check_usage.py` |
| [`openai_responses_demo.py`](openai_responses_demo.py) | 官方 `openai` SDK 调用 **Responses API** 与 **Chat Completions 流式输出** | `python python-sdk/openai_responses_demo.py` |
| [`anthropic_cache_demo.py`](anthropic_cache_demo.py) | 官方 `anthropic` SDK 调用 Messages API，并验证 **Prompt Cache 写入与命中** | `python python-sdk/anthropic_cache_demo.py` |
| [`gemini_demo.py`](gemini_demo.py) | `google-genai` SDK 与零依赖原生 REST 调用 Gemini 模型 | `python python-sdk/gemini_demo.py` |

## 4. 工程注意事项

- **显式设置 `User-Agent`**：使用 Python 标准库 `urllib.request` 请求接口时，务必自定义 `User-Agent` 请求头，避免默认 `Python-urllib/...` 触发上游边缘防护返回 502。本仓库所有标准库脚本均已内置。
- **失败重试原则**：明确返回非 200 且无用量时采用指数退避重试；若已收到部分流式输出或客户端超时，请先通过 `GET /v1/usage` 或控制台核对用量后再决定是否重发。
