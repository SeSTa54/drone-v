"""Mesh hattı (docs/arastirma/3d-sdf-donusum.md §10):
oku → onar → birim/ölçek → eksen (yukarı + ileri) → orijin → sadeleştir → çarpışma kutusu → atalet şekli → .dae

İlke (K26): mesh kütle kaynağı değildir. Atalet *şekli* mesh'ten, kütle veritabanından (Sase.bos_kutle_kg) gelir ve
`tahmini` işaretlenir; motor, batarya ve aviyonik fizik modülünde ayrıca eklenir.
"""

import hashlib
import json
import os
from dataclasses import asdict, dataclass, field
from pathlib import Path

import numpy as np

from ..sabitler import ATALET_MIN
from ..sema import MeshKaynagi, Sase
from ..sema.ortak import Koken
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
    hacim_kutle_hesap_kg: float | None = None     # K53: malzeme yoğunluklarıyla hesaplanan şase kütlesi (ölçeksiz)
    hacim_kutle_olcegi: float | None = None       # beyan / hesap
    kapali_govde_orani: float | None = None       # kapalı gövdelerin yüzey alanı payı (hariç parçalar dışında)
    malzeme_kutle_kg: dict | None = None
    # K61: mesh'ten bulunan motor bağlantı noktaları (xyz, güven) ve kayıtlı hardpoint'lere en büyük XY uzaklığı
    motor_tespit: list | None = None
    motor_tespit_sapma_m: float | None = None
    carpisma_parcalari: list | None = None        # K62: konveks çarpışma STL dosya adları (meshes/ altında)
    uyarilar: list = field(default_factory=list)

    def sozluk(self) -> dict:
        return asdict(self)


def _trimesh():
    try:
        import trimesh
    except ImportError as e:  # pragma: no cover
        raise MeshHatasi("mesh hattı için `pip install -e .[mesh]` gerekli (trimesh, fast-simplification, pycollada)") from e
    return trimesh


def _scad_polyhedron(yol: Path):
    """K55: tek `polyhedron(points=..., faces=...)` içeren OpenSCAD dışa aktarımı (OpenSCAD kurulmadan okunur).
    OpenSCAD yüzleri dışarıdan saat yönünde ister; trimesh saat yönü tersi: sarım çevrilir."""
    import json
    import re

    trimesh = _trimesh()
    metin = yol.read_text(encoding="utf-8", errors="replace")
    if metin.count("polyhedron") != 1:
        raise MeshHatasi(f"{yol.name}: tek polyhedron içeren .scad bekleniyor (modül/CSG desteklenmez)")
    nokta = re.search(r"points\s*=\s*(\[.*?\]\s*\])\s*,", metin, re.S)
    yuz = re.search(r"faces\s*=\s*(\[.*?\]\s*\])\s*[,)]", metin, re.S)
    if not nokta or not yuz:
        raise MeshHatasi(f"{yol.name}: polyhedron points/faces okunamadı")
    yuzler = [f[::-1] for f in json.loads(yuz.group(1))]
    ucgen = [(f[0], f[i], f[i + 1]) for f in yuzler for i in range(1, len(f) - 1)]  # çokgen yüzleri yelpazele
    return trimesh.Scene(trimesh.Trimesh(np.array(json.loads(nokta.group(1)), float), np.array(ucgen), process=False))


def yukle(yol: Path):
    trimesh = _trimesh()
    try:
        sahne = _scad_polyhedron(yol) if yol.suffix.lower() == ".scad" else \
            trimesh.load(str(yol), force="scene")  # STEP için cascadio kurulu olmalı
    except Exception as e:  # trimesh çok çeşitli hata türleri fırlatır
        ipucu = " (STEP için `pip install cascadio`)" if yol.suffix.lower() in (".step", ".stp") else ""
        raise MeshHatasi(f"{yol.name} okunamadı{ipucu}: {e}") from e
    renkli = False
    parca_govdeleri = {}  # K53: geometri → (bağlı bileşenler, malzeme); parça sınırları korunur
    for ad, g in sahne.geometry.items():
        if not hasattr(g, "faces") or len(g.faces) == 0:
            continue
        renk = _parca_rengi(ad, g)
        renkli |= renk is not None
        malzeme = malzeme_sinifi(f"{ad} {getattr(getattr(g.visual, 'material', None), 'name', '') or ''}")
        g.visual = trimesh.visual.ColorVisuals(g, face_colors=renk if renk is not None else VARSAYILAN_RENK)
        g.face_attributes["malzeme"] = np.full(len(g.faces), MALZEMELER.index(malzeme))
        govde = g.copy()
        govde.merge_vertices(merge_tex=True, merge_norm=True)  # parça kendi içinde; parçalar arası birleştirilmez
        parca_govdeleri[ad] = ([b for b in govde.split(only_watertight=False)], malzeme)
    mesh = sahne.to_geometry()
    if mesh is None or len(mesh.faces) == 0:
        raise MeshHatasi(f"{yol.name}: üçgen içermiyor")
    mesh.metadata["renkli"] = renkli
    govdeler = []
    for dugum in sahne.graph.nodes_geometry:  # sahnedeki her yerleşim (aynı geometri birden çok kez olabilir)
        T, ad = sahne.graph[dugum]
        if ad in parca_govdeleri:
            parcalar, malzeme = parca_govdeleri[ad]
            govdeler += [(b.copy().apply_transform(T), malzeme) for b in parcalar]
    mesh.metadata["govdeler"] = govdeler
    return mesh


VARSAYILAN_RENK = (77, 77, 82, 255)

# K53: parça malzemesi → yoğunluk (kg/m³, tipik değerler, köken tahmin). Parça adındaki anahtar sözcükle seçilir; ad
# yoksa karbon (şaselerin ana malzemesi). "haric": aviyonik (FMU, GPS) fizikte 160 g sanal aviyonik olarak ayrıca
# sayılır, motor/pervane/batarya itki çifti ve batarya kaydından gelir; şase kütlesine iki kez girmesin.
MALZEMELER = ("karbon", "aluminyum", "celik", "plastik", "plastik_cam_elyaf", "pcb", "kaucuk", "kopuk", "haric")
YOGUNLUK = {"karbon": 1550.0,      # CFRP levha/boru, yarı izotropik ~1500–1600
            "aluminyum": 2700.0,   # 6061/7075
            "celik": 7850.0,
            "plastik": 1100.0,     # ABS 1040, PA6 1140, PLA 1240
            "plastik_cam_elyaf": 1360.0,  # PA66-GF30 (DJI F330/F450 kolları) 1350–1370
            "pcb": 1850.0,         # FR-4 (DJI F330/F450 güç dağıtım plakaları)
            "kaucuk": 1150.0,      # NBR/silikon 1100–1250
            "kopuk": 150.0}        # EVA köpük 100–300
_ANAHTAR = (("haric", ("fmu", "gps", "pixhawk", "battery", "batarya", "motor", "prop", "pervane")),
            ("kopuk", ("foam", "kopuk", "köpük", "sponge")),
            ("kaucuk", ("rubber", "kaucuk", "kauçuk", "silicone", "damper")),
            ("aluminyum", ("metal", "alu", "alumin", "alüminyum", "aluminyum")),
            ("celik", ("steel", "celik", "çelik", "screw", "vida")),
            ("plastik", ("plastic", "plastik", "holder", "abs", "nylon", "pla", "petg", "tpu")),
            ("karbon", ("carbon", "karbon", "cf")))


_TAM_SOZCUK = frozenset({"pla", "abs", "alu", "cf", "tpu"})  # başka sözcüklerin içinde geçen kısa malzeme adları


def _sozcukler(ad: str) -> set[str]:
    """Parça adını sözcüklere böler: ayraçlar, rakamlar ve CamelCase sınırları (ör. "TopPlate_CF2" → top, plate, cf)."""
    import re
    return {w.lower() for w in re.findall(r"[A-Z]?[a-z]+|[A-Z]+(?![a-z])", ad)}


# K60: üretici montajlarındaki standart parça adları (DIN/GB/ISO vida kodları, metrik diş, motor KV kodu, konektör,
# pinyin adlar: nilong = naylon, guijiao = silikon, eva köpüğü, dian = elektrik). Desen sırası önceliktir.
_DESEN = (("haric", r"kv\d{2,4}|\d{3,4}kv|\d{4}-kv|(^|[^a-z])xt\d{2}|(^|[^a-z])esc([^a-z]|$)|(^|[^a-z])pm0\d|connector|cable"
                    r"|wire|(^|[^a-z])dian([^a-z]|$)|-dian-|receiver|antenna"),
          ("plastik", r"nilong"),
          ("celik", r"(^|[^a-z0-9])(gb|din|iso)\d{2,4}|(^|[^a-z0-9])m(2|2\.5|25|3|4|5|6)([^a-z0-9.]|$)|bolt|(^|[^a-z])nut"
                    r"([^a-z]|$)|washer|zslm|(^|[^a-z])ding([^a-z]|$)"),
          ("kopuk", r"(^|[^a-z])eva([^a-z]|$)"),
          ("kaucuk", r"guijiao"))


def malzeme_sinifi(ad: str) -> str:
    """Parça adından malzeme sınıfı. Kısa malzeme anahtarları (pla, abs, alu, cf, tpu) yalnız tam sözcük olarak
    eşleşir: "plate" PLA, "cable" ABS değildir (K60). Önce standart parça desenleri (_DESEN), sonra anahtar sözcükler;
    hiçbiri tutmazsa karbon."""
    import re
    a, sozcuk = ad.lower(), _sozcukler(ad)
    for sinif, desen in _DESEN:
        if re.search(desen, a):
            return sinif
    for sinif, anahtarlar in _ANAHTAR:
        if any((s in sozcuk) if s in _TAM_SOZCUK else (s in a) for s in anahtarlar):
            return sinif
    return "karbon"


HACIM_KAPALI_MIN = 0.9            # kapalı gövdelerin yüzey alanı payı bunun altındaysa hacim ataleti önerilmez
HACIM_OLCEK_ARALIGI = (0.75, 1.33)  # beyan / malzemeden hesaplanan kütle; dışındaysa (ör. boru dolu modellenmiş) önerilmez


def hacim_ataleti(govdeler, kutle: float) -> dict:
    """K53: kapalı gövde (parça içi bağlı bileşen) başına malzeme yoğunluklu hacim ataleti. Hesaplanan kütle beyan
    edilen boş şase kütlesine ölçeklenir (dağılım malzemeden, toplam veriden; K26 ilkesi). Parçalar arası köşe
    birleştirmesi yapılmaz: birbirine değen parçalar tek kapalı yüzeyi bozmasın. Döner: kutle_hesap_kg, olcek,
    kapali_oran (hariç parçalar dışındaki yüzey alanında kapalı gövde payı), atalet (CoG'de, ölçekli), cog,
    malzeme_kutle (sınıf → kg, ölçeksiz)."""
    M, S1, S2, kapali_alan, toplam_alan = 0.0, np.zeros(3), np.zeros((3, 3)), 0.0, 0.0
    malzeme_kutle: dict[str, float] = {}
    for kayit in govdeler:
        g, ad = kayit[0], kayit[1]
        isaret = kayit[2] if len(kayit) > 2 else 1.0   # K63: -1 = boru iç boşluğu (kütle çıkarılır)
        if ad == "haric":
            continue
        if isaret > 0:
            toplam_alan += g.area
        if not g.is_watertight:
            continue
        if g.volume < 0:
            g = g.copy()
            g.invert()
        if g.volume <= 0:
            continue
        if isaret > 0:
            kapali_alan += g.area
        m = isaret * YOGUNLUK[ad] * g.volume
        c = g.center_mass
        I_c = isaret * np.asarray(g.moment_inertia) * YOGUNLUK[ad]   # kendi CoG'sinde; trimesh yoğunluğu 1 → ρ
        M += m
        S1 += m * c
        S2 += I_c + m * (c @ c * np.eye(3) - np.outer(c, c))     # orijine taşı
        malzeme_kutle[ad] = malzeme_kutle.get(ad, 0.0) + m
    sonuc = {"kutle_hesap_kg": M, "kapali_oran": kapali_alan / toplam_alan if toplam_alan > 0 else 0.0,
             "malzeme_kutle": malzeme_kutle, "olcek": None, "atalet": None, "cog": None}
    if M <= 0:
        return sonuc
    cog = S1 / M
    I = S2 - M * (cog @ cog * np.eye(3) - np.outer(cog, cog))   # CoG'ye geri
    k = kutle / M
    sonuc.update(olcek=k, atalet=k * (I + I.T) / 2, cog=cog)
    return sonuc


def yogunluk_dayanagi(malzeme_kutle: dict) -> list[str]:
    """K81: beyan kütleye ölçeklenen dağılım (atalet, CoG, kütle oranı) yalnız malzemeler arası yoğunluk ORANINA
    bağlıdır; tek malzemeli gövdede ρ sadeleşir (I = M_beyan/(ρV)·ρ∫r²dV). Bu yüzden YOGUNLUK dayanağı yalnız
    birden çok malzeme sınıfı kütle taşıdığında yazılır. Mutlak kütle hesabında (beyan yokken) ρ her zaman dayanaktır."""
    return ["sabit:YOGUNLUK"] if sum(1 for v in malzeme_kutle.values() if v > 0) > 1 else []


KONVEKS_UCGEN_SINIRI = 25000  # CoACD girdi mesh'i bu üçgen sayısına sadeleştirilir (süre ~10 s)


def konveks_ayristir(mesh, max_parca: int = 16, esik: float = 0.05) -> list:
    """K62: CoACD (MIT, Wei vd. 2022, arXiv:2205.02961) ile çarpışmaya duyarlı yaklaşık konveks ayrıştırma. Girdi
    KONVEKS_UCGEN_SINIRI'na sadeleştirilir (yalnız çarpışma için; görsel mesh değişmez). seed sabit: aynı girdi aynı
    çıktı. Döner: konveks trimesh listesi (model çerçevesinde)."""
    trimesh = _trimesh()
    try:
        import coacd
    except ImportError as e:
        raise MeshHatasi("konveks çarpışma için `pip install coacd` gerekli (VM'de: pip install --no-deps coacd)") from e
    coacd.set_log_level("error")
    m = mesh
    if len(m.faces) > KONVEKS_UCGEN_SINIRI:
        import fast_simplification
        v, f = fast_simplification.simplify(np.asarray(m.vertices, np.float32), np.asarray(m.faces),
                                            target_reduction=1 - KONVEKS_UCGEN_SINIRI / len(m.faces))
        m = trimesh.Trimesh(v, f, process=True)
    parcalar = coacd.run_coacd(coacd.Mesh(np.asarray(m.vertices, float), np.asarray(m.faces, np.int64)),
                               threshold=esik, max_convex_hull=max_parca, preprocess_mode="auto",
                               resolution=50, mcts_iterations=100, mcts_max_depth=2, seed=0)
    hulls = [trimesh.Trimesh(v, f, process=True).convex_hull for v, f in parcalar]
    return [h for h in hulls if h.volume > 1e-9]


ZEMIN_TEMAS_M = 0.005
ZEMIN_TABAN_M = 0.02    # K66: zemine değen parçanın yalnız bu kalınlıktaki alt dilimi kutu olur


def zemin_temasini_kutula(hulls) -> list[dict]:
    """K62 ek: zemine değen (alt noktası en alttakine 5 mm yakın) konveks parçalar, alt yüzleri ortak zemin düzleminde
    eksen hizalı kutuya çevrilir. Neden: VM'de (Gazebo Harmonic, varsayılan fizik) ayakta birden çok küçük mesh–düzlem
    teması yerde arm öncesi sürekli temas kopması ve IMU'da 0.3–0.5 m/s² titreşim üretti; kutu–düzlem teması kararlı
    (sınır kutusu çarpışmasında 0.0045 m/s²). Döner: [{"tur": "mesh", "hull": ...} | {"tur": "kutu", "boyut", "merkez"}].

    K66: bütün parça yerine yalnız alt dilimi (ZEMIN_TABAN_M) kutu olur, dilimin xy'si parçanın o dilimdeki kesitinden;
    üst kısım düzlemle kesilip kapatılmış konveks mesh kalır (konveks ∩ yarı uzay konvekstir). S500'ün eğri
    ayaklarında bütün parçayı saran kutu ayak ile gövde arasını da dolduruyordu."""
    zemin = min(float(h.bounds[0][2]) for h in hulls)
    kesit = zemin + ZEMIN_TABAN_M
    sonuc = []
    for h in hulls:
        lo, hi = np.array(h.bounds[0], float), np.array(h.bounds[1], float)
        if lo[2] >= zemin + ZEMIN_TEMAS_M:
            sonuc.append({"tur": "mesh", "hull": h})
            continue
        if hi[2] > kesit + 0.001:
            V = np.asarray(h.vertices)
            E = V[h.edges_unique]
            za, zb = E[:, 0, 2] - kesit, E[:, 1, 2] - kesit
            k = (za * zb) < 0
            s = (za[k] / (za[k] - zb[k]))[:, None]
            X = E[k, 0] + s * (E[k, 1] - E[k, 0])          # kenarların kesit düzlemini deldiği noktalar
            alt = np.vstack([V[V[:, 2] <= kesit], X])
            try:
                ust = _trimesh().convex.convex_hull(np.vstack([V[V[:, 2] >= kesit], X]))
            except Exception:   # dejenere üst parça: bütün parça kutu (K62 ek davranışı)
                ust = None
            if ust is not None and ust.is_volume and len(alt):
                lo[:2], hi[:2] = alt[:, :2].min(0), alt[:, :2].max(0)
                hi[2] = kesit
                sonuc.append({"tur": "mesh", "hull": ust})
        lo[2] = zemin
        sonuc.append({"tur": "kutu", "boyut": (hi - lo).tolist(), "merkez": ((hi + lo) / 2).tolist()})
    return sonuc


def konveks_kapsama(mesh, hulls, tolerans_m: float = 0.01, ornek: int = 20000) -> float:
    """Görsel yüzeyden örneklenen noktaların, en yakın konveks parçaya (yüz düzlemi uzaklığının en büyüğü; konveks
    gövdede dışarı uzaklığın alt sınırı) tolerans içinde kalan payı."""
    trimesh = _trimesh()
    P, _ = trimesh.sample.sample_surface(mesh, ornek, seed=0)
    d = np.full(len(P), np.inf)
    for h in hulls:
        n = h.face_normals
        d = np.minimum(d, np.maximum((P @ n.T - (n * h.triangles[:, 0]).sum(1)).max(1), 0.0))
    return float((d <= tolerans_m).mean())


def parca_kutle_ozellikleri(yol: Path, kutle_kg: float | None = None, yukari: str = "+z",
                            ileri: str = "+x") -> dict:
    """K60: montaj dosyasından (STEP/DAE/GLB/...) parça başına kütle özellikleri. Her sahne yerleşimi için ad,
    malzeme sınıfı, kapalılık, hacim, yoğunlukla kütle, CoG ve kendi CoG'sindeki atalet; toplamda hariç parçalar
    (motor, aviyonik) dışındaki kütle, CoG ve atalet. kutle_kg verilirse toplam o kütleye ölçeklenir (hacim_ataleti).
    Yoğunluklar tipik değer (köken tahmin); STEP'te hacim B-rep'in üçgenlenmesinden, sapma <%0.5 (test).
    yukari/ileri: kaynak eksenleri (ör. STEP'lerde sık "+y" yukarı); sonuçlar ENU model eksenlerinde. yukari="otomatik":
    sınır kutusunun en kısa ekseni (multirotorlar yassı), işaret +; ileri o zaman kalan ilk eksen."""
    trimesh = _trimesh()
    yol = Path(yol)
    sahne = _scad_polyhedron(yol) if yol.suffix.lower() == ".scad" else trimesh.load(str(yol), force="scene")
    if yukari == "otomatik":
        boy = sahne.bounds[1] - sahne.bounds[0]
        i = int(np.argmin(boy))
        yukari = "+" + "xyz"[i]
        if ileri.lstrip("+-") == "xyz"[i]:
            ileri = "+" + "xyz"[(i + 1) % 3]
    E = eksen_matrisi(yukari, ileri)
    parcalar, govdeler = [], []
    for dugum in sahne.graph.nodes_geometry:
        T, ad = sahne.graph[dugum]
        g = sahne.geometry.get(ad)
        if g is None or not hasattr(g, "faces") or len(g.faces) == 0:
            continue
        g = g.copy()
        g.merge_vertices(merge_tex=True, merge_norm=True)
        g.apply_transform(E @ T)
        malzeme = malzeme_sinifi(f"{dugum} {ad} {getattr(getattr(g.visual, 'material', None), 'name', '') or ''}")
        kapali = bool(g.is_watertight)
        hacim = abs(float(g.volume)) if kapali else None
        rho = YOGUNLUK.get(malzeme)
        p = {"ad": str(dugum), "geometri": str(ad), "malzeme": malzeme, "kapali": kapali, "hacim_m3": hacim,
             "kutle_kg": rho * hacim if (rho and hacim) else None,
             "cog_m": g.center_mass.tolist() if kapali else None,
             "atalet_cog_3x3": (np.asarray(g.moment_inertia) * rho * np.sign(g.volume)).tolist()
             if (rho and kapali) else None}
        parcalar.append(p)
        govdeler.append((g, malzeme))
    toplam = hacim_ataleti(govdeler, kutle_kg if kutle_kg else 1.0)
    if not kutle_kg and toplam["olcek"]:
        k = 1.0 / toplam["olcek"]                       # ölçeksiz: malzemeden hesaplanan kütle
        toplam["atalet"] = toplam["atalet"] * k
        toplam["olcek"] = None
    parcalar.sort(key=lambda p: p["ad"])
    return {"kaynak": yol.name, "eksen": {"yukari": yukari, "ileri": ileri}, "parcalar": parcalar,
            "toplam": {"kutle_hesap_kg": toplam["kutle_hesap_kg"], "kapali_oran": toplam["kapali_oran"],
                       "malzeme_kutle_kg": toplam["malzeme_kutle"], "olcek": toplam["olcek"],
                       "cog_m": None if toplam["cog"] is None else np.asarray(toplam["cog"]).tolist(),
                       "atalet_3x3": None if toplam["atalet"] is None else np.asarray(toplam["atalet"]).tolist()}}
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
    m = mesh.face_attributes.get("malzeme")
    if m is not None and len(m) != len(mesh.faces):  # fill_holes eklediği yüzlere öznitelik yazmaz
        mesh.face_attributes["malzeme"] = np.r_[m, np.zeros(len(mesh.faces) - len(m), dtype=m.dtype)][:len(mesh.faces)]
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
    return montaj_yuksekligi_xy(mesh, [h.xyz_m[:2] for h in sase.hardpointler], yaricap_m, ornek)


def yuva_yuksekligi(mesh, sase: Sase, en_cok_m: float = 0.02) -> float | None:
    """K84: hardpoint'lerin yakınında (≤ 2 cm) K61 ile bulunan yüksek güvenli motor yuvalarının z medyanı. Her
    hardpoint için bir yuva bulunamazsa None."""
    from .motor_tespit import motor_noktalari
    vida = max(sase.motor_vida_araligi_mm) / 1000 if sase.motor_vida_araligi_mm else 0.019
    tespit = [t for t in motor_noktalari(mesh, vida + 0.006) if t.guven == "yuksek"]
    if not tespit:
        return None
    P = np.array([t.xyz_m for t in tespit])
    z = []
    for h in sase.hardpointler:
        d = np.hypot(*(P[:, :2] - np.asarray(h.xyz_m[:2])).T)
        if d.min() > en_cok_m:
            return None
        z.append(P[int(np.argmin(d)), 2])
    return float(np.median(z))


def montaj_yuksekligi_xy(mesh, noktalar_xy, yaricap_m: float = 0.02, ornek: int = 40000) -> float | None:
    """montaj_yuksekligi'nin Sase'siz biçimi (K64 ek: CAD taslağı aynı tanımla hizalanır)."""
    trimesh = _trimesh()
    yuzey, _ = trimesh.sample.sample_surface(mesh, ornek, seed=0)
    bulut = np.vstack([mesh.vertices, yuzey])
    tepeler = []
    for x, y in noktalar_xy:
        yakin = bulut[np.hypot(bulut[:, 0] - x, bulut[:, 1] - y) < yaricap_m]
        if len(yakin) < 20:
            return None
        tepeler.append(float(yakin[:, 2].max()))
    return float(np.median(tepeler))


def _oteleme(v) -> np.ndarray:
    T = np.eye(4)
    T[:3, 3] = v
    return T


def _yaw(derece: int) -> np.ndarray:
    a = np.radians(derece)
    T = np.eye(4)
    T[:2, :2] = [[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]
    return T


BORU_MIN_NARINLIK = 3.0   # boy / dış çap; altındaki gövdeler (kelepçe, bağlantı) boru sayılmaz


def boru_ic_boslugu(g, et_m: float):
    """K63: dolu çizilmiş boru gövdesinin iç boşluğu. Yönlü sınır kutusunun en uzun ekseni boru eksenidir; gövde bu
    eksene dik yönde (R−t)/R oranında eksen etrafında küçültülür. Silindirde kesin (iç yarıçap R−t), yuvarlatılmış
    kesitlerde kesitle orantılı. Boru değilse (narinlik < 3, kapalı değil, et ≥ yarıçap) None."""
    if not g.is_watertight:
        return None
    obb = g.bounding_box_oriented
    T = np.asarray(obb.primitive.transform)
    e = np.asarray(obb.primitive.extents)
    i = int(np.argmax(e))
    capraz = [j for j in range(3) if j != i]
    R = float(np.mean(e[capraz])) / 2
    if e[i] < BORU_MIN_NARINLIK * 2 * R or et_m >= R:
        return None
    k = (R - et_m) / R
    S = np.eye(4)
    for j in capraz:
        S[j, j] = k
    ic = g.copy()
    ic.apply_transform(T @ S @ np.linalg.inv(T))   # OBB çerçevesine geç, dik eksenlerde ölçekle, geri dön
    return ic


def parca_govdeleri(mk: MeshKaynagi, veri_koku: Path) -> list:
    """K54: parçalı mesh'in kapalı gövdeleri montaj pozunda, parça malzemesiyle (birleşik PLY parça kimliğini taşımaz).
    K63: parçada boru_et_m varsa boru gövdelerinin iç boşluğu eksi işaretli gövde olarak eklenir."""
    govdeler = []
    for p in mk.parcalar:
        m = yukle(mesh_dosyasi(p.yol_veya_url, p.sha256, veri_koku))
        T = _poz_matrisi(p.xyz_m, p.rpy_rad) @ np.diag([p.olcek] * 3 + [1.0])
        for g, ad in m.metadata["govdeler"]:
            g = g.apply_transform(T)
            govdeler.append((g, p.malzeme or ad))
            if p.boru_et_m and (ic := boru_ic_boslugu(g, p.boru_et_m)) is not None:
                govdeler.append((ic, p.malzeme or ad, -1.0))
    return govdeler


def mesh_isle(yol: Path, mk: MeshKaynagi, sase: Sase, hedef_dizin: Path, veri_koku: Path | None = None) -> MeshRaporu:
    mesh = onar(yukle(yol))
    govdeler = mesh.metadata.pop("govdeler", [])
    if mk.parcalar and veri_koku is not None:
        govdeler = parca_govdeleri(mk, veri_koku)

    def tasi(M):  # K53: gövde listesi de aynı dönüşümü alır
        mesh.apply_transform(M)
        for g, *_ in govdeler:
            g.apply_transform(M)
    once = len(mesh.faces)
    uyarilar = []

    # 1) Yukarı ekseni +Z (ileri henüz bilinmiyorsa geçici olarak +x varsayılır, aşağıda yaw ile düzeltilir)
    ileri = mk.ileri_eksen if mk.ileri_eksen != "otomatik" else next(
        e for e in ("+x", "+y", "+z") if abs(np.dot(EKSENLER[e], EKSENLER[mk.yukari_eksen])) < 1e-9)
    tasi(eksen_matrisi(mk.yukari_eksen, ileri))

    # 2) Birim / ölçek (SDF <scale> çarpanı da dahil, PX4 VTOL 0.001 ve Cessna 0.1 örnekleri)
    tasi(np.diag([mk.olcek_carpani] * 3 + [1.0]))
    ham = mesh.bounds[1] - mesh.bounds[0]
    beklenen = referans_acikligi(sase)
    birim_olcegi, yontem = olcek_bul(float(np.hypot(ham[0], ham[1])), beklenen, mk.birim)
    tasi(np.diag([birim_olcegi] * 3 + [1.0]))

    # 3) Orijin: yatayda sınır kutusu merkezi, düşeyde hardpoint düzlemi (motor montaj yüzeyi = mesh üstü)
    b = mesh.bounds
    z_hp = float(np.mean([h.xyz_m[2] for h in sase.hardpointler]))
    tasi(_oteleme([-(b[0][0] + b[1][0]) / 2, -(b[0][1] + b[1][1]) / 2, z_hp - b[1][2]]))
    tasi(_oteleme(mk.ofset_m))

    # 4) İleri yön: otomatikse 0/90/180/270° içinden hardpoint'lere en yakın olanı
    yaw = 0
    if mk.ileri_eksen == "otomatik":
        skorlar = {d: hardpoint_sapmasi(mesh.copy().apply_transform(_yaw(d)), sase) for d in (0, 90, 180, 270)}
        yaw = min(skorlar, key=skorlar.get)
        tasi(_yaw(yaw))
        en_iyi, ikinci = sorted(skorlar.values())[:2]
        if ikinci - en_iyi < 1e-3:
            uyarilar.append("ileri yön simetri nedeniyle belirsiz (X şasede normal); burun +X kabul edildi")

    # 5) Düşey ince ayar: mesh üstü yerine hardpoint düzlemine oturacak yüzey. K84: hardpoint z kayıtta motor yuvası
    # yüzeyidir (K45); mesh motorları içeriyorsa (motor_dahil, K65) motor tepesidir. Yuva yüzeyi K61 tespitinden (yuva
    # katmanının alan merkezi; vida başı/çıkıntı gibi küçük tepeler elenir), bulunamazsa çevredeki en üst nokta.
    if not any(mk.ofset_m):
        tepe, tanim = None, "hardpoint çevresindeki en üst nokta"
        if not mk.motor_dahil:
            tepe = yuva_yuksekligi(mesh, sase)
            tanim = "motor yuvası yüzeyi" if tepe is not None else tanim
        if tepe is None:
            tepe = montaj_yuksekligi(mesh, sase)
        if tepe is not None and abs(z_hp - tepe) > 5e-4:
            tasi(_oteleme([0.0, 0.0, z_hp - tepe]))
            uyarilar.append(f"montaj yüzeyi ({tanim}) mesh tepesinin {(z_hp - tepe) * 100:.1f} cm altında: hizalama "
                            "mesh tepesine değil montaj yüzeyine göre yapıldı (bilgi)")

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
    # K61: motor yuvalarını mesh'ten bul, kayıtla karşılaştır
    from .motor_tespit import kayitla_karsilastir, motor_noktalari
    vida = max(sase.motor_vida_araligi_mm) / 1000 if sase.motor_vida_araligi_mm else 0.019
    tespit = motor_noktalari(mesh, vida + 0.006)
    tespit_sapma = max(kayitla_karsilastir(tespit, sase.hardpointler), default=None)
    if len(tespit) != len(sase.hardpointler):
        uyarilar.append(f"mesh'te {len(tespit)} kol ucu bulundu, kayıtta {len(sase.hardpointler)} motor var")
    elif tespit_sapma is not None and tespit_sapma > 0.01:
        uyarilar.append(f"mesh'ten bulunan motor yuvaları kayıttaki hardpoint'lerden {tespit_sapma * 1000:.0f} mm uzak")
    if any(t.guven == "dusuk" for t in tespit):
        uyarilar.append("bazı kol uçlarında düz motor yuvası bulunamadı: motor noktası tespiti düşük güvenli")

    # 6) Atalet: kapalı gövde başına malzeme yoğunluğu, toplam kütle veritabanından (K26, K53)
    atalet = cog = None
    h = hacim_ataleti(govdeler, sase.bos_kutle_kg)
    if h["atalet"] is None or h["kapali_oran"] < HACIM_KAPALI_MIN:
        uyarilar.append(f"mesh yüzeyinin yalnız %{100 * h['kapali_oran']:.0f}'i kapalı gövde: atalet mesh'ten "
                        "hesaplanmadı, parametrik yaklaşım kullanılır")
    elif sase.koken_of("bos_kutle_kg") == Koken.TAHMIN:
        uyarilar.append(f"kayıttaki boş şase kütlesi ({sase.bos_kutle_kg:.3f} kg) tahmin kökenli: malzemeden "
                        f"hesaplanan {h['kutle_hesap_kg']:.3f} kg ile karşılaştırılamaz, atalet önerilmez")
    elif not HACIM_OLCEK_ARALIGI[0] <= h["olcek"] <= HACIM_OLCEK_ARALIGI[1]:
        uyarilar.append(f"malzemeden hesaplanan şase kütlesi {h['kutle_hesap_kg']:.3f} kg, beyan {sase.bos_kutle_kg:.3f} "
                        f"kg (oran {h['olcek']:.2f}): mesh dolu/boş gövde ayrımı veya malzeme tutmuyor, atalet önerilmez")
    elif np.min(np.diag(h["atalet"])) > ATALET_MIN:
        atalet = _m3(h["atalet"])
        cog = tuple(float(v) for v in h["cog"])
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
    carpisma_parcalari = None
    if mk.carpisma == "konveks":
        hulls = konveks_ayristir(mesh, mk.max_konveks)
        carpisma_parcalari = zemin_temasini_kutula(hulls)
        for i, c in enumerate(carpisma_parcalari):
            if c["tur"] == "mesh":
                c["dosya"] = f"{sase.id}_carpisma_{i:02d}.stl"
                c.pop("hull").export(hedef_dizin / c["dosya"])
        (hedef_dizin / f"{sase.id}_carpisma.json").write_text(json.dumps(carpisma_parcalari, indent=1), encoding="utf-8")
        kutu_hacmi = float(np.prod(boyut))
        n_kutu = sum(c["tur"] == "kutu" for c in carpisma_parcalari)
        uyarilar.append(f"çarpışma: {len(hulls)} konveks parça (zemine değen {n_kutu} parçanın alt "
                        f"{ZEMIN_TABAN_M * 100:.0f} cm'si ortak tabanlı kutu), "
                        f"toplam hacim {sum(p.volume for p in hulls) * 1e6:.0f} cm³ (sınır kutusu {kutu_hacmi * 1e6:.0f} "
                        f"cm³), görsel yüzeyin %{100 * konveks_kapsama(mesh, hulls):.0f}'i parçalara 1 cm içinde")
    return MeshRaporu(
        kaynak=mk.yol_veya_url, ucgen_once=once, ucgen_sonra=len(mesh.faces), birim_olcegi=birim_olcegi,
        olcek_yontemi=yontem, yaw_derece=yaw, boyut_m=tuple(float(x) for x in boyut),
        su_gecirmez=bool(mesh.is_watertight), gorsel_dosya=gorsel.name, renkli=bool(mesh.metadata.get("renkli")),
        carpisma_kutusu_m=tuple(float(x) for x in boyut),
        carpisma_merkezi_m=tuple(float(x) for x in merkez), atalet_3x3=atalet, cog_m=cog,
        hardpoint_sapma_m=sapma, uyarilar=uyarilar, atalet_kabuk_3x3=_m3(I_k),
        cog_kabuk_m=tuple(float(v) for v in cog_k), atalet_parametrik_3x3=_m3(I_p),
        hacim_kutle_hesap_kg=float(h["kutle_hesap_kg"]),
        hacim_kutle_olcegi=None if h["olcek"] is None else float(h["olcek"]),
        kapali_govde_orani=float(h["kapali_oran"]), malzeme_kutle_kg={k: float(v) for k, v in h["malzeme_kutle"].items()},
        motor_tespit=[{"xyz_m": [round(c, 5) for c in t.xyz_m], "guven": t.guven} for t in tespit],
        motor_tespit_sapma_m=tespit_sapma, carpisma_parcalari=carpisma_parcalari)
