"""UIUC Propeller Database ve APC PER3 ayrıştırıcıları: kaydedilmiş ham dosyalardan statik katsayılar ve C_P/C_T."""

import math

import pytest

from dronev import yollar
from dronev.itki_kaynak import apc, uiuc
from dronev.katsayi import VARSAYILAN_CP_CT
from dronev.sabitler import HAVA_YOGUNLUGU, INC_M

UIUC = yollar.VERI / "ham" / "kaynak" / "uiuc"
APC = yollar.VERI / "ham" / "kaynak" / "apc"


@pytest.mark.parametrize("ad,beklenen", [
    ("apce_13x65_static_0537od.txt", ("apce_13x6.5", 13, 6.5)),
    ("apce_10x7_static_pg0811.txt", ("apce_10x7", 10, 7)),
    ("apcsf_10x4.7_static_kt0835.txt", ("apcsf_10x4.7", 10, 4.7)),
    ("ancf_125x6_static_0924od.txt", ("ancf_12.5x6", 12.5, 6)),
    ("apce_14x12_static_kt1063.txt", ("apce_14x12", 14, 12)),
])
def test_uiuc_dosya_adi(ad, beklenen):
    assert uiuc.ad_coz(ad) == beklenen


def test_uiuc_satirlar_dosyadaki_gibi():
    yol = UIUC / "apce_18x8_static_2184od.txt"
    (k,) = uiuc.ayristir(yol, uiuc.kaynak_url_oku(yol))
    assert len(k["satirlar"]) == 11
    assert (k["satirlar"][0]["rpm"], k["satirlar"][0]["c_t"], k["satirlar"][0]["c_p"]) == (973.333, 0.075677, 0.026827)
    assert k["kaynak"].startswith("https://m-selig.ae.illinois.edu/props/volume-4/data/apce_18x8_static_2184od.txt")
    s = k["satirlar"][-1]
    d, n = 18 * INC_M, s["rpm"] / 60
    assert s["itki_g"] / 1000 * 9.80665 == pytest.approx(s["c_t"] * HAVA_YOGUNLUGU * n**2 * d**4)
    assert k["cp_ct"] == pytest.approx(0.288, abs=0.002)


def test_sabit_katsayida_formuller():
    """C_T, C_P sabitse kf = C_T ρ D⁴/(4π²), km = C_P ρ D⁵/(8π³), cp_ct = C_P/C_T."""
    satirlar = []
    d_inc, ct, cp = 10, 0.1, 0.04
    d = d_inc * INC_M
    for rpm in (2000, 3000, 4000, 5000):
        n = rpm / 60
        satirlar.append({"rpm": rpm, "c_t": ct, "c_p": cp, "itki_g": ct * HAVA_YOGUNLUGU * n**2 * d**4 / 9.80665 * 1000,
                         "tork_nm": cp * HAVA_YOGUNLUGU * n**2 * d**5 / (2 * math.pi)})
    k = uiuc.katsayilar(satirlar, d_inc)
    assert k["kf"] == pytest.approx(ct * HAVA_YOGUNLUGU * d**4 / (4 * math.pi**2))
    assert k["km"] == pytest.approx(cp * HAVA_YOGUNLUGU * d**5 / (8 * math.pi**3))
    assert k["cp_ct"] == pytest.approx(0.4)


def test_uiuc_tum_dosyalar():
    kayitlar = uiuc.tumunu_ayristir(UIUC)
    assert len(kayitlar) >= 15
    for k in kayitlar:
        assert k["kf_r2"] >= 0.98 and k["km_r2"] >= 0.98, k["id"]
        assert 0.25 < k["cp_ct"] < 0.55, k["id"]


def test_apc_statik_satirlar():
    yol = APC / "PER3_10x45MR.txt"
    (k,) = apc.ayristir(yol, apc.kaynak_url_oku(yol))
    assert k["pervane"] == "10x4.5mr" and (k["pervane_inc"], k["pervane_adim_inc"]) == (10, 4.5)
    s0 = k["satirlar"][0]
    assert (s0["rpm"], s0["c_t"], s0["c_p"]) == (1000, 0.1060, 0.0475)
    assert s0["tork_nm"] == pytest.approx(0.024 * 0.1129848, rel=1e-6)
    assert s0["itki_g"] == pytest.approx(0.150 / 9.80665 * 1000)
    assert all(s["mach"] <= apc.MACH_SINIRI for s in k["satirlar"])
    assert max(s["rpm"] for s in k["satirlar"]) == 15000  # 16000 rpm uç Mach 0.63 > 0.6
    assert k["cp_ct"] == pytest.approx(k["cp_ct_medyan"], rel=0.05)


def test_apc_ad():
    assert apc.ad_coz("10x4.5MR") == ("10x4.5mr", 10, 4.5)
    assert apc.ad_coz("9.5x5MR") == ("9.5x5mr", 9.5, 5)
    assert apc.ad_coz("10x3.8MRF-RH") == ("10x3.8mrf-rh", 10, 3.8)


def test_buyuk_pervanelerde_oran_varsayilandan_dusuk():
    """K16 VARSAYILAN_CP_CT = 0.40, 9–11" pervanelerde tutarlı; 13"+ pervanelerde UIUC ve APC 0.28–0.34 veriyor
    (km %15–30 fazla tahmin edilir). Bu test bulguyu sabitler; varsayılanı değiştirmek katsayi.py kararıdır."""
    kayitlar = uiuc.tumunu_ayristir(UIUC) + apc.tumunu_ayristir(APC)
    buyuk = [k["cp_ct"] for k in kayitlar if k["pervane_inc"] >= 13]
    orta = [k["cp_ct"] for k in kayitlar if 9 <= k["pervane_inc"] <= 11 and k["pervane_adim_inc"] / k["pervane_inc"] < 0.6]
    assert max(buyuk) < 0.35 < VARSAYILAN_CP_CT
    assert 0.33 < sum(orta) / len(orta) < 0.42
