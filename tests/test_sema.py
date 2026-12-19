import json

import pytest
from pydantic import ValidationError

from dronev import yollar
from dronev.hatalar import KatalogHatasi, SemaHatasi
from dronev.sema import Katalog, Sase, build_oku
from dronev.sema.disa_aktar import SEMALAR, sema_metni


def _sase_dict():
    return json.loads((yollar.VERI / "saseler" / "dji_f450.json").read_text())


def test_ornek_veri_yuklenir(katalog):
    assert katalog.sase("dji_f450").bos_kutle_kg == 0.282


def test_bilinmeyen_alan_reddedilir():
    d = _sase_dict() | {"fazla": 1}
    with pytest.raises(ValidationError):
        Sase.model_validate(d)


def test_negatif_kutle_reddedilir():
    with pytest.raises(ValidationError):
        Sase.model_validate(_sase_dict() | {"bos_kutle_kg": -1})


def test_motor_no_ardisik_olmali():
    d = _sase_dict()
    d["hardpointler"][3]["motor_no"] = 3
    with pytest.raises(ValidationError, match="ardışık"):
        Sase.model_validate(d)


def test_yanlis_sema_surumu():
    with pytest.raises(ValidationError, match="sema_surumu"):
        Sase.model_validate(_sase_dict() | {"sema_surumu": "9.9"})


def test_asimetrik_atalet_reddedilir():
    I = [[1e-2, 1e-4, 0], [0, 1e-2, 0], [0, 0, 2e-2]]
    with pytest.raises(ValidationError, match="simetrik"):
        Sase.model_validate(_sase_dict() | {"atalet_3x3": I})


def test_hucre_uyumsuzlugu_reddedilir(katalog):
    with pytest.raises(KatalogHatasi, match="K5"):
        katalog.coz(build_oku(yollar.VERI / "ornekler" / "f450_4s.json"))


def test_eksik_id(katalog):
    b = build_oku(yollar.VERI / "ornekler" / "f450_3s.json").model_copy(update={"sase_id": "yok"})
    with pytest.raises(KatalogHatasi, match="katalogda yok"):
        katalog.coz(b)


def test_gecersiz_build_dosyasi(tmp_path):
    y = tmp_path / "b.json"
    y.write_text('{"sema_surumu": "1.0"}')
    with pytest.raises(SemaHatasi):
        build_oku(y)


def test_tekrarlanan_id(tmp_path):
    import shutil
    shutil.copytree(yollar.VERI, tmp_path / "veri")
    shutil.copy(tmp_path / "veri/saseler/dji_f450.json", tmp_path / "veri/saseler/kopya.json")
    with pytest.raises(KatalogHatasi, match="iki kez"):
        Katalog.yukle(tmp_path / "veri")


def test_uyumlu_itki_filtresi(katalog):
    ids = [i.id for i in katalog.uyumlu_itki_ciftleri(katalog.sase("dji_f450"))]
    assert "e2212_920kv_1045_3s" in ids and "tmotor_mn3508_380kv_15x5_4s" not in ids  # 15" > 10" sınırı


@pytest.mark.parametrize("ad", sorted(SEMALAR))
def test_json_sema_depoyla_senkron(ad):
    """sema/*.schema.json dosyaları modellerle aynı olmalı: `dronev sema-disa-aktar` çalıştırın."""
    assert (yollar.SEMA / f"{ad}.schema.json").read_text(encoding="utf-8") == sema_metni(SEMALAR[ad])


def test_itki_kayitlari_ham_tablodan_yeniden_uretilir(tmp_path):
    """K34: veri/ham/*.json olan her itki kaydı `dronev katsayi` ile bayt bayt aynı üretilir (elle düzeltme yok)."""
    from dronev.katsayi import uydur_ve_yaz

    hamlar = sorted((yollar.VERI / "ham").glob("*.json"))
    assert hamlar
    for ham in hamlar:
        yeni, _ = uydur_ve_yaz(ham, tmp_path)
        assert yeni.read_text(encoding="utf-8") == (yollar.VERI / "itki" / yeni.name).read_text(encoding="utf-8")
