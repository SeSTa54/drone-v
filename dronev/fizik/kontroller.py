"""Güvenlik kontrolleri. Her biri KontrolSonucu döndürür, istisna atmaz."""

import itertools
import math

import numpy as np

from ..sabitler import ATALET_MIN, DUZENLER, INC_M, UCGEN_TOLERANS
from ..sema import ItkiCifti, KontrolSonucu, Sase


def atalet_kontrol(I) -> list[KontrolSonucu]:
    I = np.asarray(I, float)
    ixx, iyy, izz = np.diag(I)
    en_kucuk = float(min(ixx, iyy, izz))
    oz = np.linalg.eigvalsh(I)
    pozitif = en_kucuk > ATALET_MIN and float(oz.min()) > 0
    tol = UCGEN_TOLERANS * max(ixx, iyy, izz)
    ihlaller = [ad for ad, sol, sag in [("Ixx+Iyy≥Izz", ixx + iyy, izz), ("Ixx+Izz≥Iyy", ixx + izz, iyy),
                                        ("Iyy+Izz≥Ixx", iyy + izz, ixx)] if sol < sag - tol]
    return [
        KontrolSonucu(ad="atalet_pozitif", gecti=pozitif, deger=en_kucuk, sinir=f"> {ATALET_MIN}",
                      mesaj=f"Ixx={ixx:.3e}, Iyy={iyy:.3e}, Izz={izz:.3e}, en küçük özdeğer={oz.min():.3e}"),
        KontrolSonucu(ad="atalet_ucgen", gecti=not ihlaller, deger=None, sinir="üçgen eşitsizliği",
                      mesaj="sağlanıyor" if not ihlaller else "ihlal: " + ", ".join(ihlaller)),
    ]


def tork_dengesi_kontrol(sase: Sase, itki: ItkiCifti) -> KontrolSonucu:
    toplam = sum(+1 if h.yon.value == "CCW" else -1 for h in sase.hardpointler)
    tork = toplam * itki.km  # birim ω² başına
    return KontrolSonucu(ad="tork_dengesi", gecti=toplam == 0, deger=float(tork), sinir="Σ yön·km = 0",
                         mesaj=f"CCW-CW farkı {toplam} motor")


def motor_sirasi_kontrol(sase: Sase) -> KontrolSonucu:
    duzen = sase.frame_duzeni.value
    hatalar = []
    for h in sase.hardpointler:
        aci, yon = DUZENLER[duzen][h.motor_no]
        x, y, _ = h.xyz_m
        gercek = math.degrees(math.atan2(-y, x))  # burundan saat yönünde
        fark = abs((gercek - aci + 180) % 360 - 180)
        if fark > 15 or h.yon.value != yon:
            hatalar.append(f"M{h.motor_no} ({gercek:+.0f}°,{h.yon.value}) beklenen ({aci:+.1f}°,{yon})")
    return KontrolSonucu(ad="motor_sirasi", gecti=not hatalar, deger=None, sinir=f"ArduPilot {duzen} (ENU, ±15°)",
                         mesaj="uygun" if not hatalar else "; ".join(hatalar))


def pervane_cakisma_kontrol(sase: Sase, itki: ItkiCifti) -> list[KontrolSonucu]:
    cap = itki.pervane_inc * INC_M
    xy = [np.array(h.xyz_m[:2]) for h in sase.hardpointler]
    en_yakin = min(float(np.linalg.norm(a - b)) for a, b in itertools.combinations(xy, 2))
    govde_pay = min(float(np.linalg.norm(p)) for p in xy) - cap / 2 - sase.govde_yaricap_m
    return [
        KontrolSonucu(ad="pervane_pervane", gecti=en_yakin > cap, deger=en_yakin - cap, sinir="> 0 m",
                      mesaj=f"en yakın motor mesafesi {en_yakin:.3f} m, pervane çapı {cap:.3f} m"),
        KontrolSonucu(ad="pervane_govde", gecti=govde_pay > 0, deger=govde_pay, sinir="> 0 m",
                      mesaj=f"pervane ucu ile gövde arası {govde_pay:.3f} m"),
    ]


def mtow_kontrol(toplam_kutle_kg: float, sase: Sase) -> KontrolSonucu:
    return KontrolSonucu(ad="mtow", gecti=toplam_kutle_kg <= sase.mtow_kg, deger=toplam_kutle_kg,
                         sinir=f"≤ {sase.mtow_kg} kg",
                         mesaj=f"toplam {toplam_kutle_kg:.3f} kg, MTOW {sase.mtow_kg} kg")
