#!/usr/bin/env python3
"""Maintainer-local media fetcher (MIT: tools/LICENSE).

Reads data/entries.json and downloads reachable *direct* media into a
gitignored directory (`_local_media/` by default). Catalog text is CC0;
third-party GIF/video bytes keep their own licenses. A local copy is not
a redistribution grant.

Never writes unknown, restrictive, unlicensed, or denylist files into
`assets/`. Never changes `source_link_only` rows to `hosted`. Skips
Giphy / Tenor / Weibo packs and X/Twitter status pages (no direct file).
Hard denylist ids (seed, hearing, flip-flop, Asanagi そんなの関係ねぇ)
are skipped entirely — including local cache.

Commons `File:` pages are resolved via Special:FilePath.

Usage:
  python3 tools/fetch_media.py --dry-run
  python3 tools/fetch_media.py
  python3 tools/fetch_media.py --id commons-xcopy-right-click-save-as-guy
  python3 tools/fetch_media.py --refresh-hosted
      Re-download already-hosted clear-license Commons files into
      `_local_media/` for comparison. Does not touch `assets/` unless
      `--overwrite-hosted` is also set (then rewrite
      `data/public-media-rights.json` hashes). Compressed catalog copies
      (the 67-meme GIF) will differ from live Commons bytes; do not
      overwrite unless you intend to replace that compressed file.

This tool is maintainer-local. Do not commit `_local_media/`.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from common import (
    HOSTABLE_STATUSES,
    LOCAL_MEDIA_PREFIXES,
    MEDIA_SUFFIXES,
    NEVER_HOST_IDS,
    ROOT,
    catalog_entries,
    load_entries,
    load_rights,
)

UA = "Mozilla/5.0 (compatible; awesome-trending-gifs-fetch-media/1.0)"
BLOCKED_HOST_NEEDLES = (
    "giphy.com",
    "tenor.com",
    "weibo.com",
    "weibo.cn",
    "sinaimg.cn",
    "x.com",
    "twitter.com",
    "twimg.com",
    "knowyourmeme.com",
)
COMMONS_FILE = re.compile(
    r"https?://commons\.wikimedia\.org/wiki/File:([^?#]+)", re.I
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def blocked_url(url: str) -> str | None:
    host = (urllib.parse.urlsplit(url).hostname or "").lower()
    for needle in BLOCKED_HOST_NEEDLES:
        if needle in host:
            return needle
    return None


def commons_filepath(url: str) -> str | None:
    match = COMMONS_FILE.search(url or "")
    if not match:
        return None
    name = urllib.parse.unquote(match.group(1)).replace(" ", "_")
    return "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(
        name
    )


def direct_media_url(url: str) -> str | None:
    if not url:
        return None
    commons = commons_filepath(url)
    if commons:
        return commons
    path = urllib.parse.urlsplit(url).path.lower()
    if "/wiki/file:" in path:
        return None
    if Path(path).suffix in MEDIA_SUFFIXES:
        return url
    return None


def candidate_url(entry: dict) -> str | None:
    for key in ("license_source", "source_url"):
        found = direct_media_url(entry.get(key) or "")
        if found:
            return found
    return None


def fetch_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as response:
        return response.read()


def suffix_for(url: str, blob: bytes) -> str:
    path_suffix = Path(urllib.parse.urlsplit(url).path).suffix.lower()
    if path_suffix in MEDIA_SUFFIXES:
        return path_suffix
    if blob[:6] in (b"GIF87a", b"GIF89a"):
        return ".gif"
    return ".bin"


def may_write_assets(entry: dict, rights_by_id: dict) -> str | None:
    eid = entry["id"]
    if eid in NEVER_HOST_IDS:
        return "denylist"
    if entry.get("media_storage") != "hosted":
        return "not hosted"
    if entry.get("license_status") not in HOSTABLE_STATUSES:
        return "license_status is not clear"
    if eid not in rights_by_id:
        return "missing public-media-rights.json record"
    if not entry.get("hosted_path"):
        return "missing hosted_path"
    return None


def local_dir() -> Path:
    return ROOT / LOCAL_MEDIA_PREFIXES[0].rstrip("/")


def plan_rows(only_id: str | None, refresh_hosted: bool) -> list[dict]:
    data = load_entries()
    rows = catalog_entries(data)
    if only_id:
        rows = [e for e in rows if e["id"] == only_id]
        if not rows:
            raise SystemExit(f"unknown include id: {only_id}")
    if refresh_hosted:
        rows = [
            e
            for e in rows
            if e.get("media_storage") == "hosted"
            and e.get("license_status") in HOSTABLE_STATUSES
        ]
    return rows


def run(args: argparse.Namespace) -> int:
    rights_doc = load_rights()
    rights = {a["id"]: a for a in rights_doc.get("assets", [])}
    dest_root = Path(args.out) if args.out else local_dir()
    if not dest_root.is_absolute():
        dest_root = ROOT / dest_root
    try:
        dest_root.resolve().relative_to(ROOT.resolve())
    except ValueError:
        print("ERROR: output directory must stay inside the repository", file=sys.stderr)
        return 1
    if dest_root.resolve() == (ROOT / "assets").resolve() or str(
        dest_root.resolve()
    ).startswith(str((ROOT / "assets").resolve()) + "/"):
        print("ERROR: refusing to use assets/ as the local cache", file=sys.stderr)
        return 1

    rows = plan_rows(args.id, args.refresh_hosted)
    errors = 0
    for entry in rows:
        eid = entry["id"]
        url = candidate_url(entry)
        reason_skip = None
        if eid in NEVER_HOST_IDS:
            reason_skip = "denylist; do not download"
        elif not url:
            reason_skip = "no direct media URL (status page / KYM / unknown)"
        else:
            blocked = blocked_url(url)
            if blocked:
                reason_skip = f"blocked host ({blocked})"
        if reason_skip:
            print(f"SKIP {eid}: {reason_skip}")
            continue

        assets_block = may_write_assets(entry, rights)
        local_path = dest_root / eid / f"source{Path(urllib.parse.urlsplit(url).path).suffix or '.gif'}"
        print(f"{'DRY ' if args.dry_run else ''}GET {eid} <- {url}")
        print(f"    local {local_path.relative_to(ROOT)}")
        if assets_block:
            print(f"    assets/ blocked: {assets_block}")
        if args.dry_run:
            continue
        try:
            blob = fetch_bytes(url)
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            print(f"ERROR {eid}: fetch failed: {exc}", file=sys.stderr)
            errors += 1
            continue
        local_path = dest_root / eid / f"source{suffix_for(url, blob)}"
        local_path.parent.mkdir(parents=True, exist_ok=True)
        local_path.write_bytes(blob)
        digest = sha256_bytes(blob)
        print(f"    wrote {local_path.relative_to(ROOT)} sha256={digest}")

        if args.overwrite_hosted:
            if assets_block:
                print(f"ERROR {eid}: --overwrite-hosted refused ({assets_block})", file=sys.stderr)
                errors += 1
                continue
            hosted = ROOT / entry["hosted_path"]
            hosted.write_bytes(blob)
            rights[eid]["sha256"] = digest
            print(f"    overwrote {entry['hosted_path']} (updated hash in public-media-rights.json)")

    if args.overwrite_hosted and not args.dry_run:
        (ROOT / "data" / "public-media-rights.json").write_text(
            json.dumps(rights_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

    return 1 if errors else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print planned downloads; write nothing",
    )
    parser.add_argument("--id", help="Limit to one catalog id")
    parser.add_argument(
        "--out",
        default=str(local_dir().relative_to(ROOT)),
        help="Gitignored output directory inside the repo (default: _local_media)",
    )
    parser.add_argument(
        "--refresh-hosted",
        action="store_true",
        help="Only already-hosted clear-license rows (local cache, not assets/)",
    )
    parser.add_argument(
        "--overwrite-hosted",
        action="store_true",
        help="Also replace assets/ for hosted+clear rows and rewrite rights hashes",
    )
    args = parser.parse_args(argv)
    if args.overwrite_hosted and not args.refresh_hosted:
        print("ERROR: --overwrite-hosted requires --refresh-hosted", file=sys.stderr)
        return 1
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
