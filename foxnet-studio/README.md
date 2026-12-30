# FoxNet Studio

FoxNet Studio is the combined Windows desktop tool for creating and installing FoxNet Plugin (.fnp) packages.

## Features in 0.1.0

- Create .fnp packages from plugin metadata.
- Inspect and validate packages before installation.
- Install packages into the current user's %LOCALAPPDATA%\FoxNet\plugins folder.
- List and uninstall installed plugin metadata.
- Copy validated .fnp packages to a selected USB drive folder without formatting or erasing other files. Existing same-name files require explicit confirmation; copied data is hash-verified.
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

## Windows installer

The GitHub Actions workflow builds a per-user Windows setup program named `FoxNet-Studio-Setup.exe` using Inno Setup. It installs FoxNet Studio under the current Windows user's Local AppData Programs folder, adds a Start Menu shortcut, optionally creates a desktop shortcut, and includes an uninstaller. Administrator permission is not required. The installer can optionally launch FoxNet Studio when setup finishes.

The installer installs FoxNet Studio only; it does not install router firmware or change router settings.

## Build

The repository GitHub Actions workflow runs the FNP tests, builds the standalone application, then packages it into the Windows installer. The installer is published as the `FoxNet-Studio-Installer-Windows` workflow artifact.


## Format specification

The normative FNP 1.0 package specification is documented in [FNP_FORMAT_SPEC.md](FNP_FORMAT_SPEC.md). The implementation and this specification currently define a metadata-only package format; packages do not execute plugin code.

## LAN plugin transfer architecture

The proposed FoxNet LAN Installer (FNLI) uses the FoxNet Transfer Protocol (FNTP) to transfer a selected .fnp package from a USB drive, through FoxNet Studio on a PC, to a compatible router over Ethernet or Wi-Fi. A router must already provide a FoxNet Receiver or a documented, vendor-supported extension mechanism; an ordinary LAN connection alone cannot install software on a router.

The protocol and security architecture are documented in [FNLI_FNTP_SPEC.md](FNLI_FNTP_SPEC.md). This is a specification only: the current Studio build does not yet include USB auto-detection, LAN transfer, or a router receiver. FNP 1.0 remains metadata-only, so transferring an FNP 1.0 package cannot add executable router functionality.


## Drop-in Studio tab plugins

FoxNet Studio loads trusted Python tab extensions from the `tabs` folder beside the installed executable. When running from source, this is `foxnet-studio/tabs`.

A tab plugin is a `.py` file that declares `TAB_ID`, `TAB_TITLE`, and `create_tab(parent, app)`. The function builds its interface inside the supplied Tkinter frame. Restart Studio after adding or removing a plugin. Invalid plugins are skipped and reported. The built-in FNTP Receiver is in `tabs/fntp_receiver.py`.

**Trust warning:** tab plugins are Python programs and run with the same permissions as FoxNet Studio. Only add code from sources you trust. This extension folder is separate from `.fnp` packages: FNP 1.0 files remain metadata-only and are never executed as app extensions.


## Studio extensions (.py)

Add trusted Python extension files to the tabs folder beside FoxNet-Studio.exe and restart the app. When running from source, use foxnet-studio/tabs.

Each extension must define PLUGIN_ID and register(app). Inside register, add UI with app.add_extension_tab(unique_id, tab_title, build_ui) and/or app.add_extension_button(unique_id, button_label, callback). A tab builder has the signature build_ui(parent, app); a button callback takes no arguments. One extension can add tabs, buttons, or both. The FNTP Receiver extension demonstrates both.

IMPORTANT: .py extensions are executable Python and run with the same permissions as Studio. Only use extensions you trust. This system is separate from FNP: do not put .py extensions inside .fnp packages. FNP 1.0 files, validation and format rules are unchanged.
