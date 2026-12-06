#!/usr/bin/env python3
from __future__ import annotations

import json
import unittest
from pathlib import Path

import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from common import NEVER_HOST_IDS, catalog_entries, load_entries, load_rights  # noqa: E402


class CatalogTests(unittest.TestCase):
    def test_ten_included_rows(self) -> None:
        self.assertEqual(len(catalog_entries()), 10)

    def test_denylist_is_source_link_only(self) -> None:
        by_id = {e["id"]: e for e in catalog_entries()}
        for eid in NEVER_HOST_IDS:
            self.assertIn(eid, by_id)
            self.assertEqual(by_id[eid]["media_storage"], "source_link_only")
            self.assertFalse(by_id[eid].get("hosted_path"))

    def test_jensen_family_lead_is_higher_heat_post(self) -> None:
        data = load_entries()
        family = next(f for f in data["work_families"] if f["id"] == "jensen-huang-hearing-smirk")
        self.assertEqual(family["lead_id"], "x-airdropalchemis-jensen-hearing-gif")
        self.assertEqual(family["member_ids"][0], "x-airdropalchemis-jensen-hearing-gif")
        heat = [e for e in catalog_entries() if e["section"] == "current-heat"]
        ids = [e["id"] for e in sorted(heat, key=lambda e: int(e["sort"]))]
        a = ids.index("x-airdropalchemis-jensen-hearing-gif")
        b = ids.index("seed-jensen-huang-smirk-hearing")
        self.assertLess(a, b)

    def test_commons_templates_are_not_in_current_heat(self) -> None:
        for entry in catalog_entries():
            if entry["id"].startswith("commons-"):
                self.assertEqual(entry["section"], "redistributable-examples")

    def test_hosted_allowlist_matches_rows(self) -> None:
        hosted = {e["hosted_path"] for e in catalog_entries() if e["media_storage"] == "hosted"}
        rights = {a["path"] for a in load_rights()["assets"]}
        self.assertEqual(hosted, rights)
        self.assertEqual(len(hosted), 4)

    def test_no_showcases_mix_in(self) -> None:
        blob = json.dumps(load_entries())
        self.assertNotIn("gpt-image-gifs", blob)
        self.assertNotIn("ailingqu", blob.lower())


if __name__ == "__main__":
    unittest.main()
