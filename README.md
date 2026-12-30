# FoxNet

FoxNet is a lightweight network information dashboard with browser and Windows editions.

## Components
- **FoxNet Web:** `web/`, published with GitHub Pages.
- **FoxNet Windows:** native desktop dashboard in `desktop/`.
- **FoxNet Router Plugin:** command-line router diagnostics in `plugin/`.
- **FoxNet Local Connector:** loopback-only, read-only local API in `connector/`.

## Local Connector (first release)

Run on Windows from the repository root:

```powershell
py -3 connector/foxnet_connector.py
```

It listens only on `127.0.0.1:8765`. In another terminal, display the pairing token:

```powershell
py -3 connector/foxnet_connector.py --show-token
```

The token is stored in `%LOCALAPPDATA%\FoxNet\connector.token`. Keep it private.

Read-only API (Bearer token required except health):
- `GET http://127.0.0.1:8765/health`
- `GET http://127.0.0.1:8765/api/v1/network`
- `GET http://127.0.0.1:8765/api/v1/router/status`
- `GET http://127.0.0.1:8765/api/v1/plugins`

The connector does not log in to routers or change settings. It only reports local network information and basic gateway reachability. Plugin manifests are read as metadata; plugin code is not executed.

## Important limitations
Browser access to localhost varies by browser and security policy. The connector is the local foundation; the web pairing flow and desktop integration are subsequent steps. Router management capabilities require a supported, documented router interface and authorized access. Unsupported features must be shown as unavailable.

## Build
GitHub Actions builds the Windows desktop app, router CLI and connector as separate downloadable artifacts.
Only use FoxNet on networks you are authorized to administer.
