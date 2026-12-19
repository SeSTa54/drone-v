"""Gerçek ürün örneği: Readytosky ZD680 + T-Motor MN3508 KV380 15x5 (4S) → PX4 Gazebo modeli."""

import json

import numpy as np
import pytest

from dronev import yollar
from dronev.cli import main
from dronev.fizik import fizik_hesapla
from dronev.sabitler import G
from dronev.sema import build_oku


@pytest.fixture(scope="module")
def zd680(katalog):
    return katalog.coz(build_oku(yollar.VERI / "ornekler" / "zd680_4s.json"))


def test_kf_tmotor_tablosundan(zd680):
    """T-Motor MN3508 KV380 15*5CF 14.8 V tablosu: F = kf·ω², R² ≥ 0.98 (K16)."""
    rpm = np.array([2600, 3400, 3800, 4200, 4500.0])
    itki_g = np.array([430, 670, 820, 1000, 1100.0])
    w, F = rpm * 2 * np.pi / 60, itki_g * G / 1000
    kf = (w**2 @ F) / (w**2 @ w**2)
    r2 = 1 - ((F - kf * w**2) ** 2).sum() / ((F - F.mean()) ** 2).sum()
    assert r2 >= 0.98
    assert zd680.itki.kf == pytest.approx(kf, rel=1e-3)
    assert zd680.itki.omega_max_rad_s == pytest.approx(4500 * 2 * np.pi / 60, rel=1e-4)


def test_geometri_urun_sayfasiyla_uyumlu(zd680):
    xy = [np.array(h.xyz_m[:2]) for h in zd680.sase.hardpointler]
    capraz = max(np.linalg.norm(a - b) for a in xy for b in xy)
    assert capraz == pytest.approx(0.680, abs=0.001)  # 680 mm diyagonal
    assert zd680.itki.pervane_inc <= zd680.sase.max_pervane_inc == 17


def test_fizik_kapisindan_gecer(zd680):
    s = fizik_hesapla(zd680)
    assert s.gecti
    assert 0.25 <= s.itki_orani <= 0.70
    assert s.itki_agirlik_orani > 2


def test_olustur_urun_adindan_uctan_uca(tmp_path, capsys):
    kod = main(["olustur", "readytosky_zd680", "--ad", "zd680", "--cikti", str(tmp_path / "c"),
                "--build-dizini", str(tmp_path / "b")])
    assert kod == 0
    build = json.loads((tmp_path / "b" / "zd680.json").read_text())
    # K44: tork ölçümlü çift, km tahminli MN3508 kaydından önce gelir; K81: beyanlı (Tattu) batarya tercih edilir
    assert build["itki_cifti_id"] == "tmotor_mn2806_650kv_13x4_4_4s" and build["otopilot"] == "px4"
    assert build["batarya_id"] == "tattu_4s_10000_25c"
    paket = tmp_path / "c" / "zd680"
    assert (paket / "model.sdf").exists() and (paket / "meshes" / "readytosky_zd680.dae").exists()
    (af,) = (paket / "airframe").iterdir()
    assert af.name.endswith("_gz_zd680")


def test_olustur_uyumsuz_parca_reddedilir(tmp_path):
    """F450'ye 15 inç pervaneli itki çifti verilirse aday kalmaz (çıkış kodu 3)."""
    assert main(["olustur", "dji_f450", "--itki", "tmotor_mn3508_380kv_15x5_4s",
                 "--cikti", str(tmp_path), "--build-dizini", str(tmp_path)]) == 3


def test_olustur_veri_kopyasindaki_goreli_mesh(tmp_path, monkeypatch):
    """K77 ek: `olustur --veri` paket yazımına da veri kökünü verir; göreli mesh yolu kopyanın içinde çözülür."""
    import shutil

    from dronev.mesh import parametrik_mesh
    from dronev.sema import Sase

    monkeypatch.setenv("DRONEV_ONBELLEK", str(tmp_path / "onbellek"))
    veri = tmp_path / "veri"
    shutil.copytree(yollar.VERI, veri)
    sase = Sase.model_validate_json((veri / "saseler" / "dji_f450.json").read_text(encoding="utf-8"))
    (veri / "cad").mkdir()
    parametrik_mesh(sase).export(veri / "cad" / "kopya.stl")
    d = json.loads((veri / "saseler" / "dji_f450.json").read_text(encoding="utf-8"))
    d["mesh"] = {"yol_veya_url": "cad/kopya.stl", "birim": "m", "ileri_eksen": "+x", "lisans": "test",
                 "kaynak": "sentetik"}
    (veri / "saseler" / "dji_f450.json").write_text(json.dumps(d), encoding="utf-8")
    kod = main(["olustur", "dji_f450", "--ad", "f450k", "--veri", str(veri), "--cikti", str(tmp_path / "c"),
                "--build-dizini", str(tmp_path / "b")])
    assert kod == 0 and (tmp_path / "c" / "f450k" / "meshes" / "dji_f450.dae").exists()
