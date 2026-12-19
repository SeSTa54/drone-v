"""CPU/RAM örnekleyici (psutil) ve Gazebo RTF örnekleyici (gz-transport Python veya `gz topic`)."""

from __future__ import annotations

import json
import subprocess
import threading
import time
from collections import defaultdict

from .stats import summary


def _classify(cmdline: str, name: str) -> str:
    c = cmdline
    if "MicroXRCEAgent" in c:
        return "xrce_agent"
    if "bin/px4" in c and "px4-" not in name:
        return "px4"
    if "gz sim" in c or "gz-sim" in c or name.startswith("ruby"):
        return "gz_gui" if " -g" in c or "gui" in c else "gz_server"
    if "dronev_e2e" in c or "pytest" in c:
        return "test_runner"
    return "diger"


class ResourceSampler(threading.Thread):
    """Seçilen PID kümesinin (oturumun süreç grupları + bu süreç) CPU ve RSS'ini örnekler."""

    def __init__(self, pid_source, period_s: float = 1.0):
        super().__init__(daemon=True)
        self.pid_source = pid_source  # () -> list[int]
        self.period = period_s
        self.samples: list[dict] = []
        self._halt = threading.Event()

    def run(self):
        import os

        import psutil

        procs: dict[int, psutil.Process] = {}
        psutil.cpu_percent(None)
        while not self._halt.is_set():
            pids = set(self.pid_source()) | {os.getpid()}
            for pid in pids:
                if pid not in procs:
                    try:
                        procs[pid] = psutil.Process(pid)
                        procs[pid].cpu_percent(None)
                    except psutil.Error:
                        continue
            time.sleep(self.period)
            row: dict = {"t": time.time(), "sys_cpu_pct": psutil.cpu_percent(None)}
            vm = psutil.virtual_memory()
            row["sys_mem_used_gb"] = round((vm.total - vm.available) / 2**30, 3)
            row["sys_mem_avail_gb"] = round(vm.available / 2**30, 3)
            per = defaultdict(lambda: {"cpu_pct": 0.0, "rss_mb": 0.0})
            for pid, pr in list(procs.items()):
                try:
                    with pr.oneshot():
                        k = _classify(" ".join(pr.cmdline()), pr.name())
                        per[k]["cpu_pct"] += pr.cpu_percent(None)
                        per[k]["rss_mb"] += pr.memory_info().rss / 2**20
                except psutil.Error:
                    procs.pop(pid, None)
            row["proc"] = {k: {"cpu_pct": round(v["cpu_pct"], 1), "rss_mb": round(v["rss_mb"], 1)} for k, v in per.items()}
            self.samples.append(row)

    def stop(self):
        self._halt.set()
        self.join(timeout=5)

    def report(self, t0: float | None = None, t1: float | None = None) -> dict:
        rows = [r for r in self.samples if (t0 is None or r["t"] >= t0) and (t1 is None or r["t"] <= t1)]
        out = {
            "samples": len(rows),
            "sys_cpu_pct": summary(r["sys_cpu_pct"] for r in rows),
            "sys_mem_used_gb": summary(r["sys_mem_used_gb"] for r in rows),
            "sys_mem_avail_gb_min": min((r["sys_mem_avail_gb"] for r in rows), default=None),
            "per_component": {},
        }
        keys = {k for r in rows for k in r["proc"]}
        for k in sorted(keys):
            out["per_component"][k] = {
                "cpu_pct": summary(r["proc"].get(k, {}).get("cpu_pct") for r in rows if k in r["proc"]),
                "rss_mb": summary(r["proc"].get(k, {}).get("rss_mb") for r in rows if k in r["proc"]),
            }
        return out


class GzStatsSampler(threading.Thread):
    """/world/<w>/stats -> real_time_factor, sim_time. Önce gz-transport Python bağları denenir."""

    def __init__(self, world: str = "default", period_s: float = 1.0):
        super().__init__(daemon=True)
        self.topic = f"/world/{world}/stats"
        self.period = period_s
        self.samples: list[tuple[float, float, float]] = []  # (wall, rtf, sim_time_s)
        self._halt = threading.Event()
        self.backend = ""
        self.error = ""
        self.misses = 0

    def run(self):
        try:
            from gz.msgs10.world_stats_pb2 import WorldStatistics
            from gz.transport13 import Node

            node = Node()
            last = [0.0]

            def cb(msg):
                now = time.time()
                if now - last[0] >= self.period:
                    last[0] = now
                    st = msg.sim_time.sec + msg.sim_time.nsec * 1e-9
                    self.samples.append((now, msg.real_time_factor, st))

            if not node.subscribe(WorldStatistics, self.topic, cb):
                raise RuntimeError("abonelik başarısız")
            self.backend = "gz.transport13"
            while not self._halt.is_set():
                time.sleep(0.2)
            return
        except Exception as e:  # noqa: BLE001 - Python bağları yoksa CLI'ye düş
            self.error = f"python: {type(e).__name__}: {e}"
        self.backend = "gz topic CLI"
        while not self._halt.is_set():
            try:
                p = subprocess.run(
                    ["gz", "topic", "-e", "-t", self.topic, "-n", "1", "--json-output"],
                    capture_output=True, text=True, timeout=5, check=False,
                )
                d = json.loads(p.stdout.strip().splitlines()[-1])
                st = d.get("simTime", {})
                self.samples.append(
                    (time.time(), float(d.get("realTimeFactor", 0.0)), float(st.get("sec", 0)) + float(st.get("nsec", 0)) * 1e-9)
                )
            except Exception:  # noqa: BLE001 - tek örnek kaçarsa sonraki denenir
                self.misses += 1
            self._halt.wait(self.period)

    def stop(self):
        self._halt.set()
        self.join(timeout=8)

    def report(self, t0: float | None = None, t1: float | None = None) -> dict:
        rows = [s for s in self.samples if (t0 is None or s[0] >= t0) and (t1 is None or s[0] <= t1)]
        out = {"backend": self.backend, "rtf": summary(r[1] for r in rows)}
        if len(rows) >= 2 and rows[-1][0] > rows[0][0]:
            out["rtf_from_sim_time"] = round((rows[-1][2] - rows[0][2]) / (rows[-1][0] - rows[0][0]), 4)
        if self.error:
            out["note"] = self.error
        return out


class GzPoseProbe:
    """Gazebo yer gerçeği: /world/<w>/pose/info içinden model pozu (ENU, gövde FLU)."""

    def __init__(self, world: str, model: str):
        self.topic = f"/world/{world}/pose/info"
        self.model = model
        self.latest = None  # (wall, pos[3], q[w,x,y,z])
        self.backend = ""
        self.error = ""
        self.cb_errors = 0
        self.fallback_used = 0
        self._node = None

    def start(self) -> bool:
        try:
            # Pose_V içindeki Pose tipinin kaydı için açık içe aktarma (VM tarot_xs690 koşusunda
            # "No message class registered for 'gz.msgs.Pose'" görüldü)
            from gz.msgs10 import pose_pb2  # noqa: F401
            from gz.msgs10.pose_v_pb2 import Pose_V
            from gz.transport13 import Node

            self._node = Node()

            def cb(msg):
                try:
                    poses = list(msg.pose)
                except TypeError as e:
                    self.cb_errors += 1
                    self.error = f"{e} ({self.cb_errors} kez)"
                    return
                for p in poses:
                    if p.name == self.model:
                        self.latest = (
                            time.time(),
                            [p.position.x, p.position.y, p.position.z],
                            [p.orientation.w, p.orientation.x, p.orientation.y, p.orientation.z],
                        )
                        return

            ok = self._node.subscribe(Pose_V, self.topic, cb)
            self.backend = "gz.transport13" if ok else ""
            return ok
        except Exception:  # noqa: BLE001
            self.backend = "gz topic CLI"
            return True

    def get(self, timeout: float = 5.0):
        if self.backend == "gz.transport13":
            t0 = time.time()
            while time.time() - t0 < min(timeout, 2.0):
                if self.latest and time.time() - self.latest[0] < 1.0:
                    return self.latest
                time.sleep(0.05)
            # Python bağlarında aralıklı "No message class registered for 'gz.msgs.Pose'" hatası (VM katalog
            # koşuları: 23 koşuda 1–2 gövde): yer gerçeği `gz topic` CLI ile alınır
            self.fallback_used += 1
        return self._get_cli(timeout)

    def _get_cli(self, timeout: float):
        try:
            p = subprocess.run(
                ["gz", "topic", "-e", "-t", self.topic, "-n", "1", "--json-output"],
                capture_output=True, text=True, timeout=timeout, check=False,
            )
            d = json.loads(p.stdout.strip().splitlines()[-1])
            for pose in d.get("pose", []):
                if pose.get("name") == self.model:
                    pos = pose.get("position", {})
                    o = pose.get("orientation", {})
                    return (
                        time.time(),
                        [pos.get("x", 0.0), pos.get("y", 0.0), pos.get("z", 0.0)],
                        [o.get("w", 1.0), o.get("x", 0.0), o.get("y", 0.0), o.get("z", 0.0)],
                    )
        except Exception:  # noqa: BLE001
            return None
        return None
