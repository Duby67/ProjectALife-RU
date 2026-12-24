import unittest

from tools.release import release_tag


class ReleaseTests(unittest.TestCase):
    def test_initial_release_and_independent_mod_tags(self):
        self.assertEqual(release_tag("0.1.0", ["mod/v2.0.0"]), "v0.1.0")

    def test_numeric_order(self):
        self.assertEqual(release_tag("0.10.0", ["v0.9.9"]), "v0.10.0")

    def test_duplicate_rollback_and_invalid_versions(self):
        for value in ("0.1.0", "0.2.0", "01.0.0", "1.0", "1.0.0-rc"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                release_tag(value, ["v0.2.0", "v0.0.1"])

    def test_retry_on_the_same_commit(self):
        self.assertEqual(release_tag("1.0.0", ["v1.0.0"], "v1.0.0"), "v1.0.0")
