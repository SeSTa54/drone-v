"""Fizik çıktısı (docs/plan/faz-1.md §3.4)."""

from typing import Literal

from pydantic import BaseModel

from .ortak import MODEL_AYAR, Matris3, SemaSurumu, Vec3


class BilesenKutle(BaseModel):
    model_config = MODEL_AYAR
    ad: str
    kutle_kg: float
    konum_m: Vec3
    atalet_kendi_3x3: Matris3
    model: Literal["kutu", "silindir", "cubuk", "nokta", "olculmus", "beyan", "hesap", "tahmin"]  # K53: kayıttan gelen atalet kökeniyle


class KontrolSonucu(BaseModel):
    model_config = MODEL_AYAR
    ad: str
    gecti: bool
    deger: float | None
    sinir: str
    mesaj: str


class FizikSonucu(BaseModel):
    model_config = MODEL_AYAR
    sema_surumu: SemaSurumu
    model_adi: str
    toplam_kutle_kg: float
    cog_m: Vec3
    atalet_3x3: Matris3
    bilesenler: list[BilesenKutle]
    motor_sayisi: int
    hover_itki_motor_basi_n: float
    max_itki_motor_basi_n: float
    itki_orani: float
    hover_gazi: float
    omega_hover_rad_s: float
    itki_agirlik_orani: float
    kontroller: list[KontrolSonucu]
    uyarilar: list[str]

    @property
    def gecti(self) -> bool:
        return all(k.gecti for k in self.kontroller)
