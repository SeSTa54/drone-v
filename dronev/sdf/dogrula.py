"""Üretilen SDF'nin doğrulanması: `gz sdf -k` varsa o, yoksa XML + yapısal kontroller."""

import shutil
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

from ..hatalar import SdfHatasi
from ..sabitler import ATALET_MIN


def yapisal_kontrol(metin: str, motor_sayisi: int) -> None:
    try:
        kok = ET.fromstring(metin)
    except ET.ParseError as e:
        raise SdfHatasi(f"SDF XML olarak okunamadı: {e}") from e
    model = kok.find("model")
    if model is None:
        raise SdfHatasi("SDF'de <model> yok")
    linkler = {l.get("name"): l for l in model.findall("link")}
    if "base_link" not in linkler:
        raise SdfHatasi("base_link yok")
    for ad, link in linkler.items():
        I = link.find("inertial/inertia")
        for k in ("ixx", "iyy", "izz"):
            v = float(I.find(k).text)
            if not v > ATALET_MIN:
                raise SdfHatasi(f"{ad}.{k}={v} ≤ {ATALET_MIN}")
        if float(link.find("inertial/mass").text) <= 0:
            raise SdfHatasi(f"{ad} kütlesi pozitif değil")
    eklemler = [j for j in model.findall("joint") if j.get("type") == "revolute"]
    if len(eklemler) != motor_sayisi:
        raise SdfHatasi(f"{motor_sayisi} rotor eklemi beklenirken {len(eklemler)} bulundu")
    ap = [p for p in model.findall("plugin") if p.get("name") == "ArduPilotPlugin"]
    mmm = [p for p in model.findall("plugin") if "multicopter-motor-model" in p.get("filename", "")]
    if ap:
        if len(ap) != 1 or len(ap[0].findall("control")) != motor_sayisi:
            raise SdfHatasi("ArduPilotPlugin kanal sayısı motor sayısına eşit değil")
    elif len(mmm) != motor_sayisi:
        raise SdfHatasi(f"{motor_sayisi} MulticopterMotorModel beklenirken {len(mmm)} bulundu")
    elif sorted(int(p.find("motorNumber").text) for p in mmm) != list(range(motor_sayisi)):
        raise SdfHatasi("MulticopterMotorModel motorNumber değerleri 0..n-1 olmalı")
    sensorler = {s.get("type") for s in model.iter("sensor")}
    eksik = {"imu", "air_pressure", "magnetometer", "navsat"} - sensorler
    if eksik:
        raise SdfHatasi(f"eksik sensör: {sorted(eksik)}")
    if any(p.get("filename", "").startswith("ignition") for p in model.iter("plugin")):
        raise SdfHatasi("ignition-* eklenti adı kullanılmış (CLAUDE.md)")


def sdf_dogrula(yol: Path, motor_sayisi: int) -> str:
    """Doğrulama yöntemini döndürür ('gz' veya 'yapisal')."""
    metin = Path(yol).read_text(encoding="utf-8")
    yapisal_kontrol(metin, motor_sayisi)
    if shutil.which("gz"):
        p = subprocess.run(["gz", "sdf", "-k", str(yol)], capture_output=True, text=True, check=False)
        if p.returncode != 0 or "Error" in p.stdout + p.stderr:
            raise SdfHatasi(f"gz sdf -k başarısız: {(p.stdout + p.stderr).strip()}")
        return "gz"
    return "yapisal"
