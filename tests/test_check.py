import tempfile
import unittest
from pathlib import Path

from tools.check import check_tracked_paths, check_translations


class TranslationChecks(unittest.TestCase):
    def check_json(self, content):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "translations" / "ui" / "example.json"
            path.parent.mkdir(parents=True)
            path.write_text(content, encoding="utf-8")
            return check_translations(root)

    def test_valid_json(self):
        self.assertEqual(self.check_json('{"key": "Привет, %1!"}'), [])

    def test_malformed_json(self):
        self.assertTrue(self.check_json('{"key": }'))

    def test_duplicate_nested_key(self):
        errors = self.check_json('{"group": {"key": "a", "key": "b"}}')
        self.assertIn("duplicate JSON key", errors[0])

    def test_nonstandard_constant(self):
        self.assertTrue(self.check_json('{"key": NaN}'))

    def test_local_directories(self):
        errors = check_tracked_paths(
            ["upstream/mod.lua", "dist/mod.zip", "work/strings.json", "docs/DEVELOPMENT.md"]
        )
        self.assertEqual(len(errors), 3)


if __name__ == "__main__":
    unittest.main()
