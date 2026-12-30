# FoxNet Local Connector

Version 0.1.0 — local, read-only API for FoxNet Web and FoxNet Windows.

## Run on Windows

From the repository root:

```powershell
py -3 connector/foxnet_connector.py
```

The connector listens on `127.0.0.1:8765` only. It never binds to the LAN.
Use a second terminal to display the pairing token:

```powershell
py -3 connector/foxnet_connector.py --show-token
```

The token is stored in `%LOCALAPPDATA%\FoxNet\connector.token`. Keep it private.
The web dashboard will need the token in its future connector-pairing screen.

## API

All API endpoints except `/health` require:
`Authorization: Bearer <pairing-token>`

- `GET /health` — connector process health (no sensitive network data).
- `GET /api/v1/network` — hostname, platform, local IPv4, default gateway and DNS.
- `GET /api/v1/router/status` — default gateway and basic HTTP/HTTPS reachability.
- `GET /api/v1/plugins` — reads plugin manifests from
  `%LOCALAPPDATA%\FoxNet\plugins\*/manifest.json`.

Plugin manifests are metadata only. Version 0.1.0 does not import or execute plugin code.
Only the FoxNet GitHub Pages origin and localhost origins are CORS-allowed.

## Safety and limitations

- Read-only: only GET and OPTIONS are accepted; POST returns 405.
- Loopback-only: remote computers on the LAN cannot connect to this service.
- No router login, password collection, configuration changes, device blocking,
  port scanning, vulnerability testing, or automatic plugin code execution.
- A successful gateway TCP connection indicates reachability only, not that a
  router management API is available.
- Browser access to localhost can vary by browser and security policy. The
  connector API is the local foundation; the web pairing flow still needs
  integration and testing in supported browsers.
