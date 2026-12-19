"""ROS 2 + PX4 SITL + Gazebo uçtan uca testi (referans model). Ağır ve GUI açtığı için yalnızca
DRONEV_E2E=1 ile çalışır; aksi halde ATLANIR (geçti sayılmaz). VM'de:

    source /opt/ros/jazzy/setup.bash && source ~/ros2_ws/install/setup.bash
    DRONEV_E2E=1 DRONEV_E2E_MODEL=gz_x500 DRONEV_E2E_AIRFRAME=4001 python3 -m pytest -q -m ros2_sitl tests/e2e
"""

import importlib.util
import json
import os
import shutil
from pathlib import Path

import pytest

PX4 = Path(os.environ.get("DRONEV_PX4_DIR", "~/src/PX4-Autopilot")).expanduser()


def _neden_atla() -> str:
    if os.environ.get("DRONEV_E2E") != "1":
        return "DRONEV_E2E=1 verilmedi (ağır SITL testi isteğe bağlı)"
    if importlib.util.find_spec("rclpy") is None or importlib.util.find_spec("px4_msgs") is None:
        return "rclpy/px4_msgs yok (ROS 2 ortamı source edilmemiş)"
    if shutil.which("MicroXRCEAgent") is None:
        return "MicroXRCEAgent yok"
    if not (PX4 / "build/px4_sitl_default/bin/px4").exists():
        return f"PX4 SITL ikilisi yok: {PX4}"
    return ""


@pytest.mark.ros2_sitl
def test_uctan_uca_referans_model(tmp_path):
    neden = _neden_atla()
    if neden:
        pytest.skip(f"ATLANDI (geçti sayılmaz): {neden}")
    from dronev_e2e.__main__ import main

    out = Path(os.environ.get("DRONEV_E2E_OUT", tmp_path / "e2e"))
    rc = main([
        "run", "--px4", str(PX4), "--model", os.environ.get("DRONEV_E2E_MODEL", "gz_x500"),
        "--airframe", os.environ.get("DRONEV_E2E_AIRFRAME", "4001"), "--out", str(out),
    ] + (["--no-gui"] if os.environ.get("DRONEV_E2E_GUI", "1") == "0" else []))
    data = json.loads((out / "results.json").read_text())
    kalan = [f"{r['id']}: {r['actual'][:200]}" for r in data["results"] if r["status"] == "kaldi"]
    assert rc == 0 and not kalan, kalan
