"""K61: gövde mesh'inden motor bağlantı noktalarının otomatik tespiti.

Yöntem (model ekseninde, ENU, merkez gövde):
1. Kollar: köşe noktalarının XY kutup yarıçapının açıya göre en büyüğü r_max(θ); dairesel tepe arama ile kol uçları
   (yükseklik ≥ 0.6·max, aralık ≥ 25°). Tepe sayısı kol (motor) sayısıdır.
2. Her kolun uç bölgesinde (uca 6 cm, kol eksenine ±4 cm) yukarı bakan yüzler (n_z > 0.9) 2 mm'lik yükseklik
   katmanlarına ayrılır. En yüksek 15 mm içindeki katmanlardan, alanı en büyük katmanın %25'inden az olmayan en üstteki
   seçilir (küçük çıkıntı ve kelepçe dudakları elenir). Motor merkezi bu katmanın alan ağırlıklı merkezidir; düz bir
   motor yuvasında delikler simetrik olduğundan merkez değişmez.
3. Güven: seçilen katmanın alanı motor taban alanının (vida aralığından) yarısından küçükse "dusuk" (düz motor yuvası
   modellenmemiş, ör. eğimli kol ucu).
Katalogdaki gerçek mesh'lerde (F450, F330, F550, X500 V2, Tarot 650) kayıtlı noktalarla 0–6 mm içinde.
"""

from dataclasses import dataclass

import numpy as np

KOL_TEPE_ORANI = 0.6
KOL_MIN_ARALIK_DERECE = 25.0
UC_PENCERESI_M = 0.06
KOL_YARI_GENISLIK_M = 0.04
KATMAN_M = 0.002
UST_ARALIK_M = 0.015
KATMAN_ALAN_ORANI = 0.25


@dataclass
class MotorNoktasi:
    xyz_m: tuple[float, float, float]
    aci_derece: float
    kol_ucu_m: float
    yuva_alani_m2: float
    guven: str  # "yuksek" | "dusuk"


def kol_uclari(mesh, bin_derece: float = 1.0) -> list[tuple[float, float]]:
    """(açı derece, uç yarıçapı m) listesi, açıya göre sıralı."""
    from scipy.signal import find_peaks

    V = mesh.vertices
    r = np.hypot(V[:, 0], V[:, 1])
    th = np.degrees(np.arctan2(V[:, 1], V[:, 0])) % 360
    nb = int(round(360 / bin_derece))
    rm = np.zeros(nb)
    np.maximum.at(rm, (th / bin_derece).astype(int) % nb, r)
    uc = np.concatenate([rm, rm, rm])  # dairesel tepe arama
    tepeler, _ = find_peaks(uc, height=KOL_TEPE_ORANI * rm.max(), distance=int(KOL_MIN_ARALIK_DERECE / bin_derece),
                            prominence=0.15 * rm.max())
    sonuc = []
    for p in tepeler:
        if not nb <= p < 2 * nb:
            continue
        aci, r_uc = (p - nb + 0.5) * bin_derece, float(rm[p - nb])
        # uç köşelerinin tepe kayması (kol genişliği/uzunluk): uca yakın köşe noktalarının ortalama yönü
        fark = (th - aci + 180) % 360 - 180
        uc = (np.abs(fark) < KOL_MIN_ARALIK_DERECE / 2) & (r > 0.97 * r_uc)
        if uc.any():
            aci = float(np.degrees(np.arctan2(V[uc, 1].mean(), V[uc, 0].mean())) % 360)
        sonuc.append((aci, r_uc))
    return sorted(sonuc)


UCGEN_MAKS_KENAR_M = 0.005


def motor_noktalari(mesh, motor_cap_m: float = 0.028) -> list[MotorNoktasi]:
    if mesh.edges_unique_length.max() > UCGEN_MAKS_KENAR_M:
        # büyük düz üçgenlerin merkezi uç penceresinin dışına düşer: yüzey seçimi için uzun kenarlar bölünür
        mesh = mesh.subdivide_to_size(UCGEN_MAKS_KENAR_M, max_iter=12)
    F, N, A = mesh.triangles_center, mesh.face_normals, mesh.area_faces
    taban = np.pi * (motor_cap_m / 2) ** 2
    sonuc = []
    for aci, r_uc in kol_uclari(mesh):
        u = np.array([np.cos(np.radians(aci)), np.sin(np.radians(aci))])
        s, t = F[:, :2] @ u, F[:, :2] @ np.array([-u[1], u[0]])
        bolge = (s > r_uc - UC_PENCERESI_M) & (np.abs(t) < KOL_YARI_GENISLIK_M) & (N[:, 2] > 0.9)
        if not bolge.any():
            continue
        aday = bolge & (F[:, 2] > F[bolge, 2].max() - UST_ARALIK_M)
        katman = np.round(F[aday, 2] / KATMAN_M).astype(int)
        alan = {k: float(A[aday][katman == k].sum()) for k in np.unique(katman)}
        esik = KATMAN_ALAN_ORANI * max(alan.values())
        sec = max(k for k, a in alan.items() if a >= esik)
        ust = aday.copy()
        ust[aday] = np.abs(katman - sec) <= 1  # komşu katmanlar: üçgen merkezleri katman sınırına düşebilir
        c = (F[ust] * A[ust, None]).sum(0) / A[ust].sum()
        a_yuva = float(A[ust].sum())
        sonuc.append(MotorNoktasi(tuple(float(x) for x in c), float(aci), r_uc, a_yuva,
                                  "yuksek" if a_yuva >= 0.5 * taban else "dusuk"))
    return sonuc


def kayitla_karsilastir(noktalar: list[MotorNoktasi], hardpointler) -> list[float]:
    """Her kayıtlı hardpoint için en yakın tespit edilen noktaya XY uzaklığı (m)."""
    if not noktalar:
        return []
    P = np.array([n.xyz_m for n in noktalar])
    return [float(np.min(np.hypot(*(P[:, :2] - np.asarray(h.xyz_m[:2])).T))) for h in hardpointler]
