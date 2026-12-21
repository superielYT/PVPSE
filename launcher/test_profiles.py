import tempfile
import unittest
from pathlib import Path
from profiles import apply_profile, newer_release

class ProfileTests(unittest.TestCase):
    def test_isolated_options(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);apply_profile(root,"Competitive")
            self.assertFalse((root/"game/options.txt").exists())
            p=root/"game/options.txt";p.write_text("version:123\nrenderDistance:16\nkey_custom:key.test\n")
            apply_profile(root,"Competitive")
            self.assertIn("renderDistance:6",p.read_text())
            self.assertIn("key_custom:key.test",p.read_text())
            self.assertIn("renderDistance:16",(root/"game/options.pvpse-backup.txt").read_text())
            before=p.read_text();apply_profile(root,"Custom");self.assertEqual(p.read_text(),before)
    def test_release_filter(self):
        rows=[{"tag_name":"v99.0.0"},{"tag_name":"launcher-v3.0.0","prerelease":True},{"tag_name":"launcher-v2.1.0"},{"tag_name":"launcher-v8.0.0","draft":True}]
        self.assertEqual(newer_release(rows,"2.0.0"),"launcher-v2.1.0")
        self.assertIsNone(newer_release(rows,"2.1.0"))
