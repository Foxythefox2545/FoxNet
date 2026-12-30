"""Safe FNTP receiver-side package staging. No network listener or installation is provided here."""
from __future__ import annotations

import hashlib
import os
import re
import tempfile
from pathlib import Path
from typing import BinaryIO, Any

from fnp_core import FnpError, inspect_package

MAX_PACKAGE_SIZE = 2 * 1024 * 1024
CHUNK_SIZE = 64 * 1024
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


class ReceiverError(Exception):
    """Incoming transfer failed receiver-side validation."""


def stage_package(
    source: BinaryIO,
    staging_directory: str | Path,
    *,
    expected_size: int,
    expected_sha256: str,
    expected_plugin_id: str,
    expected_plugin_version: str,
) -> dict[str, Any]:
    """Receive a bounded stream, verify its digest and FNP metadata, then stage it.

    The caller must provide an already-authenticated, encrypted transport.
    This function does not create a network connection, install the package,
    or execute package contents.
    """
    if isinstance(expected_size, bool) or not isinstance(expected_size, int):
        raise ReceiverError("Declared package size must be an integer.")
    if expected_size < 1 or expected_size > MAX_PACKAGE_SIZE:
        raise ReceiverError("Declared package size is outside the FNTP v1 limit.")
    if not isinstance(expected_sha256, str) or not SHA256_RE.fullmatch(expected_sha256):
        raise ReceiverError("A lowercase SHA-256 digest is required.")
    if not isinstance(expected_plugin_id, str) or not expected_plugin_id:
        raise ReceiverError("Plugin ID is missing.")
    if not isinstance(expected_plugin_version, str) or not expected_plugin_version:
        raise ReceiverError("Plugin version is missing.")

    root = Path(staging_directory)
    root.mkdir(parents=True, exist_ok=True)
    root = root.resolve()
    fd, temporary_name = tempfile.mkstemp(prefix=".fntp-", suffix=".fnp.part", dir=root)
    temporary_path = Path(temporary_name)
    digest = hashlib.sha256()
    received = 0

    try:
        with os.fdopen(fd, "wb") as output:
            while True:
                chunk = source.read(CHUNK_SIZE)
                if not chunk:
                    break
                if not isinstance(chunk, bytes):
                    raise ReceiverError("Transfer stream must provide bytes.")
                received += len(chunk)
                if received > expected_size or received > MAX_PACKAGE_SIZE:
                    raise ReceiverError("Incoming package exceeded its declared size.")
                output.write(chunk)
                digest.update(chunk)
            output.flush()
            os.fsync(output.fileno())

        if received != expected_size:
            raise ReceiverError("Incoming package size does not match the transfer offer.")
        actual_digest = digest.hexdigest()
        if actual_digest != expected_sha256:
            raise ReceiverError("Incoming package SHA-256 does not match the transfer offer.")

        try:
            inspected = inspect_package(temporary_path.with_suffix(""))
        except FnpError:
            # inspect_package requires the .fnp extension; validate a temporary
            # sibling with that extension without changing the received bytes.
            validation_path = temporary_path.with_name(temporary_path.name + ".fnp")
            os.replace(temporary_path, validation_path)
            temporary_path = validation_path
            inspected = inspect_package(temporary_path)

        manifest = inspected["manifest"]
        if manifest["id"] != expected_plugin_id:
            raise ReceiverError("Plugin ID does not match the transfer offer.")
        if manifest["version"] != expected_plugin_version:
            raise ReceiverError("Plugin version does not match the transfer offer.")

        safe_id = re.sub(r"[^a-z0-9._-]", "_", manifest["id"])
        safe_version = re.sub(r"[^A-Za-z0-9._-]", "_", manifest["version"])
        final_name = f"{safe_id}-{safe_version}-{actual_digest[:12]}.fnp"
        destination = root / final_name
        if destination.exists():
            raise ReceiverError("An identical staged package already exists.")
        os.replace(temporary_path, destination)
        temporary_path = None
        return {
            "state": "staged",
            "plugin_id": manifest["id"],
            "plugin_version": manifest["version"],
            "package_size": received,
            "sha256": actual_digest,
            "staged_path": str(destination),
            "execution": "disabled",
            "installed": False,
        }
    finally:
        if temporary_path is not None:
            try:
                temporary_path.unlink(missing_ok=True)
            except OSError:
                pass
