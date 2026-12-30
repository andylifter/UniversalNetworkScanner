"""Разбор пользовательского ввода в список IP-адресов."""

import re
import ipaddress
from settings import MAX_TARGETS


def parse_targets(text):
    """CIDR / диапазон / одиночный IP / список → [ipaddress.*].

    Поддерживает:
      • одиночный IP:  192.168.1.1
      • CIDR:          192.168.1.0/24
      • диапазон:      192.168.3.10 - 192.168.3.50
      • несколько целей через запятую или перенос строки
    """
    text = text.strip()
    if not text:
        raise ValueError("Введите адреса для проверки")

    targets = []
    seen = set()

    def add(ip_obj):
        s = str(ip_obj)
        if s not in seen:
            seen.add(s)
            targets.append(ip_obj)

    for part in re.split(r'[,\n]+', text):
        part = part.strip()
        if not part:
            continue

        if '/' in part:
            _parse_cidr(part, add)
            continue

        if '-' in part:
            _parse_range(part, add)
            continue

        try:
            add(ipaddress.ip_address(part))
        except ValueError:
            raise ValueError(f"Неверный адрес: {part}")

    if not targets:
        raise ValueError("Не найдено ни одного адреса")
    return targets


def _parse_cidr(part, add):
    try:
        net = ipaddress.ip_network(part, strict=False)
    except ValueError as e:
        raise ValueError(f"Неверный CIDR: {part} ({e})")

    if net.num_addresses > MAX_TARGETS:
        raise ValueError(
            f"Слишком большой диапазон: {net.num_addresses} адресов "
            f"(максимум {MAX_TARGETS})"
        )
    for ip in net.hosts():
        add(ip)


def _parse_range(part, add):
    pieces = re.split(r'\s*-\s*', part, maxsplit=1)
    if len(pieces) != 2:
        raise ValueError(f"Неверный диапазон: {part}")

    try:
        start = ipaddress.ip_address(pieces[0].strip())
        end   = ipaddress.ip_address(pieces[1].strip())
    except ValueError as e:
        raise ValueError(f"Неверный диапазон: {part} ({e})")

    if start.version != end.version:
        raise ValueError(f"Разные версии IP в диапазоне: {part}")
    if int(start) > int(end):
        raise ValueError(f"Начало диапазона больше конца: {part}")

    size = int(end) - int(start) + 1
    if size > MAX_TARGETS:
        raise ValueError(
            f"Слишком большой диапазон: {size} адресов "
            f"(максимум {MAX_TARGETS})"
        )

    cls = (ipaddress.IPv4Address if start.version == 4
           else ipaddress.IPv6Address)
    for n in range(int(start), int(end) + 1):
        add(cls(n))