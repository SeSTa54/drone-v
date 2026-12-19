"""Hobbywing PDF test tabloları ayrıştırıcısı (mimari doküman Problem 1, Aşama 1B).

Kaynaklar: hobbywing.com/en/products/<ürün> sayfalarındaki "Technical Parameters" / "Load Performance Parameters"
PDF'leri (hobbywing.com/en/uploads/file/<tarih>/<özet>.pdf). Ürün sayfası HTML'i yalnız bağlantıları taşır; test
verisi PDF'tedir (M4006 sayfasında aynı tablo HTML olarak da var, burada PDF kullanılır).

PDF yapısı (pdftotext -layout çıktısı, poppler 24.02):
  - XRotor FPV (2807, 2812, 3110, 3115): tek PDF; üstte "XRotor-2807 1300KV Specification" ve iki sütunlu özellik
    alanı (etiket satırı, altında değer satırı: "Motor Weight" -> "59g", "Screw Diameter / Thread" -> "Φ19mm-4*M3"),
    altta "Load Performance" blokları. Her blok bir başlık satırıyla ("Voltage (V) Propeller Throttle（%) Thrust(g)
    Current(A) Power(W) Speed(RPM) Efficiency(g/W) ...") başlar; gaz satırları "40%  596  5.3  128  10925  4.66";
    voltaj ("24V"), pervane ("HQ7x3.5x3") ve hücre ("(6S LIPO)") bloğun ortasında ayrı satırlarda durur. Sol yanda
    grafik ekseni sayıları ("900  3000") satırlara karışır: yalnız "NN%" belirtecinden sonraki sayılar okunur.
  - M4006 (HighProt, Light): yük PDF'i her pervane için "330KV+MSC 16x5.4" başlıklı blok verir, tork sütunu
    (Torque(N·m)) vardır; kütle ve vida deseni ayrı özellik PDF'indedir ("Weight (with cable) 72 g",
    "Motor Mounting Dimensions 4×M3@D25 mm"). İki PDF'in metni tek ham dosyada art arda saklanır.

Ham dosya: `veri/ham/kaynak/hobbywing/<motor>.txt`; ilk satır `# kaynak: URL` (test tablosunun PDF'i), ek PDF'ler
`# kaynak-ek: URL` satırlarıyla; her PDF metni `# --- pdf: URL ---` ayracından sonra değiştirilmeden gelir.
"""

import math
import re
from pathlib import Path

from ..sabitler import G

ERISIM = "2026-12-12"
STANDART_HUCRELER = (2, 3, 4, 5, 6, 8, 10, 12, 14)
TAM_GAZ_TOLERANS = 1.02  # tork kontrolü: mekanik güç (τ·ω) elektrik gücünü (V·I) %2'den fazla aşamaz

# `veri/ham/<id>.json` olarak yazılan ikililer (seçim: şemadaki hücreler 4S/6S, 7"–17", tork ölçümlü M4006 dahil).
SECILENLER = (
    "hobbywing_xrotor2807_1300kv_hq7x3_5x3_6s",
    "hobbywing_xrotor2807_1700kv_hq7x4x3_4s",
    "hobbywing_xrotor2812_900kv_hq9x5x3_6s",
    "hobbywing_xrotor2812_1100kv_hq8x4_5x3_6s",
    "hobbywing_xrotor3110_1150kv_hq8x4x3_6s",
    "hobbywing_xrotor3115_900kv_hq10x5x3_6s",
    "hobbywing_xrotor3115_1050kv_hq8x4_5x3_6s",
    "hobbywing_m4006highprot_330kv_msc16x5_4_6s",
    "hobbywing_m4006highprot_330kv_msc17x5_8_6s",
    "hobbywing_m4006light_350kv_msc16x5_4_6s",
)

# Başlık satırındaki sütun adları -> alan (sıra başlıktan okunur)
_SUTUNLAR = (
    ("thrust", "itki"), ("current", "akim"), ("power", "guc"), ("speed", "rpm"), ("rpm", "rpm"),
    ("efficiency", "verim"), ("torque", "tork"), ("output", "cikis"), ("temperature", "sicaklik"),
)
_PERVANE = re.compile(r"\b([A-Za-z]+)\s*(\d+(?:\.\d+)?)\s*[xX*×]\s*(\d+(?:\.\d+)?)(?:\s*[xX*×]\s*(\d))?")
_SAYI = re.compile(r"-?\d+(?:\.\d+)?")


# ---------------------------------------------------------------- birim dönüşümleri (yalnız bu ayrıştırıcı için)
def itki_g(deger: float, birim: str) -> float:
    """İtkiyi grama çevirir. birim: g, gf, kg, kgf, n (büyük/küçük harf duyarsız)."""
    b = birim.lower().replace(" ", "")
    carpan = {"g": 1.0, "gf": 1.0, "kg": 1000.0, "kgf": 1000.0, "n": 1000.0 / G}
    if b not in carpan:
        raise ValueError(f"bilinmeyen itki birimi: {birim!r}")
    return deger * carpan[b]


def tork_nm(deger: float, birim: str) -> float:
    """Torku N·m'ye çevirir. birim: n·m / n.m / nm, kgf.cm / kg.cm."""
    b = birim.lower().replace(" ", "").replace("·", "").replace("*", "").replace(".", "")
    carpan = {"nm": 1.0, "kgfcm": G / 100, "kgcm": G / 100}
    if b not in carpan:
        raise ValueError(f"bilinmeyen tork birimi: {birim!r}")
    return deger * carpan[b]


# ---------------------------------------------------------------- yardımcılar
def pervane_coz(metin: str) -> tuple[float, float, int, str]:
    """'HQ7x3.5x3' -> (7, 3.5, 3, 'hq7x3_5x3'); 'HQ9*4x3' -> (9, 4, 3, 'hq9x4x3'); 'MSC 16x5.4' -> (16, 5.4, 2, ...)."""
    m = _PERVANE.search(metin)
    if not m:
        raise ValueError(f"pervane adı çözülemedi: {metin!r}")
    on, d, p, kanat = m.group(1).lower(), float(m.group(2)), float(m.group(3)), int(m.group(4) or 2)
    ad = f"{on}{d:g}x{p:g}" + (f"x{kanat}" if kanat != 2 else "")
    return d, p, kanat, ad.replace(".", "_")


def hucre_say(voltaj: float) -> int:
    """Voltajdan LiPo hücre sayısı: 3.0n ≤ V ≤ 4.35n (K16) olan standart n'lerden V/3.95'e en yakını."""
    adaylar = [n for n in STANDART_HUCRELER if 3.0 * n <= voltaj <= 4.35 * n]
    if not adaylar:
        raise ValueError(f"{voltaj} V hiçbir standart hücre sayısıyla tutarlı değil")
    return min(adaylar, key=lambda n: abs(n - voltaj / 3.95))


def _tahmini_pervane_kg(d_inc: float, kanat: int) -> float:
    """Pervane kütlesi tahmini: 0.012·(D/10")^2.2·(kanat/2) kg (depodaki 7"–15" kayıtlarla aynı mertebe)."""
    return round(0.012 * (d_inc / 10) ** 2.2 * kanat / 2, 4)


def _tahmini_esc_kg(i_max: float) -> float:
    """ESC kütlesi tahmini (tek motor payı): 5 g + 0.8 g/A × tablodaki en yüksek akım."""
    return round(0.005 + 0.0008 * i_max, 3)


def _tahmini_vida_mm(stator_cap_mm: int) -> float:
    for sinir, aralik in ((23, 16.0), (30, 19.0), (45, 25.0), (55, 30.0), (70, 35.0)):
        if stator_cap_mm <= sinir:
            return aralik
    return 50.0


def _model_kv(satirlar: list[str]) -> tuple[str | None, int | None]:
    """'Model  M4006 HighProt-330KV' veya 'XRotor-2807 1300KV Specification' satırından (model, KV)."""
    for s in satirlar:
        m = re.match(r"\s*Model\s+(.+?)\s*-\s*(\d+)\s*KV\b", s)
        if m:
            return m.group(1).strip(), int(m.group(2))
    for s in satirlar:
        m = re.match(r"\s*(.+?)\s+(\d+)\s*KV\s+Specification", s)
        if m:
            return re.sub(r"\s*-\s*", "-", m.group(1).strip()), int(m.group(2))
    return None, None


def _motor_kutle_g(satirlar: list[str]) -> float | None:
    """'Weight (with cable)  72 g' (aynı satır) veya 'Motor Weight' etiketinin altındaki satırdaki son 'NNg'."""
    for i, s in enumerate(satirlar):
        e = s.lower()
        if "weight" not in e or any(k in e for k in ("takeoff", "package", "propeller")):
            continue
        sonrasi = s[e.index("weight"):]
        m = re.search(r"(\d+(?:\.\d+)?)\s*g\b", sonrasi)
        if m:
            return float(m.group(1))
        for alt in satirlar[i + 1:i + 3]:
            bul = re.findall(r"(?<![\w.])(\d+(?:\.\d+)?)\s*g\b", alt)
            if bul:
                return float(bul[-1])
    return None


def _vida_mm(metin: str) -> float | None:
    m = re.search(r"Motor Mounting Dimensions\s+\d\s*[×xX*]\s*M\d\s*@\s*D\s*(\d+(?:\.\d+)?)", metin)
    if m:
        return float(m.group(1))
    m = re.search(r"[Φφ]\s*(\d+(?:\.\d+)?)\s*mm\s*-\s*\d\s*[*×xX]\s*M\d", metin)
    return float(m.group(1)) if m else None


def _baslik_sutunlari(satir: str) -> list[tuple[str, str]]:
    """Başlık satırından throttle sonrası sütunların (alan, birim) sırası."""
    k = satir.lower()
    bas = k.index("throttle")
    bulunan = []
    for anahtar, alan in _SUTUNLAR:
        i = k.find(anahtar, bas)
        if i >= 0 and alan not in (a for _, a, _ in bulunan):
            bm = re.match(r"[^(（\s]*\s*[(（]\s*([^)）]+?)\s*[)）]", satir[i:])
            bulunan.append((i, alan, bm.group(1) if bm else ""))
    return [(alan, birim) for _, alan, birim in sorted(bulunan)]


def _bloklar(satirlar: list[str]) -> list[dict]:
    """Yük tablosu blokları: {kv_basligi, pervane, voltaj, hucre, satirlar[]}."""
    bloklar: list[dict] = []
    son_kv = None
    blok = None
    for s in satirlar:
        mk = re.match(r"\s*(\d+)\s*KV\s*\+", s)
        if mk:
            son_kv = int(mk.group(1))
            continue
        k = s.lower()
        if "throttle" in k and "thrust" in k:
            blok = {"kv": son_kv, "sutunlar": _baslik_sutunlari(s), "pervane": None, "voltaj": None,
                    "hucre": None, "satirlar": []}
            bloklar.append(blok)
            continue
        if blok is None:
            continue
        if "above data" in k or "以上数据" in s:
            blok = None
            continue
        mg = re.search(r"(?<![\d.])(\d{1,3})%\s+(.*)$", s)
        oncesi = s[:mg.start()] if mg else s
        if blok["voltaj"] is None and (mv := re.search(r"(?<![\w.])(\d+(?:\.\d+)?)\s*V\b", oncesi)):
            blok["voltaj"] = float(mv.group(1))
        if blok["hucre"] is None and (mh := re.search(r"\(\s*(\d+)\s*S\s*LI-?PO\s*\)", oncesi, re.IGNORECASE)):
            blok["hucre"] = int(mh.group(1))
        if blok["pervane"] is None and not mg and (mp := _PERVANE.search(s)):
            blok["pervane"] = mp.group(0)
        if mg:
            degerler = []
            for tok in mg.group(2).split():
                if not _SAYI.fullmatch(tok):
                    break
                degerler.append(float(tok))
            if len(degerler) < len(blok["sutunlar"]) - 1:  # son sütun (süre/sıcaklık) boş olabilir
                continue
            r = {"gaz": int(mg.group(1))}
            for (alan, birim), v in zip(blok["sutunlar"], degerler):
                r[alan] = (v, birim)
            blok["satirlar"].append(r)
    return [b for b in bloklar if b["satirlar"]]


def _kayit(blok: dict, model: str, kv: int, kutle_g: float, vida: float | None, kaynak_url: str,
           ham_ad: str) -> dict:
    if blok["pervane"] is None:
        raise ValueError("blokta pervane adı yok")
    d, p, kanat, pervane_ad = pervane_coz(blok["pervane"])
    if blok["voltaj"] is None:
        raise ValueError("blokta voltaj yok")
    n = blok["hucre"] or hucre_say(blok["voltaj"])
    m_slug = re.sub(r"[^a-z0-9]", "", model.lower())
    kimlik = f"hobbywing_{m_slug}_{kv}kv_{pervane_ad}_{n}s"
    satirlar = []
    for r in blok["satirlar"]:
        if "rpm" not in r or "itki" not in r:
            raise ValueError("tabloda devir veya itki sütunu yok")
        s = {"gaz": r["gaz"], "rpm": int(r["rpm"][0]) if r["rpm"][0].is_integer() else r["rpm"][0],
             "itki_g": round(itki_g(*r["itki"]), 2), "voltaj_v": blok["voltaj"],
             "akim_a": r["akim"][0] if "akim" in r else None}
        if "tork" in r:
            s["tork_nm"] = round(tork_nm(*r["tork"]), 5)
        satirlar.append(s)
    tahmini, notlar = ["pervane_kutle_kg"], []
    torklu = [s for s in satirlar if "tork_nm" in s]
    if torklu:
        tutarsiz = [s for s in torklu if s["akim_a"] and s["tork_nm"] * s["rpm"] * 2 * math.pi / 60
                    > TAM_GAZ_TOLERANS * s["voltaj_v"] * s["akim_a"]]
        if tutarsiz:
            for s in satirlar:
                s.pop("tork_nm", None)
            notlar.append(f"tork sütunu kullanılmadı: {len(tutarsiz)}/{len(satirlar)} satırda τ·ω > V·I "
                          "(mekanik güç elektrik gücünü aşıyor, fiziksel tutarsız)")
    if satirlar[-1]["gaz"] != 100:
        tahmini.append("omega_max_rad_s")
        notlar.append("tabloda %100 gaz satırı yok; ω_max tablodaki en yüksek rpm")
    if vida is None:
        sm = re.search(r"(\d{2})\d{1,2}", model)
        vida = _tahmini_vida_mm(int(sm.group(1)) if sm else 40)
        tahmini.append("motor_vida_araligi_mm")
    i_max = max((s["akim_a"] or 0) for s in satirlar)
    kaynak = (f"{kaynak_url} (Hobbywing {model} {kv}KV + {blok['pervane']}, {blok['voltaj']:g} V {n}S; motor "
              f"{kutle_g:g} g; itki tablosu PDF'ten pdftotext ile, ham metin veri/ham/kaynak/hobbywing/{ham_ad}). "
              f"Erişim {ERISIM}.")
    if notlar:
        kaynak += " Not: " + "; ".join(notlar) + "."
    return {
        "id": kimlik,
        "motor_id": f"hobbywing_{m_slug}_kv{kv}",
        "pervane_inc": d,
        "pervane_adim_inc": p,
        "pervane_kanat": kanat,
        "hucre": f"{n}S",
        "motor_kutle_kg": round(kutle_g / 1000, 5),
        "pervane_kutle_kg": _tahmini_pervane_kg(d, kanat),
        "esc_kutle_kg": _tahmini_esc_kg(i_max),
        "motor_vida_araligi_mm": vida,
        "tahmini_alanlar": tahmini,
        "kaynak": kaynak,
        "satirlar": satirlar,
    }


def ayristir_ayrintili(yol: Path, kaynak_url: str) -> tuple[list[dict], list[tuple[str, str]]]:
    """(kayıtlar, reddedilenler[(blok adı, neden)])."""
    yol = Path(yol)
    metin = yol.read_text(encoding="utf-8")
    satirlar = [s for s in metin.splitlines() if not s.startswith("#")]
    model, kv_spec = _model_kv(satirlar)
    kutle = _motor_kutle_g(satirlar)
    vida = _vida_mm(metin)
    kayitlar, red = [], []
    for b in _bloklar(satirlar):
        kv = b["kv"] or kv_spec
        ad = f"{model} {kv}KV + {b['pervane']}"
        try:
            if model is None or kv is None:
                raise ValueError("motor modeli/KV bulunamadı")
            if kutle is None:
                raise ValueError("motor kütlesi bulunamadı")
            kayitlar.append(_kayit(b, model, kv, kutle, vida, kaynak_url, yol.name))
        except ValueError as e:
            red.append((ad, str(e)))
    return kayitlar, red


def ayristir(yol: Path, kaynak_url: str) -> list[dict]:
    """Hobbywing PDF metin kopyasından `veri/ham/<id>.json` biçiminde sözlükler (bkz. dronev/katsayi.py)."""
    return ayristir_ayrintili(yol, kaynak_url)[0]


def kaynak_dosyasi_olustur(pdf_metinleri: list[tuple[str, str]]) -> str:
    """[(url, pdftotext -layout metni), ...] -> ham dosya. İlk URL test tablosunun PDF'idir."""
    if not pdf_metinleri:
        raise ValueError("en az bir PDF metni gerekli")
    satirlar = [f"# kaynak: {pdf_metinleri[0][0]}"]
    satirlar += [f"# kaynak-ek: {u}" for u, _ in pdf_metinleri[1:]]
    satirlar.append(f"# erişim {ERISIM}; pdftotext -layout (poppler 24.02) çıktısı, değiştirilmeden")
    for u, t in pdf_metinleri:
        satirlar.append(f"# --- pdf: {u} ---")
        satirlar.append(t.rstrip("\n\f"))
    return "\n".join(satirlar) + "\n"


def kaynak_url_oku(yol: Path) -> str:
    """Ham dosyanın ilk satırındaki kaynak URL'si."""
    ilk = Path(yol).read_text(encoding="utf-8").splitlines()[0]
    m = re.search(r"kaynak:\s*(\S+)", ilk)
    if not m:
        raise ValueError(f"{yol}: ilk satırda kaynak URL'si yok")
    return m.group(1)


def tumunu_ayristir(dizin: Path) -> list[dict]:
    """Dizindeki tüm Hobbywing ham dosyaları (dosya adı sırasıyla)."""
    kayitlar = []
    for yol in sorted(Path(dizin).glob("*.txt")):
        kayitlar.extend(ayristir(yol, kaynak_url_oku(yol)))
    return kayitlar
