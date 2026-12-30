import hashlib, io, tempfile, unittest
from pathlib import Path
import fnp_core
from receiver_core import ReceiverError, stage_package

class ReceiverCoreTests(unittest.TestCase):
    def make_package(self, folder):
        path = Path(folder) / "receiver-test.fnp"
        fnp_core.build_package(path, {"id":"receiver.test","name":"Receiver Test",
            "version":"1.0.0","author":"FoxNet","description":"Receiver staging test.",
            "capabilities":["network.read"]}, "# Receiver test")
        return path
    def test_stages_valid_package(self):
        with tempfile.TemporaryDirectory() as temp:
            package = self.make_package(temp); data = package.read_bytes()
            result = stage_package(io.BytesIO(data), Path(temp) / "staging",
                expected_size=len(data), expected_sha256=hashlib.sha256(data).hexdigest(),
                expected_plugin_id="receiver.test", expected_plugin_version="1.0.0")
            self.assertEqual(result["state"], "staged")
            self.assertFalse(result["installed"])
            self.assertEqual(Path(result["staged_path"]).read_bytes(), data)
    def test_rejects_bad_digest(self):
        with tempfile.TemporaryDirectory() as temp:
            package = self.make_package(temp); data = package.read_bytes()
            with self.assertRaises(ReceiverError):
                stage_package(io.BytesIO(data), Path(temp) / "staging",
                    expected_size=len(data), expected_sha256="0"*64,
                    expected_plugin_id="receiver.test", expected_plugin_version="1.0.0")
if __name__ == "__main__": unittest.main()
