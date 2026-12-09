"""Can a `claude setup-token` OAuth token call the Anthropic Messages API reliably,
and does the API report prompt-cache usage the way the price sheet describes?

Reads CLAUDE_CODE_OAUTH_TOKEN from week1/.env. Never prints or logs the token.
Appends one JSONL line per call to probes/setup-token-probe.jsonl.

    python3 probes/setup_token_probe.py
"""

import json
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

WEEK_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = WEEK_DIR / ".env"
LOG_FILE = Path(__file__).resolve().parent / "setup-token-probe.jsonl"

API_URL = "https://api.anthropic.com/v1/messages"
CHEAP_MODEL = "claude-haiku-5-5"
OTHER_MODEL = "claude-sonnet-5-5"
PLAIN_CALLS = 5

CACHE_PREFIX = (
    "You review pull requests for a payments company. "
    "Every change under payments/ or auth/ needs a careful read of error handling, "
    "idempotency, currency rounding and logging of personal data. "
) * 160


def read_token():
    for line in ENV_FILE.read_text().splitlines():
        key, _, value = line.partition("=")
        if key.strip() == "CLAUDE_CODE_OAUTH_TOKEN":
            return value.strip().strip('"')
    raise SystemExit(f"CLAUDE_CODE_OAUTH_TOKEN not found in {ENV_FILE}")


def call(token, step, model, system, user_text):
    body = {
        "model": model,
        "max_tokens": 16,
        "messages": [{"role": "user", "content": user_text}],
    }
    if system:
        body["system"] = system
    request = urllib.request.Request(
        API_URL,
        data=json.dumps(body).encode(),
        headers={
            "Authorization": f"Bearer {token}",
            "anthropic-version": "2023-06-01",
            "anthropic-beta": "oauth-2025-04-20",
            "content-type": "application/json",
        },
    )
    started = time.monotonic()
    record = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "step": step,
        "model": model,
    }
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            payload = json.loads(response.read())
            record.update(status=response.status, usage=payload.get("usage"), headers=_useful_headers(response.headers))
    except urllib.error.HTTPError as error:
        record.update(status=error.code, error=error.read().decode(errors="replace")[:500], headers=_useful_headers(error.headers))
    except urllib.error.URLError as error:
        record.update(status=None, error=str(error.reason)[:500])
    record["latency_s"] = round(time.monotonic() - started, 2)
    with LOG_FILE.open("a") as log:
        log.write(json.dumps(record) + "\n")
    return record


def _useful_headers(headers):
    return {k: v for k, v in headers.items() if k.lower().startswith("anthropic-ratelimit") or k.lower() in ("request-id", "retry-after")}


def cached_system():
    return [{"type": "text", "text": CACHE_PREFIX, "cache_control": {"type": "ephemeral"}}]


def main():
    token = read_token()
    steps = [(f"plain-{i + 1}", CHEAP_MODEL, None, "Reply with the word ok.") for i in range(PLAIN_CALLS)]
    steps += [
        ("cache-write", CHEAP_MODEL, cached_system(), "Reply with the word ok."),
        ("cache-read", CHEAP_MODEL, cached_system(), "Reply with the word yes."),
        ("switch-model", OTHER_MODEL, cached_system(), "Reply with the word ok."),
        ("switch-back", CHEAP_MODEL, cached_system(), "Reply with the word ok."),
    ]
    print(f"{'step':<14}{'model':<20}{'status':<8}{'latency':<9}{'input':<8}{'cache_w':<9}{'cache_r':<9}")
    for step, model, system, text in steps:
        record = call(token, step, model, system, text)
        usage = record.get("usage") or {}
        print(
            f"{step:<14}{model:<20}{str(record['status']):<8}{record['latency_s']:<9}"
            f"{usage.get('input_tokens', '-')!s:<8}{usage.get('cache_creation_input_tokens', '-')!s:<9}"
            f"{usage.get('cache_read_input_tokens', '-')!s:<9}"
        )
        if record.get("error"):
            print(f"  error: {record['error'][:200]}")
    print(f"\nFull records: {LOG_FILE}")


if __name__ == "__main__":
    main()
