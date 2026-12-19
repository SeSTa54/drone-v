"""K42: alan bazlı köken, 1.0 → 1.1 göçü ve köken özeti."""

import json
import shutil

import pytest
from pydantic import ValidationError

from dronev import yollar
from dronev.fizik import fizik_hesapla
from dronev.katsayi import uydur
from dronev.sema import SEMA_SURUMU, BataryaProfili, ItkiCifti, Katalog, Sase, build_oku
from dronev.sema.goc import katalog_goc, koken_ozeti
from dronev.sema.ortak import Koken


def _sase11():
    return json.loads((yollar.VERI / "saseler" / "dji_f450.json").read_text())


def _sase10():
    d = _sase11()
    del d["koken"]
    return d | {"sema_surumu": "1.0", "tahmini_alanlar": ["kol_kutle_orani", "hardpointler.z"]}


def test_sase_1_0_goc_eder():
    s = Sase.model_validate(_sase10())
    assert s.sema_surumu == SEMA_SURUMU
    assert s.koken["kol_kutle_orani"] is Koken.TAHMIN and s.koken["bos_kutle_kg"] is Koken.BEYAN
    assert s.koken["hardpointler"] is Koken.HESAP and s.koken["payload_mount"] is Koken.TAHMIN
    assert "atalet_3x3" not in s.koken  # değer yok: köken de yok
    assert s.koken_of("hardpointler.z") is Koken.TAHMIN and s.koken_of("hardpointler.x") is Koken.HESAP
    assert s.tahmini_alanlar == ["hardpointler.z", "kol_kutle_orani", "payload_mount"]


def test_eksik_koken_reddedilir():
    d = _sase11()
    del d["koken"]["bos_kutle_kg"]
    with pytest.raises(ValidationError, match="koken eksik"):
        Sase.model_validate(d)


def test_bilinmeyen_koken_alani_ve_degeri_reddedilir():
    with pytest.raises(ValidationError, match="bilinmeyen alan"):
        Sase.model_validate(_sase11() | {"koken": _sase11()["koken"] | {"renk": "beyan"}})
    with pytest.raises(ValidationError):
        Sase.model_validate(_sase11() | {"koken": _sase11()["koken"] | {"mtow_kg": "sanirim"}})


def test_eski_tahmini_alanlar_1_1_kaydinda_reddedilir():
    with pytest.raises(ValidationError):
        Sase.model_validate(_sase11() | {"tahmini_alanlar": []})


def test_itki_1_0_tahmini_kayit_tamamen_tahmin():
    d = json.loads((yollar.VERI / "itki" / "e2212_920kv_1045_3s.json").read_text())
    del d["koken"]
    i = ItkiCifti.model_validate(d | {"sema_surumu": "1.0", "tahmini": True})
    assert set(i.koken.values()) == {Koken.TAHMIN} and i.tahmini
    assert "omega_min_olculmus_rad_s" not in i.koken  # değer yok


def test_batarya_tahmini_kaynak():
    d = json.loads((yollar.VERI / "bataryalar" / "lipo_3s_2200.json").read_text())
    del d["koken"]
    b = BataryaProfili.model_validate(d | {"sema_surumu": "1.0"})
    assert b.tahmini_alanlar == ["boyut_m", "kapasite_mah", "kutle_kg"]


def test_katsayi_kokeni():
    ham = json.loads(next((yollar.VERI / "ham").glob("hobbywing_m4006highprot_330kv_msc16x5_4_6s.json")).read_text())
    k, _ = uydur(ham)
    assert k["koken"]["kf"] == "hesap" and k["koken"]["km"] == "hesap"  # tork tablosu var
    assert not ItkiCifti.model_validate(k).tahmini
    assert k["koken"]["pervane_kutle_kg"] == "tahmin" and k["koken"]["omega_max_rad_s"] == "beyan"
    torksuz = ham | {"satirlar": [{kk: v for kk, v in s.items() if kk != "tork_nm"} for s in ham["satirlar"]]}
    assert uydur(torksuz)[0]["koken"]["km"] == "tahmin"


def test_katalog_goc_yerinde_ve_tekrarlanabilir(tmp_path):
    veri = tmp_path / "veri"
    shutil.copytree(yollar.VERI, veri)
    for klasor in ("saseler", "bataryalar"):
        for y in (veri / klasor).glob("*.json"):  # depodaki 1.1 kayıtlarını 1.0'a geri çevir
            d = json.loads(y.read_text())
            kok = d.pop("koken")
            d["sema_surumu"] = "1.0"
            if klasor == "saseler":
                d["tahmini_alanlar"] = sorted(a for a, v in kok.items() if v == "tahmin" and a != "payload_mount")
            y.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
    hp = veri / "itki" / "hobbywing_m4006highprot_330kv_msc16x5_4_6s.json"
    d = json.loads(hp.read_text())
    d.pop("koken")
    hp.write_text(json.dumps(d | {"sema_surumu": "1.0", "tahmini": True}, ensure_ascii=False, indent=2) + "\n")
    yapilan = katalog_goc(veri)
    assert len(yapilan) == 22 + 14 + 1  # K81: 6 Tattu ürün bataryası
    assert {p.name: y for p, y in yapilan}[hp.name].startswith("katsayi")
    for klasor in ("saseler", "bataryalar", "itki"):  # göç depodaki 1.1 dosyalarını aynen üretir
        for y in (veri / klasor).glob("*.json"):
            depo = json.loads((yollar.VERI / klasor / y.name).read_text())
            hesap_1_1 = {a for a, v in depo.get("koken", {}).items()
                         if v == "hesap" and klasor == "saseler" and a not in Sase._HESAP_1_0}
            if hesap_1_1:  # 1.0 bu alanları "hesap" ifade edemez (ör. S1000 beyanlardan türetilmiş kütle, K76)
                goc = json.loads(y.read_text())
                assert {a: v for a, v in goc["koken"].items() if a not in hesap_1_1} == \
                    {a: v for a, v in depo["koken"].items() if a not in hesap_1_1}, y.name
                assert {k: v for k, v in goc.items() if k != "koken"} == \
                    {k: v for k, v in depo.items() if k != "koken"}, y.name
                continue
            assert y.read_text() == (yollar.VERI / klasor / y.name).read_text(), y.name
    assert katalog_goc(veri) == []


def test_koken_ozeti_ve_depo_dosyasi_guncel(katalog):
    metin = koken_ozeti(katalog)
    assert "| dji_f450 |" in metin and "## Toplam" in metin
    assert (yollar.DEPO_KOKU / "docs" / "katalog" / "koken-ozeti.md").read_text() == metin


def test_fizik_uyarisi_bataryayi_da_soyler(katalog):
    cb = katalog.coz(build_oku(yollar.VERI / "ornekler" / "f450_3s.json"))
    s = fizik_hesapla(cb)
    assert any(u.startswith("batarya 'lipo_3s") for u in s.uyarilar)


def test_1_0_build_dosyasi_hala_okunur(tmp_path):
    d = json.loads((yollar.VERI / "ornekler" / "f450_3s.json").read_text()) | {"sema_surumu": "1.0"}
    y = tmp_path / "b.json"
    y.write_text(json.dumps(d))
    assert build_oku(y).sase_id == "dji_f450"


def test_depo_katalogu_tamamen_guncel_surumde():
    for klasor in ("saseler", "itki", "bataryalar"):
        for y in (yollar.VERI / klasor).glob("*.json"):
            assert json.loads(y.read_text())["sema_surumu"] == SEMA_SURUMU, y
    assert Katalog.yukle(yollar.VERI)
