import tempfile
import unittest
from pathlib import Path
from profiles import PROFILES, apply_profile, restore_profile, newer_release

class ProfileTests(unittest.TestCase):
    def test_all_presets_disable_vsync_and_restore_original(self):
        for name in PROFILES:
            with self.subTest(profile=name), tempfile.TemporaryDirectory() as d:
                root=Path(d);game=root/"game";game.mkdir()
                p=game/"options.txt";p.write_text("version:123\nenableVsync:true\n")
                apply_profile(root,name)
                self.assertIn("enableVsync:false",p.read_text())
                self.assertTrue(restore_profile(root))
                self.assertIn("enableVsync:true",p.read_text())
                apply_profile(root,"Custom")
                self.assertIn("enableVsync:true",p.read_text())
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
    def test_turbo_and_restore(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);game=root/"game";game.mkdir()
            p=game/"options.txt";p.write_text("version:123\nrenderDistance:16\nao:true\ncutoutLeaves:false\nkey_custom:key.test\n")
            apply_profile(root,"Turbo")
            self.assertIn("renderDistance:4",p.read_text())
            self.assertIn("ao:false",p.read_text())
            p.write_text(p.read_text().replace("renderDistance:4","renderDistance:7"))
            self.assertTrue(restore_profile(root))
            self.assertIn("renderDistance:7",p.read_text())
            self.assertIn("ao:true",p.read_text())
            self.assertIn("cutoutLeaves:false",p.read_text())
            self.assertIn("key_custom:key.test",p.read_text())
    def test_visual_profile_preserves_original_and_switches_quality(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);game=root/"game";game.mkdir()
            p=game/"options.txt";p.write_text('version:123\nao:false\nentityShadows:false\nparticles:2\nrenderClouds:"off"\nimprovedTransparency:false\ncutoutLeaves:true\nenableVsync:true\n')
            apply_profile(root,"Visual")
            for desired in ["ao:true","entityShadows:true","particles:0",'renderClouds:"fancy"',"improvedTransparency:true","cutoutLeaves:false","enableVsync:false"]:self.assertIn(desired,p.read_text())
            apply_profile(root,"Balanced");self.assertIn("particles:1",p.read_text());self.assertIn("ao:true",p.read_text())
            apply_profile(root,"Turbo");self.assertIn("ao:false",p.read_text());self.assertIn("particles:2",p.read_text())
            self.assertTrue(restore_profile(root));self.assertIn("enableVsync:true",p.read_text());self.assertIn('renderClouds:"off"',p.read_text())
    def test_release_filter(self):
        rows=[{"tag_name":"v99.0.0"},{"tag_name":"launcher-v3.0.0","prerelease":True},{"tag_name":"launcher-v2.1.0"},{"tag_name":"launcher-v8.0.0","draft":True}]
        self.assertEqual(newer_release(rows,"2.0.0"),"launcher-v2.1.0")
        self.assertIsNone(newer_release(rows,"2.1.0"))
