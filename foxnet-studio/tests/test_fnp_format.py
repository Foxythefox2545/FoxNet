import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

import fnp_core


class FnpFormatTests(unittest.TestCase):
    def manifest(self):
        return {
            "id": "test.network-plugin",
            "name": "Test Network Plugin",
            "version": "1.0.0",
            "author": "FoxNet Tests",
            "description": "A test metadata-only plugin.",
            "capabilities": ["network.read"],
        }

    def test_create_and_inspect_package(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "test.fnp"
            fnp_core.build_package(path, self.manifest(), "# Test plugin")
            result = fnp_core.inspect_package(path)
            self.assertTrue(result["valid"])
            self.assertEqual(result["manifest"]["id"], "test.network-plugin")
            self.assertEqual(
                set(result["files"]),
                {"manifest.json", "README.md", "adapter.json"},
            )

    def test_reject_wrong_extension(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "test.zip"
            path.write_bytes(b"not important")
            with self.assertRaises(fnp_core.FnpError):
                fnp_core.inspect_package(path)

    def test_reject_unsupported_format_version(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "wrong-version.fnp"
            manifest = self.manifest()
            manifest.update({
                "format": fnp_core.FORMAT_NAME,
                "format_version": "9.0",
                "api_version": fnp_core.API_VERSION,
                "execution": "disabled",
            })
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("manifest.json", json.dumps(manifest))
            with self.assertRaises(fnp_core.FnpError):
                fnp_core.inspect_package(path)

    def test_reject_executable_or_unknown_file(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "extra-file.fnp"
            manifest = self.manifest()
            manifest.update({
                "format": fnp_core.FORMAT_NAME,
                "format_version": fnp_core.FORMAT_VERSION,
                "api_version": fnp_core.API_VERSION,
                "execution": "disabled",
            })
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("manifest.json", json.dumps(manifest))
                archive.writestr("payload.py", "print('not allowed')")
            with self.assertRaises(fnp_core.FnpError):
                fnp_core.inspect_package(path)

    def test_install_and_uninstall_metadata(self):
        with tempfile.TemporaryDirectory() as temp:
            package = Path(temp) / "test.fnp"
            plugin_root = Path(temp) / "installed"
            fnp_core.build_package(package, self.manifest(), "# Test plugin")
            with patch.object(fnp_core, "PLUGIN_ROOT", plugin_root):
                installed = fnp_core.install_package(package)
                self.assertTrue((installed / "manifest.json").is_file())
                self.assertEqual(len(fnp_core.list_installed()), 1)
                fnp_core.uninstall_plugin("test.network-plugin")
                self.assertFalse(installed.exists())
                self.assertEqual(fnp_core.list_installed(), [])


if __name__ == "__main__":
    unittest.main()
