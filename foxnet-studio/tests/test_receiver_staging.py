import hashlib
import io
import tempfile
import unittest
from pathlib import Path

import fnp_core
from receiver_core import ReceiverError, stage_package


class ReceiverStagingTests(unittest.TestCase):
    def make_package(self, directory: str) -> tuple[Path, dict]:
        manifest = {
            "id": "test.receiver-plugin",
            "name": "Receiver Test",
            "version": "1.2.3",
            "author": "FoxNet Tests",
            "description": "Receiver staging test package.",
            "capabilities": ["network.read"],
        }
        path = Path(directory) / "receiver-test.fnp"
        fnp_core.build_package(path, manifest, "# Receiver test")
        return path, manifest

    def stage(self, package: Path, manifest: dict, staging: Path, **overrides):
        data = package.read_bytes()
        args = {
            "expected_size": len(data),
            "expected_sha256": hashlib.sha256(data).hexdigest(),
            "expected_plugin_id": manifest["id"],
            "expected_plugin_version": manifest["version"],
        }
        args.update(overrides)
        return stage_package(io.BytesIO(data), staging, **args)

    def test_valid_package_is_staged_not_installed(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            package, manifest = self.make_package(temp)
            result = self.stage(package, manifest, root / "staging")
            self.assertEqual(result["state"], "staged")
            self.assertFalse(result["installed"])
            self.assertEqual(result["execution"], "disabled")
            self.assertTrue(Path(result["staged_path"]).is_file())
            self.assertEqual(fnp_core.inspect_package(result["staged_path"])["manifest"]["id"],
                             manifest["id"])

    def test_rejects_digest_mismatch_and_cleans_temporary_file(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            package, manifest = self.make_package(temp)
            with self.assertRaises(ReceiverError):
                self.stage(package, manifest, root / "staging",
                           expected_sha256="0" * 64)
            self.assertEqual(list((root / "staging").iterdir()), [])

    def test_rejects_metadata_mismatch(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            package, manifest = self.make_package(temp)
            with self.assertRaises(ReceiverError):
                self.stage(package, manifest, root / "staging",
                           expected_plugin_id="other.plugin")
            self.assertEqual(list((root / "staging").iterdir()), [])

    def test_rejects_oversized_offer_before_reading(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ReceiverError):
                stage_package(io.BytesIO(b""), Path(temp) / "staging",
                              expected_size=2 * 1024 * 1024 + 1,
                              expected_sha256="0" * 64,
                              expected_plugin_id="test.plugin",
                              expected_plugin_version="1.0")


if __name__ == "__main__":
    unittest.main()
