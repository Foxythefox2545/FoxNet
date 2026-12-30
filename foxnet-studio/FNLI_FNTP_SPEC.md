# FoxNet LAN Installer (FNLI) and Transfer Protocol (FNTP)

**Status:** Architecture specification / proposal  
**Protocol identifier:** FNTP  
**Initial protocol version:** 1  
**Purpose:** Transfer FoxNet Plugin Package (.fnp) files from FoxNet Studio to a compatible router over a local Ethernet or Wi-Fi network.

This document defines a safe transfer architecture. It does not claim that ordinary routers already support FoxNet installation.

## 1. Physical workflow

1. An operator inserts a USB drive into a Windows PC.
2. FoxNet Studio reads an operator-selected .fnp package from that drive.
3. The PC connects to the router's LAN, either by Ethernet or Wi-Fi.
4. Studio discovers a compatible FoxNet Router Receiver or lets the operator enter its address.
5. The receiver and Studio establish an authenticated, encrypted session.
6. Studio transfers the package; the receiver validates it independently.
7. The receiver reports whether the package was accepted, staged, or installed.

The USB drive is a transport source only. It is not plugged into the router.

## 2. Components

### FoxNet Studio / FNLI client

- Reads removable drives and lets the operator select a package.
- Validates the complete FNP archive locally before transfer.
- Discovers compatible receivers on the local network.
- Displays receiver identity, compatibility and requested action before transfer.
- Transfers only after explicit operator confirmation.
- Displays the receiver's final result.

### FoxNet Router Receiver

A separate component that must already be supported by the router's firmware or be installed through a documented, vendor-supported extension mechanism. It is responsible for:

- Advertising its presence and supported protocol/API versions.
- Authenticating the Studio client through an explicit pairing process.
- Receiving into a staging area, not directly into an active plugin directory.
- Validating the package independently, including its FNP version, size, file list and content hash.
- Enforcing its own allowlist and compatibility rules.
- Requiring local/operator confirmation before installation.
- Reporting a clear result and keeping an audit record.

A router without a compatible receiver or documented installation interface cannot receive or install FNP packages through this protocol.

## 3. Discovery

A receiver may advertise the DNS-SD service '_foxnet-installer._tcp.local' on the local network. The service record identifies the receiver's host, port and protocol version; it must not contain credentials or secrets.

Studio must also support manual entry of a receiver address for networks where multicast discovery is unavailable. Discovery is informational only: finding a device does not authorize a connection or installation.

Studio must not scan unrelated network ranges, probe arbitrary ports, or attempt default credentials. It should contact only a receiver discovered through the defined service or an address explicitly entered by the operator.

## 4. Session security

- Use TLS 1.3 or a later mutually supported secure TLS version.
- Pairing must be initiated on the router receiver and confirmed by the operator; a short-lived one-time code or equivalent out-of-band confirmation may bind the Studio client.
- Pairing codes must expire, be single-use, and be rate-limited.
- The receiver must authenticate its identity; Studio must show the identity and require confirmation when pairing.
- No router administrator password is transmitted as a substitute for pairing.
- A session is limited to the package transfer and status operations defined by this protocol.
- No unauthenticated upload, silent pairing, or automatic installation is permitted.

Implementations must not downgrade to plaintext transfer. If secure transport or identity verification is unavailable, the transfer must stop.

## 5. Transfer request

The client sends a package only after the receiver advertises compatible protocol and FNP support. The request includes:

- Protocol version.
- FNP format version and plugin API version.
- Package byte length.
- SHA-256 digest of the complete .fnp file.
- Plugin ID and version obtained from the validated manifest.

The receiver streams the package into a bounded temporary file, verifies the declared length and digest, and then performs full independent FNP validation. Client-side validation is not trusted as a substitute for receiver-side validation.

## 6. Receiver states

The receiver reports one of these states:

- 'ready' — paired and ready to accept a package.
- 'receiving' — receiving into temporary storage.
- 'validating' — checking the archive and compatibility.
- 'awaiting_approval' — package passed validation and needs operator approval.
- 'staged' — safely stored but not activated.
- 'installed' — installation completed using a supported router-side mechanism.
- 'rejected' — package or compatibility check failed.
- 'unsupported' — receiver cannot install this package or API version.

The client must not display 'installed' unless the receiver explicitly returns that state.

## 7. FNP 1.0 limitations

FNP 1.0 is metadata-only. Its packages contain no executable plugin code and define no actionable router operations. Therefore, transferring an FNP 1.0 package can only result in validated metadata being stored or staged by a compatible receiver. It does not add new router functionality.

A future executable plugin format would require a separately reviewed format/API version, cryptographic publisher signatures, capability enforcement, rollback/recovery behavior, and router-specific compatibility checks. It must not be enabled by interpreting FNP 1.0 metadata differently.

## 8. Compatibility and fallback

- Router support is capability-based, not based only on manufacturer or model name.
- A receiver reports supported FNTP versions, FNP versions, API versions, and installation capabilities.
- If no receiver is found, Studio reports that the router does not expose a compatible FoxNet installer. It must not guess endpoints or try undocumented upload forms.
- Routers that lack an installer may still be supported for ordinary documented read-only diagnostics or vendor-documented management APIs, independently of FNP transfer.

## 9. Safety requirements

- No firmware flashing is part of FNTP 1.0.
- No bypassing router authentication, exploiting vulnerabilities, or modifying undocumented firmware interfaces.
- No arbitrary command execution or shell access.
- No installation without explicit operator approval.
- Validate package size, archive paths, duplicate entries, file allowlists, manifest fields and content hash.
- Keep temporary files isolated and remove them after rejection or completed installation.
- Provide a clear failure reason without exposing credentials or sensitive router data.

## 10. Implementation status

This document remains the architecture specification. FoxNet Studio includes an FNTP v1 transfer-preparation stage. A receiver-side staging core has now been added: it accepts a byte stream supplied by a future authenticated transport, enforces the size limit, verifies SHA-256, independently validates FNP metadata, and stages the package without installing or executing it. It is not yet connected to a network listener or Studio client. USB auto-detection, receiver discovery, secure pairing, TLS transport, a router receiver, and router-side installation remain unimplemented. Router-side installation still requires compatible router software or a documented vendor-supported extension interface.
