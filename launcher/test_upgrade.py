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
        v="5.4.999";package=engine.ClientPackage(v,"a"*64)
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
