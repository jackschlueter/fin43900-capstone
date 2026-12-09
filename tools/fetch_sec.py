"""Download one SEC EDGAR document with the User-Agent SEC requires.

    python tools/fetch_sec.py URL OUTPUT_PATH

Reads SEC_USER_AGENT ("Name email") from the environment or .env; never prints it.
Prints the download date (UTC), byte count and SHA-256.
"""

import hashlib
import os
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ai_smoke_test import ENV_PATH, tls_context  # noqa: E402


def user_agent() -> str:
    value = os.environ.get("SEC_USER_AGENT", "").strip()
    if not value and ENV_PATH.exists():
        for line in ENV_PATH.read_text().splitlines():
            name, _, rest = line.partition("=")
            if name.strip() == "SEC_USER_AGENT":
                value = rest.strip().strip("'\"")
    if "@" not in value:
        sys.exit("STOP: set SEC_USER_AGENT to 'Your Name your@email' in the environment or .env")
    return value


def main(url: str, output: str):
    request = urllib.request.Request(url, headers={"User-Agent": user_agent(),
                                                   "Accept-Encoding": "identity"})
    with urllib.request.urlopen(request, timeout=120, context=tls_context()) as response:
        data = response.read()
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        sys.exit(f"STOP: {path} already exists; not overwriting")
    path.write_bytes(data)
    print(f"url: {url}")
    print(f"saved: {path}")
    print(f"downloaded_utc: {datetime.now(timezone.utc):%Y-%m-%dT%H:%M:%SZ}")
    print(f"bytes: {len(data)}")
    print(f"sha256: {hashlib.sha256(data).hexdigest()}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
