# FoxNet Plugin Package Format Specification

**Status:** Initial stable specification for FNP 1.0  
**Format identifier:** `foxnet-plugin`  
**Format version:** `1.0`  
**FoxNet Plugin API version:** `1`  
**Filename extension:** `.fnp`

This document defines the on-disk package format. An implementation must validate a package before inspecting or installing its contents.

## 1. Container

An FNP 1.0 package is a ZIP archive whose filename ends in `.fnp`. The ZIP container must use ordinary ZIP entries and must not be encrypted.

Only these root-level files are permitted:

| File | Required | Purpose |
| --- | --- | --- |
| `manifest.json` | Yes | Package identity and compatibility metadata |
| `README.md` | No | Human-readable plugin documentation |
| `adapter.json` | No | Declarative adapter metadata |

Directories, nested paths, duplicate names, absolute paths, parent-directory components (`..`), backslashes in entry names, and any unlisted files are invalid in FNP 1.0.

## 2. Resource limits

- Maximum compressed package size: 2 MiB.
- Maximum total uncompressed entry size: 2 MiB.
- Maximum number of ZIP entries: 32.
- A single entry must not exceed 2 MiB.
- Implementations must reject encrypted entries.
- Implementations should reject malformed ZIP archives and malformed UTF-8 or JSON.

## 3. Manifest

`manifest.json` must be UTF-8 JSON containing one JSON object. These fields are required:

| Field | Type | Rule |
| --- | --- | --- |
| `format` | string | Must equal `foxnet-plugin` |
| `format_version` | string | Must equal `1.0` |
| `api_version` | string | Must equal `1` |
| `execution` | string | Must equal `disabled` in FNP 1.0 |
| `id` | string | 2–64 lowercase letters, digits, dots, underscores or hyphens; first character must be a letter or digit |
| `name` | string | Non-empty; maximum 100 characters |
| `version` | string | Non-empty; maximum 40 characters |
| `author` | string | Non-empty; maximum 100 characters |
| `description` | string | Non-empty; maximum 500 characters |
| `capabilities` | array of strings | Optional; maximum 24 entries; each entry matches `[a-z][a-z0-9._-]{0,63}` |

Example:

```json
{
  "format": "foxnet-plugin",
  "format_version": "1.0",
  "api_version": "1",
  "execution": "disabled",
  "id": "example.network-status",
  "name": "Example Network Status",
  "version": "1.0.0",
  "author": "Example Author",
  "description": "A metadata-only example plugin.",
  "capabilities": ["network.read"]
}
```

Unknown manifest fields may be preserved by tools, but must not grant permissions or enable behavior. Capability strings are descriptive declarations only; they are not authorization grants.

## 4. Adapter metadata

If `adapter.json` is present, it must be a UTF-8 JSON object with:

- `type` set to `declarative`
- `operations` set to an empty array

FNP 1.0 does not define executable adapter code, router commands, scripts, or actionable operations. A non-empty operations array is invalid.

## 5. Documentation

If `README.md` is present, it must be UTF-8 text. It is informational and must never be interpreted as code or configuration.

## 6. Installation behavior

A compliant installer must:

1. Validate the complete archive and manifest before installation.
2. Reject invalid paths, duplicate entries, unsupported files, oversized content and unsupported format/API versions.
3. Install only the permitted package files into the current user's FoxNet plugin directory.
4. Never execute, import, evaluate, or launch content from an FNP 1.0 package.
5. Treat an already-installed plugin ID as a conflict unless the user explicitly chooses a supported replacement operation.
6. Keep installation separate from router configuration and operating-system administration.

## 7. Security and trust

FNP 1.0 packages are **not digitally signed by this specification**. A valid package is structurally valid, not necessarily trustworthy or authored by the claimed author. Implementations must not display an unsigned package as verified or trusted.

FNP 1.0 is metadata-only. It does not authorize router access, credential handling, device control, firmware flashing, or arbitrary code execution. Those features require a future format/API revision with a separate security review and explicit authorization model.

## 8. Compatibility

A package declaring an unsupported `format_version` or `api_version` must be rejected, not silently interpreted as FNP 1.0.

Implementations should report the specific validation failure to the user. They must not silently skip an unsupported or unsafe archive entry and continue installation.

## 9. Versioning

Changes that alter package interpretation, permitted contents, required fields, or security behavior require a new `format_version`. Changes to the FoxNet plugin interface that do not alter the container format may require a new `api_version`.

This document defines FNP 1.0 only.
