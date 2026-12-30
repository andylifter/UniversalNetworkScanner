"""Обнаружение локальных и маршрутизируемых сетей."""
import re
import platform
import ipaddress
import subprocess
from settings import DISCOVERY_DEFAULT_PREFIX
from PyQt5.QtNetwork import QNetworkInterface


# ------------------------------------------------------------
#  Локальные сети (по сетевым интерфейсам)
# ------------------------------------------------------------
def discover_local_networks():
    """Возвращает список уникальных IPv4-подсетей (ipaddress.IPv4Network),
    настроенных на активных интерфейсах этого компьютера.
    """
    nets = []
    seen = set()

    for iface in QNetworkInterface.allInterfaces():
        if not (iface.flags() & QNetworkInterface.IsUp):
            continue
        if iface.flags() & QNetworkInterface.IsLoopBack:
            continue

        for entry in iface.addressEntries():
            addr = entry.ip().toString()
            if ':' in addr:
                continue  # IPv6 пропускаем

            netmask = entry.netmask().toString()
            try:
                prefix = ipaddress.IPv4Network(f"0.0.0.0/{netmask}").prefixlen
            except ValueError:
                prefix = DISCOVERY_DEFAULT_PREFIX

            try:
                net = ipaddress.IPv4Network(f"{addr}/{prefix}", strict=False)
            except ValueError:
                continue

            if net not in seen:
                seen.add(net)
                nets.append(net)

    nets.sort(key=lambda n: (int(n.network_address), n.prefixlen))
    return nets


# ------------------------------------------------------------
#  Маршрутизируемые сети (по таблице маршрутов ОС)
# ------------------------------------------------------------
def _decode(data: bytes) -> str:
    """Декодирует вывод консольной команды. На русской Windows
    `route print` отдаёт CP866; на Linux/macOS — UTF-8.
    """
    for enc in ('cp866', 'utf-8', 'cp1251'):
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            continue
    return data.decode('utf-8', errors='replace')


def _run(cmd):
    """Запускает команду и возвращает stdout как строку."""
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            timeout=5,
            creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0),
        )
        return _decode(result.stdout or b"")
    except Exception:
        return ""


def _parse_windows_routes():
    """Парсит вывод `route print` (Windows)."""
    text = _run(['route', 'print'])
    nets = set()

    for line in text.splitlines():
        m = re.match(
            r'^\s*(\d+\.\d+\.\d+\.\d+)\s+(\d+\.\d+\.\d+\.\d+)\s+',
            line,
        )
        if not m:
            continue
        addr, mask = m.group(1), m.group(2)
        try:
            net = ipaddress.IPv4Network(f"{addr}/{mask}", strict=False)
        except ValueError:
            continue
        nets.add(net)

    return nets


def _parse_linux_routes():
    """Парсит вывод `ip route show` (Linux)."""
    text = _run(['ip', 'route', 'show'])
    nets = set()

    for line in text.splitlines():
        m = re.search(r'(\d+\.\d+\.\d+\.\d+/\d+)', line)
        if not m:
            continue
        try:
            net = ipaddress.IPv4Network(m.group(1), strict=False)
        except ValueError:
            continue
        nets.add(net)

    return nets


def _parse_macos_routes():
    """Парсит вывод `netstat -rn` (macOS / BSD)."""
    text = _run(['netstat', '-rn'])
    nets = set()

    for line in text.splitlines():
        m = re.match(
            r'^\s*(\d+\.\d+\.\d+(?:\.\d+)?)/(\d+)\s+',
            line,
        )
        if not m:
            continue
        addr, prefix = m.group(1), m.group(2)
        try:
            net = ipaddress.IPv4Network(f"{addr}/{prefix}", strict=False)
        except ValueError:
            continue
        nets.add(net)

    return nets


def discover_routed_networks(local_nets=None):
    """Возвращает список IPv4-подсетей из таблицы маршрутов ОС,
    исключая default, loopback, multicast, link-local, /32
    и уже найденные локальные сети.
    """
    system = platform.system()
    if system == "Windows":
        raw = _parse_windows_routes()
    elif system == "Darwin":
        raw = _parse_macos_routes()
    else:
        raw = _parse_linux_routes()

    local_nets = set(local_nets or [])

    result = []
    for net in raw:
        if net.prefixlen >= 32:
            continue
        if net.prefixlen == 0:
            continue
        if net.is_loopback or net.is_multicast or net.is_link_local:
            continue
        if net in local_nets:
            continue
        result.append(net)

    result = sorted(set(result), key=lambda n: (int(n.network_address), n.prefixlen))
    return result