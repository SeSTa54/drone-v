"""Hedef odaklı durum makinesi: bir ürün adı/şase id'si için hangi adımların bittiğini ve sıradakini söyler.

`/dronev <hedef>` komutu (Claude Code) bu çıktıya bakarak sıradaki ajanı çağırır; Python tarafı LLM içermez,
yalnızca depodaki veriye bakarak deterministik karar verir. İnsan gereken adımlar `insan` durumuyla işaretlenir.
"""

import json
import re
import unicodedata
from dataclasses import asdict, dataclass, field
from pathlib import Path

from . import yollar
from .fizik import fizik_hesapla
from .hatalar import DronevHatasi
from .kurulum import AIRFRAME_DIZINI, MODEL_DIZINI
from .sema import SEMA_SURUMU, DroneBuild, Katalog

TAMAM, EKSIK, INSAN, BEKLIYOR = "tamam", "eksik", "insan", "bekliyor"


@dataclass
class Adim:
    ad: str
    durum: str
    aciklama: str
    yapan: str            # ajan adı veya "insan"
    komut: str = ""       # önerilen komut (varsa)


@dataclass
class Durum:
    hedef: str
    sase_id: str | None
    adimlar: list[Adim] = field(default_factory=list)

    @property
    def sonraki(self) -> Adim | None:
        """Önce ajanın kendi yapabileceği eksik adım; yoksa insana sorulacak ilk adım."""
        return (next((a for a in self.adimlar if a.durum == EKSIK), None)
                or next((a for a in self.adimlar if a.durum == INSAN), None))

    @property
    def sorular(self) -> list[Adim]:
        return [a for a in self.adimlar if a.durum == INSAN]

    def sozluk(self) -> dict:
        d = asdict(self)
        d["sonraki"] = asdict(self.sonraki) if self.sonraki else None
        d["sorular"] = [asdict(a) for a in self.sorular]
        d["bitti"] = self.sonraki is None
        return d


def kimlik(metin: str) -> str:
    """'Readytosky ZD680' -> 'readytosky_zd680' (şase id biçimi)."""
    t = unicodedata.normalize("NFKD", metin).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "_", t).strip("_")


def sase_bul(katalog: Katalog, hedef: str):
    k = kimlik(hedef)
    saseler = katalog._sase
    if k in saseler:
        return saseler[k]
    parcalar = [p for p in k.split("_") if p]
    adaylar = [s for s in saseler.values()
               if all(p in s.id or p in kimlik(s.ad) for p in parcalar)]
    return adaylar[0] if len(adaylar) == 1 else None


MTOW_ITKI_ORANI_MAX = 0.70  # K28 üst sınırı, üretici MTOW'unda (K58)


def mtow_itki_orani(itki_orani: float, toplam_kutle_kg: float, sase) -> float | None:
    """Üreticinin beyan ettiği MTOW'da hover itki oranı (toplam itki kütleden bağımsız). MTOW yoksa veya kökeni
    tahminse None: tahmini MTOW seçimi yönlendirmez."""
    from .sema.ortak import Koken

    if sase is None or sase.mtow_kg is None or sase.koken_of("mtow_kg") is Koken.TAHMIN:
        return None
    return itki_orani * sase.mtow_kg / toplam_kutle_kg


BATARYA_TAHMIN_CEZASI = 0.05  # K81: kütlesi tahmin olan genel batarya, beyanlı ürün kaydına göre geri düşer


def esc_sirasi(katalog, sase, itki) -> list[str]:
    """K83: itki çiftine uyan ESC ürün kayıtları, denenme sırasıyla. Gövde üreticisinin önerdiği ESC
    (veri/oneri_bilesen `esc.katalog_esc_id`) önce; sonra sürekli akımı en az aşan (tasarım pratiği: çiftin
    akımını karşılayan en küçük sınıf), eşitlikte hafif olan. ESC şase boş kütlesine dahilse boş liste."""
    if sase.esc_bos_kutlede:
        return []
    uyanlar = sorted(katalog.uyumlu_escler(itki), key=lambda e: (e.surekli_akim_a, e.kutle_kg, e.id))
    oneri = katalog.onerilen_esc(sase.id)
    return sorted((e.id for e in uyanlar), key=lambda i: i != oneri)


def esc_ekle(katalog, build, mod=None):
    """K83: seçilmiş build'e ESC ürün kaydı ekler. Parça seçimi (çift, batarya) ESC'den önce ve çiftin ESC
    tahminiyle yapılır, ESC seçimi bileşimi değiştirmez. Fizik kapısından geçen ilk ESC alınır; hiçbiri uymazsa
    ya da geçmezse build olduğu gibi kalır (ESC kütlesi çiftin tahmini). Dönüş (build, cb, fs) ya da None."""
    from .fizik.hesapla import fizik_hesapla

    if build.esc_id is not None:
        return None
    k_ = katalog
    sase, itki = k_.sase(build.sase_id), k_.itki_cifti(build.itki_cifti_id)
    for esc_id in esc_sirasi(k_, sase, itki):
        b = build.model_copy(update={"esc_id": esc_id})
        try:
            cb = k_.coz(b)
            fs = fizik_hesapla(cb, kati=False, mod=mod)
        except DronevHatasi:
            continue
        if fs.gecti:
            return b, cb, fs
    return None


def secim_puani(itki_orani: float, itki, sase=None, toplam_kutle_kg: float | None = None, batarya=None) -> float:
    """Küçük daha iyi. Hedef itki oranı 0.45. Ceza alan bazlı kökenden (K34, K44): kf tahminse 0.1 (datasheet'e
    dayanmayan kayıt), km ve ω_max'ın her biri tahminse 0.02 (tork ölçümü yok / tam gaz satırı yok).
    K58: şasenin beyan MTOW'unda itki oranı 0.70'i aşıyorsa aşım kadar ceza (gövde sınıfının taşıyamayacağı
    kadar zayıf itki seçilmesin; S1000 4.2 kg/MN2806 seçimi MTOW 11 kg'da 1.21 oranındaydı)."""
    from .sema.ortak import Koken

    ceza = 0.1 if itki.koken_of("kf") is Koken.TAHMIN else 0.0
    ceza += sum(0.02 for a in ("km", "omega_max_rad_s") if itki.koken_of(a) is Koken.TAHMIN)
    if toplam_kutle_kg and (mr := mtow_itki_orani(itki_orani, toplam_kutle_kg, sase)) is not None:
        ceza += max(0.0, mr - MTOW_ITKI_ORANI_MAX)
    if batarya is not None and batarya.koken_of("kutle_kg") is Koken.TAHMIN:
        ceza += BATARYA_TAHMIN_CEZASI
    return abs(itki_orani - 0.45) + ceza


def en_iyi_build(katalog: Katalog, sase, otopilot: str = "px4"):
    """Fizik kapısından geçen, itki oranı 0.45'e en yakın bileşim (dronev olustur ile aynı ölçüt)."""
    adaylar = []
    for it in katalog.uyumlu_itki_ciftleri(sase):
        for bat in (b for b in katalog._batarya.values() if b.hucre == it.hucre):
            b = DroneBuild(sema_surumu=SEMA_SURUMU, model_adi=f"{sase.id}_{bat.id}"[:60], sase_id=sase.id,
                           itki_cifti_id=it.id, batarya_id=bat.id, otopilot=otopilot)
            try:
                fs = fizik_hesapla(katalog.coz(b), kati=False)
            except DronevHatasi:
                continue
            if fs.gecti:
                adaylar.append((secim_puani(fs.itki_orani, it, sase, fs.toplam_kutle_kg, bat), b, fs))
    if not adaylar:
        return None
    puan, b, fs = min(adaylar, key=lambda x: x[0])
    if (e := esc_ekle(katalog, b)) is not None:   # K83
        b, _, fs = e
    return puan, b, fs


def durum_hesapla(hedef: str, *, veri: Path = yollar.VERI, cikti: Path = yollar.CIKTILAR,
                  px4: Path | None = None, katalog: Katalog | None = None) -> Durum:
    katalog = katalog or Katalog.yukle(veri)
    sase = sase_bul(katalog, hedef)
    d = Durum(hedef=hedef, sase_id=sase.id if sase else None)
    A = d.adimlar.append

    # 1. Keşif: ürün sayfalarından ölçü/kütle, açık lisanslı 3D model araması
    if sase is None:
        A(Adim("kesif", EKSIK, f"'{hedef}' katalogda yok: ürün sayfalarından ölçüleri bul, şase taslağı çıkar",
               "katalog", f'dronev kesfet "{hedef}"'))
        return d
    kesif_raporu = veri / "katalog" / f"{sase.id}.json"  # dronev kesfet raporu şase id'siyle yazılır (K30)
    A(Adim("kesif", TAMAM, f"veri/saseler/{sase.id}.json" + (" (keşif raporu var)" if kesif_raporu.exists() else ""),
           "katalog"))

    # 2. Ölçülmesi gereken değerler: kütle tahmini ise insan (bloklamaz, ama sorulur)
    if "bos_kutle_kg" in sase.tahmini_alanlar:
        A(Adim("sase_kutlesi", INSAN, f"şase kütlesi tahmini ({sase.bos_kutle_kg} kg): tartım değeri iste, "
               "gelene kadar tahminle devam et", "insan"))
    else:
        A(Adim("sase_kutlesi", TAMAM, f"{sase.bos_kutle_kg} kg (ölçülmüş/kaynaklı)", "sema"))

    # 3. İtki çifti: şaseye uyan motor-pervane verisi
    uyumlu = katalog.uyumlu_itki_ciftleri(sase)
    if not uyumlu:
        A(Adim("itki", EKSIK, f"{sase.max_pervane_inc}\" pervane ve {sase.motor_vida_araligi_mm} mm vida aralığına "
               "uyan itki çifti yok: üreticinin itki tablosundan kf/km/ω_max çıkar", "katsayi"))
        return d
    A(Adim("itki", TAMAM, ", ".join(i.id for i in uyumlu), "katsayi"))

    # 4. 3D model: mesh varsa lisans/rapor, yoksa parametrik (bloklamaz)
    if sase.mesh is None:
        A(Adim("mesh", TAMAM, "lisanslı 3D model yok: görsel şase ölçülerinden parametrik üretilir", "mesh"))
    elif not sase.mesh.lisans or "?" in sase.mesh.lisans or "belirsiz" in sase.mesh.lisans.lower():
        A(Adim("mesh", INSAN, f"3D model lisansı belirsiz ({sase.mesh.lisans}): kullanım onayı gerekli", "insan"))
    else:
        A(Adim("mesh", TAMAM, f"{sase.mesh.kaynak} ({sase.mesh.lisans})", "mesh", f"dronev mesh {sase.id}"))

    # 5. Fizik: geçen bileşim var mı
    secim = en_iyi_build(katalog, sase)
    if secim is None:
        A(Adim("fizik", EKSIK, "hiçbir motor/pervane/batarya bileşimi fizik kapısından geçmiyor: başka itki çifti "
               "veya batarya ekle", "fizik"))
        return d
    _, build, fs = secim
    A(Adim("fizik", TAMAM, f"{build.itki_cifti_id} + {build.batarya_id}: {fs.toplam_kutle_kg:.2f} kg, "
           f"itki oranı {fs.itki_orani:.2f}", "fizik"))

    # 6. Paket: üretilmiş ve veriden yeni mi
    paket = cikti / build.model_adi / "model.sdf"
    veri_zamani = max((p.stat().st_mtime for k in ("saseler", "itki", "bataryalar")
                       for p in (veri / k).glob("*.json")), default=0.0)
    if not paket.exists() or paket.stat().st_mtime < veri_zamani:
        A(Adim("paket", EKSIK, "Gazebo paketi yok veya veri daha yeni", "sdf-uretici",
               f"dronev olustur {sase.id} --ad {build.model_adi}"))
        return d
    A(Adim("paket", TAMAM, str(paket.parent), "sdf-uretici"))

    # 7. Kurulum: yalnız PX4 ağacı olan makinede (sercan'ın VM'i)
    if px4 is None or not (px4 / MODEL_DIZINI).is_dir():
        A(Adim("kur", BEKLIYOR, "PX4-Autopilot bu makinede yok: VM'de çalıştırılacak", "insan",
               f"dronev kur --paket {paket.parent} --px4 ~/src/PX4-Autopilot"))
    elif not (px4 / MODEL_DIZINI / build.model_adi).exists() or not list(
            (px4 / AIRFRAME_DIZINI).glob(f"*_gz_{build.model_adi}")):
        A(Adim("kur", EKSIK, "paket PX4 ağacına kurulmamış", "test-ucus",
               f"dronev kur --paket {paket.parent} --px4 {px4}"))
        return d
    else:
        A(Adim("kur", TAMAM, str(px4 / MODEL_DIZINI / build.model_adi), "test-ucus"))

    # 8. Uçuş testi: her zaman insan onayıyla başlar
    rapor = cikti / "test-raporu" / f"{build.model_adi}.md"
    if rapor.exists() and "GEÇTİ" in rapor.read_text(encoding="utf-8"):
        A(Adim("ucus_testi", TAMAM, str(rapor), "test-ucus"))
    else:
        A(Adim("ucus_testi", INSAN, "SITL kalkış-hover testi için onay ve VM erişimi gerekli", "insan"))
    return d


def durum_metni(d: Durum) -> str:
    isaret = {TAMAM: "✓", EKSIK: "○", INSAN: "?", BEKLIYOR: "…"}
    satirlar = [f"Hedef: {d.hedef}  (şase: {d.sase_id or 'katalogda yok'})"]
    satirlar += [f"  {isaret[a.durum]} {a.ad:13s} [{a.yapan}] {a.aciklama}" for a in d.adimlar]
    s = d.sonraki
    satirlar.append(f"Sıradaki: {s.ad} → {s.yapan}" + (f"  ({s.komut})" if s.komut else "") if s else "Bitti.")
    return "\n".join(satirlar)


def json_metni(d: Durum) -> str:
    return json.dumps(d.sozluk(), ensure_ascii=False, indent=2)


# ---------------------------------------------------------------- toplu mod (varsayılan: bütün modeller)
# Kuyruk: web keşfiyle bulunan ama henüz katalogda olmayan ürünler. Depoda tutulur ki kaldığı yerden devam edilsin.
KUYRUK_DOSYASI = "kuyruk.json"
ATLANDI = "atlandi"


def kuyruk_yukle(veri: Path = yollar.VERI) -> list[dict]:
    yol = veri / KUYRUK_DOSYASI
    return json.loads(yol.read_text(encoding="utf-8"))["urunler"] if yol.exists() else []


def kuyruk_yaz(urunler: list[dict], veri: Path = yollar.VERI) -> None:
    urunler = sorted(urunler, key=lambda u: kimlik(u["hedef"]))
    (veri / KUYRUK_DOSYASI).write_text(
        json.dumps({"aciklama": "dronev keşif kuyruğu: bulunan ürünler; orkestratör sırayla işler",
                    "urunler": urunler}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def kuyruga_ekle(hedef: str, kaynak: str, veri: Path = yollar.VERI) -> bool:
    """Ürünü kuyruğa ekler; aynı kimlik zaten varsa False döner (tekrar keşfi önler)."""
    urunler = kuyruk_yukle(veri)
    if any(kimlik(u["hedef"]) == kimlik(hedef) for u in urunler):
        return False
    urunler.append({"hedef": hedef, "kaynak": kaynak, "durum": "yeni", "not": ""})
    kuyruk_yaz(urunler, veri)
    return True


def kuyruk_isaretle(hedef: str, durum: str, not_: str = "", veri: Path = yollar.VERI) -> None:
    urunler = kuyruk_yukle(veri)
    for u in urunler:
        if kimlik(u["hedef"]) == kimlik(hedef):
            u["durum"], u["not"] = durum, not_
            break
    else:
        raise KeyError(hedef)
    kuyruk_yaz(urunler, veri)


@dataclass
class TopluDurum:
    durumlar: list[Durum]
    atlananlar: list[dict]

    def sozluk(self) -> dict:
        islenecek = [d for d in self.durumlar if d.sonraki and d.sonraki.durum == EKSIK]
        return {
            "toplam": len(self.durumlar) + len(self.atlananlar),
            "hazir": [d.sase_id for d in self.durumlar if d.sonraki is None
                      or (d.sonraki.durum == INSAN and d.sonraki.ad == "ucus_testi")],
            # sıradaki iş: insan beklemeyen ilk model (toplu modda insan soruları bloklamaz)
            "sonraki": ({"hedef": islenecek[0].hedef, **asdict(islenecek[0].sonraki)} if islenecek else None),
            "islenecek": [{"hedef": d.hedef, "adim": d.sonraki.ad} for d in islenecek],
            "insan_incelemesi": [{"hedef": d.hedef, "adim": a.ad, "aciklama": a.aciklama}
                                 for d in self.durumlar for a in d.sorular],
            "atlananlar": self.atlananlar,
        }


def toplu_durum(*, veri: Path = yollar.VERI, cikti: Path = yollar.CIKTILAR, px4: Path | None = None) -> TopluDurum:
    """Katalogdaki her şase + kuyruktaki her yeni ürün için durum. Hatalı model atlanır, iş durmaz."""
    katalog = Katalog.yukle(veri)
    hedefler = list(katalog._sase)
    atlananlar = []
    for u in kuyruk_yukle(veri):
        if sase_bul(katalog, u["hedef"]) is not None:
            continue  # sonradan (ör. ajanın okuduğu sayfayla) kataloğa girdi: şase olarak zaten sayılıyor
        if u["durum"] == ATLANDI:
            atlananlar.append(u)
        else:
            hedefler.append(u["hedef"])
    durumlar = []
    for h in hedefler:
        try:
            durumlar.append(durum_hesapla(h, veri=veri, cikti=cikti, px4=px4, katalog=katalog))
        except DronevHatasi as e:
            atlananlar.append({"hedef": h, "durum": ATLANDI, "not": str(e)})
    return TopluDurum(durumlar, atlananlar)


def toplu_metin(t: TopluDurum) -> str:
    s = t.sozluk()
    satirlar = [(f"Toplam {s['toplam']} model | hazır {len(s['hazir'])} | işlenecek {len(s['islenecek'])} | "
                 f"insan incelemesi {len(s['insan_incelemesi'])} | atlanan {len(s['atlananlar'])}")]
    satirlar += [f"  ○ {i['hedef']}: {i['adim']}" for i in s["islenecek"]]
    satirlar += [f"  ? {i['hedef']}: {i['adim']} – {i['aciklama']}" for i in s["insan_incelemesi"]]
    satirlar += [f"  ✗ {i['hedef']}: {i['not']}" for i in s["atlananlar"]]
    n = s["sonraki"]
    satirlar.append(f"Sıradaki: {n['hedef']} → {n['ad']} [{n['yapan']}]" + (f"  ({n['komut']})" if n["komut"] else "")
                    if n else "İnsan beklemeyen iş kalmadı: yeni ürün keşfi yapılabilir.")
    return "\n".join(satirlar)


# ---------------------------------------------------------------- toplu rapor (docs/toplu-rapor.md)
# Orkestratörün her tur sonunda yeniden yazdığı insan-okur özet. Elle düzenlenmez; `dronev rapor` üretir.
ELLE_NOTLAR = "toplu-rapor-notlari.json"  # veri/katalog altında: ajanların bulduğu, kodun bilemeyeceği uyarılar


def rapor_metni(*, veri: Path = yollar.VERI, cikti: Path = yollar.CIKTILAR, tarih: str = "") -> str:
    t = toplu_durum(veri=veri, cikti=cikti)
    katalog = Katalog.yukle(veri)
    notlar_yolu = veri / "katalog" / ELLE_NOTLAR
    notlar = json.loads(notlar_yolu.read_text(encoding="utf-8")) if notlar_yolu.exists() else {}
    satir = ["# Toplu çalışma raporu", "",
             f"`dronev rapor` tarafından üretildi{(' (' + tarih + ')') if tarih else ''}. Elle düzenlemeyin.", "",
             "| Şase | Düzen | Boş kütle | Seçilen itki + batarya | Toplam | İtki oranı | Paket | Sıradaki |",
             "|---|---|---|---|---|---|---|---|"]
    for d in sorted(t.durumlar, key=lambda d: d.sase_id or d.hedef):
        s = katalog._sase.get(d.sase_id) if d.sase_id else None
        adim = {a.ad: a for a in d.adimlar}
        fz = adim.get("fizik")
        secim = en_iyi_build(katalog, s) if s and fz and fz.durum == TAMAM else None
        sonraki = d.sonraki.ad if d.sonraki else "bitti"
        satir.append("| " + " | ".join([
            f"{s.ad} (`{s.id}`)" if s else d.hedef,
            s.frame_duzeni.value if s else "–",
            (f"{s.bos_kutle_kg} kg" + (" (tahmini)" if "bos_kutle_kg" in s.tahmini_alanlar else "")) if s else "–",
            f"{secim[1].itki_cifti_id} + {secim[1].batarya_id}" if secim else "–",
            f"{secim[2].toplam_kutle_kg:.2f} kg" if secim else "–",
            f"{secim[2].itki_orani:.2f}" if secim else "–",
            "var" if adim.get("paket") and adim["paket"].durum == TAMAM else "yok",
            sonraki]) + " |")
    satir += ["", "## İnsan incelemesi bekleyenler", ""]
    for d in sorted(t.durumlar, key=lambda d: d.sase_id or d.hedef):
        maddeler = [f"{a.ad}: {a.aciklama}" for a in d.adimlar if a.durum in (INSAN, EKSIK) and a.ad != "ucus_testi"]
        rapor = veri / "katalog" / f"{d.sase_id}.json"
        if d.sase_id and rapor.exists():
            for k in json.loads(rapor.read_text(encoding="utf-8")).get("karar_noktalari", []):
                if k["kod"] in ("catisma", "lisans_belirsiz", "fizik_gecmedi"):
                    maddeler.append(f"{k['kod']} ({k.get('alan') or '-'}): {k['mesaj']}")
        maddeler += notlar.get(d.sase_id or "", [])
        if maddeler:
            satir.append(f"- **{d.sase_id or d.hedef}**")
            satir += [f"  - {m}" for m in maddeler]
    for a in t.atlananlar:
        satir.append(f"- **{a['hedef']}** (atlandı): {a.get('not', '')}")
    hazir = [d.sase_id for d in t.durumlar if d.sonraki and d.sonraki.ad == "ucus_testi"]
    satir += ["", "## Uçuş testi bekleyenler (VM)", "",
              ("Her biri için VM'de: `dronev kur --paket ciktilar/<model> --px4 ~/src/PX4-Autopilot`, sonra komutun "
               "yazdırdığı PX4 satırı. Test raporu `ciktilar/test-raporu/<model>.md` içinde GEÇTİ yazınca adım kapanır."),
              "",
              ", ".join(f"`{h}`" for h in hazir) if hazir else "yok", ""]
    return "\n".join(satir)
