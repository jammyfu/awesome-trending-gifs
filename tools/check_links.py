#!/usr/bin/env python3
"""Network checks: source and license URLs are reachable.

403/429 and timeouts are warnings (some sites block bots). 404 and other
hard failures fail the run. Standard library only. No telemetry.
"""
from __future__ import annotations

import socket
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from common import ROOT, catalog_entries, load_entries, load_rights

UA = "Mozilla/5.0 (compatible; awesome-trending-gifs-linkcheck/1.0)"
TIMEOUT = -1


def fetch_once(url: str) -> int:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Range": "bytes=0-1023"})
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            return response.status
    except urllib.error.HTTPError as exc:
        if exc.code in (405, 416):
            req = urllib.request.Request(url, headers={"User-Agent": UA}, method="HEAD")
            try:
                with urllib.request.urlopen(req, timeout=30) as response:
                    return response.status
            except urllib.error.HTTPError as inner:
                return inner.code
            except Exception:
                return exc.code
        return exc.code
    except (TimeoutError, socket.timeout):
        return TIMEOUT
    except urllib.error.URLError as exc:
        return TIMEOUT if isinstance(exc.reason, (TimeoutError, socket.timeout)) else 0
    except Exception:
        return 0


def fetch(url: str) -> int:
    code = fetch_once(url)
    for _ in range(2):
        if code in (0, TIMEOUT, 429) or (isinstance(code, int) and code >= 500):
            time.sleep(2)
            code = fetch_once(url)
        else:
            break
    return code


def collect_urls() -> list[str]:
    data = load_entries()
    targets: set[str] = set()
    for entry in catalog_entries(data):
        targets.add(entry["source_url"])
        if entry.get("license_source"):
            targets.add(entry["license_source"])
    for rec in load_rights().get("assets", []):
        for key in ("source_url", "license_url", "evidence_url"):
            url = rec.get(key)
            if url:
                targets.add(url)
    return sorted(targets)


def main() -> int:
    targets = collect_urls()
    with ThreadPoolExecutor(8) as pool:
        results = dict(zip(targets, pool.map(fetch, targets)))
    errors, warnings = [], []
    for url, code in results.items():
        if code in (403, 429):
            warnings.append(f"{code} (bot-blocked?) {url}")
        elif code == TIMEOUT:
            warnings.append(f"timeout {url}")
        elif code == 0 or (isinstance(code, int) and code >= 400):
            errors.append(f"{code or 'unreachable'} {url}")
    for item in warnings:
        print("WARN:", item)
    for item in errors:
        print("ERROR:", item)
    print(f"Checked {len(results)} URLs; {len(errors)} errors, {len(warnings)} warnings.")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
