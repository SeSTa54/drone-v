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
    ("f450", ["airframe", "dronev_manifest.json", "fizik_sonucu.json", "meshes", "model.config", "model.sdf"]),
    ("f450_ap", ["ardupilot.parm", "dronev_manifest.json", "dunya.sdf", "fizik_sonucu.json", "meshes",
                 "model.config", "model.sdf"]),
])
def test_paket_ve_yeniden_uretim(fx, beklenen, request, tmp_path):
    cb = request.getfixturevalue(fx)
    fs = fizik_hesapla(cb)
    hedef = paket_yaz(cb, fs, tmp_path, yollar.SABLONLAR, zip_=True)
    (hedef / "elle.txt").write_text("silinmeli")
    hedef = paket_yaz(cb, fs, tmp_path, yollar.SABLONLAR)
    assert sorted(p.name for p in hedef.iterdir()) == beklenen
    assert (tmp_path / f"{cb.build.model_adi}.zip").exists()
    assert not [p for p in tmp_path.iterdir() if p.name.startswith(".")]  # K39: geçici dizin kalmaz


def test_manifest_elle_duzenlemeyi_yakalar(f450, tmp_path):
    """K39: manifest dosya özetlerini ve girdi kayıt özetlerini taşır; değişiklik, eksik ve fazla dosya yakalanır."""
    import json

    from dronev.sdf.paket import MANIFEST, paket_dogrula

    hedef = paket_yaz(f450, fizik_hesapla(f450), tmp_path, yollar.SABLONLAR)
    m = json.loads((hedef / MANIFEST).read_text(encoding="utf-8"))
    assert {d["yol"] for d in m["dosyalar"]} >= {"model.sdf", "model.config", "fizik_sonucu.json"}
    assert m["girdiler"]["itki"][0] == f450.itki.id and len(m["girdiler"]["build"]) == 64
    assert paket_dogrula(hedef) == []
    sdf = hedef / "model.sdf"
    sdf.write_text(sdf.read_text().replace("<mass>", "<mass>1", 1))
    (hedef / "elle.txt").write_text("x")
    sorunlar = paket_dogrula(hedef)
    assert any("model.sdf" in s and "değişmiş" in s for s in sorunlar) and any("elle.txt" in s for s in sorunlar)


def test_manifest_revizyon_yayin_ve_itki_raporu(f450, tmp_path):
    """K70: içerik revizyonu (aynı içerik → aynı revizyon), politika revizyonu, local_only, itki raporu özeti."""
    import json

    from dronev.sdf.paket import MANIFEST, paket_dogrula

    a = paket_yaz(f450, fizik_hesapla(f450), tmp_path / "a", yollar.SABLONLAR)
    b = paket_yaz(f450, fizik_hesapla(f450), tmp_path / "b", yollar.SABLONLAR)
    ma = json.loads((a / MANIFEST).read_text(encoding="utf-8"))
    mb = json.loads((b / MANIFEST).read_text(encoding="utf-8"))
    assert ma["revizyon"] == mb["revizyon"] and len(ma["revizyon"]) == 16
    assert ma["yayin_durumu"] == "local_only" and ma["politika_revizyonu"].startswith("dronev-")
    if (yollar.VERI / "ham" / f"{f450.itki.id}.json").is_file():
        assert ma["itki_raporu"]["status_by_use"]["gazebo_mapping"] in {"incomplete", "rejected", "review"}
    ma["revizyon"] = "0" * 16
    (a / MANIFEST).write_text(json.dumps(ma), encoding="utf-8")
    assert any("revizyon" in s for s in paket_dogrula(a))


def test_basarisiz_uretim_eski_paketi_bozmaz(f450, tmp_path, monkeypatch):
    from dronev.sdf import paket as paket_mod

    hedef = paket_yaz(f450, fizik_hesapla(f450), tmp_path, yollar.SABLONLAR)
    once = (hedef / "model.sdf").read_text()

    def bozuk(*a, **k):
        raise SdfHatasi("yapay hata")

    monkeypatch.setattr(paket_mod, "sdf_dogrula", bozuk)
    with pytest.raises(SdfHatasi):
        paket_yaz(f450, fizik_hesapla(f450), tmp_path, yollar.SABLONLAR)
    assert (hedef / "model.sdf").read_text() == once
    assert sorted(p.name for p in tmp_path.iterdir()) == [f450.build.model_adi]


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


def test_thr_mdl_fac_analitik():
    """K38: c=0 ise r(x)=x² → f=1; c=0.15 (x500 150/1000) için f≈0.666, model hatası ≤ c²."""
    from dronev.sdf.motor_modeli import thr_mdl_fac

    assert thr_mdl_fac(0.0) == pytest.approx(1.0)
    f = thr_mdl_fac(0.15)
    assert f == pytest.approx(0.6663, abs=1e-3)
    hata = max(abs(f * x * x + (1 - f) * x - (0.15 + 0.85 * x) ** 2) for x in [i / 100 for i in range(101)])
    assert hata <= 0.0225 + 1e-9


def test_px4_itki_egrisi_secimli(f450, tmp_path):
    fs = fizik_hesapla(f450)
    assert f450.build.px4_itki_egrisi  # K38: varsayılan açık
    kapali_cb = f450.model_copy(update={"build": f450.build.model_copy(update={"px4_itki_egrisi": False})})
    kapali = (next((paket_yaz(kapali_cb, fs, tmp_path / "a", yollar.SABLONLAR) / "airframe").iterdir())).read_text()
    assert "param set-default THR_MDL_FAC" not in kapali and "önerilen THR_MDL_FAC" in kapali
    acik = (next((paket_yaz(f450, fs, tmp_path / "b", yollar.SABLONLAR) / "airframe").iterdir())).read_text()
    p = {l.split()[2]: float(l.split()[3]) for l in acik.splitlines() if l.startswith("param set-default")
         and l.split()[3].replace(".", "").replace("-", "").isdigit()}
    q = {l.split()[2]: float(l.split()[3]) for l in kapali.splitlines() if l.startswith("param set-default")
         and l.split()[3].replace(".", "").replace("-", "").isdigit()}
    f, u = p["THR_MDL_FAC"], q["MPC_THR_HOVER"]
    assert p["MPC_THR_HOVER"] == pytest.approx(f * u * u + (1 - f) * u, rel=1e-6)
    assert p["MPC_THR_HOVER"] < u  # itki uzayında hover daha düşük


def test_islenmis_mesh_onbellekten_gelir(f450, tmp_path, monkeypatch):
    """K46: aynı girdiyle ikinci üretim mesh hattını çalıştırmaz; sonuç bayt bayt aynı."""
    from dronev.sdf import paket as pk

    a = pk.paket_yaz(f450, fizik_hesapla(f450), tmp_path / "a", yollar.SABLONLAR)
    monkeypatch.setattr("dronev.mesh.mesh_isle", lambda *a, **k: (_ for _ in ()).throw(AssertionError("hat çalıştı")))
    b = pk.paket_yaz(f450, fizik_hesapla(f450), tmp_path / "b", yollar.SABLONLAR)
    for f in (a / "meshes").iterdir():
        assert (b / "meshes" / f.name).read_bytes() == f.read_bytes()


def test_carpisma_merkezi_kayar_ve_kalkis_yuksekligi(f450):
    """K49: iniş takımlı gövdede çarpışma kutusu base_link'e göre aşağı kayar; model kutunun altı zeminde başlar."""
    s = f450.sase.model_copy(update={"carpisma_kutusu_m": (0.5, 0.5, 0.25), "carpisma_merkezi_m": (0.0, 0.0, -0.08)})
    cb = f450.model_copy(update={"sase": s})
    kok = ET.fromstring(sdf_uret(cb, fizik_hesapla(cb), yollar.SABLONLAR))
    poz = kok.find(".//collision[@name='govde_carpisma']/pose").text.split()
    assert np.allclose([float(v) for v in poz[:3]], (0.0, 0.0, -0.08))
    model_z = float(kok.find("./model/pose").text.split()[2])
    assert model_z == pytest.approx(0.125 + 0.08 + 0.01)


@pytest.mark.parametrize("motor_id,beklenen", [("tmotor_mn2806_kv400", (0.017, 0.018)),
                                               ("sunnysky_x2212_kv980", (0.014, 0.024)),
                                               ("bilinmeyen_motor", (0.017, 0.032))])
def test_motor_gorsel_boyutu(motor_id, beklenen):
    from dronev.sdf.sablon import motor_gorsel_boyutu
    assert np.allclose(motor_gorsel_boyutu(motor_id), beklenen)


def test_pakette_motor_ve_pervane_gorseli(f450, tmp_path):
    """K51: her rotor için gövdede motor çanı, rotor link'inde çanın üstünde yöne göre pervane mesh'i. K80: F450
    mesh'i motorları içerdiği için (motor_dahil) çan yalnız mesh'siz kayıtta çizilir."""
    pytest.importorskip("trimesh")
    for cb, can in ((f450, 0), (f450.model_copy(update={"sase": f450.sase.model_copy(update={"mesh": None})}), 4)):
        hedef = paket_yaz(cb, fizik_hesapla(cb), tmp_path / str(can), yollar.SABLONLAR)
        kok = ET.parse(hedef / "model.sdf").getroot()
        assert len([v for v in kok.findall(".//link[@name='base_link']/visual")
                    if v.find("geometry/cylinder") is not None]) == can
    for r in sorted(f450.sase.hardpointler, key=lambda h: h.motor_no):
        uri = kok.find(f".//link[@name='rotor_{r.motor_no}']/visual/geometry/mesh/uri").text
        assert uri.endswith(f"pervane_{r.yon.value.lower()}.dae") and (hedef / "meshes" / uri.rsplit("/", 1)[1]).exists()


def test_renkli_mesh_sdf_malzemesi_basmaz(f450):
    """K52: gövde mesh'i kendi malzemelerini taşıyorsa SDF tek tip gri malzeme basmaz."""
    from dronev.sdf.paket import baglam, ortam
    bag = baglam(f450, fizik_hesapla(f450))
    bag["m"] |= {"gorsel_mesh": "g.dae", "pervane_mesh": None, "mesh_uyarilari": []}
    for renkli, beklenen in ((True, None), (False, "0.3 0.3 0.3 1")):
        bag["m"]["gorsel_renkli"] = renkli
        kok = ET.fromstring(ortam(yollar.SABLONLAR).get_template("model.sdf.j2").render(**bag))
        mat = kok.find(".//visual[@name='govde_gorsel']/material/diffuse")
        assert (mat.text if mat is not None else None) == beklenen


def test_konveks_carpisma_sdf(f450):
    """K62: konveks çarpışma parçaları varsa kutu yerine her parça ayrı mesh <collision> olur."""
    from dronev.sdf.paket import baglam, ortam
    bag = baglam(f450, fizik_hesapla(f450))
    bag["m"] |= {"gorsel_mesh": "g.dae", "pervane_mesh": None, "mesh_uyarilari": [], "gorsel_renkli": True}
    kok = ET.fromstring(ortam(yollar.SABLONLAR).get_template("model.sdf.j2").render(**bag))
    assert kok.find(".//collision[@name='govde_carpisma']/geometry/box") is not None
    bag["m"]["carpisma_mesh"] = [{"tur": "mesh", "dosya": "a_carpisma_00.stl"},
                                 {"tur": "kutu", "boyut": [0.1, 0.02, 0.03], "merkez": [0.05, 0.1, -0.2]}]
    kok = ET.fromstring(ortam(yollar.SABLONLAR).get_template("model.sdf.j2").render(**bag))
    govde = [c for c in kok.iter("collision") if c.get("name", "").startswith("govde")]
    assert [c.get("name") for c in govde] == ["govde_konveks_0", "govde_konveks_1"]
    assert govde[0].find("geometry/mesh/uri").text.endswith("/meshes/a_carpisma_00.stl")
    assert govde[1].find("geometry/box/size") is not None and govde[1].find("pose") is not None


def test_mesh_motorlu_temsili_motor_yok(f450):
    """K65: mesh motorları içeriyorsa (motor_dahil) temsili motor çanı çizilmez, pervane hardpoint'in hemen üstünde."""
    from dronev.sdf.paket import baglam, ortam
    pm = {"CW": "p_cw.dae", "CCW": "p_ccw.dae"}
    bag = baglam(f450, fizik_hesapla(f450))
    bag["m"] |= {"gorsel_mesh": "g.dae", "pervane_mesh": pm, "mesh_uyarilari": [], "gorsel_renkli": True,
                 "motor_meshte": False}
    sablon = ortam(yollar.SABLONLAR).get_template("model.sdf.j2")
    kok = ET.fromstring(sablon.render(**bag))
    assert kok.find(".//visual[@name='motor_1_gorsel']") is not None
    bag["m"]["motor_meshte"] = True
    kok = ET.fromstring(sablon.render(**bag))
    assert kok.find(".//visual[@name='motor_1_gorsel']") is None
    poz = kok.find(".//link[@name='rotor_1']/visual/pose")
    assert poz is not None and float(poz.text.split()[2]) == pytest.approx(0.006)
