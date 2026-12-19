"""K81: strict veri eksikleri raporunun onaylanan veri ve yöntem düzeltmeleri."""

import pytest

from dronev import yollar
from dronev.fizik.belirsizlik import BATARYA_TAHMIN, KOL_ORANI_ARALIGI, girdiler
from dronev.fizik.dogruluk import wilson_alt_siniri
from dronev.katsayi import itki_kokeni
from dronev.mesh.hat import yogunluk_dayanagi
from dronev.orkestra import en_iyi_build
from dronev.sema import Katalog
from dronev.sema.ortak import Koken


@pytest.fixture(scope="module")
def kat():
    return Katalog.yukle(yollar.VERI)


def test_tek_malzemede_yogunluk_dayanak_degil():
    assert yogunluk_dayanagi({"karbon": 0.8}) == []
    assert yogunluk_dayanagi({"karbon": 0.8, "aluminyum": 0.0}) == []
    assert yogunluk_dayanagi({"plastik_cam_elyaf": 0.3, "pcb": 0.2}) == ["sabit:YOGUNLUK"]


def test_wilson_alt_siniri():
    assert wilson_alt_siniri(1.0, 400) == pytest.approx(0.9905, abs=1e-4)
    assert wilson_alt_siniri(0.97, 400) < 0.95   # P=0.97 eşiği geçse de alt sınır geçmez: karar daha sıkı
    assert wilson_alt_siniri(0.5, 0) == 0.0


def test_esc_beyan_yalniz_ham_isaretiyle():
    assert itki_kokeni([])["esc_kutle_kg"] == "tahmin"
    assert itki_kokeni([], esc_beyan=True)["esc_kutle_kg"] == "beyan"


def test_t1045_pervane_ve_esc_beyan(kat):
    it = kat.itki_cifti("tmotor_air2216ii_920kv_t1045_4s")
    assert (it.pervane_kutle_kg, it.esc_kutle_kg) == (0.013, 0.021)
    assert it.koken_of("pervane_kutle_kg") is Koken.BEYAN and it.koken_of("esc_kutle_kg") is Koken.BEYAN


def test_f550_vida_cad_olcumu_ve_engineering(kat):
    s = kat.sase("dji_f550")
    assert s.motor_vida_araligi_mm == [16.0] and s.koken_of("motor_vida_araligi_mm") is Koken.HESAP
    _, _, fs = en_iyi_build(kat, s)
    assert 0.40 <= fs.itki_orani <= 0.50


def test_secim_beyanli_bataryayi_tercih_eder(kat):
    for sid in ("dji_f450", "holybro_x500_v2", "tarot_650_sport"):
        _, b, _ = en_iyi_build(kat, kat.sase(sid))
        assert kat.batarya(b.batarya_id).koken_of("kutle_kg") is Koken.BEYAN, sid


def test_monte_carlo_araliklari(kat):
    assert KOL_ORANI_ARALIGI[0] <= 0.36 and KOL_ORANI_ARALIGI[1] >= 0.743   # kendi verisini kapsar
    _, b, _ = en_iyi_build(kat, kat.sase("dji_f450"))
    cb = kat.coz(b)
    _, hi, _ = girdiler(cb)["batarya.kutle_kg"]
    assert hi / cb.batarya.kutle_kg - 1 == pytest.approx(0.025)        # beyan ürün ±%2.5
    genel = cb.model_copy(update={"batarya": kat.batarya("lipo_4s_5000")})
    _, hi, _ = girdiler(genel)["batarya.kutle_kg"]
    assert hi / genel.batarya.kutle_kg - 1 == pytest.approx(BATARYA_TAHMIN)
