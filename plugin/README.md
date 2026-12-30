# FoxNet Router Plugin

Universal command-line router diagnostics for FoxNet. Version 0.1.0.

## Compatibility

The plugin is manufacturer-neutral: it detects the computer's default gateway and local network settings using the operating system. It can open or make a single unauthenticated HTTP/HTTPS reachability check against a gateway you specify. This works without knowing whether the router is MCI, Irancell, Huawei, TP-Link, ZTE, or another brand.

**Important:** this is not full management support for every router. Router APIs and status pages differ by manufacturer and firmware. The initial release does not log in to routers or claim to read model-specific settings.

## Requirements

- Python 3.10+ (no third-party packages)
- Windows 10/11, Linux, or macOS

## Run from the repository root

```powershell
python plugin/foxnet_router.py info
python plugin/foxnet_router.py gateway
python plugin/foxnet_router.py open
python plugin/foxnet_router.py open 192.168.1.1 --https
python plugin/foxnet_router.py probe
python plugin/foxnet_router.py version
```

On Windows, the plugin reads `ipconfig /all`. On Linux and macOS it uses standard system network commands and resolver configuration.

## Commands

| Command | Purpose |
| --- | --- |
| `info` | Show hostname, local IPv4 addresses, gateway and DNS |
| `gateway` | Print the detected default gateway |
| `open [address]` | Open the normal router login page |
| `probe [address]` | Make one unauthenticated HTTP and HTTPS reachability check |
| `version` | Show plugin version |

## Safety and privacy

- Read-only diagnostics only.
- No router password collection or storage.
- No login attempts, device enumeration, port scanning, or configuration changes.
- Only probe the gateway detected on the computer or an address explicitly supplied by the operator.
- Use only on networks you are authorized to manage.

## Future adapter interface

Manufacturer-specific adapters may be added later for documented, authorized read-only status APIs. Unsupported routers will continue to receive generic gateway and connectivity diagnostics.
