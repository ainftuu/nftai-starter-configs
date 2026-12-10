#!/usr/bin/env python3
"""Zero-dependency checker for NFTAI available models (/v1/models) and free usage (/v1/usage).

Both endpoints do not consume token balance.
Docs: https://nftai.fun/docs/api-scripts/#query-usage
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

API_BASE = "https://api.nftai.fun/v1"
USER_AGENT = "nftai-starter-configs/1.0"


def fetch_json(url: str, api_key: str, timeout: int = 30) -> dict:
    req = urllib.request.Request(
        url,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Accept": "application/json",
            "User-Agent": USER_AGENT,
        },
        method="GET",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    parser = argparse.ArgumentParser(description="Query NFTAI /v1/usage (free) and /v1/models")
    parser.add_argument(
        "--base-url",
        default=os.environ.get("OPENAI_BASE_URL", API_BASE),
        help=f"OpenAI-compatible base URL (default: {API_BASE})",
    )
    parser.add_argument(
        "--models-only",
        action="store_true",
        help="Only print available model IDs for this key",
    )
    args = parser.parse_args()

    api_key = (
        os.environ.get("NFTAI_API_KEY")
        or os.environ.get("OPENAI_API_KEY")
        or os.environ.get("ANTHROPIC_AUTH_TOKEN")
        or os.environ.get("GEMINI_API_KEY")
    )
    if not api_key or api_key.startswith("YOUR_"):
        print("Error: please set NFTAI_API_KEY before running.", file=sys.stderr)
        sys.exit(1)

    base = args.base_url.rstrip("/")
    if not base.endswith("/v1"):
        base = f"{base}/v1"

    try:
        models_payload = fetch_json(f"{base}/models", api_key)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        print(f"[FAIL] GET /v1/models -> HTTP {exc.code}: {body}", file=sys.stderr)
        sys.exit(1)
    except Exception as exc:
        print(f"[FAIL] GET /v1/models -> {exc}", file=sys.stderr)
        sys.exit(1)

    model_ids = sorted(
        item.get("id", "")
        for item in models_payload.get("data", [])
        if isinstance(item, dict) and item.get("id")
    )
    print(f"=== Available Models ({len(model_ids)}) ===")
    for mid in model_ids:
        print(f"  - {mid}")

    if args.models_only:
        return

    print("\n=== Key Usage & Quota (GET /v1/usage, Free) ===")
    try:
        usage_payload = fetch_json(f"{base}/usage", api_key)
        print(json.dumps(usage_payload, ensure_ascii=False, indent=2))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        print(f"[WARN] GET /v1/usage -> HTTP {exc.code}: {body}", file=sys.stderr)


if __name__ == "__main__":
    main()
