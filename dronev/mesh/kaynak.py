"""Mesh dosyasını bulma/indirme ve önbellek (mesh depoya girmez, CLAUDE.md > Veri)."""

import hashlib
import os
import urllib.request
from pathlib import Path

from ..hatalar import DronevHatasi


class MeshHatasi(DronevHatasi):
    cikis_kodu = 6


def onbellek_dizini() -> Path:
    return Path(os.environ.get("DRONEV_ONBELLEK", Path.home() / ".cache" / "dronev" / "mesh"))


def _sha256(yol: Path) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for parca in iter(lambda: f.read(1 << 20), b""):
            h.update(parca)
    return h.hexdigest()


def mesh_dosyasi(yol_veya_url: str, sha256: str | None, veri_koku: Path) -> Path:
    """Yerel yol (veri köküne göre) veya https URL. URL önbelleğe indirilir; sha256 verilmişse doğrulanır."""
    if yol_veya_url.startswith("https://"):
        ad = hashlib.sha1(yol_veya_url.encode()).hexdigest()[:12] + "_" + yol_veya_url.rsplit("/", 1)[-1]
        hedef = onbellek_dizini() / ad
        if not hedef.exists():
            hedef.parent.mkdir(parents=True, exist_ok=True)
            gecici = hedef.with_suffix(hedef.suffix + ".indiriliyor")
            try:
                urllib.request.urlretrieve(yol_veya_url, gecici)
            except OSError as e:
                raise MeshHatasi(f"mesh indirilemedi: {yol_veya_url}: {e}") from e
            gecici.rename(hedef)
        yol = hedef
    elif "://" in yol_veya_url:
        raise MeshHatasi(f"yalnızca https:// veya yerel yol desteklenir: {yol_veya_url}")
    else:
        yol = (veri_koku / yol_veya_url) if not Path(yol_veya_url).is_absolute() else Path(yol_veya_url)
        if not yol.exists():
            raise MeshHatasi(f"mesh dosyası yok: {yol}")
    if sha256 and _sha256(yol) != sha256:
        raise MeshHatasi(f"{yol}: sha256 uyuşmuyor (beklenen {sha256[:12]}…), dosya değişmiş olabilir")
    return yol
