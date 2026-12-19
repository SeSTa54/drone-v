"""Parça kayıtları (sözleşme: docs/plan/faz-1.md §3.2)."""

from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator

from .ortak import (
    MODEL_AYAR,
    FrameDuzeni,
    Hucre,
    Kategori,
    Matris3,
    SemaSurumu,
    Vec3,
    Yon,
)

ID_DESENI = r"^[a-z0-9_]+$"
Pozitif = Field(gt=0)


class Hardpoint(BaseModel):
    model_config = MODEL_AYAR
    motor_no: int = Field(ge=1, le=8)
    xyz_m: Vec3
    yon: Yon


class MontajNoktasi(BaseModel):
    model_config = MODEL_AYAR
    xyz_m: Vec3
    boyut_m: Vec3 | None = None


EksenAdi = Literal["+x", "-x", "+y", "-y", "+z", "-z"]


class MeshKaynagi(BaseModel):
    """Şasenin görsel 3D modeli (K26). Dosya depoya girmez; yerel yol veya https URL, talep anında önbelleğe."""
    model_config = MODEL_AYAR
    yol_veya_url: str = Field(min_length=1)
    sha256: str | None = None
    birim: Literal["m", "cm", "mm", "inc", "otomatik"] = "otomatik"
    yukari_eksen: EksenAdi = "+z"
    ileri_eksen: EksenAdi | Literal["otomatik"] = "otomatik"  # otomatik: hardpoint'lere en iyi uyan 90° adımı
    olcek_carpani: float = Field(default=1.0, gt=0)  # SDF <scale> karşılığı (ör. PX4 standard_vtol 0.001)
    ofset_m: Vec3 = (0.0, 0.0, 0.0)
    max_ucgen: int = Field(default=10000, ge=100)
    lisans: str = Field(min_length=1)
    kaynak: str = Field(min_length=1)


class Sase(BaseModel):
    model_config = MODEL_AYAR
    sema_surumu: SemaSurumu
    id: str = Field(pattern=ID_DESENI)
    ad: str
    kategori: Kategori
    frame_duzeni: FrameDuzeni
    bos_kutle_kg: float = Pozitif
    kol_kutle_orani: float = Field(ge=0, le=1)
    govde_kutu_m: Vec3
    govde_yaricap_m: float = Pozitif
    atalet_3x3: Matris3 | None = None
    carpisma_kutusu_m: Vec3
    mesh_yolu: str | None = None
    mesh: MeshKaynagi | None = None  # None: şase ölçülerinden parametrik görsel mesh üretilir
    max_pervane_inc: float = Field(gt=0, le=30)
    motor_vida_araligi_mm: list[float]
    mtow_kg: float = Pozitif
    hardpointler: list[Hardpoint]
    otopilot_montaj: MontajNoktasi
    batarya_montaj: MontajNoktasi
    payload_mount: MontajNoktasi | None = None
    kaynak: str = Field(min_length=1)
    tahmini_alanlar: list[str] = []

    @field_validator("hardpointler")
    @classmethod
    def _ardisik(cls, v):
        nolar = sorted(h.motor_no for h in v)
        if nolar != list(range(1, len(v) + 1)):
            raise ValueError(f"motor_no değerleri 1..{len(v)} ardışık ve benzersiz olmalı, gelen: {nolar}")
        return v

    @model_validator(mode="after")
    def _motor_sayisi(self):
        from ..sabitler import duzen_motor_sayisi

        n = duzen_motor_sayisi(self.frame_duzeni.value)
        if len(self.hardpointler) != n:
            raise ValueError(f"{self.frame_duzeni.value} {n} hardpoint ister, gelen {len(self.hardpointler)}")
        return self


class ItkiCifti(BaseModel):
    model_config = MODEL_AYAR
    sema_surumu: SemaSurumu
    id: str = Field(pattern=ID_DESENI)
    motor_id: str
    pervane_inc: float = Field(gt=0, le=30)
    pervane_adim_inc: float = Pozitif
    hucre: Hucre
    kf: float = Pozitif
    km: float = Pozitif
    omega_max_rad_s: float = Pozitif
    # K41: tablodaki en düşük ölçülmüş devir; None = tablo yok (tahmini kayıt). Hover bunun altındaysa dışdeğerleme
    omega_min_olculmus_rad_s: float | None = Field(default=None, gt=0)
    motor_kutle_kg: float = Pozitif
    pervane_kutle_kg: float = Pozitif
    esc_kutle_kg: float = Field(ge=0)
    motor_vida_araligi_mm: float = Pozitif
    zaman_sabiti_yukari_s: float = Pozitif
    zaman_sabiti_asagi_s: float = Pozitif
    tahmini: bool
    kaynak: str = Field(min_length=1)


class BataryaProfili(BaseModel):
    model_config = MODEL_AYAR
    sema_surumu: SemaSurumu
    id: str = Field(pattern=ID_DESENI)
    hucre: Hucre
    kapasite_mah: int = Field(gt=0)
    kutle_kg: float = Pozitif
    boyut_m: Vec3
    kaynak: str = Field(min_length=1)
