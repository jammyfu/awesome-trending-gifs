#!/usr/bin/env python3
"""Match a maintainer ZIP to catalog entries without extracting or publishing media."""
from __future__ import annotations

import argparse
import csv
from collections import Counter
import hashlib
import re
from html.parser import HTMLParser
from pathlib import Path
from zipfile import BadZipFile, ZipFile

from common import ROOT, catalog_entries, load_rights

MEDIA = re.compile(r"media/([a-z0-9][a-z0-9-]*)\.(gif|mp4)")
FIELDS = ("id", "title", "source_url", "zip_member", "public_path", "result")


class PackIndex(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows = []
        self.current = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "tr":
            self.current = ([], [])
        if self.current is not None and tag in ("img", "video", "source") and "src" in attrs:
            self.current[0].append(attrs["src"])
        if self.current is not None and tag == "a" and "href" in attrs:
            self.current[1].append(attrs["href"])

    def handle_endtag(self, tag):
        if tag == "tr" and self.current is not None:
            if self.current[0]:
                self.rows.append(self.current)
            self.current = None


def match(pack, entries, rights, root):
    by_id = {e["id"]: e for e in entries}
    index = PackIndex()
    if pack.getinfo("index.html").file_size > 2_000_000:
        raise ValueError("index.html exceeds size limit")
    index.feed(pack.read("index.html").decode("utf-8"))
    indexed = {}
    for files, urls in index.rows:
        if len(files) != 1 or files[0] in indexed:
            raise ValueError("ambiguous media reference in index")
        indexed[files[0]] = urls
    if len(pack.namelist()) != len(set(pack.namelist())):
        raise ValueError("duplicate ZIP member")
    found = {}
    for item in pack.infolist():
        if not item.filename.startswith("media/") or item.is_dir():
            continue
        parsed = MEDIA.fullmatch(item.filename)
        if not parsed:
            raise ValueError(f"unexpected media member: {item.filename!r}")
        key, suffix = parsed.groups()
        if key in found or key not in by_id:
            raise ValueError(f"duplicate or unknown catalog ID: {key}")
        if by_id[key]["source_url"] not in indexed.get(item.filename, []):
            raise ValueError(f"source URL mismatch: {key}")
        with pack.open(item) as media:
            head = media.read(12)
        if (suffix == "gif" and head[:6] not in (b"GIF87a", b"GIF89a")) or (
            suffix == "mp4" and head[4:8] != b"ftyp"
        ):
            raise ValueError(f"file signature mismatch: {key}")
        found[key] = item
    if set(indexed) != {item.filename for item in found.values()}:
        raise ValueError("index and ZIP media lists differ")
    rights_by_id = {r["id"]: r for r in rights}
    rows = []
    for e in entries:
        key = e["id"]
        item = found.get(key)
        public_path = e.get("hosted_path") or ""
        result = "not_in_pack" if item is None else "matched_local_only"
        if public_path:
            rec = rights_by_id.get(key)
            if e["media_storage"] != "hosted" or e["license_status"] != "clear" or not rec or rec["path"] != public_path:
                raise ValueError(f"unverified hosted path: {key}")
            if hashlib.sha256((root / public_path).read_bytes()).hexdigest() != rec["sha256"]:
                raise ValueError(f"public file hash mismatch: {key}")
            if item:
                h = hashlib.sha256()
                with pack.open(item) as media:
                    for chunk in iter(lambda: media.read(64 * 1024), b""):
                        h.update(chunk)
                digest = h.hexdigest()
                result = "hosted_exact" if digest == rec["sha256"] else "hosted_different_bytes"
        rows.append(dict(id=key, title=e["title"], source_url=e["source_url"],
                         zip_member=item.filename if item else "", public_path=public_path, result=result))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", type=Path)
    parser.add_argument("--csv", type=Path, required=True,
                        help="new local report file outside the repository")
    args = parser.parse_args()
    if args.csv.resolve().is_relative_to(ROOT.resolve()):
        parser.error("write the local report outside the repository")
    try:
        with ZipFile(args.zip) as pack:
            rows = match(pack, catalog_entries(), load_rights()["assets"], ROOT)
        with args.csv.open("x", encoding="utf-8-sig", newline="") as out:
            writer = csv.DictWriter(out, fieldnames=FIELDS)
            writer.writeheader()
            for row in rows:
                writer.writerow({k: "'" + v if v.startswith(("=", "+", "-", "@", "\t", "\r", "\n")) else v
                                 for k, v in row.items()})
    except (OSError, ValueError, KeyError, RuntimeError, BadZipFile) as error:
        parser.exit(1, f"{error}\n")
    print(dict(Counter(row["result"] for row in rows)))


if __name__ == "__main__":
    main()
