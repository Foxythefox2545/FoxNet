import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from tabs import load_tabs

class FakeNotebook:
    def __init__(self): self.added = []
    def add(self, frame, text): self.added.append((frame, text))

class TabLoaderTests(unittest.TestCase):
    def test_discovers_and_adds_plugin_tab(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            (folder / "hello.py").write_text(
                "TAB_ID = 'hello-tab'\nTAB_TITLE = 'Hello'\n"
                "def create_tab(parent, app):\n    parent['built'] = True\n", encoding="utf-8")
            notebook = FakeNotebook()
            with patch("tabs.tk.Frame", side_effect=lambda parent: {}):
                errors = load_tabs(notebook, object(), folder)
            self.assertEqual(errors, [])
            self.assertEqual(len(notebook.added), 1)
            self.assertEqual(notebook.added[0][1], "  Hello  ")

    def test_invalid_plugin_is_reported(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            (folder / "broken.py").write_text("TAB_TITLE = 'Broken'\n", encoding="utf-8")
            notebook = FakeNotebook()
            with patch("tabs.tk.Frame", side_effect=lambda parent: {}):
                errors = load_tabs(notebook, object(), folder)
            self.assertEqual(len(errors), 1)
            self.assertEqual(notebook.added, [])

if __name__ == "__main__": unittest.main()
