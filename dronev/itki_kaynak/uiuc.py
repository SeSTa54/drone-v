"""UIUC Propeller Database statik C_T/C_P ayrıştırıcısı (m-selig.ae.illinois.edu/props).

Kaynak yapısı: her pervane için `volume-N/data/<marka>_<D>x<P>_static_<kod>.txt` düz metin dosyası; başlık satırı
"RPM CT CP", ardından boşlukla ayrılmış satırlar. Tanımlar (veritabanı ana sayfası): C_T = T/(ρ n² D⁴),
C_P = P/(ρ n³ D⁵), n dev/s. Volume 1'deki bazı statik eğriler grafikten sayısallaştırılmıştır (kaynak notu).

Bu veri yalnız pervanedir (motor yok): ItkiCifti kaydı üretilmez. Çıktı pervane katsayılarıdır:
    kf = C_T·ρ·D⁴/(4π²)     (F = kf·ω²,  ω = 2πn)
    km = C_P·ρ·D⁵/(8π³)     (τ = P/ω = km·ω²)
    cp_ct = (km/kf)·2π/D    (= ağırlıklı C_P/C_T; dronev/katsayi.py'deki K16 oranıyla aynı tanım)
Uydurma katsayi.py ile aynı biçimdedir: satırlar ρ ile itki (g) ve torka (N·m) çevrilip orijinden geçen en küçük
kareler yapılır, böylece cp_ct, tork ölçümsüz kayıtlarda kullanılan VARSAYILAN_CP_CT ile doğrudan karşılaştırılır.
"""

import math
import re
from pathlib import Path

import numpy as np

from ..sabitler import HAVA_YOGUNLUGU, INC_M, G

ERISIM = "2026-12-12"


def ad_coz(dosya_adi: str) -> tuple[str, float, float]:
    """'apce_13x65_static_0537od.txt' -> ('apce_13x6.5', 13, 6.5). UIUC adlarında nokta bazen yazılmaz
    (13x65 = 13x6.5, 125x6 = 12.5x6): çap > 30" ise /10, adım > 2.5·çap ise /10."""
    m = re.match(r"([a-z0-9]+)_(\d+(?:\.\d+)?)x(\d+(?:\.\d+)?)", dosya_adi)
    if not m:
        raise ValueError(f"UIUC dosya adı çözülemedi: {dosya_adi!r}")
    d, p = float(m.group(2)), float(m.group(3))
    if d > 30:
        d /= 10
    if p > 2.5 * d:
        p /= 10
    return f"{m.group(1)}_{d:g}x{p:g}", d, p


def _uydur(w2: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    k = float(w2 @ y / (w2 @ w2))
    ss_tot = float(((y - y.mean()) ** 2).sum())
    return k, (1 - float(((y - k * w2) ** 2).sum()) / ss_tot) if ss_tot > 0 else 0.0


def katsayilar(satirlar: list[dict], d_inc: float) -> dict:
    """Satırlardaki itki_g / tork_nm'den kf, km, R² ve cp_ct (katsayi.py ile aynı uydurma)."""
    w = np.array([s["rpm"] for s in satirlar], float) * 2 * math.pi / 60
    f = np.array([s["itki_g"] for s in satirlar], float) / 1000 * G
    t = np.array([s["tork_nm"] for s in satirlar], float)
    kf, r2_kf = _uydur(w**2, f)
    km, r2_km = _uydur(w**2, t)
    d = d_inc * INC_M
    oranlar = sorted(s["c_p"] / s["c_t"] for s in satirlar)
    return {"kf": kf, "km": km, "kf_r2": r2_kf, "km_r2": r2_km, "cp_ct": km / kf * 2 * math.pi / d,
            "cp_ct_medyan": float(np.median(oranlar)), "rpm_min": float(w.min() * 60 / (2 * math.pi)),
            "rpm_max": float(w.max() * 60 / (2 * math.pi))}


def ayristir(yol: Path, kaynak_url: str) -> list[dict]:
    """Tek pervane kaydı: {id, pervane, pervane_inc, pervane_adim_inc, kaynak, rho_kg_m3, satirlar, kf, km, cp_ct ...}.

    satirlar: {rpm, c_t, c_p, itki_g, tork_nm}; itki/tork ρ = HAVA_YOGUNLUGU ile katsayılardan hesaplanır
    (T = C_T ρ n² D⁴, Q = C_P ρ n² D⁵ / 2π). Bu bir motor-pervane ikilisi değildir; veri/ham'a yazılmaz.
    """
    yol = Path(yol)
    pervane, d_inc, p_inc = ad_coz(yol.name)
    d = d_inc * INC_M
    satirlar = []
    for satir in yol.read_text(encoding="utf-8").splitlines():
        alanlar = satir.split()
        if len(alanlar) != 3 or satir.lstrip().startswith("#"):
            continue
        try:
            rpm, ct, cp = (float(x) for x in alanlar)
        except ValueError:
            continue  # başlık satırı
        n = rpm / 60
        itki_n = ct * HAVA_YOGUNLUGU * n**2 * d**4
        tork = cp * HAVA_YOGUNLUGU * n**2 * d**5 / (2 * math.pi)
        satirlar.append({"rpm": rpm, "c_t": ct, "c_p": cp, "itki_g": itki_n / G * 1000, "tork_nm": tork})
    if len(satirlar) < 4:
        raise ValueError(f"{yol.name}: en az 4 statik satır gerekli, {len(satirlar)} var")
    kayit = {
        "id": "uiuc_" + re.sub(r"[^a-z0-9]", "_", pervane),
        "pervane": pervane,
        "pervane_inc": d_inc,
        "pervane_adim_inc": p_inc,
        "kaynak": f"{kaynak_url} (UIUC Propeller Database, statik C_T/C_P). Erişim {ERISIM}.",
        "rho_kg_m3": HAVA_YOGUNLUGU,
        "satirlar": satirlar,
    }
    kayit.update(katsayilar(satirlar, d_inc))
    return [kayit]


def kaynak_url_oku(yol: Path) -> str:
    ilk = Path(yol).read_text(encoding="utf-8").splitlines()[0]
    m = re.search(r"kaynak:\s*(\S+)", ilk)
    if not m:
        raise ValueError(f"{yol}: ilk satırda kaynak URL'si yok")
    return m.group(1)


def tumunu_ayristir(dizin: Path) -> list[dict]:
    kayitlar = []
    for yol in sorted(Path(dizin).glob("*.txt")):
        kayitlar.extend(ayristir(yol, kaynak_url_oku(yol)))
    return kayitlar
