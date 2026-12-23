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

    def test_portable_roundtrip_and_collisions_are_non_destructive(self):
        import json
        from local_profiles import portable_profile, decode_profile, import_profile
        with tempfile.TemporaryDirectory() as d:
            p=LocalProfiles(Path(d)/"local.json",{"profile":"Balanced","ram":4})
            data=portable_profile("Default",{"profile":"Turbo","ram":6,"sound":True,"motion":False,"access_token":"NEVER_STORE"})
            self.assertNotIn("NEVER_STORE",json.dumps(data))
            name,settings=decode_profile(json.dumps(data));self.assertEqual(name,"Default")
            self.assertEqual(settings["ram"],6)
            new=import_profile(p,json.dumps(data));self.assertEqual(new,"Default 2")
            self.assertEqual(p.items["Default"]["profile"],"Balanced")
            self.assertEqual(p.items[new]["profile"],"Turbo")
            self.assertEqual(import_profile(p,json.dumps(data)),"Default 3")
            self.assertEqual(p.active,"Default")
    def test_reject_invalid_profile_without_changes(self):
        import json
        from local_profiles import portable_profile, import_profile
        with tempfile.TemporaryDirectory() as d:
            p=LocalProfiles(Path(d)/"local.json")
            valid=portable_profile("Test",{})
            invalid=[{**valid,"name":"../secret"},{**valid,"version":True},{**valid,"prefs":{**valid["prefs"],"ram":99}},{**valid,"prefs":{**valid["prefs"],"token":"secret"}},{**valid,"prefs":{**valid["prefs"],"motion":1}}]
            for data in invalid:
                with self.assertRaises(ValueError):import_profile(p,json.dumps(data))
            with self.assertRaises(ValueError):import_profile(p," " * 9000)
            self.assertEqual(list(p.items),["Default"])
