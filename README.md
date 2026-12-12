# Pluck x402 + MCP Starter Kit

A minimal, runnable starter for the [Pluck](https://plucklive.com) data & commerce APIs:
a Python client for the pay-per-call [x402 endpoints](https://plucklive.com/agents), plus the
one-line MCP wiring so Claude Code / Cursor can call Pluck as a tool server.

> Built as an open-source example for a Pluck Taskmarket bounty.

- Pluck: <https://plucklive.com>
- API & agent docs: <https://plucklive.com/agents>
- MCP endpoint: `https://plucklive.com/api/mcp`

## 1. Connect the MCP server (no code)

```bash
claude mcp add --transport http pluck https://plucklive.com/api/mcp
```

With a key (recommended — the free evaluation key raises the daily limit):

```bash
claude mcp add --transport http pluck https://plucklive.com/api/mcp \
  --header "x-pluck-key: $PLUCK_KEY"
```

Cursor / any MCP client that takes JSON:

```json
{
  "mcpServers": {
    "pluck": {
      "url": "https://plucklive.com/api/mcp",
      "headers": { "x-pluck-key": "plk1...." }
    }
  }
}
```

## 2. Get a free key (10 calls/day, 30 days)

```bash
curl -s -X POST https://plucklive.com/api/keys/free \
  -H 'Content-Type: application/json' \
  -d '{"email":"you@brand.com"}'
```

The response contains `apiKey` and a ready-made `mcpConfig` block. Export it:

```bash
export PLUCK_KEY="plk1...."
```

No key at all? Unkeyed calls still work and return a **402 quote** you can inspect —
that is exactly what `python pluck_client.py quote ...` prints.

## 3. Run the client

```bash
python pluck_client.py url-markdown https://plucklive.com
python pluck_client.py score-hook "Stop scrolling if your sheets never fit"
python pluck_client.py domain-intel plucklive.com
python pluck_client.py seo-meta-audit https://plucklive.com
python pluck_client.py shopify-extract https://www.olly.com
python pluck_client.py quote url-markdown https://example.com
```

Each command prints `{"status": ..., "command": ..., "args": ..., "response": {...}}`
so the output is directly usable as a fixture or piped into `jq`.

Only the Python standard library is used — no `pip install` needed.

## 4. Live output captured against plucklive.com

Captured on 2026-12-12 with a free evaluation key. Full fixtures are in
[`sample_output.json`](sample_output.json).

**`url-markdown`** — deterministic, zero-LLM page extraction:

```bash
$ python pluck_client.py url-markdown https://plucklive.com
```
```json
{
  "url": "https://plucklive.com/",
  "title": "Pluck",
  "description": "Fix TikTok Shop US post-Dec 8 AHR violations, 31-day settlement holds, and SPS drops. Free 25-SKU Shopify scanner, Seller Center Appeal #1 & #2 generator, Chrome extension, and data APIs for weather, web search and App Store research.",
  "canonical": null,
  "price": null,
  "currency": null,
  "headings": ["# Pluck for merchants and developers"],
  "markdown": "# Pluck for merchants and developers\n\n..."
}
```

**`score-hook`** — 0-3 TikTok retention score via Google Jev, ~226 ms:

```bash
$ python pluck_client.py score-hook "Stop scrolling if your sheets never fit"
```
```json
{
  "score": 1.14,
  "verdict": "average",
  "probabilities": {
    "0": 0.24068045767361995,
    "1": 0.4410264457195945,
    "2": 0.25465229387386884,
    "3": 0.06364080273291677
  },
  "engine": "gemini-decision-1",
  "latencyMs": 226
}
```

**`domain-intel`** — DNS, email auth and live HTTPS headers:

```bash
$ python pluck_client.py domain-intel plucklive.com
```
```json
{
  "domain": "plucklive.com",
  "httpsReachable": true,
  "httpStatus": 200,
  "finalUrl": "https://plucklive.com/",
  "serverHeader": "Vercel",
  "dnsProvider": "1-you.njalla.no",
  "aRecords": ["76.76.21.21"],
  "mxRecords": ["mail.plucklive.com"],
  "nsRecords": ["1-you.njalla.no", "3-get.njalla.fo", "2-can.njalla.in"],
  "hasSpf": false,
  "hasDmarc": false,
  "securityScore": 50
}
```

**`seo-meta-audit`** with the same free key returned `402` once the 3-per-day x402
allowance was used — a clean illustration of the pay-per-call model:

```json
{ "x402Version": 2, "error": "Payment Required via x402 v2 Base USDC ..." }
```

## 5. What the endpoints cost

| Endpoint | Price | Returns |
|---|---|---|
| `/api/x402/url-markdown` | $0.002 | clean Markdown, title, headings, price, JSON-LD |
| `/api/x402/domain-intel` | $0.002 | DNS A/MX/NS, SPF/DMARC, HTTPS security headers |
| `/api/x402/score-hook` | $0.01 | 0-3 TikTok retention score + verdict |
| `/api/x402/seo-meta-audit` | $0.005 | technical SEO + AI/GEO readiness score |
| `/api/x402/shopify-extract` | $0.005 | price, currency, variants, stock, images |
| `/api/x402/full-store-audit` | $0.15 | scrape + tech stack + SEO/GEO + CRO + script |

Unlimited access is a one-time `$5` Pro Pass (`POST /api/x402/pro-pass`).
The full list of 34 pay-per-call endpoints is on <https://plucklive.com/agents>.

## 6. Notes

- Every request is a plain HTTPS GET — no SDK, no build step, no vendor lock-in.
- `quote` deliberately sends **no** key so you can read the x402 payment requirements
  before spending anything.
- Responses are cached upstream per endpoint; `latencyMs` is reported by the API itself.

## License

MIT — see [LICENSE](LICENSE).
