"""K76: katalogdaki gerçek mesh'li şaselerde CAD taslağı (K64/K75) ile katalog kaydının çapraz denetimi.

Amaç, CAD → kayıt zincirini X500 dışındaki gövdelerde (parçalı DAE/STL/SCAD montajları, tek parça DAE, hexa) sınamak
ve iki bağımsız kaynağın (mesh geometrisi ↔ üreticinin beyan ettiği dingil/kayıt) tutarlılığını ölçmektir.
Parçalı kayıtlarda parçalar kaydın kendi montaj pozlarıyla bir sahneye (GLB) yerleştirilir; düğüm adı parça dosya adıdır
(malzeme sınıfı addan çıkar). Taslağa kaydın beyan kütlesi, MTOW'u ve vida aralığı verilir; böylece fark yalnız
geometriden gelir.

Karşılaştırılan: düzen, motor yarıçapı (eksen dönüşünden bağımsız), hardpoint z'si ve gövde kutusu. Hiçbiri kaydı
değiştirmez; sonuç rapordur. Kabul ölçütü (varsayılan): düzen aynı ve motor yarıçapı farkı ≤ max(%3, 6 mm); 6 mm K61 geometrik tespitin
gerçek mesh'lerde ölçülen doğruluğudur (küçük gövdede %3 bundan sıkı kalır).
"""

import hashlib
from pathlib import Path

import numpy as np

from ..sema import Sase
from .cad_taslak import cad_taslagi
from .hat import MeshHatasi, _poz_matrisi, _trimesh, mesh_dosyasi, yukle
from .kaynak import onbellek_dizini

YARICAP_TOLERANSI = 0.03
YARICAP_TOLERANSI_M = 0.006   # K61 geometrik tespitin gerçek mesh'lerdeki doğruluğu (0–6 mm)


def katalog_sahnesi(sase: Sase, veri_koku: Path) -> Path:
    """Kaydın mesh'ini cad_taslagi'nin okuyacağı dosyaya çevirir. Tek parçalıda indirilen dosya; parçalıda parçalar
    montaj pozlarıyla adlandırılmış düğümler olarak bir GLB sahnesine yazılır (önbellekte)."""
    mk = sase.mesh
    if mk is None:
        raise MeshHatasi(f"{sase.id}: mesh kaydı yok")
    if not mk.parcalar:
        return mesh_dosyasi(mk.yol_veya_url, mk.sha256, veri_koku)
    h = hashlib.sha256(b"".join(p.model_dump_json().encode() for p in mk.parcalar)).hexdigest()[:20]
    hedef = onbellek_dizini() / "capraz" / f"{h}.glb"
    if not hedef.exists():
        trimesh = _trimesh()
        sahne = trimesh.Scene()
        for i, p in enumerate(mk.parcalar):
            m = yukle(mesh_dosyasi(p.yol_veya_url, p.sha256, veri_koku))
            m.apply_scale(p.olcek)
            m.apply_transform(_poz_matrisi(p.xyz_m, p.rpy_rad))
            ad = f"{Path(p.yol_veya_url).stem} {i}"
            sahne.add_geometry(m, node_name=ad, geom_name=ad)
        hedef.parent.mkdir(parents=True, exist_ok=True)
        sahne.export(str(hedef))
    return hedef


def capraz_denetim(sase: Sase, veri_koku: Path, tolerans: float = YARICAP_TOLERANSI) -> dict:
    mk = sase.mesh
    yol = katalog_sahnesi(sase, veri_koku)
    ileri = "+x" if mk.ileri_eksen == "otomatik" else mk.ileri_eksen
    taslak, notlar = cad_taslagi(yol, f"{sase.id}_capraz", sase.ad, lisans=mk.lisans, kaynak=mk.kaynak,
                                 yukari=mk.yukari_eksen, ileri=ileri, bos_kutle_kg=sase.bos_kutle_kg,
                                 mtow_kg=sase.mtow_kg, vida_mm=list(sase.motor_vida_araligi_mm))
    r_t = float(np.mean([np.hypot(*h["xyz_m"][:2]) for h in taslak["hardpointler"]]))
    r_k = float(np.mean([np.hypot(*h.xyz_m[:2]) for h in sase.hardpointler]))
    z_t = float(np.mean([h["xyz_m"][2] for h in taslak["hardpointler"]]))
    z_k = float(np.mean([h.xyz_m[2] for h in sase.hardpointler]))
    duzen_k = getattr(sase.frame_duzeni, "value", sase.frame_duzeni)
    duzen_ayni = taslak["frame_duzeni"] == duzen_k
    goreli = (r_t - r_k) / r_k
    return {
        "id": sase.id, "duzen_taslak": taslak["frame_duzeni"], "duzen_katalog": duzen_k,
        "r_taslak_m": round(r_t, 4), "r_katalog_m": round(r_k, 4), "r_fark_mm": round(1000 * (r_t - r_k), 1),
        "r_goreli": round(goreli, 4), "hardpoint_z_fark_mm": round(1000 * (z_t - z_k), 1),
        "govde_kutu_taslak_m": taslak["govde_kutu_m"], "govde_kutu_katalog_m": list(sase.govde_kutu_m),
        "gecti": duzen_ayni and abs(r_t - r_k) <= max(tolerans * r_k, YARICAP_TOLERANSI_M), "notlar": notlar,
    }
