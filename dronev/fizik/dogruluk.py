"""K79: doğruluk modları (PHYSICAL_ASSUMPTIONS_AUDIT.md §7). Varsayılan prototype; bugünkü sonuçları değiştirmez.

- strict: kritik fiziksel alanların etkin kökeni (K78) tahmin olamaz. Tahmin varsa kontrol kalır ve üretim durur.
- engineering: tahminler aralıklarıyla taşınır; Monte Carlo örneklerinin en az %95'i bütün kapılardan geçmelidir.
- prototype: ek kontrol yok.
"""

import numpy as np

from ..sabitler import AVIYONIK_KUTLE_KG
from ..sema import KontrolSonucu
from ..sema.ortak import DogrulukModu, Koken

ENGINEERING_ORNEK = 400
ENGINEERING_TOHUM = 79
ENGINEERING_GUVEN = 0.95
WILSON_Z = 1.96   # K81: karar P'nin kendisiyle değil %95 Wilson alt sınırıyla (n=400'de P'nin std hatası ~0.011)


def wilson_alt_siniri(p: float, n: int, z: float = WILSON_Z) -> float:
    """Binom oranı için Wilson skor aralığının alt ucu."""
    if n <= 0:
        return 0.0
    m = 1 + z * z / n
    merkez = p + z * z / (2 * n)
    pay = z * ((p * (1 - p) + z * z / (4 * n)) / n) ** 0.5
    return (merkez - pay) / m

# Kütle, CoG, atalet ve itkiyi doğrudan belirleyen alanlar. Kol oranı ve gövde kutusu yalnız kayıtta atalet yoksa
# kullanılır; ESC kütlesi şase boş kütlesine dahilse kullanılmaz.
SASE_KRITIK = ("bos_kutle_kg", "hardpointler", "batarya_montaj", "otopilot_montaj")
SASE_PARAMETRIK = ("kol_kutle_orani", "govde_kutu_m")
ITKI_KRITIK = ("kf", "km", "omega_max_rad_s", "motor_kutle_kg", "pervane_kutle_kg")
BATARYA_KRITIK = ("kutle_kg", "boyut_m")


def kritik_tahminler(cb) -> list[str]:
    """Etkin kökeni tahmin olan kritik alanlar ("şase.bos_kutle_kg" biçiminde)."""
    s, it, b = cb.sase, cb.itki, cb.batarya
    alanlar = [("şase", s, a) for a in SASE_KRITIK]
    alanlar += [("şase", s, a) for a in (("atalet_3x3", "atalet_cog_m") if s.atalet_3x3 is not None else SASE_PARAMETRIK)]
    alanlar += [("itki", it, a) for a in ITKI_KRITIK + (() if s.esc_bos_kutlede else ("esc_kutle_kg",))]
    alanlar += [("batarya", b, a) for a in BATARYA_KRITIK]
    return [f"{t}.{a}" for t, k, a in alanlar if k.etkin_koken_of(a) is Koken.TAHMIN]


def strict_kontrol(cb) -> KontrolSonucu:
    t = kritik_tahminler(cb)
    return KontrolSonucu(ad="dogruluk_strict", gecti=not t, deger=float(len(t)),
                         sinir="kritik alanlarda etkin köken ölçülmüş/beyan/hesap",
                         mesaj="kritik alanların hepsi tahmin dışı" if not t else "tahmin: " + ", ".join(t))


def strict_uyarilari(cb) -> list[str]:
    """Strict modda bile verisi olmayan, kapıya bağlanmayan varsayımlar (denetim §5)."""
    u = [f"sanal aviyonik {AVIYONIK_KUTLE_KG * 1000:.0f} g proje varsayımı (CLAUDE.md); gerçek aviyonik tartılmadı"]
    if any(cb.itki.koken_of(a) is Koken.TAHMIN for a in ("zaman_sabiti_yukari_s", "zaman_sabiti_asagi_s")):
        u.append("motor zaman sabitleri bilinmiyor (PX4 x500 değeri); itki tablosundan türetilemez")
    return u


def engineering_kontrol(cb, n: int = ENGINEERING_ORNEK) -> KontrolSonucu:
    from .belirsizlik import monte_carlo
    mc = monte_carlo(cb, n, np.random.default_rng(ENGINEERING_TOHUM), sobol=False)
    Y = mc["Y"]
    p = float(Y["gecti"].mean())
    q = np.percentile(Y["itki_orani"], [5, 95])
    ix = np.percentile(Y["Ixx"], [5, 50, 95])
    kalan = ", ".join(f"{k} %{100 * v / n:.0f}" for k, v in sorted(mc["kalan"].items())) or "yok"
    alt = wilson_alt_siniri(p, n)
    return KontrolSonucu(ad="dogruluk_engineering", gecti=alt >= ENGINEERING_GUVEN, deger=p,
                         sinir=f"P(bütün kapılar geçer) %95 Wilson alt sınırı ≥ {ENGINEERING_GUVEN} (Monte Carlo n={n})",
                         mesaj=f"P={p:.3f} (Wilson alt {alt:.3f}); itki oranı %5–%95 {q[0]:.3f}–{q[1]:.3f}; Ixx "
                               f"{ix[0] / ix[1] - 1:+.0%}/{ix[2] / ix[1] - 1:+.0%}; kalan kontroller: {kalan}")


def etkin_mod(cb, mod) -> DogrulukModu:
    if mod is not None:
        return DogrulukModu(mod)
    return DogrulukModu(cb.build.dogruluk_modu or DogrulukModu.PROTOTYPE)
