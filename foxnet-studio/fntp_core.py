"""FNTP v1 transfer preparation helpers. No network transfer is performed here."""
from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

from fnp_core import FnpError, inspect_package

PROTOCOL_VERSION = 1
MAX_PACKAGE_SIZE = 2 * 1024 * 1024
CHUNK_SIZE = 64 * 1024


def prepare_transfer(package_path: str | Path) -> dict[str, Any]:
    """Validate an FNP package and produce the exact metadata for an FNTP offer."""
    path = Path(package_path)
    inspected = inspect_package(path)
    before = path.stat()
    if before.st_size > MAX_PACKAGE_SIZE:
        raise FnpError("Package exceeds the FNTP v1 size limit.")

    digest = hashlib.sha256()
    counted = 0
    with path.open("rb") as stream:
        while True:
            chunk = stream.read(CHUNK_SIZE)
            if not chunk:
                break
            counted += len(chunk)
            if counted > MAX_PACKAGE_SIZE:
                raise FnpError("Package exceeds the FNTP v1 size limit.")
            digest.update(chunk)

    after = path.stat()
    if counted != before.st_size or (before.st_size, before.st_mtime_ns) != (
        after.st_size, after.st_mtime_ns
    ):
        raise FnpError("Package changed while the transfer offer was being prepared.")

    manifest = inspected["manifest"]
    return {
        "protocol": "FNTP",
        "protocol_version": PROTOCOL_VERSION,
        "fnp_format_version": manifest["format_version"],
        "plugin_api_version": manifest["api_version"],
        "package_size": counted,
        "sha256": digest.hexdigest(),
        "plugin_id": manifest["id"],
        "plugin_version": manifest["version"],
    }
