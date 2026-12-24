import hashlib, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import engine
class UpgradeTests(unittest.TestCase):
    def test_backup_only_known_package(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);mods=root/"game"/"mods";mods.mkdir(parents=True)
            data=b"previous pinned package";old=mods/"PVPSE-5.1.1.jar";old.write_bytes(data);extra=mods/"unrelated.jar";extra.write_bytes(b"untouched")
            with patch.dict(engine.PREVIOUS_PVPSE,{old.name:hashlib.sha256(data).hexdigest()}):
                found=engine.known_previous_mods(mods);self.assertEqual(found,[old])
                engine.backup_previous_mods(root,found,lambda _:None)
                self.assertFalse(old.exists());self.assertEqual((root/"backups"/"client-mods"/old.name).read_bytes(),data)
                self.assertEqual(extra.read_bytes(),b"untouched")
                old.write_bytes(b"changed")
                with self.assertRaises(engine.LauncherError):engine.known_previous_mods(mods)

    def test_release_catalog_and_exact_compatibility(self):
        import json,zipfile
        v="5.7.999";package=engine.ClientPackage(v,"a"*64)
        asset={"name":package.filename,"browser_download_url":package.url,"digest":"sha256:"+package.sha256,"size":1000}
        row={"tag_name":"v"+v,"assets":[asset],"draft":False,"prerelease":False}
        self.assertEqual(engine.release_package(row),package)
        self.assertIsNone(engine.release_package({**row,"prerelease":True}))
        self.assertIsNone(engine.release_package({**row,"assets":[{**asset,"browser_download_url":"https://evil.example/a.jar"}]}))
        with tempfile.TemporaryDirectory() as d:
            jar=Path(d)/package.filename
            metadata={"id":"pvp_hud_client","version":v,"environment":"client","depends":{"minecraft":engine.MC_VERSION,"fabricloader":">="+engine.FABRIC_LOADER,"java":">=25","fabric-api":">=0.155.2"}}
            with zipfile.ZipFile(jar,"w") as z:z.writestr("fabric.mod.json",json.dumps(metadata))
            engine.validate_compatible_jar(jar,package)
            metadata["depends"]["minecraft"]="1.21.4"
            with zipfile.ZipFile(jar,"w") as z:z.writestr("fabric.mod.json",json.dumps(metadata))
            with self.assertRaises(engine.LauncherError):engine.validate_compatible_jar(jar,package)


    def test_verified_560_pin_and_previous_digest(self):
        self.assertEqual(engine.PVPSE_VERSION,"5.6.0")
        self.assertEqual(engine.PVPSE_SHA256,"5198b03e7232e62dfa6077d8826632f9b86185c5297fc7831a4a68a527b14ac7")
        self.assertIn("PVPSE-5.4.1.jar",engine.PREVIOUS_PVPSE)
        self.assertIn("PVPSE-5.4.3.jar",engine.PREVIOUS_PVPSE)
        self.assertIsNone(engine.patch_version("5.8.0"))
        import json
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);mods=root/"game"/"mods";mods.mkdir(parents=True)
            blob=b"wrong";digest=hashlib.sha256(blob).hexdigest()
            (mods/engine.PVPSE_FILE).write_bytes(blob)
            (root/"installed.json").write_text(json.dumps({"minecraft":engine.MC_VERSION,"fabric":engine.FABRIC_LOADER,"pvpse":engine.PVPSE_VERSION,"pvpse_sha256":digest}))
            self.assertIsNone(engine.remembered_package(root))
