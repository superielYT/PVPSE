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
