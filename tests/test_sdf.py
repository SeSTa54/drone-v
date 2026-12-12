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


def _f(e, yol):
    return float(e.find(yol).text)


def test_yapi(f450, sdf):
    m = sdf.find("model")
    assert m.get("name") == "f450_3s"
    assert len([j for j in m.findall("joint") if j.get("type") == "revolute"]) == 4
    assert len([p for p in m.findall("plugin") if "lift-drag" in p.get("filename")]) == 8
    assert not [p for p in m.iter("plugin") if p.get("filename").startswith("ignition")]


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


def test_ardupilot_kanallari(f450, sdf):
    ap = next(p for p in sdf.find("model").findall("plugin") if p.get("name") == "ArduPilotPlugin")
    kanallar = {int(c.get("channel")): c for c in ap.findall("control")}
    assert sorted(kanallar) == [0, 1, 2, 3]
    for h in f450.sase.hardpointler:
        c = kanallar[h.motor_no - 1]
        assert c.find("jointName").text == f"rotor_{h.motor_no}_joint"
        isaret = 1 if h.yon.value == "CCW" else -1
        assert float(c.find("multiplier").text) == pytest.approx(isaret * f450.itki.omega_max_rad_s)


def test_lift_drag_kalibrasyonu_kf_ile_eslesir(f450):
    b = LiftDragStratejisi().baglam(f450, fizik_hesapla(f450))
    cp = CP_ORANI * f450.itki.pervane_inc * INC_M / 2
    w = f450.itki.omega_max_rad_s
    assert LiftDragStratejisi.tahmini_itki(b["ld"]["area"], cp, w) == pytest.approx(f450.itki.kf * w * w)


def test_mmm_su_an_reddedilir():
    with pytest.raises(SdfHatasi, match="K13"):
        strateji_sec(MotorModeli.MMM)


def test_moment_sabiti_k12():
    assert moment_sabiti(2.08e-7, 1.3e-5) == pytest.approx(0.016)


def test_paket_ve_yeniden_uretim(f450, tmp_path):
    fs = fizik_hesapla(f450)
    hedef = paket_yaz(f450, fs, tmp_path, yollar.SABLONLAR, zip_=True)
    (hedef / "elle.txt").write_text("silinmeli")
    hedef = paket_yaz(f450, fs, tmp_path, yollar.SABLONLAR)
    assert sorted(p.name for p in hedef.iterdir()) == [
        "ardupilot.parm", "dunya.sdf", "fizik_sonucu.json", "meshes", "model.config", "model.sdf"]
    assert (tmp_path / "f450_3s.zip").exists()


def test_yapisal_kontrol_sifir_atalet_yakalar(f450):
    metin = sdf_uret(f450, fizik_hesapla(f450), yollar.SABLONLAR)
    import re
    bozuk = re.sub(r"<izz>[^<]+</izz>", "<izz>0</izz>", metin, count=1)
    with pytest.raises(SdfHatasi, match="izz"):
        yapisal_kontrol(bozuk, 4)
