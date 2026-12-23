import os
import struct
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from collections import namedtuple
import pc_support as pc

class PCSupportTests(unittest.TestCase):
    def test_pe(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"test.exe"
            for machine,name in [(0x8664,"x64"),(0xAA64,"ARM64"),(0x14C,"x86")]:
                header=bytearray(128);header[:2]=b"MZ"
                struct.pack_into("<I",header,60,64)
                header[64:68]=b"PE\0\0";struct.pack_into("<H",header,68,machine)
                p.write_bytes(header)
                self.assertEqual(pc.pe_architecture(p),name)
                self.assertEqual(bool(pc.java_arch_warning(p,"x64")),name!="x64")
            p.write_bytes(b"not PE")
            self.assertEqual(pc.pe_architecture(p),"unknown")
    def test_native_arch(self):
        self.assertEqual(pc.native_windows_architecture("AMD64",{}),"x64")
        self.assertEqual(pc.native_windows_architecture("AMD64",{"PROCESSOR_ARCHITEW6432":"ARM64"}),"ARM64")
    def test_memory(self):
        self.assertIsNone(pc.memory_warning(6,8))
        self.assertIsNotNone(pc.memory_warning(8,8))
        self.assertIsNone(pc.memory_warning(8,None))
    def test_storage(self):
        Disk=namedtuple("Disk","total used free")
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)/"space and é"
            with patch.object(pc.shutil,"disk_usage",return_value=Disk(10*pc.GIB,8*pc.GIB,2*pc.GIB)):
                self.assertIsNone(pc.storage_check(root))
                self.assertIn("5 GB",pc.storage_check(root,True))
                self.assertEqual(list(root.iterdir()),[])
            with patch.object(pc.tempfile,"TemporaryFile",side_effect=PermissionError()):
                self.assertIn("not writable",pc.storage_check(root))
    def test_process_options(self):
        if os.name=="nt":
            self.assertEqual(pc.popen_options(),{"creationflags":pc.subprocess.CREATE_NO_WINDOW})
        else:self.assertEqual(pc.popen_options(),{})

if __name__=="__main__":unittest.main()
