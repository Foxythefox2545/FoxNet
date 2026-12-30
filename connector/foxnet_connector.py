#!/usr/bin/env python3
"""FoxNet Local Connector: loopback-only, authenticated, read-only local API."""
from __future__ import annotations

import argparse
import json
import os
import platform
import secrets
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

APP_DIR = Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "FoxNet"
TOKEN_FILE = APP_DIR / "connector.token"
PLUGIN_DIR = APP_DIR / "plugins"
VERSION = "0.1.0"
ALLOWED_ORIGINS = {
    "https://foxythefox2545.github.io",
    "http://localhost",
    "http://127.0.0.1",
}


def get_token() -> str:
    APP_DIR.mkdir(parents=True, exist_ok=True)
    if TOKEN_FILE.exists():
        token = TOKEN_FILE.read_text(encoding="utf-8").strip()
        if len(token) >= 40:
            return token
    token = secrets.token_urlsafe(36)
    TOKEN_FILE.write_text(token, encoding="utf-8")
    try:
        TOKEN_FILE.chmod(0o600)
    except OSError:
        pass
    return token


def command_output(args: list[str]) -> str:
    try:
        return subprocess.run(args, capture_output=True, text=True, timeout=4,
                              check=False, encoding="utf-8", errors="replace").stdout
    except (OSError, subprocess.SubprocessError):
        return ""


def local_ipv4() -> str | None:
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("192.0.2.1", 9))
        return sock.getsockname()[0]
    except OSError:
        return None
    finally:
        sock.close()


def default_gateway() -> str | None:
    system = platform.system()
    if system == "Windows":
        output = command_output(["route", "print", "-4"])
        for line in output.splitlines():
            parts = line.split()
            if len(parts) >= 3 and parts[0] == "0.0.0.0" and parts[1] == "0.0.0.0":
                if parts[2] != "On-link":
                    return parts[2]
    elif system == "Linux":
        output = command_output(["ip", "route", "show", "default"])
        for line in output.splitlines():
            parts = line.split()
            if len(parts) >= 3 and parts[0] == "default" and parts[1] == "via":
                return parts[2]
    elif system == "Darwin":
        output = command_output(["route", "-n", "get", "default"])
        for line in output.splitlines():
            parts = line.strip().split(":")
            if len(parts) == 2 and parts[0].strip() == "gateway":
                return parts[1].strip()
    return None


def dns_servers() -> list[str]:
    found: list[str] = []
    system = platform.system()
    if system == "Windows":
        output = command_output(["ipconfig", "/all"])
        for line in output.splitlines():
            if "DNS Servers" in line:
                value = line.split(":", 1)[-1].strip()
                if value and value not in found:
                    found.append(value)
    elif system == "Linux":
        try:
            for line in Path("/etc/resolv.conf").read_text(encoding="utf-8").splitlines():
                parts = line.split()
                if len(parts) >= 2 and parts[0] == "nameserver" and parts[1] not in found:
                    found.append(parts[1])
        except OSError:
            pass
    elif system == "Darwin":
        output = command_output(["scutil", "--dns"])
        for line in output.splitlines():
            if "nameserver[" in line and ":" in line:
                value = line.split(":", 1)[1].strip()
                if value and value not in found:
                    found.append(value)
    return found[:12]


def router_reachable(gateway: str | None) -> bool | None:
    if not gateway:
        return None
    try:
        with socket.create_connection((gateway, 80), timeout=1.5):
            return True
    except OSError:
        pass
    try:
        with socket.create_connection((gateway, 443), timeout=1.5):
            return True
    except OSError:
        return False


def discover_plugins() -> list[dict[str, Any]]:
    """Read metadata only. Plugin code is never imported or executed."""
    results: list[dict[str, Any]] = []
    if not PLUGIN_DIR.exists():
        return results
    for manifest in PLUGIN_DIR.glob("*/manifest.json"):
        try:
            data = json.loads(manifest.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                continue
            results.append({
                "id": str(data.get("id", manifest.parent.name))[:80],
                "name": str(data.get("name", manifest.parent.name))[:100],
                "version": str(data.get("version", "unknown"))[:40],
                "api_version": str(data.get("api_version", "unknown"))[:40],
                "capabilities": [str(x)[:80] for x in data.get("capabilities", [])
                                 if isinstance(x, str)][:40],
                "status": "metadata_only",
            })
        except (OSError, ValueError, TypeError):
            results.append({"id": manifest.parent.name, "status": "invalid_manifest"})
    return results


class Handler(BaseHTTPRequestHandler):
    server_version = "FoxNetConnector/" + VERSION
    token = ""

    def log_message(self, fmt: str, *args: Any) -> None:
        print("[FoxNet Connector] " + (fmt % args))

    def send_json(self, status: int, data: dict[str, Any]) -> None:
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        origin = self.headers.get("Origin", "")
        if origin in ALLOWED_ORIGINS:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")
            self.send_header("Access-Control-Allow-Headers", "Authorization, Content-Type")
            self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self) -> None:
        origin = self.headers.get("Origin", "")
        if origin not in ALLOWED_ORIGINS:
            self.send_json(403, {"error": "origin_not_allowed"})
            return
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", origin)
        self.send_header("Vary", "Origin")
        self.send_header("Access-Control-Allow-Headers", "Authorization, Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Max-Age", "300")
        self.end_headers()

    def do_GET(self) -> None:
        path = self.path.split("?", 1)[0]
        if path == "/health":
            self.send_json(200, {"ok": True, "service": "FoxNet Local Connector", "version": VERSION})
            return
        if self.headers.get("Authorization", "") != "Bearer " + self.token:
            self.send_json(401, {"error": "unauthorized", "hint": "Use the local connector pairing token."})
            return
        if path == "/api/v1/network":
            gateway = default_gateway()
            self.send_json(200, {
                "hostname": socket.gethostname(),
                "platform": platform.platform(),
                "local_ipv4": local_ipv4(),
                "default_gateway": gateway,
                "dns_servers": dns_servers(),
                "mode": "read_only",
            })
        elif path == "/api/v1/router/status":
            gateway = default_gateway()
            self.send_json(200, {
                "gateway": gateway,
                "reachable_on_http_or_https": router_reachable(gateway),
                "management_api": "not_detected",
                "mode": "read_only",
            })
        elif path == "/api/v1/plugins":
            self.send_json(200, {"plugins": discover_plugins(), "execution": "disabled"})
        else:
            self.send_json(404, {"error": "not_found"})

    def do_POST(self) -> None:
        self.send_json(405, {"error": "read_only_connector", "allowed_methods": ["GET", "OPTIONS"]})


def main() -> int:
    parser = argparse.ArgumentParser(description="FoxNet local read-only network connector")
    parser.add_argument("--host", default="127.0.0.1", help="Must remain loopback-only")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--show-token", action="store_true", help="Print the local pairing token and exit")
    args = parser.parse_args()
    if args.host not in ("127.0.0.1", "::1", "localhost"):
        parser.error("For safety, FoxNet Connector may only bind to loopback.")
    if not 1024 <= args.port <= 65535:
        parser.error("Port must be between 1024 and 65535.")
    token = get_token()
    if args.show_token:
        print(token)
        return 0
    Handler.token = token
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    server.daemon_threads = True
    print(f"FoxNet Local Connector {VERSION}")
    print(f"Listening on http://{args.host}:{args.port}")
    print(f"Pairing token file: {TOKEN_FILE}")
    print("Read-only mode. Press Ctrl+C to stop.")
    print("Use 'FoxNet-Connector.exe --show-token' to display the pairing token.")
    try:
        server.serve_forever(poll_interval=0.5)
    except KeyboardInterrupt:
        print("\nStopping FoxNet Connector...")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
