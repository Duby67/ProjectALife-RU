import tempfile
import unittest
from pathlib import Path

from tools.localize import NAMES, ROOT, candidates, dialogue, flat


class ImportTests(unittest.TestCase):
    def test_strict_strings(self):
        for raw in (b'{"x":1}', b'{"x":"a","x":"b"}', b'{"x":{}}', b'{"x":" "}'):
            with self.assertRaises(ValueError):
                flat(raw)

    def test_dialogue_only(self):
        text = "question Q\n  q.pat hello\n  t.1 Hi\n  q.cost 3\nend"
        self.assertEqual(list(dialogue("file", text)), [("file|question Q|t.1", "Hi")])

    def test_candidates(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "UI.json").write_bytes(b'{"x":"ok %1","y":"bad","unknown":"other"}')
            (folder / "other.json").write_bytes(b"invalid")
            (folder / "mod.lua").write_bytes(b"invalid")
            source = {"UI.json": {"x": "yes %1", "y": "{hp}"}}
            self.assertEqual(candidates(folder, source), {"UI.json": {"x": "ok %1"}})

    def test_ui_files(self):
        for path in (ROOT / "translations/ui").rglob("*"):
            if path.name != ".gitkeep":
                self.assertIn(path.relative_to(ROOT / "translations/ui").as_posix(), NAMES)
                self.assertTrue(flat(path.read_bytes()))
