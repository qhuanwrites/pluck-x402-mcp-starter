#!/usr/bin/env python3
"""
Pluck x402 / MCP starter kit.

A tiny, dependency-light client for the Pluck data & commerce APIs
(https://plucklive.com/agents) plus a ready-to-wire MCP setup.

Two ways to authenticate:
  * x-pluck-key  -- a free evaluation key (10 calls/day, 30 days):
                    POST https://plucklive.com/api/keys/free  {"email": "you@brand.com"}
  * x402         -- pay-per-call in Base USDC with any x402 client.
                    Unkeyed requests get a 402 quote you can inspect.

Usage:
    export PLUCK_KEY="plk1...."
    python pluck_client.py url-markdown https://plucklive.com
    python pluck_client.py score-hook "Stop scrolling if your sheets never fit"
    python pluck_client.py domain-intel plucklive.com
    python pluck_client.py quote url-markdown https://example.com   # show the 402 quote

Every command prints the raw JSON the API returned, so the output can be
piped into jq or saved as a fixture.
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

BASE = "https://plucklive.com"
KEY = os.environ.get("PLUCK_KEY", "").strip()


def call(path: str, params: dict | None = None, key: str | None = None) -> tuple[int, dict]:
    """GET a Pluck endpoint and return (http_status, parsed_json)."""
    url = BASE + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    headers = {
        "Accept": "application/json",
        "User-Agent": "pluck-x402-starter/1.0",
    }
    use_key = KEY if key is None else key
    if use_key:
        headers["x-pluck-key"] = use_key
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        try:
            return e.code, json.loads(body)
        except json.JSONDecodeError:
            return e.code, {"raw": body[:2000]}


# --- thin wrappers, one per endpoint we actually exercised -------------------

def url_markdown(url: str) -> tuple[int, dict]:
    """Deterministic, zero-LLM page -> clean Markdown + title/headings/JSON-LD."""
    return call("/api/x402/url-markdown", {"url": url})


def score_hook(hook: str, product: str | None = None) -> tuple[int, dict]:
    """0-3 TikTok retention score for an opening hook (Google Jev, ~200ms)."""
    p = {"hook": hook}
    if product:
        p["product"] = product
    return call("/api/x402/score-hook", p)


def domain_intel(domain: str) -> tuple[int, dict]:
    """DNS A/MX/NS, SPF/DMARC, DNS provider and live HTTPS security headers."""
    return call("/api/x402/domain-intel", {"domain": domain})


def seo_meta_audit(url: str) -> tuple[int, dict]:
    """Technical SEO + AI/GEO readiness score, JSON-LD, robots.txt AI bots, llms.txt."""
    return call("/api/x402/seo-meta-audit", {"url": url})


def shopify_extract(url: str) -> tuple[int, dict]:
    """Zero-LLM Shopify/store extractor: price, currency, variants, stock, images."""
    return call("/api/x402/shopify-extract", {"url": url})


def quote(path: str, params: dict) -> tuple[int, dict]:
    """Call an endpoint with no key so you can read the x402 payment quote."""
    return call(path, params, key="")


COMMANDS = {
    "url-markdown": lambda a: url_markdown(a[0]),
    "score-hook": lambda a: score_hook(a[0], a[1] if len(a) > 1 else None),
    "domain-intel": lambda a: domain_intel(a[0]),
    "seo-meta-audit": lambda a: seo_meta_audit(a[0]),
    "shopify-extract": lambda a: shopify_extract(a[0]),
    "quote": lambda a: quote("/api/x402/" + a[0], {"url": a[1]} if len(a) > 1 else {}),
}


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[1] in {"-h", "--help"}:
        print(__doc__)
        return 0
    name, args = argv[1], argv[2:]
    if name not in COMMANDS:
        print(f"unknown command {name!r}; try one of: {', '.join(COMMANDS)}", file=sys.stderr)
        return 2
    status, payload = COMMANDS[name](args)
    print(json.dumps({"status": status, "command": name, "args": args, "response": payload},
                     indent=2, ensure_ascii=False))
    return 0 if status == 200 else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
