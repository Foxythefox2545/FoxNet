import hashlib
import tempfile
import unittest
from pathlib import Path

import fnp_core
import fntp_core


class FntpPreparationTests(unittest.TestCase):
    def test_prepare_transfer_returns_validated_metadata_and_hash(self):
        manifest = {
            "id": "test.transfer-plugin",
            "name": "Transfer Test",
            "version": "2.1.0",
            "author": "FoxNet Tests",
            "description": "Test package for FNTP preparation.",
            "capabilities": ["network.read"],
        }
        with tempfile.TemporaryDirectory() as temp:
            package = Path(temp) / "transfer.fnp"
            fnp_core.build_package(package, manifest, "# Transfer test")
            result = fntp_core.prepare_transfer(package)
            self.assertEqual(result["protocol"], "FNTP")
            self.assertEqual(result["protocol_version"], 1)
            self.assertEqual(result["plugin_id"], manifest["id"])
            self.assertEqual(result["plugin_version"], manifest["version"])
            self.assertEqual(result["package_size"], package.stat().st_size)
            self.assertEqual(result["sha256"], hashlib.sha256(package.read_bytes()).hexdigest())
            self.assertEqual(result["fnp_format_version"], "1.0")
            self.assertEqual(result["plugin_api_version"], "1")

    def test_reject_invalid_package(self):
        with tempfile.TemporaryDirectory() as temp:
            package = Path(temp) / "invalid.fnp"
            package.write_bytes(b"not an FNP archive")
            with self.assertRaises(fnp_core.FnpError):
                fntp_core.prepare_transfer(package)


if __name__ == "__main__":
    unittest.main()
