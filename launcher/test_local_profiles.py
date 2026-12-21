import tempfile,unittest
from pathlib import Path
from local_profiles import LocalProfiles
class LocalProfilesTests(unittest.TestCase):
    def test_isolation_and_persistence(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"profiles.json";p=LocalProfiles(path,{"ram":4})
            p.add("PvP Mac");p.switch("PvP Mac",{"ram":4});p.save({"ram":2,"profile":"Competitive","access_token":"NEVER_STORE"})
            self.assertNotIn("NEVER_STORE",path.read_text())
            restored=LocalProfiles(path)
            self.assertEqual(restored.active,"PvP Mac")
            self.assertEqual(restored.items["PvP Mac"]["ram"],2)
            self.assertEqual(restored.items["Default"]["ram"],4)
    def test_names(self):
        with tempfile.TemporaryDirectory() as d:
            p=LocalProfiles(Path(d)/"local.json")
            for name in ("default","../unsafe","", "a"*25):
                with self.assertRaises(ValueError):p.add(name)
