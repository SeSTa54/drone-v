"""Lisanslı CAD'i olmayan şaseler için ölçülerden görsel mesh (docs/arastirma/3d-sdf-donusum.md §10, yol 2).

Gövde plakası (govde_kutu_m) + her hardpoint'e kol. Motor ve pervane görselleri şablonda (K51). Birim ve eksen zaten doğru (ENU, m).
K57: çarpışma kutusu iniş takımını içerdiği halde görselde ayak yoktu; paket görseline kutunun tabanına inen
basit bir kızak (`inis_takimi_mesh`) eklenir. Yalnız gösterim: ölçüsü çarpışma kutusundan gelir, fiziğe girmez.
"""

import os
from pathlib import Path

import numpy as np

from ..sema import Sase
from .hat import _trimesh

KOL_KESIT_M = (0.022, 0.012)   # genişlik, yükseklik
AYAK_YARICAP_M = 0.005
AYAK_MIN_BOSLUK_M = 0.01       # gövde altı ile zemin arası bundan azsa kızak çizilmez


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


def inis_takimi_mesh(sase: Sase):
    """K57: gövde kutusunun altından çarpışma kutusunun tabanına (zemin teması) inen 4 dikme + 2 kızak borusu.
    Boşluk AYAK_MIN_BOSLUK_M'den azsa None. Gerçek iniş takımı geometrisi bilinmiyor; şekil temsilidir."""
    trimesh = _trimesh()
    gx, gy, gz = sase.govde_kutu_m
    cz = (sase.carpisma_merkezi_m or (0.0, 0.0, 0.0))[2]
    zemin = cz - sase.carpisma_kutusu_m[2] / 2
    ust = -gz / 2
    if ust - zemin < AYAK_MIN_BOSLUK_M:
        return None
    r = AYAK_YARICAP_M
    x0, y0 = 0.4 * gx, 0.4 * gy
    kizak_z = zemin + r
    kizak_L = min(1.6 * gx, sase.carpisma_kutusu_m[0])
    parcalar = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            h = ust - kizak_z
            d = trimesh.creation.cylinder(radius=r, height=h, sections=12)
            d.apply_translation((sx * x0, sy * y0, kizak_z + h / 2))
            parcalar.append(d)
    for sy in (-1, 1):
        k = trimesh.creation.cylinder(radius=r, height=kizak_L, sections=12)
        k.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, (0, 1, 0)))
        k.apply_translation((0.0, sy * y0, kizak_z))
        parcalar.append(k)
    return trimesh.util.concatenate(parcalar)


def parametrik_yaz(sase: Sase, hedef_dizin: Path) -> Path:
    trimesh = _trimesh()
    hedef_dizin.mkdir(parents=True, exist_ok=True)
    yol = hedef_dizin / f"{sase.id}.dae"
    m = parametrik_mesh(sase)
    if (ayak := inis_takimi_mesh(sase)) is not None:
        m = trimesh.util.concatenate([m, ayak])
    m.export(yol)
    return yol


def _kanat(R: float, p: float, r_kok: float, istasyon: int = 28, kesit: int = 16) -> np.ndarray:
    """Tek kanat yüzeyi için (istasyon × kesit × 3) nokta ızgarası, +X boyunca. Veter dağılımı kökten ~%35R'ye
    genişleyip uçta yuvarlanır; kesit mercek profili (kalınlık veterin %8'i); her istasyon yerel hatve açısıyla döner."""
    x = 1 - (1 - np.linspace(0, 1, istasyon)) ** 1.5          # uca doğru sıklaşan istasyonlar (yuvarlak uç)
    r = r_kok + x * (R - r_kok)
    veter = R * (0.09 + 0.08 * np.sin(np.pi / 2 * np.clip(x / 0.35, 0, 1))) * np.sqrt(np.clip(1 - x ** 6, 0.004, 1))
    u = np.cos(np.linspace(0, 2 * np.pi, kesit, endpoint=False))   # -1..1 veter boyunca (kapalı halka)
    ust = np.sin(np.linspace(0, 2 * np.pi, kesit, endpoint=False)) >= 0
    nokta = np.empty((istasyon, kesit, 3))
    for k in range(istasyon):
        y = 0.5 * veter[k] * u
        z = 0.04 * veter[k] * (1 - u ** 2) * np.where(ust, 1, -1)
        a = np.arctan2(p, 2 * np.pi * r[k])
        nokta[k, :, 0] = r[k]
        nokta[k, :, 1] = y * np.cos(a) - z * np.sin(a)
        nokta[k, :, 2] = y * np.sin(a) + z * np.cos(a)
    return nokta


def pervane_mesh(cap_m: float, yon: str, kanat: int = 2):
    """K51/K52: görsel pervane. Kanat kesitlerden düzgün bir yüzey olarak örülür (K51'in kutu kesitleri kenarda
    basamak bırakıyordu); hatve açısı atan(p / 2πr), p = 0.45·D (tipik çok rotorlu oranı; yalnız görüntü, fiziğe
    girmez). CCW (üstten bakınca saat yönü tersi) pervane üretilir; CW aynadır."""
    trimesh = _trimesh()
    R = cap_m / 2
    nokta = _kanat(R, 0.45 * cap_m, 0.10 * R)
    n_i, n_k, _ = nokta.shape
    yuz = []
    for k in range(n_i - 1):
        for j in range(n_k):
            a, b = k * n_k + j, k * n_k + (j + 1) % n_k
            yuz += [(a, b, b + n_k), (a, b + n_k, a + n_k)]
    v = nokta.reshape(-1, 3)
    kok_m, uc_m = len(v), len(v) + 1
    v = np.vstack([v, nokta[0].mean(axis=0), nokta[-1].mean(axis=0)])
    for j in range(n_k):  # kök ve uç kapakları
        yuz += [(kok_m, (j + 1) % n_k, j), (uc_m, (n_i - 1) * n_k + j, (n_i - 1) * n_k + (j + 1) % n_k)]
    tek = trimesh.Trimesh(v, np.array(yuz), process=True)
    tek.fix_normals()
    parcalar = [trimesh.creation.cylinder(radius=0.06 * R + 0.004, height=0.012, sections=32)]
    for k in range(kanat):
        parcalar.append(tek.copy().apply_transform(
            trimesh.transformations.rotation_matrix(2 * np.pi * k / kanat, (0, 0, 1))))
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
