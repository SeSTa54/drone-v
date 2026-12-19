"""Jinja2 ortamı ve şablon bağlamı."""

import zlib
from pathlib import Path

import numpy as np
from jinja2 import Environment, FileSystemLoader, StrictUndefined

from .. import __version__
from ..fizik.atalet import paralel_eksen, silindir_ataleti
from ..sabitler import AP_FRAME, INC_M
from ..sema import CozulmusBuild, FizikSonucu
from .motor_modeli import LiftDragStratejisi, strateji_sec

RENK_CCW = "0 0.3 1 1"
MOTOR_VARSAYILAN_M = (0.028, 0.020)  # stator çapı, boyu: kodu okunamayan motor için (yalnız görsel)


def motor_gorsel_boyutu(motor_id: str) -> tuple[float, float]:
    """K51: görsel motor çan yarıçapı ve boyu (m). Stator kodu adda dört hane olarak geçer (mn2806 → 28×6 mm,
    x2212 → 22×12 mm); çan dış çapı ≈ stator + 6 mm, boyu ≈ stator + 12 mm (tipik dış rotorlu motor). Fiziğe girmez."""
    import re
    m = re.search(r"(?<!\d)(\d{2})(\d{2})(?!\d)", motor_id)
    d, h = (int(m.group(1)) / 1000, int(m.group(2)) / 1000) if m else MOTOR_VARSAYILAN_M
    return (d + 0.006) / 2, h + 0.012
RENK_CW = "1 0.3 0 1"


def _f(x) -> str:
    return f"{float(x):.9g}"


def _v(v) -> str:
    return " ".join(_f(x) for x in v)


def ortam(sablon_dizini: Path) -> Environment:
    env = Environment(loader=FileSystemLoader(str(sablon_dizini)), undefined=StrictUndefined,
                      trim_blocks=True, lstrip_blocks=True, keep_trailing_newline=True)
    env.filters["f"] = _f
    env.filters["v"] = _v
    return env


def _base_link(fs: FizikSonucu, rotorlar: list[dict]) -> dict:
    """Pervane kütleleri ayrı rotor linklerinde; base_link = toplam − pervaneler (atalet tutarlı)."""
    m_top, cog_top, I_top = fs.toplam_kutle_kg, np.array(fs.cog_m), np.array(fs.atalet_3x3)
    m_r = sum(r["kutle"] for r in rotorlar)
    m_b = m_top - m_r
    cog_b = (m_top * cog_top - sum(r["kutle"] * np.array(r["xyz"]) for r in rotorlar)) / m_b
    I = I_top.copy()
    for r in rotorlar:  # fizikte pervane nokta kütle; toplam CoG etrafındaki katkısını çıkar
        I -= paralel_eksen(np.zeros((3, 3)), r["kutle"], np.array(r["xyz"]) - cog_top)
    I -= m_b * ((cog_b - cog_top) @ (cog_b - cog_top) * np.eye(3) - np.outer(cog_b - cog_top, cog_b - cog_top))
    return {"kutle": m_b, "cog": tuple(cog_b), "I": ((I + I.T) / 2).tolist()}


OTOMATIK_ID_ARALIGI = range(4900, 5000)  # PX4 gz örnekleri 4001-4099; dronev otomatik id'leri burada


def airframe_id(build) -> int:
    """PX4 SYS_AUTOSTART. Verilmemişse model adından kararlı bir 4900-4999 değeri. 100 yuvaya özet düştüğü için
    katalog içinde bile çakışabilir; çakışmayı `dronev kur` kurulum anında çözer (K56)."""
    if build.airframe_id is not None:
        return build.airframe_id
    a = OTOMATIK_ID_ARALIGI
    return a.start + zlib.crc32(build.model_adi.encode()) % len(a)


def baglam(cb: CozulmusBuild, fs: FizikSonucu) -> dict:
    strateji = strateji_sec(cb.build.etkin_motor_modeli)
    sb = strateji.baglam(cb, fs)
    r_p = cb.itki.pervane_inc * INC_M / 2
    m_p = cb.itki.pervane_kutle_kg
    I_p = np.diag(silindir_ataleti(m_p, r_p, 0.005, "z"))
    motor_r, motor_h = motor_gorsel_boyutu(cb.itki.motor_id)
    rotorlar = []
    cx, cy, cz = fs.cog_m
    for h in sorted(cb.sase.hardpointler, key=lambda h: h.motor_no):
        x, y, z = h.xyz_m
        L = float(np.hypot(x, y))
        yon = h.yon.value
        rotorlar.append({
            "no": h.motor_no, "kanal": h.motor_no - 1, "yon": yon, "xyz": (x, y, z),
            "kutle": m_p, "I": tuple(float(v) for v in I_p), "yaricap": r_p,
            "renk": RENK_CCW if yon == "CCW" else RENK_CW,
            # K51: motor çanı hardpoint düzleminin üstünde; pervane görseli çanın üstünde (rotor link'i ve itki
            # noktası fizikte hardpoint'te kalır, yalnız görüntü kayar)
            "motor_r": motor_r, "motor_h": motor_h, "motor_pose": f"{x:.6g} {y:.6g} {z + motor_h / 2:.6g} 0 0 0",
            "pervane_z": motor_h + 0.006,
            "carpan": cb.itki.omega_max_rad_s * (1 if yon == "CCW" else -1),
            "kanatlar": LiftDragStratejisi.kanatlar(yon, sb["ld"]["cp_m"]) if "ld" in sb else [],
            # K36: PX4 CA_ROTOR*_P[XYZ] gövde FRD'de ve ağırlık merkezine göre (control_allocator module.yaml)
            "px": x - cx, "py": -(y - cy), "pz": -(z - cz),
            "ca_km": (1 if yon == "CCW" else -1) * cb.itki.km / cb.itki.kf,
            "kol_pose": f"{_v((x / 2, y / 2, z))} 0 0 {_f(np.arctan2(y, x))}", "kol_boy": L,
        })
    sase = cb.sase
    return {
        "surum": __version__,
        "m": {
            "ad": cb.build.model_adi, "sase_ad": sase.ad, "itki_id": cb.itki.id, "batarya_id": cb.batarya.id,
            "motor_modeli": cb.build.etkin_motor_modeli.value,
            "duzen": sase.frame_duzeni.value,
            "px4_tip": AP_FRAME[sase.frame_duzeni.value.split("_")[0]][1],
            "ap_frame_class": AP_FRAME[sase.frame_duzeni.value.split("_")[0]][0],
            "ap_frame_type": 1 if sase.frame_duzeni.value.endswith("_x") else 0,
            "otopilot": cb.build.otopilot.value,
            "motor_meshte": bool(sase.mesh is not None and sase.mesh.motor_dahil),
            "airframe_id": airframe_id(cb.build),
            # kutunun alt yüzü zeminin 1 cm üstünde başlar (K49: merkez kaymışsa onu da hesaba katar)
            "kalkis_z": sase.carpisma_kutusu_m[2] / 2 - (sase.carpisma_merkezi_m or (0.0, 0.0, 0.0))[2] + 0.01,
            "base": _base_link(fs, rotorlar), "rotorlar": rotorlar,
            "carpisma": sase.carpisma_kutusu_m, "carpisma_merkezi": sase.carpisma_merkezi_m or (0.0, 0.0, 0.0),
            "carpisma_mesh": [],  # K62: konveks çarpışma STL adları (paket_yaz doldurur)
            "govde_kutu": sase.govde_kutu_m,
            "imu_xyz": sase.otopilot_montaj.xyz_m,
            "toplam_kutle": fs.toplam_kutle_kg, "hover_gazi": fs.hover_gazi,
            **sb,
        },
    }
