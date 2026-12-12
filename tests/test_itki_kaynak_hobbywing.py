"""Hobbywing PDF (pdftotext metni) ayrıştırıcısı (dronev/itki_kaynak/hobbywing.py): ağ olmadan, ham kopyalardan."""

import json

import pytest
from pydantic import ValidationError

from dronev import yollar
from dronev.itki_kaynak import hobbywing
from dronev.katsayi import uydur

KAYNAK = yollar.VERI / "ham" / "kaynak" / "hobbywing"


def _ayristir(ad):
    yol = KAYNAK / ad
    return hobbywing.ayristir_ayrintili(yol, hobbywing.kaynak_url_oku(yol))


@pytest.fixture(scope="module")
def tumu():
    return {k["id"]: k for k in hobbywing.tumunu_ayristir(KAYNAK)}


@pytest.mark.parametrize("deger,birim,beklenen", [(596, "g", 596), (2.3, "kg", 2300), (9.80665, "N", 1000)])
def test_itki_birimleri(deger, birim, beklenen):
    assert hobbywing.itki_g(deger, birim) == pytest.approx(beklenen)


@pytest.mark.parametrize("deger,birim,beklenen", [(0.43, "N·m", 0.43), (0.43, "N.m", 0.43), (1, "kgf.cm", 0.0980665)])
def test_tork_birimleri(deger, birim, beklenen):
    assert hobbywing.tork_nm(deger, birim) == pytest.approx(beklenen)


@pytest.mark.parametrize("metin,beklenen", [
    ("HQ7x3.5x3", (7, 3.5, 3, "hq7x3_5x3")),
    ("HQ9*4x3", (9, 4, 3, "hq9x4x3")),
    ("MSC 16x5.4", (16, 5.4, 2, "msc16x5_4")),
])
def test_pervane_adlari(metin, beklenen):
    assert hobbywing.pervane_coz(metin) == beklenen


def test_xrotor_pdf_metni():
    kayitlar, red = _ayristir("xrotor2807_1300kv.txt")
    assert not red
    k = kayitlar[0]
    assert k["id"] == "hobbywing_xrotor2807_1300kv_hq7x3_5x3_6s"
    assert [(s["gaz"], s["rpm"], s["itki_g"], s["akim_a"]) for s in k["satirlar"]] == [
        (40, 10925, 596, 5.3), (50, 13198, 913, 9.0), (60, 15318, 1258, 13.8), (70, 17419, 1635, 20.3),
        (80, 19433, 2053, 28.6), (90, 21096, 2482, 38.7), (100, 22329, 2824, 48.5)]
    assert {s["voltaj_v"] for s in k["satirlar"]} == {24.0}
    assert k["motor_kutle_kg"] == 0.059 and k["motor_vida_araligi_mm"] == 19.0  # "Φ19mm-4*M3"
    assert k["tahmini_alanlar"] == ["pervane_kutle_kg"]
    assert kayitlar[1]["pervane_inc"] == 7 and kayitlar[1]["pervane_adim_inc"] == 4


def test_ayri_satirdaki_pervane_adi():
    """XRotor 2812'de pervane adı ('HQ8x4.5x3' + ayrı satırda 'R') gaz satırlarından önce tek başına durur."""
    ids = [k["id"] for k in _ayristir("xrotor2812_900kv.txt")[0]]
    assert ids == ["hobbywing_xrotor2812_900kv_hq8x4_5x3_6s", "hobbywing_xrotor2812_900kv_hq9x5x3_6s"]


def test_grafik_ekseni_sayilari_ve_tork():
    """M4006 PDF'inde grafik ekseni sayıları satırlara karışır; yalnız 'NN%' sonrası okunur, tork N·m'dir."""
    kayitlar, red = _ayristir("m4006highprot.txt")
    assert not red
    k = kayitlar[0]
    assert k["id"] == "hobbywing_m4006highprot_330kv_msc16x5_4_6s"
    assert len(k["satirlar"]) == 22
    assert k["satirlar"][1] == {"gaz": 35, "rpm": 2252, "itki_g": 329, "voltaj_v": 23.0, "akim_a": 0.9,
                                "tork_nm": 0.07}
    assert k["satirlar"][-1] == {"gaz": 100, "rpm": 5516, "itki_g": 2154, "voltaj_v": 23.0, "akim_a": 13.7,
                                 "tork_nm": 0.41}
    assert k["motor_kutle_kg"] == 0.072 and k["motor_vida_araligi_mm"] == 25.0  # özellik PDF'i, 4×M3@D25


def test_baglanti_etiketi_yerine_pdf_basligi_kullanilir():
    """Sitede '3110 900KV' bağlantısı 3115 900KV PDF'ine gidiyor: model PDF başlığından okunur."""
    assert {k["motor_id"] for k in _ayristir("xrotor3115_900kv.txt")[0]} == {"hobbywing_xrotor3115_kv900"}


def test_5s_tablo_semaya_girmez(tumu):
    k = tumu["hobbywing_xrotor2807_1500kv_hq7x3_5x3_5s"]
    assert k["hucre"] == "5S"
    with pytest.raises(ValidationError):
        uydur(k)


@pytest.mark.parametrize("kimlik", hobbywing.SECILENLER)
def test_secilen_kayitlar_ham_kopyadan_yeniden_uretilir(tumu, kimlik):
    """veri/ham/<id>.json ayrıştırıcı çıktısıyla, veri/itki/<id>.json da katsayi uydurmasıyla aynıdır."""
    ham = json.loads((yollar.VERI / "ham" / f"{kimlik}.json").read_text(encoding="utf-8"))
    assert tumu[kimlik] == ham
    kayit, _ = uydur(ham)
    assert kayit == json.loads((yollar.VERI / "itki" / f"{kimlik}.json").read_text(encoding="utf-8"))


def test_kaynak_dosyasi_olusturma():
    metin = hobbywing.kaynak_dosyasi_olustur([("https://a.test/1.pdf", "Yük\n"), ("https://a.test/2.pdf", "Öz\f")])
    s = metin.splitlines()
    assert s[0] == "# kaynak: https://a.test/1.pdf" and s[1] == "# kaynak-ek: https://a.test/2.pdf"
    assert "# --- pdf: https://a.test/2.pdf ---" in s and s[-1] == "Öz"
