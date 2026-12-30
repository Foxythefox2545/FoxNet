#!/usr/bin/env python3
"""FoxNet Router Plugin - universal, read-only router diagnostics.

This module uses only Python's standard library. It does not authenticate to
routers, enumerate LAN devices, or modify router configuration.
"""
from __future__ import annotations

import argparse
import ipaddress
import json
import platform
import re
import socket
import subprocess
import sys
import urllib.error
import urllib.request
import webbrowser
from typing import Any


def _run(command: list[str]) -> str:
    try:
        return subprocess.check_output(
            command, text=True, errors="replace", stderr=subprocess.DEVNULL,
            timeout=5
        )
    except (OSError, subprocess.SubprocessError):
        return ""


def network_info() -> dict[str, Any]:
    result: dict[str, Any] = {
        "hostname": socket.gethostname(),
        "platform": platform.platform(),
        "local_ipv4": [],
        "gateway": None,
        "dns_servers": [],
        "mode": "read-only",
    }

    try:
        for item in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            address = item[4][0]
            if not address.startswith("127.") and address not in result["local_ipv4"]:
                result["local_ipv4"].append(address)
    except OSError:
        pass

    system = platform.system().lower()
    if system == "windows":
        output = _run(["ipconfig", "/all"])
        gateways: list[str] = []
        dns: list[str] = []
        in_dns = False
        for line in output.splitlines():
            if re.search(r"default gateway", line, re.I):
                in_dns = False
                value = line.split(":", 1)[-1].strip()
                if value:
                    gateways.extend(re.findall(r"(?:\d{1,3}\.){3}\d{1,3}", value))
            elif re.search(r"DNS servers", line, re.I):
                in_dns = True
                value = line.split(":", 1)[-1].strip()
                dns.extend(re.findall(r"(?:\d{1,3}\.){3}\d{1,3}", value))
            elif in_dns:
                value = line.strip()
                match = re.fullmatch(r"(?:\d{1,3}\.){3}\d{1,3}", value)
                if match:
                    dns.append(value)
                elif value:
                    in_dns = False
        result["gateway"] = next((g for g in gateways if _valid_ip(g)), None)
        result["dns_servers"] = sorted(set(d for d in dns if _valid_ip(d)))
    elif system == "linux":
        output = _run(["ip", "route", "show", "default"])
        match = re.search(r"\bvia\s+(\S+)", output)
        if match and _valid_ip(match.group(1)):
            result["gateway"] = match.group(1)
        resolv = _run(["cat", "/etc/resolv.conf"])
        result["dns_servers"] = re.findall(r"^nameserver\s+(\S+)", resolv, re.M)
    elif system == "darwin":
        output = _run(["route", "-n", "get", "default"])
        match = re.search(r"gateway:\s*(\S+)", output)
        if match and _valid_ip(match.group(1)):
            result["gateway"] = match.group(1)
        dns = _run(["scutil", "--dns"])
        result["dns_servers"] = sorted(set(re.findall(r"nameserver\[\d+\]\s*:\s*(\S+)", dns)))

    return result


def _valid_ip(value: str) -> bool:
    try:
        ipaddress.ip_address(value)
        return True
    except ValueError:
        return False


def _gateway_url(value: str, scheme: str = "http") -> str:
    value = value.strip()
    if "://" in value:
        scheme, value = value.split("://", 1)
    if not value or any(ch.isspace() for ch in value) or "/" in value:
        raise ValueError("Enter a gateway IP address or hostname, without a path.")
    try:
        ipaddress.ip_address(value)
    except ValueError:
        if not re.fullmatch(r"[A-Za-z0-9.-]+", value):
            raise ValueError("The gateway address is not valid.")
    if scheme not in ("http", "https"):
        raise ValueError("Only HTTP and HTTPS router pages are supported.")
    return f"{scheme}://{value}/"


def probe_gateway(address: str) -> dict[str, Any]:
    """Make one unauthenticated HTTP(S) request to the explicitly supplied gateway."""
    results = []
    for scheme in ("http", "https"):
        url = _gateway_url(address, scheme)
        request = urllib.request.Request(
            url, headers={"User-Agent": "FoxNet-Router-Plugin/0.1 (read-only)"}
        )
        try:
            with urllib.request.urlopen(request, timeout=3) as response:
                results.append({
                    "url": url,
                    "reachable": True,
                    "status": response.status,
                    "server": response.headers.get("Server", "Not disclosed"),
                })
        except urllib.error.HTTPError as exc:
            results.append({
                "url": url, "reachable": True, "status": exc.code,
                "server": exc.headers.get("Server", "Not disclosed"),
            })
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            results.append({"url": url, "reachable": False, "reason": str(exc)})
    return {"gateway": address, "checks": results}


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="foxnet-router",
        description="FoxNet Router Plugin - universal read-only network diagnostics."
    )
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("info", help="Show local IP, default gateway and DNS information")
    sub.add_parser("gateway", help="Print the detected default gateway")
    open_parser = sub.add_parser("open", help="Open a router login page in your browser")
    open_parser.add_argument("address", nargs="?", help="Gateway IP or hostname (defaults to detected gateway)")
    open_parser.add_argument("--https", action="store_true", help="Open using HTTPS")
    probe_parser = sub.add_parser("probe", help="Check HTTP/HTTPS reachability of one gateway")
    probe_parser.add_argument("address", nargs="?", help="Gateway IP or hostname (defaults to detected gateway)")
    sub.add_parser("version", help="Show plugin version")
    args = parser.parse_args()

    if args.command == "version":
        print("FoxNet Router Plugin 0.1.0")
        return 0

    info = network_info()
    if args.command == "info":
        print(json.dumps(info, indent=2))
    elif args.command == "gateway":
        print(info["gateway"] or "No default gateway detected")
        return 0 if info["gateway"] else 1
    elif args.command == "open":
        address = args.address or info["gateway"]
        if not address:
            print("No gateway detected. Supply an address: foxnet-router open 192.168.1.1", file=sys.stderr)
            return 2
        try:
            url = _gateway_url(address, "https" if args.https else "http")
        except ValueError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 2
        print(f"Opening {url}")
        webbrowser.open(url)
    elif args.command == "probe":
        address = args.address or info["gateway"]
        if not address:
            print("No gateway detected. Supply an address.", file=sys.stderr)
            return 2
        try:
            print(json.dumps(probe_gateway(address), indent=2))
        except ValueError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
