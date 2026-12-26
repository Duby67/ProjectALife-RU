import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from tools import localize


class TestArchive(unittest.TestCase):
    def test_only_selected_files_and_stable_bytes(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(localize, "ROOT", Path(tmp)):
            root = Path(tmp)
            for path in ["runtime/mod.info", "runtime/VisitorDialogue.lua", "docs/MULTIPLAYER.txt"]:
                dest = root / path
                dest.parent.mkdir(exist_ok=True)
                dest.write_bytes(b"fixture")
            (root / "runtime/other.lua").write_bytes(b"unwanted")
            values = dict.fromkeys(localize.NAMES, {"k": "test"})
            values["other.json"] = {}
            localize.package(values)
            archive = next((root / "dist").glob("*.zip"))
            first = archive.read_bytes()
            localize.package(values)
            self.assertEqual(first, archive.read_bytes())
            with ZipFile(archive) as z:
                self.assertEqual(len(z.namelist()), 8)
                self.assertIn("ProjectALifeRU/common/", z.namelist())
                self.assertIn("ProjectALifeRU/42/mod.info", z.namelist())
                self.assertFalse(any("other" in name for name in z.namelist()))
