"""Smoke test for Purdue GenAI Studio: list models, then one chat completion.

    python tools/ai_smoke_test.py

Reads GENAI_API_KEY from the environment or from .env in the project root.
Never prints the key or any request headers.
"""

import json
import os
import ssl
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

BASE = "https://genai.rcac.purdue.edu/api"
MODEL = "gemma4:26b-a4b"
ENV_PATH = Path(__file__).resolve().parent.parent / ".env"


def tls_context() -> ssl.SSLContext:
    """Verified TLS. python.org builds on macOS ship without a CA bundle, so fall
    back to certifi or the macOS system bundle; verification is never turned off."""
    paths = ssl.get_default_verify_paths()
    if paths.cafile or (paths.capath and os.listdir(paths.capath)):
        return ssl.create_default_context()
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        return ssl.create_default_context(cafile="/etc/ssl/cert.pem")


def api_key() -> str:
    key = os.environ.get("GENAI_API_KEY", "").strip()
    if not key and ENV_PATH.exists():
        for line in ENV_PATH.read_text().splitlines():
            name, _, value = line.partition("=")
            if name.strip() == "GENAI_API_KEY":
                key = value.strip().strip("'\"")
    if not key:
        sys.exit("FAIL: GENAI_API_KEY not found in the environment or .env")
    return key


def call(path: str, key: str, body: dict | None = None):
    """Return (HTTP status, parsed JSON or None). Errors never include headers."""
    request = urllib.request.Request(
        f"{BASE}/{path}",
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        method="POST" if body is not None else "GET",
    )
    try:
        with urllib.request.urlopen(request, timeout=120, context=tls_context()) as response:
            status, raw = response.status, response.read()
    except urllib.error.HTTPError as err:
        status, raw = err.code, err.read()
    except urllib.error.URLError as err:
        return None, f"network error: {err.reason}"
    try:
        return status, json.loads(raw) if raw.strip() else None
    except json.JSONDecodeError:
        return status, raw.decode(errors="replace")[:200]


def main():
    key = api_key()

    status, models = call("models", key)
    names = [m.get("id") or m.get("name") for m in (models or {}).get("data", [])] \
        if isinstance(models, dict) else []
    print(f"GET /api/models -> HTTP {status}")
    for name in names:
        print(f"  {name}")
    if not names:
        print(f"  (no model names in response: {str(models)[:200]})")

    body = {"model": MODEL, "stream": False,
            "messages": [{"role": "user", "content": "Reply with the single word: ready"}]}
    for attempt in (1, 2):
        status, reply = call("chat/completions", key, body)
        print(f"POST /api/chat/completions (attempt {attempt}) -> HTTP {status}")
        if isinstance(reply, dict) and reply.get("choices"):
            break
        print(f"  no choices in response: {str(reply)[:200]}")
        if attempt == 1:
            print("  waiting 60 seconds, then retrying once")
            time.sleep(60)

    text = ""
    if isinstance(reply, dict) and reply.get("choices"):
        text = (reply["choices"][0].get("message") or {}).get("content") or ""
        print(f"  reply: {text.strip()!r}")

    listed = MODEL in names
    if status == 200 and text.strip() and listed:
        print(f"PASS: {MODEL} is listed and returned a reply")
    else:
        reasons = [r for r, bad in (("model not listed", not listed),
                                    ("no reply text", not text.strip()),
                                    (f"HTTP {status}", status != 200)) if bad]
        print(f"FAIL: {'; '.join(reasons)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
