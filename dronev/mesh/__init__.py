"""3D mesh → Gazebo görsel/çarpışma geometrisi hattı (doküman Aşama 1A, Problem 2).

İlke: mesh yalnızca görüntü ve çarpışma kutusu içindir; kütle ve atalet veritabanından gelir (K26).
"""

from .hat import MeshRaporu, mesh_isle
from .kaynak import MeshHatasi, mesh_dosyasi
from .parametrik import parametrik_mesh, parametrik_yaz

__all__ = ["MeshHatasi", "MeshRaporu", "mesh_dosyasi", "mesh_isle", "parametrik_mesh", "parametrik_yaz"]
