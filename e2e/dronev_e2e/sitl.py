"""PX4 SITL + Gazebo (GUI açık) + Micro XRCE-DDS Agent oturumu.

Çekirdek koruma (CLAUDE.md): PX4 kaynakları, dünyalar ve parametre dosyaları değiştirilmez; yalnızca
ortam değişkenleri ve çalışma zamanı komutları kullanılır. Ortam meşgulse (başka PX4/gz süreci veya
aynı portta Agent) oturum açılmaz: `EnvironmentBusy`. Kapanışta yalnızca bu oturumun başlattığı
süreç grupları durdurulur; başka hiçbir süreç öldürülmez.
"""

from __future__ import annotations

import os
import signal
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path


class EnvironmentBusy(RuntimeError):
    pass


class SitlStartError(RuntimeError):
    pass


def _pgrep(pattern: str) -> list[int]:
    p = subprocess.run(["pgrep", "-f", pattern], capture_output=True, text=True, check=False)
    return [int(x) for x in p.stdout.split()]


@dataclass
class SitlConfig:
    px4_dir: Path
    sim_model: str  # PX4_SIM_MODEL, ör. gz_x500 veya gz_holybro_x500_v2_lipo_4s_5000
    airframe: int  # PX4_SYS_AUTOSTART
    run_dir: Path
    backend: str = "gz"  # "gz" (Gazebo Harmonic) veya "sih" (yalnız bulut ön denemesi; Gazebo yok)
    world: str = "default"
    gui: bool = True
    domain_id: int = 0
    xrce_port: int = 8888
    render_engine: str = "ogre"  # CLAUDE.md: VirGL'de ogre2 çöküyor
    display: str = ":0"
    ready_timeout_s: float = 150.0
    extra_env: dict = field(default_factory=dict)
    # PX4 rcS PX4_PARAM_<AD> mekanizması. NAV_DLL_ACT=0: x500 ve drone-v airframe'leri 2 (GCS kaybında RTL) ayarlar;
    # GCS yokken "Preflight Fail: No connection to the GCS" ile arm/hazır olma engellenir (VM koşusu A, 2026-12-19).
    # Kabul betikleriyle aynı ayar; değer rootfs/parameters.bson'a yazılır, airframe değişince sıfırlanır.
    px4_params: dict = field(default_factory=lambda: {"NAV_DLL_ACT": 0})

    @property
    def model_name(self) -> str:
        """PX4'ün Gazebo'da oluşturduğu model adı: <PX4_SIM_MODEL 'gz_' öneksiz>_<instance>."""
        base = self.sim_model.removeprefix("gz_")
        return f"{base}_0"


class SitlSession:
    def __init__(self, cfg: SitlConfig):
        self.cfg = cfg
        self.procs: dict[str, subprocess.Popen] = {}
        self.logs: dict[str, Path] = {}
        self.t_start = 0.0
        self.t_ready = 0.0
        self.events: list[tuple[float, str]] = []

    # ---- yardımcılar -------------------------------------------------------------------------
    def check_idle(self):
        busy = []
        for pat in ("bin/px4", "gz sim", "gz-sim", f"MicroXRCEAgent udp4 -p {self.cfg.xrce_port}"):
            pids = [p for p in _pgrep(pat) if p != os.getpid()]
            if pids:
                busy.append(f"{pat}: {pids}")
        if busy:
            raise EnvironmentBusy("Ortam meşgul, oturum açılmadı (süreçlere dokunulmadı): " + "; ".join(busy))

    def _spawn(self, name: str, cmd: list[str], env: dict, cwd: Path | None = None, stdin=None):
        log = self.cfg.run_dir / f"{name}.log"
        self.logs[name] = log
        fh = open(log, "w")  # noqa: SIM115 - süreç ömrü boyunca açık kalır
        p = subprocess.Popen(
            cmd, cwd=cwd, env=env, stdout=fh, stderr=subprocess.STDOUT, stdin=stdin, start_new_session=True
        )
        self.procs[name] = p
        self.events.append((time.time(), f"start {name} pid={p.pid}"))
        return p

    def base_env(self) -> dict:
        c = self.cfg
        env = dict(os.environ)
        env.update(
            {
                "PX4_SYS_AUTOSTART": str(c.airframe),
                "ROS_DOMAIN_ID": str(c.domain_id),  # rcS: UXRCE_DDS_DOM_ID = ROS_DOMAIN_ID
                "PX4_UXRCE_DDS_PORT": str(c.xrce_port),
            }
        )
        if c.backend == "gz":
            env.update(
                {
                    "PX4_SIM_MODEL": c.sim_model,
                    "PX4_GZ_WORLD": c.world,
                    "PX4_GZ_SIM_RENDER_ENGINE": c.render_engine,
                    "HEADLESS": "1",  # sunucu PX4 ile, GUI ayrı süreçte (kabul betikleriyle aynı düzen)
                    "GZ_IP": "127.0.0.1",
                    "GZ_SIM_SERVER_CONFIG_PATH": str(c.px4_dir / "Tools/simulation/gz/server.config"),
                    "MESA_GL_VERSION_OVERRIDE": "3.3",
                    "MESA_GLSL_VERSION_OVERRIDE": "330",
                    "DISPLAY": c.display,
                }
            )
            xauth = Path.home() / ".Xauthority"
            if xauth.exists():
                env["XAUTHORITY"] = str(xauth)
        else:
            env.update({"PX4_SIMULATOR": "sihsim", "PX4_SIM_MODEL": c.sim_model})
        env.update({f"PX4_PARAM_{k}": str(v) for k, v in c.px4_params.items()})
        env.update({k: str(v) for k, v in c.extra_env.items()})
        return env

    # ---- yaşam döngüsü -----------------------------------------------------------------------
    def start(self):
        c = self.cfg
        c.run_dir.mkdir(parents=True, exist_ok=True)
        self.check_idle()
        env = self.base_env()
        self.t_start = time.time()
        self._spawn("xrce_agent", ["MicroXRCEAgent", "udp4", "-p", str(c.xrce_port), "-v", "4"], env)
        time.sleep(1.0)
        px4_bin = c.px4_dir / "build/px4_sitl_default/bin/px4"
        if not px4_bin.exists():
            raise SitlStartError(f"PX4 ikilisi yok: {px4_bin}")
        # stdin açık tutulur (PX4 kabuğu EOF'ta kapanır); kabul betiklerindeki `tail -f /dev/null |` eşdeğeri
        self._spawn("px4", [str(px4_bin)], env, cwd=c.px4_dir, stdin=subprocess.PIPE)
        if c.backend == "gz" and c.gui:
            # Sunucu ayağa kalkınca GUI bağlanır; iz yoksa kabul betikleri gibi sabit beklemeyle devam
            try:
                self._wait_log("px4", ("gz_bridge", "Gazebo world is ready", "Ready for takeoff"), 25)
            except SitlStartError:
                if self.procs["px4"].poll() is not None:
                    raise
            gui_env = dict(env)
            gui_env.pop("HEADLESS", None)
            self._spawn("gz_gui", ["gz", "sim", "-g", "--render-engine", c.render_engine], gui_env)
        self._wait_log("px4", ("Ready for takeoff",), c.ready_timeout_s)
        self.t_ready = time.time()
        self.events.append((self.t_ready, "px4 ready"))
        return self

    def _wait_log(self, name: str, needles: tuple[str, ...], timeout: float):
        t0 = time.time()
        log = self.logs[name]
        while time.time() - t0 < timeout:
            p = self.procs[name]
            if p.poll() is not None:
                raise SitlStartError(f"{name} erken çıktı (kod {p.returncode}); log: {log}")
            txt = log.read_text(errors="replace") if log.exists() else ""
            if any(n in txt for n in needles):
                return
            time.sleep(0.5)
        raise SitlStartError(f"{name} {timeout:.0f} s içinde hazır olmadı ({needles}); log: {log}")

    def px4_log_contains(self, needle: str) -> bool:
        log = self.logs.get("px4")
        return bool(log and log.exists() and needle in log.read_text(errors="replace"))

    def px4_log_count(self, needle: str) -> int:
        log = self.logs.get("px4")
        return log.read_text(errors="replace").count(needle) if log and log.exists() else 0

    def px4_command(self, args: list[str], timeout: float = 10) -> str:
        """Çalışan PX4'e istemci komutu (ör. `mavlink status`). Kalıcı parametre yazmaz."""
        client = self.cfg.px4_dir / "build/px4_sitl_default/bin" / f"px4-{args[0]}"
        log = self.logs.get("px4")
        pos = log.stat().st_size if log and log.exists() else 0
        p = subprocess.run(
            [str(client), *args[1:]], capture_output=True, text=True, timeout=timeout, check=False,
            cwd=self.cfg.px4_dir / "build/px4_sitl_default/rootfs",
        )
        out = (p.stdout + p.stderr).strip()
        if not out and log and log.exists():
            # VM'deki kurulumda istemci çıktısı sunucunun stdout'una (px4.log) düşüyor: yeni eklenen kısmı oku
            time.sleep(1.0)
            with open(log, "rb") as fh:
                fh.seek(pos)
                out = fh.read().decode(errors="replace").strip()
        return out

    def own_pids(self) -> list[int]:
        try:
            import psutil
        except ImportError:
            return [p.pid for p in self.procs.values() if p.poll() is None]
        pgids = {p.pid for p in self.procs.values()}
        out = []
        for pr in psutil.process_iter(["pid"]):
            try:
                if os.getpgid(pr.pid) in pgids:
                    out.append(pr.pid)
            except (ProcessLookupError, PermissionError):
                continue
        return out

    def stop(self):
        # Ters sırada: GUI, PX4 (+ onun başlattığı gz sunucusu, aynı süreç grubu), Agent
        for name in ("gz_gui", "px4", "xrce_agent"):
            p = self.procs.get(name)
            if not p or p.poll() is not None:
                continue
            try:
                if name == "px4" and p.stdin:
                    try:
                        p.stdin.write(b"shutdown\n")
                        p.stdin.flush()
                    except (BrokenPipeError, OSError):
                        pass
                    try:
                        p.wait(8)
                    except subprocess.TimeoutExpired:
                        pass
                os.killpg(p.pid, signal.SIGTERM)
                try:
                    p.wait(10)
                except subprocess.TimeoutExpired:
                    os.killpg(p.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            self.events.append((time.time(), f"stop {name}"))
        # PX4'ün başlattığı gz sunucusu aynı süreç grubundadır; artık kalan var mı?
        time.sleep(1.0)
        leftovers = []
        for p in self.procs.values():
            try:
                os.killpg(p.pid, 0)
                leftovers.append(p.pid)
                os.killpg(p.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        return leftovers

    def __enter__(self):
        return self.start()

    def __exit__(self, *exc):
        self.stop()
        return False
