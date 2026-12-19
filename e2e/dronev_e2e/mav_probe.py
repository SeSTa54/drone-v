"""Pasif MAVLink dinleyici (pymavlink). PX4 SITL GCS akışı 127.0.0.1:14550'ye gider.

Hiç mesaj göndermez (heartbeat dahil): PX4'ün GCS bağlantı durumunu ve failsafe davranışını
etkilememek için. Barometre ROS 2'ye uXRCE-DDS ile çıkmadığından (dds_topics.yaml'da yok) barometre
verisi buradan SCALED_PRESSURE ile ek kanıt olarak okunur; bu bir ROS 2 testi yerine geçmez.
"""

from __future__ import annotations

import threading
import time
from collections import Counter


class MavlinkListener(threading.Thread):
    def __init__(self, url: str = "udpin:127.0.0.1:14550"):
        super().__init__(daemon=True)
        self.url = url
        self.counts: Counter = Counter()
        self.first: dict[str, float] = {}
        self.last: dict[str, float] = {}
        self.pressure: list[tuple[float, float, float]] = []  # (wall, press_abs_hPa, temp_C)
        self.heartbeat_sys: set[int] = set()
        self.error = ""
        self._halt = threading.Event()

    def run(self):
        try:
            from pymavlink import mavutil

            conn = mavutil.mavlink_connection(self.url, source_system=250)
        except Exception as e:  # noqa: BLE001
            self.error = f"{type(e).__name__}: {e}"
            return
        while not self._halt.is_set():
            m = conn.recv_match(blocking=True, timeout=0.5)
            if m is None:
                continue
            t = m.get_type()
            if t == "BAD_DATA":
                continue
            now = time.time()
            self.counts[t] += 1
            self.first.setdefault(t, now)
            self.last[t] = now
            if t == "HEARTBEAT":
                self.heartbeat_sys.add(m.get_srcSystem())
            elif t == "SCALED_PRESSURE":
                self.pressure.append((now, float(m.press_abs), float(m.temperature) / 100.0))
        conn.close()

    def stop(self):
        self._halt.set()
        self.join(timeout=3)

    def rate(self, msg_type: str) -> float:
        n = self.counts.get(msg_type, 0)
        if n < 2:
            return 0.0
        span = self.last[msg_type] - self.first[msg_type]
        return (n - 1) / span if span > 0 else 0.0

    def mean_pressure(self, t0: float, t1: float) -> float | None:
        v = [p for (t, p, _) in self.pressure if t0 <= t <= t1]
        return sum(v) / len(v) if v else None
