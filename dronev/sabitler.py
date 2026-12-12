"""Projenin değişmez sayıları (CLAUDE.md > Değişmez fizik kuralları)."""

G = 9.80665  # m/s²

AVIYONIK_KUTLE_KG = 0.160
AVIYONIK_BOYUT_M = (0.06, 0.06, 0.03)

# K28: hover kapısı itki oranına (hover itkisi / maksimum itki) uygulanır
HOVER_ITKI_MIN = 0.25
HOVER_ITKI_MAX = 0.70

ATALET_MIN = 1e-6  # kg·m²
UCGEN_TOLERANS = 1e-9  # göreli (K3)

INC_M = 0.0254
HAVA_YOGUNLUGU = 1.2041  # kg/m³, ardupilot_gazebo örnekleriyle aynı

# ArduPilot Quad-X, ENU (+X ileri, +Y sol): motor_no -> (x işareti, y işareti, yön)
QUAD_X = {
    1: (+1, -1, "CCW"),  # ön-sağ
    2: (-1, +1, "CCW"),  # arka-sol
    3: (+1, +1, "CW"),   # ön-sol
    4: (-1, -1, "CW"),   # arka-sağ
}
