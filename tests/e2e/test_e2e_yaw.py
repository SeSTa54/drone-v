"""EKF yaw sapması bulgusunun (rapor 6.1) saf matematik kontrolleri: gz-sim 8 manyetometre + GZBridge eşlemesi."""

import math

import numpy as np
import pytest

yaw_deney = pytest.importorskip("dronev_e2e.yaw_deney")
from dronev_e2e import frames


def _gz_bridge_mag(psi_enu: float, decl: float, incl: float = math.radians(63.25), f: float = 0.481):
    """gz-sim 8: NED alan vektörü ENU dünya pozuyla döndürülür; GZBridge (−y, −x, z) ile FRD'ye çevirir."""
    h = f * math.cos(incl)
    field = np.array([h * math.cos(decl), h * math.sin(decl), h * math.tan(incl)])  # NED, ama ENU gibi kullanılır
    c, s = math.cos(psi_enu), math.sin(psi_enu)
    body = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) @ field  # dünya → gövde (FLU)
    return -body[1], -body[0], body[2]


@pytest.mark.parametrize("psi_ned_deg", [0.0, 37.0, 90.0, 181.0, -120.0])
def test_gz_mag_sapma_isareti_ters(psi_ned_deg):
    d = math.radians(2.56)
    psi_ned = math.radians(psi_ned_deg)
    psi_enu = math.pi / 2 - psi_ned
    mx, my, mz = _gz_bridge_mag(psi_enu, d)
    yaw_mag = yaw_deney._tilt_comp_heading(mx, my, mz, 0.0, 0.0)
    # PX4'ün gördüğü etkin sapma D_sim = gerçek − manyetik = −d (işaret ters), her yönde aynı
    assert math.degrees(frames.wrap_pi(psi_ned - yaw_mag)) == pytest.approx(-2.56, abs=1e-6)


def test_egim_duzeltmesi_duz_durusta_yon():
    # FRD'de manyetik kuzey ileri bakarken: x>0, y=0 → yaw 0; doğuya bakarken kuzey solda (y<0) → yaw +90°
    assert yaw_deney._tilt_comp_heading(0.2, 0.0, 0.4, 0.0, 0.0) == pytest.approx(0.0)
    assert math.degrees(yaw_deney._tilt_comp_heading(0.0, -0.2, 0.4, 0.0, 0.0)) == pytest.approx(90.0)
