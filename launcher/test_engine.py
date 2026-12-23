import hashlib
import io
import json
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch, Mock
import engine

class Response(io.BytesIO):
    def __init__(self, value):
        super().__init__(value)
        self.headers={"Content-Length":str(len(value))}

class EngineTests(unittest.TestCase):
    def test_auth_validation(self):
        cid="12345678-1234-4234-8234-123456789abc"
        self.assertEqual(engine.valid_client_id(cid),cid)
        with self.assertRaises(engine.LauncherError):engine.valid_client_id("not-an-id")
        s=engine.Session.from_response(cid,{"name":"PVPSETest","id":"123456789abc42348234123456789abc","access_token":"fake-token","refresh_token":"fake-refresh"})
        self.assertNotIn("fake-token",repr(s))
        self.assertNotIn("fake-refresh",repr(s))
        with self.assertRaises(engine.LauncherError):engine.Session.from_response(cid,{"name":"bad user","id":"bad","access_token":""})
        self.assertIn("not approved",str(engine.safe_auth_error(type("AzureAppNotPermitted",(Exception,),{})())))
        self.assertIn("license",str(engine.safe_auth_error(type("AccountNotOwnMinecraft",(Exception,),{})())))
    def test_download_verification(self):
        good=b"example jar payload"
        digest=hashlib.sha256(good).hexdigest()
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"test.jar"
            engine.verified_download(engine.PVPSE_URL,p,digest,lambda s:None,lambda a,b:None,lambda u:Response(good))
            self.assertEqual(p.read_bytes(),good)
            self.assertFalse(p.with_suffix(".jar.part").exists())
            with self.assertRaises(engine.LauncherError):
                engine.verified_download(engine.PVPSE_URL,p,"0"*64,lambda s:None,lambda a,b:None,lambda u:Response(b"corrupt"))
            self.assertEqual(p.read_bytes(),good)
    def test_trust(self):
        self.assertTrue(engine.trusted_https(engine.PVPSE_URL))
        self.assertTrue(engine.trusted_https(engine.FABRIC_URL))
        self.assertFalse(engine.trusted_https("http://github.com/download"))
        self.assertFalse(engine.trusted_https("https://github.com.evil.example/a"))
        self.assertFalse(engine.trusted_https("https://unsafe.example/a"))
    def test_launch_command_no_shell_or_token_logging(self):
        session=engine.Session("12345678-1234-4234-8234-123456789abc","PVPSETest","123456789abc42348234123456789abc","sentinel-access","sentinel-refresh")
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            runtime,game=engine.game_paths(root)
            md=runtime/"versions"/engine.MC_VERSION/(engine.MC_VERSION+".json")
            md.parent.mkdir(parents=True);game.mkdir()
            md.write_text(json.dumps({"javaVersion":{"majorVersion":25,"component":"runtime-test"}}))
            java=runtime/"java.exe";java.touch()
            fake=Mock();fake.runtime.get_executable_path.return_value=str(java)
            fake.command.get_minecraft_command.return_value=["java","sample"]
            with patch.object(engine,"installed_version",return_value="fabric-test"),patch.object(engine,"detect_hardware",return_value={"ram_gb":16,"native_architecture":"x64"}),patch.object(engine,"storage_check",return_value=None),patch.object(engine.subprocess,"Popen") as start:
                engine.launch_game(root,session,4,lambda s:None,fake)
                self.assertEqual(fake.command.get_minecraft_command.call_args.args[2]["token"],"sentinel-access")
                self.assertFalse(start.call_args.kwargs["shell"])
                self.assertEqual(start.call_args.kwargs["cwd"],game)
    def test_preflight_launch_rejects_low_memory_and_disk(self):
        with tempfile.TemporaryDirectory() as td:
            with patch.object(engine,"detect_hardware",return_value={"ram_gb":8}),patch.object(engine,"storage_check",return_value=None):
                with self.assertRaisesRegex(engine.LauncherError,"RAM"):
                    engine.preflight_launch(Path(td),8)
                engine.preflight_launch(Path(td),4)
            with patch.object(engine,"detect_hardware",return_value={"ram_gb":16}),patch.object(engine,"storage_check",return_value="Not enough disk space"):
                with self.assertRaisesRegex(engine.LauncherError,"disk space"):
                    engine.preflight_launch(Path(td),4)
    def test_old_session_requires_refresh(self):
        s=engine.Session("id","name","uuid","access","",time.monotonic()-5000)
        with self.assertRaises(engine.LauncherError):engine.refresh_session(s,Mock())

if __name__=="__main__":
    unittest.main()
