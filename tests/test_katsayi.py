"""K36: momentConstant oranı yalnız itki ve torkun birlikte ölçüldüğü satırlardan."""

import math

import pytest

from dronev.katsayi import RPM_RAD, uydur
from dronev.sabitler import G


def _ham(torklu: set[int]) -> dict:
    kf, km = 1.2e-5, 2.0e-7
    satirlar = []
    for i, rpm in enumerate([3000, 4000, 5000, 6000, 7000, 8000]):
        w = rpm * RPM_RAD
        f = kf * w * w * (1.08 if i == 5 else 1.0)  # son satır itkide sapmalı, tork yok
        s = {"rpm": rpm, "itki_g": f / G * 1000}
        if i in torklu:
            s["tork_nm"] = km * w * w
        satirlar.append(s)
    return {"id": "deneme_ikili", "motor_id": "m", "pervane_inc": 10, "pervane_adim_inc": 4.5, "hucre": "4S",
            "motor_kutle_kg": 0.05, "pervane_kutle_kg": 0.01, "esc_kutle_kg": 0.01, "motor_vida_araligi_mm": 19.0,
            "kaynak": "sentetik", "satirlar": satirlar}


def test_kismi_torkta_oran_ortak_satirlardan():
    kayit, rapor = uydur(_ham({0, 1, 2, 3, 4}))
    # ortak satırlarda F ve Q tam orantılı: oran tam olarak km/kf = 2e-7/1.2e-5
    assert kayit["km"] / kayit["kf"] == pytest.approx(2.0e-7 / 1.2e-5, rel=2e-3)
    assert "5 ortak satırdan" in rapor["km_yontemi"]


def test_tam_torkta_eski_davranis():
    kayit, rapor = uydur(_ham({0, 1, 2, 3, 4, 5}))
    assert "ortak" not in rapor["km_yontemi"]
    assert math.isfinite(kayit["km"]) and kayit["km"] > 0


def test_artik_denetimi_tam_model_uyarisiz():
    import numpy as np

    from dronev.katsayi import artik_denetimi

    w = np.linspace(300, 900, 9)
    d = artik_denetimi(w, 2e-5 * w**2, 2e-5)
    assert d["rmse"] == pytest.approx(0, abs=1e-12) and not d["uyarilar"]
    assert [x["n"] for x in d["dilimler"]] == [3, 3, 3]


def test_artik_denetimi_alt_dilim_yanliligi():
    """K37: R² yüksek olsa da düşük devirde model itkiyi fazla tahmin ediyorsa uyarı (v0.3 rwm bulgusu)."""
    import numpy as np

    from dronev.katsayi import _orijinden_uydur, artik_denetimi

    w = np.linspace(200, 1000, 9)
    y = 2e-5 * w**2 - 0.6 * (w < 450)  # alt devirde ölçüm daha düşük
    k, r2 = _orijinden_uydur(w**2, y)
    d = artik_denetimi(w, y, k)
    assert r2 > 0.98
    assert d["dilimler"][0]["goreli_yanlilik"] < -0.10 and d["uyarilar"]
    assert d["artiklar"][0] < 0  # işaret: ölçüm − tahmin


def test_denetim_metni_tum_hamlar():
    from dronev import yollar
    from dronev.katsayi import denetim_metni

    metin = denetim_metni(yollar.VERI / "ham", "2026-12-19")
    assert metin.count("\n| `") == len(list((yollar.VERI / "ham").glob("*.json")))


def test_rpm_dayanagi_varsayilan_ve_gecersiz():
    from dronev.hatalar import SemaHatasi

    _, r = uydur(_ham({0, 1, 2, 3, 4, 5}))
    assert r["denetim"]["rpm_dayanagi"] == "bilinmiyor"
    ham = _ham(set()) | {"rpm_dayanagi": "mekanik"}
    with pytest.raises(SemaHatasi, match="rpm_dayanagi"):
        uydur(ham)
