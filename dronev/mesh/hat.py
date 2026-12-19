"""Mesh hattı (docs/arastirma/3d-sdf-donusum.md §10):
oku → onar → birim/ölçek → eksen (yukarı + ileri) → orijin → sadeleştir → çarpışma kutusu → atalet şekli → .dae

İlke (K26): mesh kütle kaynağı değildir. Atalet *şekli* mesh'ten, kütle veritabanından (Sase.bos_kutle_kg) gelir ve
`tahmini` işaretlenir; motor, batarya ve aviyonik fizik modülünde ayrıca eklenir.
"""

from dataclasses import asdict, dataclass, field
from pathlib import Path

import numpy as np

from ..sabitler import ATALET_MIN
from ..sema import MeshKaynagi, Sase
from .kaynak import MeshHatasi

BIRIM_CARPANI = {"m": 1.0, "cm": 0.01, "mm": 0.001, "inc": 0.0254}
EKSENLER = {"+x": (1, 0, 0), "-x": (-1, 0, 0), "+y": (0, 1, 0), "-y": (0, -1, 0), "+z": (0, 0, 1), "-z": (0, 0, -1)}


@dataclass
class MeshRaporu:
    kaynak: str
    ucgen_once: int
    ucgen_sonra: int
    birim_olcegi: float
    olcek_yontemi: str
    yaw_derece: int
    boyut_m: tuple
    su_gecirmez: bool
    gorsel_dosya: str
    carpisma_kutusu_m: tuple
    atalet_3x3: tuple | None       # boş şase, kendi CoG'sinde (base_link eksenleri)
    cog_m: tuple | None
    hardpoint_sapma_m: float       # her hardpoint'in en yakın mesh noktasına uzaklığının en büyüğü
    uyarilar: list = field(default_factory=list)

    def sozluk(self) -> dict:
        return asdict(self)


def _trimesh():
    try:
        import trimesh
    except ImportError as e:  # pragma: no cover
        raise MeshHatasi("mesh hattı için `pip install -e .[mesh]` gerekli (trimesh, fast-simplification, pycollada)") from e
    return trimesh


def yukle(yol: Path):
    trimesh = _trimesh()
    try:
        sahne = trimesh.load(str(yol), force="scene")  # STEP için cascadio kurulu olmalı
    except Exception as e:  # trimesh çok çeşitli hata türleri fırlatır
        ipucu = " (STEP için `pip install cascadio`)" if yol.suffix.lower() in (".step", ".stp") else ""
        raise MeshHatasi(f"{yol.name} okunamadı{ipucu}: {e}") from e
    mesh = sahne.to_geometry()
    if mesh is None or len(mesh.faces) == 0:
        raise MeshHatasi(f"{yol.name}: üçgen içermiyor")
    return mesh


def onar(mesh):
    # K48: CAD dışa aktarımları sert kenarlarda köşeyi her normal için ayrı yazar; normal/doku ayrımı gözetilmeden
    # birleştirilmezse yüzey yüz binlerce açık kenara bölünür (X500: 122 744 → 124) ve sadeleştirme parçaları çökertir
    mesh.merge_vertices(merge_tex=True, merge_norm=True)
    mesh.update_faces(mesh.nondegenerate_faces())
    mesh.update_faces(mesh.unique_faces())
    mesh.remove_unreferenced_vertices()
    mesh.fix_normals()
    if not mesh.is_watertight:
        mesh.fill_holes()
    return mesh


SADELESTIRME_TOLERANSI = 0.01   # K48: iki yönlü yüzey sapmasının %99'u ≤ sınır kutusu köşegeninin %1'i
SADELESTIRME_ORNEK = 30000


def yuzey_sapmasi(a, b, n: int = SADELESTIRME_ORNEK) -> float:
    """İki yüzey arasındaki iki yönlü sapmanın %99'luk değeri (m). Yoğun yüzey örneklemesi + en yakın komşu
    (rtree gerektirmez; ölçüm tabanı ≈ örnek aralığı)."""
    from scipy.spatial import cKDTree

    trimesh = _trimesh()
    pa, _ = trimesh.sample.sample_surface(a, n, seed=1)
    pb, _ = trimesh.sample.sample_surface(b, n, seed=1)
    return float(max(np.percentile(cKDTree(pb).query(pa)[0], 99), np.percentile(cKDTree(pa).query(pb)[0], 99)))


def sadelestir(mesh, hedef: int):
    """K48: hedef üçgen sayısına en az üçgenle inen ve geometri toleransını sağlayan sadeleştirme.

    Önceki yöntem (varsayılan agresiflikte art arda geçişler) F450 CAD'inde kolları yok etti: üçgen sayısı tek ölçüt
    olunca ince parçalar çöküyordu. Agresiflik yüksekten düşüğe denenir; iki yönlü yüzey sapması
    SADELESTIRME_TOLERANSI × köşegen altında kalan ilk (en az üçgenli) sonuç alınır. Hiçbiri sağlamazsa (None) mesh
    olduğu gibi döner. Döner: (mesh, sapma_m | None)."""
    tol = SADELESTIRME_TOLERANSI * float(np.linalg.norm(mesh.extents))
    for agresiflik in (7, 5, 4, 3, 2, 1):
        aday = mesh.simplify_quadric_decimation(face_count=hedef, aggression=agresiflik)
        if len(aday.faces) >= len(mesh.faces):
            break
        sapma = yuzey_sapmasi(mesh, aday)
        if sapma <= tol:
            return aday, sapma
    return mesh, None


def eksen_matrisi(yukari: str, ileri: str) -> np.ndarray:
    """Kaynak çerçevedeki (yukarı, ileri) eksenlerini ENU (+Z, +X)'e taşıyan 4x4 matris."""
    z, x = np.array(EKSENLER[yukari], float), np.array(EKSENLER[ileri], float)
    if abs(z @ x) > 1e-9:
        raise MeshHatasi(f"yukarı ({yukari}) ve ileri ({ileri}) eksenleri dik olmalı")
    T = np.eye(4)
    T[:3, :3] = np.vstack([x, np.cross(z, x), z])
    return T


def referans_acikligi(sase: Sase) -> float:
    xy = np.array([h.xyz_m[:2] for h in sase.hardpointler])
    return float(max(np.linalg.norm(a - b) for a in xy for b in xy))


def olcek_bul(ham_aciklik: float, beklenen_m: float, birim: str) -> tuple[float, str]:
    if birim != "otomatik":
        return BIRIM_CARPANI[birim], f"belirtilen birim: {birim}"
    ad, c = min(BIRIM_CARPANI.items(), key=lambda kv: abs(np.log(ham_aciklik * kv[1] / beklenen_m)))
    return c, f"otomatik: {ad} (yatay açıklık {ham_aciklik:.4g} → {ham_aciklik * c:.3f} m, dingil ≈{beklenen_m:.3f} m)"


def hardpoint_sapmasi(mesh, sase: Sase, ornek: int = 20000) -> float:
    """Her hardpoint'in mesh yüzeyine yaklaşık en kısa uzaklığının en büyüğü (rtree gerektirmez)."""
    trimesh = _trimesh()
    yuzey, _ = trimesh.sample.sample_surface(mesh, ornek, seed=0)
    bulut = np.vstack([mesh.vertices, yuzey])
    noktalar = np.array([h.xyz_m for h in sase.hardpointler])
    mesafe = np.sqrt(((noktalar[:, None, :] - bulut[None, :, :]) ** 2).sum(-1)).min(axis=1)
    return float(mesafe.max())


def montaj_yuksekligi(mesh, sase: Sase, yaricap_m: float = 0.02, ornek: int = 40000) -> float | None:
    """Hardpoint'lerin yatay yakınındaki mesh'in üst yüzü (motor montaj yüzeyi), hardpoint'ler üzerinden medyan.

    Mesh üstü her zaman montaj yüzeyi değildir (X500'de GPS direği/üst plaka 2.6 cm yukarıda). Bir hardpoint'in
    yakınında yeterli yüzey yoksa None (çağıran sınır kutusu üstüne geri düşer).
    """
    trimesh = _trimesh()
    yuzey, _ = trimesh.sample.sample_surface(mesh, ornek, seed=0)
    bulut = np.vstack([mesh.vertices, yuzey])
    tepeler = []
    for h in sase.hardpointler:
        yakin = bulut[np.hypot(bulut[:, 0] - h.xyz_m[0], bulut[:, 1] - h.xyz_m[1]) < yaricap_m]
        if len(yakin) < 20:
            return None
        tepeler.append(float(yakin[:, 2].max()))
    return float(np.median(tepeler))


def _yaw(derece: int) -> np.ndarray:
    a = np.radians(derece)
    T = np.eye(4)
    T[:2, :2] = [[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]
    return T


def mesh_isle(yol: Path, mk: MeshKaynagi, sase: Sase, hedef_dizin: Path) -> MeshRaporu:
    mesh = onar(yukle(yol))
    once = len(mesh.faces)
    uyarilar = []

    # 1) Yukarı ekseni +Z (ileri henüz bilinmiyorsa geçici olarak +x varsayılır, aşağıda yaw ile düzeltilir)
    ileri = mk.ileri_eksen if mk.ileri_eksen != "otomatik" else next(
        e for e in ("+x", "+y", "+z") if abs(np.dot(EKSENLER[e], EKSENLER[mk.yukari_eksen])) < 1e-9)
    mesh.apply_transform(eksen_matrisi(mk.yukari_eksen, ileri))

    # 2) Birim / ölçek (SDF <scale> çarpanı da dahil, PX4 VTOL 0.001 ve Cessna 0.1 örnekleri)
    mesh.apply_scale(mk.olcek_carpani)
    ham = mesh.bounds[1] - mesh.bounds[0]
    beklenen = referans_acikligi(sase)
    birim_olcegi, yontem = olcek_bul(float(np.hypot(ham[0], ham[1])), beklenen, mk.birim)
    mesh.apply_scale(birim_olcegi)

    # 3) Orijin: yatayda sınır kutusu merkezi, düşeyde hardpoint düzlemi (motor montaj yüzeyi = mesh üstü)
    b = mesh.bounds
    z_hp = float(np.mean([h.xyz_m[2] for h in sase.hardpointler]))
    mesh.apply_translation([-(b[0][0] + b[1][0]) / 2, -(b[0][1] + b[1][1]) / 2, z_hp - b[1][2]])
    mesh.apply_translation(mk.ofset_m)

    # 4) İleri yön: otomatikse 0/90/180/270° içinden hardpoint'lere en yakın olanı
    yaw = 0
    if mk.ileri_eksen == "otomatik":
        skorlar = {d: hardpoint_sapmasi(mesh.copy().apply_transform(_yaw(d)), sase) for d in (0, 90, 180, 270)}
        yaw = min(skorlar, key=skorlar.get)
        mesh.apply_transform(_yaw(yaw))
        en_iyi, ikinci = sorted(skorlar.values())[:2]
        if ikinci - en_iyi < 1e-3:
            uyarilar.append("ileri yön simetri nedeniyle belirsiz (X şasede normal); burun +X kabul edildi")

    # 5) Düşey ince ayar: mesh üstü yerine hardpoint çevresindeki montaj yüzeyi hardpoint düzlemine oturur
    if not any(mk.ofset_m) and (tepe := montaj_yuksekligi(mesh, sase)) is not None and abs(z_hp - tepe) > 1e-4:
        mesh.apply_translation([0.0, 0.0, z_hp - tepe])
        uyarilar.append(f"montaj yüzeyi mesh üstünden {(z_hp - tepe) * 100:+.1f} cm "
                        "kaydırılarak hardpoint düzlemine oturtuldu")

    boyut = mesh.bounds[1] - mesh.bounds[0]
    aciklik = float(np.hypot(boyut[0], boyut[1]))
    if not 0.8 * beklenen <= aciklik <= 2.0 * beklenen:
        uyarilar.append(f"mesh yatay açıklığı {aciklik:.3f} m, dingil mesafesi {beklenen:.3f} m ile uyumsuz")
    if boyut[2] > max(boyut[0], boyut[1]):
        uyarilar.append("Z en uzun kenar: yukarı ekseni yanlış olabilir")
    sapma = hardpoint_sapmasi(mesh, sase)
    if sapma > 0.01:
        uyarilar.append(f"hardpoint–mesh sapması {sapma * 100:.1f} cm > 1 cm")

    # 6) Atalet şekli: homojen yoğunluk, kütle veritabanından (K26)
    atalet = cog = None
    if mesh.is_watertight and mesh.volume > 0:
        m = mesh.copy()
        m.density = sase.bos_kutle_kg / m.volume
        I = np.asarray(m.moment_inertia)
        if np.min(np.diag(I)) > ATALET_MIN:
            atalet = tuple(tuple(float(v) for v in r) for r in (I + I.T) / 2)
            cog = tuple(float(v) for v in m.center_mass)
    else:
        uyarilar.append("mesh su geçirmez değil: atalet mesh'ten hesaplanmadı, parametrik yaklaşım kullanılır")

    # 7) Sadeleştirme (görsel)
    if len(mesh.faces) > mk.max_ucgen:
        try:
            mesh, sapma = sadelestir(mesh, mk.max_ucgen)
            if sapma is None:
                uyarilar.append("hiçbir sadeleştirme geometri toleransını sağlamadı: mesh sadeleştirilmeden kullanıldı")
        except (ImportError, ValueError) as e:
            uyarilar.append(f"sadeleştirilemedi ({e}); `pip install fast-simplification`")
    if len(mesh.faces) > mk.max_ucgen * 1.05:
        uyarilar.append(f"üçgen sayısı {len(mesh.faces)} > {mk.max_ucgen}: VirGL'de RTF düşebilir")

    hedef_dizin.mkdir(parents=True, exist_ok=True)
    gorsel = hedef_dizin / f"{sase.id}.dae"
    mesh.export(gorsel)
    return MeshRaporu(
        kaynak=mk.yol_veya_url, ucgen_once=once, ucgen_sonra=len(mesh.faces), birim_olcegi=birim_olcegi,
        olcek_yontemi=yontem, yaw_derece=yaw, boyut_m=tuple(float(x) for x in boyut),
        su_gecirmez=bool(mesh.is_watertight), gorsel_dosya=gorsel.name,
        carpisma_kutusu_m=tuple(float(x) for x in boyut), atalet_3x3=atalet, cog_m=cog,
        hardpoint_sapma_m=sapma, uyarilar=uyarilar)
