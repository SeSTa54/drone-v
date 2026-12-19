"""Birleştirilmiş ölçülerden `Sase` kaydı taslağı (ölçü → parametrik gövde yolu).

Ölçülemeyen her alan açıklanmış bir kuralla tahmin edilir ve `tahmini_alanlar`a yazılır. Kurallar mevcut el
kayıtlarına (DJI F450, Readytosky ZD680, PX4 x500) göre ayarlandı; docs/plan/katalog.md §6'da gerekçeleri var.
"""

import math
import re

from ..sabitler import duzen_hardpointleri, pervane_ust_siniri_inc
from ..sema import Sase
from .modeller import ModelAday
from .olcu import Birlesik, addan_dingil

INC_M = 0.0254
STANDART_VIDA = (16.0, 19.0, 25.0)


def _d(o: dict[str, Birlesik], alan: str):
    return o[alan].deger if alan in o else None


def addan_motor_sayisi(ad: str) -> int | None:
    """Sayfa okunamadığında ürün adındaki düzen sözcüğü (Tarot 680PRO hexacopter, S900 = hexa, S1000 = octo)."""
    a = ad.lower()
    if re.search(r"hexa|\by6\b|\bs900\b|\bzd850\b|\bf550\b|\b6[\s-]*axis", a):
        return 6
    if re.search(r"octo|\bs1000\b|\bx8\b|\b8[\s-]*axis", a):
        return 8
    return None


def kutle_tahmini_kg(dingil_m: float, motor_sayisi: int, malzeme: str | None) -> float:
    """Boş şase kütlesi ≈ k·D²·√(n/4). k=1.35 kg/m² (F450 0.282 kg@0.45 m → 1.39; ZD680 sınıfı ~0.6 kg@0.68 m)."""
    k = 1.35 if malzeme != "cam_elyaf" else 1.6
    return round(k * dingil_m**2 * math.sqrt(motor_sayisi / 4), 3)


def taslak_uret(sase_id: str, ad: str, olculer: dict[str, Birlesik], kaynaklar: list[str],
                model: ModelAday | None = None) -> tuple[dict, list[str], list[str]]:
    """(sase_sozlugu, tahmini_alanlar, engeller). engel varsa taslak çekirdek şemasına uymaz."""
    engeller: list[str] = []
    tahmini: list[str] = []
    n = _d(olculer, "motor_sayisi") or addan_motor_sayisi(ad) or 4
    duzen = {4: "quad_x", 6: "hexa_x", 8: "octo_x"}.get(n)  # K32: X düzeni varsayılan (piyasadaki çoğunluk)
    if duzen is None:
        engeller.append(f"{n} motorlu şase: desteklenen düzenler 4/6/8 motor (quad/hexa/octo)")
        duzen, n = "quad_x", 4
    elif n != 4:
        tahmini.append("frame_duzeni")

    dingil_mm = _d(olculer, "dingil_mm")
    if dingil_mm is None:
        dingil_mm = addan_dingil(ad)
        if dingil_mm is None:
            engeller.append("motor-motor çapraz mesafesi (wheelbase) bulunamadı: geometri kurulamaz")
            dingil_mm = 450.0
        tahmini.append("hardpointler")
    D = dingil_mm / 1000
    r = D / 2
    malzeme = _d(olculer, "malzeme")

    if (g := _d(olculer, "bos_kutle_g")) is not None:
        bos = round(g / 1000, 3)
    else:
        bos = kutle_tahmini_kg(D, n, malzeme)
        tahmini.append("bos_kutle_kg")

    if (p := _d(olculer, "max_pervane_inc")) is not None:
        max_p = float(p)
    else:
        # K77: komşu motor mesafesi − 15 mm uç açıklığı (sabitler.pervane_ust_siniri_inc); F450 → 11.5", ZD680 → 18"
        komsu = D / math.sqrt(2) if n == 4 else 2 * r * math.sin(math.pi / n)
        max_p = pervane_ust_siniri_inc(komsu)
        op = _d(olculer, "onerilen_pervane_inc")
        if op is not None and op > max_p:
            max_p = float(op)
        tahmini.append("max_pervane_inc")

    vida = _d(olculer, "motor_vida_mm")
    if not vida:
        vida = [x for x in STANDART_VIDA if (x <= 19 if D < 0.55 else x >= 19)]
        tahmini.append("motor_vida_araligi_mm")

    if (m := _d(olculer, "mtow_g")) is not None:
        mtow = round(m / 1000, 3)
    else:
        mtow = round(max(5.5 * bos, bos + 0.8), 2)
        tahmini.append("mtow_kg")

    yuk = _d(olculer, "yukseklik_mm")
    boyut = _d(olculer, "boyut_mm")
    if yuk is None and boyut:
        yuk = min(boyut)
    yukseklik = yuk / 1000 if yuk else round(0.06 + 0.2 * D, 3)
    if yuk is None:
        tahmini.append("carpisma_kutusu_m")
    plaka = round(max(0.08, 0.25 * D), 3)
    a = round(r / math.sqrt(2), 4)
    z = 0.03
    hp = duzen_hardpointleri(duzen, r, z)
    tahmini += ["kol_kutle_orani", "govde_kutu_m", "govde_yaricap_m", "hardpointler.z", "otopilot_montaj",
                "batarya_montaj", "payload_mount"]
    kol_kutle = 0.6 if malzeme == "plastik" else 0.45

    sase = {
        "sema_surumu": "1.0", "id": sase_id, "ad": ad, "kategori": "multirotor", "frame_duzeni": duzen,
        "bos_kutle_kg": bos, "kol_kutle_orani": kol_kutle,
        "govde_kutu_m": [plaka, plaka, round(min(0.08, 0.3 * yukseklik), 3)],
        "govde_yaricap_m": round(plaka / 2 * math.sqrt(2) * 0.6, 3),
        "carpisma_kutusu_m": [round(2 * (a if n == 4 else r * 0.8) + 0.02, 3),
                              round(2 * (a if n == 4 else r * 0.8) + 0.02, 3), round(yukseklik, 3)],
        "mesh_yolu": None, "mesh": None,
        "max_pervane_inc": max_p, "motor_vida_araligi_mm": [float(v) for v in vida], "mtow_kg": mtow,
        "hardpointler": hp,
        "otopilot_montaj": {"xyz_m": [0.0, 0.0, 0.035], "boyut_m": [0.06, 0.06, 0.03]},
        "batarya_montaj": {"xyz_m": [0.0, 0.0, -0.04], "boyut_m": None},
        "payload_mount": {"xyz_m": [0.0, 0.0, round(-0.6 * yukseklik, 3)], "boyut_m": None},
        "kaynak": "dronev kesfet: " + "; ".join(kaynaklar) if kaynaklar else "dronev kesfet: kaynak yok (yalnız ad)",
        "tahmini_alanlar": sorted(set(tahmini)),
    }
    if model is not None and model.kullanilabilir:
        sase["mesh"] = {"yol_veya_url": model.dosya_url, "sha256": None, "birim": model.birim,
                        "olcek_carpani": model.olcek_carpani, "lisans": model.lisans.ham or model.lisans.kimlik,
                        "kaynak": model.sayfa_url}
    sase = Sase.goc_1_0(sase)  # K42: kural tabanlı alanlar tahmin, dingilden türeyen hardpoint xy hesap, kalanı beyan
    return sase, sorted(set(tahmini)), engeller


def dogrula(sase: dict) -> Sase:
    return Sase.model_validate(sase)
