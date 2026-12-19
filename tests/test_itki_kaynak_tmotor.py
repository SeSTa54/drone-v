"""T-Motor HTML test tablosu ayrıştırıcısı (dronev/itki_kaynak/tmotor.py): ağ olmadan, kaydedilmiş ham kopyalardan."""

import json

import pytest
from pydantic import ValidationError

from dronev import yollar
from dronev.hatalar import SemaHatasi
from dronev.itki_kaynak import tmotor
from dronev.katsayi import uydur

KAYNAK = yollar.VERI / "ham" / "kaynak" / "tmotor"


def _ayristir(ad):
    yol = KAYNAK / ad
    return tmotor.ayristir_ayrintili(yol, tmotor.kaynak_url_oku(yol))


@pytest.fixture(scope="module")
def tumu():
    return {k["id"]: k for k in tmotor.tumunu_ayristir(KAYNAK)}


# ---------------------------------------------------------------- birimler, adlar
@pytest.mark.parametrize("deger,birim,beklenen", [
    (1250, "g", 1250), (1250, "G", 1250), (1.25, "kgf", 1250), (9.80665, "N", 1000), (1, "lbf", 453.59237),
])
def test_itki_birimleri(deger, birim, beklenen):
    assert tmotor.itki_g(deger, birim) == pytest.approx(beklenen)


@pytest.mark.parametrize("deger,birim,beklenen", [
    (0.15, "N*m", 0.15), (0.15, "N.m", 0.15), (0.15, "N·m", 0.15), (1, "kgf.cm", 0.0980665), (100, "g.cm", 0.00980665),
])
def test_tork_birimleri(deger, birim, beklenen):
    assert tmotor.tork_nm(deger, birim) == pytest.approx(beklenen)


def test_bilinmeyen_birim_hata():
    with pytest.raises(ValueError):
        tmotor.itki_g(1, "slug")
    with pytest.raises(ValueError):
        tmotor.tork_nm(1, "lbf.ft")


@pytest.mark.parametrize("metin,beklenen", [
    ("T-MOTOR 15*5CF", (15, 5, 2, "15x5")),
    ("T-MOTOR P13*4.4", (13, 4.4, 2, "13x4_4")),
    ("T-MOTOR 16*5.4” CF", (16, 5.4, 2, "16x5_4")),
    ("c7.5*4.6*3", (7.5, 4.6, 3, "7_5x4_6x3")),
    ("MF9545", (9.5, 4.5, 2, "9_5x4_5")),
    ("T1045", (10, 4.5, 2, "10x4_5")),
])
def test_pervane_adlari(metin, beklenen):
    assert tmotor.pervane_coz(metin) == beklenen


def test_adimsiz_pervane_uydurulmaz():
    with pytest.raises(ValueError, match="adım"):
        tmotor.pervane_coz("P15")


@pytest.mark.parametrize("v,n", [(22.2, 6), (23.59, 6), (24, 6), (25.2, 6), (16, 4), (15.17, 4), (29.63, 8),
                                 (44.43, 12), (48, 12), (11.1, 3)])
def test_hucre_sayisi(v, n):
    assert tmotor.hucre_say(v) == n


# ---------------------------------------------------------------- sayfa yapıları
def test_rowspan_tablosu_mn4014():
    kayitlar, red = _ayristir("mn4014-kv330-motor-navigator-type.html")
    assert not red
    k = {x["id"]: x for x in kayitlar}["tmotor_mn4014_400kv_15x5_6s"]
    assert [(s["gaz"], s["rpm"], s["itki_g"]) for s in k["satirlar"]] == [
        (50, 4500, 1250), (65, 5200, 1630), (75, 5800, 1950), (85, 6400, 2370), (100, 6700, 2620)]
    assert {s["voltaj_v"] for s in k["satirlar"]} == {22.2}
    assert k["motor_kutle_kg"] == 0.171 and k["hucre"] == "6S"
    assert "tork_nm" not in k["satirlar"][0]
    assert len(kayitlar) == 6  # 2 KV × 3 pervane; mobil görünüm kopyası tekrar sayılmaz


def test_elle_yazilmis_kayitlarla_tutarli():
    """Depodaki elle yazılmış MN4014 ve AIR2216II ham kayıtlarının satırları ayrıştırıcı çıktısında aynen bulunur."""
    ham = yollar.VERI / "ham"
    mn = json.loads((ham / "tmotor_mn4014_400kv_15x5_6s.json").read_text(encoding="utf-8"))
    ayr = {x["id"]: x for x in _ayristir("mn4014-kv330-motor-navigator-type.html")[0]}[mn["id"]]
    assert [(s["rpm"], s["itki_g"]) for s in mn["satirlar"]] == [(s["rpm"], s["itki_g"]) for s in ayr["satirlar"]]
    air = json.loads((ham / "tmotor_air2216ii_920kv_t1045_4s.json").read_text(encoding="utf-8"))
    ayr = _ayristir("air-gear-450II-combo-set.html")[0][0]
    tablo = {s["gaz"]: (s["rpm"], s["itki_g"], s["tork_nm"]) for s in ayr["satirlar"]}
    for s in air["satirlar"]:
        assert tablo[s["gaz"]] == (s["rpm"], s["itki_g"], s["tork_nm"])


def test_torklu_tablo_ve_kv_basina_kutle():
    k = {x["id"]: x for x in _ayristir("mn2806-motor-antigravity-type.html")[0]}["tmotor_mn2806_400kv_12x4_6s"]
    assert k["satirlar"][0] == {"gaz": 40, "rpm": 3080, "itki_g": 230, "voltaj_v": 23.59, "akim_a": 0.76,
                                "tork_nm": 0.04}
    assert k["satirlar"][-1]["gaz"] == 100 and k["satirlar"][-1]["rpm"] == 6235
    assert k["motor_kutle_kg"] == 0.046  # "46g Weight (incl. cables)"
    kutle = {x["motor_id"]: x["motor_kutle_kg"] for x in _ayristir("mn5006-kv300-motor-antigravity-type.html")[0]}
    assert kutle == {"tmotor_mn5006_kv300": 0.108, "tmotor_mn5006_kv450": 0.106}


def test_fpv_sayfasi_vida_araligi_olculmus():
    k = _ayristir("uav-en_fpv-motor_0126_1333.html")[0][0]
    assert k["id"] == "tmotor_fpv2807_1250kv_7_5x4_6x3_6s"
    assert k["motor_vida_araligi_mm"] == 19.0 and "motor_vida_araligi_mm" not in k["tahmini_alanlar"]
    assert k["motor_kutle_kg"] == 0.0526 and k["pervane_kanat"] == 3
    assert len(k["satirlar"]) == 10 and k["satirlar"][0]["gaz"] == 10


def test_air_gear_tek_pervane_kutlesi_sayfadan():
    k = _ayristir("air-gear-355-combo-set.html")[0][0]
    assert k["pervane_kutle_kg"] == 0.00336 and "pervane_kutle_kg" not in k["tahmini_alanlar"]
    assert k["motor_kutle_kg"] == 0.052  # "52±2g"


def test_kv_veya_adim_olmayan_bloklar_nedeniyle_reddedilir():
    kayitlar, red = _ayristir("mn4006-EVO-kv380-motor-antigravity-type.html")
    assert not kayitlar
    assert [n for _, n in red] == ["motor adı/KV çözülemedi: 'MN4006 EVO'"] * 2


def test_fiziksel_tutarsiz_tork_kullanilmaz(tumu):
    k = tumu["tmotor_mn505s_380kv_17x5_8_6s"]
    assert all("tork_nm" not in s for s in k["satirlar"])
    assert "τ·ω > V·I" in k["kaynak"]


@pytest.mark.parametrize("kimlik,hata", [
    ("tmotor_mn501s_300kv_20x6_6s", SemaHatasi),  # rpm gaz artarken azalıyor
    ("tmotor_mn4006_380kv_13x4_4_6s", SemaHatasi),  # kf R² = 0.941
    ("tmotor_mn501s_240kv_22x6_6_6s", SemaHatasi),  # kf R² = 0.978
    ("tmotor_mn5008_170kv_17x5_8_12s", ValidationError),  # şema yalnız 3S/4S/6S
])
def test_kurallara_uymayan_tablolar_reddedilir(tumu, kimlik, hata):
    with pytest.raises(hata):
        uydur(tumu[kimlik])


# ---------------------------------------------------------------- kayıtlar
@pytest.mark.parametrize("kimlik", tmotor.SECILENLER)
def test_secilen_kayitlar_ham_kopyadan_yeniden_uretilir(tumu, kimlik):
    """veri/ham/<id>.json ayrıştırıcı çıktısıyla, veri/itki/<id>.json da katsayi uydurmasıyla aynıdır."""
    ham = json.loads((yollar.VERI / "ham" / f"{kimlik}.json").read_text(encoding="utf-8"))
    assert tumu[kimlik] == ham
    kayit, _ = uydur(ham)
    assert kayit == json.loads((yollar.VERI / "itki" / f"{kimlik}.json").read_text(encoding="utf-8"))
    assert ham["kaynak"].startswith("https://")


def test_kaynak_dosyasi_olusturma():
    sayfa = ("<html><head><title>X</title></head><body><!-- <table> yorum --><table><tr><td>a</td></tr></table>"
             "<div><table><tr><td><table><tr><td>ic</td></tr></table></td></tr></table></div>"
             "<table><tr><td>a</td></tr></table></body></html>")
    metin = tmotor.kaynak_dosyasi_olustur(sayfa, "https://ornek.test/p.html")
    satirlar = metin.splitlines()
    assert satirlar[0] == "<!-- kaynak: https://ornek.test/p.html -->"
    assert metin.count("<td>a</td>") == 1  # tekrar eden tablo bir kez
    assert "<td>ic</td>" in metin  # iç içe tablo dış tabloyla birlikte
