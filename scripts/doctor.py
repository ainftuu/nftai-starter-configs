#!/usr/bin/env python3
"""NFTAI Starter Doctor — zero-dependency cross-platform configuration & connectivity checker.

Checks:
  1. Environment variable conflicts, proxy settings, and Base URL /v1 suffix traps.
  2. ~/.claude/settings.json (valid JSON, UTF-8 BOM, /v1 duplication, placeholder keys).
  3. ~/.codex/config.toml (UTF-8 BOM detection, top-level model_provider placement, /v1 suffix, wire_api).
  4. ~/.gemini/settings.json (selectedType=gemini-api-key for -p headless mode).
  5. Optional live checks (--live): DNS, TLS handshake, GET /v1/models, free GET /v1/usage.

Usage:
  python scripts/doctor.py
  python scripts/doctor.py --live
  python scripts/doctor.py --fix-codex-bom
  python scripts/doctor.py --live --export-redacted
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import platform
import shutil
import socket
import ssl
import sys
import urllib.error
import urllib.request
from pathlib import Path

UTF8_BOM = b"\xef\xbb\xbf"
API_HOST = "api.nftai.fun"
API_ROOT = "https://api.nftai.fun"
API_V1 = "https://api.nftai.fun/v1"
USER_AGENT = "nftai-starter-doctor/1.0"

ERROR_HINTS = {
    401: "密钥无效、已停用或未传入请求头。请到 https://api.nftai.fun/keys 核对并确认没有旧环境变量覆盖。",
    403: "权限不足：可能是分组客户端限制（如「仅限CC / 仅限Codex」用于其他工具）、余额不足或 IP 白名单拦截。",
    404: "路径或模型不存在：请检查是否重复拼接 /v1（Claude/Gemini 填根地址，Codex/OpenAI 填 /v1）及模型 ID 是否在当前分组。",
    429: "触发限流、并发上限或密钥配额耗尽：请降低客户端并发并采用退避重试，详情见 https://nftai.fun/docs/errors/。",
    502: "上游响应异常或被边缘防护拦截：Python urllib 请设置自定义 User-Agent；确认无用量后再退避重试。",
    503: "通道暂时不可用或过载：请查看 https://nftai.fun/status.html 并稍后退避重试。",
}


class Report:
    def __init__(self) -> None:
        self.lines: list[str] = []
        self.ok = 0
        self.warn = 0
        self.fail = 0

    def add(self, level: str, title: str, detail: str = "") -> None:
        if level == "OK":
            self.ok += 1
        elif level == "WARN":
            self.warn += 1
        elif level == "FAIL":
            self.fail += 1
        line = f"[{level:<4}] {title}"
        if detail:
            line += f" — {detail}"
        self.lines.append(line)


def mask_secret(val: str | None) -> str:
    if not val:
        return "(unset)"
    if val.startswith("YOUR_"):
        return f"{val} (placeholder!)"
    if len(val) <= 10:
        return "***"
    return f"{val[:4]}...{val[-4:]} (len={len(val)})"


def check_env(rep: Report) -> None:
    rep.lines.append("\n## 1. Environment Variables")
    keys = [
        "NFTAI_API_KEY",
        "ANTHROPIC_BASE_URL",
        "ANTHROPIC_AUTH_TOKEN",
        "ANTHROPIC_API_KEY",
        "ANTHROPIC_MODEL",
        "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC",
        "OPENAI_BASE_URL",
        "OPENAI_API_KEY",
        "GOOGLE_GEMINI_BASE_URL",
        "GEMINI_API_KEY",
        "GEMINI_MODEL",
    ]
    secret_vars = {
        "NFTAI_API_KEY",
        "ANTHROPIC_AUTH_TOKEN",
        "ANTHROPIC_API_KEY",
        "OPENAI_API_KEY",
        "GEMINI_API_KEY",
    }

    for name in keys:
        val = os.environ.get(name)
        if not val:
            continue
        display = mask_secret(val) if name in secret_vars else val
        if name in secret_vars and val.startswith("YOUR_"):
            rep.add("FAIL", f"env {name}", f"still placeholder: {display}")
        else:
            rep.add("INFO", f"env {name}", display)

    # Conflict & suffix checks
    anth_url = os.environ.get("ANTHROPIC_BASE_URL", "").strip()
    if anth_url:
        if anth_url.rstrip("/").endswith("/v1") or "/v1/messages" in anth_url:
            rep.add("FAIL", "ANTHROPIC_BASE_URL suffix", f"'{anth_url}' should NOT end with /v1 (use {API_ROOT})")
        elif API_HOST not in anth_url:
            rep.add("WARN", "ANTHROPIC_BASE_URL points outside NFTAI", f"current={anth_url}")
        else:
            rep.add("OK", "ANTHROPIC_BASE_URL format", anth_url)

    if os.environ.get("ANTHROPIC_API_KEY") and os.environ.get("ANTHROPIC_AUTH_TOKEN"):
        rep.add(
            "WARN",
            "Both ANTHROPIC_API_KEY and ANTHROPIC_AUTH_TOKEN are set",
            "remove unused legacy Anthropic variables to avoid auth conflicts",
        )

    gem_url = os.environ.get("GOOGLE_GEMINI_BASE_URL", "").strip()
    if gem_url:
        if gem_url.rstrip("/").endswith(("/v1", "/v1beta")):
            rep.add("FAIL", "GOOGLE_GEMINI_BASE_URL suffix", f"'{gem_url}' should NOT end with /v1 or /v1beta (use {API_ROOT})")
        elif API_HOST not in gem_url:
            rep.add("WARN", "GOOGLE_GEMINI_BASE_URL points outside NFTAI", f"current={gem_url}")
        else:
            rep.add("OK", "GOOGLE_GEMINI_BASE_URL format", gem_url)

    oai_url = os.environ.get("OPENAI_BASE_URL", "").strip()
    if oai_url:
        if API_HOST in oai_url and not oai_url.rstrip("/").endswith("/v1"):
            rep.add("FAIL", "OPENAI_BASE_URL missing /v1", f"'{oai_url}' should be {API_V1}")
        elif API_HOST in oai_url:
            rep.add("OK", "OPENAI_BASE_URL format", oai_url)
        else:
            rep.add("WARN", "OPENAI_BASE_URL points outside NFTAI", f"current={oai_url}")

    proxies = {
        k: os.environ.get(k)
        for k in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy")
        if os.environ.get(k)
    }
    if proxies:
        rep.add(
            "WARN",
            "Proxy environment variables detected",
            f"{', '.join(proxies.keys())} — NFTAI supports direct CN access; disable proxy if TLS/timeout occurs",
        )
    else:
        rep.add("OK", "No conflicting proxy env vars detected")


def check_claude_settings(rep: Report, home: Path) -> None:
    rep.lines.append("\n## 2. Claude Code (~/.claude/settings.json)")
    cfg = home / ".claude" / "settings.json"
    if not cfg.exists():
        rep.add("INFO", f"{cfg} not found", "optional if using shell env vars")
        return

    raw = cfg.read_bytes()
    if raw.startswith(UTF8_BOM):
        rep.add("WARN", "Claude settings.json has UTF-8 BOM", "re-save as UTF-8 without BOM")
        raw = raw[len(UTF8_BOM) :]

    try:
        data = json.loads(raw.decode("utf-8"))
    except Exception as exc:
        rep.add("FAIL", "Claude settings.json invalid JSON", str(exc))
        return

    env = data.get("env") if isinstance(data, dict) else None
    if not isinstance(env, dict):
        rep.add("WARN", "Claude settings.json missing 'env' object", "see claude-code/settings.json template")
        return

    base = str(env.get("ANTHROPIC_BASE_URL", "")).strip()
    token = str(env.get("ANTHROPIC_AUTH_TOKEN", "")).strip()
    if not base:
        rep.add("WARN", "settings.json missing ANTHROPIC_BASE_URL")
    elif base.rstrip("/").endswith("/v1") or "/v1/messages" in base:
        rep.add("FAIL", "settings.json ANTHROPIC_BASE_URL has /v1", f"change '{base}' to '{API_ROOT}'")
    else:
        rep.add("OK", "settings.json ANTHROPIC_BASE_URL", base)

    if not token or token.startswith("YOUR_"):
        rep.add("FAIL", "settings.json ANTHROPIC_AUTH_TOKEN", "missing or still placeholder")
    else:
        rep.add("OK", "settings.json ANTHROPIC_AUTH_TOKEN", mask_secret(token))

    if str(env.get("CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC", "")) != "1":
        rep.add("WARN", "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC != 1", "recommended to set '1'")
    else:
        rep.add("OK", "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC", "1")


def check_codex_config(rep: Report, home: Path, fix_bom: bool) -> None:
    rep.lines.append("\n## 3. Codex CLI (~/.codex/config.toml)")
    cfg = home / ".codex" / "config.toml"
    if not cfg.exists():
        rep.add("INFO", f"{cfg} not found", "copy codex/config.toml when using Codex CLI")
        return

    raw = cfg.read_bytes()
    if raw.startswith(UTF8_BOM):
        if fix_bom:
            backup = cfg.with_suffix(".toml.bak")
            shutil.copy2(cfg, backup)
            cfg.write_bytes(raw[len(UTF8_BOM) :])
            raw = raw[len(UTF8_BOM) :]
            rep.add("OK", "Stripped UTF-8 BOM from ~/.codex/config.toml", f"backup saved to {backup}")
        else:
            rep.add(
                "FAIL",
                "~/.codex/config.toml contains UTF-8 BOM",
                "causes Codex to ignore config and prompt OpenAI login; rerun with --fix-codex-bom",
            )
    else:
        rep.add("OK", "Codex config.toml encoding", "UTF-8 without BOM")

    text = raw.decode("utf-8", errors="replace")
    in_section = False
    top_provider = False
    found_base_url = None
    found_wire_api = None
    found_env_key = None

    for raw_line in text.splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line:
            continue
        if line.startswith("[") and line.endswith("]"):
            in_section = True
            continue
        if "=" in line:
            k, v = [p.strip() for p in line.split("=", 1)]
            v_clean = v.strip().strip('"').strip("'")
            if k == "model_provider":
                if in_section:
                    rep.add(
                        "FAIL",
                        "model_provider placed inside a [section]",
                        "move model_provider and model to the very top of config.toml",
                    )
                else:
                    top_provider = True
                    rep.add("OK", "Top-level model_provider", v_clean)
            elif k == "base_url":
                found_base_url = v_clean
            elif k == "wire_api":
                found_wire_api = v_clean
            elif k == "env_key":
                found_env_key = v_clean

    if not top_provider:
        rep.add("WARN", "Top-level model_provider not found in ~/.codex/config.toml")

    if found_base_url:
        if API_HOST in found_base_url and not found_base_url.rstrip("/").endswith("/v1"):
            rep.add("FAIL", "Codex base_url missing /v1", f"change '{found_base_url}' to '{API_V1}'")
        else:
            rep.add("OK", "Codex base_url", found_base_url)

    if found_wire_api and found_wire_api != "responses":
        rep.add("WARN", f"Codex wire_api is '{found_wire_api}'", "NFTAI Codex groups expect wire_api = \"responses\"")
    elif found_wire_api:
        rep.add("OK", "Codex wire_api", found_wire_api)

    if found_env_key:
        if os.environ.get(found_env_key):
            rep.add("OK", f"Codex env_key '{found_env_key}' is populated in current shell")
        else:
            rep.add("WARN", f"Codex env_key '{found_env_key}' is empty in current shell", "export it before launching codex")


def check_gemini_settings(rep: Report, home: Path) -> None:
    rep.lines.append("\n## 4. Gemini CLI (~/.gemini/settings.json)")
    cfg = home / ".gemini" / "settings.json"
    if not cfg.exists():
        rep.add(
            "INFO",
            f"{cfg} not found",
            "if using non-interactive 'gemini -p', copy gemini-cli/settings.json to avoid Invalid auth method",
        )
        return

    try:
        data = json.loads(cfg.read_text(encoding="utf-8-sig"))
    except Exception as exc:
        rep.add("FAIL", "Gemini settings.json invalid JSON", str(exc))
        return

    selected = data.get("security", {}).get("auth", {}).get("selectedType")
    if selected == "gemini-api-key":
        rep.add("OK", "Gemini auth selectedType", selected)
    else:
        rep.add(
            "WARN",
            f"Gemini selectedType is '{selected}'",
            "set security.auth.selectedType = 'gemini-api-key' for headless gemini -p",
        )


def check_live(rep: Report) -> None:
    rep.lines.append("\n## 5. Live Network & API Checks (Free, Zero Cost)")
    try:
        ip = socket.gethostbyname(API_HOST)
        rep.add("OK", f"DNS resolution for {API_HOST}", ip)
    except Exception as exc:
        rep.add("FAIL", f"DNS resolution for {API_HOST}", str(exc))
        return

    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((API_HOST, 443), timeout=10) as sock:
            with ctx.wrap_socket(sock, server_hostname=API_HOST) as ssock:
                rep.add("OK", f"TLS handshake ({API_HOST}:443)", ssock.version() or "connected")
    except Exception as exc:
        rep.add("FAIL", f"TLS handshake ({API_HOST}:443)", str(exc))
        return

    api_key = (
        os.environ.get("NFTAI_API_KEY")
        or os.environ.get("OPENAI_API_KEY")
        or os.environ.get("ANTHROPIC_AUTH_TOKEN")
        or os.environ.get("GEMINI_API_KEY")
    )
    if not api_key or api_key.startswith("YOUR_"):
        rep.add("WARN", "Skipping /v1/models and /v1/usage", "set NFTAI_API_KEY to run authenticated checks")
        return

    for path in ("/models", "/usage"):
        url = f"{API_V1}{path}"
        req = urllib.request.Request(
            url,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Accept": "application/json",
                "User-Agent": USER_AGENT,
            },
            method="GET",
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                body = json.loads(resp.read().decode("utf-8"))
                if path == "/models":
                    count = len(body.get("data", [])) if isinstance(body, dict) else 0
                    sample = [
                        m.get("id") for m in (body.get("data", []) if isinstance(body, dict) else [])[:5] if isinstance(m, dict)
                    ]
                    rep.add("OK", f"GET /v1{path} (HTTP {resp.status})", f"{count} models; sample={', '.join(sample)}")
                else:
                    rep.add("OK", f"GET /v1{path} (HTTP {resp.status})", "usage endpoint reachable (free)")
        except urllib.error.HTTPError as exc:
            raw_err = exc.read().decode("utf-8", errors="replace")[:220]
            hint = ERROR_HINTS.get(exc.code, "see https://nftai.fun/docs/errors/")
            rep.add("FAIL", f"GET /v1{path} (HTTP {exc.code})", f"{raw_err} | Hint: {hint}")
        except Exception as exc:
            rep.add("FAIL", f"GET /v1{path}", str(exc))


def main() -> int:
    parser = argparse.ArgumentParser(description="NFTAI Starter Configs Doctor")
    parser.add_argument("--live", action="store_true", help="Run DNS, TLS, /v1/models, and free /v1/usage checks")
    parser.add_argument("--fix-codex-bom", action="store_true", help="Backup and strip UTF-8 BOM from ~/.codex/config.toml")
    parser.add_argument("--export-redacted", action="store_true", help="Print Markdown report safe for support tickets")
    args = parser.parse_args()

    rep = Report()
    now = datetime.datetime.now(datetime.timezone.utc).astimezone().isoformat(timespec="seconds")
    rep.lines.append(f"# NFTAI Doctor Report ({now})")
    rep.lines.append(f"- OS: {platform.system()} {platform.release()} ({platform.machine()})")
    rep.lines.append(f"- Python: {platform.python_version()}")

    home = Path.home()
    check_env(rep)
    check_claude_settings(rep, home)
    check_codex_config(rep, home, fix_bom=args.fix_codex_bom)
    check_gemini_settings(rep, home)
    if args.live:
        check_live(rep)

    rep.lines.append(f"\n## Summary: OK={rep.ok}, WARN={rep.warn}, FAIL={rep.fail}")
    if rep.fail > 0:
        rep.lines.append("Docs: https://nftai.fun/docs/troubleshooting/ | Errors: https://nftai.fun/docs/errors/")

    output = "\n".join(rep.lines)
    if args.export_redacted:
        print("```markdown")
        print(output)
        print("```")
    else:
        print(output)

    return 1 if rep.fail > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
