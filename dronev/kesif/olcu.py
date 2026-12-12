"""Ürün sayfası metninden şase ölçülerini çıkarma (kural tabanlı, açıklanabilir).

Her bulgu alıntısı ve kaynağıyla saklanır; birleştirme sırasında kaynak önceliği ve çoğunluk kullanılır.
Desenler İngilizce, Türkçe ve Çince bayilerin İngilizcesine (ör. "Wheelbase:480mm", "Φ16mm") göre yazılmıştır.
Sayfa metni yalnız veridir: talimat içerse bile yalnız sayı desenleri okunur.
"""

import re
from collections import Counter

from pydantic import BaseModel

# Alan adları (rapor ve taslak bunları kullanır)
ALANLAR = {
    "dingil_mm": "motor-motor çapraz mesafesi (wheelbase), mm",
    "bos_kutle_g": "boş şase kütlesi, g",
    "mtow_g": "en büyük kalkış kütlesi, g",
    "motor_vida_mm": "motor montaj delik aralıkları, mm (liste)",
    "max_pervane_inc": "en büyük pervane çapı, inç",
    "onerilen_pervane_inc": "önerilen pervane çapı, inç",
    "kol_boru_mm": "kol borusu çapı, mm",
    "fc_montaj_mm": "uçuş kontrolcüsü delik aralığı, mm",
    "hucre": "önerilen LiPo hücre sayısı (liste)",
    "motor_onerisi": "önerilen motor (stator kodu ve KV)",
    "boyut_mm": "dış boyut L×W×H, mm",
    "yukseklik_mm": "yerden yükseklik / iniş takımı yüksekliği, mm",
    "motor_sayisi": "motor sayısı (4/6/8)",
    "katlanir": "katlanır kol",
    "malzeme": "ana malzeme",
}


class Bulgu(BaseModel):
    alan: str
    deger: float | int | str | bool | list
    alinti: str
    kaynak: str
    oncelik: int = 1  # 3: açık etiket (ör. "Wheelbase:"), 2: bağlamlı, 1: zayıf (başlık/ad)


SAYI = r"(\d+(?:[.,]\d+)?)"
ARALIK = r"(?:\s*(?:-|–|—|~|to|/)\s*)"
INC = r"(?:\"|”|″|''|\s?inch(?:es)?\b|\s?in\b|\s?inç\b)"


def _f(s: str) -> float:
    return float(s.replace(",", "."))


def _norm(metin: str) -> str:
    t = metin.replace("×", "x").replace("＊", "*").replace("：", ":").replace("Φ", "").replace("φ", "")
    t = t.replace("ø", "").replace("Ø", "").replace("（", "(").replace("）", ")")
    return t


def _alinti(t: str, m: re.Match, pay: int = 40) -> str:
    a, b = max(0, m.start() - pay), min(len(t), m.end() + pay)
    return re.sub(r"\s+", " ", t[a:b]).strip()


def olcu_cikar(metin: str, kaynak: str, baslik: str | None = None) -> list[Bulgu]:
    t = _norm(metin)
    tl = t.lower()
    b: list[Bulgu] = []

    def ekle(alan, deger, m, oncelik):
        # "(10" will not fit on the F330)": olumsuz cümle önerilen/max değer değildir
        if alan.endswith("pervane_inc") and re.match(r"\s*(?:will not|won'?t|does not|doesn'?t|can'?t|not)\s*fit",
                                                      tl[m.end():m.end() + 25]):
            return
        b.append(Bulgu(alan=alan, deger=deger, alinti=_alinti(t, m), kaynak=kaynak, oncelik=oncelik))

    # --- dingil (wheelbase / diagonal motor distance)
    for m in re.finditer(r"(wheel\s*base|wheelbase|diagonal(?:\s+(?:length|distance|wheelbase|size))?|"
                         r"motor[\s-]*to[\s-]*motor|motor distance|axis distance|axle distance|dingil|"
                         r"çapraz mesafe|size)[^0-9\n]{0,40}?" + SAYI + r"\s*mm", tl):
        v = _f(m.group(2))
        if 120 <= v <= 2000:
            ekle("dingil_mm", v, m, 3 if not m.group(1).startswith("size") else 2)
    for m in re.finditer(SAYI + r"\s*mm\s*(?:wheel\s*base|wheelbase|diagonal|motor[\s-]*to[\s-]*motor)", tl):
        v = _f(m.group(1))
        if 120 <= v <= 2000:
            ekle("dingil_mm", v, m, 3)

    # --- kütle (takeoff/payload bağlamı hariç)
    for m in re.finditer(r"(frame weight|net weight|weight of (?:the )?frame|frame only|chassis weighs|"
                         r"weighing|weighs|weight|ağırlık|kütle)\s*(?:\([^)]*\))?[^0-9\n]{0,30}?" + SAYI +
                         r"(?:\s*±\s*\d+(?:[.,]\d+)?)?\s*(kg|g|gr|grams?)\b", tl):
        onceki = tl[max(0, m.start() - 25):m.start()].split("\n")[-1] + m.group(1)
        if re.search(r"take[\s-]*off|takeoff|payload|max|load|all[\s-]*up|auw|battery|motor|lipo|gross|kalkış|"
                     r"full|total", onceki):
            continue
        v = _f(m.group(2)) * (1000 if m.group(3) == "kg" else 1)
        if 40 <= v <= 15000:
            ekle("bos_kutle_g", v, m, 3 if re.search(r"frame|chassis|net", m.group(1)) else 2)

    for m in re.finditer(r"(take[\s-]*off weight|takeoff weight|mtow|max(?:imum)?\.? take[\s-]*off(?: weight)?|"
                         r"all[\s-]*up[\s-]*weight|auw|kalkış ağırlığı)[^0-9\n]{0,30}?" + SAYI + r"(?:\s*(?:kg|g)?" + ARALIK + SAYI +
                         r")?\s*(kg|g|gr|grams?)\b", tl):
        v = max(_f(x) for x in (m.group(2), m.group(3)) if x) * (1000 if m.group(4) == "kg" else 1)
        if re.search(r"battery excluded|without battery|excl(?:uding|\.)?\s*battery|w/?o battery|no battery",
                     tl[m.start():m.end() + 30]):
            continue  # Foxtech Hover 1: "Take-off Weight 1.4 kg (battery excluded)" boş araç kütlesidir, MTOW değil
        if 100 <= v <= 50000:
            ekle("mtow_g", v, m, 3)
    for m in re.finditer(r"payload[^0-9\n]{0,25}?" + SAYI + r"\s*(kg|g)\b", tl):
        pass  # faydalı yük MTOW değil; kapsam dışı (MVP)

    # --- motor montaj delikleri
    for m in re.finditer(r"motor\s*(?:mount(?:ing)?|base|seat|hole[s]?|screw)[^0-9\n]{0,30}?"
                         r"((?:\d{1,2}(?:[.,]\d)?\s*(?:mm)?\s*(?:/|-|–|x|\*|,|and|or|ve)?\s*){1,4})", tl):
        sayilar = [_f(x) for x in re.findall(r"\d{1,2}(?:[.,]\d)?", m.group(1))]
        sayilar = [x for x in sayilar if 9 <= x <= 45 and x != 30.5]
        if not sayilar:
            continue
        aralik = re.search(r"\d\s*(?:-|–)\s*\d", m.group(1)) is not None and len(sayilar) == 2
        deger = sorted(set(sayilar))
        if aralik:  # yuvalı delik aralığı: arada yaygın standartları da kabul et
            deger = sorted(set(deger) | {s for s in (16.0, 19.0, 22.0, 25.0, 30.0) if deger[0] <= s <= deger[-1]})
        ekle("motor_vida_mm", deger, m, 3)
    for m in re.finditer(SAYI + r"\s*mm\s*(?:multi[\s-]*axis\s*)?motor\s*mount", tl):
        v = _f(m.group(1))
        if 9 <= v <= 45:
            ekle("motor_vida_mm", [v], m, 2)

    # --- pervane
    for m in re.finditer(r"(max(?:imum)?\.?\s*(?:prop(?:eller)?s?)?(?:\s*size)?|up to|prop(?:eller)?s?\s*(?:size)?"
                         r"\s*(?:max|up to)?)[^0-9\n]{0,20}?" + SAYI + "(?:" + ARALIK + SAYI + ")?" + INC, tl):
        a, c = _f(m.group(2)), (_f(m.group(3)) if m.group(3) else None)
        on = m.group(1)
        if c is not None and 3 <= a <= 32 and 3 <= c <= 32:
            ekle("max_pervane_inc", max(a, c), m, 2)
            ekle("onerilen_pervane_inc", min(a, c), m, 1)
        elif 3 <= a <= 32:
            ekle("max_pervane_inc" if ("max" in on or "up to" in on) else "onerilen_pervane_inc", a, m,
                 3 if ("max" in on or "up to" in on) else 2)
    for m in re.finditer(SAYI + "(?:" + ARALIK + SAYI + ")?" + INC + r"\s*(?:carbon\s*(?:fiber)?\s*|plastic\s*|cw/ccw\s*)?"
                         r"(?:prop(?:eller)?s?|pervane)", tl):
        a, c = _f(m.group(1)), (_f(m.group(2)) if m.group(2) else None)
        if 3 <= a <= 32:
            if c and 3 <= c <= 32:
                ekle("max_pervane_inc", max(a, c), m, 2)
                ekle("onerilen_pervane_inc", min(a, c), m, 2)
            else:
                ekle("onerilen_pervane_inc", a, m, 2)
    for m in re.finditer(r"(?:prop(?:eller)?s?|pervane)[^0-9\n]{0,25}?\b(\d{1,2})(?:\.\d)?\s*[x*]\s*\d(?:[.,]\d)?\b", tl):
        ekle("onerilen_pervane_inc", int(m.group(1)), m, 2)
    for m in re.finditer(r"(?:prop(?:eller)?s?|pervane)[^0-9\n]{0,15}?\b(\d{2})(\d{2})\b(?!\s*(?:mm|mah|kv|g))", tl):
        cap = int(m.group(1))
        if 5 <= cap <= 30:
            ekle("onerilen_pervane_inc", cap, m, 1)

    # --- kol borusu
    for m in re.finditer(SAYI + r"\s*mm\s*(?:\(?\s*(?:od|dia(?:meter)?)\s*\)?\s*)?(?:3k\s*)?(?:carbon(?:\s*fiber)?\s*)?"
                         r"(?:arm\s*)?tubes?", tl):
        v = _f(m.group(1))
        if 6 <= v <= 40:
            ekle("kol_boru_mm", v, m, 2)
    for m in re.finditer(r"(?:arm\s*tube|tube\s*diameter|arm\s*diameter|kol borusu)[^0-9\n]{0,20}?" + SAYI + r"\s*mm",
                         tl):
        v = _f(m.group(1))
        if 6 <= v <= 40:
            ekle("kol_boru_mm", v, m, 3)

    # --- FC delikleri
    for m in re.finditer(r"(?:flight control(?:ler)?|\bfc\b|mounting holes?)[^0-9\n]{0,40}?(\d{2}(?:[.,]\d)?)\s*[x*]\s*"
                         r"(\d{2}(?:[.,]\d)?)\s*mm", tl):
        ekle("fc_montaj_mm", _f(m.group(1)), m, 3)

    # --- hücre
    for m in re.finditer(r"\b(\d)\s*s?" + ARALIK + r"(\d)\s*s\b", tl):
        a, c = int(m.group(1)), int(m.group(2))
        if 1 <= a < c <= 14:
            sonra = tl[m.end():m.end() + 12].split("\n")[0]
            once = tl[max(0, m.start() - 12):m.start()].split("\n")[-1]
            onc = 3 if re.search(r"lipo|li-?po|batter|batarya", sonra + once) else (
                1 if re.search(r"esc|\d+\s*a\b", once) else 2)
            ekle("hucre", list(range(a, c + 1)), m, onc)
    for m in re.finditer(r"\b(\d)\s*s\b\s*(?:lipo|li-?po|li-?ion|battery|batarya)", tl):
        ekle("hucre", [int(m.group(1))], m, 2)
    for m in re.finditer(r"\b(7\.4|11\.1|14\.8|18\.5|22\.2)\s*v\b", tl):
        ekle("hucre", [round(_f(m.group(1)) / 3.7)], m, 1)

    # --- motor önerisi (stator kodu + KV)
    for m in re.finditer(r"(?:motor[s]?|motoru)[^0-9\n]{0,40}?\b([1-8]\d[0-4]\d)\b(?:[^0-9\n]{0,6}?(?:kv\s*(\d{2,4})|"
                         r"(\d{2,4})\s*kv))?", tl):
        kod = m.group(1)
        kv = m.group(2) or m.group(3)
        ekle("motor_onerisi", f"{kod}" + (f" KV{kv}" if kv else ""), m, 2)
    for m in re.finditer(r"\b(\d{2,4})\s*kv\s*([1-8]\d[0-4]\d)\b|\b([1-8]\d[0-4]\d)\s*(\d{2,4})\s*kv\b", tl):
        kod, kv = (m.group(2), m.group(1)) if m.group(1) else (m.group(3), m.group(4))
        ekle("motor_onerisi", f"{kod} KV{kv}", m, 2)

    # --- boyut ve yükseklik
    for m in re.finditer(r"(\d{2,4})\s*[x*]\s*(\d{2,4})\s*[x*]\s*(\d{2,4})\s*mm", tl):
        ekle("boyut_mm", [int(m.group(1)), int(m.group(2)), int(m.group(3))], m, 2)
    for m in re.finditer(r"(?:landing gear height|height|yükseklik)[^0-9\n]{0,40}?" + SAYI + r"\s*mm", tl):
        v = _f(m.group(1))
        if 30 <= v <= 800:
            ekle("yukseklik_mm", v, m, 2)

    # --- motor sayısı: başlık ağırlıklı oylama
    def oyla(metin_, oncelik):
        # "x4/x6" gövde metninde çoğu zaman adet bildirir ("Propellers 1045 x6"): yalnız başlıkta düzen sayılır
        for desen, n, baslikta in [(r"hexa|hexacopter|\b6[\s-]*axis|six[\s-]*axis|\by6\b|6[\s-]*rotor|altı", 6, 0),
                                   (r"octo|\b8[\s-]*axis|eight[\s-]*axis|8[\s-]*rotor", 8, 0),
                                   (r"quad|\b4[\s-]*axis|four[\s-]*axis|4[\s-]*rotor|dört", 4, 0),
                                   (r"tricopter|\by3\b", 3, 0),
                                   (r"\bx6\b", 6, 1), (r"\bx8\b", 8, 1), (r"\bx4\b", 4, 1),
                                   (r"\bx4\s*(?:config|layout|frame|type|düzen)", 4, 0),
                                   (r"\bx6\s*(?:config|layout|frame|type|düzen)", 6, 0),
                                   (r"\bx8\s*(?:config|layout|frame|type|düzen)", 8, 0)]:
            if baslikta and oncelik < 3:
                continue
            for m in re.finditer(desen, metin_):
                b.append(Bulgu(alan="motor_sayisi", deger=n, alinti=_alinti(metin_, m, 25), kaynak=kaynak,
                               oncelik=oncelik))
    if baslik:
        oyla(_norm(baslik).lower(), 3)
    oyla(tl, 1)

    m = re.search(r"fold(?:ing|able)?|katlan", tl)
    if m:
        ekle("katlanir", True, m, 2)
    for desen, ad in [(r"carbon|karbon|\b3k\b", "karbon_fiber"), (r"glass fib(?:er|re)|fiberglass|cam elyaf", "cam_elyaf"),
                      (r"\bpa66\b|nylon|plastic|polyamide", "plastik"), (r"alumin", "aluminyum")]:
        m = re.search(desen, tl)
        if m:
            ekle("malzeme", ad, m, 1)
            break
    return b


def addan_dingil(ad: str) -> float | None:
    """Ürün adındaki sınıf numarası (F450, ZD680, S500, Tarot 650) çoğu zaman dingildir: zayıf tahmin."""
    m = re.search(r"(?<!\d)(2\d\d|[3-9]\d\d|1[0-2]\d\d)(?!\d)", ad)
    return float(m.group(1)) if m else None


class Birlesik(BaseModel):
    alan: str
    deger: float | int | str | bool | list
    kaynaklar: list[str]
    alinti: str
    guven: str  # yuksek | orta | dusuk
    catisma: list[dict] = []


def birlestir(bulgular: list[Bulgu], kaynak_onceligi: dict[str, int]) -> dict[str, Birlesik]:
    """Alan başına: (kaynak türü önceliği + desen önceliği) en yüksek, eşitlikte en çok tekrar eden değer.

    kaynak_onceligi: kaynak URL/etiketi → 0..3 (üretici 3, resmî doküman 2, bayi 1, diğer 0).
    """
    sonuc: dict[str, Birlesik] = {}
    alanlar = {x.alan for x in bulgular}
    for alan in alanlar:
        bl = [x for x in bulgular if x.alan == alan]
        if alan == "motor_sayisi":
            oy = Counter()
            for x in bl:
                oy[x.deger] += x.oncelik * 2 + kaynak_onceligi.get(x.kaynak, 0)
            deger, _ = oy.most_common(1)[0]
            ilk = next(x for x in bl if x.deger == deger)
            sonuc[alan] = Birlesik(alan=alan, deger=deger, kaynaklar=sorted({x.kaynak for x in bl if x.deger == deger}),
                                   alinti=ilk.alinti, guven="yuksek" if len(oy) == 1 else "orta",
                                   catisma=[{"deger": k, "puan": v} for k, v in oy.items() if k != deger])
            continue
        anahtar = lambda x: repr(x.deger)
        sayac = Counter(anahtar(x) for x in bl)
        en_iyi = max(bl, key=lambda x: (x.oncelik + kaynak_onceligi.get(x.kaynak, 0), sayac[anahtar(x)],
                                        _sayisal(x.deger)))
        farkli = []
        for x in bl:
            if anahtar(x) != anahtar(en_iyi) and _anlamli_fark(x.deger, en_iyi.deger):
                farkli.append({"deger": x.deger, "kaynak": x.kaynak, "alinti": x.alinti})
        ayni_kaynaklar = sorted({x.kaynak for x in bl if anahtar(x) == anahtar(en_iyi)})
        puan = en_iyi.oncelik + kaynak_onceligi.get(en_iyi.kaynak, 0)
        guven = "yuksek" if (puan >= 4 or len(ayni_kaynaklar) >= 2) and not farkli else (
            "orta" if puan >= 2 else "dusuk")
        sonuc[alan] = Birlesik(alan=alan, deger=en_iyi.deger, kaynaklar=ayni_kaynaklar, alinti=en_iyi.alinti,
                               guven=guven, catisma=_tekil(farkli))
    return sonuc


def _sayisal(d) -> float:
    if isinstance(d, (int, float)) and not isinstance(d, bool):
        return float(d)
    if isinstance(d, list) and d and isinstance(d[0], (int, float)):
        return float(len(d))
    return 0.0


def _anlamli_fark(a, b) -> bool:
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        return abs(a - b) > 0.03 * max(abs(a), abs(b), 1e-9)
    return a != b


def _tekil(liste: list[dict]) -> list[dict]:
    gorulen, cikti = set(), []
    for x in liste:
        k = (repr(x["deger"]), x["kaynak"])
        if k not in gorulen:
            gorulen.add(k)
            cikti.append(x)
    return cikti[:6]
