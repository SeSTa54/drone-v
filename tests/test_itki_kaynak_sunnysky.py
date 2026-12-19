"""SunnySky ayrıştırıcısı: kaydedilmiş ham sayfa tablolarından (veri/ham/kaynak/sunnysky) beklenen satırlar ve
seçilen ikililerin veri/ham + veri/itki kayıtlarıyla bayt bayt uyumu."""

import json
import math

import pytest

from dronev import yollar
from dronev.hatalar import SemaHatasi
from dronev.itki_kaynak import sunnysky as ss
from dronev.katsayi import uydur

KAYNAK = yollar.VERI / "ham" / "kaynak" / "sunnysky"


@pytest.fixture(scope="module")
def tum():
    return {k["id"]: k for k in ss.tumunu_ayristir(KAYNAK)}


def test_birim_donusumleri():
    assert ss.itki_g(1.5, "kgf") == 1500
    assert ss.itki_g(9.80665, "N") == pytest.approx(1000)
    assert ss.itki_g(834, "gf") == 834
    assert ss.itki_g(1, "lbf") == pytest.approx(453.59237)
    assert ss.tork_nm(4.13, "N.m") == 4.13
    assert ss.tork_nm(10, "kgf.cm") == pytest.approx(0.980665)
    assert ss.tork_nm(1, "N·m") == 1
    with pytest.raises(ValueError):
        ss.itki_g(1, "pound")


@pytest.mark.parametrize("metin,beklenen", [
    ("EOLO CN12*5", (12, 5, 2, "cn12x5")),
    ("EOLO CN15*5.5", (15, 5.5, 2, "cn15x5_5")),
    ("EOLO C18*6.5", (18, 6.5, 2, "c18x6_5")),
    ("EOLO15*5.5", (15, 5.5, 2, "15x5_5")),
    ("EOLO CN11x4.5", (11, 4.5, 2, "cn11x4_5")),
    ("EOLO CN22*6.5寸折叠桨", (22, 6.5, 2, "cn22x6_5")),
    ("GF5040*3", (5, 4, 3, "gf5040x3")),
    ("GF5045*2", (5, 4.5, 2, "gf5045x2")),
])
def test_pervane_adi(metin, beklenen):
    assert ss.pervane_coz(metin) == beklenen


@pytest.mark.parametrize("v,n", [(11.1, 3), (14.8, 4), (16, 4), (16.8, 4), (18.5, 5), (22.2, 6), (25, 6), (29.6, 8),
                                 (44.4, 12), (48, 12), (44.77, 12)])
def test_hucre_sayisi(v, n):
    assert ss.hucre_say(v) == n


def test_izgara_rowspan_acilir():
    t = ('<table><tr><th>P</th><th>V</th><th>RPM</th></tr><tr><td rowspan="3">A</td><td rowspan="2">22.2</td>'
         '<td>1</td></tr><tr><td>2</td></tr><tr><td>25</td><td>3</td></tr></table>')
    iz = [[h[0] for h in s] for s in ss._izgara(t)]
    assert iz == [["P", "V", "RPM"], ["A", "22.2", "1"], ["A", "22.2", "2"], ["A", "25", "3"]]


def test_v2806_ilk_blok_sayfadaki_gibi(tum):
    k = tum["sunnysky_v2806_400kv_cn11x4_5_6s"]
    assert [(s["rpm"], s["itki_g"], s["akim_a"]) for s in k["satirlar"]] == [
        (3314, 200, 0.6), (4012, 300, 1.1), (4554, 400, 1.75), (5159, 500, 2.45), (5620, 600, 3.2),
        (6021, 700, 4.1), (6560, 834, 5.2)]
    assert k["motor_kutle_kg"] == 0.047 and k["hucre"] == "6S" and k["pervane_inc"] == 11
    assert all(s["voltaj_v"] == 22.2 for s in k["satirlar"])
    assert "omega_max_rad_s" not in k["tahmini_alanlar"]  # 834 g adım dışı -> tam gaz
    k25 = tum["sunnysky_v2806_400kv_cn11x4_5_6s_25v0"]
    assert k25["satirlar"][-1] == {"gaz": None, "rpm": 7108, "itki_g": 1000, "voltaj_v": 25, "akim_a": 6.2}


def test_tam_gaz_nedeni():
    def s(itki, sicak=False, gaz=None):
        return {"itki_g_ham": itki, "tam_gaz": sicak, "gaz": gaz}
    assert ss.tam_gaz_nedeni([s(200), s(300), s(400), s(834)]) == "adım dışı itki"
    assert ss.tam_gaz_nedeni([s(200), s(300), s(400), s(1000, sicak=True)]) == "yük sıcaklığı"
    assert ss.tam_gaz_nedeni([s(1), s(2), s(3), s(4, gaz=100)]) == "gaz 100"
    assert ss.tam_gaz_nedeni([s(200), s(300), s(400), s(500)]) is None


def test_kv_tablolari_dogru_eslenir(tum):
    assert tum["sunnysky_v2806_650kv_cn12x5_4s"]["satirlar"][0]["rpm"] == 2886
    assert tum["sunnysky_x6215s_350kv_c20x6_2_6s"]["motor_kutle_kg"] == 0.35
    assert tum["sunnysky_x6215s_170kv_c20x6_2_12s_48v0"]["motor_kutle_kg"] == 0.363


def test_fiziksel_tutarsiz_tork_kullanilmaz(tum):
    """X6215S KV220 + C18x6.5 tablosunda τ·ω > V·I (çıkış gücü girişten büyük): tork düşülür, not düşülür."""
    k = tum["sunnysky_x6215s_220kv_c18x6_5_12s_47v7"]
    assert all("tork_nm" not in s for s in k["satirlar"]) and "τ·ω > V·I" in k["kaynak"]
    assert k["satirlar"][-1]["gaz"] == 100
    tutarli = tum["sunnysky_x8020s_120kv_cn30x9_5_12s_44v4"]
    assert all("tork_nm" in s for s in tutarli["satirlar"])
    assert tutarli["satirlar"][0]["tork_nm"] == 0.78
    s = tutarli["satirlar"][-1]
    assert s["tork_nm"] * s["rpm"] * 2 * math.pi / 60 < s["voltaj_v"] * s["akim_a"]


def test_hatali_tablo_reddedilir(tum):
    with pytest.raises(SemaHatasi, match="rpm gaz artarken azalıyor"):
        uydur(tum["sunnysky_v2806_400kv_cn12x5_6s_25v0"])  # 3920, 3546, ... (ilk satır hatalı)
    with pytest.raises(SemaHatasi, match="R²"):
        uydur(tum["sunnysky_v3508_580kv_cn12x5_4s_16v0"])


@pytest.mark.parametrize("kimlik", ss.SECILENLER)
def test_secilen_kayitlar_ayristiricidan_yeniden_uretilir(tum, kimlik):
    ham_yolu = yollar.VERI / "ham" / f"{kimlik}.json"
    assert ham_yolu.read_text(encoding="utf-8") == json.dumps(tum[kimlik], ensure_ascii=False, indent=2) + "\n"
    kayit, rapor = uydur(tum[kimlik])
    assert rapor["kf_r2"] >= 0.98
    itki = json.loads((yollar.VERI / "itki" / f"{kimlik}.json").read_text(encoding="utf-8"))
    assert itki == kayit
    assert kayit["kaynak"].startswith("https://www.rcsunnysky.com/")


def test_ham_dosyalar_kaynak_url_tasir():
    dosyalar = sorted(KAYNAK.glob("*.html"))
    assert len(dosyalar) >= 20
    for yol in dosyalar:
        assert ss.kaynak_url_oku(yol).startswith("https://www.rcsunnysky.com/")


def test_ham_dosya_metni_sadelestirir():
    sayfa = ('<html><table class="x"><tr class="firstRow"><td width="1" rowspan="2"><p><span lang="EN">EOLO</span>'
             '<span> CN12*5</span></p></td><td>22.2</td></tr></table></html>')
    metin = ss.ham_dosya_metni(sayfa, "https://www.rcsunnysky.com/a/1.html")
    assert metin.splitlines()[0].startswith("<!-- kaynak: https://www.rcsunnysky.com/a/1.html |")
    assert '<tr><td rowspan="2">EOLO CN12*5</td><td>22.2</td></tr>' in metin


@pytest.mark.parametrize(("metin", "beklenen"), [
    ("APC8038", (8, 3.8, 2, "apc8038")), ("EOLO 1038自锁桨", (10, 3.8, 2, "1038")),
    ("GWS8043", (8, 4.3, 2, "gws8043")), ("APC9045", (9, 4.5, 2, "apc9045")), ("7060", (7, 6, 2, "7060")),
])
def test_dort_haneli_pervane_kodu(metin, beklenen):
    """K45: X ve A serisi sayfalarında pervane ayraçsız 4 haneli kodla yazılır."""
    assert ss.pervane_coz(metin) == beklenen


def test_f330_secim_buluyor(katalog):
    """K45: 8 inç, 3S, düşük KV çiftleri eklenince F330 otomatik seçim alır."""
    from dronev.orkestra import en_iyi_build

    r = en_iyi_build(katalog, katalog.sase("dji_f330"))
    assert r is not None and r[1].itki_cifti_id.startswith("sunnysky_x22") and 0.25 <= r[2].itki_orani <= 0.70
