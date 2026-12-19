"""drone_build.json sözleşmesi (docs/plan/faz-1.md §3.3)."""

import json
from pathlib import Path

from pydantic import BaseModel, Field, ValidationError, model_validator

from ..hatalar import SemaHatasi
from .ortak import MODEL_AYAR, DogrulukModu, MotorModeli, Otopilot, SemaSurumu
from .parcalar import ID_DESENI, BataryaProfili, Esc, ItkiCifti, Sase

VARSAYILAN_MOTOR = {
    Otopilot.PX4: MotorModeli.MMM,             # PX4 gz_bridge Actuators yayınlar, MMM doğrudan çalışır
    Otopilot.ARDUPILOT: MotorModeli.LIFT_DRAG,  # K13
}


class DroneBuild(BaseModel):
    model_config = MODEL_AYAR
    sema_surumu: SemaSurumu
    model_adi: str = Field(pattern=ID_DESENI)
    sase_id: str
    itki_cifti_id: str
    batarya_id: str
    # K83: ESC ürün kaydı; None = itki çiftinin esc_kutle_kg değeri (eski build'ler aynen çalışır)
    esc_id: str | None = None
    otopilot: Otopilot = Otopilot.PX4  # K23
    motor_modeli: MotorModeli | None = None  # None: otopilotun varsayılanı (K23)
    airframe_id: int | None = Field(default=None, ge=1000, le=99999)  # PX4 SYS_AUTOSTART; None: otomatik
    # K38: True ise airframe'e THR_MDL_FAC yazılır ve MPC_THR_HOVER itki uzayında verilir (F450 SITL ile doğrulandı)
    px4_itki_egrisi: bool = True
    # K79: None = prototype (bugünkü davranış); strict/engineering ek doğruluk kapısı ekler
    dogruluk_modu: DogrulukModu | None = None

    @model_validator(mode="after")
    def _motor_otopilot_uyumu(self):
        if self.motor_modeli is not None and self.motor_modeli != VARSAYILAN_MOTOR[self.otopilot]:
            raise ValueError(
                f"{self.otopilot.value} için motor_modeli '{VARSAYILAN_MOTOR[self.otopilot].value}' olmalı "
                f"(K13, K23), gelen '{self.motor_modeli.value}'")
        return self

    @property
    def etkin_motor_modeli(self) -> MotorModeli:
        return self.motor_modeli or VARSAYILAN_MOTOR[self.otopilot]


class CozulmusBuild(BaseModel):
    model_config = MODEL_AYAR
    build: DroneBuild
    sase: Sase
    itki: ItkiCifti          # K83: esc_id verildiyse esc_kutle_kg ve kökeni ESC kaydından (etkin çift)
    batarya: BataryaProfili
    esc: Esc | None = None


def build_oku(yol: Path) -> DroneBuild:
    try:
        return DroneBuild.model_validate(json.loads(Path(yol).read_text(encoding="utf-8")))
    except (ValidationError, json.JSONDecodeError, OSError) as e:
        raise SemaHatasi(f"{yol}: geçersiz drone_build: {e}") from e
