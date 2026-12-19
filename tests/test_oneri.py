"""K80: gövde başına önerilen/kit bileşenleri ve motor+pervane+ESC dahil (ARF) boş kütle."""

import pytest

from dronev import yollar
from dronev.fizik import fizik_hesapla
from dronev.fizik.kutle import KIT_SASE_PAYI_MIN, kit_disi_sase
from dronev.hatalar import DronevHatasi
from dronev.oneri import OneriBileseni, hucre_kumesi, hucre_uyumu, kv_uyumu, oneri_ozeti, oneri_yukle, pervane_uyumu
from dronev.orkestra import en_iyi_build
from dronev.sabitler import AVIYONIK_KUTLE_KG
from dronev.sema import Katalog


@pytest.fixture(scope="module")
def kat():
    return Katalog.yukle(yollar.VERI)


def test_oneri_kayitlari_gecerli_ve_katalogdaki_govdelere_ait(kat):
    o = oneri_yukle(yollar.VERI)
    assert set(o) == set(kat._sase)
    for k in o.values():
        assert k.koken == "beyan"
        # beyan kaydında itki tablosu uydurulmaz: bulunamadıysa bulunamadi listesinde
        assert k.itki_verisi is not None or "itki_verisi" in k.bulunamadi


def test_bilesen_kaynaksiz_kabul_edilmez():
    with pytest.raises(ValueError):
        OneriBileseni.model_validate({"kv": 920, "kaynak": "elle", "alinti": "x"})
    with pytest.raises(ValueError):
        OneriBileseni.model_validate({"kv": 920, "kaynak": "https://example.org", "alinti": ""})


@pytest.mark.parametrize("metin,beklenen", [
    ("3S-4S", {3, 4}), ("4S", {4}), ("2S-6S", {2, 3, 4, 5, 6}), ("3S (ArduPilot) / 4S (CubePilot) - çatışma", {3, 4}),
    ("4S-6S", {4, 5, 6}), (None, None), ("bilinmiyor", None)])
def test_hucre_kumesi(metin, beklenen):
    assert hucre_kumesi(metin) == beklenen


def test_uyum_kurallari():
    b = OneriBileseni.model_validate({"kaynak": "https://x.org", "alinti": "a", "kv": 920, "cap_inc": 9.4,
                                      "hucre": "3S-4S"})
    assert pervane_uyumu(b, 9.5) == "uyumlu" and pervane_uyumu(b, 12) == "uyumsuz"
    assert kv_uyumu(b, 1000) == "uyumlu" and kv_uyumu(b, 1250) == "uyumsuz" and kv_uyumu(b, None) == "KV bilinmiyor"
    assert hucre_uyumu(b, "4S") == "uyumlu" and hucre_uyumu(b, "6S") == "uyumsuz"
    aralik = OneriBileseni.model_validate({"kaynak": "https://x.org", "alinti": "a", "kv": [550, 700],
                                           "cap_inc": [11, 13]})
    assert kv_uyumu(aralik, 650) == "uyumlu" and kv_uyumu(aralik, 400) == "uyumsuz"
    assert pervane_uyumu(aralik, 13.5) == "uyumlu" and pervane_uyumu(None, 10) == "öneri yok"


@pytest.mark.parametrize("sid", ["hexsoon_edu450", "hexsoon_edu650", "holybro_s500_v2"])
def test_arf_kutlesi_cift_sayilmaz(kat, sid):
    """Beyan kütle motor/pervane/ESC dahilse toplam = beyan + batarya + aviyonik (itki çiftinden bağımsız)."""
    _, b, fs = en_iyi_build(kat, kat.sase(sid))
    cb = kat.coz(b)
    assert cb.sase.itki_bos_kutlede
    assert fs.toplam_kutle_kg == pytest.approx(cb.sase.bos_kutle_kg + cb.batarya.kutle_kg + AVIYONIK_KUTLE_KG)


def test_varsayilan_bayrak_sonucu_degistirmez(kat):
    s = kat.sase("dji_f450")
    assert not s.itki_bos_kutlede
    _, b, _ = en_iyi_build(kat, s)
    assert kit_disi_sase(s, kat.itki_cifti(b.itki_cifti_id)) is s


def test_kit_kutlesinden_agir_cift_reddedilir(kat):
    s = kat.sase("hexsoon_edu450")
    agir = max(kat._itki.values(), key=lambda i: i.motor_kutle_kg)
    assert 4 * (agir.motor_kutle_kg + agir.pervane_kutle_kg + agir.esc_kutle_kg) > \
        (1 - KIT_SASE_PAYI_MIN) * s.bos_kutle_kg
    with pytest.raises(DronevHatasi, match="kit bileşenlerinden çok ağır"):
        kit_disi_sase(s, agir)


def test_iki_bayrak_birlikte_verilmez(kat):
    d = kat.sase("hexsoon_edu450").model_dump(mode="json")
    d["esc_bos_kutlede"] = True
    with pytest.raises(ValueError, match="K80"):
        type(kat.sase("hexsoon_edu450")).model_validate(d)


def test_kit_atalet_kutleyle_olceklenir(kat):
    s = kat.sase("holybro_x500_v2")
    assert s.atalet_3x3 is not None
    k = s.model_copy(update={"itki_bos_kutlede": True})
    it = kat.itki_cifti(en_iyi_build(kat, s)[1].itki_cifti_id)
    y = kit_disi_sase(k, it)
    oran = y.bos_kutle_kg / s.bos_kutle_kg
    assert 0 < oran < 1
    assert y.atalet_3x3[0][0] == pytest.approx(s.atalet_3x3[0][0] * oran)


def test_oneri_ozeti_uretilir_ve_belge_guncel(kat):
    metin = oneri_ozeti(yollar.VERI)
    assert "| hexsoon_edu650 |" in metin and "Toplam:" in metin
    belge = yollar.DEPO_KOKU / "docs" / "katalog" / "oneri-bilesen.md"
    assert belge.read_text(encoding="utf-8") == metin, "docs/katalog/oneri-bilesen.md eski: dronev oneri-ozeti"


def test_fizik_kapisi_arf_govdelerinde_gecer(kat):
    for sid in ("hexsoon_edu450", "hexsoon_edu650", "holybro_s500_v2"):
        _, b, _ = en_iyi_build(kat, kat.sase(sid))
        assert fizik_hesapla(kat.coz(b), kati=False).gecti


def test_olustur_kit_kutlesine_sigmayan_cifti_secimde_eler(tmp_path, capsys):
    """K82: kit_disi_sase hatası seçim döngüsünde yakalanır; olustur sıradaki adaya geçer (VM K81 koşusu)."""
    from dronev.cli import main

    for sase_id in ("hexsoon_edu450", "holybro_s500_v2"):
        kod = main(["olustur", sase_id, "--cikti", str(tmp_path / "c"), "--build-dizini", str(tmp_path / "b")])
        assert kod == 0
        assert "seçilen:" in capsys.readouterr().out
