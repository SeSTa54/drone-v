"""APC Propellers performans dosyası (PER3_*.dat) ayrıştırıcısı (apcprop.com/technical-information/performance-data).

Kaynak yapısı: her pervane için düz metin; başlıkta pervane adı ("10x4.5MR"), ardından her devir için
"PROP RPM = N" bloğu ve hız taraması tablosu (V mph, J, Pe, Ct, Cp, PWR Hp, Torque In-Lbf, Thrust Lbf, PWR W,
Torque N-m, Thrust N, THR/PWR g/W, Mach, Reyn, FOM). Statik nokta V = 0 satırıdır. Değerler ölçüm değil,
APC'nin kendi pala-eleman / girdap hesabıdır (dosya başlığı: "AIRFOIL AERO DATA GENERATED USING: POLAR DIAGRAMS").

Ham dosya (`veri/ham/kaynak/apc/PER3_*.txt`) yalnız başlık, "PROP RPM" ve V = 0 satırlarını içerir.
Motor bilgisi yok: ItkiCifti üretilmez; çıktı pervane katsayıları ve cp_ct'dir (bkz. uiuc.py).
Uç Mach > MACH_SINIRI satırları (sıkıştırılabilirlik; çok rotorlu kullanım dışı) uydurmaya girmez.
"""

import re
from pathlib import Path

from ..sabitler import G
from .uiuc import katsayilar, kaynak_url_oku

ERISIM = "2026-12-12"
MACH_SINIRI = 0.6
IN_LBF_NM = 0.1129848290276167  # 1 in·lbf = 0.0254 m × 4.4482216152605 N


def ad_coz(baslik: str) -> tuple[str, float, float]:
    """'10x4.5MR' -> ('10x4.5mr', 10, 4.5)."""
    m = re.search(r"(\d+(?:\.\d+)?)x(\d+(?:\.\d+)?)([A-Z-]*)", baslik)
    if not m:
        raise ValueError(f"APC pervane adı çözülemedi: {baslik!r}")
    return f"{m.group(1)}x{m.group(2)}{m.group(3).lower()}", float(m.group(1)), float(m.group(2))


def ayristir(yol: Path, kaynak_url: str) -> list[dict]:
    """Tek pervane kaydı; satirlar: {rpm, c_t, c_p, itki_g, tork_nm, mach} (V = 0, uç Mach ≤ MACH_SINIRI)."""
    metin = Path(yol).read_text(encoding="utf-8").splitlines()
    baslik = next(s for s in metin if s.strip() and not s.startswith("#"))
    pervane, d_inc, p_inc = ad_coz(baslik.strip())
    satirlar, atlanan, rpm = [], 0, None
    for s in metin:
        m = re.search(r"PROP RPM\s*=\s*(\d+)", s)
        if m:
            rpm = float(m.group(1))
            continue
        a = s.split()
        if rpm is None or len(a) < 15 or a[0] != "0.00":
            continue
        ct, cp, tork_inlbf, itki_n, mach = float(a[3]), float(a[4]), float(a[6]), float(a[10]), float(a[12])
        if mach > MACH_SINIRI:
            atlanan += 1
            continue
        satirlar.append({"rpm": rpm, "c_t": ct, "c_p": cp, "itki_g": itki_n / G * 1000,
                         "tork_nm": tork_inlbf * IN_LBF_NM, "mach": mach})
        rpm = None
    if len(satirlar) < 4:
        raise ValueError(f"{Path(yol).name}: en az 4 statik satır gerekli, {len(satirlar)} var")
    kayit = {
        "id": "apc_" + re.sub(r"[^a-z0-9]", "_", pervane),
        "pervane": pervane,
        "pervane_inc": d_inc,
        "pervane_adim_inc": p_inc,
        "kaynak": f"{kaynak_url} (APC performans dosyası, hesaplanmış statik V=0 satırları, uç Mach ≤ {MACH_SINIRI}"
                  f"; {atlanan} satır sınır dışı). Erişim {ERISIM}.",
        "satirlar": satirlar,
    }
    kayit.update(katsayilar(satirlar, d_inc))
    return [kayit]


def tumunu_ayristir(dizin: Path) -> list[dict]:
    kayitlar = []
    for yol in sorted(Path(dizin).glob("PER3_*.txt")):
        kayitlar.extend(ayristir(yol, kaynak_url_oku(yol)))
    return kayitlar
