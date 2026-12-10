#!/usr/bin/env python3
"""NFTAI Anthropic SDK template: Messages API + Prompt Cache verification.

Docs: https://nftai.fun/docs/api-scripts/#prompt-caching
Usage:
  export ANTHROPIC_AUTH_TOKEN="sk-..."   # or NFTAI_API_KEY
  export ANTHROPIC_MODEL="claude-sonnet-5-5"
  python python-sdk/anthropic_cache_demo.py
"""

from __future__ import annotations

import argparse
import os
import sys

import anthropic

DEFAULT_BASE_URL = "https://api.nftai.fun"
DEFAULT_MODEL = "claude-sonnet-5-5"


def build_long_system_prompt() -> str:
    """Build a deterministic prefix long enough to cross Anthropic cache thresholds."""
    rules = [
        "Rule {i:03d}: Always validate base_url suffixes (/v1 vs root), never commit secrets, "
        "use exponential backoff on HTTP 429/503 only when zero usage is confirmed, and prefer "
        "structured diagnostics for enterprise engineering teams.".format(i=i)
        for i in range(1, 140)
    ]
    return "You are an enterprise engineering assistant for NFTAI.\n" + "\n".join(rules)


def build_client() -> anthropic.Anthropic:
    api_key = (
        os.environ.get("ANTHROPIC_AUTH_TOKEN")
        or os.environ.get("ANTHROPIC_API_KEY")
        or os.environ.get("NFTAI_API_KEY")
    )
    if not api_key or api_key.startswith("YOUR_"):
        print(
            "Error: set ANTHROPIC_AUTH_TOKEN (or NFTAI_API_KEY) with an external-enabled Claude key.",
            file=sys.stderr,
        )
        sys.exit(1)

    base_url = os.environ.get("ANTHROPIC_BASE_URL", DEFAULT_BASE_URL).rstrip("/")
    if base_url.endswith("/v1"):
        base_url = base_url[:-3]

    return anthropic.Anthropic(api_key=api_key, base_url=base_url, timeout=120.0)


def send_cached_request(client: anthropic.Anthropic, model: str, system_text: str, user_msg: str):
    return client.messages.create(
        model=model,
        max_tokens=256,
        system=[
            {
                "type": "text",
                "text": system_text,
                "cache_control": {"type": "ephemeral"},
            }
        ],
        messages=[{"role": "user", "content": user_msg}],
    )


def print_usage(label: str, msg) -> None:
    usage = msg.usage
    created = getattr(usage, "cache_creation_input_tokens", 0) or 0
    read = getattr(usage, "cache_read_input_tokens", 0) or 0
    print(
        f"[{label}] input={usage.input_tokens}, output={usage.output_tokens}, "
        f"cache_write={created}, cache_read={read}"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="NFTAI Anthropic Prompt Caching demo")
    parser.add_argument(
        "--model",
        default=os.environ.get("ANTHROPIC_MODEL", DEFAULT_MODEL),
        help=f"Claude model ID (default: {DEFAULT_MODEL})",
    )
    parser.add_argument(
        "--single",
        action="store_true",
        help="Send only one turn instead of two-turn write/hit verification",
    )
    args = parser.parse_args()

    client = build_client()
    system_text = build_long_system_prompt()

    first = send_cached_request(
        client, args.model, system_text, "用一句话概括上述规范的核心目标。"
    )
    print("=== Turn 1 (Cache Write) ===")
    print(first.content[0].text)
    print_usage("Turn 1", first)

    if not args.single:
        second = send_cached_request(
            client, args.model, system_text, "针对 HTTP 429 与 503 应该如何重试？一句话回答。"
        )
        print("\n=== Turn 2 (Cache Read Verification) ===")
        print(second.content[0].text)
        print_usage("Turn 2", second)


if __name__ == "__main__":
    main()
