"""Lisanslı CAD'i olmayan şaseler için ölçülerden görsel mesh (docs/arastirma/3d-sdf-donusum.md §10, yol 2).

Gövde plakası (govde_kutu_m) + her hardpoint'e kol. Motor ve pervane görselleri şablonda (K51). Birim ve eksen zaten doğru (ENU, m).
"""

import os
from pathlib import Path

import numpy as np

from ..sema import Sase
from .hat import _trimesh

KOL_KESIT_M = (0.022, 0.012)   # genişlik, yükseklik


def parametrik_mesh(sase: Sase):
    trimesh = _trimesh()
    parcalar = [trimesh.creation.box(extents=sase.govde_kutu_m)]
    for h in sase.hardpointler:
        x, y, z = h.xyz_m
        L = float(np.hypot(x, y))
        kol = trimesh.creation.box(extents=(L, *KOL_KESIT_M))
        T = trimesh.transformations.rotation_matrix(np.arctan2(y, x), (0, 0, 1))
        T[:3, 3] = (x / 2, y / 2, z - KOL_KESIT_M[1] / 2)
        kol.apply_transform(T)
        parcalar.append(kol)
    return trimesh.util.concatenate(parcalar)


def parametrik_yaz(sase: Sase, hedef_dizin: Path) -> Path:
    hedef_dizin.mkdir(parents=True, exist_ok=True)
    yol = hedef_dizin / f"{sase.id}.dae"
    parametrik_mesh(sase).export(yol)
    return yol


def pervane_mesh(cap_m: float, yon: str, kanat: int = 2, bolum: int = 12):
    """K51: görsel pervane. Kanat, kökten uca daralan ince kesitlerden oluşur; her kesit yerel hatve açısı
    atan(p / 2πr) ile döner (p = 0.45·D, tipik çok rotorlu pervane oranı; yalnız görüntü, fiziğe girmez).
    CCW (üstten bakınca saat yönü tersi) pervane için üretilir; CW aynadır."""
    trimesh = _trimesh()
    R = cap_m / 2
    p = 0.45 * cap_m
    r_kok = 0.12 * R
    parcalar = [trimesh.creation.cylinder(radius=0.06 * R + 0.004, height=0.012, sections=24)]
    sinirlar = np.linspace(r_kok, R, bolum + 1)
    for k in range(kanat):
        for r0, r1 in zip(sinirlar[:-1], sinirlar[1:]):
            r = (r0 + r1) / 2
            veter = 0.12 * R * (1.25 - 0.75 * (r - r_kok) / (R - r_kok))
            kesit = trimesh.creation.box(extents=(r1 - r0 + 1e-4, veter, 0.0025))
            aci = np.arctan2(p, 2 * np.pi * r)
            T = trimesh.transformations.rotation_matrix(-aci, (1, 0, 0))   # radyal eksen etrafında hatve
            T[:3, 3] = (r, 0, 0)
            kesit.apply_transform(T)
            kesit.apply_transform(trimesh.transformations.rotation_matrix(2 * np.pi * k / kanat, (0, 0, 1)))
            parcalar.append(kesit)
    m = trimesh.util.concatenate(parcalar)
    if yon == "CW":
        m.apply_transform(np.diag([1.0, -1.0, 1.0, 1.0]))  # trimesh negatif determinantta sarımı kendisi çevirir
    return m


def pervane_yaz(cap_m: float, hedef_dizin: Path) -> dict[str, str]:
    """meshes/pervane_ccw.dae ve pervane_cw.dae. Döner: {"CCW": ad, "CW": ad}. COLLADA dışa aktarımı zaman damgası
    taşıdığı için dosyalar çap + bu modülün kodu özetiyle önbellekten kopyalanır (yeniden üretim bayt bayt aynı, K46)."""
    import hashlib
    import shutil

    from .kaynak import onbellek_dizini
    h = hashlib.sha256(f"{cap_m:.6f}".encode() + Path(__file__).read_bytes()).hexdigest()[:20]
    onbellek = onbellek_dizini() / "pervane" / h
    hedef_dizin.mkdir(parents=True, exist_ok=True)
    adlar = {}
    for yon in ("CCW", "CW"):
        ad = f"pervane_{yon.lower()}.dae"
        if not (onbellek / ad).exists():
            onbellek.mkdir(parents=True, exist_ok=True)
            gecici = onbellek / f".{ad}.yaziliyor-{os.getpid()}.dae"
            pervane_mesh(cap_m, yon).export(gecici)
            gecici.replace(onbellek / ad)
        shutil.copy2(onbellek / ad, hedef_dizin / ad)
        adlar[yon] = ad
    return adlar
