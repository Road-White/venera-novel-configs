import json
from pathlib import Path
import shutil
import tempfile
import unittest

from classics_check import check, load

ROOT = Path(__file__).resolve().parents[1]


class ClassicsTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "classics"
        shutil.copytree(ROOT / "classics", self.root)
        self.catalog = load(ROOT / "index.json")

    def test_reviewed(self):
        check(self.root, self.catalog)
        pg = next(s for s in self.catalog["sources"] if s["key"] == "project_gutenberg")
        self.assertEqual(pg["status"], "disabled")

    def test_reject_unreviewed(self):
        for name, group, i, key, value in [
            ("books", "books", 0, "chaptersUrl", "../pg25332.json"),
            ("books", "books", 1, "title", "a"*301),
            ("books", "books", 1, "extra", "x"),
            ("pg11", "chapters", 0, "textUrl", "https://raw.githubusercontent.com/GITenberg/Alice-s-Adventures-in-Wonderland_11/main/11-0.txt"),
            ("pg25332", "chapters", 0, "title", "Chapter 1"),
            ("pg25297", "chapters", 0, "textUrl", "https://raw.githubusercontent.com/GITenberg/----_25297/master/25297-0.txt"),
            ("review", None, "pg25297", "sha256", "0"*64),
            ("review", None, "pg11", "license", ""),
            ("review", None, "pg25332", "rights", "worldwide"),
            ("review", None, "pg11", "bytes", 1048577),
        ]:
            with self.subTest(key=key):
                path = self.root / (name+".json")
                original = path.read_bytes()
                data = load(path)
                (data[group] if group else data)[i][key] = value
                path.write_text(json.dumps(data))
                with self.assertRaises(ValueError):
                    check(self.root, self.catalog)
                path.write_bytes(original)
