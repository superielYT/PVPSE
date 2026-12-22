import unittest
from pathlib import Path
from hardware import detect_hardware
from engine import vanilla_paths, LauncherError
class Ignite3Tests(unittest.TestCase):
    def test_hardware(self):
        h=detect_hardware()
        self.assertGreaterEqual(h["cores"],1)
        self.assertIn(h["recommended"],[2,4,6,8])
    def test_vanilla_paths(self):
        root=Path("example")
        a,b=vanilla_paths(root,"1.21.4")
        self.assertEqual(a,root/"vanilla"/"1.21.4"/"runtime")
        self.assertEqual(b,root/"vanilla"/"1.21.4"/"game")
        with self.assertRaises(LauncherError):vanilla_paths(root,"../bad")
