"""Keşif hattı: ürün adı → sayfalar → ölçüler → 3D model + lisans → Sase taslağı → (otomatik) katalog.

Programatik giriş noktaları (orkestratör bunları çağırır):
- `kesfet(hedef, ...) -> KesifRaporu`  : tek ürün
- `toplu_kesfet(...) -> list[KesifRaporu]`: bütün adaylar; durum `veri/kuyruk.json` (kaldığı yerden devam)

İnsan kararı gereken noktalar `rapor.karar_noktalari` içinde yapısal döner; `engel` ciddiyetindekiler şaseyi
kataloğa yazdırmaz, `soru` olanlar tahminle devam eder (toplu modda bloklamaz).
"""

import json
import time
from pathlib import Path

from pydantic import BaseModel, ValidationError

from .. import yollar
from ..hatalar import DronevHatasi
from ..sema import Katalog
from .ag import ErisimHatasi, Getirici
from .arama import Aday, KaynakKaydi, adaylari_bul, kimlik_yap, sayfa_ara
from .metin import html_metne
from .modeller import KAYNAKLAR, ModelAday, en_iyi_model, model_ara
from .olcu import Birlesik, Bulgu, birlestir, olcu_cikar
from .taslak import dogrula, taslak_uret

ENGEL, SORU = "engel", "soru"
HAZIR, INSAN_INCELEMESI, ENGELLENDI = "hazir", "insan_incelemesi", "engellendi"


class KararNoktasi(BaseModel):
    kod: str            # dingil_yok | kutle_tahmini | lisans_belirsiz | motor_duzeni | catisma | sayfa_yok | ...
    ciddiyet: str       # engel | soru
    alan: str | None = None
    mesaj: str
    varsayilan: str     # insan cevap vermezse ne yapıldı / yapılacak


class KesifRaporu(BaseModel):
    sema_surumu: str = "1.0"
    hedef: str
    sase_id: str
    ad: str
    tarih: str
    durum: str                              # hazir | insan_incelemesi | engellendi
    entegrasyon_yolu: str                   # hazir_mesh | parametrik
    adimlar: list[str]
    sayfalar: list[dict]                    # {url, durum, bulgu_sayisi}
    olculer: dict[str, Birlesik]
    modeller: list[ModelAday]
    secilen_model: ModelAday | None = None
    sase_taslagi: dict | None = None
    sase_dosyasi: str | None = None
    fizik_denemesi: dict | None = None
    karar_noktalari: list[KararNoktasi]
    hatalar: list[str]


def _katalog_dizini(veri: Path) -> Path:
    return veri / "katalog"


def _getirici(kayit: KaynakKaydi, cevrimdisi: bool, onbellek: Path | None) -> Getirici:
    g = Getirici(izinli=kayit.izinli, cevrimdisi=cevrimdisi)
    if onbellek:
        g.onbellek = onbellek
    return g


def _fizik_dene(sase, veri: Path) -> dict:
    """Taslak şaseyi mevcut itki/batarya verisiyle dener: hangi bileşim geçiyor?"""
    try:
        k = Katalog.yukle(veri)
    except DronevHatasi as e:
        return {"durum": "katalog_okunamadi", "mesaj": str(e)}
    k2 = Katalog({**k._sase, sase.id: sase}, k._itki, k._batarya)
    from ..orkestra import en_iyi_build

    uyumlu = k2.uyumlu_itki_ciftleri(sase)
    if not uyumlu:
        return {"durum": "itki_yok", "mesaj": f"{sase.max_pervane_inc}\" ve {sase.motor_vida_araligi_mm} mm'ye uyan "
                "itki çifti yok: katsayi ajanı yeni motor-pervane kaydı eklemeli"}
    secim = en_iyi_build(k2, sase)
    if secim is None:
        return {"durum": "gecmedi", "mesaj": "uyumlu itki çiftleri var ama fizik kapısından geçen bileşim yok",
                "uyumlu_itki": [i.id for i in uyumlu]}
    _, b, fs = secim
    return {"durum": "gecti", "itki": b.itki_cifti_id, "batarya": b.batarya_id, "esc": b.esc_id,
            "toplam_kutle_kg": round(fs.toplam_kutle_kg, 3), "itki_orani": round(fs.itki_orani, 3)}


def kesfet(hedef: str, *, veri: Path = yollar.VERI, urls: list[str] = (), metinler: list[tuple[str, str]] = (),
           aday: Aday | None = None, cevrimdisi: bool = False, onbellek: Path | None = None,
           model_kaynaklari: set[str] = frozenset(KAYNAKLAR), yaz: bool = True, uzerine_yaz: bool = False,
           getirici: Getirici | None = None) -> KesifRaporu:
    """Tek ürün keşfi.

    metinler: [(kaynak_etiketi_veya_url, düz_metin)] – ağ yokken ajanın kendi okuduğu sayfa metni verilebilir.
    yaz: rapor veri/katalog/<kimlik>.json; şase geçerliyse ve dosya yoksa veri/saseler/<id>.json.
    """
    kayit = KaynakKaydi(_katalog_dizini(veri))
    g = getirici or _getirici(kayit, cevrimdisi, onbellek)
    hatalar: list[str] = []
    karar: list[KararNoktasi] = []
    tohum = kayit.tohum_bul(hedef)
    ad = tohum["ad"] if tohum else (aday.ad if aday else hedef)
    sase_id = tohum["id"] if tohum else (aday.id if aday else kimlik_yap(hedef))
    takma = (tohum or {}).get("takma_adlar", [])

    # 1. sayfalar
    hedef_urls = list(dict.fromkeys([*urls, *(aday.urls if aday else []), *sayfa_ara(hedef, kayit, g, hatalar)]))
    bulgular: list[Bulgu] = []
    sayfalar = []
    onceden = dict(aday.sayfa_metinleri) if aday else {}
    verilen = {e for e, _ in metinler}
    for url in hedef_urls:
        if url in verilen:
            continue
        try:
            if url in onceden:
                metin, baslik = onceden[url]
            else:
                metin, baslik = html_metne(g.getir(url))
            b = olcu_cikar(metin, url, baslik or ad)
            bulgular += b
            sayfalar.append({"url": url, "durum": "okundu", "bulgu_sayisi": len(b)})
        except ErisimHatasi as e:
            sayfalar.append({"url": url, "durum": "erisilemedi", "hata": str(e)})
    for etiket, metin in metinler:
        b = olcu_cikar(metin, etiket, ad)
        bulgular += b
        sayfalar.append({"url": etiket, "durum": "metin_verildi", "bulgu_sayisi": len(b)})
    if not any(s["durum"] != "erisilemedi" for s in sayfalar):
        karar.append(KararNoktasi(kod="sayfa_yok", ciddiyet=SORU, mesaj="hiçbir ürün sayfası okunamadı "
                                  f"({len(hedef_urls)} URL denendi)", varsayilan="ürün adından sınıf ölçüsü tahmini; "
                                  "ajan sayfayı kendi araçlarıyla okuyup --metin ile verebilir"))
    olculer = birlestir(bulgular, {u: kayit.oncelik(u) for u in {b.kaynak for b in bulgular}})
    for alan, o in olculer.items():
        if o.catisma and alan in ("dingil_mm", "bos_kutle_g", "max_pervane_inc", "motor_vida_mm", "motor_sayisi"):
            karar.append(KararNoktasi(kod="catisma", ciddiyet=SORU, alan=alan,
                                      mesaj=f"kaynaklar farklı değer veriyor: seçilen {o.deger}, diğerleri "
                                            f"{[c['deger'] for c in o.catisma]}",
                                      varsayilan=f"{o.deger} kullanıldı (kaynak önceliği + tekrar sayısı)"))

    # 2. 3D model
    modeller = model_ara(takma[0] if takma else ad, g, _katalog_dizini(veri), [sase_id, *takma], set(model_kaynaklari), hatalar)
    secilen = en_iyi_model(modeller)
    belirsizler = [m for m in modeller if m.lisans.karar.value == "belirsiz" and m.dosya_url and m.kaynak != "elle_bakilacak"]
    if secilen is None and belirsizler:
        karar.append(KararNoktasi(kod="lisans_belirsiz", ciddiyet=SORU, alan="mesh",
                                  mesaj=f"{len(belirsizler)} 3D model bulundu ama lisansı belirsiz (ör. "
                                        f"{belirsizler[0].sayfa_url})",
                                  varsayilan="kullanılmadı, parametrik görsel; sahibinden açık lisans gelirse "
                                             "bilinen_modeller.json'a eklenir"))

    # 3. taslak
    sase_d, tahmini, engeller = taslak_uret(sase_id, ad, olculer, sorted({b.kaynak for b in bulgular}), secilen)
    for e in engeller:
        karar.append(KararNoktasi(kod="motor_duzeni" if "motorlu" in e else "dingil_yok", ciddiyet=ENGEL, mesaj=e,
                                  varsayilan="kataloğa yazılmadı; rapor insan incelemesinde"))
    if "bos_kutle_kg" in tahmini:
        karar.append(KararNoktasi(kod="kutle_tahmini", ciddiyet=SORU, alan="bos_kutle_kg",
                                  mesaj=f"boş şase kütlesi bulunamadı, {sase_d['bos_kutle_kg']} kg tahmin edildi",
                                  varsayilan="tahminle devam; tartım değeri gelince kayıt güncellenir"))
    if secilen is not None:
        karar.append(KararNoktasi(kod="mesh_olcu_karsilastir", ciddiyet=SORU, alan="mesh",
                                  mesaj=f"{secilen.baslik} ({secilen.lisans.kimlik}) seçildi; mesh sınır kutusu "
                                        "ölçülen dingille karşılaştırılmalı", varsayilan="dronev mesh raporundaki "
                                  "uyarılara göre; fark >%5 ise parametrik görsele dön"))

    sase_obj, fizik = None, None
    if not engeller:
        try:
            sase_obj = dogrula(sase_d)
            fizik = _fizik_dene(sase_obj, veri)
            if fizik["durum"] != "gecti":
                karar.append(KararNoktasi(kod="fizik_" + fizik["durum"], ciddiyet=SORU, mesaj=fizik["mesaj"],
                                          varsayilan="şase kataloğa yazıldı; itki verisi orkestratörün sonraki adımı"))
        except ValidationError as e:
            karar.append(KararNoktasi(kod="sema_hatasi", ciddiyet=ENGEL, mesaj=str(e)[:400],
                                      varsayilan="kataloğa yazılmadı"))

    durum = ENGELLENDI if any(k.ciddiyet == ENGEL for k in karar) else (
        INSAN_INCELEMESI if any(k.kod in ("kutle_tahmini", "lisans_belirsiz", "catisma", "sayfa_yok") for k in karar)
        else HAZIR)
    yol = "hazir_mesh" if secilen else "parametrik"
    adimlar = ([f"mesh indir + sha256 ({secilen.dosya_url})", (f"dronev mesh {sase_id} (birim/eksen/orijin, sadeleştirme,"
                " çarpışma kutusu, atalet önerisi)"), "mesh sınır kutusu ↔ ölçülen dingil karşılaştırması"]
               if secilen else ["ölçülerden parametrik görsel gövde (dronev/mesh/parametrik.py)"])
    adimlar += ["fizik kapısı (kütle, atalet, itki oranı %25-70)", f"dronev olustur {sase_id}",
                "dronev kur (VM, PX4 ağacına yalnız ekleme)", "SITL kalkış-hover testi"]

    rapor = KesifRaporu(hedef=hedef, sase_id=sase_id, ad=ad, tarih=time.strftime("%Y-%m-%d"), durum=durum,
                        entegrasyon_yolu=yol, adimlar=adimlar, sayfalar=sayfalar, olculer=olculer, modeller=modeller,
                        secilen_model=secilen, sase_taslagi=sase_d, fizik_denemesi=fizik, karar_noktalari=karar,
                        hatalar=hatalar)
    if yaz:
        _yaz(rapor, sase_obj, veri, sase_id, uzerine_yaz)
    return rapor


def _yaz(rapor: KesifRaporu, sase_obj, veri: Path, rapor_adi: str, uzerine_yaz: bool) -> None:
    kd = _katalog_dizini(veri)
    if sase_obj is not None:
        hedef = veri / "saseler" / f"{sase_obj.id}.json"
        metin = json.dumps(sase_obj.model_dump(mode="json"), ensure_ascii=False, indent=2) + "\n"
        if hedef.exists() and not uzerine_yaz:
            # el kaydı veya önceki keşif korunur; taslak yan dosyada karşılaştırma için durur
            t = kd / "taslaklar" / f"{sase_obj.id}.json"
            t.parent.mkdir(parents=True, exist_ok=True)
            t.write_text(metin, encoding="utf-8")
            rapor.sase_dosyasi = f"{hedef.relative_to(veri.parent)} (mevcut, korundu; taslak: "\
                                 f"{t.relative_to(veri.parent)})"
        else:
            hedef.write_text(metin, encoding="utf-8")
            rapor.sase_dosyasi = str(hedef.relative_to(veri.parent))
    kd.mkdir(parents=True, exist_ok=True)
    (kd / f"{rapor_adi}.json").write_text(
        json.dumps(rapor.model_dump(mode="json", by_alias=True), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def toplu_kesfet(*, veri: Path = yollar.VERI, en_fazla: int = 20, aday_bul: bool = True, cevrimdisi: bool = False,
                 onbellek: Path | None = None, model_kaynaklari: set[str] = frozenset(KAYNAKLAR),
                 ilerleme=print) -> list[KesifRaporu]:
    """Bütün şaseler: adayları bul → kuyruğa ekle → 'yeni' olanlardan en_fazla tanesini işle → kuyruğu işaretle.

    Kuyruk (veri/kuyruk.json) durum dosyasıdır: kesinti olursa tekrar çağrıldığında kaldığı yerden devam eder.
    Hiçbir ürünün hatası turu durdurmaz.
    """
    from ..orkestra import ATLANDI, kimlik, kuyruga_ekle, kuyruk_isaretle, kuyruk_yukle

    kayit = KaynakKaydi(_katalog_dizini(veri))
    g = _getirici(kayit, cevrimdisi, onbellek)
    hatalar: list[str] = []
    adaylar = {}
    if aday_bul:
        for a in adaylari_bul(kayit, g, hatalar):
            adaylar[kimlik(a.ad)] = a
            if kuyruga_ekle(a.ad, a.urls[0] if a.urls else a.kaynak, veri):
                ilerleme(f"+ kuyruk: {a.ad}")
        for h in hatalar:
            ilerleme(f"  uyarı: {h}")
    raporlar = []
    for u in [u for u in kuyruk_yukle(veri) if u["durum"] == "yeni"][:en_fazla]:
        a = adaylar.get(kimlik(u["hedef"]))
        try:
            r = kesfet(u["hedef"], veri=veri, aday=a, urls=[u["kaynak"]] if u["kaynak"].startswith("http") else [],
                       getirici=g, model_kaynaklari=model_kaynaklari)
        except Exception as e:  # noqa: BLE001 – bir ürün turu durdurmaz
            kuyruk_isaretle(u["hedef"], ATLANDI, f"keşif hatası: {e}", veri)
            ilerleme(f"✗ {u['hedef']}: {e}")
            continue
        raporlar.append(r)
        if r.durum == ENGELLENDI:
            neden = "; ".join(k.mesaj for k in r.karar_noktalari if k.ciddiyet == ENGEL)
            kuyruk_isaretle(u["hedef"], ATLANDI, f"insan incelemesi bekliyor: {neden}", veri)
        else:
            kuyruk_isaretle(u["hedef"], "kesfedildi", f"{r.durum}; şase {r.sase_id}", veri)
        ilerleme(f"{'✓' if r.durum == HAZIR else '?' if r.durum == INSAN_INCELEMESI else '✗'} {u['hedef']} → "
                 f"{r.durum} ({r.entegrasyon_yolu})")
    return raporlar
