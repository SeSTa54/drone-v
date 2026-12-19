"""Hover hesabı ve kapısı (K4)."""

import math

from ..sabitler import HOVER_ITKI_MAX, HOVER_ITKI_MIN, G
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


def hover_kapisi(itki_orani: float, hover_gazi: float | None = None) -> KontrolSonucu:
    """K28: kapı itki_orani = hover itkisi / maksimum itki üzerinden; hover_gazi (√itki_orani) yalnız raporlanır."""
    gecti = HOVER_ITKI_MIN <= itki_orani <= HOVER_ITKI_MAX
    ek = f", hover_gazi={hover_gazi:.3f}" if hover_gazi is not None else ""
    if gecti:
        mesaj = f"itki_orani={itki_orani:.3f}{ek}"
    elif itki_orani > HOVER_ITKI_MAX:
        mesaj = f"itki_orani={itki_orani:.3f} > {HOVER_ITKI_MAX}{ek}: araç bu motorlar için fazla ağır, kontrol payı yetersiz"
    else:
        mesaj = f"itki_orani={itki_orani:.3f} < {HOVER_ITKI_MIN}{ek}: araç fazla hafif/motor fazla güçlü, PID salınım riski"
    return KontrolSonucu(ad="hover_kapisi", gecti=gecti, deger=itki_orani,
                         sinir=f"{HOVER_ITKI_MIN} ≤ itki_orani ≤ {HOVER_ITKI_MAX}", mesaj=mesaj)
