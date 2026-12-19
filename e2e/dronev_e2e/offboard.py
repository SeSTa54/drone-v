"""ROS 2 Offboard görevi (yalnız simülasyon). px4_ros_com `offboard_control` örneğiyle aynı protokol:
OffboardControlMode + TrajectorySetpoint >= 2 Hz akış, ardından DO_SET_MODE(1, 6) ve ARM.
Kod örnekten kopyalanmadı; protokol PX4 belgelerinden (docs.px4.io ROS 2 Offboard Control) uygulandı.

Görev: A (kalkış noktası üstünde TAKEOFF_ALT, yaw 0 = kuzey) -> B (+north m kuzey, yaw 90° = doğu) -> A ->
akış kesme (failsafe denemesi) -> NAV_LAND -> iniş ve otomatik disarm.
"""

from __future__ import annotations

import math
import threading
import time

import numpy as np

from .ros_probe import msg_class

NAV_OFFBOARD = 14
ARMED = 2
CMD_ARM = 400
CMD_SET_MODE = 176
CMD_LAND = 21
NAN = float("nan")
# Offboard kaybında PX4'ün geçebileceği güvenli kipler (VehicleStatus.NAVIGATION_STATE_*):
# ALTCTL 1, POSCTL 2, AUTO_LOITER 4, AUTO_RTL 5, AUTO_LAND 18, DESCEND 12
FAILSAFE_NAVS = {1, 2, 4, 5, 12, 18}


class OffboardMission:
    def __init__(self, node, alt: float, north: float, rate_hz: float = 20.0):
        self.node = node
        self.alt = alt
        self.north = north
        self.period = 1.0 / rate_hz
        self.sp = None  # (x, y, z, yaw) NED
        self._stream = threading.Event()
        self._halt = threading.Event()
        self.thread = threading.Thread(target=self._loop, daemon=True)
        self.ocm_pub = node.pub("/fmu/in/offboard_control_mode", "OffboardControlMode")
        self.tsp_pub = node.pub("/fmu/in/trajectory_setpoint", "TrajectorySetpoint")
        self.OCM = msg_class("OffboardControlMode")
        self.TSP = msg_class("TrajectorySetpoint")
        self.sent = 0
        self.trace: list = []  # [t, x, y, z, heading, sp_x, sp_y, sp_z, sp_yaw, nav, arming, akış]
        self.t0 = time.time()

    def _loop(self):
        while not self._halt.is_set():
            if self._stream.is_set() and self.sp is not None:
                now = self.node.now_us()
                o = self.OCM()
                o.timestamp = now
                o.position = True
                self.ocm_pub.publish(o)
                t = self.TSP()
                t.timestamp = now
                t.position = [float(self.sp[0]), float(self.sp[1]), float(self.sp[2])]
                t.velocity = [NAN, NAN, NAN]
                t.acceleration = [NAN, NAN, NAN]
                t.jerk = [NAN, NAN, NAN]
                t.yaw = float(self.sp[3])
                t.yawspeed = NAN
                self.tsp_pub.publish(t)
                self.sent += 1
            time.sleep(self.period)

    # ---- yardımcılar --------------------------------------------------------------------------
    def _st(self):
        r = self.node.rec.get("/fmu/out/vehicle_status")
        return r.latest if r else None

    def _lp(self):
        r = self.node.rec.get("/fmu/out/vehicle_local_position")
        return r.latest if r else None

    def _wait(self, pred, timeout):
        t0 = time.time()
        while time.time() - t0 < timeout:
            try:
                if pred():
                    return time.time() - t0
            except AttributeError:
                pass
            time.sleep(0.02)
        return None

    def _err(self):
        p = self._lp()
        return math.hypot(p.x - self.sp[0], p.y - self.sp[1]), abs(p.z - self.sp[2])

    def _trace_loop(self):
        while not self._halt.is_set():
            p, st = self._lp(), self._st()
            if p is not None and st is not None and self.sp is not None:
                self.trace.append([round(time.time() - self.t0, 2), round(p.x, 3), round(p.y, 3), round(p.z, 3),
                                   round(p.heading, 3), *[round(v, 3) for v in self.sp], int(st.nav_state),
                                   int(st.arming_state), int(self._stream.is_set())])
            time.sleep(0.2)

    def _hold(self, seconds):
        xy, z = [], []
        t0 = time.time()
        while time.time() - t0 < seconds:
            e = self._err()
            xy.append(e[0])
            z.append(e[1])
            time.sleep(0.05)
        return {"xy_mean": float(np.mean(xy)), "xy_max": float(np.max(xy)), "z_mean": float(np.mean(z)),
                "z_max": float(np.max(z)), "n": len(xy)}

    # ---- görev --------------------------------------------------------------------------------
    def run(self, snapshot, marks: dict) -> dict:
        res: dict = {"ok": False, "steps": []}
        log = res["steps"]
        lp = self._lp()
        if lp is None or self._st() is None:
            res["summary"] = "local_position/vehicle_status yok"
            return res
        x0, y0, z0 = float(lp.x), float(lp.y), float(lp.z)
        a = (x0, y0, z0 - self.alt, 0.0)
        b = (x0 + self.north, y0, z0 - self.alt, math.pi / 2)
        self.thread.start()
        threading.Thread(target=self._trace_loop, daemon=True).start()
        try:
            self.sp = a
            self._stream.set()
            time.sleep(1.0)  # >= 10 ayar noktası önce
            t_cmd = time.time()
            self.node.vehicle_command(CMD_SET_MODE, param1=1.0, param2=6.0)
            self.node.vehicle_command(CMD_ARM, param1=1.0)
            dt = self._wait(lambda: self._st().nav_state == NAV_OFFBOARD and self._st().arming_state == ARMED, 5.0)
            log.append({"adim": "offboard+arm", "sure_s": dt})
            res["engage_s"] = dt
            if dt is None or dt > 3.0:
                st = self._st()
                res["summary"] = f"offboard/arm olmadı: nav={st.nav_state} arming={st.arming_state}"
                return res
            dt = self._wait(lambda: self._err()[1] < 0.15 and self._err()[0] < 0.2, 20.0)
            log.append({"adim": "A'ya varış", "sure_s": dt})
            if dt is None:
                res["summary"] = f"A'ya 20 s'de varılmadı, hata={self._err()}"
                return res
            time.sleep(2.0)
            marks["holdA0"] = time.time()
            hold_a = self._hold(6.0)
            marks["holdA1"] = time.time()
            marks["alt_A"] = float(-(self._lp().z - z0))
            snapshot("A")
            self.sp = b
            dt = self._wait(lambda: self._err()[0] < 0.2 and self._err()[1] < 0.15, 20.0)
            log.append({"adim": "B'ye varış", "sure_s": dt})
            if dt is None:
                res["summary"] = f"B'ye 20 s'de varılmadı, hata={self._err()}"
                return res
            time.sleep(3.0)  # yaw oturması
            hold_b = self._hold(5.0)
            snapshot("B")
            self.sp = a
            dt = self._wait(lambda: self._err()[0] < 0.2 and self._err()[1] < 0.15, 20.0)
            log.append({"adim": "A'ya dönüş", "sure_s": dt})
            time.sleep(2.0)
            snapshot("A2")
            # Akış kesme: PX4 COM_OF_LOSS_T sonra offboard'dan çıkmalı
            self._stream.clear()
            t_cut = time.time()
            dt_exit = self._wait(lambda: self._st().nav_state != NAV_OFFBOARD, 5.0)
            time.sleep(3.0)
            alt_after = float(-(self._lp().z - z0))
            st = self._st()
            log.append({"adim": "akış kesme", "cikis_s": dt_exit, "yeni_nav": int(st.nav_state), "irtifa_m": alt_after})
            # İniş
            self.node.vehicle_command(CMD_LAND)
            dt_land = self._wait(
                lambda: self.node.rec["/fmu/out/vehicle_land_detected"].latest.landed
                and self._st().arming_state != ARMED, 45.0)
            log.append({"adim": "iniş+disarm", "sure_s": dt_land})
            res.update(hold_A=hold_a, hold_B=hold_b, offboard_loss_exit_s=dt_exit, alt_after_loss_m=alt_after,
                       land_s=dt_land, setpoints_sent=self.sent, t_cmd=t_cmd, t_cut=t_cut)
            ok = (
                hold_a["xy_max"] < 0.2 and hold_a["z_max"] < 0.15 and hold_b["xy_max"] < 0.2 and hold_b["z_max"] < 0.15
                and dt_exit is not None and dt_exit <= 1.5 and int(st.nav_state) in FAILSAFE_NAVS
                and dt_land is not None
            )
            res["ok"] = bool(ok)
            res["summary"] = (
                f"engage {res['engage_s']:.2f} s; A tutma xy max {hold_a['xy_max']:.3f} z max {hold_a['z_max']:.3f}; "
                f"B tutma xy max {hold_b['xy_max']:.3f} z max {hold_b['z_max']:.3f}; akış kesme -> nav {st.nav_state} "
                f"{dt_exit if dt_exit is None else round(dt_exit, 2)} s, 3 s sonra irtifa {alt_after:.2f} m; iniş+disarm "
                f"{dt_land if dt_land is None else round(dt_land, 1)} s; {self.sent} ayar noktası"
            )
            return res
        finally:
            if not res.get("ok"):
                # Yarıda kalırsa aracı güvenle indir (yalnız simülasyon)
                self._stream.clear()
                self.node.vehicle_command(CMD_LAND)
                self._wait(lambda: self._st().arming_state != ARMED, 45.0)
            self._stream.clear()
            self._halt.set()
            self.thread.join(timeout=2)
            res["trace_cols"] = "t,x,y,z,heading,sp_x,sp_y,sp_z,sp_yaw,nav,arming,stream"
            res["trace"] = self.trace
