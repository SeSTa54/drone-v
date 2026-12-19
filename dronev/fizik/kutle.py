"""Bileşen ayrıştırması, toplam kütle ve ağırlık merkezi (K3)."""

import numpy as np

from ..sabitler import AVIYONIK_BOYUT_M, AVIYONIK_KUTLE_KG
from ..sema import BilesenKutle, CozulmusBuild, Sase
from .atalet import ataletleri_topla, cubuk_ataleti, kutu_ataleti


def _m3(I):
    return tuple(tuple(float(v) for v in satir) for satir in I)


def _v3(v):
    return tuple(float(x) for x in v)


def sase_bilesenleri(s: Sase, parametrik: bool = False) -> list[BilesenKutle]:
    """Boş şasenin kütle bileşenleri. Kayıtta atalet varsa tek parça; yoksa (veya parametrik=True) gövde kutusu +
    hardpoint'e uzanan çubuk kollar."""
    b: list[BilesenKutle] = []
    if s.atalet_3x3 is not None and not parametrik:
        b.append(BilesenKutle(ad="sase", kutle_kg=s.bos_kutle_kg, konum_m=_v3(s.atalet_cog_m or (0.0, 0.0, 0.0)),
                              atalet_kendi_3x3=s.atalet_3x3, model=s.koken_of("atalet_3x3").value))
    else:
        govde_m = s.bos_kutle_kg * (1 - s.kol_kutle_orani)
        b.append(BilesenKutle(ad="sase_govde", kutle_kg=govde_m, konum_m=(0.0, 0.0, 0.0),
                              atalet_kendi_3x3=_m3(kutu_ataleti(govde_m, s.govde_kutu_m)), model="kutu"))
        kol_m = s.bos_kutle_kg * s.kol_kutle_orani / len(s.hardpointler)
        for h in s.hardpointler:
            if kol_m <= 0:
                break
            I, merkez = cubuk_ataleti(kol_m, (0.0, 0.0, h.xyz_m[2]), h.xyz_m)
            b.append(BilesenKutle(ad=f"kol_{h.motor_no}", kutle_kg=kol_m, konum_m=_v3(merkez),
                                  atalet_kendi_3x3=_m3(I), model="cubuk"))
    return b


def sase_parametrik_ataleti(s: Sase) -> tuple[np.ndarray, np.ndarray]:
    """Parametrik boş şase ataleti kendi CoG'sinde ve o CoG (K50 karşılaştırması için)."""
    b = sase_bilesenleri(s, parametrik=True)
    _, cog = kutle_ve_cog(b)
    return ataletleri_topla(b, cog), cog


def bilesenleri_olustur(cb: CozulmusBuild) -> list[BilesenKutle]:
    s, it, bat = cb.sase, cb.itki, cb.batarya
    b = sase_bilesenleri(s)
    sifir = _m3(np.zeros((3, 3)))
    # K79: ESC şase boş kütlesine dahilse eklenmez; hardpoint'teyse (varsayılan) motorla tek nokta kütle (önceki model)
    esc_ayri = 0.0 if s.esc_bos_kutlede else it.esc_kutle_kg
    esc_motorda = s.esc_konumu == "hardpoint"
    for h in s.hardpointler:
        m = it.motor_kutle_kg + it.pervane_kutle_kg + (esc_ayri if esc_motorda else 0.0)
        b.append(BilesenKutle(ad=f"motor_{h.motor_no}", kutle_kg=m, konum_m=_v3(h.xyz_m),
                              atalet_kendi_3x3=sifir, model="nokta"))
        if esc_ayri > 0 and not esc_motorda:
            x, y, z = h.xyz_m
            konum = (x / 2, y / 2, z) if s.esc_konumu == "kol_ortasi" else (0.0, 0.0, 0.0)
            b.append(BilesenKutle(ad=f"esc_{h.motor_no}", kutle_kg=esc_ayri, konum_m=_v3(konum),
                                  atalet_kendi_3x3=sifir, model="nokta"))
    b.append(BilesenKutle(ad="batarya", kutle_kg=bat.kutle_kg, konum_m=_v3(s.batarya_montaj.xyz_m),
                          atalet_kendi_3x3=_m3(kutu_ataleti(bat.kutle_kg, bat.boyut_m)), model="kutu"))
    av_boyut = s.otopilot_montaj.boyut_m or AVIYONIK_BOYUT_M
    b.append(BilesenKutle(ad="aviyonik", kutle_kg=AVIYONIK_KUTLE_KG, konum_m=_v3(s.otopilot_montaj.xyz_m),
                          atalet_kendi_3x3=_m3(kutu_ataleti(AVIYONIK_KUTLE_KG, av_boyut)), model="kutu"))
    return b


def kutle_ve_cog(bilesenler):
    m = sum(b.kutle_kg for b in bilesenler)
    cog = sum(b.kutle_kg * np.array(b.konum_m) for b in bilesenler) / m
    return m, cog
