"""EKF yaw sapması deneyi (yalnız simülasyon; T06c bulgusu).

Hipotez: Gazebo dünyasındaki sabit manyetik alan vektörü (default.sdf `<magnetic_field>`) ile PX4'ün dünya
manyetik modelinden (WMM tablosu) GPS konumuna göre aldığı sapma (declination) farklı. Araç yerde dururken
EKF yaw'ı yalnız manyetometreye dayanır; fark doğrudan yaw hatası olur. Uçuşta GPS hızıyla yaw gözlemlenebilir
olduğundan hata azalır (T06c deseni).

Deney: yerde N s boyunca (1) Gazebo yer gerçeği yaw'ı, (2) PX4 manyetometresi (MAVLink HIGHRES_IMU/SCALED_IMU,
PX4 gövde FRD), (3) EKF yaw'ı (ATTITUDE) ve (4) PX4'ün kullandığı sapma (EKF2_MAG_DECL) kaydedilir.
Simülasyonun 'gördüğü' sapma D_sim = ψ_gerçek − ψ_manyetik; beklenen EKF hatası = D_px4 − D_sim.
İkinci koşuda `--decl <derece>` ile EKF2_DECL_TYPE=2 ve EKF2_MAG_DECL=D_sim verilir: hipotez doğruysa hata ~0'a iner.
Not (PX4 v1.18 mag_control.cpp getMagDeclination): EKF2_MAG_DECL yalnız bit 1 (SAVE_GEO_DECL) açıkken
kullanılır; DECL_TYPE=0 sapmayı 0 yapar (parametre açıklaması aksini söylese de).
Parametreler yalnız çalışma zamanında (PX4_PARAM_*) verilir; PX4 kaynakları ve dünya dosyası değişmez.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import threading
import time
from pathlib import Path

import numpy as np

from . import frames
from .perf import GzPoseProbe
from .sitl import SitlConfig, SitlSession


class _Mav(threading.Thread):
    def __init__(self, url="udpin:127.0.0.1:14550"):
        super().__init__(daemon=True)
        self.url = url
        self.mag, self.mag_scaled, self.att = [], [], []
        self._halt = threading.Event()

    def run(self):
        from pymavlink import mavutil

        c = mavutil.mavlink_connection(self.url, source_system=250)
        while not self._halt.is_set():
            m = c.recv_match(blocking=True, timeout=0.5)
            if m is None:
                continue
            t = m.get_type()
            now = time.time()
            if t == "HIGHRES_IMU":
                self.mag.append((now, m.xmag, m.ymag, m.zmag))  # gauss
            elif t == "SCALED_IMU":
                self.mag_scaled.append((now, m.xmag / 1000.0, m.ymag / 1000.0, m.zmag / 1000.0))  # mgauss -> gauss
            elif t == "ATTITUDE":
                self.att.append((now, m.roll, m.pitch, m.yaw))

    def stop(self):
        self._halt.set()
        self.join(timeout=3)


def _tilt_comp_heading(mx, my, mz, roll, pitch) -> float:
    """FRD gövde manyetometresinden manyetik kuzeye göre yaw (rad), eğim düzeltmeli."""
    xh = mx * math.cos(pitch) + my * math.sin(roll) * math.sin(pitch) + mz * math.cos(roll) * math.sin(pitch)
    yh = my * math.cos(roll) - mz * math.sin(roll)
    return math.atan2(-yh, xh)


def _param(sess: SitlSession, name: str):
    out = sess.px4_command(["param", "show", name])
    m = re.search(rf"{name}\s*\[[^\]]*\]\s*:\s*([-0-9.eE+]+)", out) or re.search(rf"{name}.*?:\s*([-0-9.eE+]+)", out)
    return float(m.group(1)) if m else None


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="dronev_e2e.yaw_deney")
    ap.add_argument("--px4", default="~/src/PX4-Autopilot")
    ap.add_argument("--model", default="gz_x500")
    ap.add_argument("--airframe", type=int, default=4001)
    ap.add_argument("--out", required=True)
    ap.add_argument("--sure", type=float, default=30.0, help="yerde ölçüm süresi (s)")
    ap.add_argument("--decl", type=float, default=None, help="EKF2_DECL_TYPE=<--decl-type> ve EKF2_MAG_DECL=<derece>")
    ap.add_argument("--decl-type", type=int, default=2, help="bit0 geo kullan, bit1 EKF2_MAG_DECL kullan/kaydet")
    ap.add_argument("--decl-ani", type=float, default=None,
                    help="ölçümün ortasında `param set EKF2_MAG_DECL <derece>` (DECL_TYPE bit1 açık olmalı; v1.18 açılışta"
                         " MAG_DECL'i WMM ile bir kez ezer, sonra ezmez)")
    ap.add_argument("--no-gui", action="store_true")
    a = ap.parse_args(argv)
    params = {"NAV_DLL_ACT": 0}
    if a.decl is not None:
        params.update({"EKF2_DECL_TYPE": a.decl_type, "EKF2_MAG_DECL": a.decl})
    out = Path(a.out).expanduser()
    cfg = SitlConfig(px4_dir=Path(a.px4).expanduser(), sim_model=a.model, airframe=a.airframe, run_dir=out / "logs",
                     gui=not a.no_gui, px4_params=params)
    sess = SitlSession(cfg)
    sess.start()
    # GCS ("Normal") örneği HIGHRES_IMU akıtmıyor: 14550'ye giden örnekte akışı aç.
    for stream in ("HIGHRES_IMU", "SCALED_IMU"):
        sess.px4_command(["mavlink", "stream", "-u", "18570", "-s", stream, "-r", "20"])
    mav = _Mav()
    mav.start()
    pose = GzPoseProbe(cfg.world, cfg.model_name)
    pose.start()
    rows = []
    t_set_done = 0.0
    try:
        time.sleep(5.0)
        t0 = time.time()
        t_end = t0 + a.sure
        t_set = t0 + a.sure / 3 if a.decl_ani is not None else None
        while time.time() < t_end:
            if t_set is not None and time.time() >= t_set:
                sess.px4_command(["param", "set", "EKF2_MAG_DECL", f"{a.decl_ani:.3f}"])
                t_set = None
                t_set_done = time.time()
            g = pose.get(2.0)
            mags = mav.mag or mav.mag_scaled
            if g and mags and mav.att:
                _, mx, my, mz = mags[-1]
                _, roll, pitch, yaw_ekf = mav.att[-1]
                yaw_true_ned = frames.wrap_pi(math.pi / 2 - frames.yaw_from_quat(g[2]))
                yaw_mag = _tilt_comp_heading(mx, my, mz, roll, pitch)
                rows.append({"t": time.time(), "sonra": a.decl_ani is not None and t_set is None, "yaw_true_ned": yaw_true_ned, "yaw_ekf": yaw_ekf, "yaw_mag": yaw_mag,
                             "mag_frd_gauss": [mx, my, mz]})
            time.sleep(0.5)
        decl_px4 = _param(sess, "EKF2_MAG_DECL")
        decl_type = _param(sess, "EKF2_DECL_TYPE")
    finally:
        mav.stop()
        sess.stop()
    if not rows:
        print(json.dumps({"hata": "veri yok", "mag": len(mav.mag), "mag_scaled": len(mav.mag_scaled),
                          "att": len(mav.att), "gz": pose.backend}))
        return 1
    d = lambda k: [r[k] for r in rows]
    d_sim = [math.degrees(frames.wrap_pi(r["yaw_true_ned"] - r["yaw_mag"])) for r in rows]
    err = [math.degrees(frames.wrap_pi(r["yaw_ekf"] - r["yaw_true_ned"])) for r in rows]
    m = np.array(d("mag_frd_gauss"))
    res = {
        "model": a.model,
        "mag_kaynak": "HIGHRES_IMU" if mav.mag else "SCALED_IMU",
        "decl_param": a.decl,
        "EKF2_MAG_DECL_deg": decl_px4,
        "EKF2_DECL_TYPE": decl_type,
        "n": len(rows),
        "D_sim_deg_mean": round(float(np.mean(d_sim)), 3),
        "D_sim_deg_std": round(float(np.std(d_sim)), 3),
        "ekf_yaw_err_deg_mean": round(float(np.mean(err)), 3),
        "ekf_yaw_err_deg_last": round(err[-1], 3),
        "beklenen_hata_deg": None if decl_px4 is None else round(decl_px4 - float(np.mean(d_sim)), 3),
        "yaw_true_ned_deg": round(math.degrees(rows[-1]["yaw_true_ned"]), 3),
        "mag_frd_mean_gauss": np.round(m.mean(axis=0), 5).tolist(),
        "mag_strength_gauss": round(float(np.linalg.norm(m.mean(axis=0))), 4),
        "mag_inclination_deg": round(math.degrees(math.atan2(m.mean(axis=0)[2], np.hypot(*m.mean(axis=0)[:2]))), 2),
    }
    if a.decl_ani is not None:
        once = [e for e, r in zip(err, rows) if not r["sonra"]]
        sonra = [e for e, r in zip(err, rows) if r["sonra"] and r["t"] > t_set_done + 10.0]
        res.update({"decl_ani": a.decl_ani, "err_once_deg": round(float(np.mean(once)), 3) if once else None,
                    "err_sonra_deg": round(float(np.mean(sonra)), 3) if sonra else None,
                    "beklenen_sonra_deg": round(a.decl_ani - float(np.mean(d_sim)), 3)})
    out.mkdir(parents=True, exist_ok=True)
    (out / "yaw_deney.json").write_text(json.dumps({"ozet": res, "rows": rows}, indent=1))
    print(json.dumps(res, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
