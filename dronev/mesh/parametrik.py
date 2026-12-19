"""Lisanslı CAD'i olmayan şaseler için ölçülerden görsel mesh (docs/arastirma/3d-sdf-donusum.md §10, yol 2).

Gövde plakası (govde_kutu_m) + her hardpoint'e kol + motor gövdesi silindiri. Birim ve eksen zaten doğru (ENU, m).
"""

from pathlib import Path

import numpy as np

from ..sema import Sase
from .hat import _trimesh

KOL_KESIT_M = (0.022, 0.012)   # genişlik, yükseklik
MOTOR_YARICAP_M = 0.014
MOTOR_BOY_M = 0.025


def parametrik_mesh(sase: Sase):
    trimesh = _trimesh()
    parcalar = [trimesh.creation.box(extents=sase.govde_kutu_m)]
    for h in sase.hardpointler:
        x, y, z = h.xyz_m
        L = float(np.hypot(x, y))
        kol = trimesh.creation.box(extents=(L, *KOL_KESIT_M))
        T = trimesh.transformations.rotation_matrix(np.arctan2(y, x), (0, 0, 1))
        T[:3, 3] = (x / 2, y / 2, z - KOL_KESIT_M[1] / 2)
        kol.apply_transform(T)
        motor = trimesh.creation.cylinder(radius=MOTOR_YARICAP_M, height=MOTOR_BOY_M, sections=24)
        motor.apply_translation((x, y, z - MOTOR_BOY_M / 2))
        parcalar += [kol, motor]
    return trimesh.util.concatenate(parcalar)


def parametrik_yaz(sase: Sase, hedef_dizin: Path) -> Path:
    hedef_dizin.mkdir(parents=True, exist_ok=True)
    yol = hedef_dizin / f"{sase.id}.dae"
    parametrik_mesh(sase).export(yol)
    return yol
