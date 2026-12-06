#!/usr/bin/env python3
"""Shared catalog loaders. Standard library only."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REQUIRED_ENTRY_FIELDS = (
    "id",
    "title",
    "source_url",
    "author",
    "media_type",
    "categories",
    "license",
    "license_status",
    "license_source",
    "media_storage",
    "heat",
    "identified_as",
    "verified_at",
    "section",
    "homepage_weight",
    "include",
)

HOSTABLE_STATUSES = {"clear"}
STORAGE_VALUES = {"source_link_only", "hosted"}
LICENSE_STATUSES = {"clear", "unknown", "restrictive"}
SECTIONS = ("current-heat", "redistributable-examples")
HOMEPAGE_WEIGHTS = {"featured", "normal", "deemphasized"}

NEVER_HOST_IDS = frozenset(
    {
        "seed-jensen-huang-smirk-hearing",
        "seed-orange-judgmental-cat",
        "seed-tabby-paw-at-camera",
        "x-judith-orange-flipflop-cat",
        "x-airdropalchemis-jensen-hearing-gif",
        "commons-asanagi-sonnano-kankei-ne",
    }
)

FORBIDDEN_BINARY_NEEDLES = (
    "passenger0522",
    "judiththehr",
    "airdropalchemis",
    "jensen",
    "huang",
    "flipflop",
    "flip-flop",
    "flip_flop",
    "2129551075770548240",
    "2125994363826389125",
    "2128660279655649577",
    "16_2129551017658437632",
    "16_2129551017612394496",
    "16_2129551017620746241",
    "that_has_nothing_to_do_with_it",
    "sonnano-kankei",
)

MEDIA_SUFFIXES = {".gif", ".mp4", ".webm", ".mov", ".webp", ".png", ".jpg", ".jpeg"}
IDENTITY_MEDIA_PREFIXES = ("docs/images/",)
LOCAL_MEDIA_PREFIXES = ("_local_media/",)
SKIP_MEDIA_PREFIXES = IDENTITY_MEDIA_PREFIXES + LOCAL_MEDIA_PREFIXES


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def load_entries() -> dict:
    return load_json(ROOT / "data" / "entries.json")


def load_rights() -> dict:
    return load_json(ROOT / "data" / "public-media-rights.json")


def load_locale(lang: str) -> dict:
    return load_json(ROOT / "data" / "locales" / f"{lang}.json")


def load_prompts() -> dict:
    return load_json(ROOT / "data" / "image-prompts.json")


def catalog_entries(data: dict | None = None) -> list[dict]:
    data = data or load_entries()
    return [e for e in data["entries"] if e.get("include") is True]
