"""SunnySky (rcsunnysky.com) ürün sayfası test tabloları ayrıştırıcısı (mimari doküman Problem 1, Aşama 1B).

Kaynak yapısı: her motor sayfasında HTML tabloları sırayla gelir:
  1. KV karşılaştırma tablosu (ilk sütun özellik adı, sonraki sütunlar "V2806/ KV400" ...; kablolu motor kütlesi
     "电机重量（含线）" satırında),
  2. her KV için bir özellik tablosu ("电机KV" satırı) ve hemen ardından o KV'nin test tablosu.
Test tablosu: başlık satırında pervane, voltaj, akım, itki ("拉力", g/gf/kgf/N), devir ("RPM"/"转速"), bazen tork
("转矩", N·m veya kgf·cm) ve gaz ("油门点") sütunları; sütun sırası sayfadan sayfaya değişir, başlıktan eşlenir.
Pervane ve voltaj hücreleri rowspan ile bir bloğu kapsar; blok = (pervane, voltaj) ölçüm süpürmesi. Bloğun son
satırındaki "全油门负载温度" (tam gaz yük sıcaklığı) hücresi doluysa o satır %100 gazdır.

Bazı sayfalar (V3508 2163, X3108, X4108, 0703/0705/R110x) testleri yalnız görsel olarak verir: ayrıştırılmaz.

Ham dosya: `veri/ham/kaynak/sunnysky/<seri>_<no>.html` (ilk satır kaynak URL'li yorum, ardından sayfanın
<table> blokları; bkz. docs/arastirma/itki/sunnysky.md).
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

# Bu ikililer `veri/ham/<id>.json` olarak yazıldı (seçim ölçütü: 3S/4S/6S, nominal voltaj, 5"–22", farklı gövde
# sınıfları). Test, dosyaların ayrıştırıcı çıktısıyla aynı olduğunu denetler.
SECILENLER = (
    "sunnysky_r2207_2580kv_gf5040x3_4s",
    "sunnysky_er2207_1800kv_gf5045x3_6s",
    "sunnysky_v2806_400kv_cn12x5_6s",
    "sunnysky_x3510s_700kv_13x5_4s",
    "sunnysky_v4006_380kv_cn15x5_5_4s",
    "sunnysky_v3508_380kv_cn15x5_5_6s",
    "sunnysky_x4110s_400kv_cn15x5_5_6s",
    "sunnysky_v4014_400kv_cn15x5_5_6s",
    "sunnysky_x4112s_400kv_cn16x6_6s",
    "sunnysky_v5208_340kv_c18x6_5_6s",
    "sunnysky_x6215s_350kv_c20x6_2_6s",
    "sunnysky_x5212s_340kv_cn22x6_5_6s",
    # K44 (2026-12-19): 3S/4S boşluğu, katalogda olmayan motorlardan, dilim uyarısı vermeyenler
    "sunnysky_r2205_2300kv_gf5045x3_4s",
    "sunnysky_er2205_2500kv_gf5040x3_4s",
    "sunnysky_m4006_740kv_cn15x5_5_4s",
    "sunnysky_v2806_650kv_cn12x5_4s",
    "sunnysky_v3506_400kv_cn15x5_5_4s",
    "sunnysky_v3506_650kv_cn13x5_4s",
    "sunnysky_v3508_580kv_cn15x5_5_4s",
    "sunnysky_v3508_700kv_cn15x5_5_4s",
    "sunnysky_v4006_740kv_cn13x5_4s",
    "sunnysky_v4008_380kv_cn17x6_2_4s",
    "sunnysky_v4008_600kv_cn15x5_5_4s",
    "sunnysky_x4110s_680kv_cn13x5_4s",
    # K45 (2026-12-19): F330/F450 sınıfı, X serisi sayfalarından 3S 8–9" ve 4S 9"
    "sunnysky_x2212_1250kv_apc8060_3s",
    "sunnysky_x2212_1400kv_apc8060_3s",
    "sunnysky_x2216iii_1250kv_apc8060_3s",
    "sunnysky_x2212_980kv_apc9045_3s",
    "sunnysky_x2216iii_880kv_apc9045_3s",
    "sunnysky_x2212_1250kv_apc9045_3s",
    "sunnysky_x2220_980kv_apc9047_3s",
    "sunnysky_x2216iii_950kv_apc9045_4s",
    "sunnysky_x2212_800kv_gf9045_4s",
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
    """Torku N·m'ye çevirir. birim: n.m / nm / n·m, kgf.cm / kgcm, g.cm / gfcm, ozf.in / ozin."""
    b = birim.lower().replace(" ", "").replace("·", ".").replace("*", ".")
    b = b.replace(".", "")
    carpan = {"nm": 1.0, "kgfcm": G / 100, "kgcm": G / 100, "gcm": G / 1e5, "gfcm": G / 1e5,
              "ozfin": 0.00706155183, "ozin": 0.00706155183}
    if b not in carpan:
        raise ValueError(f"bilinmeyen tork birimi: {birim!r}")
    return deger * carpan[b]


# ---------------------------------------------------------------- HTML tablo -> ızgara
def _metin(hucre_html: str) -> str:
    t = html.unescape(re.sub(r"<[^>]+>", "", hucre_html))
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", t)).strip()


def _izgara(tablo_html: str) -> list[list[tuple[str, int, int]]]:
    """rowspan/colspan açılmış satırlar; her hücre (metin, köken_no, rowspan)."""
    bekleyen: dict[int, tuple[tuple[str, int, int], int]] = {}
    cikti = []
    kok = 0
    for satir_html in re.findall(r"<tr.*?</tr>", tablo_html, re.DOTALL):
        hucreler = re.findall(r"<t[dh]([^>]*)>(.*?)</t[dh]>", satir_html, re.DOTALL)
        satir: list[tuple[str, int, int]] = []
        sutun = 0
        while hucreler or any(k >= sutun for k in bekleyen):
            if sutun in bekleyen:
                h, kalan = bekleyen.pop(sutun)
                if kalan > 1:
                    bekleyen[sutun] = (h, kalan - 1)
                satir.append(h)
                sutun += 1
                continue
            if not hucreler:
                satir.append(("", -1, 1))
                sutun += 1
                continue
            ozn, ic = hucreler.pop(0)
            rs = re.search(r'rowspan\s*=\s*"?(\d+)', ozn)
            cs = re.search(r'colspan\s*=\s*"?(\d+)', ozn)
            rs_n, cs_n = (int(rs.group(1)) if rs else 1), (int(cs.group(1)) if cs else 1)
            kok += 1
            h = (_metin(ic), kok, rs_n)
            for _ in range(cs_n):
                if rs_n > 1:
                    bekleyen[sutun] = (h, rs_n - 1)
                satir.append(h)
                sutun += 1
        cikti.append(satir)
    return cikti


def _sayi(s: str) -> float | int | None:
    """Hücre metnini sayıya çevirir; tam sayı yazılmışsa int (JSON'da kaynaktaki gibi görünsün)."""
    m = re.fullmatch(r"\s*(-?\d+(?:\.\d+)?)\s*", s.replace(",", "."))
    if not m:
        return None
    return int(m.group(1)) if re.fullmatch(r"-?\d+", m.group(1)) else float(m.group(1))


def _tam(x: float) -> float | int:
    return int(x) if float(x).is_integer() else x


# ---------------------------------------------------------------- pervane / motor / hücre
def pervane_coz(metin: str) -> tuple[float, float, int, str]:
    """'EOLO CN12*5' -> (12, 5, 2, 'cn12x5'); 'GF5040*3' -> (5.0, 4.0, 3, 'gf5040x3')."""
    m = re.search(r"GF(\d)(\d)(\d)(\d)\s*[*xX×]\s*(\d)", metin)
    if m:
        d, p = float(f"{m.group(1)}.{m.group(2)}"), float(f"{m.group(3)}.{m.group(4)}")
        return _tam(d), _tam(p), int(m.group(5)), f"gf{m.group(1)}{m.group(2)}{m.group(3)}{m.group(4)}x{m.group(5)}"
    m = re.search(r"([A-Z]*)\s*(\d+(?:\.\d+)?)\s*[*xX×]\s*(\d+(?:\.\d+)?)", metin.replace("EOLO", ""))
    if not m:
        return _dort_haneli(metin)
    on, d, p = m.group(1).lower(), m.group(2), m.group(3)
    ad = f"{on}{d}x{p}".replace(".", "_")
    return _tam(float(d)), _tam(float(p)), 2, ad


def _dort_haneli(metin: str) -> tuple[float, float, int, str]:
    """Ayraçsız 4 haneli pervane kodu (A ve X serisi sayfaları): 'APC8038' -> 8.0×3.8, 'EOLO 1038自锁桨' -> 10×3.8,
    'GWS8043' -> 8.0×4.3, '7060' -> 7.0×6.0. '1' ile başlayan kod iki haneli çaptır (10–19 inç), diğerleri d.d çap."""
    m = re.search(r"([A-Z]*)\s*(?<!\d)(\d)(\d)(\d)(\d)(?!\d)", metin.replace("EOLO", ""))
    if not m:
        raise ValueError(f"pervane adı çözülemedi: {metin!r}")
    on, a, b, c, e = m.group(1).lower(), *m.group(2, 3, 4, 5)
    d = float(f"{a}{b}") if a == "1" else float(f"{a}.{b}")
    p = float(f"{c}.{e}")
    return _tam(d), _tam(p), 2, f"{on}{a}{b}{c}{e}"


def hucre_say(voltaj: float) -> int:
    """Voltajdan LiPo hücre sayısı: 3.0n ≤ V ≤ 4.35n (K16) olan standart n'lerden V/3.95'e en yakını."""
    adaylar = [n for n in STANDART_HUCRELER if 3.0 * n <= voltaj <= 4.35 * n]
    if not adaylar:
        raise ValueError(f"{voltaj} V hiçbir standart hücre sayısıyla tutarlı değil")
    return min(adaylar, key=lambda n: abs(n - voltaj / 3.95))


def _tahmini_vida_mm(stator_cap_mm: int) -> int:
    """Motor taban vida aralığı tahmini (sayfada yalnız çizim görselinde var). Yaygın üretici desenleri."""
    for sinir, aralik in ((23, 16), (30, 19), (45, 25), (55, 30), (70, 35)):
        if stator_cap_mm <= sinir:
            return aralik
    return 50


def _tahmini_pervane_kg(d_inc: float, kanat: int) -> float:
    """Pervane kütlesi tahmini: 0.012·(D/10")^2.2·(kanat/2) kg (depodaki 7"–15" kayıtlarla aynı mertebe)."""
    return round(0.012 * (d_inc / 10) ** 2.2 * kanat / 2, 4)


def _tahmini_esc_kg(i_max: float) -> float:
    """ESC kütlesi tahmini (tek motor payı): 5 g + 0.8 g/A × tablodaki en yüksek akım."""
    return round(0.005 + 0.0008 * i_max, 3)


def _kv_kutleleri(izgara) -> dict[int, float]:
    """KV karşılaştırma tablosundan {KV: kablolu motor kütlesi (kg)}."""
    basliklar = [h[0] for h in izgara[0]]
    kvler = [re.search(r"KV\s*(\d+)", b) for b in basliklar]
    for satir in izgara:
        if "重量" in satir[0][0] and "含线" in satir[0][0] and "不含" not in satir[0][0]:
            sonuc = {}
            for kv, h in zip(kvler, satir):
                g = re.search(r"(\d+(?:\.\d+)?)\s*g", h[0])
                if kv and g:
                    sonuc[int(kv.group(1))] = float(g.group(1)) / 1000
            return sonuc
    return {}


def _ozellik(izgara, anahtar: str) -> str | None:
    for satir in izgara:
        metinler = [h[0] for h in satir]
        for i in range(len(metinler) - 1):
            if anahtar in metinler[i]:
                return metinler[i + 1]
    return None


# ---------------------------------------------------------------- test tablosu
_SUTUNLAR = {
    "pervane": ("螺旋桨",), "voltaj": ("电压",), "akim": ("电流",), "itki": ("拉力",), "rpm": ("RPM", "转速"),
    "tork": ("转矩", "扭矩"), "gaz": ("油门",), "sicaklik": ("温度",),
}


def _basliklari_esle(baslik: list[str]) -> dict[str, tuple[int, str]]:
    """{alan: (sütun, birim)}; birim parantez içinden okunur."""
    esles = {}
    for i, b in enumerate(baslik):
        for alan, anahtarlar in _SUTUNLAR.items():
            if alan in esles:
                continue
            if any(a in b.upper() if a == "RPM" else a in b for a in anahtarlar):
                birim = re.search(r"\(([^)]*)\)", b)
                esles[alan] = (i, birim.group(1).strip() if birim else "")
                break
    esles.setdefault("pervane", (0, ""))
    return esles


def _test_bloklari(izgara) -> list[dict]:
    """Test tablosunu (pervane, voltaj) bloklarına böler."""
    baslik = [h[0] for h in izgara[0]]
    s = _basliklari_esle(baslik)
    if not {"voltaj", "itki", "rpm"} <= s.keys():
        return []
    itki_birim = s["itki"][1] or "g"
    tork_birim = s["tork"][1] if "tork" in s else ""
    bloklar: list[dict] = []
    onceki = None  # (pervane_kok, pervane, voltaj_kok)
    bosluk = False

    def h(satir, alan):
        i = s[alan][0]
        return satir[i] if i < len(satir) else ("", -1, 1)

    for satir in izgara[1:]:
        rpm, itki = _sayi(h(satir, "rpm")[0]), _sayi(h(satir, "itki")[0])
        if rpm is None or itki is None:
            bosluk = True
            continue
        pervane, v_h = h(satir, "pervane"), h(satir, "voltaj")
        voltaj = _sayi(v_h[0])
        yeni = (
            onceki is None or bosluk or pervane[0] != onceki[1] or pervane[1] != onceki[0]
            or (v_h[2] > 1 and v_h[1] != onceki[2])
            or (v_h[2] == 1 and itki < bloklar[-1]["satirlar"][-1]["itki_g_ham"])
        )
        if yeni:
            bloklar.append({"pervane": pervane[0], "satirlar": []})
        onceki, bosluk = (pervane[1], pervane[0], v_h[1]), False
        tork = _sayi(h(satir, "tork")[0]) if "tork" in s else None
        bloklar[-1]["satirlar"].append({
            "gaz": _sayi(h(satir, "gaz")[0]) if "gaz" in s else None,
            "voltaj_v": voltaj,
            "akim_a": _sayi(h(satir, "akim")[0]) if "akim" in s else None,
            "rpm": rpm,
            "itki_g_ham": itki,
            "itki_g": _tam(round(itki_g(itki, itki_birim), 2)),
            "tork_nm": round(tork_nm(tork, tork_birim or "N.m"), 4) if tork is not None else None,
            "tam_gaz": bool(h(satir, "sicaklik")[0]) if "sicaklik" in s else False,
        })
    return bloklar


def _tablolar(yol: Path) -> list[str]:
    return re.findall(r"<table.*?</table>", Path(yol).read_text(encoding="utf-8"), re.DOTALL)


def ayristir(yol: Path, kaynak_url: str) -> list[dict]:
    """Bir SunnySky ürün sayfası ham dosyasından katsayi ham kayıtları (bkz. dronev/katsayi.py)."""
    kayitlar: list[dict] = []
    kutleler: dict[int, float] = {}
    model, kv, stator = None, None, None
    for tablo in _tablolar(yol):
        iz = _izgara(tablo)
        if not iz:
            continue
        ilk = iz[0][0][0]
        if "KV" in ilk and "电机型号" in ilk:  # KV karşılaştırma tablosu
            kutleler = _kv_kutleleri(iz)
            m = re.match(r"([A-Za-z-]*\d+[A-Za-z]*)", iz[0][1][0].replace(" ", ""))
            model = m.group(1) if m else model
            if model and model[0].isdigit():  # M serisi sayfaları modeli yalnız "4014" diye yazar
                model = Path(yol).name[0].upper() + model
            if len(kutleler) == 1:
                kv = next(iter(kutleler))
            continue
        kv_metni = _ozellik(iz, "电机KV")
        if kv_metni:
            kv = int(float(_sayi(kv_metni) or 0)) or kv
            st = _sayi((_ozellik(iz, "定子外径") or "").replace("mm", ""))
            stator = int(st) if st else stator
            continue
        if any(k in [h[0] for h in iz[0]][i] for i in range(len(iz[0])) for k in ("RPM", "转速", "rpm")):
            for blok in _test_bloklari(iz):
                kayit = _kayit(blok, model, kv, stator, kutleler, kaynak_url)
                if kayit:
                    kayitlar.append(kayit)
    # aynı kimlik ikinci kez çıkarsa (aynı sayfada tekrar eden tablo) sıra eki
    gorulen: dict[str, int] = {}
    for k in kayitlar:
        n = gorulen.get(k["id"], 0)
        gorulen[k["id"]] = n + 1
        if n:
            k["id"] = f"{k['id']}_{n + 1}"
    return kayitlar


def tam_gaz_nedeni(satirlar: list[dict]) -> str | None:
    """Son satır %100 gaz mı? Kaynak üç biçimde belirtir: tam gaz yük sıcaklığı hücresi dolu, gaz sütunu 100,
    ya da (gaz sütunu olmayan tablolarda) önceki itkiler ortak bir adımın (≥ 50 g, EBOB) katıyken son değer değil
    (ör. 200, 300, …, 700, 834: SunnySky sabit itki noktalarını ölçüp son satıra tam gaz değerini yazar)."""
    son = satirlar[-1]
    if son["tam_gaz"]:
        return "yük sıcaklığı"
    if son["gaz"] == 100:
        return "gaz 100"
    onceki = [s["itki_g_ham"] for s in satirlar[:-1]]
    if len(onceki) >= 3 and all(isinstance(x, int) for x in onceki):
        adim = math.gcd(*onceki)
        if adim >= 50 and float(son["itki_g_ham"]) % adim != 0:
            return "adım dışı itki"
    return None


def _kayit(blok, model, kv, stator, kutleler, kaynak_url) -> dict | None:
    satirlar = blok["satirlar"]
    if not satirlar or model is None or kv is None:
        return None
    d, p, kanat, pervane_ad = pervane_coz(blok["pervane"])
    voltajlar = sorted(s["voltaj_v"] for s in satirlar if s["voltaj_v"] is not None)
    v_ort = voltajlar[len(voltajlar) // 2]
    n = hucre_say(v_ort)
    if stator is None:
        sm = re.search(r"(\d{2})\d{2}", model)
        stator = int(sm.group(1)) if sm else 40
    m_slug = re.sub(r"[^a-z0-9]", "", model.lower())
    kimlik = f"sunnysky_{m_slug}_{kv}kv_{pervane_ad}_{n}s"
    if abs(v_ort - 3.7 * n) > 0.05:
        kimlik += "_" + f"{v_ort:.1f}".replace(".", "v")
    tahmini = ["pervane_kutle_kg", "motor_vida_araligi_mm"]
    notlar = []
    tork_var = any(s["tork_nm"] is not None for s in satirlar)
    if tork_var:
        tutarsiz = [s for s in satirlar if s["tork_nm"] is not None and s["voltaj_v"] and s["akim_a"]
                    and s["tork_nm"] * s["rpm"] * 2 * math.pi / 60 > TAM_GAZ_TOLERANS * s["voltaj_v"] * s["akim_a"]]
        if tutarsiz:
            notlar.append(f"tork sütunu kullanılmadı: {len(tutarsiz)}/{len(satirlar)} satırda τ·ω > V·I "
                          "(mekanik güç elektrik gücünü aşıyor, fiziksel tutarsız)")
            for s in satirlar:
                s["tork_nm"] = None
    tam_gaz = tam_gaz_nedeni(satirlar)
    if tam_gaz is None:
        tahmini.append("omega_max_rad_s")
        notlar.append("son satır tam gaz olarak işaretli değil; ω_max tablodaki en yüksek rpm")
    elif tam_gaz == "adım dışı itki":
        notlar.append("son satır tam gaz kabul edildi: önceki itkiler sabit adımın katı, son değer değil")
    motor_kg = kutleler.get(kv)
    if motor_kg is None:
        return None
    i_max = max((s["akim_a"] or 0) for s in satirlar)
    kaynak = (f"{kaynak_url} ({model} KV{kv} + {blok['pervane']}, {v_ort:g} V; motor {motor_kg * 1000:g} g "
              f"kablolu; itki tablosu kaynak sayfadaki HTML test tablosundan). Erişim {ERISIM}.")
    if notlar:
        kaynak += " Not: " + "; ".join(notlar) + "."
    cikti_satirlari = []
    for s in satirlar:
        r = {"gaz": s["gaz"], "rpm": s["rpm"], "itki_g": s["itki_g"], "voltaj_v": s["voltaj_v"], "akim_a": s["akim_a"]}
        if s["tork_nm"] is not None:
            r["tork_nm"] = s["tork_nm"]
        cikti_satirlari.append(r)
    return {
        "id": kimlik,
        "motor_id": f"sunnysky_{m_slug}_kv{kv}",
        "pervane_inc": d,
        "pervane_adim_inc": p,
        "pervane_kanat": kanat,
        "hucre": f"{n}S",
        "motor_kutle_kg": motor_kg,
        "pervane_kutle_kg": _tahmini_pervane_kg(d, kanat),
        "esc_kutle_kg": _tahmini_esc_kg(i_max),
        "motor_vida_araligi_mm": _tahmini_vida_mm(stator),
        "tahmini_alanlar": tahmini,
        "kaynak": kaynak,
        "satirlar": cikti_satirlari,
    }


def kaynak_url_oku(yol: Path) -> str:
    """Ham dosyanın ilk satırındaki kaynak URL'si."""
    ilk = Path(yol).read_text(encoding="utf-8").splitlines()[0]
    m = re.search(r"kaynak:\s*(\S+)", ilk)
    if not m:
        raise ValueError(f"{yol}: ilk satırda kaynak URL'si yok")
    return m.group(1)


def tumunu_ayristir(dizin: Path) -> list[dict]:
    """Dizindeki tüm SunnySky ham dosyaları (dosya adı sırasıyla)."""
    kayitlar = []
    for yol in sorted(Path(dizin).glob("*.html")):
        kayitlar.extend(ayristir(yol, kaynak_url_oku(yol)))
    return kayitlar


# ---------------------------------------------------------------- ham dosya üretimi (indirilen sayfadan)
def _hucre_sade(m: re.Match) -> str:
    tur, ozn, ic = m.group(1), m.group(2), m.group(3)
    span = "".join(f' {a}="{v}"' for a, v in re.findall(r'\b(rowspan|colspan)\s*=\s*"?(\d+)', ozn))
    metin = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", re.sub(r"<br\s*/?>", " ", ic))).strip()
    return f"<t{tur}{span}>{metin}</t{tur}>"


def ham_dosya_metni(sayfa_html: str, url: str, erisim: str = ERISIM) -> str:
    """İndirilmiş ürün sayfasından `veri/ham/kaynak/sunnysky/` dosya metni: ilk satır kaynak URL'si, ardından
    sayfanın <table> blokları sırasıyla; biçim öznitelikleri ve hücre içi etiketler atılır, hücre metni ve
    rowspan/colspan aynen kalır."""
    tablolar = []
    for t in re.findall(r"<table.*?</table>", sayfa_html, re.DOTALL):
        satirlar = ["<tr>" + "".join(_hucre_sade(m) for m in re.finditer(r"<t([dh])([^>]*)>(.*?)</t[dh]>", r,
                                                                            re.DOTALL)) + "</tr>"
                    for r in re.findall(r"<tr.*?</tr>", t, re.DOTALL)]
        tablolar.append("<table>\n" + "\n".join(satirlar) + "\n</table>")
    bas = (f"<!-- kaynak: {url} | erisim: {erisim} | sayfadaki <table> bloklari sirasiyla; bicim oznitelikleri "
           "ve hucre ici etiketler atildi, hucre metni ve rowspan/colspan aynen -->\n")
    return bas + "\n".join(tablolar) + "\n"
