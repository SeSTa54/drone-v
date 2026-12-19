"""Projenin değişmez sayıları (CLAUDE.md > Değişmez fizik kuralları)."""

import math

G = 9.80665  # m/s²

AVIYONIK_KUTLE_KG = 0.160
AVIYONIK_BOYUT_M = (0.06, 0.06, 0.03)

# K28: hover kapısı itki oranına (hover itkisi / maksimum itki) uygulanır
HOVER_ITKI_MIN = 0.25
HOVER_ITKI_MAX = 0.70

ATALET_MIN = 1e-6  # kg·m²
UCGEN_TOLERANS = 1e-9  # göreli (K3)

INC_M = 0.0254
# K77: beyan kaydı yokken en büyük pervane: komşu motorlar arası mesafe − uç açıklığı, 0.5" aşağı yuvarlanır.
# Açıklık katalogdaki beyan kayıtlarından: 17 beyandan 16'sında uç açıklığı ≥ 14.8 mm (hexa F550/S1000/Tarot 680-690/
# ZD850: 14.8–19.4 mm; tek istisna ZD550 8 mm). Eski kural (0.8 × komşu) hexa F550'de beyan 10" yerine 8.5" veriyordu.
PERVANE_UC_ACIKLIGI_M = 0.015


def pervane_ust_siniri_inc(komsu_m: float) -> float:
    return math.floor((komsu_m - PERVANE_UC_ACIKLIGI_M) / INC_M * 2) / 2
HAVA_YOGUNLUGU = 1.2041  # kg/m³, ardupilot_gazebo örnekleriyle aynı

# K32: ArduPilot AP_MotorsMatrix düzenleri. motor_no -> (açı, yön); açı derece, burundan saat yönünde (sağa pozitif),
# yani ENU'da x = r·cos(açı), y = −r·sin(açı). Yön pervanenin yukarıdan görünen dönüşü.
DUZENLER = {
    "quad_x": {1: (45, "CCW"), 2: (-135, "CCW"), 3: (-45, "CW"), 4: (135, "CW")},
    "quad_plus": {1: (90, "CCW"), 2: (-90, "CCW"), 3: (0, "CW"), 4: (180, "CW")},
    "hexa_x": {1: (90, "CW"), 2: (-90, "CCW"), 3: (-30, "CW"), 4: (150, "CCW"), 5: (30, "CCW"), 6: (-150, "CW")},
    "hexa_plus": {1: (0, "CW"), 2: (180, "CCW"), 3: (-120, "CW"), 4: (60, "CCW"), 5: (-60, "CCW"), 6: (120, "CW")},
    "octo_x": {1: (22.5, "CW"), 2: (-157.5, "CW"), 3: (67.5, "CCW"), 4: (157.5, "CCW"), 5: (-22.5, "CCW"),
               6: (-112.5, "CCW"), 7: (-67.5, "CW"), 8: (112.5, "CW")},
    "octo_plus": {1: (0, "CW"), 2: (180, "CW"), 3: (45, "CCW"), 4: (135, "CCW"), 5: (-45, "CCW"), 6: (-135, "CCW"),
                  7: (-90, "CW"), 8: (90, "CW")},
}
# ArduPilot FRAME_CLASS / FRAME_TYPE ve PX4 airframe @type
AP_FRAME = {"quad": (1, "Quadrotor"), "hexa": (2, "Hexarotor"), "octo": (3, "Octorotor")}


def duzen_motor_sayisi(duzen: str) -> int:
    return len(DUZENLER[duzen])


def duzen_hardpointleri(duzen: str, yaricap_m: float, z_m: float) -> list[dict]:
    """Merkezden yaricap_m uzaklıkta, düzene göre sıralı ve yönlü hardpoint sözlükleri."""
    import math

    hp = []
    for no, (aci, yon) in sorted(DUZENLER[duzen].items()):
        a = math.radians(aci)
        hp.append({"motor_no": no, "xyz_m": [round(yaricap_m * math.cos(a), 4) + 0.0,
                                             round(-yaricap_m * math.sin(a), 4) + 0.0, z_m], "yon": yon})
    return hp
