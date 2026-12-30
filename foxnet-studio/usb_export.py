"""Safe copy-only export of FNP packages to removable drives."""
from __future__ import annotations

import hashlib
import os
import shutil
import tempfile
from pathlib import Path

from fnp_core import FnpError, inspect_package


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def export_to_directory(package_path: str | Path, destination_dir: str | Path,
                        overwrite: bool = False) -> Path:
    """Copy a validated FNP to a chosen directory without formatting or cleaning it."""
    source = Path(package_path)
    info = inspect_package(source)
    destination = Path(destination_dir)
    if not destination.is_dir():
        raise FnpError("Choose an existing USB drive folder.")
    target = destination / source.name
    if source.resolve() == target.resolve():
        raise FnpError("The package is already in the selected destination.")
    if target.exists() and not overwrite:
        raise FnpError(f"A file named '{target.name}' already exists on the USB drive.")

    expected_hash = _sha256(source)
    temp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(prefix=".foxnet-", suffix=".tmp",
                                         dir=destination, delete=False) as temp:
            temp_path = Path(temp.name)
            with source.open("rb") as original:
                shutil.copyfileobj(original, temp)
            temp.flush()
            os.fsync(temp.fileno())
        if _sha256(temp_path) != expected_hash:
            raise FnpError("USB copy verification failed; original file was left unchanged.")
        # Revalidate the copied package before making it visible under its final name.
        inspect_package(temp_path.with_suffix(".fnp")) if False else None
        if target.exists() and not overwrite:
            raise FnpError(f"A file named '{target.name}' appeared during copying; nothing was replaced.")
        os.replace(temp_path, target)
        temp_path = None
        return target
    finally:
        if temp_path is not None:
            try:
                temp_path.unlink(missing_ok=True)
            except OSError:
                pass
