"""Açık lisanslı 3D model arama. Her kaynak `ModelAday` listesi döndürür; lisans kararı `lisans_coz` ile verilir.

Kaynaklar:
- referans: veri/katalog/bilinen_modeller.json (teyit edilmiş açık modeller, ör. PX4 x500 BSD-3)
- github:   GitHub arama API'si (lisans meta verisi var; dosya ağacından STL/STEP/OBJ/DAE/GLB bulunur)
- sketchfab: Sketchfab Data API v3 arama (indirilebilir, lisanslı); indirme için kullanıcı jetonu gerekir
- thingiverse: THINGIVERSE_TOKEN varsa
- elle_bakilacak: API'si olmayan siteler (Printables, GrabCAD) için yalnız arama bağlantısı; GrabCAD otomatik
  'uygun_degil' (ticari kullanım tasarımcı izni ister).
Mesh dosyası depoya girmez: yalnız URL + lisans + sha256 kataloğa yazılır, dosya talep anında önbelleğe alınır.
"""

import json
import os
import re
import urllib.parse
from pathlib import Path

from pydantic import BaseModel

from .ag import ErisimHatasi, Getirici
from .lisans import Lisans, LisansKarari, lisans_coz

MESH_UZANTILARI = (".stl", ".step", ".stp", ".obj", ".dae", ".glb", ".gltf", ".3mf")
DRONEV_OKUR = (".stl", ".obj", ".dae", ".glb", ".gltf", ".step", ".stp")  # dronev mesh hattı (STEP: cascadio)


class ModelAday(BaseModel):
    kaynak: str                 # referans | github | sketchfab | thingiverse | elle_bakilacak
    baslik: str
    sayfa_url: str
    dosya_url: str | None = None
    bicim: str | None = None
    lisans: Lisans
    tam_govde: bool | None = None   # True: tüm şase; False: tek parça (kol, plaka); None: bilinmiyor
    birim: str = "otomatik"
    olcek_carpani: float = 1.0
    not_: str | None = None

    @property
    def kullanilabilir(self) -> bool:
        return (self.lisans.karar in (LisansKarari.UYGUN, LisansKarari.KOSULLU) and self.dosya_url is not None
                and (self.bicim or "") in DRONEV_OKUR and self.tam_govde is not False)


_PARCA = re.compile(r"\b(arm|plate|mount|holder|bracket|leg|gear|clip|adapter|guard|cover|case|spacer|kol|plaka)\b",
                    re.IGNORECASE)


def _parca_mi(ad: str) -> bool | None:
    if _PARCA.search(ad):
        return False
    if re.search(r"\b(frame|full|assembly|complete|quad|hexa|drone|şase)\b", ad, re.IGNORECASE):
        return True
    return None


def _anahtar_kelimeler(sorgu: str) -> list[str]:
    return [k for k in re.findall(r"[a-z0-9]+", sorgu.lower()) if len(k) >= 3 or re.search(r"\d", k)]


def referans_ara(sorgu: str, katalog_dizini: Path, takma_adlar: list[str]) -> list[ModelAday]:
    y = katalog_dizini / "bilinen_modeller.json"
    if not y.exists():
        return []
    q = {sorgu.lower(), *[a.lower() for a in takma_adlar]}
    cikti = []
    for m in json.loads(y.read_text(encoding="utf-8"))["modeller"]:
        if q & {a.lower() for a in m["eslesen_adlar"]}:
            cikti.append(ModelAday(kaynak="referans", baslik=m["baslik"], sayfa_url=m["sayfa_url"],
                                   dosya_url=m["dosya_url"], bicim=m["bicim"], lisans=lisans_coz(m["lisans"]),
                                   tam_govde=m.get("tam_govde", True), birim=m.get("birim", "otomatik"),
                                   olcek_carpani=m.get("olcek_carpani", 1.0), not_=m.get("not")))
    return cikti


def github_ara(sorgu: str, getirici: Getirici, en_fazla_depo: int = 6) -> list[ModelAday]:
    bas = {"Accept": "application/vnd.github+json"}
    if os.environ.get("GITHUB_TOKEN"):
        bas["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    q = urllib.parse.urlencode({"q": f"{sorgu} frame", "per_page": en_fazla_depo, "sort": "stars"})
    d = getirici.getir_json(f"https://api.github.com/search/repositories?{q}", bas)
    anahtar = _anahtar_kelimeler(sorgu)
    cikti = []
    for repo in d.get("items", []):
        metin = f"{repo['full_name']} {repo.get('description') or ''}".lower()
        if not any(k in metin for k in anahtar):
            continue
        spdx = (repo.get("license") or {}).get("spdx_id")
        lis = lisans_coz(spdx)
        dosyalar = []
        if lis.karar != LisansKarari.UYGUN_DEGIL:
            try:
                agac = getirici.getir_json(
                    f"https://api.github.com/repos/{repo['full_name']}/git/trees/{repo['default_branch']}?recursive=1",
                    bas)
                dosyalar = [t["path"] for t in agac.get("tree", []) if t["path"].lower().endswith(MESH_UZANTILARI)]
            except ErisimHatasi:
                pass
        if not dosyalar:
            cikti.append(ModelAday(kaynak="github", baslik=repo["full_name"], sayfa_url=repo["html_url"], lisans=lis,
                                   not_="depoda 3D dosya bulunamadı veya ağaç okunamadı"))
            continue
        for yol in sorted(dosyalar, key=lambda p: (_parca_mi(p) is False, len(p)))[:5]:
            bicim = Path(yol).suffix.lower()
            ham = (f"https://raw.githubusercontent.com/{repo['full_name']}/{repo['default_branch']}/"
                   + urllib.parse.quote(yol))
            cikti.append(ModelAday(kaynak="github", baslik=f"{repo['full_name']}:{yol}", sayfa_url=repo["html_url"],
                                   dosya_url=ham, bicim=bicim, lisans=lis, tam_govde=_parca_mi(Path(yol).stem)))
    return cikti


def sketchfab_ara(sorgu: str, getirici: Getirici) -> list[ModelAday]:
    q = urllib.parse.urlencode({"type": "models", "q": f"{sorgu} drone frame", "downloadable": "true", "count": 12})
    d = getirici.getir_json(f"https://api.sketchfab.com/v3/search?{q}")
    anahtar = _anahtar_kelimeler(sorgu)
    cikti = []
    for m in d.get("results", []):
        ad = m.get("name", "")
        if not any(k in ad.lower() for k in anahtar):
            continue
        lis_ham = (m.get("license") or {}).get("label") or (m.get("license") or {}).get("slug")
        cikti.append(ModelAday(kaynak="sketchfab", baslik=ad, sayfa_url=m.get("viewerUrl", ""), bicim=".glb",
                               lisans=lisans_coz(lis_ham), tam_govde=_parca_mi(ad),
                               not_="indirme Sketchfab Download API + kullanıcı jetonu ister; ölçek/eksen keyfi olabilir"))
    return cikti


def thingiverse_ara(sorgu: str, getirici: Getirici, en_fazla: int = 8) -> list[ModelAday]:
    jeton = os.environ.get("THINGIVERSE_TOKEN")
    if not jeton:
        return []
    bas = {"Authorization": f"Bearer {jeton}"}
    d = getirici.getir_json(f"https://api.thingiverse.com/search/{urllib.parse.quote(sorgu + ' frame')}"
                            f"?type=things&per_page={en_fazla}", bas)
    cikti = []
    for h in (d.get("hits") if isinstance(d, dict) else d) or []:
        try:
            ay = getirici.getir_json(f"https://api.thingiverse.com/things/{h['id']}", bas)
        except ErisimHatasi:
            continue
        ad = ay.get("name", "")
        cikti.append(ModelAday(kaynak="thingiverse", baslik=ad, sayfa_url=ay.get("public_url", ""), bicim=".stl",
                               lisans=lisans_coz(ay.get("license")), tam_govde=_parca_mi(ad),
                               not_="dosya listesi /things/{id}/files; çoğu baskı parçası, tam gövde nadiren"))
    return cikti


def elle_bakilacak(sorgu: str) -> list[ModelAday]:
    q = urllib.parse.quote(sorgu + " frame")
    return [
        ModelAday(kaynak="elle_bakilacak", baslik="Printables araması", sayfa_url=f"https://www.printables.com/search/models?q={q}",
                  lisans=lisans_coz(None), not_="API yok; lisans model başına, yalnız CC0/CC-BY/CC-BY-SA alınır"),
        ModelAday(kaynak="elle_bakilacak", baslik="GrabCAD araması", sayfa_url=f"https://grabcad.com/library?query={q}",
                  lisans=lisans_coz("grabcad"), not_="yalnız ölçü referansı; model depoya/ürüne girmez"),
    ]


KAYNAKLAR = {"referans", "github", "sketchfab", "thingiverse", "elle"}


def model_ara(sorgu: str, getirici: Getirici, katalog_dizini: Path, takma_adlar: list[str],
              kaynaklar: set[str], hatalar: list[str]) -> list[ModelAday]:
    cikti: list[ModelAday] = []
    if "referans" in kaynaklar:
        cikti += referans_ara(sorgu, katalog_dizini, takma_adlar)
    for ad, f in [("github", github_ara), ("sketchfab", sketchfab_ara), ("thingiverse", thingiverse_ara)]:
        if ad in kaynaklar:
            try:
                cikti += f(sorgu, getirici)
            except (ErisimHatasi, KeyError, ValueError) as e:
                hatalar.append(f"model kaynağı {ad}: {e}")
    if "elle" in kaynaklar:
        cikti += elle_bakilacak(sorgu)
    return cikti


def en_iyi_model(adaylar: list[ModelAday]) -> ModelAday | None:
    sira = {"referans": 0, "github": 1, "sketchfab": 2, "thingiverse": 3}
    uygun = [m for m in adaylar if m.kullanilabilir]
    uygun.sort(key=lambda m: (m.lisans.karar != LisansKarari.UYGUN, m.tam_govde is not True, sira.get(m.kaynak, 9)))
    return uygun[0] if uygun else None
