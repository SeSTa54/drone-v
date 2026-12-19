"""Fizik motorunun tek giriş noktası (doküman Aşama 3)."""

from ..hatalar import FizikKapisiHatasi
from ..sema import SEMA_SURUMU, CozulmusBuild, FizikSonucu
from .atalet import ataletleri_topla
from .hover import hover_hesapla, hover_kapisi
from .kontroller import (
    atalet_kontrol,
    motor_sirasi_kontrol,
    mtow_kontrol,
    pervane_cakisma_kontrol,
    tork_dengesi_kontrol,
)
from .kutle import bilesenleri_olustur, kutle_ve_cog


def fizik_hesapla(cb: CozulmusBuild, *, kati: bool = True) -> FizikSonucu:
    bilesenler = bilesenleri_olustur(cb)
    m, cog = kutle_ve_cog(bilesenler)
    I = ataletleri_topla(bilesenler, cog)
    n = len(cb.sase.hardpointler)
    h = hover_hesapla(m, cb.itki, n)
    kontroller = [
        *atalet_kontrol(I),
        tork_dengesi_kontrol(cb.sase, cb.itki),
        motor_sirasi_kontrol(cb.sase),
        *pervane_cakisma_kontrol(cb.sase, cb.itki),
        mtow_kontrol(m, cb.sase),
        hover_kapisi(h["itki_orani"], h["hover_gazi"]),
    ]
    uyarilar = []
    for tur, kayit in (("şase", cb.sase), ("itki çifti", cb.itki), ("batarya", cb.batarya)):
        if kayit.tahmini_alanlar:  # K42: alan bazlı köken
            uyarilar.append(f"{tur} '{kayit.id}' tahmini alanlar: {', '.join(kayit.tahmini_alanlar)}")
    w_min = cb.itki.omega_min_olculmus_rad_s
    if w_min is not None and h["omega_hover_rad_s"] < w_min:  # K41
        uyarilar.append(f"hover ω={h['omega_hover_rad_s']:.0f} rad/s itki tablosunun ölçülen en düşük devrinin "
                        f"({w_min:.0f} rad/s) altında: kf dışdeğerleme, düşük devirde itki fazla tahmin edilebilir (K37)")
    if h["itki_agirlik_orani"] < 2:
        uyarilar.append(f"itki/ağırlık oranı {h['itki_agirlik_orani']:.2f} < 2: manevra payı düşük")
    sonuc = FizikSonucu(
        sema_surumu=SEMA_SURUMU, model_adi=cb.build.model_adi, toplam_kutle_kg=float(m),
        cog_m=tuple(float(x) for x in cog), atalet_3x3=tuple(tuple(float(v) for v in r) for r in I),
        bilesenler=bilesenler, motor_sayisi=n, kontroller=kontroller, uyarilar=uyarilar,
        **{k: float(v) for k, v in h.items()},
    )
    if kati and not sonuc.gecti:
        raise FizikKapisiHatasi(sonuc)
    return sonuc
