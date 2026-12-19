"""Ortam envanteri: sürümler ve yapılandırma. Kişisel yollar `~` ile maskelenir (CLAUDE.md gizlilik)."""

from __future__ import annotations

import os
import platform
import re
import shutil
import subprocess
from pathlib import Path


def _mask(s: str) -> str:
    home = str(Path.home())
    s = s.replace(home, "~")
    # IPv4 adreslerini maskele (127.0.0.1 hariç)
    return re.sub(r"\b(?!127\.0\.0\.1\b)(\d{1,3}\.){3}\d{1,3}\b", "<ip>", s)


def _run(cmd: list[str], cwd: Path | None = None, timeout: float = 20) -> str:
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, check=False)
        return _mask((p.stdout or p.stderr).strip())
    except (OSError, subprocess.TimeoutExpired) as e:
        return f"HATA: {type(e).__name__}"


def _first_line(s: str) -> str:
    return s.splitlines()[0] if s else ""


def collect(px4_dir: Path | None = None, px4_msgs_share: Path | None = None) -> dict:
    env: dict = {
        "host": {
            "machine": platform.machine(),
            "kernel": platform.release(),
            "os": _first_line(_run(["lsb_release", "-ds"])) if shutil.which("lsb_release") else platform.platform(),
            "cpu_count": os.cpu_count(),
            "python": platform.python_version(),
        },
        "ros": {
            "ROS_DISTRO": os.environ.get("ROS_DISTRO", ""),
            "RMW_IMPLEMENTATION": os.environ.get("RMW_IMPLEMENTATION", "") or "(varsayılan: rmw_fastrtps_cpp)",
            "ROS_DOMAIN_ID": os.environ.get("ROS_DOMAIN_ID", "") or "(ayarsız: 0)",
            "ROS_AUTOMATIC_DISCOVERY_RANGE": os.environ.get("ROS_AUTOMATIC_DISCOVERY_RANGE", ""),
        },
    }
    try:
        import psutil

        env["host"]["ram_total_gb"] = round(psutil.virtual_memory().total / 2**30, 2)
        env["host"]["psutil"] = psutil.__version__
    except ImportError:
        pass
    try:
        import numpy

        env["host"]["numpy"] = numpy.__version__
    except ImportError:
        pass
    try:
        from importlib.metadata import version

        env["ros"]["rclpy"] = version("rclpy")
    except Exception:  # noqa: BLE001 - rclpy metadata'sı olmayabilir
        env["ros"]["rclpy"] = "bulunamadı" if not _has("rclpy") else "kurulu (sürüm okunamadı)"
    if shutil.which("dpkg-query"):
        for pkg in ("ros-jazzy-rclpy", "ros-jazzy-rmw-fastrtps-cpp", "gz-harmonic", "libgz-sim8"):
            env["ros" if pkg.startswith("ros-") else "gazebo"] = env.get(
                "ros" if pkg.startswith("ros-") else "gazebo", {}
            ) | {pkg: _run(["dpkg-query", "-W", "-f=${Version}", pkg])}
    if shutil.which("gz"):
        env.setdefault("gazebo", {})["gz_sim"] = _first_line(_run(["gz", "sim", "--versions"]))
    agent = shutil.which("MicroXRCEAgent")
    env["xrce_agent"] = {"path": _mask(agent or "bulunamadı")}
    if px4_dir:
        px4_dir = Path(px4_dir).expanduser()
        env["px4"] = {
            "dir": _mask(str(px4_dir)),
            "describe": _run(["git", "describe", "--tags", "--always"], cwd=px4_dir),
            "commit": _run(["git", "log", "-1", "--format=%H %ci"], cwd=px4_dir),
            "binary": (px4_dir / "build/px4_sitl_default/bin/px4").exists(),
        }
    if px4_msgs_share:
        root = Path(px4_msgs_share).expanduser()
        src = _find_px4_msgs_src(root)
        env["px4_msgs"] = {
            "share": _mask(str(root)),
            "msg_count": len(list((root / "msg").glob("*.msg"))) if (root / "msg").is_dir() else 0,
        }
        if src:
            env["px4_msgs"]["source_commit"] = _run(["git", "log", "-1", "--format=%H %ci"], cwd=src)
            env["px4_msgs"]["source_branch"] = _run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=src)
    return env


def _has(mod: str) -> bool:
    import importlib.util

    return importlib.util.find_spec(mod) is not None


def _find_px4_msgs_src(share: Path) -> Path | None:
    # <ws>/install/px4_msgs/share/px4_msgs -> <ws>/src/px4_msgs
    try:
        ws = share.parents[3]
    except IndexError:
        return None
    cand = ws / "src" / "px4_msgs"
    return cand if (cand / ".git").exists() else None


def find_px4_msgs_share() -> Path | None:
    for p in os.environ.get("AMENT_PREFIX_PATH", "").split(os.pathsep):
        cand = Path(p) / "share" / "px4_msgs"
        if (cand / "msg").is_dir():
            return cand
    return None
