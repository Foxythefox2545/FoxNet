"""FoxNet Plugin Package (.fnp) format and safe local installer."""
from __future__ import annotations
import json
import os
import re
import shutil
import zipfile
from pathlib import Path, PurePosixPath
from typing import Any

FORMAT_NAME = "foxnet-plugin"
FORMAT_VERSION = "1.0"
API_VERSION = "1"
MAX_FILES = 32
MAX_TOTAL_SIZE = 2 * 1024 * 1024
ALLOWED_FILES = {"manifest.json", "README.md", "adapter.json"}
PLUGIN_ROOT = Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "FoxNet" / "plugins"
PLUGIN_ID_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{1,63}$")
CAPABILITY_RE = re.compile(r"^[a-z][a-z0-9._-]{0,63}$")


class FnpError(Exception):
    """Invalid or unsafe FNP package."""


def validate_manifest(data: Any) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise FnpError("manifest.json must contain a JSON object.")
    for key in ("id", "name", "version", "author", "description"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise FnpError(f"Manifest field '{key}' is required.")
    if not PLUGIN_ID_RE.fullmatch(data["id"]):
        raise FnpError("Plugin ID must be 2–64 lowercase letters, digits, dots, underscores or hyphens.")
    if len(data["name"]) > 100 or len(data["description"]) > 500:
        raise FnpError("Plugin name or description is too long.")
    if len(data["author"]) > 100 or len(data["version"]) > 40:
        raise FnpError("Author or version field is too long.")
    capabilities = data.get("capabilities", [])
    if not isinstance(capabilities, list) or len(capabilities) > 24:
        raise FnpError("Capabilities must be a list of at most 24 items.")
    for capability in capabilities:
        if not isinstance(capability, str) or not CAPABILITY_RE.fullmatch(capability):
            raise FnpError(f"Invalid capability: {capability!r}")
    if data.get("format") != FORMAT_NAME or data.get("format_version") != FORMAT_VERSION:
        raise FnpError("Unsupported or missing FNP package format/version.")
    if data.get("api_version") != API_VERSION:
        raise FnpError("Unsupported FoxNet plugin API version.")
    if data.get("execution") != "disabled":
        raise FnpError("This release accepts metadata-only packages; execution must be disabled.")
    return data


def build_package(destination: str | Path, manifest: dict[str, Any], readme: str) -> Path:
    destination = Path(destination)
    clean = dict(manifest)
    clean.update({
        "format": FORMAT_NAME,
        "format_version": FORMAT_VERSION,
        "api_version": API_VERSION,
        "execution": "disabled",
    })
    validate_manifest(clean)
    adapter = {
        "type": "declarative",
        "operations": [],
        "note": "No executable code is included or run by FoxNet Studio 0.1.",
    }
    destination.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("manifest.json", json.dumps(clean, indent=2, ensure_ascii=False))
        archive.writestr("README.md", readme.strip() + "\n")
        archive.writestr("adapter.json", json.dumps(adapter, indent=2))
    return destination


def inspect_package(package_path: str | Path) -> dict[str, Any]:
    package_path = Path(package_path)
    if not package_path.is_file():
        raise FnpError("Select an existing .fnp file.")
    if package_path.suffix.lower() != ".fnp":
        raise FnpError("The selected file must use the .fnp extension.")
    if package_path.stat().st_size > MAX_TOTAL_SIZE:
        raise FnpError("Package exceeds the 2 MB size limit.")
    try:
        with zipfile.ZipFile(package_path, "r") as archive:
            entries = archive.infolist()
            if not entries or len(entries) > MAX_FILES:
                raise FnpError("Package has an invalid number of files.")
            names: set[str] = set()
            total = 0
            for entry in entries:
                name = entry.filename
                path = PurePosixPath(name)
                if path.is_absolute() or ".." in path.parts or "\\" in name or name not in ALLOWED_FILES:
                    raise FnpError(f"Package contains an unsupported or unsafe path: {name}")
                if name in names:
                    raise FnpError(f"Package contains a duplicate file: {name}")
                names.add(name)
                total += entry.file_size
                if entry.file_size > MAX_TOTAL_SIZE or total > MAX_TOTAL_SIZE:
                    raise FnpError("Package contents exceed the 2 MB uncompressed size limit.")
                if entry.flag_bits & 0x1:
                    raise FnpError("Encrypted ZIP entries are not supported.")
            if "manifest.json" not in names:
                raise FnpError("Package is missing manifest.json.")
            manifest = validate_manifest(json.loads(archive.read("manifest.json").decode("utf-8")))
            if "adapter.json" in names:
                adapter = json.loads(archive.read("adapter.json").decode("utf-8"))
                if not isinstance(adapter, dict) or adapter.get("type") != "declarative":
                    raise FnpError("adapter.json must be declarative metadata.")
                if adapter.get("operations") != []:
                    raise FnpError("Executable or actionable plugin operations are not supported.")
            return {"manifest": manifest, "files": sorted(names),
                    "size": package_path.stat().st_size, "valid": True}
    except (zipfile.BadZipFile, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise FnpError(f"Cannot read package: {exc}") from exc


def install_package(package_path: str | Path, overwrite: bool = False) -> Path:
    result = inspect_package(package_path)
    plugin_id = result["manifest"]["id"]
    PLUGIN_ROOT.mkdir(parents=True, exist_ok=True)
    target = PLUGIN_ROOT / plugin_id
    if target.exists():
        if not overwrite:
            raise FnpError(f"Plugin '{plugin_id}' is already installed.")
        shutil.rmtree(target)
    target.mkdir(parents=True, exist_ok=False)
    try:
        with zipfile.ZipFile(package_path, "r") as archive:
            for name in result["files"]:
                (target / name).write_bytes(archive.read(name))
    except Exception:
        shutil.rmtree(target, ignore_errors=True)
        raise
    return target


def list_installed() -> list[dict[str, Any]]:
    PLUGIN_ROOT.mkdir(parents=True, exist_ok=True)
    found = []
    for manifest_path in sorted(PLUGIN_ROOT.glob("*/manifest.json")):
        try:
            manifest = validate_manifest(json.loads(manifest_path.read_text(encoding="utf-8")))
            found.append({"id": manifest["id"], "name": manifest["name"],
                          "version": manifest["version"], "path": str(manifest_path.parent)})
        except (OSError, ValueError, FnpError):
            found.append({"id": manifest_path.parent.name, "name": "Invalid plugin metadata",
                          "version": "—", "path": str(manifest_path.parent)})
    return found


def uninstall_plugin(plugin_id: str) -> None:
    if not PLUGIN_ID_RE.fullmatch(plugin_id):
        raise FnpError("Invalid plugin ID.")
    target = (PLUGIN_ROOT / plugin_id).resolve()
    root = PLUGIN_ROOT.resolve()
    if target.parent != root or not target.exists():
        raise FnpError("Installed plugin folder was not found.")
    shutil.rmtree(target)
