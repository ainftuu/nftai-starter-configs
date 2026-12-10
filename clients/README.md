# 主流开源 AI 客户端与生态工具接入速查

使用第三方客户端 / IDE 插件时，请选择**允许外接的通用分组密钥**（避免使用「仅限 CC / 仅限 Codex」专用分组）。

| 客户端 / 工具 | 协议模式 | Base URL | 备注与官方图文教程 |
| :--- | :--- | :--- | :--- |
| **CC Switch** | 多 CLI 一键切换 | Claude / Gemini：`https://api.nftai.fun`<br>Codex / OpenCode：`https://api.nftai.fun/v1` | 支持控制台 `ccswitch://` 一键唤起导入 · [教程](https://nftai.fun/docs/cc-switch/) |
| **Cline / Roo Code** | Anthropic 原生（推荐 Claude）<br>OpenAI Compatible（全厂商） | Anthropic：`https://api.nftai.fun`<br>OpenAI：`https://api.nftai.fun/v1` | Anthropic 模式原生支持 Prompt Caching · [教程](https://nftai.fun/docs/cline/) |
| **OpenCode** | `@ai-sdk/anthropic` / `@ai-sdk/openai`<br>`@ai-sdk/google` | Claude / GPT / 兼容：`https://api.nftai.fun/v1`<br>Gemini 分组：`https://api.nftai.fun/v1beta` | 注意 `@ai-sdk/google` 必须带 `/v1beta` · [教程](https://nftai.fun/docs/opencode/) |
| **Cherry Studio** | OpenAI 兼容 / Anthropic 原生 | OpenAI：`https://api.nftai.fun/v1`<br>Anthropic：`https://api.nftai.fun` | 桌面全能知识库与多模型客户端 · [教程](https://nftai.fun/docs/cherry-studio/) |
| **Chatbox** | OpenAI 兼容 | `https://api.nftai.fun/v1` | 跨平台轻量桌面/移动端对话工具 · [教程](https://nftai.fun/docs/chatbox/) |
| **Cursor** | Override OpenAI Base URL | `https://api.nftai.fun/v1` | 在 Models 中手动 `+ Add Model` 添加精确模型 ID · [教程](https://nftai.fun/docs/cursor/) |
| **沉浸式翻译 / Bob** | OpenAI 兼容 | `https://api.nftai.fun/v1/chat/completions`（或 `https://api.nftai.fun/v1`） | 浏览器网页双语翻译与 macOS 划词翻译 · [教程](https://nftai.fun/docs/immersive-translate/) |

更多客户端（Grok Build、DeepSeek Harness、TRAE SOLO、OpenClaw、Hermes、AstrBot 等）请查看完整文档站：[https://nftai.fun/docs.html](https://nftai.fun/docs.html)。
