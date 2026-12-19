"""K78: köken yayılımı (dayanak). "hesap" etiketi tahmini girdinin belirsizliğini gizlememeli."""

import json

import pytest
from pydantic import ValidationError

from dronev import yollar
from dronev.fizik import fizik_hesapla
from dronev.sema import Katalog, Sase, build_oku
from dronev.sema.ortak import Koken


def _sase(**ek):
    d = json.loads((yollar.VERI / "saseler" / "dji_f450.json").read_text())
    koken = ek.pop("koken", {})
    d.update(ek)
    d["koken"] = d["koken"] | koken
    return d


def test_dayanaksiz_hesap_etiketi_degismez():
    s = Sase.model_validate(_sase())
    assert s.koken_of("hardpointler") is Koken.HESAP and s.etkin_koken_of("hardpointler") is Koken.HESAP
    assert s.tahmin_girdili_alanlar == {}


def test_tahmini_sabitten_hesap_tahmin_girdili():
    s = Sase.model_validate(_sase(dayanak={"govde_yaricap_m": ["sabit:YOGUNLUK"]},
                                  koken={"govde_yaricap_m": "hesap"}))
    assert s.koken_of("govde_yaricap_m") is Koken.HESAP              # dosyadaki etiket aynı kalır
    assert s.etkin_koken_of("govde_yaricap_m") is Koken.TAHMIN
    assert s.tahmin_girdili_alanlar == {"govde_yaricap_m": ["sabit:YOGUNLUK"]}


def test_alan_zinciri_yayilir_ve_kaynak_izlenir():
    # atalet ← boş kütle (hesap) ← yoğunluk (tahmin): iki adımlı zincir
    s = Sase.model_validate(_sase(
        atalet_3x3=[[0.01, 0, 0], [0, 0.01, 0], [0, 0, 0.02]],
        dayanak={"atalet_3x3": ["alan:bos_kutle_kg"], "bos_kutle_kg": ["sabit:YOGUNLUK"]},
        koken={"atalet_3x3": "hesap", "bos_kutle_kg": "hesap"}))
    assert s.tahmin_girdili_alanlar["atalet_3x3"] == ["sabit:YOGUNLUK"]
    # beyan girdili zincir tahmine çekilmez
    s = Sase.model_validate(_sase(atalet_3x3=[[0.01, 0, 0], [0, 0.01, 0], [0, 0, 0.02]],
                                  dayanak={"atalet_3x3": ["alan:bos_kutle_kg", "sabit:G"]},
                                  koken={"atalet_3x3": "hesap"}))
    assert s.etkin_koken_of("atalet_3x3") is Koken.HESAP


def test_tahmin_alana_dayanan_hesap():
    s = Sase.model_validate(_sase(dayanak={"hardpointler": ["alan:kol_kutle_orani"]}))
    assert s.tahmin_girdili_alanlar == {"hardpointler": ["alan:kol_kutle_orani"]}


@pytest.mark.parametrize("dayanak, mesaj", [
    ({"hardpointler": ["sabit:YOK_BOYLE"]}, "bilinmeyen sabit"),
    ({"hardpointler": ["yogunluk"]}, "belirteci"),
    ({"hardpointler": ["alan:yok_alan"]}, "bilinmeyen alana"),
    ({"yok_alan": ["sabit:G"]}, "bilinmeyen alan için"),
    ({"atalet_3x3": ["sabit:G"]}, "kökeni olmayan"),
    ({"hardpointler": ["alan:govde_yaricap_m"], "govde_yaricap_m": ["alan:hardpointler"]}, "döngü"),
])
def test_gecersiz_dayanak_reddedilir(dayanak, mesaj):
    d = _sase(dayanak=dayanak, koken={"govde_yaricap_m": "hesap"})
    with pytest.raises(ValidationError, match=mesaj):
        Sase.model_validate(d)


def test_katalog_kayitlari_tahmin_girdisini_tasir():
    k = Katalog.yukle(yollar.VERI)
    x500 = k.sase("holybro_x500_v2")
    assert x500.koken_of("atalet_3x3") is Koken.HESAP and x500.etkin_koken_of("atalet_3x3") is Koken.TAHMIN
    s1000 = k.sase("dji_s1000")      # kol oranı beyanlardan türetildi: hesap, tahmin girdisi yok
    assert s1000.koken_of("kol_kutle_orani") is Koken.HESAP and "kol_kutle_orani" not in s1000.tahmin_girdili_alanlar


def test_fizik_uyarisi_tahmin_girdili_alanlari_soyler():
    k = Katalog.yukle(yollar.VERI)
    b = build_oku(yollar.VERI / "ornekler" / "f450_3s.json")
    fs = fizik_hesapla(k.coz(b.model_copy(update={"sase_id": "holybro_x500_v2"})), kati=False)
    u = [x for x in fs.uyarilar if "tahmin girdili hesap alanları" in x]
    assert len(u) == 1 and "şase 'holybro_x500_v2'" in u[0] and "atalet_3x3 ← sabit:YOGUNLUK" in u[0]
    fs = fizik_hesapla(k.coz(b), kati=False)   # F450 kaydında dayanak yok
    assert not any("tahmin girdili" in x for x in fs.uyarilar)
