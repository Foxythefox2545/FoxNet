# FoxNet

FoxNet is a lightweight, read-only network information dashboard with a browser edition and a Windows desktop edition.

## Editions
- **Web:** open `web/index.html` in a browser, or publish the `web/` folder with GitHub Pages.
- **Windows:** run `python desktop/foxnet.py` on Windows 10/11. GitHub Actions builds a portable executable.

## Features
- Public IP lookup (requires internet access)
- Local IPv4, default gateway and DNS information in the Windows edition
- Basic internet connectivity check
- Open the router's normal administration login page
- No router credentials are collected or stored; no router settings are changed

## Important browser limitations
Browsers intentionally restrict access to local network details. The web edition therefore asks for the router/gateway address when needed and cannot reliably enumerate LAN devices. Use the Windows edition for local IP and gateway details.

## Windows
Install Python 3.10+ and run:
```powershell
py -3 desktop/foxnet.py
```
To build locally:
```powershell
py -3 -m pip install pyinstaller
py -3 -m PyInstaller --onefile --windowed --name FoxNet desktop/foxnet.py
```
The executable is written to `dist/FoxNet.exe`.

## GitHub Pages
In repository Settings → Pages, choose **Deploy from a branch**, select `main` and `/web`. The workflow also publishes the web edition to Pages when Pages is enabled for the repository.

## Safety
FoxNet is a read-only diagnostic tool. It does not scan for vulnerabilities, bypass authentication, disconnect devices, or modify router configuration. Only use it on networks you are authorized to administer.
