import tempfile
import unittest
from pathlib import Path
from tabs import load_extensions

class FakeApp:
    def __init__(self):
        self._extension_ids = set()
        self.tabs = []
        self.buttons = []
    def add_extension_tab(self, extension_id, title, builder):
        if extension_id in self._extension_ids: raise ValueError("duplicate")
        self._extension_ids.add(extension_id)
        self.tabs.append((extension_id, title, builder))
        return object()
    def add_extension_button(self, extension_id, label, callback):
        if extension_id in self._extension_ids: raise ValueError("duplicate")
        self._extension_ids.add(extension_id)
        self.buttons.append((extension_id, label, callback))
        return object()

class ExtensionLoaderTests(unittest.TestCase):
    def test_loads_tab_and_button_extension(self):
        with tempfile.TemporaryDirectory() as temp:
            Path(temp, "sample.py").write_text(
                "PLUGIN_ID = \"sample-ext\"\\n"
                "def register(app):\\n"
                "    app.add_extension_tab(\"sample-ext.tab\", \"Sample\", lambda parent, app: None)\\n"
                "    app.add_extension_button(\"sample-ext.open\", \"Open Sample\", lambda: None)\\n",
                encoding="utf-8")
            app = FakeApp()
            self.assertEqual(load_extensions(app, temp), [])
            self.assertEqual(len(app.tabs), 1)
            self.assertEqual(len(app.buttons), 1)
    def test_reports_invalid_extension(self):
        with tempfile.TemporaryDirectory() as temp:
            Path(temp, "bad.py").write_text("PLUGIN_ID = \"bad-ext\"\\n", encoding="utf-8")
            app = FakeApp()
            self.assertEqual(len(load_extensions(app, temp)), 1)
            self.assertEqual(app.tabs, [])
if __name__ == "__main__": unittest.main()
