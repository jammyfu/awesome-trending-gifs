#!/usr/bin/env python3
"""Single offline verification entry point. Uses sys.executable, no PATH lookups."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

from common import (
    FORBIDDEN_BINARY_NEEDLES,
    HOMEPAGE_WEIGHTS,
    HOSTABLE_STATUSES,
    LICENSE_STATUSES,
    SKIP_MEDIA_PREFIXES,
    MEDIA_SUFFIXES,
    NEVER_HOST_IDS,
    REQUIRED_ENTRY_FIELDS,
    ROOT,
    SECTIONS,
    STORAGE_VALUES,
    catalog_entries,
    load_entries,
    load_rights,
)

REQUIRED = [
    "AGENTS.md",
    "README.md",
    "README.zh-CN.md",
    "README.zh-TW.md",
    "README.ja.md",
    "README.ko.md",
    "LICENSE",
    "MEDIA_RIGHTS.md",
    "CONTRIBUTING.md",
    "WARNING.md",
    "WARNING.zh-CN.md",
    "GEO.md",
    "llms.txt",
    "PROJECT_BRIEF.md",
    "MASTER_PLAN.md",
    "CURRENT_PLAN.md",
    "TODO_BACKLOG.md",
    "docs/project-governance/WORKLOG.md",
    "docs/project-governance/DECISIONS.md",
    "docs/project-governance/ACCEPTANCE.md",
    "docs/project-governance/CHANGELOG.md",
    "docs/AUTOMATION_COMMANDS.md",
    "docs/LONG_RUNNING_AUTONOMY.md",
    "docs/readme-localization.json",
    "playbooks/timed-collection-prompt.md",
    "data/entries.json",
    "data/excluded.json",
    "data/public-media-rights.json",
    "data/locales/en.json",
    "data/locales/zh.json",
    "data/locales/zh-TW.json",
    "data/locales/ja.json",
    "data/locales/ko.json",
    "data/image-prompts.json",
    "docs/image-prompts.md",
    "docs/images/hero-trending-gifs.webp",
    "tools/check_readme.py",
    "tools/render_readme.py",
    "tools/check_links.py",
    "tools/fetch_media.py",
    "tools/LICENSE",
    ".github/workflows/ci.yml",
]

EXPECTED_INCLUDE_COUNT = 86


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def fail(message: str) -> int:
    print(message)
    return 1


def validate_catalog() -> list[str]:
    errors: list[str] = []
    data = load_entries()
    rights = load_rights()
    entries = catalog_entries(data)
    if len(entries) != EXPECTED_INCLUDE_COUNT:
        errors.append(f"expected {EXPECTED_INCLUDE_COUNT} include=true rows, found {len(entries)}")
    ids = [e.get("id") for e in entries]
    if len(ids) != len(set(ids)):
        errors.append("duplicate catalog ids")
    rights_by_path = {a["path"]: a for a in rights.get("assets", [])}

    family = data.get("work_families") or []
    jensen = next((f for f in family if f.get("id") == "jensen-huang-hearing-smirk"), None)
    if not jensen:
        errors.append("missing work family jensen-huang-hearing-smirk")
    else:
        members = jensen.get("member_ids") or []
        if members[:1] != ["x-airdropalchemis-jensen-hearing-gif"]:
            errors.append("Jensen Huang family must list AirdropAlchemis row first")
        if "seed-jensen-huang-smirk-hearing" not in members:
            errors.append("Jensen Huang family missing seed row")

    locale_ids = {}
    for lang in ("en", "zh", "zh-TW", "ja", "ko"):
        loc = json.loads((ROOT / "data" / "locales" / f"{lang}.json").read_text(encoding="utf-8"))
        locale_ids[lang] = set((loc.get("entries") or {}).keys())
        if "ui" not in loc:
            errors.append(f"{lang} locale missing ui")

    hosted_paths: set[str] = set()
    for entry in entries:
        missing = [f for f in REQUIRED_ENTRY_FIELDS if f not in entry]
        if missing:
            errors.append(f"{entry.get('id')}: missing fields {missing}")
            continue
        eid = entry["id"]
        for lang, present in locale_ids.items():
            if eid not in present:
                errors.append(f"{eid}: missing locale {lang}")
        if entry["section"] not in SECTIONS:
            errors.append(f"{eid}: bad section {entry['section']}")
        if entry["media_storage"] not in STORAGE_VALUES:
            errors.append(f"{eid}: bad media_storage")
        if entry["license_status"] not in LICENSE_STATUSES:
            errors.append(f"{eid}: bad license_status")
        if entry["homepage_weight"] not in HOMEPAGE_WEIGHTS:
            errors.append(f"{eid}: bad homepage_weight")
        if not entry.get("source_url", "").startswith("http"):
            errors.append(f"{eid}: source_url must be http(s)")
        if eid in NEVER_HOST_IDS and entry["media_storage"] != "source_link_only":
            errors.append(f"{eid}: denylist row must stay source_link_only")
        if entry["media_storage"] == "hosted":
            if entry["license_status"] not in HOSTABLE_STATUSES:
                errors.append(f"{eid}: hosted requires license_status=clear")
            path = entry.get("hosted_path")
            if not path:
                errors.append(f"{eid}: hosted row missing hosted_path")
            else:
                hosted_paths.add(path)
                abs_path = ROOT / path
                if not abs_path.is_file():
                    errors.append(f"{eid}: missing hosted file {path}")
                rec = rights_by_path.get(path)
                if rec is None:
                    errors.append(f"{eid}: hosted file not in public-media-rights.json")
                elif abs_path.is_file() and rec.get("sha256") != sha256_file(abs_path):
                    errors.append(f"{eid}: sha256 mismatch for {path}")
        elif entry.get("hosted_path"):
            errors.append(f"{eid}: source_link_only row must not set hosted_path")

    for rec in rights.get("assets", []):
        path = rec.get("path")
        if not path:
            errors.append("rights record missing path")
            continue
        abs_path = ROOT / path
        if not abs_path.is_file():
            errors.append(f"rights path missing: {path}")
            continue
        if rec.get("sha256") != sha256_file(abs_path):
            errors.append(f"rights sha256 mismatch: {path}")
        for field in ("license", "source_url", "license_url", "credit"):
            if not rec.get(field):
                errors.append(f"{path}: rights missing {field}")
        if path not in hosted_paths:
            errors.append(f"rights path not referenced by a hosted catalog row: {path}")

    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        if ".git" in path.parts:
            continue
        rel = path.relative_to(ROOT).as_posix().lower()
        if path.suffix.lower() in MEDIA_SUFFIXES:
            catalog_rel = path.relative_to(ROOT).as_posix()
            if catalog_rel.startswith(SKIP_MEDIA_PREFIXES):
                continue
            if catalog_rel not in rights_by_path:
                errors.append(f"unlisted media file: {catalog_rel}")
            for needle in FORBIDDEN_BINARY_NEEDLES:
                if needle in rel:
                    errors.append(f"forbidden media path: {catalog_rel}")
    return errors


def main() -> int:
    missing = [p for p in REQUIRED if not (ROOT / p).exists()]
    if missing:
        return fail("Missing required files: " + ", ".join(missing))
    print("Scaffold files present.")
    catalog_errors = validate_catalog()
    if catalog_errors:
        for item in catalog_errors:
            print("ERROR:", item)
        return 1
    print("Catalog and media-rights checks passed.")
    steps = [
        [sys.executable, str(ROOT / "tools" / "check_readme.py"), str(ROOT)],
        [sys.executable, str(ROOT / "tools" / "render_readme.py"), "--check"],
        [sys.executable, str(ROOT / "tools" / "next_plan.py"), "--check"],
        [sys.executable, "-m", "unittest", "discover", "-s", str(ROOT / "tests"), "-v"],
    ]
    for cmd in steps:
        if subprocess.run(cmd, cwd=ROOT).returncode != 0:
            print("FAILED:", " ".join(str(c) for c in cmd[1:]))
            return 1
    print("All verification passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
