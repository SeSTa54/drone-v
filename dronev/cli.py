"""Komut satırı: dronev uret | fizik | sema-disa-aktar."""

import argparse
import json
import sys
from pathlib import Path

from pydantic import ValidationError

from . import yollar
from .fizik import fizik_hesapla
from .hatalar import DronevHatasi, FizikKapisiHatasi, SemaHatasi
from .kurulum import kur
from .sdf import paket_yaz
from .sema import DroneBuild, Katalog, MotorModeli, build_oku
from .sema.disa_aktar import disa_aktar


def _coz(a):
    build = build_oku(a.build)
    if getattr(a, "motor_modeli", None):
        try:
            build = DroneBuild.model_validate(build.model_dump() | {"motor_modeli": a.motor_modeli})
        except ValidationError as e:
            raise SemaHatasi(f"geçersiz --motor-modeli: {e}") from e
    return Katalog.yukle(a.veri).coz(build)


def _uret(a):
    cb = _coz(a)
    fs = fizik_hesapla(cb)
    hedef = paket_yaz(cb, fs, a.cikti, a.sablonlar, zip_=a.zip)
    print(f"✓ {hedef}  (kütle {fs.toplam_kutle_kg:.3f} kg, hover gazı {fs.hover_gazi:.3f}, "
          f"itki/ağırlık {fs.itki_agirlik_orani:.2f})")
    for u in fs.uyarilar:
        print(f"  uyarı: {u}")
    rapor = hedef / "meshes" / f"{cb.sase.id}_rapor.json"
    if rapor.exists():
        for u in json.loads(rapor.read_text(encoding="utf-8"))["uyarilar"]:
            print(f"  mesh uyarısı: {u}")


def _fizik(a):
    fs = fizik_hesapla(_coz(a), kati=False)
    print(json.dumps(fs.model_dump(mode="json"), ensure_ascii=False, indent=2))
    if not fs.gecti:
        raise FizikKapisiHatasi(fs)


def _kur(a):
    if a.build:
        cb = _coz(a)
        paket = paket_yaz(cb, fizik_hesapla(cb), a.cikti, yollar.SABLONLAR)
    else:
        paket = a.paket
    s = kur(paket, a.px4, uzerine_yaz=a.uzerine_yaz, render_engine=a.render_engine)
    print(f"✓ model:    {s.model_dizini}\n✓ airframe: {s.airframe_dosyasi}\nÇalıştırmak için:\n  {s.calistir}")


def _mesh(a):
    from .mesh import mesh_dosyasi, mesh_isle

    sase = Katalog.yukle(a.veri).sase(a.sase_id)
    if sase.mesh is None:
        raise SemaHatasi(f"şase '{sase.id}' için mesh tanımlı değil (parametrik görsel kullanılıyor)")
    r = mesh_isle(mesh_dosyasi(sase.mesh.yol_veya_url, sase.mesh.sha256, a.veri), sase.mesh, sase, a.cikti)
    print(json.dumps(r.sozluk(), ensure_ascii=False, indent=2))
    print("\nŞase kaydı için öneri (K26, tahmini_alanlar'a 'atalet_3x3' ekleyin):", file=sys.stderr)
    oneri = {"carpisma_kutusu_m": [round(x, 4) for x in r.carpisma_kutusu_m]}
    if r.atalet_3x3:
        oneri["atalet_3x3"] = [[float(f"{v:.6g}") for v in satir] for satir in r.atalet_3x3]
    print(json.dumps(oneri, ensure_ascii=False), file=sys.stderr)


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
    s = alt.add_parser("kur", help="PX4 paketini PX4-Autopilot ağacına ekle (yalnız ekleme)")
    g = s.add_mutually_exclusive_group(required=True)
    g.add_argument("--build", type=Path, help="drone_build.json (önce üretir)")
    g.add_argument("--paket", type=Path, help="önceden üretilmiş paket klasörü")
    s.add_argument("--px4", type=Path, default=Path("~/src/PX4-Autopilot"))
    s.add_argument("--veri", type=Path, default=yollar.VERI)
    s.add_argument("--cikti", type=Path, default=yollar.CIKTILAR)
    s.add_argument("--uzerine-yaz", action="store_true")
    s.add_argument("--render-engine", default="ogre", help="UTM/VirGL için ogre (ogre2 çöküyor)")
    s.set_defaults(f=_kur, motor_modeli=None)
    s = alt.add_parser("mesh", help="şasenin 3D modelini işle, rapor ve atalet önerisi ver")
    s.add_argument("sase_id")
    s.add_argument("--veri", type=Path, default=yollar.VERI)
    s.add_argument("--cikti", type=Path, default=yollar.CIKTILAR / "mesh")
    s.set_defaults(f=_mesh)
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
