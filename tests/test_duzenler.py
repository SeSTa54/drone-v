"""K32: quad/hexa/octo (X ve +) düzenleri: motor sırası, tork dengesi, fizik ve PX4/ArduPilot paketi."""

import json
import math

import pytest

from dronev import yollar
from dronev.fizik import fizik_hesapla
from dronev.fizik.kontroller import motor_sirasi_kontrol
from dronev.sabitler import DUZENLER, duzen_hardpointleri
from dronev.sdf import paket_yaz
from dronev.sema import CozulmusBuild, DroneBuild, Katalog, Sase

YARICAP = {4: 0.225, 6: 0.30, 8: 0.40}  # 10" pervanede komşu motorlar çakışmasın
PARCA = {"px4_octo": ("tmotor_mn3508_380kv_15x5_4s", "lipo_4s_5000", 0.55)}


def _sase(duzen, yaricap=None):
    d = json.loads((yollar.VERI / "saseler" / "dji_f450.json").read_text(encoding="utf-8"))
    n = len(DUZENLER[duzen])
    d.update(id=f"deneme_{duzen}", frame_duzeni=duzen, mtow_kg=4.0,
             max_pervane_inc=17, motor_vida_araligi_mm=[16.0, 19.0, 25.0],
             hardpointler=duzen_hardpointleri(duzen, yaricap or YARICAP[n], 0.03))
    return Sase.model_validate(d)


@pytest.mark.parametrize("duzen", sorted(DUZENLER))
def test_duzen_geometrisi(duzen):
    tablo = DUZENLER[duzen]
    assert sum(1 if y == "CCW" else -1 for _, y in tablo.values()) == 0  # tork dengesi
    sirali = sorted(tablo.values(), key=lambda t: t[0] % 360)
    assert all(a[1] != b[1] for a, b in zip(sirali, sirali[1:] + sirali[:1], strict=True))  # komşular ters döner
    assert motor_sirasi_kontrol(_sase(duzen)).gecti


def test_quad_x_eski_kayitla_ayni():
    f450 = Katalog.yukle(yollar.VERI).sase("dji_f450")
    for h, y in zip(sorted(f450.hardpointler, key=lambda h: h.motor_no), duzen_hardpointleri("quad_x", 1, 0),
                    strict=True):
        assert math.copysign(1, h.xyz_m[0]) == math.copysign(1, y["xyz_m"][0]) and h.yon.value == y["yon"]


def test_yanlis_sayi_reddedilir():
    d = json.loads((yollar.VERI / "saseler" / "dji_f450.json").read_text(encoding="utf-8"))
    d["frame_duzeni"] = "hexa_x"
    with pytest.raises(ValueError, match="6 hardpoint"):
        Sase.model_validate(d)


@pytest.mark.parametrize("duzen,otopilot", [("hexa_x", "px4"), ("octo_x", "px4"), ("hexa_plus", "ardupilot")])
def test_paket(tmp_path, duzen, otopilot):
    k = Katalog.yukle(yollar.VERI)
    itki, bat, r = PARCA.get(f"{otopilot}_{duzen[:4]}", ("e2212_920kv_1045_3s", "lipo_3s_5000", None))
    s = _sase(duzen, r)
    b = DroneBuild(sema_surumu="1.0", model_adi=f"m_{duzen}", sase_id=s.id, itki_cifti_id=itki,
                   batarya_id=bat, otopilot=otopilot)
    cb = CozulmusBuild(build=b, sase=s, itki=k._itki[b.itki_cifti_id], batarya=k._batarya[b.batarya_id])
    fs = fizik_hesapla(cb)
    assert fs.gecti and fs.motor_sayisi == len(DUZENLER[duzen])
    hedef = paket_yaz(cb, fs, tmp_path, yollar.SABLONLAR)
    if otopilot == "px4":
        af = next((hedef / "airframe").iterdir()).read_text()
        n = fs.motor_sayisi
        assert f"CA_ROTOR_COUNT {n}" in af and f"SIM_GZ_EC_FUNC{n} {100 + n}" in af
        assert ("Hexarotor" if n == 6 else "Octorotor") in af
    else:
        assert "FRAME_CLASS 2\nFRAME_TYPE 0" in (hedef / "ardupilot.parm").read_text()
