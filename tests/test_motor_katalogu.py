"""K43: motor kataloğu tek kaynak; itki çiftleriyle tutarlılık."""

import json
import shutil

import pytest

from dronev import yollar
from dronev.hatalar import KatalogHatasi
from dronev.motor_katalogu import kv_coz, motor_katalogu_yaz, motorlari_turet
from dronev.sema import Katalog
from dronev.sema.ortak import Koken


@pytest.fixture
def veri(tmp_path):
    hedef = tmp_path / "veri"
    shutil.copytree(yollar.VERI, hedef)
    return hedef


def test_kv_coz():
    assert kv_coz("tmotor_mn3508_kv380") == 380 and kv_coz("dji_2212_920kv") == 920 and kv_coz("ozel_motor") is None


def test_depodaki_motor_katalogu_guncel(veri):
    motor_katalogu_yaz(veri)
    for y in (yollar.VERI / "motorlar").glob("*.json"):
        assert (veri / "motorlar" / y.name).read_text() == y.read_text(), y.name
    assert len(list((veri / "motorlar").glob("*.json"))) == len(list((yollar.VERI / "motorlar").glob("*.json")))


def test_her_itki_ciftinin_motoru_var(katalog):
    for i in katalog._itki.values():
        assert katalog.motor(i.motor_id).kutle_kg == i.motor_kutle_kg


def test_celisen_cift_reddedilir(veri):
    y = veri / "itki" / "tmotor_mn3508_380kv_15x5_4s.json"
    d = json.loads(y.read_text())
    y.write_text(json.dumps(d | {"motor_kutle_kg": 0.2}, ensure_ascii=False, indent=2))
    with pytest.raises(KatalogHatasi, match="K43"):
        Katalog.yukle(veri)


def test_motoru_olmayan_cift_reddedilir(veri):
    (veri / "motorlar" / "tmotor_mn3508_kv380.json").unlink()
    with pytest.raises(KatalogHatasi, match="veri/motorlar'da yok"):
        Katalog.yukle(veri)


def test_ayni_motor_iki_ciftte_celisirse_uretim_durur(katalog):
    ciftler = [i for i in katalog._itki.values() if i.motor_id == "hobbywing_m4006highprot_kv330"]
    assert len(ciftler) == 2
    bozuk = [ciftler[0], ciftler[1].model_copy(update={"motor_kutle_kg": 0.1})]
    with pytest.raises(KatalogHatasi, match="çelişiyor"):
        motorlari_turet(bozuk)


def test_iki_ciftten_daha_kesin_koken_kalir(katalog):
    ciftler = [i for i in katalog._itki.values() if i.motor_id == "hobbywing_m4006highprot_kv330"]
    tahminli = ciftler[1].model_copy(update={"koken": ciftler[1].koken | {"motor_kutle_kg": Koken.TAHMIN}})
    m = motorlari_turet([ciftler[0], tahminli])["hobbywing_m4006highprot_kv330"]
    assert m["koken"]["kutle_kg"] == "beyan"


def test_otomatik_secim_kucuk_pervaneyi_dislar(katalog):
    """K44: 10 inçlik X500'e 5 inçlik FPV pervanesi otomatik seçimde önerilmez; açık seçimde reddedilmez."""
    x500 = katalog.sase("holybro_x500_v2")
    capler = {i.pervane_inc for i in katalog.uyumlu_itki_ciftleri(x500)}
    assert capler and min(capler) >= 6.0
    from dronev.sema import DroneBuild
    b = DroneBuild(sema_surumu="1.1", model_adi="x", sase_id=x500.id,
                   itki_cifti_id="sunnysky_er2205_2500kv_gf5040x3_4s", batarya_id="lipo_4s_5000")
    assert katalog.coz(b).itki.pervane_inc == 5
