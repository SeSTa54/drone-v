"""Ortak tipler (sözleşme: docs/plan/faz-1.md §3.1)."""

from enum import Enum
from typing import Annotated

from pydantic import AfterValidator, ConfigDict

SEMA_SURUMU = "1.1"
# K42: 1.0 kayıtları okunurken 1.1'e göç ettirilir (alan bazlı köken); yazılan her kayıt 1.1
DESTEKLENEN_SURUMLER = ("1.0", "1.1")

MODEL_AYAR = ConfigDict(extra="forbid", frozen=True)

Vec3 = tuple[float, float, float]


def _simetrik(m):
    for i in range(3):
        for j in range(3):
            if abs(m[i][j] - m[j][i]) > 1e-12:
                raise ValueError(f"atalet matrisi simetrik değil: [{i}][{j}]={m[i][j]} ≠ [{j}][{i}]={m[j][i]}")
    return m


Matris3 = Annotated[tuple[Vec3, Vec3, Vec3], AfterValidator(_simetrik)]


def surum_kontrol(v: str) -> str:
    if v not in DESTEKLENEN_SURUMLER:
        raise ValueError(f"sema_surumu '{v}' desteklenmiyor, beklenen {DESTEKLENEN_SURUMLER}")
    return v


SemaSurumu = Annotated[str, AfterValidator(surum_kontrol)]


class Koken(str, Enum):
    """K42: bir alan değerinin nereden geldiği. Bilinmeyen değer None bırakılır, köken yazılmaz."""
    OLCULMUS = "olculmus"  # bu proje içinde doğrudan ölçüldü (tartı, kumpas, itki standı)
    BEYAN = "beyan"        # üretici veya üçüncü taraf kaynağın beyan ettiği değer (yalnız birim dönüşümü)
    HESAP = "hesap"        # ölçülmüş/beyan edilmiş verilerden açık bir yöntemle türetildi (eğri uydurma, geometri)
    TAHMIN = "tahmin"      # varsayım, benzer parçadan aktarma veya mertebe kestirimi


class Yon(str, Enum):
    CW = "CW"
    CCW = "CCW"


class Hucre(str, Enum):
    S3 = "3S"
    S4 = "4S"
    S6 = "6S"


class Kategori(str, Enum):
    MULTIROTOR = "multirotor"
    SABIT_KANAT = "sabit_kanat"


class FrameDuzeni(str, Enum):
    QUAD_X = "quad_x"
    QUAD_PLUS = "quad_plus"
    HEXA_X = "hexa_x"
    HEXA_PLUS = "hexa_plus"
    OCTO_X = "octo_x"
    OCTO_PLUS = "octo_plus"


class Otopilot(str, Enum):
    PX4 = "px4"              # K23: birincil hedef (PX4 v1.18 SITL)
    ARDUPILOT = "ardupilot"  # ikincil


class MotorModeli(str, Enum):
    LIFT_DRAG = "lift_drag"
    MMM = "multicopter_motor_model"


class DogrulukModu(str, Enum):
    """K79: fizik sonucunun hangi kanıt düzeyini istediği (PHYSICAL_ASSUMPTIONS_AUDIT.md §7). None = prototype."""
    STRICT = "strict"            # kritik alanlarda etkin köken tahmin olamaz
    ENGINEERING = "engineering"  # tahmin aralıklarla taşınır; kapılar Monte Carlo ile ≥ %95 olasılıkla geçmeli
    PROTOTYPE = "prototype"      # bugünkü davranış: tek değerli kapılar, tahmin uyarısı
