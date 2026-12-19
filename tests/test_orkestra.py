"""Orkestratör durum makinesi: tek hedef ve toplu (bütün modeller) mod."""

import json
import pytest
import shutil

from dronev import yollar
from dronev.cli import main
from dronev.orkestra import (
    ATLANDI,
    EKSIK,
    INSAN,
    durum_hesapla,
    kimlik,
    kuyruga_ekle,
    kuyruk_isaretle,
    kuyruk_yukle,
    toplu_durum,
)


def _veri(tmp_path):
    v = tmp_path / "veri"
    shutil.copytree(yollar.VERI, v)
    (v / "kuyruk.json").unlink(missing_ok=True)
    return v


def test_kimlik():
    assert kimlik("Readytosky ZD680 Karbon") == "readytosky_zd680_karbon"


def test_bilinmeyen_hedef_kesif(tmp_path):
    d = durum_hesapla("Ornek Sase Z900", veri=_veri(tmp_path), cikti=tmp_path / "c")
    assert d.sase_id is None
    assert d.sonraki.ad == "kesif" and d.sonraki.durum == EKSIK
    assert "kesfet" in d.sonraki.komut


def test_zd680_kutle_sorusu_bloklamaz(tmp_path):
    d = durum_hesapla("ZD680", veri=_veri(tmp_path), cikti=tmp_path / "c")
    assert d.sase_id == "readytosky_zd680"
    assert any(a.ad == "sase_kutlesi" and a.durum == INSAN for a in d.adimlar)
    assert d.sonraki.ad == "paket"  # insan sorusu yerine önce otomatik iş


def test_f450_paketten_sonra_ucus_onayi(tmp_path):
    v, c = _veri(tmp_path), tmp_path / "c"
    d = durum_hesapla("dji_f450", veri=v, cikti=c)
    assert d.sonraki.ad == "paket"
    main(["olustur", "dji_f450", "--ad", d.adimlar[-1].komut.split("--ad ")[1], "--cikti", str(c),
          "--veri", str(v), "--build-dizini", str(tmp_path / "b")])
    d = durum_hesapla("dji_f450", veri=v, cikti=c)
    durumlar = {a.ad: a.durum for a in d.adimlar}
    assert durumlar["paket"] == "tamam" and durumlar["kur"] == "bekliyor"
    assert d.sonraki.ad == "ucus_testi" and d.sonraki.durum == INSAN


def test_kuyruk_ve_toplu_durum(tmp_path):
    v = _veri(tmp_path)
    assert kuyruga_ekle("Ornek Sase Z900", "https://ornek", v)
    assert not kuyruga_ekle("ornek sase z900", "", v)  # aynı ürün iki kez eklenmez
    kuyruga_ekle("Tarot 650", "", v)
    kuyruk_isaretle("Tarot 650", ATLANDI, "ölçü bulunamadı", v)
    t = toplu_durum(veri=v, cikti=tmp_path / "c").sozluk()
    hedefler = [i["hedef"] for i in t["islenecek"]]
    assert "Ornek Sase Z900" in hedefler and "readytosky_zd680" in hedefler and "dji_f450" in hedefler
    assert [a["hedef"] for a in t["atlananlar"]] == ["Tarot 650"]
    assert any(i["adim"] == "sase_kutlesi" for i in t["insan_incelemesi"])
    assert t["toplam"] == len(list((v / "saseler").glob("*.json"))) + 2  # katalog + kuyruktaki 2 ürün
    assert len(kuyruk_yukle(v)) == 2


def test_cli_durum_hepsi_json(tmp_path, capsys):
    v = _veri(tmp_path)
    assert main(["kuyruk", "ekle", "Ornek Sase Z900", "--kaynak", "https://ornek", "--veri", str(v)]) == 0
    capsys.readouterr()
    assert main(["durum", "--json", "--veri", str(v), "--cikti", str(tmp_path / "c")]) == 0
    s = json.loads(capsys.readouterr().out)
    assert s["sonraki"] is not None and s["toplam"] == len(list((v / "saseler").glob("*.json"))) + 1


def test_rapor_uretilir(tmp_path):
    from dronev.orkestra import rapor_metni

    m = rapor_metni(veri=_veri(tmp_path), cikti=tmp_path / "c")
    assert "| Şase |" in m and "dji_f450" in m and "İnsan incelemesi" in m


def test_datasheetli_itki_tercih_edilir():
    from types import SimpleNamespace

    from dronev.orkestra import secim_puani
    from dronev.sema.ortak import Koken

    def kayit(**k):
        return SimpleNamespace(koken_of=lambda a: k.get(a, Koken.BEYAN))

    tahmin, olcum = kayit(kf=Koken.TAHMIN, km=Koken.TAHMIN), kayit(kf=Koken.HESAP, km=Koken.HESAP)
    assert secim_puani(0.45, tahmin) > secim_puani(0.40, olcum)
    # K44: tork ölçümü olmayan (km tahmin) çift, eşit itki oranında ölçümlü çiftin gerisinde kalır
    assert secim_puani(0.45, kayit(kf=Koken.HESAP, km=Koken.TAHMIN)) > secim_puani(0.45, olcum)


def test_mtow_tasiyamayan_itki_cezalanir():
    """K58: beyan MTOW'da itki oranı 0.70'i aşan seçim cezalı; tahmini MTOW seçimi etkilemez."""
    from types import SimpleNamespace

    from dronev.orkestra import mtow_itki_orani, secim_puani
    from dronev.sema.ortak import Koken

    it = SimpleNamespace(koken_of=lambda a: Koken.HESAP)

    def sase(koken):
        return SimpleNamespace(mtow_kg=11.0, koken_of=lambda a: koken)

    beyan = sase(Koken.BEYAN)
    assert mtow_itki_orani(0.46, 4.17, beyan) == pytest.approx(1.213, abs=1e-3)
    zayif = secim_puani(0.46, it, beyan, 4.17)          # MTOW'da 1.21
    guclu = secim_puani(0.325, it, beyan, 5.1)          # MTOW'da 0.70
    assert zayif > guclu
    assert secim_puani(0.46, it, sase(Koken.TAHMIN), 4.17) == secim_puani(0.46, it)


def test_s1000_mtow_tasiyan_itki_secer():
    from dronev.orkestra import en_iyi_build, mtow_itki_orani
    from dronev.sema.katalog import Katalog

    k = Katalog.yukle(yollar.VERI)
    s = k.sase("dji_s1000")
    _, b, fs = en_iyi_build(k, s)
    # ceza yumuşak: kapıya en yakın oran ile MTOW taşıma dengelenir; eski seçim MTOW'da 1.21 idi
    assert mtow_itki_orani(fs.itki_orani, fs.toplam_kutle_kg, s) < 0.75
