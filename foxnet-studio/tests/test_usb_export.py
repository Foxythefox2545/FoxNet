import tempfile
import unittest
from pathlib import Path

import fnp_core
from usb_export import export_to_directory


class UsbExportTests(unittest.TestCase):
    def manifest(self):
        return {
            "id": "test.usb-plugin", "name": "USB Test", "version": "1.0",
            "author": "Tests", "description": "Safe export test",
            "capabilities": [],
        }

    def test_copy_preserves_existing_files(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            usb = root / "usb"
            usb.mkdir()
            existing = usb / "keep.txt"
            existing.write_text("do not delete", encoding="utf-8")
            package = root / "test.fnp"
            fnp_core.build_package(package, self.manifest(), "# test")
            copied = export_to_directory(package, usb)
            self.assertEqual(copied.read_bytes(), package.read_bytes())
            self.assertEqual(existing.read_text(encoding="utf-8"), "do not delete")

    def test_existing_same_name_requires_confirmation(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            usb = root / "usb"
            usb.mkdir()
            package = root / "test.fnp"
            fnp_core.build_package(package, self.manifest(), "# test")
            (usb / package.name).write_text("keep this", encoding="utf-8")
            with self.assertRaises(fnp_core.FnpError):
                export_to_directory(package, usb)
            self.assertEqual((usb / package.name).read_text(encoding="utf-8"), "keep this")

    def test_invalid_package_is_not_copied(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            usb = root / "usb"
            usb.mkdir()
            package = root / "bad.fnp"
            package.write_text("not a package", encoding="utf-8")
            with self.assertRaises(fnp_core.FnpError):
                export_to_directory(package, usb)
            self.assertEqual(list(usb.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
