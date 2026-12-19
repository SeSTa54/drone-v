"""ENU/NED ve FLU/FRD dönüşümleri (saf NumPy, ROS 2 gerektirmez).

Kural (CLAUDE.md): model SDF'leri ENU/FLU, PX4 NED/FRD. PX4 Gazebo köprüsü (gz_bridge) dünyayı
x=Doğu, y=Kuzey, z=Yukarı kabul eder; NED = (y, x, -z). Gövde: FRD = (x, -y, -z) FLU'dan.
Kuaterniyonlar [w, x, y, z] sırasındadır (px4_msgs VehicleOdometry.q ve gz.msgs.Quaternion ile aynı
anlam: gövdeden referans çerçevesine dönüş). Bağımsız referans: px4_ros_com `frame_transforms`
(BSD-3) aynı matrisleri kullanır; kod oradan kopyalanmadı, dönüşüm burada ilk ilkelerden yazıldı.
"""

from __future__ import annotations

import math

import numpy as np

# ENU <- NED (ve NED <- ENU, kendi tersi): x/y yer değiştirir, z işaret değiştirir.
R_ENU_NED = np.array([[0.0, 1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, -1.0]])
# FRD <- FLU (kendi tersi): y ve z işaret değiştirir.
R_FRD_FLU = np.diag([1.0, -1.0, -1.0])


def ned_to_enu(v) -> np.ndarray:
    return R_ENU_NED @ np.asarray(v, dtype=float)


def enu_to_ned(v) -> np.ndarray:
    return R_ENU_NED @ np.asarray(v, dtype=float)


def frd_to_flu(v) -> np.ndarray:
    return R_FRD_FLU @ np.asarray(v, dtype=float)


def flu_to_frd(v) -> np.ndarray:
    return R_FRD_FLU @ np.asarray(v, dtype=float)


def quat_to_rot(q) -> np.ndarray:
    """[w, x, y, z] birim kuaterniyon -> 3x3 dönüş matrisi (aktif; gövde -> referans)."""
    w, x, y, z = (float(c) for c in q)
    n = math.sqrt(w * w + x * x + y * y + z * z)
    if n < 1e-12:
        raise ValueError("sıfır kuaterniyon")
    w, x, y, z = w / n, x / n, y / n, z / n
    return np.array(
        [
            [1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
            [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
            [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)],
        ]
    )


def rot_to_quat(r) -> np.ndarray:
    """3x3 dönüş matrisi -> [w, x, y, z], w >= 0 (Shepperd yöntemi)."""
    m = np.asarray(r, dtype=float)
    tr = np.trace(m)
    if tr > 0:
        s = math.sqrt(tr + 1.0) * 2
        q = [0.25 * s, (m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s]
    elif m[0, 0] > m[1, 1] and m[0, 0] > m[2, 2]:
        s = math.sqrt(1.0 + m[0, 0] - m[1, 1] - m[2, 2]) * 2
        q = [(m[2, 1] - m[1, 2]) / s, 0.25 * s, (m[0, 1] + m[1, 0]) / s, (m[0, 2] + m[2, 0]) / s]
    elif m[1, 1] > m[2, 2]:
        s = math.sqrt(1.0 + m[1, 1] - m[0, 0] - m[2, 2]) * 2
        q = [(m[0, 2] - m[2, 0]) / s, (m[0, 1] + m[1, 0]) / s, 0.25 * s, (m[1, 2] + m[2, 1]) / s]
    else:
        s = math.sqrt(1.0 + m[2, 2] - m[0, 0] - m[1, 1]) * 2
        q = [(m[1, 0] - m[0, 1]) / s, (m[0, 2] + m[2, 0]) / s, (m[1, 2] + m[2, 1]) / s, 0.25 * s]
    q = np.array(q)
    q /= np.linalg.norm(q)
    return q if q[0] >= 0 else -q


def q_ned_frd_to_enu_flu(q_ned_frd) -> np.ndarray:
    """PX4 yönelimi (FRD gövde -> NED) -> ROS/Gazebo yönelimi (FLU gövde -> ENU)."""
    return rot_to_quat(R_ENU_NED @ quat_to_rot(q_ned_frd) @ R_FRD_FLU)


def q_enu_flu_to_ned_frd(q_enu_flu) -> np.ndarray:
    return rot_to_quat(R_ENU_NED @ quat_to_rot(q_enu_flu) @ R_FRD_FLU)


def yaw_from_quat(q) -> float:
    """Referans çerçevesinin z ekseni etrafındaki sapma (rad, ZYX Euler)."""
    r = quat_to_rot(q)
    return math.atan2(r[1, 0], r[0, 0])


def yaw_ned_to_enu(yaw_ned: float) -> float:
    """NED sapması (kuzeyden saat yönünde) -> ENU sapması (doğudan saat tersine)."""
    return wrap_pi(math.pi / 2 - yaw_ned)


def wrap_pi(a: float) -> float:
    return (a + math.pi) % (2 * math.pi) - math.pi


def quat_mul(a, b) -> np.ndarray:
    w1, x1, y1, z1 = a
    w2, x2, y2, z2 = b
    return np.array([
        w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2,
        w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
        w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
        w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2,
    ])


def quat_angle_between(q1, q2) -> float:
    """İki yönelim arasındaki en küçük açı (rad); atan2 ile küçük açılarda da hassas."""
    a = np.asarray(q1, float) / np.linalg.norm(q1)
    b = np.asarray(q2, float) / np.linalg.norm(q2)
    d = quat_mul(np.array([a[0], -a[1], -a[2], -a[3]]), b)
    return 2 * math.atan2(float(np.linalg.norm(d[1:])), abs(float(d[0])))
