#!/usr/bin/env python3
"""NFTAI Gemini template: google-genai SDK + zero-dependency native REST fallback.

Docs: https://nftai.fun/docs/gemini/
Usage:
  export GEMINI_API_KEY="sk-..."   # Gemini group key
  export GEMINI_MODEL="gemini-4-neon"
  python python-sdk/gemini_demo.py
  python python-sdk/gemini_demo.py --rest
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

DEFAULT_BASE_URL = "https://api.nftai.fun"
DEFAULT_MODEL = "gemini-4-neon"
USER_AGENT = "nftai-starter-configs/1.0"


def get_config() -> tuple[str, str]:
    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("NFTAI_API_KEY")
    if not api_key or api_key.startswith("YOUR_"):
        print("Error: set GEMINI_API_KEY (or NFTAI_API_KEY) with a Gemini group key.", file=sys.stderr)
        sys.exit(1)

    base_url = os.environ.get("GOOGLE_GEMINI_BASE_URL", DEFAULT_BASE_URL).rstrip("/")
    for suffix in ("/v1beta", "/v1"):
        if base_url.endswith(suffix):
            base_url = base_url[: -len(suffix)]
    return api_key, base_url


def run_rest(api_key: str, base_url: str, model: str, prompt: str) -> None:
    url = f"{base_url}/v1beta/models/{model}:generateContent"
    payload = {"contents": [{"parts": [{"text": prompt}]}]}
    req = urllib.request.Request(
        url,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={
            "x-goog-api-key": api_key,
            "Content-Type": "application/json",
            "User-Agent": USER_AGENT,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        print(f"HTTP {exc.code}: {body}", file=sys.stderr)
        sys.exit(1)

    candidates = data.get("candidates") or []
    if candidates:
        parts = candidates[0].get("content", {}).get("parts", [])
        text = "".join(p.get("text", "") for p in parts)
        print("=== Gemini Native REST ===")
        print(text)
    else:
        print(json.dumps(data, ensure_ascii=False, indent=2))


def run_sdk(api_key: str, base_url: str, model: str, prompt: str) -> None:
    try:
        from google import genai
        from google.genai import types
    except ImportError:
        print("google-genai not installed; falling back to --rest mode.", file=sys.stderr)
        run_rest(api_key, base_url, model, prompt)
        return

    client = genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(base_url=base_url),
    )
    resp = client.models.generate_content(model=model, contents=prompt)
    print("=== Google GenAI SDK ===")
    print(resp.text)


def main() -> None:
    parser = argparse.ArgumentParser(description="NFTAI Gemini SDK / REST demo")
    parser.add_argument(
        "--model",
        default=os.environ.get("GEMINI_MODEL", DEFAULT_MODEL),
        help=f"Gemini model ID (default: {DEFAULT_MODEL})",
    )
    parser.add_argument(
        "--prompt",
        default="用一句话说明 Gemini CLI 连接自定义接口的注意事项。",
        help="Prompt text",
    )
    parser.add_argument(
        "--rest",
        action="store_true",
        help="Use zero-dependency stdlib REST call instead of google-genai SDK",
    )
    args = parser.parse_args()

    api_key, base_url = get_config()
    if args.rest:
        run_rest(api_key, base_url, args.model, args.prompt)
    else:
        run_sdk(api_key, base_url, args.model, args.prompt)


if __name__ == "__main__":
    main()
