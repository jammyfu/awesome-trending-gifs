import hashlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from match_local_pack import match


class MatchPackTest(unittest.TestCase):
    def build(self, path, url, data):
        buf = io.BytesIO()
        with ZipFile(buf, "w") as z:
            z.writestr("index.html", f'<tr><td><img src="{path}"></td><td><a href="{url}">source</a></td></tr>')
            z.writestr(path, data)
        return ZipFile(buf)

    def test_exact_source_and_hosted_bytes(self):
        url = "https://example.com/gif"
        local = dict(id="example", title="example", source_url=url, media_storage="source_link_only")
        missing = dict(id="other", title="other", source_url=url, media_storage="source_link_only")
        data = b"GIF89a-test"
        with tempfile.TemporaryDirectory() as tmp, self.build("media/example.gif", url, data) as pack:
            root = Path(tmp)
            self.assertEqual([r["result"] for r in match(pack, [local, missing], [], root)],
                             ["matched_local_only", "not_in_pack"])
            (root / "public.gif").write_bytes(data)
            hosted = dict(local, hosted_path="public.gif", license_status="clear", media_storage="hosted")
            rights = [{"id": "example", "path": "public.gif", "sha256": hashlib.sha256(data).hexdigest()}]
            self.assertEqual(match(pack, [hosted], rights, root)[0]["result"], "hosted_exact")
            self.assertEqual(list(root.iterdir()), [root / "public.gif"])
        with self.build("media/example.gif", "https://example.com/different", data) as pack:
            with self.assertRaisesRegex(ValueError, "source URL mismatch"):
                match(pack, [local], [], Path("."))
        with self.build("media/../example.gif", url, data) as pack:
            with self.assertRaisesRegex(ValueError, "unexpected media member"):
                match(pack, [local], [], Path("."))
