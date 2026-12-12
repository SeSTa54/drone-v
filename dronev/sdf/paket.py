"""Gazebo paket çıktısı (doküman Aşama 5)."""

import json
import shutil
from pathlib import Path

from ..sema import CozulmusBuild, FizikSonucu
from .dogrula import sdf_dogrula
from .sablon import baglam, ortam

ORTAK = {"model.sdf": "model.sdf.j2", "model.config": "model.config.j2"}
DOSYALAR = {
    "px4": ORTAK,  # airframe dosyası ayrıca yazılır (adı id'ye bağlı)
    "ardupilot": ORTAK | {"dunya.sdf": "dunya.sdf.j2", "ardupilot.parm": "ardupilot.parm.j2"},
}


def airframe_dosya_adi(bag: dict) -> str:
    return f"{bag['m']['airframe_id']}_gz_{bag['m']['ad']}"


def sdf_uret(cb: CozulmusBuild, fs: FizikSonucu, sablon_dizini: Path) -> str:
    return ortam(sablon_dizini).get_template("model.sdf.j2").render(**baglam(cb, fs))


def paket_yaz(cb: CozulmusBuild, fs: FizikSonucu, cikti_kok: Path, sablon_dizini: Path,
              *, zip_: bool = False) -> Path:
    hedef = Path(cikti_kok) / cb.build.model_adi
    if hedef.exists():
        shutil.rmtree(hedef)  # elle düzenleme kalıcı olamaz (CLAUDE.md)
    (hedef / "meshes").mkdir(parents=True)
    env, bag = ortam(sablon_dizini), baglam(cb, fs)
    for dosya, sablon in DOSYALAR[cb.build.otopilot.value].items():
        (hedef / dosya).write_text(env.get_template(sablon).render(**bag), encoding="utf-8")
    if cb.build.otopilot.value == "px4":
        (hedef / "airframe").mkdir()
        (hedef / "airframe" / airframe_dosya_adi(bag)).write_text(
            env.get_template("px4_airframe.j2").render(**bag), encoding="utf-8")
    (hedef / "fizik_sonucu.json").write_text(
        json.dumps(fs.model_dump(mode="json"), ensure_ascii=False, indent=2), encoding="utf-8")
    sdf_dogrula(hedef / "model.sdf", fs.motor_sayisi)
    if zip_:
        shutil.make_archive(str(hedef), "zip", root_dir=hedef.parent, base_dir=hedef.name)
    return hedef
