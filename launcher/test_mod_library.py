import tempfile,unittest,zipfile,json
from pathlib import Path
from mod_library import list_mods,toggle_mod
class ModLibraryTests(unittest.TestCase):
    def make(self,p,id):
        with zipfile.ZipFile(p,"w") as z:z.writestr("fabric.mod.json",json.dumps({"id":id}))
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);mods=root/"game"/"mods";mods.mkdir(parents=True)
            self.make(mods/"extra.jar","extra")
            self.make(mods/"PVPSE-5.4.3.jar","pvp_hud_client")
            self.assertEqual(len(list_mods(root)),2)
            self.assertEqual(toggle_mod(root,"extra.jar"),"extra.jar.disabled")
            self.assertFalse((mods/"extra.jar").exists())
            self.assertEqual(toggle_mod(root,"extra.jar.disabled"),"extra.jar")
            for name in ["PVPSE-5.4.3.jar","../outside.jar","missing.jar"]:
                with self.assertRaises(ValueError):toggle_mod(root,name)
    def test_collision_and_unknown(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);mods=root/"game"/"mods";mods.mkdir(parents=True)
            self.make(mods/"mod.jar","optional")
            self.make(mods/"mod.jar.disabled","optional")
            (mods/"broken.jar").write_bytes(b"bad")
            for name in ["mod.jar","broken.jar"]:
                with self.assertRaises(ValueError):toggle_mod(root,name)
            self.assertTrue((mods/"mod.jar").exists())
if __name__=="__main__":unittest.main()
