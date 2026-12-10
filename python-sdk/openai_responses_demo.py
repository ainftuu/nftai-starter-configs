#!/usr/bin/env python3
"""NFTAI OpenAI SDK template: Responses API & streaming Chat Completions.

Docs: https://nftai.fun/docs/api-scripts/
Usage:
  export NFTAI_API_KEY="sk-..."
  export NFTAI_OPENAI_MODEL="gpt-6.2-sol"   # optional
  python python-sdk/openai_responses_demo.py
  python python-sdk/openai_responses_demo.py --mode chat
"""

from __future__ import annotations

import argparse
import os
import sys

from openai import OpenAI

DEFAULT_BASE_URL = "https://api.nftai.fun/v1"
DEFAULT_MODEL = "gpt-6.2-sol"


def build_client() -> OpenAI:
    api_key = os.environ.get("NFTAI_API_KEY") or os.environ.get("OPENAI_API_KEY")
    if not api_key or api_key.startswith("YOUR_"):
        print("Error: set NFTAI_API_KEY (or OPENAI_API_KEY) before running.", file=sys.stderr)
        sys.exit(1)

    base_url = os.environ.get("OPENAI_BASE_URL", DEFAULT_BASE_URL).rstrip("/")
    if not base_url.endswith("/v1"):
        base_url = f"{base_url}/v1"

    return OpenAI(api_key=api_key, base_url=base_url, timeout=120.0)


def run_responses(client: OpenAI, model: str, prompt: str) -> None:
    resp = client.responses.create(
        model=model,
        input=prompt,
    )
    print("=== OpenAI Responses API ===")
    print(resp.output_text)
    if getattr(resp, "usage", None):
        print(f"\n[usage] {resp.usage}")


def run_chat_stream(client: OpenAI, model: str, prompt: str) -> None:
    print("=== OpenAI Chat Completions (Streaming) ===")
    stream = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        stream=True,
    )
    for chunk in stream:
        delta = chunk.choices[0].delta.content if chunk.choices else None
        if delta:
            print(delta, end="", flush=True)
    print()


def main() -> None:
    parser = argparse.ArgumentParser(description="NFTAI OpenAI SDK demo")
    parser.add_argument(
        "--mode",
        choices=("responses", "chat"),
        default="responses",
        help="API protocol to call (default: responses)",
    )
    parser.add_argument(
        "--model",
        default=os.environ.get("NFTAI_OPENAI_MODEL", DEFAULT_MODEL),
        help=f"Model ID available in your key group (default: {DEFAULT_MODEL})",
    )
    parser.add_argument(
        "--prompt",
        default="用三点总结如何排查 API 404 与 401 报错。",
        help="Prompt text to send",
    )
    args = parser.parse_args()

    client = build_client()
    if args.mode == "responses":
        run_responses(client, args.model, args.prompt)
    else:
        run_chat_stream(client, args.model, args.prompt)


if __name__ == "__main__":
    main()
