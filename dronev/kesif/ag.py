"""Ağ erişimi: izinli alan adı listesi (K20), robots.txt, hız sınırı ve disk önbelleği.

Önbellek sayesinde aynı keşif çevrimdışı tekrar edilebilir (`--cevrimdisi`), testler ağsız çalışır.
Ajan (Claude Code) ağa çıkamayan ortamda sayfayı kendi araçlarıyla okuyup `onbellege_yaz` ile buraya koyabilir.
"""

import hashlib
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from dataclasses import dataclass, field
from pathlib import Path

KULLANICI_AJANI = "dronev-kesif/0.1 (+https://github.com/SeSTa54/drone-v)"
VARSAYILAN_ONBELLEK = Path(os.environ.get("DRONEV_ONBELLEK", "~/.cache/dronev/kesif")).expanduser()


class ErisimHatasi(Exception):
    pass


def alan_adi(url: str) -> str:
    h = urllib.parse.urlparse(url).hostname or ""
    return h.removeprefix("www.")


def alan_eslesir(host: str, desenler) -> bool:
    return any(host == d or host.endswith("." + d) for d in desenler)


@dataclass
class Getirici:
    izinli: set[str]                       # alan adları (alt alanlar dahil)
    onbellek: Path = VARSAYILAN_ONBELLEK
    cevrimdisi: bool = False
    bekleme_s: float = 1.0                 # aynı sunucuya istekler arası
    zaman_asimi_s: float = 20.0
    robots_uy: bool = True
    _son: dict = field(default_factory=dict)
    _robots: dict = field(default_factory=dict)

    def _yol(self, url: str) -> Path:
        return self.onbellek / (hashlib.sha1(url.encode()).hexdigest() + ".json")

    def onbellekte(self, url: str) -> dict | None:
        y = self._yol(url)
        return json.loads(y.read_text(encoding="utf-8")) if y.exists() else None

    def onbellege_yaz(self, url: str, icerik: str, tur: str = "html", not_: str | None = None) -> Path:
        self.onbellek.mkdir(parents=True, exist_ok=True)
        y = self._yol(url)
        y.write_text(json.dumps({"url": url, "tur": tur, "icerik": icerik, "zaman": time.strftime("%Y-%m-%d"),
                                 "not": not_}, ensure_ascii=False), encoding="utf-8")
        return y

    def izinli_mi(self, url: str) -> bool:
        return alan_eslesir(alan_adi(url), self.izinli)

    def _robots_izin(self, url: str) -> bool:
        if not self.robots_uy:
            return True
        p = urllib.parse.urlparse(url)
        kok = f"{p.scheme}://{p.netloc}"
        if kok not in self._robots:
            rp = urllib.robotparser.RobotFileParser(kok + "/robots.txt")
            try:
                rp.read()
            except Exception:  # noqa: BLE001 – robots.txt okunamazsa izin varsayılır
                rp = None  # robots.txt okunamadı: izin varsay (RFC 9309 §2.3.1.3: 4xx → izin)
            self._robots[kok] = rp
        rp = self._robots[kok]
        return True if rp is None else rp.can_fetch(KULLANICI_AJANI, url)

    def getir(self, url: str, basliklar: dict | None = None, tur: str = "html", onbellek_kullan: bool = True,
              robots: bool = True) -> str:
        if onbellek_kullan:
            k = self.onbellekte(url)
            if k is not None:
                return k["icerik"]
        if self.cevrimdisi:
            raise ErisimHatasi(f"çevrimdışı ve önbellekte yok: {url}")
        if not self.izinli_mi(url):
            raise ErisimHatasi(f"izinli kaynak listesinde değil (veri/katalog/kaynaklar.json): {alan_adi(url)}")
        if robots and not self._robots_izin(url):
            raise ErisimHatasi(f"robots.txt izin vermiyor: {url}")
        host = alan_adi(url)
        bekle = self._son.get(host, 0) + self.bekleme_s - time.monotonic()
        if bekle > 0:
            time.sleep(bekle)
        istek = urllib.request.Request(url, headers={"User-Agent": KULLANICI_AJANI, **(basliklar or {})})
        try:
            with urllib.request.urlopen(istek, timeout=self.zaman_asimi_s) as r:
                icerik = r.read(5_000_000).decode(r.headers.get_content_charset() or "utf-8", errors="replace")
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            raise ErisimHatasi(f"{url}: {e}") from e
        finally:
            self._son[host] = time.monotonic()
        if onbellek_kullan:
            self.onbellege_yaz(url, icerik, tur)
        return icerik

    def getir_json(self, url: str, basliklar: dict | None = None):
        """Belgelenmiş API uç noktaları (GitHub, Sketchfab, Thingiverse, Brave, Shopify products.json) robots.txt
        kapsamında değil, kendi kullanım koşulları ve hız sınırlarıyla yönetilir; robots kontrolü yapılmaz."""
        return json.loads(self.getir(url, {"Accept": "application/json", **(basliklar or {})}, tur="json", robots=False))
