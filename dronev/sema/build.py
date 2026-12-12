"""drone_build.json sözleşmesi (docs/plan/faz-1.md §3.3)."""

import json
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field, ValidationError

from ..hatalar import SemaHatasi
from .ortak import MODEL_AYAR, MotorModeli, SemaSurumu
from .parcalar import ID_DESENI, BataryaProfili, ItkiCifti, Sase


class DroneBuild(BaseModel):
    model_config = MODEL_AYAR
    sema_surumu: SemaSurumu
    model_adi: str = Field(pattern=ID_DESENI)
    sase_id: str
    itki_cifti_id: str
    batarya_id: str
    otopilot: Literal["ardupilot"] = "ardupilot"
    motor_modeli: MotorModeli = MotorModeli.LIFT_DRAG  # K13


class CozulmusBuild(BaseModel):
    model_config = MODEL_AYAR
    build: DroneBuild
    sase: Sase
    itki: ItkiCifti
    batarya: BataryaProfili


def build_oku(yol: Path) -> DroneBuild:
    try:
        return DroneBuild.model_validate(json.loads(Path(yol).read_text(encoding="utf-8")))
    except (ValidationError, json.JSONDecodeError, OSError) as e:
        raise SemaHatasi(f"{yol}: geçersiz drone_build: {e}") from e
