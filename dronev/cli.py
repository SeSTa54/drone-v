"""Komut satırı: dronev uret | fizik | sema-disa-aktar."""

import argparse
import json
import sys
from pathlib import Path

from pydantic import ValidationError

from . import yollar
from .fizik import fizik_hesapla
from .hatalar import DronevHatasi, FizikKapisiHatasi, KatalogHatasi, SdfHatasi, SemaHatasi
from .kurulum import kur
from .sdf import paket_yaz
from .sema import SEMA_SURUMU, DroneBuild, Katalog, MotorModeli, build_oku
from .sema.disa_aktar import disa_aktar
from .sema.ortak import DogrulukModu


def _coz(a):
    build = build_oku(a.build)
    if getattr(a, "dogruluk", None):   # K79
        build = build.model_copy(update={"dogruluk_modu": DogrulukModu(a.dogruluk)})
    if getattr(a, "motor_modeli", None):
        try:
            build = DroneBuild.model_validate(build.model_dump() | {"motor_modeli": a.motor_modeli})
        except ValidationError as e:
            raise SemaHatasi(f"geçersiz --motor-modeli: {e}") from e
    return Katalog.yukle(a.veri).coz(build)


def _uret(a):
    cb = _coz(a)
    fs = fizik_hesapla(cb)
    hedef = paket_yaz(cb, fs, a.cikti, a.sablonlar, zip_=a.zip, veri_koku=a.veri)
    print(f"✓ {hedef}  (kütle {fs.toplam_kutle_kg:.3f} kg, itki oranı {fs.itki_orani:.3f}, "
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
        paket = paket_yaz(cb, fizik_hesapla(cb), a.cikti, yollar.SABLONLAR, veri_koku=a.veri)
    else:
        paket = a.paket
    s = kur(paket, a.px4, uzerine_yaz=a.uzerine_yaz, render_engine=a.render_engine)
    for n in s.notlar:
        print(f"! {n}")
    print(f"✓ model:    {s.model_dizini}\n✓ airframe: {s.airframe_dosyasi}\nÇalıştırmak için:\n  {s.calistir}")


def _katalog(a):
    k = Katalog.yukle(a.veri)
    for sase in k._sase.values():
        print(f"{sase.id:24s} {sase.ad}  (uyumlu itki çifti: {len(k.uyumlu_itki_ciftleri(sase))})")


def _olustur(a):
    """Ürün adından (şase id) uçtan uca: uyumlu itki + batarya seç, fizikten geçir, build yaz, paketi üret."""
    from .orkestra import esc_ekle, secim_puani

    k = Katalog.yukle(a.veri)
    sase = k.sase(a.sase_id)
    adaylar = []
    itkiler = [k.itki_cifti(a.itki)] if a.itki else k.uyumlu_itki_ciftleri(sase)
    for it in itkiler:
        bataryalar = [k.batarya(a.batarya)] if a.batarya else [b for b in k._batarya.values() if b.hucre == it.hucre]
        for bat in bataryalar:
            build = DroneBuild(sema_surumu=SEMA_SURUMU, model_adi=a.ad or f"{sase.id}_{bat.id}"[:60],
                               sase_id=sase.id, itki_cifti_id=it.id, batarya_id=bat.id, otopilot=a.otopilot,
                               dogruluk_modu=a.dogruluk)
            try:
                cb = k.coz(build)
                # seçim prototype, son build kendi modunda; K82: kit kütlesine sığmayan çift (K80) burada elenir
                fs = fizik_hesapla(cb, kati=False, mod=DogrulukModu.PROTOTYPE)
            except DronevHatasi:
                continue
            if fs.gecti:
                adaylar.append((secim_puani(fs.itki_orani, it, sase, fs.toplam_kutle_kg, bat), build, cb, fs))
    if not adaylar:
        raise KatalogHatasi(f"'{sase.id}' için fizik kapısından geçen motor/pervane/batarya bileşimi yok")
    _, build, cb, fs = min(adaylar, key=lambda x: x[0])
    if a.esc:   # K83: ESC açıkça verildi
        build = build.model_copy(update={"esc_id": a.esc})
        cb = k.coz(build)
        fs = fizik_hesapla(cb, kati=False, mod=DogrulukModu.PROTOTYPE)
    elif (e := esc_ekle(k, build, mod=DogrulukModu.PROTOTYPE)) is not None:
        build, cb, fs = e
    yol = a.build_dizini / f"{build.model_adi}.json"
    yol.parent.mkdir(parents=True, exist_ok=True)
    yol.write_text(json.dumps(build.model_dump(mode="json", exclude_none=True), ensure_ascii=False, indent=2) + "\n",
                   encoding="utf-8")
    esc = f" + ESC {cb.esc.id}" if cb.esc else " + ESC (çiftin tahmini)"
    print(f"seçilen: {cb.itki.id} + {cb.batarya.id}{esc} (itki oranı {fs.itki_orani:.2f}, {len(adaylar)} aday içinden)")
    print(f"build:   {yol}")
    a.build = yol
    a.motor_modeli = None
    _uret(a)


def _durum(a):
    import json

    from .orkestra import durum_hesapla, durum_metni, json_metni, toplu_durum, toplu_metin

    px4 = a.px4.expanduser() if a.px4 else None
    if a.hedef in (None, "hepsi"):
        t = toplu_durum(veri=a.veri, cikti=a.cikti, px4=px4)
        print(json.dumps(t.sozluk(), ensure_ascii=False, indent=2) if a.json else toplu_metin(t))
        return
    d = durum_hesapla(a.hedef, veri=a.veri, cikti=a.cikti, px4=px4)
    print(json_metni(d) if a.json else durum_metni(d))


def _kuyruk(a):
    from .orkestra import kuyruga_ekle, kuyruk_isaretle, kuyruk_yukle

    if a.islem == "ekle":
        for h in a.hedefler:
            print(("eklendi: " if kuyruga_ekle(h, a.kaynak or "", a.veri) else "zaten var: ") + h)
    elif a.islem == "isaretle":
        for h in a.hedefler:
            kuyruk_isaretle(h, a.durum, a.not_ or "", a.veri)
    else:
        for u in kuyruk_yukle(a.veri):
            print(f"{u['durum']:8s} {u['hedef']}  {u['kaynak']}  {u['not']}")


def _kesfet(a):
    from .kesif import kesfet, toplu_kesfet
    from .kesif.modeller import KAYNAKLAR

    kaynaklar = set(a.model_kaynaklari.split(",")) if a.model_kaynaklari else set(KAYNAKLAR)
    if a.hedef in (None, "hepsi"):
        raporlar = toplu_kesfet(veri=a.veri, en_fazla=a.en_fazla, aday_bul=not a.aday_bulma, cevrimdisi=a.cevrimdisi,
                                onbellek=a.onbellek, model_kaynaklari=kaynaklar)
        sayac = {}
        for r in raporlar:
            sayac[r.durum] = sayac.get(r.durum, 0) + 1
        print(f"işlenen {len(raporlar)}: " + ", ".join(f"{k} {v}" for k, v in sorted(sayac.items())))
        return
    metinler = []
    for m in a.metin or []:
        dosya, _, etiket = m.partition("=")
        metinler.append((etiket or f"dosya:{Path(dosya).name}", Path(dosya).read_text(encoding="utf-8")))
    r = kesfet(a.hedef, veri=a.veri, urls=a.url or [], metinler=metinler, cevrimdisi=a.cevrimdisi,
               onbellek=a.onbellek, model_kaynaklari=kaynaklar, yaz=not a.yazma, uzerine_yaz=a.uzerine_yaz)
    if a.json:
        print(json.dumps(r.model_dump(mode="json"), ensure_ascii=False, indent=2))
        return
    print(f"{r.ad} → {r.sase_id}: {r.durum}, yol: {r.entegrasyon_yolu}")
    for alan, o in sorted(r.olculer.items()):
        print(f"  {alan:22s} {o.deger}  [{o.guven}]" + (f"  çatışma: {[c['deger'] for c in o.catisma]}" if o.catisma else ""))
    for m in r.modeller:
        print(f"  model: {m.kaynak:10s} {m.lisans.karar.value:11s} {m.baslik[:70]}")
    for k in r.karar_noktalari:
        print(f"  {'✗' if k.ciddiyet == 'engel' else '?'} {k.kod}: {k.mesaj}  → {k.varsayilan}")
    if r.fizik_denemesi:
        print(f"  fizik: {r.fizik_denemesi}")
    if r.sase_dosyasi:
        print(f"  şase: {r.sase_dosyasi}")


def _kesif_tablo(a):
    from .kesif.tablo import tablo_yaz

    print(tablo_yaz(a.veri, a.hedef_dosya))


def _rapor(a):
    import datetime

    from .orkestra import rapor_metni

    a.cikis.parent.mkdir(parents=True, exist_ok=True)
    a.cikis.write_text(rapor_metni(veri=a.veri, cikti=a.cikti, tarih=datetime.datetime.now(datetime.UTC).date().isoformat()),
                       encoding="utf-8")
    print(a.cikis)


def _katsayi(a):
    from .katsayi import uydur_ve_yaz

    for yol in a.ham:
        hedef, rapor = uydur_ve_yaz(yol, a.veri / "itki")
        print(f"{hedef}: kf R²={rapor['kf_r2']:.3f}, km {rapor['km_yontemi']}, {rapor['nokta']} nokta")
        for u in rapor["denetim"]["itki"]["uyarilar"]:
            print(f"  uyarı: {u}", file=sys.stderr)


def _itki_rapor(a):
    """K69: CAD-to-SIM static_run raporu: CSV+profil ya da drone-v ham tabloları (--hepsi)."""
    import json

    from .itki_rapor import csv_raporu, ham_raporu

    if a.hepsi:
        a.cikti.mkdir(parents=True, exist_ok=True)
        sayac: dict[str, int] = {}
        for yol in sorted((a.veri / "ham").glob("*.json")):
            r = ham_raporu(yol)
            (a.cikti / f"{yol.stem}.rapor.json").write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n",
                                                           encoding="utf-8")
            anahtar = " ".join(f"{u}={r['status_by_use'][u]}" for u in ("thrust_fit", "torque_fit", "gazebo_mapping"))
            sayac[anahtar] = sayac.get(anahtar, 0) + 1
            for b in r["issues"]:
                sayac[b["code"]] = sayac.get(b["code"], 0) + 1
        for k, n in sorted(sayac.items()):
            print(f"{n:4d}  {k}")
        return
    if a.girdi is None:
        raise SystemExit("girdi dosyası ya da --hepsi gerekli")
    r = csv_raporu(a.girdi, a.profil) if a.girdi.suffix.lower() == ".csv" else ham_raporu(a.girdi)
    metin = json.dumps(r, ensure_ascii=False, indent=1) + "\n"
    if a.cikti:
        a.cikti.write_text(metin, encoding="utf-8")
    else:
        print(metin, end="")
    print("durum: " + ", ".join(f"{k}={v}" for k, v in r["status_by_use"].items()), file=sys.stderr)


def _paket_dogrula(a):
    from .sdf.paket import paket_dogrula

    sorunlar = paket_dogrula(a.paket)
    for s in sorunlar:
        print(s, file=sys.stderr)
    print("manifest uyumlu" if not sorunlar else f"{len(sorunlar)} sorun")
    if sorunlar:
        raise SdfHatasi(f"{a.paket}: paket manifestle uyuşmuyor")


def _katalog_goc(a):
    from .sema.goc import katalog_goc

    yapilan = katalog_goc(a.veri)
    for yol, yontem in yapilan:
        print(f"{yol}: 1.0 → {SEMA_SURUMU} ({yontem})")
    print(f"{len(yapilan)} kayıt göç etti" if yapilan else "bütün kayıtlar güncel")


def _motor_katalogu(a):
    from .motor_katalogu import motor_katalogu_yaz

    yazilan = motor_katalogu_yaz(a.veri)
    print(f"{len(yazilan)} motor kaydı yazıldı → {a.veri / 'motorlar'}")


def _koken_ozeti(a):
    from .sema.goc import koken_ozeti

    a.cikis.parent.mkdir(parents=True, exist_ok=True)
    a.cikis.write_text(koken_ozeti(Katalog.yukle(a.veri)), encoding="utf-8")
    print(a.cikis)


def _oneri_ozeti(a):
    from .oneri import oneri_ozeti

    a.cikis.parent.mkdir(parents=True, exist_ok=True)
    a.cikis.write_text(oneri_ozeti(a.veri), encoding="utf-8")
    print(a.cikis)


def _katsayi_denetim(a):
    import datetime

    from .katsayi import denetim_metni

    a.cikis.parent.mkdir(parents=True, exist_ok=True)
    a.cikis.write_text(denetim_metni(a.veri / "ham", datetime.datetime.now(datetime.UTC).date().isoformat()),
                       encoding="utf-8")
    print(a.cikis)


def _veriye_gore(dosya: Path, veri: Path) -> str:
    """K77: `olustur` yerel mesh yolunu veri köküne göre çözer. Dosya veri kökü altındaysa göreli, değilse mutlak yol
    yazılır (göreli yazılan yol yanlış dizinde aranıyordu)."""
    d = Path(dosya).resolve()
    try:
        return str(d.relative_to(Path(veri).resolve()))
    except ValueError:
        return str(d)


def _cad_taslak(a):
    from .mesh.cad_taslak import cad_taslagi

    vida = [float(v) for v in a.vida.split(",")] if a.vida else None
    sase, notlar = cad_taslagi(a.dosya, a.id, a.ad, lisans=a.lisans, kaynak=a.kaynak, yukari=a.yukari, ileri=a.ileri,
                               bos_kutle_kg=a.kutle, mtow_kg=a.mtow, vida_mm=vida,
                               yol_kaydi=a.yol_kaydi or _veriye_gore(a.dosya, a.veri), max_pervane_inc=a.pervane)
    metin = json.dumps(sase, ensure_ascii=False, indent=2) + "\n"
    if Path(sase["mesh"]["yol_veya_url"]).is_absolute():
        notlar.append("mesh yolu mutlak (dosya veri kökü dışında): kaydı depoya eklemeden önce dosyayı veri/ altına "
                      "taşıyın ya da --yol-kaydi verin (depo herkese açık, kişisel yol yazılmaz)")
    for n in notlar:
        print(f"! {n}", file=sys.stderr)
    if not a.yaz:
        print(metin, end="")
        return
    hedef = a.veri / "saseler" / f"{a.id}.json"
    if hedef.exists():
        raise KatalogHatasi(f"{hedef} zaten var; taslak üzerine yazılmaz")
    hedef.write_text(metin, encoding="utf-8")
    print(f"✓ {hedef}: {sase['frame_duzeni']}, {len(sase['hardpointler'])} motor, boş kütle {sase['bos_kutle_kg']} kg "
          f"({sase['koken']['bos_kutle_kg']}), atalet {'hesap' if sase.get('atalet_3x3') else 'parametrik'}")


def _cad_capraz(a):
    from .mesh.cad_capraz import capraz_denetim
    from .sema import Sase

    dosyalar = [a.veri / "saseler" / f"{i}.json" for i in a.id] if a.id else sorted((a.veri / "saseler").glob("*.json"))
    sonuclar, hata = [], 0
    for f in dosyalar:
        s = Sase.model_validate_json(f.read_text(encoding="utf-8"))
        if s.mesh is None:
            continue
        try:
            r = capraz_denetim(s, a.veri, a.tolerans)
        except Exception as e:  # bir kaydın hatası diğerlerini durdurmaz
            r = {"id": s.id, "gecti": False, "hata": f"{type(e).__name__}: {e}"}
        sonuclar.append(r)
        hata += not r["gecti"]
    if a.json:
        print(json.dumps(sonuclar, ensure_ascii=False, indent=2))
    else:
        for r in sonuclar:
            if "hata" in r:
                print(f"✗ {r['id']}: {r['hata']}")
                continue
            print(f"{'✓' if r['gecti'] else '✗'} {r['id']}: {r['duzen_taslak']}/{r['duzen_katalog']}, motor yarıçapı "
                  f"{r['r_taslak_m']} / {r['r_katalog_m']} m ({r['r_fark_mm']:+} mm, %{100 * r['r_goreli']:+.1f}), "
                  f"hardpoint z farkı {r['hardpoint_z_fark_mm']:+} mm")
    if hata:
        sys.exit(1)


def _kutle_ozellikleri(a):
    from .mesh.hat import parca_kutle_ozellikleri

    r = parca_kutle_ozellikleri(a.dosya, a.kutle, a.yukari, a.ileri)
    if a.brep:
        from .mesh.brep import brep_karsilastir
        r["brep_kontrol"] = brep_karsilastir(a.dosya, a.yukari, a.ileri)
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
        return
    print(f"{r['kaynak']}: {len(r['parcalar'])} parça (yoğunluklar tipik değer, köken tahmin); kaynak yukarı "
          f"{r['eksen']['yukari']}, ileri {r['eksen']['ileri']} → ENU")
    print(f"  {'parça':32s} {'malzeme':18s} {'hacim cm³':>10s} {'kütle g':>9s}")
    for p in r["parcalar"]:
        h = f"{p['hacim_m3'] * 1e6:10.2f}" if p["hacim_m3"] is not None else f"{'açık':>10s}"
        m = f"{p['kutle_kg'] * 1e3:9.1f}" if p["kutle_kg"] is not None else f"{'-':>9s}"
        print(f"  {p['ad'][:32]:32s} {p['malzeme']:18s} {h} {m}")
    t = r["toplam"]
    print(f"toplam (hariç parçalar dışı): {t['kutle_hesap_kg'] * 1e3:.1f} g, kapalı yüzey payı %{t['kapali_oran'] * 100:.0f}")
    if t["atalet_3x3"] is not None:
        I = t["atalet_3x3"]
        olcek = f", {a.kutle} kg'a ölçekli (×{t['olcek']:.3f})" if t["olcek"] else ""
        print(f"CoG {[round(c, 4) for c in t['cog_m']]} m; Ixx/Iyy/Izz {I[0][0]:.6g} / {I[1][1]:.6g} / {I[2][2]:.6g} "
              f"kg·m²{olcek}")
    if a.brep:
        b = r["brep_kontrol"]
        print(f"B-rep kontrolü (K71): {b['brep_kati']} katı, {b['eslesen']} eşleşti; toplam hacim B-rep "
              f"{b['brep_hacim_m3'] * 1e6:.2f} cm³, ağ {b['ag_hacim_m3'] * 1e6:.2f} cm³ "
              f"(fark %{100 * (b['toplam_goreli_fark'] or 0):+.3f})")
        if b["en_buyuk_parca_farki"]:
            e = b["en_buyuk_parca_farki"]
            print(f"  en büyük parça farkı: {e['ad']} %{100 * e['goreli']:+.3f}")


def _mesh(a):
    from .mesh import kaynak_mesh, mesh_isle

    sase = Katalog.yukle(a.veri).sase(a.sase_id)
    if sase.mesh is None:
        raise SemaHatasi(f"şase '{sase.id}' için mesh tanımlı değil (parametrik görsel kullanılıyor)")
    r = mesh_isle(kaynak_mesh(sase.mesh, a.veri), sase.mesh, sase, a.cikti, a.veri)
    print(json.dumps(r.sozluk(), ensure_ascii=False, indent=2))
    print("\nŞase kaydı için öneri (K26/K53; koken'e alanları \"hesap\" olarak ekleyin, K42):", file=sys.stderr)
    oneri = {"carpisma_kutusu_m": [round(x, 4) for x in r.carpisma_kutusu_m],
             "carpisma_merkezi_m": [round(x, 4) for x in r.carpisma_merkezi_m]}
    if r.atalet_3x3:
        oneri["atalet_3x3"] = [[float(f"{v:.6g}") for v in satir] for satir in r.atalet_3x3]
        oneri["atalet_cog_m"] = [round(x, 4) for x in r.cog_m]
        # K78: hacim ataleti tahmini yoğunluklardan; "hesap" etiketi belirsizliği kaybetmesin
        # K81: tek malzemede yoğunluk sadeleşir, dayanak yalnız beyan kütle
        from .mesh.hat import yogunluk_dayanagi
        yd = yogunluk_dayanagi(r.malzeme_kutle_kg or {})
        oneri["dayanak"] = {a: ["alan:bos_kutle_kg", *yd] for a in ("atalet_3x3", "atalet_cog_m")}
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
        s.add_argument("--dogruluk", choices=[m.value for m in DogrulukModu],
                       help="K79 doğruluk modu (varsayılan prototype: bugünkü davranış)")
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
    s = alt.add_parser("katalog", help="katalogdaki şaseleri listele")
    s.add_argument("--veri", type=Path, default=yollar.VERI)
    s.set_defaults(f=_katalog)
    s = alt.add_parser("olustur", help="şase adından uçtan uca model: parça seç, fizik, SDF, PX4 airframe")
    s.add_argument("sase_id")
    s.add_argument("--itki")
    s.add_argument("--batarya")
    s.add_argument("--esc", help="ESC ürün kaydı (veri/escler, K83); verilmezse uyumlu ilk kayıt seçilir")
    s.add_argument("--ad", help="model adı (varsayılan <sase>_<batarya>)")
    s.add_argument("--otopilot", choices=["px4", "ardupilot"], default="px4")
    s.add_argument("--dogruluk", choices=[m.value for m in DogrulukModu], help="K79 doğruluk modu (varsayılan prototype)")
    s.add_argument("--veri", type=Path, default=yollar.VERI)
    s.add_argument("--cikti", type=Path, default=yollar.CIKTILAR)
    s.add_argument("--sablonlar", type=Path, default=yollar.SABLONLAR)
    s.add_argument("--build-dizini", type=Path, default=yollar.CIKTILAR / "buildler")
    s.add_argument("--zip", action="store_true")
    s.set_defaults(f=_olustur)
    s = alt.add_parser("durum", help="bütün modellerin (veya bir hedefin) adım durumu; orkestratör bunu kullanır")
    s.add_argument("hedef", nargs="?", help="ürün adı veya şase id (ör. 'ZD680'); verilmezse bütün modeller")
    s.add_argument("--veri", type=Path, default=yollar.VERI)
    s.add_argument("--cikti", type=Path, default=yollar.CIKTILAR)
    s.add_argument("--px4", type=Path)
    s.add_argument("--json", action="store_true")
    s.set_defaults(f=_durum)
    s = alt.add_parser("kuyruk", help="keşif kuyruğu: bulunan ürünleri ekle, işaretle, listele")
    s.add_argument("islem", choices=["ekle", "isaretle", "listele"])
    s.add_argument("hedefler", nargs="*")
    s.add_argument("--kaynak", help="ürünün bulunduğu sayfa (URL)")
    s.add_argument("--durum", default="atlandi", help="isaretle için: atlandi, yeni ...")
    s.add_argument("--not", dest="not_", help="neden atlandı vb.")
    s.add_argument("--veri", type=Path, default=yollar.VERI)
    s.set_defaults(f=_kuyruk)
    s = alt.add_parser("kesfet", help="şase keşfi: ürün sayfası ölçüleri + açık lisanslı 3D model + şase taslağı; "
                                      "hedefsiz/hepsi: bütün adaylar (kuyrukla devam eder)")
    s.add_argument("hedef", nargs="?", help="ürün adı (ör. 'ZD680'); verilmezse bütün şaseler")
    s.add_argument("--url", action="append", help="ek ürün sayfası (tekrarlanabilir)")
    s.add_argument("--metin", action="append", help="DOSYA[=KAYNAK_URL]: ajanın okuduğu sayfa metni (ağ yoksa)")
    s.add_argument("--model-kaynaklari", help="virgüllü: referans,github,sketchfab,thingiverse,elle")
    s.add_argument("--cevrimdisi", action="store_true", help="yalnız önbellek")
    s.add_argument("--onbellek", type=Path)
    s.add_argument("--en-fazla", type=int, default=20, help="toplu modda bir turda işlenecek ürün")
    s.add_argument("--aday-bulma", action="store_true", help="toplu modda yeni aday arama, yalnız kuyruğu işle")
    s.add_argument("--yazma", action="store_true", help="hiçbir dosya yazma (kuru çalıştırma)")
    s.add_argument("--uzerine-yaz", action="store_true", help="mevcut veri/saseler kaydını taslakla değiştir")
    s.add_argument("--json", action="store_true")
    s.add_argument("--veri", type=Path, default=yollar.VERI)
    s.set_defaults(f=_kesfet)
    s = alt.add_parser("kesif-tablo", help="keşif raporlarından docs/katalog/sase-katalogu.md tablosunu üret")
    s.add_argument("--veri", type=Path, default=yollar.VERI)
    s.add_argument("--hedef-dosya", type=Path, default=yollar.DEPO_KOKU / "docs" / "katalog" / "sase-katalogu.md")
    s.set_defaults(f=_kesif_tablo)
    s = alt.add_parser("rapor", help="toplu çalışma raporunu (docs/toplu-rapor.md) yeniden yaz")
    s.add_argument("--cikis", type=Path, default=yollar.DEPO_KOKU / "docs" / "toplu-rapor.md")
    s.add_argument("--veri", type=Path, default=yollar.VERI)
    s.add_argument("--cikti", type=Path, default=yollar.CIKTILAR)
    s.set_defaults(f=_rapor)
    s = alt.add_parser("katsayi", help="üretici itki tablosundan (veri/ham/*.json) kf/km/ω_max kaydı üret")
    s.add_argument("ham", type=Path, nargs="+")
    s.add_argument("--veri", type=Path, default=yollar.VERI)
    s.set_defaults(f=_katsayi)
    s = alt.add_parser("itki-rapor", help="CAD-to-SIM static_run itki raporu: CSV+--profil ya da ham tablo (K69)")
    s.add_argument("girdi", type=Path, nargs="?", help="static-si-v1 CSV ya da veri/ham/<id>.json")
    s.add_argument("--profil", type=Path, help="CSV için CAD-to-SIM profil JSON")
    s.add_argument("--hepsi", action="store_true", help="veri/ham altındaki bütün tabloların raporu (--cikti dizin)")
    s.add_argument("--veri", type=Path, default=yollar.VERI)
    s.add_argument("--cikti", type=Path, help="rapor dosyası (--hepsi ile dizin)")
    s.set_defaults(f=_itki_rapor)
    s = alt.add_parser("paket-dogrula", help="üretilmiş paketin dosyalarını dronev_manifest.json ile karşılaştır (K39)")
    s.add_argument("paket", type=Path)
    s.set_defaults(f=_paket_dogrula)
    s = alt.add_parser("katalog-goc", help="sema_surumu 1.0 katalog kayıtlarını alan bazlı kökenli 1.1'e çevir (K42)")
    s.add_argument("--veri", type=Path, default=yollar.VERI)
    s.set_defaults(f=_katalog_goc)
    s = alt.add_parser("motor-katalogu", help="itki çiftlerinden veri/motorlar kayıtlarını üret (K43)")
    s.add_argument("--veri", type=Path, default=yollar.VERI)
    s.set_defaults(f=_motor_katalogu)
    s = alt.add_parser("koken-ozeti", help="kataloğun alan kökeni dağılımını yaz (K42)")
    s.add_argument("--veri", type=Path, default=yollar.VERI)
    s.add_argument("--cikis", type=Path, default=yollar.DEPO_KOKU / "docs" / "katalog" / "koken-ozeti.md")
    s.set_defaults(f=_koken_ozeti)

    s = alt.add_parser("oneri-ozeti", help="gövdelerin önerilen/kit bileşenlerini bugünkü seçimle karşılaştır (K80)")
    s.add_argument("--veri", type=Path, default=yollar.VERI)
    s.add_argument("--cikis", type=Path, default=yollar.DEPO_KOKU / "docs" / "katalog" / "oneri-bilesen.md")
    s.set_defaults(f=_oneri_ozeti)
    s = alt.add_parser("katsayi-denetim", help="bütün ham itki tablolarının uydurma artık denetimi (K37)")
    s.add_argument("--veri", type=Path, default=yollar.VERI)
    s.add_argument("--cikis", type=Path, default=yollar.DEPO_KOKU / "docs" / "itki-fit-denetimi.md")
    s.set_defaults(f=_katsayi_denetim)
    s = alt.add_parser("mesh", help="şasenin 3D modelini işle, rapor ve atalet önerisi ver")
    s.add_argument("sase_id")
    s.add_argument("--veri", type=Path, default=yollar.VERI)
    s.add_argument("--cikti", type=Path, default=yollar.CIKTILAR / "mesh")
    s.set_defaults(f=_mesh)
    s = alt.add_parser("kutle-ozellikleri",
                       help="montaj dosyasından (STEP/DAE/GLB/STL/.scad) parça başına hacim, malzeme, kütle, CoG ve atalet (K60)")
    s.add_argument("dosya", type=Path)
    s.add_argument("--kutle", type=float, help="toplamı bu kütleye (kg) ölçekle, ör. beyan boş şase kütlesi")
    s.add_argument("--yukari", default="+z", help="kaynağın yukarı ekseni (+z, +y, ...) veya 'otomatik' (en kısa eksen); eksi işaretli değerde = kullanın: --yukari=-z")
    s.add_argument("--ileri", default="+x", help="kaynağın ileri ekseni; eksi işaretli değerde --ileri=-x")
    s.add_argument("--json", action="store_true")
    s.add_argument("--brep", action="store_true", help="STEP: B-rep (OCP BRepGProp) kesin hacimle karşılaştır (K71)")
    s.set_defaults(f=_kutle_ozellikleri)
    s = alt.add_parser("cad-taslak", help="üretici CAD montajından (STEP/GLB/DAE) şase kaydı taslağı (K64)")
    s.add_argument("dosya", type=Path)
    s.add_argument("--id", required=True)
    s.add_argument("--ad", required=True)
    s.add_argument("--lisans", required=True, help="CAD dosyasının lisansı (belirsizse 'belirsiz: yalnız ölçü')")
    s.add_argument("--kaynak", required=True, help="CAD dosyasının indirildiği sayfa")
    s.add_argument("--kutle", type=float, help="üreticinin beyan ettiği boş şase kütlesi (kg)")
    s.add_argument("--mtow", type=float, help="üreticinin beyan ettiği azami kalkış kütlesi (kg)")
    s.add_argument("--vida", help="motor vida aralıkları mm, virgülle (ör. 16,19)")
    s.add_argument("--pervane", type=float, help="üreticinin beyan ettiği en büyük pervane çapı (inç)")
    s.add_argument("--yukari", default="+z", help="kaynağın yukarı ekseni; eksi işaretli değerde --yukari=-z")
    s.add_argument("--ileri", default="+x", help="kaynağın ileri ekseni; eksi işaretli değerde --ileri=-x")
    s.add_argument("--yol-kaydi", help="kayda yazılacak mesh yolu (varsayılan dosyanın yolu; veri köküne göre de olabilir)")
    s.add_argument("--veri", type=Path, default=yollar.VERI)
    s.add_argument("--yaz", action="store_true", help="taslağı veri/saseler/<id>.json olarak yaz (yoksa yalnız yazdır)")
    s.set_defaults(f=_cad_taslak)
    s = alt.add_parser("cad-capraz", help="gerçek mesh'li katalog şaselerinde CAD taslağı ↔ kayıt çapraz denetimi (K76)")
    s.add_argument("id", nargs="*")
    s.add_argument("--tolerans", type=float, default=0.03, help="motor yarıçapı göreli farkı sınırı")
    s.add_argument("--json", action="store_true")
    s.add_argument("--veri", type=Path, default=yollar.VERI)
    s.set_defaults(f=_cad_capraz)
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
