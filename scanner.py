"""Пинг и фоновый воркер."""

import re
import time
import platform
import ipaddress
import subprocess
from getmac import get_mac_address
from PyQt5.QtCore import QThread, pyqtSignal
from network_discovery import discover_local_networks
from concurrent.futures import ThreadPoolExecutor, as_completed
from settings import (PING_DEFAULT_TIMEOUT, PING_DEFAULT_WORKERS, PING_EXTRA_TIMEOUT)


def get_ping_command(ip, timeout):
    """Команда ping для текущей ОС. Поддерживает IPv4 и IPv6."""
    system = platform.system()
    ip_str = str(ip)
    is_v6 = ':' in ip_str

    if system == "Windows":
        cmd = ['ping', '-n', '1', '-w', str(timeout * 1000)]
        if is_v6:
            cmd.insert(1, '-6')
        return cmd + [ip_str]

    if system == "Darwin":
        if is_v6:
            return ['ping6', '-c', '1', '-W', str(timeout * 1000), ip_str]
        return ['ping', '-c', '1', '-W', str(timeout * 1000), ip_str]

    cmd = ['ping', '-c', '1', '-W', str(timeout)]
    if is_v6:
        cmd.insert(1, '-6')
    return cmd + [ip_str]


class PingWorker(QThread):
    """Параллельно пингует список адресов, шлёт сигналы в GUI."""

    result_ready = pyqtSignal(str, bool, int, str)   # ip, ok, returncode, mac
    progress     = pyqtSignal(int, int)              # done, total
    all_finished = pyqtSignal(int, int)              # available, done

    def __init__(self, targets, timeout=PING_DEFAULT_TIMEOUT,
                 max_workers=PING_DEFAULT_WORKERS):
        super().__init__()
        self.targets = list(targets)
        self.timeout = timeout
        self.max_workers = max_workers
        self._stop_requested = False
        # локальные подсети — один раз, для быстрой проверки IP
        self._local_nets = discover_local_networks()

    def stop(self):
        self._stop_requested = True

    @property
    def stopped(self):
        return self._stop_requested

    # ---------- проверка локальности ----------
    def _is_local_ip(self, ip):
        """True, если IP входит в одну из локальных подсетей (IPv4)."""
        try:
            addr = ipaddress.ip_address(str(ip))
        except ValueError:
            return False
        if addr.version != 4:
            return False
        return any(addr in net for net in self._local_nets)

    # ---------- MAC ----------
    def _get_mac_from_arp_cmd(self, ip):
        """Fallback: парсим ARP/neighbor-таблицу ОС."""
        system = platform.system()
        try:
            if system == "Windows":
                cmd = ['arp', '-a', str(ip)]
                pattern = r'([0-9A-Fa-f]{2}[-:]){5}[0-9A-Fa-f]{2}'
            elif system == "Darwin":
                cmd = ['arp', '-n', str(ip)]
                pattern = r'([0-9A-Fa-f]{2}[:]){5}[0-9A-Fa-f]{2}'
            else:
                cmd = ['ip', 'neigh', 'show', str(ip)]
                pattern = r'([0-9A-Fa-f]{2}[:]){5}[0-9A-Fa-f]{2}'

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=2,
                creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0),
            )
            if result.returncode != 0:
                return ""
            m = re.search(pattern, result.stdout or "")
            if m:
                return m.group(0).replace('-', ':').lower()
        except Exception:
            pass
        return ""

    def _get_mac(self, ip, attempts=3, delay=0.15):
        """MAC через ARP/neigh. Только для локальных IPv4."""
        if not self._is_local_ip(ip):
            return ""

        for _ in range(attempts):
            if self._stop_requested:
                return ""
            try:
                mac = get_mac_address(ip=str(ip), network_request=False)
                if mac:
                    return mac
            except Exception:
                pass
            mac = self._get_mac_from_arp_cmd(ip)
            if mac:
                return mac
            time.sleep(delay)
        return ""

    # ---------- ping ----------
    def ping_one(self, ip):
        if self._stop_requested:
            return None
        try:
            cmd = get_ping_command(ip, self.timeout)
            kwargs = dict(
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=self.timeout + PING_EXTRA_TIMEOUT,
            )
            if platform.system() == "Windows":
                kwargs['creationflags'] = getattr(
                    subprocess, 'CREATE_NO_WINDOW', 0
                )
            result = subprocess.run(cmd, **kwargs)
            ok = (result.returncode == 0)
            mac = self._get_mac(ip) if ok else ""
            return (str(ip), ok, result.returncode, mac)
        except subprocess.TimeoutExpired:
            return (str(ip), False, -2, "")
        except Exception:
            return (str(ip), False, -1, "")

    def run(self):
        total = len(self.targets)
        done = 0
        available = 0
        executor = ThreadPoolExecutor(max_workers=self.max_workers)

        try:
            futures = [executor.submit(self.ping_one, ip)
                       for ip in self.targets]

            for future in as_completed(futures):
                if self._stop_requested:
                    break
                try:
                    result = future.result()
                except Exception:
                    continue
                if result is None:
                    continue

                ip, ok, rc, mac = result
                done += 1
                if ok:
                    available += 1

                self.result_ready.emit(ip, ok, rc, mac)
                self.progress.emit(done, total)
        finally:
            try:
                executor.shutdown(wait=False, cancel_futures=True)
            except TypeError:
                executor.shutdown(wait=False)

        self.all_finished.emit(available, done)