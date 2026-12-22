import unittest,tempfile,json,zipfile
from pathlib import Path
from diagnostics import backup_preferences,diagnostic_report,audit_mods,version_match,crash_summary,mach_arch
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

    def test_dependency_versions(self):
        self.assertTrue(version_match("26.1.2",">=26.1 <27"))
        self.assertFalse(version_match("26.1.2","1.21.x"))
        self.assertIsNone(version_match("26.1.2","unsupported"))
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);mods=root/"game"/"mods";mods.mkdir(parents=True)
            with zipfile.ZipFile(mods/"mod.jar","w") as z:z.writestr("fabric.mod.json",json.dumps({"id":"test","version":"1.0","depends":{"minecraft":"1.21.x","missing":"*"}}))
            _,warnings=audit_mods(root);self.assertTrue(any("mismatch" in w for w in warnings));self.assertTrue(any("not found" in w for w in warnings))
    def test_crash_privacy_and_macho(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);crashes=root/"game"/"crash-reports";crashes.mkdir(parents=True)
            (crashes/"private.txt").write_text("private-user-secret java.lang.OutOfMemoryError")
            self.assertEqual(crash_summary(root),(1,"Heap memory exhaustion"))
            self.assertNotIn("private-user-secret",diagnostic_report(root))
            binary=root/"java";binary.write_bytes(bytes.fromhex("cffaedfe0c000001"))
            self.assertEqual(mach_arch(binary),"arm64")
