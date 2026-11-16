"""Local network addresses for the join link / QR (bonus BF-03).

Only this computer's own interface list is read; nothing is sent to any outside address.
A QR code is offered only for a private, non-loopback IPv4 address that a phone on the same
network could reach.
"""
from __future__ import annotations

import ipaddress
import socket


def is_lan_address(address: str) -> bool:
    try:
        ip = ipaddress.ip_address(address)
    except ValueError:
        return False
    return ip.version == 4 and ip.is_private and not ip.is_loopback and not ip.is_link_local


def lan_addresses() -> list[str]:
    try:
        infos = socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET)
    except OSError:
        return []
    found: list[str] = []
    for info in infos:
        address = info[4][0]
        if is_lan_address(address) and address not in found:
            found.append(address)
    return found


def is_loopback_host(host: str) -> bool:
    """`host` without the port. localhost, 127.0.0.0/8 and ::1 count as loopback."""
    name = host.strip("[]").lower()
    if name == "localhost":
        return True
    try:
        return ipaddress.ip_address(name).is_loopback
    except ValueError:
        return False


def split_host(host_header: str) -> str:
    """The host part of a Host header, for both name:port and [ipv6]:port."""
    if host_header.startswith("["):
        return host_header[1:].split("]", 1)[0]
    if host_header.count(":") > 1:
        return host_header
    return host_header.rsplit(":", 1)[0] if ":" in host_header else host_header
