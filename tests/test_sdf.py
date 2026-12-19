import xml.etree.ElementTree as ET

import numpy as np
import pytest

from dronev import yollar
from dronev.fizik import fizik_hesapla
from dronev.fizik.atalet import paralel_eksen
from dronev.hatalar import SdfHatasi
from dronev.sabitler import INC_M
from dronev.sdf import paket_yaz, sdf_uret
from dronev.sdf.dogrula import yapisal_kontrol
from dronev.sdf.motor_modeli import CP_ORANI, LiftDragStratejisi, moment_sabiti, strateji_sec
from dronev.sema import MotorModeli


@pytest.fixture(scope="module")
def sdf(f450):
    return ET.fromstring(sdf_uret(f450, fizik_hesapla(f450), yollar.SABLONLAR))


@pytest.fixture(scope="module")
def sdf_ap(f450_ap):
    return ET.fromstring(sdf_uret(f450_ap, fizik_hesapla(f450_ap), yollar.SABLONLAR))


def _f(e, yol):
    return float(e.find(yol).text)


def test_yapi_px4(sdf):
    m = sdf.find("model")
    assert m.get("name") == "f450_3s"
    assert len([j for j in m.findall("joint") if j.get("type") == "revolute"]) == 4
    assert len([p for p in m.findall("plugin") if "multicopter-motor-model" in p.get("filename")]) == 4
    assert not [p for p in m.findall("plugin") if p.get("name") == "ArduPilotPlugin"]
    assert not [p for p in m.iter("plugin") if p.get("filename").startswith("ignition")]


def test_yapi_ardupilot(sdf_ap):
    m = sdf_ap.find("model")
    assert len([p for p in m.findall("plugin") if "lift-drag" in p.get("filename")]) == 8
    assert len([p for p in m.findall("plugin") if p.get("name") == "ArduPilotPlugin"]) == 1


def test_px4_motor_eklentileri(f450, sdf):
    mmm = {int(p.find("motorNumber").text): p for p in sdf.find("model").findall("plugin")
           if "multicopter-motor-model" in p.get("filename")}
    assert sorted(mmm) == [0, 1, 2, 3]
    for h in f450.sase.hardpointler:
        p = mmm[h.motor_no - 1]
        assert p.find("jointName").text == f"rotor_{h.motor_no}_joint"
        assert p.find("turningDirection").text == h.yon.value.lower()
        assert _f(p, "motorConstant") == pytest.approx(f450.itki.kf)
        assert _f(p, "momentConstant") == pytest.approx(f450.itki.km / f450.itki.kf)
        assert _f(p, "maxRotVelocity") == pytest.approx(f450.itki.omega_max_rad_s)
        assert p.find("commandSubTopic").text == "command/motor_speed"


def test_px4_airframe(f450, tmp_path):
    fs = fizik_hesapla(f450)
    cog = fs.cog_m
    hedef = paket_yaz(f450, fs, tmp_path, yollar.SABLONLAR)
    (af,) = (hedef / "airframe").iterdir()
    no, ad = af.name.split("_gz_")
    assert ad == "f450_3s" and 4900 <= int(no) <= 4999
    metin = af.read_text()
    params = dict(l.split()[2:4] for l in metin.splitlines() if l.startswith("param set-default"))
    assert params["CA_ROTOR_COUNT"] == "4"
    for h in f450.sase.hardpointler:  # ENU -> FRD, CoG'ye göre (K36)
        i = h.motor_no - 1
        assert float(params[f"CA_ROTOR{i}_PX"]) == pytest.approx(h.xyz_m[0] - cog[0], abs=1e-8)
        assert float(params[f"CA_ROTOR{i}_PY"]) == pytest.approx(-(h.xyz_m[1] - cog[1]), abs=1e-8)
        assert float(params[f"CA_ROTOR{i}_PZ"]) == pytest.approx(-(h.xyz_m[2] - cog[2]), abs=1e-8)
        isaret = 1 if h.yon.value == "CCW" else -1
        assert float(params[f"CA_ROTOR{i}_KM"]) == pytest.approx(isaret * f450.itki.km / f450.itki.kf)
        assert params[f"SIM_GZ_EC_FUNC{h.motor_no}"] == str(100 + h.motor_no)
    assert 0.1 <= float(params["MPC_THR_HOVER"]) <= 0.8
    assert "PX4_SIM_MODEL=${PX4_SIM_MODEL:=f450_3s}" in metin


def test_px4_imu_donuksuz_ardupilot_180(sdf, sdf_ap):
    imu = next(s for s in sdf.iter("sensor") if s.get("type") == "imu")
    imu_ap = next(s for s in sdf_ap.iter("sensor") if s.get("type") == "imu")
    assert imu.find("pose").text.split()[3:] == ["0", "0", "0"]
    assert imu_ap.find("pose").text.split()[3:] == ["180", "0", "0"]


def test_toplam_kutle_korunur(f450, sdf):
    fs = fizik_hesapla(f450)
    toplam = sum(_f(l, "inertial/mass") for l in sdf.find("model").findall("link"))
    assert toplam == pytest.approx(fs.toplam_kutle_kg, rel=1e-6)


def test_base_link_ataleti_fizikle_tutarli(f450, sdf):
    """base_link + pervane nokta kütleleri, fizik sonucunun toplam ataletini verir."""
    fs = fizik_hesapla(f450)
    m = sdf.find("model")
    b = m.find("link[@name='base_link']/inertial")
    cog_b = np.array([float(x) for x in b.find("pose").text.split()[:3]])
    I_b = np.diag([_f(b, f"inertia/{k}") for k in ("ixx", "iyy", "izz")])
    cog = np.array(fs.cog_m)
    I = paralel_eksen(I_b, _f(b, "mass"), cog_b - cog)
    for h in f450.sase.hardpointler:
        I += paralel_eksen(np.zeros((3, 3)), f450.itki.pervane_kutle_kg, np.array(h.xyz_m) - cog)
    assert np.allclose(I, np.array(fs.atalet_3x3), rtol=1e-6, atol=1e-12)


def test_ardupilot_kanallari(f450_ap, sdf_ap):
    f450 = f450_ap
    ap = next(p for p in sdf_ap.find("model").findall("plugin") if p.get("name") == "ArduPilotPlugin")
    kanallar = {int(c.get("channel")): c for c in ap.findall("control")}
    assert sorted(kanallar) == [0, 1, 2, 3]
    for h in f450.sase.hardpointler:
        c = kanallar[h.motor_no - 1]
        assert c.find("jointName").text == f"rotor_{h.motor_no}_joint"
        isaret = 1 if h.yon.value == "CCW" else -1
        assert float(c.find("multiplier").text) == pytest.approx(isaret * f450.itki.omega_max_rad_s)


def test_lift_drag_kalibrasyonu_kf_ile_eslesir(f450_ap):
    f450 = f450_ap
    b = LiftDragStratejisi().baglam(f450, fizik_hesapla(f450))
    cp = CP_ORANI * f450.itki.pervane_inc * INC_M / 2
    w = f450.itki.omega_max_rad_s
    assert LiftDragStratejisi.tahmini_itki(b["ld"]["area"], cp, w) == pytest.approx(f450.itki.kf * w * w)


def test_ardupilot_ile_mmm_reddedilir(f450_ap):
    from pydantic import ValidationError
    with pytest.raises(ValidationError, match="K13"):
        f450_ap.build.model_validate(f450_ap.build.model_dump() | {"motor_modeli": "multicopter_motor_model"})


def test_strateji_secimi():
    assert strateji_sec(MotorModeli.MMM).ad == MotorModeli.MMM
    assert strateji_sec(MotorModeli.LIFT_DRAG).ad == MotorModeli.LIFT_DRAG


def test_moment_sabiti_k12():
    assert moment_sabiti(2.08e-7, 1.3e-5) == pytest.approx(0.016)


@pytest.mark.parametrize("fx,beklenen", [
    ("f450", ["airframe", "fizik_sonucu.json", "meshes", "model.config", "model.sdf"]),
    ("f450_ap", ["ardupilot.parm", "dunya.sdf", "fizik_sonucu.json", "meshes", "model.config", "model.sdf"]),
])
def test_paket_ve_yeniden_uretim(fx, beklenen, request, tmp_path):
    cb = request.getfixturevalue(fx)
    fs = fizik_hesapla(cb)
    hedef = paket_yaz(cb, fs, tmp_path, yollar.SABLONLAR, zip_=True)
    (hedef / "elle.txt").write_text("silinmeli")
    hedef = paket_yaz(cb, fs, tmp_path, yollar.SABLONLAR)
    assert sorted(p.name for p in hedef.iterdir()) == beklenen
    assert (tmp_path / f"{cb.build.model_adi}.zip").exists()


def test_yapisal_kontrol_sifir_atalet_yakalar(f450):
    metin = sdf_uret(f450, fizik_hesapla(f450), yollar.SABLONLAR)
    import re
    bozuk = re.sub(r"<izz>[^<]+</izz>", "<izz>0</izz>", metin, count=1)
    with pytest.raises(SdfHatasi, match="izz"):
        yapisal_kontrol(bozuk, 4)


def test_sensor_gurultusu_px4_stale_olmaz(sdf, sdf_ap):
    """K31: gürültüsüz IMU/baro/mag değerleri PX4 doğrulayıcısında STALE sayılır, EKF2 başlamaz."""
    for kok in (sdf, sdf_ap):
        b = kok.find("model/link[@name='base_link']")
        imu = b.find("sensor[@name='imu_sensor']/imu")
        for yol in ("angular_velocity/x", "angular_velocity/z", "linear_acceleration/y"):
            assert float(imu.find(yol + "/noise/stddev").text) > 0
        assert float(b.find("sensor[@name='air_pressure_sensor']/air_pressure/pressure/noise/stddev").text) > 0
        assert float(b.find("sensor[@name='magnetometer_sensor']/magnetometer/x/noise/stddev").text) > 0
    assert sdf.find("model/link/sensor[@name='imu_sensor']/update_rate").text == "250"
