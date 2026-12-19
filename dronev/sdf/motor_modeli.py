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


def thr_mdl_fac(c: float, n: int = 1001) -> float:
    """K38: PX4 THR_MDL_FAC (mixer_module FunctionMotors: bağıl itki = f·x² + (1−f)·x).

    gz_bridge çıkışı x∈[0,1] doğrusal olarak ω = ω_min + x(ω_max−ω_min)'e eşlenir (SIM_GZ_EC_MIN/MAX) ve
    MulticopterMotorModel'de T ∝ ω². Gerçek bağıl itki r(x) = (c + (1−c)x)², c = ω_min/ω_max. f, [0,1] aralığında
    eşit aralıklı noktalarda en küçük kareler ile bulunur: f = Σ(r−x)(x²−x) / Σ(x²−x)².
    """
    if not 0 <= c < 1:
        raise SdfHatasi(f"ω_min/ω_max oranı [0, 1) dışında: {c}")
    xs = [i / (n - 1) for i in range(n)]
    pay = sum(((c + (1 - c) * x) ** 2 - x) * (x * x - x) for x in xs)
    payda = sum((x * x - x) ** 2 for x in xs)
    return min(max(pay / payda, 0.0), 1.0)


class MmmStratejisi:
    """PX4: gz-sim-multicopter-motor-model-system; PX4 gz_bridge command/motor_speed (Actuators) yayınlar."""

    ad = MotorModeli.MMM

    def baglam(self, cb: CozulmusBuild, fs: FizikSonucu) -> dict:
        it = cb.itki
        w_max = it.omega_max_rad_s
        w_min = PX4_EC_MIN_ORANI * w_max
        u_hover = (fs.omega_hover_rad_s - w_min) / (w_max - w_min)
        fac = thr_mdl_fac(PX4_EC_MIN_ORANI)
        egri = cb.build.px4_itki_egrisi
        thr_hover = fac * u_hover**2 + (1 - fac) * u_hover if egri else u_hover
        return {"mmm": {
            "motor_sabiti": it.kf, "moment_sabiti": moment_sabiti(it.km, it.kf), "max_hiz": w_max,
            "t_yukari": it.zaman_sabiti_yukari_s, "t_asagi": it.zaman_sabiti_asagi_s,
            "surukleme": MMM_ROTOR_SURUKLEME, "yuvarlanma": MMM_YUVARLANMA_MOMENTI,
            "yavaslatma": MMM_GORSEL_YAVASLATMA,
            "ec_min": round(w_min), "ec_max": round(w_max),
            "thr_hover": min(max(thr_hover, 0.1), 0.8),
            "thr_mdl_fac": fac, "itki_egrisi": egri,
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
