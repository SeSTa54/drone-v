"""Komut satırı: dronev uret | fizik | sema-disa-aktar."""

import argparse
import json
import sys
from pathlib import Path

from . import yollar
from .fizik import fizik_hesapla
from .hatalar import DronevHatasi, FizikKapisiHatasi
from .sdf import paket_yaz
from .sema import Katalog, MotorModeli, build_oku
from .sema.disa_aktar import disa_aktar


def _coz(a):
    build = build_oku(a.build)
    if getattr(a, "motor_modeli", None):
        build = build.model_copy(update={"motor_modeli": MotorModeli(a.motor_modeli)})
    return Katalog.yukle(a.veri).coz(build)


def _uret(a):
    cb = _coz(a)
    fs = fizik_hesapla(cb)
    hedef = paket_yaz(cb, fs, a.cikti, a.sablonlar, zip_=a.zip)
    print(f"✓ {hedef}  (kütle {fs.toplam_kutle_kg:.3f} kg, hover gazı {fs.hover_gazi:.3f}, "
          f"itki/ağırlık {fs.itki_agirlik_orani:.2f})")
    for u in fs.uyarilar:
        print(f"  uyarı: {u}")


def _fizik(a):
    fs = fizik_hesapla(_coz(a), kati=False)
    print(json.dumps(fs.model_dump(mode="json"), ensure_ascii=False, indent=2))
    if not fs.gecti:
        raise FizikKapisiHatasi(fs)


def _sema(a):
    for y in disa_aktar(a.hedef):
        print(y)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="dronev", description="İHA Gazebo model üreticisi")
    alt = p.add_subparsers(dest="komut", required=True)
    for ad, f, yardim in [("uret", _uret, "Gazebo paketi üret"), ("fizik", _fizik, "yalnızca fizik sonucu")]:
        s = alt.add_parser(ad, help=yardim)
        s.add_argument("build", type=Path, help="drone_build.json")
        s.add_argument("--veri", type=Path, default=yollar.VERI)
        s.add_argument("--motor-modeli", choices=[m.value for m in MotorModeli])
        s.set_defaults(f=f)
        if ad == "uret":
            s.add_argument("--cikti", type=Path, default=yollar.CIKTILAR)
            s.add_argument("--sablonlar", type=Path, default=yollar.SABLONLAR)
            s.add_argument("--zip", action="store_true")
    s = alt.add_parser("sema-disa-aktar", help="JSON Schema dosyalarını yaz")
    s.add_argument("--hedef", type=Path, default=yollar.SEMA)
    s.set_defaults(f=_sema)
    a = p.parse_args(argv)
    try:
        a.f(a)
    except DronevHatasi as e:
        print(f"✗ {e}", file=sys.stderr)
        return e.cikis_kodu
    return 0


if __name__ == "__main__":
    sys.exit(main())
