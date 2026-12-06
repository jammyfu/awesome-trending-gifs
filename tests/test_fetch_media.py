#!/usr/bin/env python3
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from common import NEVER_HOST_IDS, catalog_entries, load_rights  # noqa: E402
from fetch_media import blocked_url, candidate_url, may_write_assets, run  # noqa: E402
import argparse  # noqa: E402


class FetchMediaTests(unittest.TestCase):
    def test_blocked_hosts(self) -> None:
        self.assertEqual(blocked_url("https://giphy.com/gifs/x"), "giphy.com")
        self.assertEqual(blocked_url("https://tenor.com/view/x"), "tenor.com")
        self.assertEqual(blocked_url("https://weibo.com/x"), "weibo.com")
        self.assertEqual(blocked_url("https://x.com/a/status/1"), "x.com")
        self.assertIsNone(blocked_url("https://commons.wikimedia.org/wiki/File:Open_access_meme.gif"))

    def test_asanagi_and_unknown_never_write_assets(self) -> None:
        rights = {a["id"]: a for a in load_rights()["assets"]}
        by_id = {e["id"]: e for e in catalog_entries()}
        asanagi = by_id["commons-asanagi-sonnano-kankei-ne"]
        self.assertEqual(may_write_assets(asanagi, rights), "denylist")
        self.assertIn("commons-asanagi-sonnano-kankei-ne", NEVER_HOST_IDS)
        judith = by_id["x-judith-orange-flipflop-cat"]
        self.assertEqual(may_write_assets(judith, rights), "denylist")
        unknown = by_id["kym-regular-dude-ttg-gif"]
        self.assertIsNotNone(may_write_assets(unknown, rights))
        hosted = by_id["commons-open-access-meme"]
        self.assertIsNone(may_write_assets(hosted, rights))

    def test_dry_run_writes_nothing(self) -> None:
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            out = Path(tmp) / "cache"
            args = argparse.Namespace(
                dry_run=True,
                id="commons-open-access-meme",
                out=str(out.relative_to(ROOT)),
                refresh_hosted=True,
                overwrite_hosted=False,
            )
            self.assertEqual(run(args), 0)
            self.assertFalse(out.exists())

    def test_candidate_url_for_commons_hosted(self) -> None:
        by_id = {e["id"]: e for e in catalog_entries()}
        url = candidate_url(by_id["commons-open-access-meme"])
        self.assertIn("Special:FilePath", url or "")
        self.assertIn("Open_access_meme.gif", url or "")
        self.assertIsNone(candidate_url(by_id["x-judith-orange-flipflop-cat"]))


if __name__ == "__main__":
    unittest.main()
