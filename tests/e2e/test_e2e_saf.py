"""dronev_e2e saf modülleri: ROS 2, PX4 veya Gazebo gerektirmez (CI'da çalışır)."""

import json
import math

import numpy as np
import pytest
from dronev_e2e import frames, msgcompat, stats
from dronev_e2e.report import catalog_matrix, run_section
from dronev_e2e.results import FAIL, PASS, SKIP, Ledger, TestResult, load


def test_ned_enu_ve_frd_flu_vektorleri():
    assert frames.ned_to_enu([1, 2, 3]).tolist() == [2, 1, -3]
    assert frames.enu_to_ned(frames.ned_to_enu([0.3, -2, 5])).tolist() == pytest.approx([0.3, -2, 5])
    assert frames.frd_to_flu([1, 2, 3]).tolist() == [1, -2, -3]


@pytest.mark.parametrize("yaw_ned_deg", [0, 45, 90, 135, 180, -90, -30])
def test_yaw_donusumu_kuaterniyonla_tutarli(yaw_ned_deg):
    y = math.radians(yaw_ned_deg)
    q_ned = [math.cos(y / 2), 0, 0, math.sin(y / 2)]
    q_enu = frames.q_ned_frd_to_enu_flu(q_ned)
    assert frames.wrap_pi(frames.yaw_from_quat(q_enu) - frames.yaw_ned_to_enu(y)) == pytest.approx(0, abs=1e-12)


def test_rastgele_kuaterniyon_gidis_donus_ve_matris_esdegerligi():
    rng = np.random.default_rng(0)
    for _ in range(100):
        q = rng.normal(size=4)
        q /= np.linalg.norm(q)
        q2 = frames.q_enu_flu_to_ned_frd(frames.q_ned_frd_to_enu_flu(q))
        assert frames.quat_angle_between(q, q2) < 1e-9
        r_enu = frames.quat_to_rot(frames.q_ned_frd_to_enu_flu(q))
        # FLU gövdede bir vektörü ENU'ya döndürmek = FRD'ye çevir, NED'e döndür, ENU'ya çevir
        v = rng.normal(size=3)
        assert r_enu @ v == pytest.approx(frames.ned_to_enu(frames.quat_to_rot(q) @ frames.flu_to_frd(v)))


def test_yercekimi_tepkisi_frd_flu_isareti():
    # Yerde duran IMU özgül kuvveti: FRD'de a_z = -g, ROS (FLU) sensor_msgs/Imu'da +g
    assert frames.frd_to_flu([0, 0, -9.81])[2] == pytest.approx(9.81)


def test_rate_stats_kayip_ve_boşluk():
    st = np.arange(0, 1_000_000, 4000)  # 250 Hz, 1 s
    st = np.delete(st, [50, 51, 120])  # 3 örnek kayıp
    rs = stats.rate_stats(st * 1e-6, st)
    assert rs.est_missing == 3
    assert rs.count == 247
    assert rs.stamp_hz == pytest.approx(246 / 0.996, rel=1e-6)
    assert rs.non_monotonic == 0


def test_rate_limit_dizilimi_kayip_sayilmaz():
    # 125 Hz kaynak, 100 Hz sınır: 8/16 ms dizilimi (bulut ön denemesinde vehicle_odometry)
    st, t = [], 0
    for i in range(200):
        t += 8000 if i % 4 else 16000
        st.append(t)
    assert stats.rate_stats(np.array(st) * 1e-6, st, gap_factor=2.5).est_missing == 0
    assert stats.rate_stats(np.array(st) * 1e-6, st, gap_factor=1.5).est_missing > 0


def test_msg_imzasi_sabit_ve_alan_farki_ayirir(tmp_path):
    a, b = tmp_path / "px4", tmp_path / "ros"
    a.mkdir()
    b.mkdir()
    (a / "VehicleStatus.msg").write_text("uint32 MESSAGE_VERSION = 4\nuint64 timestamp # zaman\nuint8 nav_state\n")
    (b / "VehicleStatus.msg").write_text("uint32 MESSAGE_VERSION = 3\nuint64 timestamp\nuint8 nav_state\n")
    (a / "VehicleCommand.msg").write_text("uint64 timestamp\nuint16 VEHICLE_CMD_X = 1\n")
    (b / "VehicleCommand.msg").write_text("uint64 timestamp\nuint16 VEHICLE_CMD_X = 1\nuint16 VEHICLE_CMD_Y = 2\n")
    (a / "SensorGps.msg").write_text("uint64 timestamp\nfloat64 latitude_deg\n")
    (b / "SensorGps.msg").write_text("uint64 timestamp\nfloat32 latitude_deg\n")
    rep = msgcompat.compare(msgcompat.load_dir(a), msgcompat.load_dir(b))
    assert rep.version_mismatch == ["VehicleStatus"]
    assert rep.constant_only == ["VehicleCommand"]
    assert rep.field_mismatch == ["SensorGps"]
    assert not rep.compatible
    defs = msgcompat.load_dir(a)
    assert msgcompat.expected_topic("/fmu/out/vehicle_status", "VehicleStatus", defs) == "/fmu/out/vehicle_status_v4"
    assert msgcompat.expected_topic("/fmu/in/vehicle_command", "VehicleCommand", defs) == "/fmu/in/vehicle_command"


def test_calistirilmayan_test_gecti_olamaz(tmp_path):
    with pytest.raises(ValueError):
        TestResult(id="X", group="g", name="n", command="c", expected="e", status=PASS, executed=False).validate()
    with pytest.raises(ValueError):
        TestResult(id="X", group="g", name="n", command="c", expected="e", status=SKIP).validate()
    led = Ledger(tmp_path / "r.json", {"run": {"backend": "gz"}}, {"model": "m"})
    led.add(TestResult(id="T1", group="g", name="n", command="c", expected="e", actual="ok", status=PASS, executed=True))
    led.add(TestResult(id="T2", group="g", name="n", command="c", expected="e", actual="yok", status=SKIP))
    led.add(TestResult(id="T3", group="g", name="n", command="c", expected="e", actual="x", status=FAIL, executed=True))
    data = load(tmp_path / "r.json")
    assert [r["status"] for r in data["results"]] == [PASS, SKIP, FAIL]
    md = run_section(data)
    assert "**GEÇTİ**" in md and "**ATLANDI**" in md and "**KALDI**" in md
    assert "✓ | – | ✗" in catalog_matrix([data])
    json.dumps(data)


def test_damga_sicramasi_kayip_sayilmaz():
    # Mesajlar aralıksız gelir (alış 4 ms), ama senkron düzeltmesi damgayı 40 ms ileri atar
    recv = np.arange(0, 1.0, 0.004)
    st = (recv * 1e6).astype(np.int64)
    st[100:] += 40_000
    rs = stats.rate_stats(recv, st)
    assert rs.est_missing == 0 and rs.stamp_jumps == 1
    # Gerçek kayıp: hem alışta hem damgada 3 örnek yok
    keep = np.r_[0:100, 103:250]
    rs2 = stats.rate_stats(recv[keep], (recv[keep] * 1e6).astype(np.int64))
    assert rs2.est_missing == 3
