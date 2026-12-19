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
from .sema import SEMA_SURUMU, ItkiCifti
from .sema.ortak import Koken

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


RPM_DAYANAKLARI = ("mekanik_olcum", "uretici_beyani", "bilinmiyor")  # K40
DILIM_GORELI_UYARI = 0.10  # K37: dilim ortalama göreli itki hatası bu değeri aşarsa uyarı


def artik_denetimi(w: np.ndarray, y: np.ndarray, k: float, dilim: int = 3) -> dict:
    """K37: F = k·ω² uydurmasının artıkları. R² tek başına yetmez (v0.3 ARASTIRMA, rwm: düşük devirde 0.175 N yerine
    0.477 N). İşaret ölçüm − tahmin. Satırlar ω'ya göre sıralanıp eşit sayılı dilimlere bölünür (alt/orta/üst)."""
    tahmin = k * w * w
    e = y - tahmin
    sira = np.argsort(w, kind="stable")
    dilimler = []
    for parca in np.array_split(sira, min(dilim, len(sira))):
        ge = e[parca] / np.where(np.abs(y[parca]) > 0, np.abs(y[parca]), np.nan)
        dilimler.append({
            "omega_min_rad_s": float(w[parca].min()), "omega_max_rad_s": float(w[parca].max()), "n": len(parca),
            "yanlilik": float(e[parca].mean()), "rmse": float(np.sqrt((e[parca] ** 2).mean())),
            "goreli_yanlilik": float(np.nanmean(ge)),
        })
    i = int(np.argmax(np.abs(e)))
    uyarilar = [f"{d['omega_min_rad_s']:.0f}–{d['omega_max_rad_s']:.0f} rad/s diliminde ortalama göreli hata "
                f"{d['goreli_yanlilik']:+.1%}" for d in dilimler if abs(d["goreli_yanlilik"]) > DILIM_GORELI_UYARI]
    return {"artiklar": [float(v) for v in e], "mae": float(np.abs(e).mean()), "rmse": float(np.sqrt((e**2).mean())),
            "yanlilik": float(e.mean()), "en_kotu": {"omega_rad_s": float(w[i]), "artik": float(e[i])},
            "omega_araligi_rad_s": [float(w.min()), float(w.max())], "dilimler": dilimler, "uyarilar": uyarilar}


ESC_BEYAN_ALANI = "esc_kutle_kg"


def itki_kokeni(tahmini: list[str], esc_beyan: bool = False) -> dict[str, str]:
    """K42: katsayi kaydının alan kökenleri. Tablodaki devir ve parça ölçüleri üretici beyanı; kf/km tablodan
    eğri uydurma (hesap); zaman sabitleri her zaman, ESC kütlesi üretici aynı takımda ESC'yi kütlesiyle beyan
    etmedikçe (ham `esc_beyan`, K81) tahmin. Ham tablonun tahmini_alanlar'ı önce gelir."""
    k = {a: Koken.BEYAN for a in ("pervane_inc", "pervane_adim_inc", "omega_max_rad_s", "omega_min_olculmus_rad_s",
                                  "motor_kutle_kg", "pervane_kutle_kg", "motor_vida_araligi_mm")}
    k |= {"kf": Koken.HESAP, "km": Koken.HESAP}
    k |= {a: Koken.TAHMIN for a in ("esc_kutle_kg", "zaman_sabiti_yukari_s", "zaman_sabiti_asagi_s")}
    if esc_beyan:
        k[ESC_BEYAN_ALANI] = Koken.BEYAN
    for a in tahmini:
        if a not in k:
            raise SemaHatasi(f"ham tahmini_alanlar bilinmeyen alan içeriyor: {a!r}")
        k[a] = Koken.TAHMIN
    return {a: v.value for a, v in sorted(k.items())}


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
    esc_beyan = bool(ham.get("esc_beyan", False))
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
    # K83: tablodaki en yüksek akım (ESC uyumu); akım sütunu yoksa ya da hepsi 0 ise alan yazılmaz
    akim_max = round(max((s.get("akim_a") or 0.0 for s in satirlar), default=0.0), 1) or None
    kayit = {
        "sema_surumu": SEMA_SURUMU, "id": ham["id"], "motor_id": ham["motor_id"], "pervane_inc": ham["pervane_inc"],
        "pervane_adim_inc": ham["pervane_adim_inc"], "hucre": ham["hucre"],
        "kf": float(f"{kf:.4g}"), "km": float(f"{km:.4g}"), "omega_max_rad_s": round(float(w.max()), 2),
        "omega_min_olculmus_rad_s": round(float(w.min()), 2),
        **({"akim_max_a": akim_max} if akim_max else {}),
        "motor_kutle_kg": ham["motor_kutle_kg"], "pervane_kutle_kg": ham["pervane_kutle_kg"],
        "esc_kutle_kg": ham["esc_kutle_kg"], "motor_vida_araligi_mm": ham["motor_vida_araligi_mm"],
        "zaman_sabiti_yukari_s": ham.get("zaman_sabiti_yukari_s", 0.0125),
        "zaman_sabiti_asagi_s": ham.get("zaman_sabiti_asagi_s", 0.025),
        "kaynak": f"{ham['kaynak']} | dronev katsayi: {len(satirlar)} nokta, kf R²={r2:.3f}, km {km_yontemi}, "
                  f"ω_max = tablodaki en yüksek rpm ({rpm.max():.0f}). Tahmini: "
                  + ", ".join(sorted(set(tahmini + ["zaman_sabitleri"] + ([] if esc_beyan else ["esc_kutle_kg"])))),
        "koken": dict(sorted((itki_kokeni(tahmini, esc_beyan) | ({"akim_max_a": "beyan"} if akim_max else {})).items())),
    }
    ItkiCifti.model_validate(kayit)
    rpm_dayanagi = ham.get("rpm_dayanagi", "bilinmiyor")
    if rpm_dayanagi not in RPM_DAYANAKLARI:
        raise SemaHatasi(f"{ham['id']}: rpm_dayanagi {rpm_dayanagi!r}, beklenen {RPM_DAYANAKLARI}")
    denetim = {"itki": artik_denetimi(w, itki, kf), "rpm_dayanagi": rpm_dayanagi}
    if km_yontemi.startswith("tork"):
        denetim["tork"] = artik_denetimi(w[sec], np.array([torklar[i] for i in sec], float), km_ortak)
    return kayit, {"kf_r2": r2, "km_yontemi": km_yontemi, "nokta": len(satirlar), "denetim": denetim}


def uydur_ve_yaz(ham_yolu: Path, itki_dizini: Path) -> tuple[Path, dict]:
    ham = json.loads(Path(ham_yolu).read_text(encoding="utf-8"))
    kayit, rapor = uydur(ham)
    hedef = Path(itki_dizini) / f"{kayit['id']}.json"
    hedef.write_text(json.dumps(kayit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return hedef, rapor


def denetim_metni(ham_dizini: Path, tarih: str) -> str:
    """K37: bütün ham tabloların uydurma denetimi (docs/itki-fit-denetimi.md)."""
    satirlar = ["# İtki uydurma denetimi", "", f"`dronev katsayi-denetim` tarafından üretildi ({tarih}). Elle düzenlemeyin.",
                "", ("F = kf·ω² orijinden en küçük kareler (K16, K34). Artık işareti ölçüm − tahmin. Dilimler ω'ya göre "
                     "sıralı eşit sayılı alt/orta/üst gruplardır. Ortalama göreli hatası %10'u aşan dilim uyarı verir; "
                     "R² tek başına kabul ölçütü değildir (K37). RPM dayanağı (K40): üretici tablolarında devrin "
                     "mekanik takometreyle mi, ESC elektriksel devrinden mi geldiği belirtilmez; teyit edilene kadar "
                     "`bilinmiyor`. Devir 2 kat hatalıysa kf ve km 4 kat değişir, km/kf oranı değişmez."), "",
                "| İtki çifti | n | ω aralığı (rad/s) | R² | RMSE F (N) | alt / orta / üst göreli yanlılık | km yöntemi | RPM dayanağı | Uyarı |",
                "|---|---:|---|---:|---:|---|---|---|---|"]
    uyarili = 0
    for yol in sorted(Path(ham_dizini).glob("*.json")):
        ham = json.loads(yol.read_text(encoding="utf-8"))
        try:
            _, r = uydur(ham)
        except SemaHatasi as h:
            satirlar.append(f"| `{ham.get('id', yol.stem)}` | – | – | – | – | – | – | – | uydurulamadı: {h} |")
            continue
        d = r["denetim"]["itki"]
        dil = " / ".join(f"{x['goreli_yanlilik']:+.1%}" for x in d["dilimler"])
        uyari = "; ".join(d["uyarilar"]) or "–"
        uyarili += bool(d["uyarilar"])
        a, b = d["omega_araligi_rad_s"]
        satirlar.append(f"| `{ham['id']}` | {r['nokta']} | {a:.0f}–{b:.0f} | {r['kf_r2']:.4f} | {d['rmse']:.3f} | {dil} | "
                        f"{r['km_yontemi']} | {r['denetim']['rpm_dayanagi']} | {uyari} |")
    satirlar += ["", f"Uyarılı kayıt sayısı: {uyarili}.", ""]
    return "\n".join(satirlar)
