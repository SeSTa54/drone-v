"""Mesh hattı (docs/arastirma/3d-sdf-donusum.md §10):
oku → onar → birim/ölçek → eksen (yukarı + ileri) → orijin → sadeleştir → çarpışma kutusu → atalet şekli → .dae

İlke (K26): mesh kütle kaynağı değildir. Atalet *şekli* mesh'ten, kütle veritabanından (Sase.bos_kutle_kg) gelir ve
`tahmini` işaretlenir; motor, batarya ve aviyonik fizik modülünde ayrıca eklenir.
"""

import hashlib
import os
from dataclasses import asdict, dataclass, field
from pathlib import Path

import numpy as np

from ..sabitler import ATALET_MIN
from ..sema import MeshKaynagi, Sase
from .kaynak import MeshHatasi, _sha256, mesh_dosyasi, onbellek_dizini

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
    renkli: bool                   # K52: DAE kendi parça malzemelerini taşır (SDF malzeme basmaz)
    carpisma_kutusu_m: tuple
    carpisma_merkezi_m: tuple      # K49: sınır kutusu merkezi (base_link çerçevesi)
    atalet_3x3: tuple | None       # boş şase, kendi CoG'sinde (base_link eksenleri)
    cog_m: tuple | None
    hardpoint_sapma_m: float       # her hardpoint'in en yakın mesh noktasına uzaklığının en büyüğü
    # K50: su geçirmez olmayan mesh için düzgün alan yoğunluklu ince kabuk ataleti (yalnız karşılaştırma, kayda yazılmaz)
    atalet_kabuk_3x3: tuple | None = None
    cog_kabuk_m: tuple | None = None
    atalet_parametrik_3x3: tuple | None = None   # aynı şasenin parametrik (kutu + çubuk kol) ataleti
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
    renkli = False
    for ad, g in sahne.geometry.items():
        if not hasattr(g, "faces") or len(g.faces) == 0:
            continue
        renk = _parca_rengi(ad, g)
        renkli |= renk is not None
        g.visual = trimesh.visual.ColorVisuals(g, face_colors=renk if renk is not None else VARSAYILAN_RENK)
    mesh = sahne.to_geometry()
    if mesh is None or len(mesh.faces) == 0:
        raise MeshHatasi(f"{yol.name}: üçgen içermiyor")
    mesh.metadata["renkli"] = renkli
    return mesh


VARSAYILAN_RENK = (77, 77, 82, 255)
KARBON_RENK = (38, 38, 41, 255)


def _parca_rengi(ad: str, g):
    """K52: kaynak dosyadaki parça rengi (RGBA 0–255) veya None. Doku resmi gelmeyen karbon fiber malzemesi (temel
    rengi beyaz, desen dokuda) koyu karbon griye çevrilir; yalnız görüntüdür."""
    v = g.visual
    if v.kind == "face" and v.defined:
        renkler = np.unique(v.face_colors, axis=0)
        if len(renkler) == 1 and tuple(renkler[0]) == tuple(trimesh_varsayilan()):
            return None
        return v.face_colors
    mat = getattr(v, "material", None)
    if mat is None:
        return None
    adi = f"{ad} {getattr(mat, 'name', '') or ''}".lower()
    if "carbon" in adi or "karbon" in adi:
        return np.array(KARBON_RENK, dtype=np.uint8)
    return np.asarray(mat.main_color, dtype=np.uint8)


def trimesh_varsayilan():
    return _trimesh().visual.DEFAULT_COLOR


def renkli_disa_aktar(mesh, yol: Path) -> None:
    """K52: yüzey rengi taşıyan mesh'i her renk için ayrı malzemeli geometri olarak COLLADA'ya yazar (Gazebo SDF'te
    <material> verilmezse DAE malzemesini kullanır). Renksiz mesh düz yazılır."""
    trimesh = _trimesh()
    if not mesh.metadata.get("renkli") or mesh.visual.kind != "face":
        mesh.export(yol)
        return
    from trimesh.exchange.dae import export_collada
    renkler = mesh.visual.face_colors
    parcalar = []
    for renk in np.unique(renkler, axis=0):
        p = mesh.submesh([np.flatnonzero(np.all(renkler == renk, axis=1))], append=True)
        p.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(baseColorFactor=renk))
        parcalar.append(p)
    yol.write_bytes(export_collada(parcalar))


KABUK_UYUMSUZLUK = 0.25  # K50: kabuk ve parametrik atalet köşegenleri bu orandan fazla ayrışırsa uyarı


def kabuk_ataleti(mesh, kutle: float) -> tuple[np.ndarray, np.ndarray]:
    """K50: kütle yüzeye alanla orantılı dağılmış ince kabuk; kendi CoG'sinde atalet ve CoG. Üçgen başına ikinci
    moment kapalı formdadır: ∫ r rᵀ dA = A (Σ vᵢvᵢᵀ + (Σvᵢ)(Σvᵢ)ᵀ) / 12. Plaka ve borudan oluşan sabit kalınlıklı
    karbon şaselerde hacim yoğunluğundan iyi bir yaklaşım; kalın dolu parçalar (motor yuvası) eksik ağırlanır."""
    A = mesh.area_faces
    w = kutle * A / A.sum()
    cog = (w[:, None] * mesh.triangles.mean(axis=1)).sum(axis=0) / kutle
    t = mesh.triangles - cog
    s = t.sum(axis=1)
    C = (np.einsum("fij,fik->fjk", t, t) + np.einsum("fj,fk->fjk", s, s)) / 12
    J = (w[:, None, None] * C).sum(axis=0)
    return np.trace(J) * np.eye(3) - J, cog


def _m3(I) -> tuple:
    return tuple(tuple(float(v) for v in r) for r in (np.asarray(I) + np.asarray(I).T) / 2)


def _poz_matrisi(xyz, rpy) -> np.ndarray:
    """SDF <pose> x y z roll pitch yaw: R = Rz(yaw)·Ry(pitch)·Rx(roll) (sabit eksenler), sonra öteleme."""
    r, p, y = rpy
    cx, sx, cy, sy, cz, sz = np.cos(r), np.sin(r), np.cos(p), np.sin(p), np.cos(y), np.sin(y)
    T = np.eye(4)
    T[:3, :3] = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) \
        @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    T[:3, 3] = xyz
    return T


def kaynak_mesh(mk: MeshKaynagi, veri_koku: Path) -> Path:
    """Mesh hattının okuyacağı dosya. Tek parçalıda indirilen dosyanın kendisi; parçalıda (K49) her parça indirilip
    sha256 ile doğrulanır, montaj pozuyla yerleştirilip tek mesh'e birleştirilir ve önbelleğe PLY olarak yazılır."""
    if not mk.parcalar:
        return mesh_dosyasi(mk.yol_veya_url, mk.sha256, veri_koku)
    yollar = [mesh_dosyasi(p.yol_veya_url, p.sha256, veri_koku) for p in mk.parcalar]
    h = hashlib.sha256()
    for p, y in zip(mk.parcalar, yollar):
        h.update(p.model_dump_json().encode())
        h.update(_sha256(y).encode())
    hedef = onbellek_dizini() / "birlesik" / f"{h.hexdigest()[:20]}.ply"
    if not hedef.exists():
        trimesh = _trimesh()
        parcalar = []
        for p, y in zip(mk.parcalar, yollar):
            m = yukle(y)
            if p.renk is not None:
                m.visual = trimesh.visual.ColorVisuals(m, face_colors=[int(round(255 * c)) for c in p.renk] + [255])
                m.metadata["renkli"] = True
            m.apply_scale(p.olcek)
            m.apply_transform(_poz_matrisi(p.xyz_m, p.rpy_rad))
            parcalar.append(m)
        hedef.parent.mkdir(parents=True, exist_ok=True)
        gecici = hedef.with_name(hedef.name + f".yaziliyor-{os.getpid()}.ply")
        trimesh.util.concatenate(parcalar).export(gecici)
        gecici.replace(hedef)
    return hedef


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
            if mesh.metadata.get("renkli") and mesh.visual.kind == "face":  # K52: renk en yakın özgün yüzeyden
                from scipy.spatial import cKDTree
                _, i = cKDTree(mesh.triangles_center).query(aday.triangles_center)
                aday.visual = _trimesh().visual.ColorVisuals(aday, face_colors=mesh.visual.face_colors[i])
                aday.metadata["renkli"] = True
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
    merkez = mesh.bounds.mean(axis=0)
    aciklik = float(np.hypot(boyut[0], boyut[1]))
    if not 0.8 * beklenen <= aciklik <= 2.0 * beklenen:
        uyarilar.append(f"mesh yatay açıklığı {aciklik:.3f} m, dingil mesafesi {beklenen:.3f} m ile uyumsuz")
    if boyut[2] > max(boyut[0], boyut[1]):
        uyarilar.append("Z en uzun kenar: yukarı ekseni yanlış olabilir")
    sapma = hardpoint_sapmasi(mesh, sase)
    # K51: kayıttaki çarpışma kutusu mesh'i kapsamıyorsa ayaklar zemine gömülür (kutu base_link'e göre konur)
    km = np.asarray(sase.carpisma_merkezi_m or (0.0, 0.0, 0.0))
    kk = np.asarray(sase.carpisma_kutusu_m) / 2
    tasma = float(np.max(np.r_[(km - kk) - mesh.bounds[0], mesh.bounds[1] - (km + kk)]))
    if tasma > 0.01:
        uyarilar.append(f"çarpışma kutusu mesh'i {tasma * 100:.1f} cm kapsamıyor: kayda raporun "
                        "carpisma_kutusu_m ve carpisma_merkezi_m değerleri yazılmalı (yoksa model zemine gömülür)")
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
    from ..fizik.kutle import sase_parametrik_ataleti
    I_k, cog_k = kabuk_ataleti(mesh, sase.bos_kutle_kg)
    I_p, _ = sase_parametrik_ataleti(sase)
    oran = np.diag(I_k) / np.diag(I_p)
    if atalet is None and np.max(np.abs(oran - 1)) > KABUK_UYUMSUZLUK:
        uyarilar.append("parametrik şase ataleti mesh kabuk tahmininden ayrışıyor (kabuk/parametrik Ixx, Iyy, Izz = "
                        + ", ".join(f"{x:.2f}" for x in oran) + "): şase ataleti belirsiz, ölçüm gerekir")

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
    renkli_disa_aktar(mesh, gorsel)
    return MeshRaporu(
        kaynak=mk.yol_veya_url, ucgen_once=once, ucgen_sonra=len(mesh.faces), birim_olcegi=birim_olcegi,
        olcek_yontemi=yontem, yaw_derece=yaw, boyut_m=tuple(float(x) for x in boyut),
        su_gecirmez=bool(mesh.is_watertight), gorsel_dosya=gorsel.name, renkli=bool(mesh.metadata.get("renkli")),
        carpisma_kutusu_m=tuple(float(x) for x in boyut),
        carpisma_merkezi_m=tuple(float(x) for x in merkez), atalet_3x3=atalet, cog_m=cog,
        hardpoint_sapma_m=sapma, uyarilar=uyarilar, atalet_kabuk_3x3=_m3(I_k),
        cog_kabuk_m=tuple(float(v) for v in cog_k), atalet_parametrik_3x3=_m3(I_p))
