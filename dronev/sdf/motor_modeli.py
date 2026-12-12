"""Motor modeli stratejileri: FizikSonucu + veri -> şablon bağlamı (K2, K13)."""


from ..hatalar import SdfHatasi
from ..sabitler import HAVA_YOGUNLUGU, INC_M
from ..sema import CozulmusBuild, FizikSonucu, MotorModeli

# ardupilot_gazebo iris_with_ardupilot örneğindeki kanat profili ve PID değerleri (LGPL-3.0, referans)
LD_A0 = 0.3
LD_ALPHA_STALL = 1.4
LD_CLA = 4.25
LD_CDA = 0.10
CP_ORANI = 0.66  # kanat basınç merkezi / pervane yarıçapı (iris: 0.084 / 0.127)
PID_P = 0.20
PID_CMD_MAX = 2.5


class LiftDragStratejisi:
    ad = MotorModeli.LIFT_DRAG

    def baglam(self, cb: CozulmusBuild, fs: FizikSonucu) -> dict:
        r = cb.itki.pervane_inc * INC_M / 2
        cp = CP_ORANI * r
        alan = cb.itki.kf / (HAVA_YOGUNLUGU * cp * cp * LD_CLA * LD_A0)
        return {
            "ld": {"a0": LD_A0, "alpha_stall": LD_ALPHA_STALL, "cla": LD_CLA, "cda": LD_CDA,
                   "area": alan, "rho": HAVA_YOGUNLUGU, "cp_m": cp},
            "pid": {"p": PID_P, "cmd_max": PID_CMD_MAX},
        }

    @staticmethod
    def kanatlar(yon: str, cp: float) -> list[dict]:
        # CCW (+z etrafında): +x'teki kanat +y yönünde ilerler. CW tersi.
        s = 1 if yon == "CCW" else -1
        return [{"cp": (cp, 0.0, 0.0), "ileri": (0.0, float(s), 0.0)},
                {"cp": (-cp, 0.0, 0.0), "ileri": (0.0, float(-s), 0.0)}]

    @staticmethod
    def tahmini_itki(alan: float, cp: float, omega: float) -> float:
        """Kalibrasyonun ters kontrolü: iki kanadın toplam kaldırma kuvveti (N)."""
        return HAVA_YOGUNLUGU * cp * cp * alan * LD_CLA * LD_A0 * omega * omega


# PX4-gazebo-models x500 örneğindeki değerler (BSD-3-Clause, referans)
MMM_ROTOR_SURUKLEME = 8.06428e-05
MMM_YUVARLANMA_MOMENTI = 1e-06
MMM_GORSEL_YAVASLATMA = 10
PX4_EC_MIN_ORANI = 0.15  # x500: SIM_GZ_EC_MIN 150 / MAX 1000


class MmmStratejisi:
    """PX4: gz-sim-multicopter-motor-model-system; PX4 gz_bridge command/motor_speed (Actuators) yayınlar."""

    ad = MotorModeli.MMM

    def baglam(self, cb: CozulmusBuild, fs: FizikSonucu) -> dict:
        it = cb.itki
        w_max = it.omega_max_rad_s
        w_min = PX4_EC_MIN_ORANI * w_max
        u_hover = (fs.omega_hover_rad_s - w_min) / (w_max - w_min)
        return {"mmm": {
            "motor_sabiti": it.kf, "moment_sabiti": moment_sabiti(it.km, it.kf), "max_hiz": w_max,
            "t_yukari": it.zaman_sabiti_yukari_s, "t_asagi": it.zaman_sabiti_asagi_s,
            "surukleme": MMM_ROTOR_SURUKLEME, "yuvarlanma": MMM_YUVARLANMA_MOMENTI,
            "yavaslatma": MMM_GORSEL_YAVASLATMA,
            "ec_min": round(w_min), "ec_max": round(w_max),
            "thr_hover": min(max(u_hover, 0.1), 0.8),
        }}


def strateji_sec(m: MotorModeli):
    if m == MotorModeli.LIFT_DRAG:
        return LiftDragStratejisi()
    if m == MotorModeli.MMM:
        return MmmStratejisi()
    raise SdfHatasi(f"bilinmeyen motor modeli: {m}")


def moment_sabiti(km: float, kf: float) -> float:
    """K12: gz-sim momentConstant = km / kf (m)."""
    return km / kf
