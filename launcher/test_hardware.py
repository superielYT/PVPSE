import unittest
from unittest.mock import patch
import hardware
class HardwareTests(unittest.TestCase):
    def test_select_only_models(self):
        self.assertEqual(hardware._parse_apple_graphics('{"SPDisplaysDataType":[{"sppci_model":"Apple M3","serial":"never include"},{"_name":"Apple M3"}]}'),["Apple M3"])
        self.assertEqual(hardware._parse_windows_devices('{"CPU":"Intel Core i7","GPU":["NVIDIA RTX","NVIDIA RTX"],"Serial":"never include"}'),("Intel Core i7",["NVIDIA RTX"]))
        self.assertEqual(hardware._parse_windows_devices('{"CPU":null,"GPU":"AMD Radeon"}'),(None,["AMD Radeon"]))
    def test_failure_falls_back(self):
        with patch.object(hardware.sys,"platform","darwin"),patch.object(hardware.subprocess,"check_output",side_effect=OSError):
            self.assertEqual(hardware.detect_device_models(),{"cpu":None,"gpus":[]})
