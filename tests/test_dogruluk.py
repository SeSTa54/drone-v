"""K79: doğruluk modları ve ESC kütle kapsamı/konumu. Varsayılan (prototype) sonuçlar değişmez."""

import numpy as np
import pytest

from dronev import yollar
from dronev.fizik import fizik_hesapla
from dronev.fizik.dogruluk import kritik_tahminler
from dronev.orkestra import en_iyi_build
from dronev.sema import DroneBuild, Katalog, build_oku
from dronev.sema.ortak import DogrulukModu


@pytest.fixture(scope="module")
def kat():
    return Katalog.yukle(yollar.VERI)


def _cb(kat, sid):
    _, b, _ = en_iyi_build(kat, kat.sase(sid))
    return kat.coz(b)


def test_varsayilan_prototype_ek_kontrol_eklemez(kat):
    cb = kat.coz(build_oku(yollar.VERI / "ornekler" / "f450_3s.json"))
    assert cb.build.dogruluk_modu is None
    a, b = fizik_hesapla(cb, kati=False), fizik_hesapla(cb, kati=False, mod="prototype")
    assert [k.ad for k in a.kontroller] == [k.ad for k in b.kontroller]
    assert not any(k.ad.startswith("dogruluk_") for k in a.kontroller)
    assert a.model_dump() == b.model_dump()


def test_strict_tahmini_kritik_alanda_durur(kat):
    cb = _cb(kat, "dji_f450")
    fs = fizik_hesapla(cb, kati=False, mod=DogrulukModu.STRICT)
    k = fs.kontroller[-1]
    assert k.ad == "dogruluk_strict" and not k.gecti and not fs.gecti
    assert "batarya.kutle_kg" not in k.mesaj and "şase.kol_kutle_orani" in k.mesaj  # K81: Tattu beyanı
    assert any("aviyonik" in u for u in fs.uyarilar)
    # kayıtta atalet varsa kol oranı kritik değildir, atalet ve CoG kritiktir (X500: yoğunluktan, hesap←tahmin)
    t = kritik_tahminler(_cb(kat, "holybro_x500_v2"))
    assert "şase.kol_kutle_orani" not in t and "şase.atalet_3x3" in t


def test_strict_kati_modda_istisna(kat):
    from dronev.hatalar import FizikKapisiHatasi
    cb = _cb(kat, "dji_f450")
    with pytest.raises(FizikKapisiHatasi):
        fizik_hesapla(cb.model_copy(update={"build": cb.build.model_copy(update={"dogruluk_modu": "strict"})}))


def test_engineering_olasilik_kapisi(kat):
    fs = fizik_hesapla(_cb(kat, "dji_f450"), kati=False, mod="engineering")
    k = fs.kontroller[-1]
    assert k.ad == "dogruluk_engineering" and k.gecti and k.deger >= 0.95
    # K81 öncesi F550 seçimi (AIR2216 II + 4S 10000, oran 0.26) hover kapısının alt sınırına yakın: örneklerin bir
    # kısmı kapı dışı. Vida aralığı CAD ile düzeltilince bu bileşim seçilmiyor ama kapı aynı davranmalı.
    eski = Katalog(dict(kat._sase), kat._itki, kat._batarya, kat._motor)
    eski._sase["dji_f550"] = kat.sase("dji_f550").model_copy(update={"motor_vida_araligi_mm": [19.0, 25.0]})
    b = DroneBuild(sema_surumu="1.1", model_adi="f550_eski", sase_id="dji_f550",
                   itki_cifti_id="tmotor_air2216ii_920kv_t1045_4s", batarya_id="lipo_4s_10000", otopilot="px4")
    k = fizik_hesapla(eski.coz(b), kati=False, mod="engineering").kontroller[-1]
    assert not k.gecti and "hover_kapisi" in k.mesaj and "Wilson" in k.mesaj


def test_esc_bos_kutlede_cift_sayilmaz(kat):
    cb = _cb(kat, "dji_s1000")
    assert cb.sase.esc_bos_kutlede
    eski = cb.model_copy(update={"sase": cb.sase.model_copy(update={"esc_bos_kutlede": False})})
    fark = fizik_hesapla(eski, kati=False).toplam_kutle_kg - fizik_hesapla(cb, kati=False).toplam_kutle_kg
    assert fark == pytest.approx(len(cb.sase.hardpointler) * cb.itki.esc_kutle_kg)


@pytest.mark.parametrize("konum, oran", [("kol_ortasi", 0.25), ("govde", 0.0)])
def test_esc_konumu_ataleti(kat, konum, oran):
    cb = kat.coz(build_oku(yollar.VERI / "ornekler" / "f450_3s.json"))
    taban = fizik_hesapla(cb, kati=False)
    yeni = fizik_hesapla(cb.model_copy(update={"sase": cb.sase.model_copy(update={"esc_konumu": konum})}), kati=False)
    assert yeni.toplam_kutle_kg == pytest.approx(taban.toplam_kutle_kg)
    # düzlemsel quad'da Izz katkısı m·r²: kol ortasında ¼, gövdede (orijin) 0; CoG kayması ikinci mertebe
    r2 = sum(h.xyz_m[0] ** 2 + h.xyz_m[1] ** 2 for h in cb.sase.hardpointler)
    beklenen = cb.itki.esc_kutle_kg * r2 * (1 - oran)
    dIzz = np.asarray(taban.atalet_3x3)[2][2] - np.asarray(yeni.atalet_3x3)[2][2]
    assert dIzz == pytest.approx(beklenen, rel=0.02)
