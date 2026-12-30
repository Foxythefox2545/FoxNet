"""Dynamic tab extension loader for FoxNet Studio."""
from __future__ import annotations
import importlib.util
import re
import tkinter as tk
from pathlib import Path
from typing import Any
TAB_ID_RE = re.compile(r"^[a-z][a-z0-9_-]{1,63}$")

def _load_module(path: Path):
    spec = importlib.util.spec_from_file_location(f"_foxnet_studio_tab_{path.stem}", path)
    if spec is None or spec.loader is None:
        raise ImportError("Could not create a Python module loader.")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def load_tabs(notebook: Any, app: Any, folder: str | Path) -> list[str]:
    """Load valid *.py tab plugins. Returns per-file errors without aborting startup."""
    plugin_dir = Path(folder)
    plugin_dir.mkdir(parents=True, exist_ok=True)
    errors: list[str] = []
    for path in sorted(plugin_dir.glob("*.py")):
        if path.name.startswith("_"):
            continue
        try:
            module = _load_module(path)
            tab_id, title = getattr(module, "TAB_ID", ""), getattr(module, "TAB_TITLE", "")
            create_tab = getattr(module, "create_tab", None)
            if not isinstance(tab_id, str) or not TAB_ID_RE.fullmatch(tab_id):
                raise ValueError("TAB_ID must be 2–64 lowercase letters, digits, '_' or '-'.")
            if not isinstance(title, str) or not title.strip() or len(title) > 40:
                raise ValueError("TAB_TITLE must contain 1–40 characters.")
            if not callable(create_tab):
                raise ValueError("Plugin must define create_tab(parent, app).")
            frame = tk.Frame(notebook)
            create_tab(frame, app)
            notebook.add(frame, text=f"  {title.strip()}  ")
        except Exception as exc:
            errors.append(f"{path.name}: {type(exc).__name__}: {exc}")
    return errors
__all__ = ["load_tabs"]
