#!/usr/bin/env python3
"""Check the experimental scanner readiness endpoint.

Exit 0 only when /health/ready returns HTTP 200, status LIVE, ready=true,
scheduler_running=true and heartbeat_task_running=true.

No secret is needed. The public endpoint is called without a token.
The base URL comes from the non-secret repository variable SCANNER_BASE_URL.
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from typing import Any


def fail(message: str) -> int:
    # GitHub Actions turns ::error:: lines into an annotation and a failed run.
    # A failed run triggers the GitHub Actions failure email notification.
    print(f"::error::{message}")
    return 1


def main() -> int:
    base_url = str(os.environ.get("SCANNER_BASE_URL") or "").strip()
    if not base_url:
        return fail(
            "Repository variable SCANNER_BASE_URL is not set. "
            "Add the Render service base URL in Settings > Secrets and variables > Actions > Variables."
        )
    if not base_url.startswith("https://") and not base_url.startswith("http://"):
        return fail("SCANNER_BASE_URL must start with https:// or http://.")

    url = base_url.rstrip("/") + "/health/ready"
    print(f"Checking {url}")

    try:
        request = urllib.request.Request(
            url,
            headers={"Accept": "application/json", "User-Agent": "signal-ai-pro-experimental-monitor"},
            method="GET",
        )
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                status_code = int(response.status)
                raw = response.read()
        except urllib.error.HTTPError as exc:
            status_code = int(exc.code)
            raw = exc.read()
    except Exception as exc:
        return fail(f"Health request failed: {type(exc).__name__}: {exc}")

    print(f"HTTP status: {status_code}")
    text = raw.decode("utf-8", errors="replace").strip()

    try:
        payload: Any = json.loads(text)
    except Exception as exc:
        return fail(f"Health response is not valid JSON (HTTP {status_code}): {exc}")
    if not isinstance(payload, dict):
        return fail("Health response JSON is not an object.")

    status = str(payload.get("status") or "").upper()
    ready = payload.get("ready") is True
    scheduler_running = payload.get("scheduler_running") is True
    heartbeat_task_running = payload.get("heartbeat_task_running") is True
    latest_scan_status = payload.get("latest_scan_status")

    print(
        "Summary: "
        f"status={status or 'MISSING'} ready={ready} "
        f"scheduler_running={scheduler_running} "
        f"heartbeat_task_running={heartbeat_task_running} "
        f"latest_scan_status={latest_scan_status}"
    )
    reasons = payload.get("readiness_reasons") or []

    if status_code != 200:
        return fail(f"Experimental scanner is not healthy: HTTP {status_code}, status={status or 'MISSING'}.")
    if status != "LIVE":
        return fail(f"Experimental scanner status is {status or 'MISSING'}, not LIVE.")
    if not ready:
        return fail(f"Experimental scanner is not ready. Reasons: {reasons}")
    if not scheduler_running:
        return fail("Experimental scanner scheduler task is not running.")
    if not heartbeat_task_running:
        return fail("Experimental scanner heartbeat task is not running.")

    print("OK: experimental scanner is LIVE and ready.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
