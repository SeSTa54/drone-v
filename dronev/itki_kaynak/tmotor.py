"""T-Motor ürün sayfası test tabloları ayrıştırıcısı (mimari doküman Problem 1, Aşama 1B).

Kaynaklar:
  - store.tmotor.com/product/<ad>.html (MN Navigator/Antigravity, Air Gear kombo setleri),
  - uav-en.tmotor.com/<yıl>/fpv-motor_<no>/<id>.html (FPV/long-range motorları).

Sayfa yapısı: HTML; önce özellik tabloları (iki sütun çifti: "Weight (Incl. Cable) | 171g", çok KV'li sayfalarda
"KV | 450" veya "Test Item | MN4014 KV330" satırı hangi KV'nin bloğu olduğunu söyler), ardından test tablosu.
Test tablosunun başlık satırında RPM ve Thrust bulunur; sütun sırası sayfadan sayfaya değişir ve başlıktan eşlenir
(Type/Item No., Prop/Propeller, Throttle, Voltage, Current, Thrust (g), Torque (N*m), RPM ...). Motor, voltaj ve
pervane hücreleri rowspan ile bir bloğu kapsar; blok = (motor, pervane) gaz süpürmesi. Sayfalarda aynı tablo masaüstü
ve mobil görünüm için iki kez bulunur; ham dosyaya her tablo bir kez yazılır, ayrıştırıcı ilk görüleni alır.

Ham dosya: `veri/ham/kaynak/tmotor/<ad>.html`; ilk satır `<!-- kaynak: URL -->`, ardından sayfa başlığı ve sayfanın
<table> blokları değiştirilmeden (bkz. `kaynak_dosyasi_olustur`, docs/arastirma/itki/tmotor.md).
"""

import html
import math
import re
import unicodedata
from pathlib import Path

from ..sabitler import G

ERISIM = "2026-12-12"
STANDART_HUCRELER = (2, 3, 4, 5, 6, 8, 10, 12, 14)
TAM_GAZ_TOLERANS = 1.02  # tork kontrolü: mekanik güç (τ·ω) elektrik gücünü (V·I) %2'den fazla aşamaz

# `veri/ham/<id>.json` olarak yazılan ikililer (seçim: şemadaki hücreler 3S/4S/6S, 7.5"–22", tork ölçümlü tercih,
# farklı gövde sınıfları). Test, dosyaların ayrıştırıcı çıktısıyla aynı olduğunu denetler.
SECILENLER = (
    "tmotor_air2213_1000kv_9_5x4_5_4s",
    "tmotor_mn2806_400kv_12x4_6s",
    "tmotor_mn2806_650kv_13x4_4_4s",
    "tmotor_mn4004_300kv_15x5_6s",
    "tmotor_mn4006_380kv_15x5_6s",
    "tmotor_mn4014_330kv_17x5_8_6s",
    "tmotor_mn4110_300kv_17x5_8_6s",
    "tmotor_mn5008_400kv_16x5_4_6s",
    "tmotor_mn605s_320kv_22x6_6_6s",
    "tmotor_fpv2807_1250kv_7_5x4_6x3_6s",
    "tmotor_fpv2810_900kv_9_5x5x3_6s",
    "tmotor_fpv3110_1580kv_7_5x4_6x3_6s",
    # K44 (2026-12-19): 3S/4S boşluğu, katalogda olmayan motorlardan, dilim uyarısı vermeyenler
    "tmotor_mn5006_450kv_17x5_8_4s",
)


# ---------------------------------------------------------------- birim dönüşümleri (yalnız bu ayrıştırıcı için)
def itki_g(deger: float, birim: str) -> float:
    """İtkiyi grama çevirir. birim: g, gf, kg, kgf, n, lbf, ozf (büyük/küçük harf duyarsız)."""
    b = birim.lower().replace(" ", "")
    carpan = {"g": 1.0, "gf": 1.0, "kg": 1000.0, "kgf": 1000.0, "n": 1000.0 / G, "lbf": 453.59237, "ozf": 28.349523125}
    if b not in carpan:
        raise ValueError(f"bilinmeyen itki birimi: {birim!r}")
    return deger * carpan[b]


def tork_nm(deger: float, birim: str) -> float:
    """Torku N·m'ye çevirir. birim: n*m / n.m / n·m / nm, kgf.cm / kg.cm, g.cm / gf.cm."""
    b = birim.lower().replace(" ", "").replace("·", "").replace("*", "").replace(".", "")
    carpan = {"nm": 1.0, "kgfcm": G / 100, "kgcm": G / 100, "gcm": G / 1e5, "gfcm": G / 1e5}
    if b not in carpan:
        raise ValueError(f"bilinmeyen tork birimi: {birim!r}")
    return deger * carpan[b]


# ---------------------------------------------------------------- HTML -> tablolar -> ızgara
def _metin(hucre_html: str) -> str:
    t = re.sub(r"<(br|/p|/div)\b[^>]*>", " ", hucre_html, flags=re.IGNORECASE)
    t = html.unescape(re.sub(r"<[^>]+>", "", t))
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", t)).strip()


def _tablolar_html(metin: str) -> list[str]:
    """Belgedeki en dış <table>...</table> blokları (iç içe tablolar dış tabloyla birlikte)."""
    cikti, derinlik, bas = [], 0, 0
    yorumsuz = re.sub(r"<!--.*?-->", lambda m: " " * len(m.group(0)), metin, flags=re.DOTALL)
    for m in re.finditer(r"<(/?)table\b[^>]*>", yorumsuz, re.IGNORECASE):
        if not m.group(1):
            if derinlik == 0:
                bas = m.start()
            derinlik += 1
        elif derinlik:
            derinlik -= 1
            if derinlik == 0:
                cikti.append(metin[bas:m.end()])
    return cikti


def _izgara(tablo_html: str) -> list[list[str]]:
    """rowspan/colspan açılmış satırlar (hücre metinleri)."""
    bekleyen: dict[int, tuple[str, int]] = {}
    cikti = []
    for satir_html in re.findall(r"<tr\b.*?</tr>", tablo_html, re.DOTALL | re.IGNORECASE):
        hucreler = re.findall(r"<t[dh]\b([^>]*)>(.*?)</t[dh]>", satir_html, re.DOTALL | re.IGNORECASE)
        satir: list[str] = []
        sutun, i = 0, 0
        while i < len(hucreler) or sutun in bekleyen:
            if sutun in bekleyen:
                metin, kalan = bekleyen[sutun]
                satir.append(metin)
                if kalan > 1:
                    bekleyen[sutun] = (metin, kalan - 1)
                else:
                    del bekleyen[sutun]
                sutun += 1
                continue
            nit, icerik = hucreler[i]
            i += 1
            rs = re.search(r'rowspan\s*=\s*"?(\d+)', nit, re.IGNORECASE)
            cs = re.search(r'colspan\s*=\s*"?(\d+)', nit, re.IGNORECASE)
            metin = _metin(icerik)
            for _ in range(int(cs.group(1)) if cs else 1):
                satir.append(metin)
                if rs and int(rs.group(1)) > 1:
                    bekleyen[sutun] = (metin, int(rs.group(1)) - 1)
                sutun += 1
        cikti.append(satir)
    return cikti


def _sayi(s: str) -> float | None:
    m = re.fullmatch(r"\s*(-?\d+(?:\.\d+)?)\s*%?\s*", s.replace(",", "."))
    return float(m.group(1)) if m else None


# ---------------------------------------------------------------- pervane / motor / hücre
def pervane_coz(metin: str) -> tuple[float, float, int, str]:
    """T-Motor pervane adı -> (çap inç, adım inç, kanat, kimlik parçası).

    'T-MOTOR 15*5CF' -> (15, 5, 2, '15x5'); 'T-MOTOR P13*4.4' -> (13, 4.4, 2, '13x4_4');
    'c7.5*4.6*3' -> (7.5, 4.6, 3, '7_5x4_6x3'); 'MF9545' / 'T1045' (4 haneli kod: ÇÇAA, ÇÇ>30 ise Ç.Ç) ->
    (9.5, 4.5, 2, '9_5x4_5'). Adımı olmayan adlar ('P15', 'P12') ValueError verir: adım uydurulmaz.
    """
    m = re.search(r"(\d+(?:\.\d+)?)\s*[*xX×]\s*(\d+(?:\.\d+)?)(?:\s*[*xX×]\s*(\d))?", metin)
    if m:
        d, p, kanat = float(m.group(1)), float(m.group(2)), int(m.group(3) or 2)
    else:
        m = re.search(r"(?<!\d)(\d{2})(\d{2})(?!\d)", metin)
        if not m:
            raise ValueError(f"pervane adı çözülemedi (çap ve adım yok): {metin!r}")
        dd = int(m.group(1))
        d, p, kanat = (dd if dd <= 30 else dd / 10), int(m.group(2)) / 10, 2
    ad = f"{d:g}x{p:g}" + (f"x{kanat}" if kanat != 2 else "")
    return d, p, kanat, ad.replace(".", "_")


def hucre_say(voltaj: float) -> int:
    """Voltajdan LiPo hücre sayısı: 3.0n ≤ V ≤ 4.35n (K16) olan standart n'lerden V/3.95'e en yakını."""
    adaylar = [n for n in STANDART_HUCRELER if 3.0 * n <= voltaj <= 4.35 * n]
    if not adaylar:
        raise ValueError(f"{voltaj} V hiçbir standart hücre sayısıyla tutarlı değil")
    return min(adaylar, key=lambda n: abs(n - voltaj / 3.95))


def _tahmini_vida_mm(stator_cap_mm: int) -> float:
    """Motor taban vida aralığı tahmini (MN/Air sayfalarında yalnız çizim görselinde var). Yaygın desenler."""
    for sinir, aralik in ((23, 16.0), (30, 19.0), (45, 25.0), (55, 30.0), (70, 35.0)):
        if stator_cap_mm <= sinir:
            return aralik
    return 50.0


def _tahmini_pervane_kg(d_inc: float, kanat: int) -> float:
    """Pervane kütlesi tahmini: 0.012·(D/10")^2.2·(kanat/2) kg (depodaki 7"–15" kayıtlarla aynı mertebe)."""
    return round(0.012 * (d_inc / 10) ** 2.2 * kanat / 2, 4)


def _tahmini_esc_kg(i_max: float) -> float:
    """ESC kütlesi tahmini (tek motor payı): 5 g + 0.8 g/A × tablodaki en yüksek akım."""
    return round(0.005 + 0.0008 * i_max, 3)


def _motor_ad_kv(metin: str) -> tuple[str, int] | None:
    """'MN4014 KV400' -> ('MN4014', 400); 'AIR2213-KV1000' -> ('AIR2213', 1000); '2807 KV1250' -> ('2807', 1250)."""
    m = re.match(r"\s*(.*?)[\s-]*KV\s*(\d+)", metin, re.IGNORECASE)
    if not m or not m.group(1):
        return None
    return m.group(1).strip(" -"), int(m.group(2))


def _kutle_g(deger: str) -> float | None:
    m = re.match(r"\s*(\d+(?:\.\d+)?)\s*(?:±\s*\d+(?:\.\d+)?)?\s*g\b", deger)
    return float(m.group(1)) if m else None


def _ozellikler(izgaralar: list[list[list[str]]]) -> dict:
    """Özellik tablolarından {kv|None: motor kütlesi g}, vida aralığı (mm) ve tek pervane kütlesi (g).

    Hücreler belge sırasıyla taranır; 'KV | 450', 'Test Item | MN4014 KV330' veya 'Recommended Voltage | KV1250'
    çiftleri o andaki KV'yi belirler, ardından gelen ilk kablolu motor kütlesi o KV'ye yazılır.
    """
    kutleler: dict[int | None, float] = {}
    vida = pervane_g = None
    kv = None
    for izgara in izgaralar:
        for satir in izgara:
            for i in range(len(satir) - 1):
                etiket, deger = satir[i], satir[i + 1]
                e = etiket.lower()
                if e.strip() == "kv" and _sayi(deger) is not None:
                    kv = int(_sayi(deger))
                elif (mk := re.fullmatch(r"(?:.*\s)?KV\s*(\d+)", deger.strip(), re.IGNORECASE)) and i % 2 == 0:
                    kv = int(mk.group(1))
                elif "weight" in e and "single propeller" in e:
                    pervane_g = pervane_g or _kutle_g(deger)
                elif ("weight" in e and any(k in e for k in ("incl", "indl", "with", "motor weight"))
                      and not any(k in e for k in ("package", "excl", "propeller", "esc", "takeoff"))):
                    g = _kutle_g(deger)
                    if g is not None:
                        kutleler.setdefault(kv, g)
                elif ("screw" in e or "mount" in e) and (mv := re.match(r"\s*[Φφ]\s*(\d+(?:\.\d+)?)", deger)):
                    vida = vida or float(mv.group(1))
    return {"kutleler": kutleler, "vida_mm": vida, "pervane_g": pervane_g}


# ---------------------------------------------------------------- test tabloları
def _basliklari_esle(baslik: list[str]) -> dict[str, tuple[int, str]]:
    """Başlık hücrelerinden {alan: (sütun, birim)}; alanlar motor, pervane, gaz, voltaj, akim, itki, tork, rpm."""
    esl: dict[str, tuple[int, str]] = {}
    for i, h in enumerate(baslik):
        k = h.lower()
        birim = re.search(r"[(（]\s*([^)）]+?)\s*[)）]", h)
        b = birim.group(1) if birim else ""
        if "rpm" in k and "rpm" not in esl:
            esl["rpm"] = (i, "rpm")
        elif "thrust" in k and "itki" not in esl:
            esl["itki"] = (i, b or "g")
        elif k.startswith("torq") and "tork" not in esl:
            esl["tork"] = (i, b or "N*m")
        elif "throttle" in k:
            esl["gaz"] = (i, "%")
        elif "voltage" in k and "voltaj" not in esl:
            esl["voltaj"] = (i, "V")
        elif "current" in k and "akim" not in esl:
            esl["akim"] = (i, "A")
        elif "prop" in k and "pervane" not in esl:
            esl["pervane"] = (i, "")
        elif k.startswith(("type", "item")) and "motor" not in esl:
            esl["motor"] = (i, "")
    return esl


def _test_bloklari(izgara: list[list[str]], varsayilan_motor: str | None) -> list[dict]:
    """Bir test tablosundaki (motor, pervane) blokları; her satır sözlüğü SI dışı birimlerden çevrilmiş."""
    bloklar: list[dict] = []
    esl = None
    for satir in izgara:
        if any("rpm" in h.lower() for h in satir) and any("thrust" in h.lower() for h in satir):
            esl = _basliklari_esle(satir)
            continue
        if esl is None or "pervane" not in esl or len(satir) <= max(i for i, _ in esl.values()):
            continue
        gaz = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*%\s*", satir[esl["gaz"][0]]) if "gaz" in esl else None
        rpm = _sayi(satir[esl["rpm"][0]])
        itki = _sayi(satir[esl["itki"][0]])
        if gaz is None or rpm is None or itki is None:
            continue
        motor = satir[esl["motor"][0]] if "motor" in esl else varsayilan_motor
        pervane = satir[esl["pervane"][0]]
        tork = _sayi(satir[esl["tork"][0]]) if "tork" in esl else None
        s = {
            "gaz": int(float(gaz.group(1))) if float(gaz.group(1)).is_integer() else float(gaz.group(1)),
            "rpm": int(rpm) if rpm.is_integer() else rpm,
            "itki_g": round(itki_g(itki, esl["itki"][1]), 2),
            "voltaj_v": _sayi(satir[esl["voltaj"][0]]) if "voltaj" in esl else None,
            "akim_a": _sayi(satir[esl["akim"][0]]) if "akim" in esl else None,
            "tork_nm": round(tork_nm(tork, esl["tork"][1]), 5) if tork is not None else None,
        }
        if bloklar and bloklar[-1]["motor"] == motor and bloklar[-1]["pervane"] == pervane:
            bloklar[-1]["satirlar"].append(s)
        else:
            bloklar.append({"motor": motor, "pervane": pervane, "satirlar": [s]})
    return bloklar


def _kayit(blok: dict, ozellik: dict, baslik: str, kaynak_url: str, ham_ad: str) -> dict:
    """Bir (motor, pervane) bloğundan ham itki sözlüğü. Çözülemeyen blok ValueError verir (nedeniyle)."""
    adkv = _motor_ad_kv(blok["motor"] or "")
    if adkv is None:
        raise ValueError(f"motor adı/KV çözülemedi: {blok['motor']!r}")
    model, kv = adkv
    d, p, kanat, pervane_ad = pervane_coz(blok["pervane"])
    satirlar = blok["satirlar"]
    voltajlar = sorted(s["voltaj_v"] for s in satirlar if s["voltaj_v"] is not None)
    if not voltajlar:
        raise ValueError("voltaj sütunu yok")
    v_ort = voltajlar[len(voltajlar) // 2]
    n = hucre_say(v_ort)
    m_slug = re.sub(r"[^a-z0-9]", "", model.lower())
    if m_slug[:1].isdigit():
        m_slug = "fpv" + m_slug  # uav-en FPV serisi markasız; yalnız stator kodu ile adlandırılır
    kimlik = f"tmotor_{m_slug}_{kv}kv_{pervane_ad}_{n}s"
    kutleler = ozellik["kutleler"]
    motor_g = kutleler.get(kv, kutleler.get(None))
    if motor_g is None and len(kutleler) == 1:
        motor_g = next(iter(kutleler.values()))
    if motor_g is None:
        raise ValueError(f"KV{kv} için kablolu motor kütlesi sayfada bulunamadı")
    tahmini, notlar = [], []
    tork_var = sum(s["tork_nm"] is not None for s in satirlar) >= 4
    if tork_var:
        tutarsiz = [s for s in satirlar if s["tork_nm"] is not None and s["voltaj_v"] and s["akim_a"]
                    and s["tork_nm"] * s["rpm"] * 2 * math.pi / 60 > TAM_GAZ_TOLERANS * s["voltaj_v"] * s["akim_a"]]
        if tutarsiz:
            tork_var = False
            notlar.append(f"tork sütunu kullanılmadı: {len(tutarsiz)}/{len(satirlar)} satırda τ·ω > V·I "
                          "(mekanik güç elektrik gücünü aşıyor, fiziksel tutarsız)")
    if satirlar[-1]["gaz"] != 100:
        tahmini.append("omega_max_rad_s")
        notlar.append("tabloda %100 gaz satırı yok; ω_max tablodaki en yüksek rpm")
    vida = ozellik["vida_mm"]
    if vida is None:
        sm = re.search(r"(\d{2})\d{1,2}", model)  # 4014 -> 40 mm stator, MN501S -> 50 mm
        vida = _tahmini_vida_mm(int(sm.group(1)) if sm else 40)
        tahmini.append("motor_vida_araligi_mm")
    pervane_kg = None
    if ozellik["pervane_g"] is not None and ozellik.get("tek_pervane"):
        pervane_kg = round(ozellik["pervane_g"] / 1000, 5)
    if pervane_kg is None:
        pervane_kg = _tahmini_pervane_kg(d, kanat)
        tahmini.append("pervane_kutle_kg")
    i_max = max((s["akim_a"] or 0) for s in satirlar)
    kaynak = (f"{kaynak_url} ({baslik}: {model} KV{kv} + {blok['pervane']}, {v_ort:g} V; motor {motor_g:g} g "
              f"kablolu; itki tablosu sayfadaki HTML test tablosundan, ham kopya veri/ham/kaynak/tmotor/{ham_ad}). "
              f"Erişim {ERISIM}.")
    if notlar:
        kaynak += " Not: " + "; ".join(notlar) + "."
    cikti_satirlari = []
    for s in satirlar:
        r = {"gaz": s["gaz"], "rpm": s["rpm"], "itki_g": s["itki_g"], "voltaj_v": s["voltaj_v"], "akim_a": s["akim_a"]}
        if tork_var and s["tork_nm"] is not None:
            r["tork_nm"] = s["tork_nm"]
        cikti_satirlari.append(r)
    return {
        "id": kimlik,
        "motor_id": f"tmotor_{m_slug}_kv{kv}",
        "pervane_inc": d,
        "pervane_adim_inc": p,
        "pervane_kanat": kanat,
        "hucre": f"{n}S",
        "motor_kutle_kg": round(motor_g / 1000, 5),
        "pervane_kutle_kg": pervane_kg,
        "esc_kutle_kg": _tahmini_esc_kg(i_max),
        "motor_vida_araligi_mm": vida,
        "tahmini_alanlar": tahmini,
        "kaynak": kaynak,
        "satirlar": cikti_satirlari,
    }


def ayristir_ayrintili(yol: Path, kaynak_url: str) -> tuple[list[dict], list[tuple[str, str]]]:
    """(kayıtlar, reddedilenler[(blok adı, neden)]). Aynı (motor, pervane) bloğu tekrar ederse ilki alınır."""
    yol = Path(yol)
    metin = yol.read_text(encoding="utf-8")
    bm = re.search(r"<title>(.*?)</title>", metin, re.DOTALL | re.IGNORECASE)
    baslik = _metin(bm.group(1)) if bm else yol.stem
    izgaralar = [_izgara(t) for t in _tablolar_html(metin)]
    test_mi = [any(any("rpm" in h.lower() for h in s) and any("thrust" in h.lower() for h in s) for s in iz)
               for iz in izgaralar]
    ozellik = _ozellikler([iz for iz, t in zip(izgaralar, test_mi) if not t])
    # Motor sütunu olmayan test tablosu (ör. FPV 5315) için özellik tablosundaki "Type" + ilk KV
    tip = next((s[i + 1] for iz in izgaralar for s in iz for i in range(len(s) - 1) if s[i].strip() == "Type"), None)
    kvler = [k for k in ozellik["kutleler"] if k is not None]
    varsayilan = f"{tip} KV{kvler[0]}" if tip and kvler else None
    bloklar: list[dict] = []
    gorulen = set()
    for iz, t in zip(izgaralar, test_mi):
        if not t:
            continue
        for b in _test_bloklari(iz, varsayilan):
            anahtar = (b["motor"], b["pervane"])
            if anahtar not in gorulen:
                gorulen.add(anahtar)
                bloklar.append(b)
    ozellik["tek_pervane"] = len({b["pervane"] for b in bloklar}) == 1
    kayitlar, red = [], []
    for b in bloklar:
        try:
            kayitlar.append(_kayit(b, ozellik, baslik, kaynak_url, yol.name))
        except ValueError as e:
            red.append((f"{b['motor']} + {b['pervane']}", str(e)))
    return kayitlar, red


def ayristir(yol: Path, kaynak_url: str) -> list[dict]:
    """Ham T-Motor sayfa kopyasından `veri/ham/<id>.json` biçiminde sözlükler (bkz. dronev/katsayi.py)."""
    return ayristir_ayrintili(yol, kaynak_url)[0]


def kaynak_dosyasi_olustur(sayfa_html: str, kaynak_url: str) -> str:
    """İndirilen sayfadan ham kopya: ilk satır kaynak URL'si, sonra <title> ve her farklı <table> bir kez."""
    bm = re.search(r"<title>.*?</title>", sayfa_html, re.DOTALL | re.IGNORECASE)
    parcalar = [f"<!-- kaynak: {kaynak_url} -->",
                f"<!-- erişim {ERISIM}; sayfanın başlığı ve tablo blokları değiştirilmeden (tekrarlar bir kez) -->"]
    if bm:
        parcalar.append(bm.group(0).strip())
    gorulen = set()
    for t in _tablolar_html(sayfa_html):
        if t not in gorulen:
            gorulen.add(t)
            parcalar.append(t)
    return "\n".join(parcalar) + "\n"


def kaynak_url_oku(yol: Path) -> str:
    """Ham dosyanın ilk satırındaki kaynak URL'si."""
    ilk = Path(yol).read_text(encoding="utf-8").splitlines()[0]
    m = re.search(r"kaynak:\s*(\S+)", ilk)
    if not m:
        raise ValueError(f"{yol}: ilk satırda kaynak URL'si yok")
    return m.group(1)


def tumunu_ayristir(dizin: Path) -> list[dict]:
    """Dizindeki tüm T-Motor ham dosyaları (dosya adı sırasıyla)."""
    kayitlar = []
    for yol in sorted(Path(dizin).glob("*.html")):
        kayitlar.extend(ayristir(yol, kaynak_url_oku(yol)))
    return kayitlar
