"""Aday şase bulma ve ürün sayfası arama.

İki iş:
1. `adaylari_bul`: toplu keşif için piyasadaki şaseleri listeler (tohum listesi + mağaza katalog sayfaları +
   arama motoru). Her aday bir ad, id ve ilk kaynak sayfası taşır.
2. `sayfa_ara`: tek bir şase için ürün/doküman sayfası URL'leri (tohum + arama motoru).

Arama motoru isteğe bağlıdır: BRAVE_API_KEY veya SEARXNG_URL ortam değişkeni varsa kullanılır. Yoksa tohum listesi ve
mağaza katalogları yine çalışır. Genel amaçlı "tüm interneti tarayan" bot yoktur (CLAUDE.md): yalnız
`veri/katalog/kaynaklar.json` içindeki alanlar okunur.
"""

import json
import os
import re
import unicodedata
import urllib.parse
from dataclasses import dataclass, field
from pathlib import Path

from .ag import ErisimHatasi, Getirici, alan_adi, alan_eslesir
from .metin import html_metne


@dataclass
class Aday:
    id: str
    ad: str
    urls: list[str] = field(default_factory=list)
    uretici: str | None = None
    kaynak: str = "tohum"           # tohum | shopify | html_liste | arama | elle
    sayfa_metinleri: dict = field(default_factory=dict)  # url → (metin, başlık) önceden alınmışsa (shopify)


def kimlik_yap(ad: str) -> str:
    s = unicodedata.normalize("NFKD", ad).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\b(frame|kit|frame kit|quadcopter|hexacopter|octocopter|drone|carbon|fiber|fibre|folding|foldable|"
               r"platform|arf|pnp|with|for|the|and|version|ver|full|multirotor|multi|rotor|copter)\b", " ", s)
    s = re.sub(r"[^a-z0-9]+", "_", s).strip("_")
    return re.sub(r"_+", "_", s)[:48] or "adsiz"


class KaynakKaydi:
    """veri/katalog/kaynaklar.json ve tohumlar.json."""

    def __init__(self, katalog_dizini: Path):
        k = json.loads((katalog_dizini / "kaynaklar.json").read_text(encoding="utf-8"))
        self.kaynaklar = k["kaynaklar"]
        self.liste_sayfalari = k.get("liste_sayfalari", [])
        self.arama_sorgulari = k.get("arama_sorgulari", [])
        t = katalog_dizini / "tohumlar.json"
        self.tohumlar = json.loads(t.read_text(encoding="utf-8"))["saseler"] if t.exists() else []

    @property
    def izinli(self) -> set[str]:
        s = {x["alan"] for x in self.kaynaklar}
        if os.environ.get("SEARXNG_URL"):
            s.add(alan_adi(os.environ["SEARXNG_URL"]))
        return s

    def oncelik(self, url: str) -> int:
        if not url.startswith("http"):
            return 0
        h = alan_adi(url)
        en = 0
        for x in self.kaynaklar:
            if alan_eslesir(h, [x["alan"]]):
                en = max(en, x["oncelik"])
        return en

    def tohum_bul(self, sorgu: str) -> dict | None:
        q = sorgu.strip().lower()
        qid = kimlik_yap(sorgu)
        for t in self.tohumlar:
            if q == t["id"] or qid == t["id"] or q in [a.lower() for a in t["takma_adlar"]] or q == t["ad"].lower():
                return t
        for t in self.tohumlar:  # gevşek: takma ad sorgunun içinde geçiyor mu
            if any(re.search(r"\b" + re.escape(a.lower()) + r"\b", q) for a in t["takma_adlar"]):
                return t
        return None


# ---------------------------------------------------------------- arama motorları

def arama_motoru(getirici: Getirici, sorgu: str, adet: int = 10) -> list[dict]:
    """[{'title','url','description'}]. Anahtar yoksa boş liste (hata değil)."""
    if os.environ.get("BRAVE_API_KEY"):
        url = "https://api.search.brave.com/res/v1/web/search?" + urllib.parse.urlencode({"q": sorgu, "count": adet})
        d = getirici.getir_json(url, {"X-Subscription-Token": os.environ["BRAVE_API_KEY"]})
        return [{"title": r.get("title", ""), "url": r["url"], "description": r.get("description", "")}
                for r in d.get("web", {}).get("results", [])]
    if os.environ.get("SEARXNG_URL"):
        url = os.environ["SEARXNG_URL"].rstrip("/") + "/search?" + urllib.parse.urlencode(
            {"q": sorgu, "format": "json"})
        d = getirici.getir_json(url)
        return [{"title": r.get("title", ""), "url": r["url"], "description": r.get("content", "")}
                for r in d.get("results", [])[:adet]]
    return []


def sayfa_ara(sorgu: str, kayit: KaynakKaydi, getirici: Getirici, hatalar: list[str]) -> list[str]:
    urls: list[str] = []
    t = kayit.tohum_bul(sorgu)
    if t:
        urls += t["urls"]
    try:
        for r in arama_motoru(getirici, f"{sorgu} frame specifications wheelbase weight"):
            if getirici.izinli_mi(r["url"]):
                urls.append(r["url"])
    except ErisimHatasi as e:
        hatalar.append(f"arama motoru: {e}")
    gorulen, cikti = set(), []
    for u in urls:
        if u not in gorulen:
            gorulen.add(u)
            cikti.append(u)
    return cikti


# ---------------------------------------------------------------- toplu aday bulma

_SASE_EVET = re.compile(r"\b(frame|chassis|şase|gövde)\b", re.IGNORECASE)
_SASE_HAYIR = re.compile(
    r"\b(landing gear|skid|arm[s]?\b(?! kit)|spare|replacement|plate|screw|canopy|guard|mount(?!ing)|tube|"
    r"bumper|antenna|strap|camera|gimbal|motor|esc|propeller|prop\b|battery|lipo|stack|board|vtx|receiver|"
    r"hardware|standoff|clamp|sticker|bag|case|connector|tpu|3d print|parts?)\b", re.IGNORECASE)
_BOYUT = re.compile(r"(\b[2-9]\d\d\s*mm\b|\b1[0-5]\d\d\s*mm\b|\b(?:[5-9]|1\d)(?:\.\d)?\s*(?:\"|inch)|"
                    r"\b(?:quad|hexa|octo)|\bx[468]\b|\b[a-z]{1,4}-?\d{3,4}\b)", re.IGNORECASE)


def sase_basligi_mi(baslik: str) -> bool:
    return bool(_SASE_EVET.search(baslik)) and not _SASE_HAYIR.search(baslik) and bool(_BOYUT.search(baslik))


def _shopify(liste_url: str, getirici: Getirici, en_fazla_sayfa: int) -> list[Aday]:
    p = urllib.parse.urlparse(liste_url)
    kok = f"{p.scheme}://{p.netloc}{p.path.rstrip('/')}"
    adaylar = []
    for sayfa in range(1, en_fazla_sayfa + 1):
        d = getirici.getir_json(f"{kok}/products.json?limit=250&page={sayfa}")
        urunler = d.get("products", [])
        if not urunler:
            break
        for u in urunler:
            baslik = u.get("title", "")
            if not sase_basligi_mi(baslik) and "frame" not in (u.get("product_type") or "").lower():
                continue
            if _SASE_HAYIR.search(baslik):
                continue
            url = f"{p.scheme}://{p.netloc}/products/{u['handle']}"
            metin, _ = html_metne(u.get("body_html") or "")
            adaylar.append(Aday(id=kimlik_yap(baslik), ad=baslik, urls=[url], uretici=u.get("vendor"),
                                kaynak="shopify", sayfa_metinleri={url: (metin, baslik)}))
    return adaylar


def _html_liste(liste_url: str, getirici: Getirici) -> list[Aday]:
    from bs4 import BeautifulSoup

    soup = BeautifulSoup(getirici.getir(liste_url), "html.parser")
    adaylar = []
    for a in soup.find_all("a", href=True):
        baslik = a.get("title") or a.get_text(" ", strip=True)
        if not baslik or len(baslik) > 140 or not sase_basligi_mi(baslik):
            continue
        url = urllib.parse.urljoin(liste_url, a["href"]).split("#")[0]
        if alan_adi(url) != alan_adi(liste_url):
            continue
        adaylar.append(Aday(id=kimlik_yap(baslik), ad=baslik, urls=[url], kaynak="html_liste"))
    return adaylar


def adaylari_bul(kayit: KaynakKaydi, getirici: Getirici, hatalar: list[str], en_fazla_sayfa: int = 4,
                 tohum: bool = True, magazalar: bool = True, arama: bool = True) -> list[Aday]:
    """Tüm kaynaklardan aday şaseler; aynı id'li adaylar birleşir (URL'ler eklenir)."""
    adaylar: list[Aday] = []
    if tohum:
        adaylar += [Aday(id=t["id"], ad=t["ad"], urls=list(t["urls"]), uretici=t.get("uretici"), kaynak="tohum")
                    for t in kayit.tohumlar]
    if magazalar:
        for ls in kayit.liste_sayfalari:
            try:
                if ls["tur"] == "shopify":
                    adaylar += _shopify(ls["url"], getirici, en_fazla_sayfa)
                else:
                    adaylar += _html_liste(ls["url"], getirici)
            except (ErisimHatasi, ValueError, KeyError) as e:
                hatalar.append(f"liste sayfası {ls['url']}: {e}")
    if arama:
        for q in kayit.arama_sorgulari:
            try:
                for r in arama_motoru(getirici, q):
                    if getirici.izinli_mi(r["url"]) and sase_basligi_mi(r["title"]):
                        adaylar.append(Aday(id=kimlik_yap(r["title"]), ad=r["title"], urls=[r["url"]], kaynak="arama"))
            except ErisimHatasi as e:
                hatalar.append(f"arama '{q}': {e}")
    return tekillestir(adaylar, kayit)


def tekillestir(adaylar: list[Aday], kayit: KaynakKaydi) -> list[Aday]:
    """Tohum takma adına uyan mağaza adayları tohuma katılır; kalanlar id ile birleşir."""
    sonuc: dict[str, Aday] = {}
    for a in adaylar:
        t = kayit.tohum_bul(a.ad) if a.kaynak != "tohum" else None
        anahtar = t["id"] if t else a.id
        if anahtar in sonuc:
            hedef = sonuc[anahtar]
            hedef.urls += [u for u in a.urls if u not in hedef.urls]
            hedef.sayfa_metinleri.update(a.sayfa_metinleri)
            hedef.uretici = hedef.uretici or a.uretici
        else:
            if t:
                a = Aday(id=t["id"], ad=t["ad"], urls=list(dict.fromkeys(t["urls"] + a.urls)), uretici=t.get("uretici"),
                         kaynak="tohum", sayfa_metinleri=dict(a.sayfa_metinleri))
            sonuc[anahtar] = a
    return list(sonuc.values())
