"""Dynamic .py extension loader for FoxNet Studio.
Extensions are trusted Python code and run with the app permissions.
FNP package files are unrelated and are never loaded by this module."""
from __future__ import annotations
import importlib.util
import re
import sys
from pathlib import Path
from typing import Any

EXTENSION_ID_RE = re.compile(r"^[a-z][a-z0-9._-]{1,63}$")

def load_extensions(app: Any, folder: str | Path) -> list[str]:
    """Load top-level .py extensions exposing register(app)."""
    plugin_dir = Path(folder)
    plugin_dir.mkdir(parents=True, exist_ok=True)
    errors: list[str] = []
    for path in sorted(plugin_dir.glob("*.py")):
        if path.name.startswith("_"):
            continue
        module_name = f"_foxnet_studio_extension_{path.stem}"
        try:
            spec = importlib.util.spec_from_file_location(module_name, path)
            if spec is None or spec.loader is None:
                raise ImportError("Could not create a Python module loader.")
            module = importlib.util.module_from_spec(spec)
            sys.modules[module_name] = module
            try:
                spec.loader.exec_module(module)
                extension_id = getattr(module, "PLUGIN_ID", "")
                register = getattr(module, "register", None)
                if not isinstance(extension_id, str) or not EXTENSION_ID_RE.fullmatch(extension_id):
                    raise ValueError("PLUGIN_ID must be 2–64 lowercase letters, digits, dot, underscore or hyphen.")
                if not callable(register):
                    raise ValueError("Extension must define register(app).")
                before = len(getattr(app, "_extension_ids", set()))
                register(app)
                after = len(getattr(app, "_extension_ids", set()))
                if after <= before:
                    raise ValueError("register(app) did not add a tab or button.")
            finally:
                sys.modules.pop(module_name, None)
        except Exception as exc:
            errors.append(f"{path.name}: {type(exc).__name__}: {exc}")
    return errors

__all__ = ["load_extensions"]
