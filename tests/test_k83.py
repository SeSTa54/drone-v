"""K83: ESC ayrı ürün kaydı (veri/escler), build esc_id, seçim sonrası ESC eklenmesi."""

import json

import pytest
from pydantic import ValidationError

from dronev import yollar
from dronev.fizik import fizik_hesapla
from dronev.fizik.dogruluk import kritik_tahminler
from dronev.hatalar import KatalogHatasi
from dronev.orkestra import en_iyi_build, esc_sirasi
from dronev.sema import SEMA_SURUMU, DroneBuild, Esc, Katalog
from dronev.sema.ortak import Koken


@pytest.fixture(scope="module")
def kat():
    return Katalog.yukle(yollar.VERI)


def _esc(**d):
    t = {"sema_surumu": SEMA_SURUMU, "id": "deneme", "uretici": "x", "model": "X 20A", "hucre_min": 3, "hucre_max": 4,
         "surekli_akim_a": 20.0, "kutle_kg": 0.02, "kablo_dahil": True, "kaynak": "https://ornek.org/esc",
         "koken": {"hucre_min": "beyan", "hucre_max": "beyan", "surekli_akim_a": "beyan", "kutle_kg": "beyan"}}
    return Esc.model_validate(t | d)


def test_esc_kaydi_dogrulanir():
    with pytest.raises(ValidationError, match="hucre_min"):
        _esc(hucre_min=5, hucre_max=4)
    with pytest.raises(ValidationError, match="koken eksik"):
        _esc(koken={})


def test_esc_uyumu_hucre_ve_akim(kat):
    it = kat.itki_cifti("sunnysky_x2216iii_880kv_apc9045_3s")      # 3S, tablo en yüksek 10.6 A
    assert it.akim_max_a == pytest.approx(10.6) and it.koken_of("akim_max_a") is Koken.BEYAN
    assert _esc().uyumlu_mu(it) is None
    assert "4–6S" in _esc(hucre_min=4, hucre_max=6).uyumlu_mu(it)
    assert "> ESC" in _esc(surekli_akim_a=10.0).uyumlu_mu(it)
    bilinmeyen = kat.itki_cifti("tmotor_mn2212v2_920kv_9545_3s")     # akım tablosu yok: uyum kanıtlanamaz
    assert bilinmeyen.akim_max_a is None and "bilinmiyor" in _esc().uyumlu_mu(bilinmeyen)


def test_coz_esc_kutlesini_ve_kokenini_kayittan_alir(kat):
    b = DroneBuild(sema_surumu=SEMA_SURUMU, model_adi="t", sase_id="dji_f450",
                   itki_cifti_id="sunnysky_x2216iii_880kv_apc9045_3s", batarya_id="tattu_3s_5300_35c")
    eski = kat.coz(b)
    assert eski.esc is None and eski.itki.koken_of("esc_kutle_kg") is Koken.TAHMIN
    yeni = kat.coz(b.model_copy(update={"esc_id": "tmotor_air_20a"}))
    assert yeni.esc.id == "tmotor_air_20a"
    assert yeni.itki.esc_kutle_kg == 0.021 and yeni.itki.koken_of("esc_kutle_kg") is Koken.BEYAN
    assert kat.itki_cifti(b.itki_cifti_id).esc_kutle_kg == eski.itki.esc_kutle_kg   # katalog kaydı değişmez
    fark = fizik_hesapla(yeni, kati=False).toplam_kutle_kg - fizik_hesapla(eski, kati=False).toplam_kutle_kg
    assert fark == pytest.approx(4 * (0.021 - eski.itki.esc_kutle_kg))
    assert "itki.esc_kutle_kg" in kritik_tahminler(eski) and "itki.esc_kutle_kg" not in kritik_tahminler(yeni)
    with pytest.raises(KatalogHatasi, match="6–6S"):
        kat.coz(b.model_copy(update={"esc_id": "tmotor_alpha_40a_6s"}))


def test_esc_secimi_cift_ve_bataryayi_degistirmez(kat):
    """ESC seçimi parça seçiminden sonra: ESC kaydı olmayan katalogla aynı çift ve batarya."""
    escsiz = Katalog(kat._sase, kat._itki, kat._batarya, kat._motor)
    for sid in ("dji_f450", "holybro_x500_v2", "tarot_680pro", "foxtech_hover1", "readytosky_zd680"):
        _, a, _ = en_iyi_build(escsiz, kat.sase(sid))
        _, b, fs = en_iyi_build(kat, kat.sase(sid))
        assert (a.itki_cifti_id, a.batarya_id) == (b.itki_cifti_id, b.batarya_id) and a.esc_id is None
        assert b.esc_id is not None and fs.gecti


def test_esc_sirasi(kat):
    # gövde üreticisinin önerdiği ESC önce (Foxtech Hover 1 kiti: Hobbywing XRotor 40A)
    hover = kat.sase("foxtech_hover1")
    assert esc_sirasi(kat, hover, kat.itki_cifti("tmotor_mn4004_300kv_15x5_6s"))[0] == "hobbywing_xrotor_40a"
    # öneri yoksa akımı karşılayan en küçük sınıf, eşitlikte hafif olan
    f450 = kat.sase("dji_f450")
    assert esc_sirasi(kat, f450, kat.itki_cifti("sunnysky_x2216iii_880kv_apc9045_3s"))[:3] == [
        "tmotor_air_20a", "dji_e305_esc", "dji_e310_esc"]
    # ESC şase boş kütlesine dahil (S1000): ESC seçilmez
    assert esc_sirasi(kat, kat.sase("dji_s1000"), kat.itki_cifti("sunnysky_v4008_600kv_cn15x5_5_4s")) == []


def test_eski_build_dosyasi_esc_idsiz_calisir(kat, tmp_path):
    from dronev.cli import main

    y = tmp_path / "b.json"
    y.write_text(json.dumps({"sema_surumu": SEMA_SURUMU, "model_adi": "eski", "sase_id": "dji_f450",
                             "itki_cifti_id": "sunnysky_x2216iii_880kv_apc9045_3s", "batarya_id": "tattu_3s_5300_35c"}))
    assert main(["fizik", str(y)]) == 0


def test_olustur_esc_secer_ve_manifeste_yazar(tmp_path, capsys):
    from dronev.cli import main

    assert main(["olustur", "dji_f450", "--ad", "f450e", "--cikti", str(tmp_path / "c"),
                 "--build-dizini", str(tmp_path / "b")]) == 0
    assert "ESC tmotor_air_20a" in capsys.readouterr().out
    assert json.loads((tmp_path / "b" / "f450e.json").read_text())["esc_id"] == "tmotor_air_20a"
    manifest = json.loads((tmp_path / "c" / "f450e" / "dronev_manifest.json").read_text())
    assert manifest["girdiler"]["esc"][0] == "tmotor_air_20a"
