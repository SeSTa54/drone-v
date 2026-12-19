"""Pydantic modellerinden JSON Schema üretimi (sema/*.schema.json)."""

import json
from pathlib import Path

from .build import DroneBuild
from .parcalar import BataryaProfili, Esc, ItkiCifti, Motor, Sase
from .sonuc import FizikSonucu

SEMALAR = {
    "sase": Sase,
    "itki_cifti": ItkiCifti,
    "batarya_profili": BataryaProfili,
    "motor": Motor,
    "esc": Esc,
    "drone_build": DroneBuild,
    "fizik_sonucu": FizikSonucu,
}


def sema_metni(model) -> str:
    return json.dumps(model.model_json_schema(), ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def disa_aktar(hedef: Path) -> list[Path]:
    hedef = Path(hedef)
    hedef.mkdir(parents=True, exist_ok=True)
    yazilan = []
    for ad, model in SEMALAR.items():
        yol = hedef / f"{ad}.schema.json"
        yol.write_text(sema_metni(model), encoding="utf-8")
        yazilan.append(yol)
    return yazilan
