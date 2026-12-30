# FoxNet Studio

FoxNet Studio is the combined Windows desktop tool for creating and installing FoxNet Plugin (.fnp) packages.

## Features in 0.1.0

- Create .fnp packages from plugin metadata.
- Inspect and validate packages before installation.
- Install packages into the current user's %LOCALAPPDATA%\FoxNet\plugins folder.
- List and uninstall installed plugin metadata.
- Uses Python's standard library and Tkinter; no pip dependencies are required.

## Run

Open PowerShell in this directory and run:

    py -3 main.py

## FNP 1.0 package structure

An .fnp file is a ZIP container with a .fnp extension. The initial format contains:

- manifest.json — plugin identity, version, API compatibility and declared capabilities.
- README.md — human-readable plugin description.
- adapter.json — declarative adapter metadata.

Example manifest:

    {
      "format": "foxnet-plugin",
      "format_version": "1.0",
      "api_version": "1",
      "execution": "disabled",
      "id": "example.network-plugin",
      "name": "Example Network Plugin",
      "version": "0.1.0",
      "author": "Plugin author",
      "description": "Example metadata-only plugin.",
      "capabilities": ["network.read"]
    }

## Safety model

FNP 1.0 is a metadata-only package format. FoxNet Studio does not import, execute, or activate plugin code. Packages are restricted to a small allowlist of root-level metadata files, validated for paths, duplicates and size before installation. The installer writes only into the current Windows user's FoxNet plugin directory.

Declared capabilities are descriptive metadata, not permission grants. Router operations require a later reviewed API, explicit authorization and confirmation design.

## Build

The repository GitHub Actions workflow produces a standalone FoxNet-Studio.exe artifact for Windows.


## Format specification

The normative FNP 1.0 package specification is documented in [FNP_FORMAT_SPEC.md](FNP_FORMAT_SPEC.md). The implementation and this specification currently define a metadata-only package format; packages do not execute plugin code.
