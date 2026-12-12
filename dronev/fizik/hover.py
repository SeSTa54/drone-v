"""Hover hesabı ve kapısı (K4)."""

import math

from ..sabitler import HOVER_GAZ_MAX, HOVER_GAZ_MIN, G
from ..sema import ItkiCifti, KontrolSonucu


def hover_hesapla(toplam_kutle_kg: float, itki: ItkiCifti, n: int) -> dict:
    hover_f = toplam_kutle_kg * G / n
    max_f = itki.kf * itki.omega_max_rad_s ** 2
    oran = hover_f / max_f
    return {
        "hover_itki_motor_basi_n": hover_f,
        "max_itki_motor_basi_n": max_f,
        "itki_orani": oran,
        "hover_gazi": math.sqrt(oran),
        "omega_hover_rad_s": math.sqrt(hover_f / itki.kf),
        "itki_agirlik_orani": n * max_f / (toplam_kutle_kg * G),
    }


def hover_kapisi(hover_gazi: float, itki_orani: float | None = None) -> KontrolSonucu:
    gecti = HOVER_GAZ_MIN <= hover_gazi <= HOVER_GAZ_MAX
    ek = f", itki_orani={itki_orani:.3f}" if itki_orani is not None else ""
    if gecti:
        mesaj = f"hover_gazi={hover_gazi:.3f}{ek}"
    elif hover_gazi > HOVER_GAZ_MAX:
        mesaj = f"hover_gazi={hover_gazi:.3f} > {HOVER_GAZ_MAX}{ek}: araç bu motorlar için fazla ağır, kontrol payı yetersiz"
    else:
        mesaj = f"hover_gazi={hover_gazi:.3f} < {HOVER_GAZ_MIN}{ek}: araç fazla hafif/motor fazla güçlü, PID salınım riski"
    return KontrolSonucu(ad="hover_kapisi", gecti=gecti, deger=hover_gazi,
                         sinir=f"{HOVER_GAZ_MIN} ≤ x ≤ {HOVER_GAZ_MAX}", mesaj=mesaj)
