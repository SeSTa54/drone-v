"""Uçtan uca entegrasyon koşucusu: tek SITL oturumunda T01–T10 testlerini sırayla çalıştırır.

Her test bir `TestResult` olarak JSON defterine yazılır (komut, beklenen, gerçek, durum, metrikler).
Bir ön koşul eksikse (ör. Gazebo yok, QGC hedefi verilmedi) test ATLANDI olarak yazılır, geçti sayılmaz.
"""

from __future__ import annotations

import math
import os
import shlex
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

from . import env_info, frames, msgcompat
from .results import FAIL, PASS, SKIP, Ledger, TestResult
from .stats import latency_stats, rate_stats, summary

# (temel topic, px4_msgs tipi, en düşük frekans [Hz, mesaj zamanıyla], periyodik mi)
# Eşik dayanağı: dds_topics.yaml rate_limit değerleri ve PX4 SITL modül hızları; periyodik olmayan
# (olay tabanlı) topic'lerde kayıp tahmini uygulanmaz.
TOPIC_EXPECTATIONS = [
    ("/fmu/out/sensor_combined", "SensorCombined", 100.0, True),
    ("/fmu/out/vehicle_odometry", "VehicleOdometry", 50.0, True),
    ("/fmu/out/vehicle_local_position", "VehicleLocalPosition", 40.0, True),
    ("/fmu/out/vehicle_attitude", "VehicleAttitude", 40.0, True),
    ("/fmu/out/vehicle_global_position", "VehicleGlobalPosition", 20.0, True),
    ("/fmu/out/vehicle_gps_position", "SensorGps", 4.0, True),
    ("/fmu/out/battery_status", "BatteryStatus", 0.5, True),
    # timesync_status her senkron oturumunda yayınlanır (VM'de 1–1.9 Hz, düzensiz): periyodik sayılmaz
    ("/fmu/out/timesync_status", "TimesyncStatus", 0.5, False),
    ("/fmu/out/vehicle_status", "VehicleStatus", 1.0, False),
    ("/fmu/out/vehicle_land_detected", "VehicleLandDetected", 0.2, False),
    ("/fmu/out/vehicle_control_mode", "VehicleControlMode", 0.5, False),
    ("/fmu/out/failsafe_flags", "FailsafeFlags", 0.5, False),
]
LOSS_MAX = 0.01  # periyodik topic'lerde tahmini kayıp oranı üst sınırı
ACK_P95_MAX_MS = 50.0
TAKEOFF_ALT = 2.5
WAYPOINT_NORTH = 3.0
POS_TOL = 0.25  # m, Gazebo yer gerçeği ile EKF yer değiştirmesi farkı
YAW_TOL = math.radians(5.0)

NAV_OFFBOARD = 14
ARMED = 2
CMD_ARM = 400
CMD_SET_MODE = 176
CMD_LAND = 21


def _cmd(argv) -> str:
    return " ".join(shlex.quote(str(a)) for a in argv)


class Runner:
    def __init__(self, args):
        self.a = args
        self.out = Path(args.out).expanduser()
        self.out.mkdir(parents=True, exist_ok=True)
        self.px4_dir = Path(args.px4).expanduser()
        self.model = args.model
        self.cmdline = "python -m dronev_e2e run " + " ".join(shlex.quote(x) for x in sys.argv[2:])
        share = Path(args.px4_msgs).expanduser() if args.px4_msgs else env_info.find_px4_msgs_share()
        self.px4_msgs_share = share
        env = env_info.collect(self.px4_dir, share)
        env["run"] = {
            "backend": args.backend,
            "gui": not args.no_gui,
            "world": args.world,
            "domain_id": args.domain,
            "xrce_port": args.port,
            "render_engine": "ogre",
            "px4_params": self.px4_params(),
        }
        self.ledger = Ledger(
            self.out / "results.json", env, {"model": self.model, "airframe": args.airframe, "label": args.label}
        )
        self.px4_defs = msgcompat.load_dir(self.px4_dir / "msg", self.px4_dir / "msg/versioned")
        self.marks: dict[str, float] = {}
        self.offsync: dict[str, list] = {}

    def px4_params(self) -> dict:
        params = {"NAV_DLL_ACT": 0}
        for kv in getattr(self.a, "px4_param", []) or []:
            k, _, v = kv.partition("=")
            params[k.strip()] = v.strip()
        return params

    # ------------------------------------------------------------------------------------------
    def add(self, **kw) -> TestResult:
        kw.setdefault("model", self.model)
        return self.ledger.add(TestResult(**kw))

    def skip(self, id_, group, name, command, expected, reason):
        return self.add(id=id_, group=group, name=name, command=command, expected=expected, status=SKIP,
                        actual=reason, executed=False)

    # ------------------------------------------------------------------------------------------
    def run(self) -> int:
        self.t_static()
        if self.a.static_only:
            return 0
        from .sitl import EnvironmentBusy, SitlConfig, SitlSession, SitlStartError

        cfg = SitlConfig(
            px4_dir=self.px4_dir, sim_model=self.model, airframe=self.a.airframe, run_dir=self.out / "logs",
            backend=self.a.backend, world=self.a.world, gui=not self.a.no_gui, domain_id=self.a.domain,
            xrce_port=self.a.port, px4_params=self.px4_params(),
        )
        self.cfg = cfg
        sess = SitlSession(cfg)
        t0 = time.time()
        try:
            sess.start()
        except (EnvironmentBusy, SitlStartError, OSError) as e:
            self.add(id="T00", group="ortam", name="SITL oturumu başlatma", command=self.cmdline,
                     expected="Agent + PX4 + Gazebo başlar, 'Ready for takeoff'", actual=str(e), status=FAIL,
                     executed=True, duration_s=round(time.time() - t0, 1))
            sess.stop()
            self.skip_all_live(f"SITL başlamadı: {e}")
            return 1
        self.add(id="T00", group="ortam", name="SITL oturumu başlatma", command=self.cmdline,
                 expected="Agent + PX4 + Gazebo (GUI) başlar, PX4 'Ready for takeoff' yazar",
                 actual=f"hazır: {sess.t_ready - sess.t_start:.1f} s; süreçler: {sorted(sess.procs)}",
                 status=PASS, executed=True, duration_s=round(sess.t_ready - sess.t_start, 1))
        self.sess = sess
        from .mav_probe import MavlinkListener
        from .perf import GzPoseProbe, GzStatsSampler, ResourceSampler

        res = ResourceSampler(sess.own_pids)
        res.start()
        gzs = GzStatsSampler(cfg.world) if cfg.backend == "gz" else None
        if gzs:
            gzs.start()
        mav = MavlinkListener()
        mav.start()
        self.pose = GzPoseProbe(cfg.world, cfg.model_name) if cfg.backend == "gz" else None
        if self.pose:
            self.pose.start()
        qgc_started = self.qgc_start() if self.a.qgc_target else None
        try:
            try:
                self.live_tests(mav)
            except Exception as e:  # noqa: BLE001 - koşucu hatası test sonucu olarak kaydedilir
                import traceback

                self.add(id="T99", group="kosucu", name="Koşucu hatası (canlı testler yarıda kaldı)",
                         command=self.cmdline, expected="hata yok", actual=f"{type(e).__name__}: {e}",
                         status=FAIL, executed=True, metrics={"traceback": traceback.format_exc()[-3000:]})
            self.t_qgc(qgc_started)
            self.t_mav_gcs(mav)
        finally:
            mav.stop()
            res.stop()
            if gzs:
                gzs.stop()
            self.t_perf(res, gzs)
            leftovers = sess.stop()
            self.t_cleanup(leftovers)
        return 0 if all(r.status != FAIL for r in self.ledger.results) else 2

    def skip_all_live(self, reason: str):
        for id_, g, n in [("T01", "kesif", "ROS 2 düğüm/topic keşfi"), ("T02", "dds", "PX4<->ROS 2 DDS haberleşmesi"),
                          ("T04", "sensor", "Sensör/durum verisi ROS 2'de"), ("T05", "qos", "Frekans/QoS/zaman/kayıp"),
                          ("T06b", "cerceve", "ENU/NED canlı doğrulama"), ("T07", "offboard", "ROS 2 Offboard"),
                          ("T08", "qgc", "QGC telemetri"), ("T09", "performans", "CPU/RAM/RTF/gecikme")]:
            self.skip(id_, g, n, self.cmdline, "-", reason)

    # ---- T03a + T06a: SITL gerektirmeyen ----------------------------------------------------
    def t_static(self):
        # T03a px4_msgs statik karşılaştırma
        cmd = f"msgcompat.compare(PX4 {self.px4_dir}/msg[/versioned], px4_msgs share/msg)"
        if not self.px4_msgs_share:
            self.skip("T03a", "px4_msgs", "px4_msgs <-> PX4 msg tanımları (statik)", cmd,
                      "uyumsuz alan/sürüm yok", "px4_msgs bulunamadı (ROS ortamı source edilmemiş)")
        else:
            ros_defs = msgcompat.load_dir(self.px4_msgs_share / "msg")
            dds = msgcompat.load_dds_topics(self.px4_dir / "src/modules/uxrce_dds_client/dds_topics.yaml")
            used = {t for k in dds for _, t in dds[k]}
            rep_all = msgcompat.compare(self.px4_defs, ros_defs)
            rep_dds = msgcompat.compare(self.px4_defs, ros_defs, only=used)
            ok = rep_dds.compatible  # DDS'te olmayan tiplerdeki fark wire'a çıkmaz, bilgi olarak yazılır
            self.add(id="T03a", group="px4_msgs", name="px4_msgs <-> PX4 msg tanımları (statik)", command=cmd,
                     expected="dds_topics.yaml'daki tüm tiplerde alan imzası ve MESSAGE_VERSION aynı, eksik tip yok (diğer tiplerdeki farklar bilgi)",
                     actual=(f"{rep_all.checked} tip; özdeş {len(rep_all.identical)}, yalnız sabit farkı "
                             f"{rep_all.constant_only}, alan farkı {rep_all.field_mismatch}, sürüm farkı "
                             f"{rep_all.version_mismatch}, eksik {rep_all.missing_in_px4_msgs}; DDS tipleri "
                             f"{rep_dds.checked}: uyumlu={rep_dds.compatible}"),
                     status=PASS if ok else FAIL, executed=True,
                     metrics={"all": rep_all.as_dict(), "dds_types": rep_dds.as_dict()})
        # T06a dönüşüm matematiği
        t0 = time.time()
        checks = {}
        rng = np.random.default_rng(1)
        err = 0.0
        for _ in range(200):
            q = rng.normal(size=4)
            q /= np.linalg.norm(q)
            back = frames.q_enu_flu_to_ned_frd(frames.q_ned_frd_to_enu_flu(q))
            err = max(err, frames.quat_angle_between(q, back))
        checks["gidis_donus_max_rad"] = err
        checks["yaw_kuzey"] = frames.yaw_from_quat(frames.q_ned_frd_to_enu_flu([1, 0, 0, 0]))  # pi/2 beklenir
        qe = [math.cos(math.pi / 4), 0, 0, math.sin(math.pi / 4)]  # NED yaw +90° (doğu)
        checks["yaw_dogu"] = frames.yaw_from_quat(frames.q_ned_frd_to_enu_flu(qe))  # 0 beklenir
        checks["ned_kuzey_enu"] = frames.ned_to_enu([1, 0, 0]).tolist()  # [0,1,0]
        checks["frd_asagi_flu"] = frames.frd_to_flu([0, 0, 1]).tolist()  # [0,0,-1]
        ok = (err < 1e-6 and abs(checks["yaw_kuzey"] - math.pi / 2) < 1e-9 and abs(checks["yaw_dogu"]) < 1e-9
              and checks["ned_kuzey_enu"] == [0, 1, 0] and checks["frd_asagi_flu"] == [0, 0, -1])
        self.add(id="T06a", group="cerceve", name="ENU/NED ve FLU/FRD dönüşüm matematiği", command="dronev_e2e.frames",
                 expected="gidiş-dönüş hatası < 1e-6 rad; NED kuzey -> ENU yaw pi/2; NED doğu -> ENU yaw 0",
                 actual=str({k: (round(v, 12) if isinstance(v, float) else v) for k, v in checks.items()}),
                 status=PASS if ok else FAIL, executed=True, metrics=checks, duration_s=round(time.time() - t0, 3))

    # ---- canlı testler ------------------------------------------------------------------------
    def live_tests(self, mav):
        from rclpy.qos import DurabilityPolicy, ReliabilityPolicy

        from .ros_probe import ProbeRuntime

        with ProbeRuntime(self.a.domain) as node:
            self.node = node
            self.ledger.environment.setdefault("run", {})["ros_executor"] = getattr(node, "executor_kind", "")
            # T01 keşif
            dds = msgcompat.load_dds_topics(self.px4_dir / "src/modules/uxrce_dds_client/dds_topics.yaml")
            expected_out = {msgcompat.expected_topic(t, ty, self.px4_defs) for t, ty in dds["publications"]}
            expected_in = {msgcompat.expected_topic(t, ty, self.px4_defs) for t, ty in dds["subscriptions"]}
            t0 = time.time()
            g = node.wait_for_topics(min_count=len(expected_out), timeout=60)
            seen = set(g["topics"])
            miss_out = sorted(expected_out - seen)
            miss_in = sorted(expected_in - seen)
            cli = self._ros2_cli(["ros2", "topic", "list"])
            cli_topics = set(cli.split()) if cli else set()
            fmu_nodes = [n for n in g["nodes"]]
            services = sorted(s for s in g["services"] if "fmu" in s)
            ok = not miss_out and not miss_in and expected_out <= cli_topics
            self.add(id="T01", group="kesif", name="ROS 2 düğüm/topic keşfi (rclpy + ros2 CLI)",
                     command=f"rclpy get_topic_names_and_types; ROS_DOMAIN_ID={self.a.domain} ros2 topic list --no-daemon --spin-time 5",
                     expected=(f"dds_topics.yaml'daki {len(expected_out)} yayın + {len(expected_in)} abonelik topic'i "
                               "sürüm ekiyle (_vN) görünür; CLI aynı yayınları görür"),
                     actual=(f"{g['wait_s']} s'de {len(seen)} topic; eksik out={miss_out} in={miss_in}; CLI'de "
                             f"{len(cli_topics & expected_out)}/{len(expected_out)}; düğümler={fmu_nodes}; "
                             f"servisler={services}"),
                     status=PASS if ok else FAIL, executed=True, duration_s=round(time.time() - t0, 1),
                     metrics={"topics": sorted(seen), "nodes": fmu_nodes, "services": services,
                              "expected_out": sorted(expected_out), "expected_in": sorted(expected_in)})

            # Abonelikler
            for base, typ, _, _ in TOPIC_EXPECTATIONS:
                node.record(base, typ)
            node.record_acks()
            # T03b çalışma zamanı: sınıf sürüm sabitleri = görülen topic ekleri
            self.t_msgs_runtime(node, seen)

            # Yerde dinlenme penceresi
            time.sleep(2.0)
            self.marks["rest0"] = time.time()
            time.sleep(self.a.rest_s)
            self.marks["rest1"] = time.time()
            self.t_sensors(node, mav)
            self.t_rates(node)
            self.t_timesync(node)
            # T05b QoS
            t0 = time.time()
            base, typ = "/fmu/out/vehicle_odometry", "VehicleOdometry"
            pub_qos = node.publisher_qos(node.resolve(base))
            probes = [
                node.qos_probe(base, typ, ReliabilityPolicy.RELIABLE, DurabilityPolicy.VOLATILE),
                node.qos_probe(base, typ, ReliabilityPolicy.BEST_EFFORT, DurabilityPolicy.VOLATILE),
                node.qos_probe(base, typ, ReliabilityPolicy.BEST_EFFORT, DurabilityPolicy.TRANSIENT_LOCAL),
            ]
            pq_ok = bool(pub_qos) and all(
                p["reliability"] == "BEST_EFFORT" and p["durability"] == "TRANSIENT_LOCAL" for p in pub_qos)
            ok = (pq_ok and probes[0]["received"] == 0 and probes[0]["incompatible_qos_events"] > 0
                  and probes[1]["received"] > 0 and probes[2]["received"] > 0)
            self.add(id="T05b", group="qos", name="QoS uyumluluğu (yayıncı profili + uyum matrisi)",
                     command="get_publishers_info_by_topic + 3 deneme aboneliği (4 s)",
                     expected=("PX4 yayıncısı BEST_EFFORT/TRANSIENT_LOCAL; RELIABLE abone 0 mesaj + "
                               "incompatible_qos olayı; BEST_EFFORT/VOLATILE ve BEST_EFFORT/TRANSIENT_LOCAL veri alır"),
                     actual=f"yayıncı={pub_qos}; denemeler={probes}", status=PASS if ok else FAIL, executed=True,
                     duration_s=round(time.time() - t0, 1), metrics={"publisher": pub_qos, "probes": probes})
            # T02 iki yönlü DDS: komut -> ack gidiş-dönüş
            self.t_dds_roundtrip(node)
            # T06b + T07 offboard uçuşu (çerçeve anlık görüntüleri dahil)
            self.t_offboard(node, mav)

    def _ros2_cli(self, argv) -> str:
        env = dict(os.environ, ROS_DOMAIN_ID=str(self.a.domain))
        try:
            if argv[:3] == ["ros2", "topic", "list"]:
                argv = argv + ["--no-daemon", "--spin-time", "5"]
            p = subprocess.run(argv,
                               capture_output=True, text=True, timeout=30, env=env, check=False)
            return p.stdout
        except (OSError, subprocess.TimeoutExpired):
            return ""

    def t_msgs_runtime(self, node, seen):
        from .ros_probe import msg_class, split_version

        rows, bad = [], []
        for t in sorted(seen):
            if not t.startswith("/fmu/"):
                continue
            _base, ver = split_version(t)
            types = dict(node.get_topic_names_and_types()).get(t, [])
            if not types:
                continue
            try:
                cls = msg_class(types[0])
            except AttributeError:
                bad.append(f"{t}: px4_msgs'te {types[0]} yok")
                continue
            cls_ver = int(getattr(cls, "MESSAGE_VERSION", 0))
            rows.append((t, types[0], ver, cls_ver))
            if cls_ver != ver:
                bad.append(f"{t}: topic eki v{ver}, px4_msgs MESSAGE_VERSION {cls_ver}")
        self.add(id="T03b", group="px4_msgs", name="px4_msgs sürüm sabitleri = canlı topic ekleri",
                 command="rclpy: her /fmu topic'i için px4_msgs.msg.<Tip>.MESSAGE_VERSION",
                 expected="her topic'in _vN eki, kurulu px4_msgs sınıfının MESSAGE_VERSION'ına eşit",
                 actual=f"{len(rows)} topic denetlendi; uyumsuz: {bad or 'yok'}",
                 status=PASS if rows and not bad else FAIL, executed=True,
                 metrics={"rows": rows, "mismatch": bad})

    def _rest(self, base, drop_offsync: bool = True):
        """Dinlenme penceresi. drop_offsync: zaman damgası alış anından > 1 s sapan örnekler (senkron dışı damga,
        ör. timestamp=0 veya senkron öncesi) ayrılır ve self.offsync'te sayılır; frekans/kayıp hesabına girmez."""
        r = self.node.rec.get(base)
        if not r:
            return [], [], []
        idx = [i for i, t in enumerate(r.recv) if self.marks["rest0"] <= t <= self.marks["rest1"]]
        if drop_offsync:
            bad = [i for i in idx if abs(r.recv[i] - r.stamp[i] * 1e-6) > 1.0]
            if bad:
                self.offsync[base] = [{"alis": r.recv[i], "timestamp_us": r.stamp[i]} for i in bad[:5]] + (
                    [{"toplam": len(bad)}] if len(bad) > 5 else [])
                idx = [i for i in idx if i not in set(bad)]
        msgs = [m for (t, m) in r.samples if self.marks["rest0"] <= t <= self.marks["rest1"]]
        return [r.recv[i] for i in idx], [r.stamp[i] for i in idx], msgs

    def t_sensors(self, node, mav):
        win = f"yerde {self.a.rest_s:.0f} s pencere"
        # IMU
        _, _, ms = self._rest("/fmu/out/sensor_combined")
        if ms:
            acc = np.array([list(m.accelerometer_m_s2) for m in ms])
            gyr = np.array([list(m.gyro_rad) for m in ms])
            a_mean = acc.mean(axis=0)
            g_norm = float(np.linalg.norm(a_mean))
            w_max = float(np.abs(gyr).max())
            ok = abs(g_norm - 9.80665) < 0.5 and a_mean[2] < -9.0 and w_max < 0.1
            self.add(id="T04a", group="sensor", name="IMU (sensor_combined) ROS 2'de", command=win,
                     expected="|a| = 9.81±0.5 m/s², a_z(FRD) < -9.0 (yukarı tepki, FRD işareti), |ω| < 0.1 rad/s",
                     actual=f"a_ort={np.round(a_mean, 3).tolist()} |a|={g_norm:.3f}, |ω|max={w_max:.4f}, n={len(ms)}",
                     status=PASS if ok else FAIL, executed=True,
                     metrics={"acc_mean": a_mean.tolist(), "g_norm": g_norm, "gyro_abs_max": w_max})
        else:
            self.add(id="T04a", group="sensor", name="IMU (sensor_combined) ROS 2'de", command=win,
                     expected="mesaj gelir", actual="mesaj yok", status=FAIL, executed=True)
        # GPS
        _, _, ms = self._rest("/fmu/out/vehicle_gps_position")
        if ms:
            m = ms[-1]
            ok = m.fix_type >= 3 and m.satellites_used >= 6 and m.eph < 3.0 and abs(m.latitude_deg) > 1e-6
            self.add(id="T04b", group="sensor", name="GPS (vehicle_gps_position / SensorGps) ROS 2'de", command=win,
                     expected="fix_type >= 3, uydu >= 6, eph < 3 m, enlem/boylam sıfır değil",
                     actual=(f"fix={m.fix_type} uydu={m.satellites_used} eph={m.eph:.2f} "
                             f"lat={m.latitude_deg:.6f} lon={m.longitude_deg:.6f} alt_msl={m.altitude_msl_m:.1f}"),
                     status=PASS if ok else FAIL, executed=True)
        else:
            self.add(id="T04b", group="sensor", name="GPS (vehicle_gps_position) ROS 2'de", command=win,
                     expected="mesaj gelir", actual="mesaj yok", status=FAIL, executed=True)
        # Barometre: DDS listesinde yok
        baro_topics = [t for t in node.topic_map.values() if "air_data" in t or "baro" in t]
        self.skip("T04c", "sensor", "Barometre ROS 2'de (vehicle_air_data/sensor_baro)",
                  "dds_topics.yaml + ros2 topic list",
                  "barometre topic'i ROS 2'de görünür",
                  ("ATLANDI: PX4 v1.18 dds_topics.yaml barometre yayınlamıyor (vehicle_air_data/sensor_baro yok); "
                   f"görülen baro topic'i: {baro_topics or 'yok'}. Yaml'ı değiştirmek çekirdek korumaya aykırı. "
                   "Dolaylı kanıt T04c-mav (MAVLink SCALED_PRESSURE) ve T07 irtifa izlemesi."))
        # Odometri
        _, _, ms = self._rest("/fmu/out/vehicle_odometry")
        if ms:
            m = ms[-1]
            qn = float(np.linalg.norm(list(m.q)))
            ok = m.pose_frame == 1 and abs(qn - 1) < 1e-3 and all(math.isfinite(v) for v in m.position)
            self.add(id="T04d", group="sensor", name="Odometri (vehicle_odometry) ROS 2'de", command=win,
                     expected="pose_frame = 1 (NED), |q| = 1, konum sonlu",
                     actual=(f"pose_frame={m.pose_frame} velocity_frame={m.velocity_frame} |q|={qn:.5f} "
                             f"p={np.round(list(m.position), 3).tolist()}"),
                     status=PASS if ok else FAIL, executed=True)
        else:
            self.add(id="T04d", group="sensor", name="Odometri ROS 2'de", command=win, expected="mesaj gelir",
                     actual="mesaj yok", status=FAIL, executed=True)
        # Araç durumu
        st = node.rec.get("/fmu/out/vehicle_status")
        ld = node.rec.get("/fmu/out/vehicle_land_detected")
        bt = node.rec.get("/fmu/out/battery_status")
        lp = node.rec.get("/fmu/out/vehicle_local_position")
        if st and st.latest and ld and ld.latest and bt and bt.latest and lp and lp.latest:
            s, la, b, p = st.latest, ld.latest, bt.latest, lp.latest
            ok = s.arming_state != ARMED and la.landed and b.connected and p.xy_valid and p.z_valid \
                and s.pre_flight_checks_pass
            self.add(id="T04e", group="sensor", name="Araç durumu (vehicle_status, land_detected, battery, local_position)",
                     command=win, expected="silahsız, yerde, batarya bağlı, xy/z geçerli, uçuş öncesi kontroller geçti",
                     actual=(f"arming={s.arming_state} nav={s.nav_state} preflight={s.pre_flight_checks_pass} "
                             f"landed={la.landed} batt={b.voltage_v:.2f} V conn={b.connected} "
                             f"xy_valid={p.xy_valid} z_valid={p.z_valid}"),
                     status=PASS if ok else FAIL, executed=True)
        else:
            self.add(id="T04e", group="sensor", name="Araç durumu ROS 2'de", command=win,
                     expected="4 topic'ten mesaj", actual="en az birinden mesaj yok", status=FAIL, executed=True)
        # Barometre MAVLink ek kanıtı (yer)
        p_g = mav.mean_pressure(self.marks["rest0"], self.marks["rest1"])
        self.marks["p_ground"] = p_g
        if p_g is None:
            self.skip("T04c-mav", "sensor", "Barometre MAVLink SCALED_PRESSURE (ek kanıt)", "pymavlink udpin:14550",
                      "800–1100 hPa", f"SCALED_PRESSURE gelmedi ({mav.error or 'akış yok'})")

    def t_rates(self, node):
        limits = msgcompat.load_rate_limits(self.px4_dir / "src/modules/uxrce_dds_client/dds_topics.yaml")
        rows, fails = {}, []
        lat_rows = {}
        for base, typ, min_hz, periodic in TOPIC_EXPECTATIONS:
            rw, st, _ = self._rest(base)
            rs = rate_stats(rw, st, gap_factor=2.5 if base in limits else 1.5)
            rows[base] = rs.as_dict()
            lat_rows[base] = latency_stats(rw, st)
            if rs.count == 0:
                fails.append(f"{base}: veri yok")
                continue
            if rs.stamp_hz < min_hz:
                fails.append(f"{base}: {rs.stamp_hz:.1f} Hz < {min_hz}")
            if periodic and rs.est_loss_ratio > LOSS_MAX:
                fails.append(f"{base}: kayıp {rs.est_loss_ratio:.3%}")
            if rs.non_monotonic:
                fails.append(f"{base}: geri giden zaman {rs.non_monotonic}")
        txt = "; ".join(f"{k.split('/')[-1]} {v['stamp_hz']:.1f} Hz (duvar {v['wall_hz']:.1f}) kayıp~{v['est_loss_ratio']:.2%}"
                        f"{' damga sıçraması ' + str(v['stamp_jumps']) if v['stamp_jumps'] else ''}"
                        for k, v in rows.items() if v["count"])
        self.add(id="T05a", group="qos", name="Topic frekansları ve veri kaybı (yerde)",
                 command=f"rclpy BEST_EFFORT abonelik, {self.a.rest_s:.0f} s",
                 expected=f"her topic eşik frekansın üstünde; periyodik topic'lerde tahmini kayıp < {LOSS_MAX:.0%} "
                          "(boşluk eşiği 1.5x medyan periyot, rate_limit'li topic'lerde 2.5x; boşluk alış zamanında da görülmeli, "
                          "yalnız damgadaki sıçrama zaman senkronu düzeltmesi olarak ayrı sayılır); "
                          "zaman damgası geri gitmez",
                 actual=(txt + (f" | HATALAR: {fails}" if fails else "")), status=FAIL if fails else PASS,
                 executed=True, metrics={"rates": rows, "stamp_latency_ms": lat_rows})
        self.lat_rows = lat_rows

    def t_timesync(self, node):
        _, _, ms = self._rest("/fmu/out/timesync_status")
        synced = self.sess.px4_log_contains("synchronized with time offset")
        rtt = [m.round_trip_time for m in ms]
        lat = self.lat_rows.get("/fmu/out/vehicle_odometry", {})
        p50 = lat.get("p50_ms")
        # round_trip_time DDS kaynağında doldurulmuyor (bulut ön denemesinde hep 0); ölçüt değil, kayıt.
        n_off = sum(len(v) for v in self.offsync.values())
        ok = synced and bool(ms) and p50 is not None and abs(p50) < 500 and n_off == 0
        self.add(id="T05c", group="qos", name="Zaman senkronizasyonu (uXRCE timesync)",
                 command="PX4 log 'synchronized with time offset' + /fmu/out/timesync_status + (alış − timestamp)",
                 expected="PX4 'synchronized' yazar; timesync_status akar; odometri |alış−timestamp| medyanı < 500 ms "
                          "(saat tabanı ortak: senkron yoksa fark ~1e9 s olur). Bu bir gecikme ölçümü değildir: "
                          "senkron filtresi ofset hatasını içerir; gerçek gecikme T02 gidiş-dönüşüdür. Hiçbir topic'te damgası "
                          "alış anından > 1 s sapan (senkron dışı) mesaj yok",
                 actual=(f"senkron={synced}; RTT µs {summary(rtt)}; odometri alış−timestamp ms {lat}; "
                         f"son tahmini ofset µs={ms[-1].estimated_offset if ms else None}; senkron dışı damga: "
                         f"{ {k: v for k, v in self.offsync.items()} or 'yok'}; PX4 'synchronized' satırı "
                         f"{self.sess.px4_log_count('synchronized with time offset')} kez"),
                 status=PASS if ok else FAIL, executed=True,
                 metrics={"rtt_us": summary(rtt), "odom_latency_ms": lat, "offsync": self.offsync})

    def t_dds_roundtrip(self, node):
        lats, results = [], []
        for _ in range(10):
            t_send = node.vehicle_command(CMD_ARM, param1=0.0)  # silahsızken disarm: zararsız, ack üretir
            t_ack, ack = node.wait_ack(CMD_ARM, t_send, timeout=2.0)
            if ack is not None:
                lats.append((t_ack - t_send) * 1e3)
                results.append(int(ack.result))
            time.sleep(0.2)
        srv = self._service_call(node)
        ok = len(lats) >= 9 and float(np.percentile(lats, 95)) < ACK_P95_MAX_MS
        self.add(id="T02", group="dds", name="PX4<->ROS 2 iki yönlü DDS (VehicleCommand -> VehicleCommandAck)",
                 command="10 x /fmu/in/vehicle_command (ARM_DISARM param1=0, araç silahsız) ve ack bekle",
                 expected=f">= 9/10 ack; gidiş-dönüş p95 < {ACK_P95_MAX_MS:.0f} ms (ROS->Agent->PX4->Agent->ROS)",
                 actual=f"{len(lats)}/10 ack, sonuç kodları {sorted(set(results))}, gecikme ms {summary(lats)}; servis: {srv}",
                 status=PASS if ok else FAIL, executed=True, metrics={"ack_latency_ms": summary(lats), "service": srv})
        self.ack_latency = summary(lats)

    def _service_call(self, node) -> dict:
        try:
            from px4_msgs.srv import VehicleCommand as SrvVC
        except ImportError:
            return {"durum": "px4_msgs.srv.VehicleCommand yok"}
        names = [s for s in node.get_service_names_and_types() if s[0].endswith("/fmu/vehicle_command")]
        if not names:
            return {"durum": "servis görünmüyor"}
        cli = node.create_client(SrvVC, names[0][0])
        if not cli.wait_for_service(timeout_sec=3.0):
            return {"durum": "servis hazır değil"}
        lat = []
        for _ in range(5):
            req = SrvVC.Request()
            req.request.command = CMD_ARM
            req.request.param1 = 0.0
            req.request.target_system = 1
            req.request.target_component = 1
            req.request.source_system = 1
            req.request.source_component = 1
            req.request.from_external = True
            req.request.timestamp = node.now_us()
            t = time.time()
            fut = cli.call_async(req)
            while not fut.done() and time.time() - t < 3:
                time.sleep(0.002)
            if fut.done() and fut.result() is not None:
                lat.append((time.time() - t) * 1e3)
        node.destroy_client(cli)
        return {"durum": "çağrıldı", "basarili": len(lat), "gecikme_ms": summary(lat)}

    # ---- T06b + T07 -------------------------------------------------------------------------
    def _snapshot(self, node, label):
        odom = node.rec["/fmu/out/vehicle_odometry"].latest
        lp = node.rec["/fmu/out/vehicle_local_position"].latest
        truth = self.pose.get() if self.pose else None
        return {
            "label": label,
            "t": time.time(),
            "odom_p_ned": list(map(float, odom.position)) if odom else None,
            "odom_q_ned_frd": list(map(float, odom.q)) if odom else None,
            "lp_ned": [float(lp.x), float(lp.y), float(lp.z)] if lp else None,
            "gz_p_enu": truth[1] if truth else None,
            "gz_q_enu_flu": truth[2] if truth else None,
        }

    def t_offboard(self, node, mav):
        from .offboard import OffboardMission

        t0 = time.time()
        snaps = []
        mission = OffboardMission(node, TAKEOFF_ALT, WAYPOINT_NORTH)
        snaps.append(self._snapshot(node, "yer"))
        res = mission.run(snapshot=lambda lbl: snaps.append(self._snapshot(node, lbl)), marks=self.marks)
        ok = res.get("ok", False)
        self.add(id="T07", group="offboard", name="ROS 2 Offboard (konum) uçuşu",
                 command="OffboardControlMode+TrajectorySetpoint 20 Hz; DO_SET_MODE offboard; ARM; A(2.5 m) -> "
                         f"B(+{WAYPOINT_NORTH} m kuzey, yaw 90°) -> A; akış kesme failsafe; NAV_LAND",
                 expected=("offboard + arm < 3 s; her noktaya < 20 s; tutmada |hata| xy < 0.2 m, z < 0.15 m; akış "
                           "kesilince <= 1.5 s içinde güvenli kipe (ALTCTL/POSCTL/LOITER/RTL/LAND/DESCEND) geçer; iniş + disarm < 45 s"),
                 actual=res.get("summary", ""), status=PASS if ok else FAIL, executed=True,
                 duration_s=round(time.time() - t0, 1), metrics=res)
        self.t_frames_live(snaps)
        self.t_baro_mav(mav)

    def t_frames_live(self, snaps):
        if not self.pose:
            self.skip("T06b", "cerceve", "ENU/NED canlı: Gazebo yer gerçeği vs PX4 odometri", "-",
                      "-", "Gazebo arka ucu yok (sih ön denemesi)")
            return
        by = {s["label"]: s for s in snaps}
        need = ("A", "B")
        if not all(k in by and by[k]["gz_p_enu"] and by[k]["odom_p_ned"] for k in need):
            self.add(id="T06b", group="cerceve", name="ENU/NED canlı: Gazebo yer gerçeği vs PX4 odometri",
                     command="gz /world/<w>/pose/info + /fmu/out/vehicle_odometry anlık görüntü",
                     expected="A ve B anlık görüntüleri", actual=("eksik görüntü: " + str([k for k in need if k not in by or not by[k]["gz_p_enu"]
                                                     or not by[k]["odom_p_ned"]])
                             + f"; gz poz arka ucu: {self.pose.backend} {self.pose.error}"),
                     status=FAIL, executed=True, metrics={"snapshots": snaps})
            return
        a, b = by["A"], by["B"]
        d_odom_enu = frames.ned_to_enu(np.subtract(b["odom_p_ned"], a["odom_p_ned"]))
        d_gz = np.subtract(b["gz_p_enu"], a["gz_p_enu"])
        pos_err = float(np.linalg.norm(d_odom_enu - d_gz))
        yaw_errs = {}
        att_errs = {}
        for s in snaps:
            if s["gz_q_enu_flu"] and s["odom_q_ned_frd"]:
                q_conv = frames.q_ned_frd_to_enu_flu(s["odom_q_ned_frd"])
                yaw_errs[s["label"]] = abs(frames.wrap_pi(frames.yaw_from_quat(q_conv) - frames.yaw_from_quat(s["gz_q_enu_flu"])))
                att_errs[s["label"]] = frames.quat_angle_between(q_conv, s["gz_q_enu_flu"])
        # Eksen kuralı testi EKF kestirim hatasından bağımsız olmalı: Gazebo yer gerçeğinde A->B yaw değişimi,
        # NED'de komut edilen +90° (doğuya dönüş) için ENU'da -90° olmalı. Mutlak yönelim farkı ise EKF yaw
        # kestirimini de içerir; o ayrı test (T06c) olarak raporlanır (VM koşuları: yerde ~7°, uçuşta azalıyor).
        dyaw_gz = frames.wrap_pi(frames.yaw_from_quat(b["gz_q_enu_flu"]) - frames.yaw_from_quat(a["gz_q_enu_flu"]))
        qa = frames.q_ned_frd_to_enu_flu(a["odom_q_ned_frd"])
        qb = frames.q_ned_frd_to_enu_flu(b["odom_q_ned_frd"])
        dyaw_odom = frames.wrap_pi(frames.yaw_from_quat(qb) - frames.yaw_from_quat(qa))
        north_ok = d_gz[1] > WAYPOINT_NORTH * 0.8 and abs(d_gz[0]) < 0.5  # kuzey = ENU +y
        # (1) dönüşüm: NED'de +90° olan odometri yaw değişimi ENU'da −90° olmalı (EKF hatasından bağımsız);
        # (2) tutarlılık: gerçek (gz) yaw değişimi aynı yönde ve odometriden < 5° farklı (fark EKF yaw kaymasıdır,
        # VM katalog koşusu zd850: gz −95.5°, odometri −91.1°).
        dyaw_ok = abs(frames.wrap_pi(dyaw_odom + math.pi / 2)) < YAW_TOL and abs(frames.wrap_pi(dyaw_odom - dyaw_gz)) < YAW_TOL
        ok = pos_err < POS_TOL and north_ok and dyaw_ok
        self.add(id="T06b", group="cerceve", name="ENU/NED + FLU/FRD canlı: Gazebo yer gerçeği vs PX4 odometri",
                 command="A->B yer değiştirmesi ve yaw değişimi: ned_to_enu / q_ned_frd_to_enu_flu(odom) ile gz pose",
                 expected=(f"|Δp_odom→ENU − Δp_gz| < {POS_TOL} m; kuzeye {WAYPOINT_NORTH} m = gz +y; odometrinin NED'deki "
                           f"+90° yaw değişimi ENU'ya çevrilince −90° (±{math.degrees(YAW_TOL):.0f}°); gz'deki gerçek "
                           f"yaw değişimi bundan < {math.degrees(YAW_TOL):.0f}° farklı"),
                 actual=(f"Δodom→ENU={np.round(d_odom_enu, 3).tolist()} Δgz={np.round(d_gz, 3).tolist()} "
                         f"hata={pos_err:.3f} m; Δyaw gz={math.degrees(dyaw_gz):.2f}°, Δyaw odom→ENU="
                         f"{math.degrees(dyaw_odom):.2f}°"),
                 status=PASS if ok else FAIL, executed=True,
                 metrics={"gz_pose_backend": self.pose.backend, "gz_pose_cli_fallback": self.pose.fallback_used,
                          "gz_pose_cb_errors": self.pose.cb_errors,
                          "pos_err_m": pos_err, "dyaw_gz_deg": math.degrees(dyaw_gz),
                          "dyaw_odom_deg": math.degrees(dyaw_odom), "snapshots": snaps})
        att_deg = {k: round(math.degrees(v), 2) for k, v in att_errs.items()}
        ok_c = max(att_errs.values(), default=9) < YAW_TOL
        self.add(id="T06c", group="cerceve", name="Mutlak yönelim: EKF (ENU/FLU'ya çevrilmiş) vs Gazebo yer gerçeği",
                 command="her anlık görüntüde quat_angle_between(q_ned_frd_to_enu_flu(odom.q), gz q)",
                 expected=f"yer, A, B, A2 anlarının hepsinde fark < {math.degrees(YAW_TOL):.0f}°",
                 actual=(f"fark (°) {att_deg}; yaw farkı (°) "
                         f"{ {k: round(math.degrees(v), 2) for k, v in yaw_errs.items()} }. Fark zamanla değişiyorsa "
                         "kaynağı sabit eksen dönüşümü değil EKF yaw kestirimidir"),
                 status=PASS if ok_c else FAIL, executed=True,
                 metrics={"att_err_deg": att_deg, "yaw_err_deg": {k: math.degrees(v) for k, v in yaw_errs.items()}})

    def t_baro_mav(self, mav):
        p_g = self.marks.get("p_ground")
        if p_g is None or "holdA0" not in self.marks:
            if p_g is not None:
                self.skip("T04c-mav", "sensor", "Barometre MAVLink SCALED_PRESSURE (ek kanıt)", "pymavlink",
                          "Δp ≈ −ρgh", "A tutma penceresi yok (uçuş tamamlanmadı)")
            return
        p_a = mav.mean_pressure(self.marks["holdA0"], self.marks["holdA1"])
        dh = self.marks.get("alt_A", TAKEOFF_ALT)
        expected_dp = -1.2 * 9.80665 * dh / 100.0  # hPa (ρ ≈ 1.2 kg/m³; dünya irtifasında ±%10)
        dp = (p_a - p_g) if p_a is not None else None
        ok = (800 < p_g < 1100) and dp is not None and abs(dp - expected_dp) < max(0.15, 0.5 * abs(expected_dp))
        self.add(id="T04c-mav", group="sensor", name="Barometre MAVLink SCALED_PRESSURE (ROS 2 dışı ek kanıt)",
                 command="pymavlink pasif udpin:127.0.0.1:14550, yer ve A tutma ortalaması",
                 expected=f"yer 800–1100 hPa; Δp ≈ −ρgΔh = {expected_dp:.3f} hPa (±max(0.15, %50))",
                 actual=f"yer={p_g:.2f} hPa, A={p_a if p_a is None else round(p_a, 2)} hPa, Δp={dp if dp is None else round(dp, 3)} hPa, Δh={dh:.2f} m",
                 status=PASS if ok else FAIL, executed=True)

    # ---- T08 QGC ---------------------------------------------------------------------------
    def qgc_start(self) -> dict:
        out = self.sess.px4_command(["mavlink", "start", "-u", "18571", "-o", "14550", "-t", self.a.qgc_target,
                                     "-r", "400000"])
        return {"cmd": "mavlink start -u 18571 -o 14550 -t <qgc_ip> -r 400000 (mod varsayılan: Normal)", "out": out[-300:]}

    def t_qgc(self, started):
        if not started:
            self.skip("T08", "qgc", "QGroundControl telemetri bağlantısı", "--qgc-target <ip>",
                      "QGC heartbeat'i PX4 tarafından görülür",
                      "ATLANDI: --qgc-target verilmedi (QGC bu koşuda bağlanmadı)")
            return
        st = self.sess.px4_command(["mavlink", "status"])
        blocks = st.split("instance #")
        mine = [b for b in blocks if "18571" in b or "partner IP" in b and "127.0.0.1" not in b]
        hb = any("GCS heartbeat valid" in b for b in mine)
        rx = None
        for b in mine:
            for line in b.splitlines():
                if line.strip().startswith("rx:"):
                    rx = line.strip()
        self.add(id="T08", group="qgc", name="QGroundControl telemetri bağlantısı (ana makine)",
                 command=started["cmd"] + "; mavlink status",
                 expected="QGC'ye açılan örnekte 'GCS heartbeat valid' ve rx > 0 B/s",
                 actual=f"heartbeat={hb}; {rx}; başlatma çıktısı: {started['out'][:120]}",
                 status=PASS if hb else FAIL, executed=True, metrics={"status_excerpt": "".join(mine)[-1500:]})

    def t_mav_gcs(self, mav):
        hb = mav.rate("HEARTBEAT")
        att = mav.rate("ATTITUDE")
        ok = 0.5 < hb < 2.0 and att > 5
        self.add(id="T08b", group="qgc", name="MAVLink GCS akışı (VM içi pasif dinleyici, QGC yerine geçmez)",
                 command="pymavlink udpin:127.0.0.1:14550 (hiç mesaj göndermez)",
                 expected="HEARTBEAT ~1 Hz, ATTITUDE > 5 Hz",
                 actual=f"HEARTBEAT {hb:.2f} Hz, ATTITUDE {att:.1f} Hz, tipler={len(mav.counts)} {mav.error}",
                 status=PASS if ok else FAIL, executed=True, metrics={"counts": dict(mav.counts)})

    # ---- T09 / T10 -------------------------------------------------------------------------
    def t_perf(self, res, gzs):
        r = res.report()
        g = gzs.report() if gzs else {"rtf": {"count": 0}, "note": "sih: Gazebo yok"}
        rtf_mean = g["rtf"].get("mean")
        ack = getattr(self, "ack_latency", {})
        ok = r["samples"] > 5 and (rtf_mean is None or rtf_mean >= 0.8) and (r["sys_mem_avail_gb_min"] or 0) > 0.3
        if gzs is None:
            ok = ok and False
        self.add(id="T09", group="performans", name="CPU, RAM, RTF ve haberleşme gecikmesi",
                 command="psutil 1 Hz (oturum süreç grupları) + /world/<w>/stats + T02 ack gecikmesi",
                 expected="RTF ort >= 0.8; boş RAM > 0.3 GB; ölçümler kaydedildi",
                 actual=(f"RTF {g['rtf']}; sistem CPU % {r['sys_cpu_pct']}; RAM kullanılan GB {r['sys_mem_used_gb']}, "
                         f"en az boş {r['sys_mem_avail_gb_min']} GB; bileşenler {self._perf_short(r)}; ack ms {ack}"),
                 status=PASS if ok else (SKIP if gzs is None else FAIL), executed=gzs is not None,
                 metrics={"resources": r, "gz": g, "ack_latency_ms": ack},
                 note="" if gzs else "sih ön denemesi: RTF ölçülemez")

    @staticmethod
    def _perf_short(r):
        return {k: f"CPU% p50 {v['cpu_pct'].get('p50')} / RSS MB p50 {v['rss_mb'].get('p50')}"
                for k, v in r["per_component"].items()}

    def t_cleanup(self, leftovers):
        log = self.sess.logs.get("px4")
        errs = []
        if log and log.exists():
            errs = [ln for ln in log.read_text(errors="replace").splitlines() if "ERROR" in ln][:20]
        self.add(id="T10", group="tekrar", name="Temiz kapanış ve PX4 hata satırları",
                 command="SitlSession.stop(): yalnız kendi süreç grupları",
                 expected="artık süreç yok; PX4 logunda ERROR satırı yok",
                 actual=f"artık={leftovers}; ERROR satırları={len(errs)} {errs[:5]}",
                 status=PASS if not leftovers and not errs else FAIL, executed=True, metrics={"errors": errs})


def main_run(args) -> int:
    return Runner(args).run()

