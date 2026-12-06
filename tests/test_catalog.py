#!/usr/bin/env python3
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from common import NEVER_HOST_IDS, catalog_entries, load_entries, load_rights  # noqa: E402


class CatalogTests(unittest.TestCase):
    def test_included_row_count(self) -> None:
        self.assertEqual(len(catalog_entries()), 82)

    def test_oluwayeml_11s_video_is_excluded(self) -> None:
        ids = {e["id"] for e in catalog_entries()}
        self.assertNotIn("x-oluwayeml-upright-alley-rats-sticker", ids)
        self.assertIn("x-judith-orange-flipflop-cat", ids)
        excluded = json.loads((ROOT / "data" / "excluded.json").read_text(encoding="utf-8"))
        item = next(i for i in excluded["items"] if i["id"] == "x-oluwayeml-upright-alley-rats-sticker")
        self.assertEqual(item["source_url"], "https://x.com/oluwayeml/status/2120394283538899167")
        self.assertEqual(item["reason"], "11-second video, not a GIF")
        self.assertEqual(item["duration_ms"], 11033)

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
        self.assertEqual(len(hosted), 5)
        self.assertIn("assets/gifs/67-meme-performance.gif", hosted)

    def test_no_showcases_mix_in(self) -> None:
        blob = json.dumps(load_entries())
        self.assertNotIn("gpt-image-gifs", blob)
        self.assertNotIn("ailingqu", blob.lower())

    def test_table_pipes_are_escaped(self) -> None:
        from render_readme import outputs

        found = False
        for name, text in outputs().items():
            if not name.endswith(".md"):
                continue
            for line in text.splitlines():
                if "cc-by-sa-4.0" in line and line.startswith("|"):
                    found = True
                    self.assertIn(r"{{self\|cc-by-sa-4.0}}", line, name)
                    unescaped = len(re.findall(r"(?<!\\)\|", line))
                    self.assertEqual(unescaped, 5, name)
        self.assertTrue(found)

    def test_catalog_links_are_relative_to_docs(self) -> None:
        from render_readme import outputs

        catalog = outputs()["docs/catalog.md"]
        self.assertIn("../assets/gifs/right-click-and-save-as-guy.gif", catalog)
        self.assertNotIn('src="assets/gifs/', catalog)
        self.assertIn("../README.md", catalog)
        self.assertIn("../LICENSE", catalog)
        self.assertIn("../MEDIA_RIGHTS.md", catalog)
        self.assertIn("[简体中文](catalog.zh-CN.md)", catalog)
        self.assertNotIn("](README.md)", catalog)

    def test_hero_is_wired_in_all_readmes(self) -> None:
        from render_readme import outputs

        hero = "docs/images/hero-trending-gifs.webp"
        for name, text in outputs().items():
            if name.startswith("README") and name.endswith(".md"):
                self.assertIn(hero, text, name)
                self.assertIn('<img src="docs/images/hero-trending-gifs.webp"', text)
        self.assertNotIn(hero, outputs()["docs/catalog.md"])

    def test_cat_squad_heat_is_verified_not_lane_rumour(self) -> None:
        by_id = {e["id"]: e for e in catalog_entries()}
        heat = by_id["web-cat-squad-wizard-friends-gif"]["heat"]
        self.assertEqual(heat["views"], 467234)
        self.assertNotIn("5840000", str(heat.get("views")))
        self.assertIn("creativematt/2124795292654407845", heat["source"])

    def test_media_origin_preferred_for_nailong_and_orange_cats(self) -> None:
        by_id = {e["id"]: e for e in catalog_entries()}
        nailong = by_id["x-stxvxn-nailong-headpat"]
        self.assertEqual(
            nailong["source_url"],
            "https://x.com/stxvxn_8381/status/2126807138202698073",
        )
        self.assertEqual(
            nailong.get("media_origin_url"),
            "https://x.com/susuxiuxi/status/2126541847132880917",
        )
        self.assertEqual(nailong["heat"]["views"], 4561058)
        cats = by_id["web-two-orange-cats-whatsapp-gif"]
        self.assertEqual(
            cats["source_url"],
            "https://x.com/poorpela/status/2124676619461931160",
        )
        self.assertEqual(cats["heat"]["views"], 8529055)

    def test_copyright_notice_in_all_readmes(self) -> None:
        from render_readme import outputs

        needles = {
            "README.md": "Copyright and collection notice",
            "README.zh-CN.md": "版权与收录声明",
            "README.zh-TW.md": "著作權與收錄聲明",
            "README.ja.md": "著作権と収録についての告知",
            "README.ko.md": "저작권 및 수록 고지",
        }
        for name, heading in needles.items():
            text = outputs()[name]
            self.assertIn(heading, text, name)
            self.assertIn("source_link_only", text)
        en = outputs()["README.md"]
        self.assertIn("third-party GIFs and clips remains with the original authors", en)
        self.assertIn("A disclaimer is not a license", en)
        zh = outputs()["README.zh-CN.md"]
        self.assertIn("第三方 GIF / 剪辑的**版权**仍属于原作者", zh)
        self.assertIn("免责声明不是许可", zh)

    def test_asanagi_stays_source_link_only_and_hosted_count(self) -> None:
        by_id = {e["id"]: e for e in catalog_entries()}
        asanagi = by_id["commons-asanagi-sonnano-kankei-ne"]
        self.assertEqual(asanagi["media_storage"], "source_link_only")
        self.assertFalse(asanagi.get("hosted_path"))
        hosted = [e for e in catalog_entries() if e["media_storage"] == "hosted"]
        self.assertEqual(len(hosted), 5)


if __name__ == "__main__":
    unittest.main()
