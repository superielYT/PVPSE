import unittest,tempfile,json,zipfile
from pathlib import Path
from diagnostics import backup_preferences,diagnostic_report,audit_mods
class DiagnosticsTests(unittest.TestCase):
    def test_backup_omits_auth(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/"settings.json").write_text(json.dumps({"ram":4,"client_id":"SECRET","access_token":"SECRET"}))
            result=backup_preferences(root).read_text()
            self.assertIn('"ram": 4',result);self.assertNotIn("SECRET",result)
    def test_duplicate_metadata(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);mods=root/"game"/"mods";mods.mkdir(parents=True)
            for i in range(2):
                with zipfile.ZipFile(mods/f"{i}.jar","w") as z:z.writestr("fabric.mod.json",'{"id":"testmod"}')
            self.assertEqual(audit_mods(root)[0],2);self.assertIn("Duplicate",diagnostic_report(root))
