"""Üretici itki tablosundan kf, km, ω_max (K16, K34).

Ham tablo `veri/ham/<itki_id>.json`: meta + satırlar (rpm, itki_g, isteğe bağlı tork_nm). Kayıt `veri/itki/<id>.json`
yalnız bu dosyadan üretilir; elle düzeltilmez (CLAUDE.md "elle düzenlenmez" kuralının veri karşılığı).
"""

import json
import math
from pathlib import Path

import numpy as np

from .hatalar import SemaHatasi
from .sabitler import G
from .sema import ItkiCifti

R2_ESIGI = 0.98
KAPSAM_MIN = 1.4  # K34: üretici tabloları %50 gazdan başlar (T-Motor MN4014: 1.49×)
VARSAYILAN_CP_CT = 0.40  # K16: tork ölçümü yoksa km = kf·(C_P/C_T)·D/(2π)


def cp_ct_varsayilan(pervane_inc: float) -> float:
    """K35: statik C_P/C_T, UIUC ölçümleri + APC verisinden çapa göre (docs/arastirma/itki/uiuc.md, apc.md).
    ≤11": 0.40 (UIUC 0.36–0.42), 12–16": 0.31 (UIUC 0.30–0.32, APC 0.29–0.34), ≥17": 0.30 (0.29–0.33)."""
    if pervane_inc <= 11.5:
        return VARSAYILAN_CP_CT
    return 0.31 if pervane_inc < 16.5 else 0.30
RPM_RAD = 2 * math.pi / 60


def _orijinden_uydur(w2: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    k = float(w2 @ y / (w2 @ w2))
    ss_res = float(((y - k * w2) ** 2).sum())
    ss_tot = float(((y - y.mean()) ** 2).sum())
    return k, 1 - ss_res / ss_tot if ss_tot > 0 else 0.0


def uydur(ham: dict) -> tuple[dict, dict]:
    """(itki_kaydi_sozlugu, rapor). Kurallar: ≥4 nokta, ω kapsamı ≥1.4×, R² ≥ 0.98, rpm gazla azalmaz."""
    satirlar = ham["satirlar"]
    if len(satirlar) < 4:
        raise SemaHatasi(f"{ham['id']}: en az 4 satır gerekli, {len(satirlar)} var")
    rpm = np.array([s["rpm"] for s in satirlar], float)
    if np.any(np.diff(rpm) < 0):
        raise SemaHatasi(f"{ham['id']}: rpm gaz artarken azalıyor (tablo hatalı satır içeriyor olabilir)")
    w = rpm * RPM_RAD
    if w.max() / w.min() < KAPSAM_MIN:
        raise SemaHatasi(f"{ham['id']}: ω kapsamı {w.max() / w.min():.2f}× < {KAPSAM_MIN}×")
    itki = np.array([s["itki_g"] for s in satirlar], float) / 1000 * G
    kf, r2 = _orijinden_uydur(w**2, itki)
    if r2 < R2_ESIGI:
        raise SemaHatasi(f"{ham['id']}: kf uydurması R²={r2:.3f} < {R2_ESIGI}")
    D = ham["pervane_inc"] * 0.0254
    torklar = [s.get("tork_nm") for s in satirlar]
    tahmini = list(ham.get("tahmini_alanlar", []))
    if sum(t is not None for t in torklar) >= 4:
        sec = [i for i, t in enumerate(torklar) if t is not None]
        km_ortak, r2_km = _orijinden_uydur(w[sec] ** 2, np.array([torklar[i] for i in sec], float))
        kf_ortak, _ = _orijinden_uydur(w[sec] ** 2, itki[sec])
        # K36: oran (momentConstant = km/kf) yalnız itki ve torkun birlikte ölçüldüğü satırlardan; kf tüm satırlardan
        km = kf * km_ortak / kf_ortak
        km_yontemi = f"tork tablosu, R²={r2_km:.3f}" + ("" if len(sec) == len(satirlar)
                                                        else f", oran {len(sec)} ortak satırdan")
    else:
        cp_ct = ham.get("cp_ct", cp_ct_varsayilan(ham["pervane_inc"]))
        km = kf * cp_ct * D / (2 * math.pi)
        km_yontemi = f"oran (C_P/C_T={cp_ct}, K16/K35)"
        tahmini.append("km")
    kayit = {
        "sema_surumu": "1.0", "id": ham["id"], "motor_id": ham["motor_id"], "pervane_inc": ham["pervane_inc"],
        "pervane_adim_inc": ham["pervane_adim_inc"], "hucre": ham["hucre"],
        "kf": float(f"{kf:.4g}"), "km": float(f"{km:.4g}"), "omega_max_rad_s": round(float(w.max()), 2),
        "motor_kutle_kg": ham["motor_kutle_kg"], "pervane_kutle_kg": ham["pervane_kutle_kg"],
        "esc_kutle_kg": ham["esc_kutle_kg"], "motor_vida_araligi_mm": ham["motor_vida_araligi_mm"],
        "zaman_sabiti_yukari_s": ham.get("zaman_sabiti_yukari_s", 0.0125),
        "zaman_sabiti_asagi_s": ham.get("zaman_sabiti_asagi_s", 0.025),
        "tahmini": True,  # en azından zaman sabitleri ve ESC kütlesi her zaman tahmini
        "kaynak": f"{ham['kaynak']} | dronev katsayi: {len(satirlar)} nokta, kf R²={r2:.3f}, km {km_yontemi}, "
                  f"ω_max = tablodaki en yüksek rpm ({rpm.max():.0f}). Tahmini: "
                  + ", ".join(sorted(set(tahmini + ["zaman_sabitleri", "esc_kutle_kg"]))),
    }
    ItkiCifti.model_validate(kayit)
    return kayit, {"kf_r2": r2, "km_yontemi": km_yontemi, "nokta": len(satirlar)}


def uydur_ve_yaz(ham_yolu: Path, itki_dizini: Path) -> tuple[Path, dict]:
    ham = json.loads(Path(ham_yolu).read_text(encoding="utf-8"))
    kayit, rapor = uydur(ham)
    hedef = Path(itki_dizini) / f"{kayit['id']}.json"
    hedef.write_text(json.dumps(kayit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return hedef, rapor
