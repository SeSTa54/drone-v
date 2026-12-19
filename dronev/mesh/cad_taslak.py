"""K64: üretici CAD montajından (STEP/GLB/DAE/...) Sase kaydı taslağı: CAD → simülasyon zincirinin otomatik ilk adımı.

Girdi yalnız montaj dosyası ve (varsa) üreticinin beyanları (boş kütle, MTOW, motor vida aralığı). Geometriden çıkan her
alan köken `hesap`, kurala dayalı olanlar `tahmin`, beyanlar `beyan` yazılır (K42). Çerçeve, mesh hattıyla (mesh_isle)
aynı tanımlanır: yatayda tüm montajın sınır kutusu merkezi; düşeyde orijin gövde plakalarının orta düzlemi (katalog
kuralı), hardpoint z'si hattın montaj yüzeyi (montaj_yuksekligi); böylece taslaktan paket üretilirken hat mesh'i
taslak çerçevesine oturtur (K64 ek).

Adımlar: eksen çevirme (yukari/ileri) → parça gövdeleri ve malzeme (K53/K60) → motor eksenleri (adlandırılmış motor parçaları, yoksa K61
geometrik tespit) → düzen (kol açılarından X/+) ve ArduPilot sırası/yönü (en yakın kanonik konuma eşleme) →
merkez gövde (kol uçlarının %35'i içindeki parçalar) → kütle, atalet, CoG (K53 kapısı), çarpışma kutusu.
"""

import hashlib
import math
from pathlib import Path

import numpy as np

from ..sabitler import PERVANE_UC_ACIKLIGI_M, duzen_hardpointleri, pervane_ust_siniri_inc
from ..sema import Sase
from .hat import (HACIM_KAPALI_MIN, HACIM_OLCEK_ARALIGI, YOGUNLUK, MeshHatasi, _scad_polyhedron, _trimesh,
                  eksen_matrisi, hacim_ataleti, malzeme_sinifi, montaj_yuksekligi_xy, yogunluk_dayanagi)
from .motor_tespit import motor_noktalari

STANDART_VIDA = (16.0, 19.0, 25.0)
MERKEZ_ORANI = 0.35     # kol ucu yarıçapının bu oranı içinde ağırlık merkezi olan parçalar "merkez gövde"
PLAKA_INCELIK = 0.25    # z kalınlığı / yatay en büyük boyut bu oranın altındaysa parça plaka
PLAKA_ALAN_ORANI = 0.5  # gövde plakaları: en büyük plakanın yatay alanının bu oranından büyük plakalar
GOVDE_PAYI_M = 0.005    # gövde kutusuna plaka aralığının bu kadar dışına taşan parçalar da girer (vida başı vb.)
# K75: kapalı yüzey azken kol kütle oranı. Deneysel dayanağı yok; karbon borulu gövdelerde ölçü/türetme 0.36–0.44,
# kalıp plastik kollu DJI F serisinde 0.6–0.74 (PHYSICAL_ASSUMPTIONS_AUDIT.md §4). Köken tahmin.
KOL_KUTLE_ORANI_VARSAYILAN = 0.45


def _govde_plakalari(merkez):
    """K64 ek: merkez gövdenin ana plakaları (ince ve yatayda büyük parçalar). İniş takımı, GPS direği, kamera tutucu
    plaka değildir; gövde kutusu ve orijin bunlardan bağımsız kalır. Plaka yoksa None."""
    ince = []
    for g, m in merkez:
        e = g.bounds[1] - g.bounds[0]
        if max(e[0], e[1]) > 0 and e[2] < PLAKA_INCELIK * max(e[0], e[1]):
            ince.append((g, float(e[0] * e[1])))
    if not ince:
        return None
    amax = max(a for _, a in ince)
    return [g for g, a in ince if a >= PLAKA_ALAN_ORANI * amax]


def _sahne_govdeleri(yol: Path, yukari: str, ileri: str):
    trimesh = _trimesh()
    sahne = _scad_polyhedron(yol) if yol.suffix.lower() == ".scad" else trimesh.load(str(yol), force="scene")
    E = eksen_matrisi(yukari, ileri)
    govdeler = []
    for dugum in sahne.graph.nodes_geometry:
        T, ad = sahne.graph[dugum]
        g = sahne.geometry.get(ad)
        if g is None or not hasattr(g, "faces") or len(g.faces) == 0:
            continue
        g = g.copy()
        g.merge_vertices(merge_tex=True, merge_norm=True)
        g.apply_transform(E @ T)
        govdeler.append((g, malzeme_sinifi(f"{dugum} {ad}"), f"{dugum} {ad}"))
    if not govdeler:
        raise MeshHatasi(f"{yol.name}: üçgen içermiyor")
    if len(govdeler) == 1:
        # K75: tek parça mesh (ör. Open-UAV f450.dae): bağlı bileşenler ayrı gövde sayılır; plaka/kol/ayak ayrımı
        # ve merkez gövde tespiti için parça gerekir. Malzeme ve ad tek parçadan miras.
        g, malzeme, ad = govdeler[0]
        parcalar = [c for c in g.split(only_watertight=False) if len(c.faces) >= 4]
        if len(parcalar) > 1:
            govdeler = [(c, malzeme, f"{ad} #{i}") for i, c in enumerate(parcalar)]
    return govdeler


MOTOR_ADI = r"(^|[^a-z])motor|kv\d{2,4}|\d{3,4}kv|\d{4}-kv"
MOTOR_KUME_M = 0.03


def _motor_parcalari(govdeler) -> list[tuple[np.ndarray, float]] | None:
    """Montajda motor parçaları adlandırılmışsa (motor, KV kodu) motor eksenleri: parçalar XY'de 3 cm içinde kümelenir,
    küme sınır kutusunun XY merkezi eksen, alt yüzü yuva (motorun oturduğu yüzey). Küme sayısı 4/6/8 değilse None."""
    import re
    kutular = [g.bounds for g, _, ad in govdeler if re.search(MOTOR_ADI, ad.lower())]
    kumeler: list[list[np.ndarray]] = []
    for b in kutular:
        c = (b[0][:2] + b[1][:2]) / 2
        for k in kumeler:
            kc = np.mean([(x[0][:2] + x[1][:2]) / 2 for x in k], axis=0)
            if np.hypot(*(c - kc)) < MOTOR_KUME_M:
                k.append(b)
                break
        else:
            kumeler.append([b])
    if len(kumeler) not in (4, 6, 8):
        return None
    sonuc = []
    for k in kumeler:
        lo = np.min([b[0] for b in k], axis=0)
        hi = np.max([b[1] for b in k], axis=0)
        sonuc.append((np.r_[(lo[:2] + hi[:2]) / 2, lo[2]], float(np.degrees(np.arctan2((lo[1] + hi[1]) / 2,
                                                                                         (lo[0] + hi[0]) / 2)) % 360)))
    return sonuc


def _duzen(acilar: list[float]) -> str:
    n = len(acilar)
    ad = {4: "quad", 6: "hexa", 8: "octo"}.get(n)
    if ad is None:
        raise MeshHatasi(f"{n} kol ucu bulundu: desteklenen düzenler 4/6/8 motor")
    arti = any(min(abs((a - 0 + 180) % 360 - 180), abs((a - 180 + 180) % 360 - 180)) < 360 / n / 4 for a in acilar)
    return f"{ad}_{'plus' if arti else 'x'}"


def cad_taslagi(yol: Path, sase_id: str, ad: str, *, lisans: str, kaynak: str, yukari: str = "+z",
                ileri: str = "+x", bos_kutle_kg: float | None = None, mtow_kg: float | None = None,
                vida_mm: list[float] | None = None, yol_kaydi: str | None = None,
                max_pervane_inc: float | None = None) -> tuple[dict, list[str]]:
    """Döner: (Sase sözlüğü, notlar). Kayıt Sase şemasıyla doğrulanır."""
    trimesh = _trimesh()
    yol = Path(yol)
    govdeler = _sahne_govdeleri(yol, yukari, ileri)
    notlar: list[str] = []
    hepsi = trimesh.util.concatenate([g for g, *_ in govdeler])
    lo, hi = hepsi.bounds
    merkez_xy = np.r_[(lo[:2] + hi[:2]) / 2, 0.0]
    hepsi.apply_translation(-merkez_xy)
    vida = vida_mm or None
    # motor eksenleri: 1) adlandırılmış motor parçaları (en kesin), 2) geometri (K61, mesh hattıyla aynı girdi)
    geo = motor_noktalari(hepsi, (max(vida) if vida else 19.0) / 1000 + 0.006)
    motorlar = _motor_parcalari(govdeler)
    if motorlar is not None:
        P = np.array([m[0] for m in motorlar]) - merkez_xy
        acilar = [m[1] for m in motorlar]
        notlar.append(f"motor eksenleri (xy) montajdaki {len(motorlar)} motor parçasından")
        if geo:
            G = np.array([t.xyz_m for t in geo])
            fark = max(float(np.min(np.hypot(*(G[:, :2] - p[:2]).T))) for p in P)
            if fark > 0.01:
                notlar.append(f"geometrik yuva tespiti motor parçalarından {fark * 1000:.0f} mm ayrışıyor")
    else:
        if not geo:
            raise MeshHatasi("kol ucu bulunamadı")
        if any(t.guven == "dusuk" for t in geo):
            notlar.append("bazı kol uçlarında düz motor yuvası yok: hardpoint düşük güvenli, kontrol edin")
        P = np.array([t.xyz_m for t in geo])
        acilar = [t.aci_derece for t in geo]
    duzen = _duzen(acilar)
    r = float(np.mean(np.hypot(P[:, 0], P[:, 1])))
    # K64 ek: düşey çerçeve. Orijin = gövde plakalarının orta düzlemi (katalog kuralı); hardpoint z = mesh hattının
    # montaj yüzeyi tanımı (hardpoint çevresinde 2 cm içindeki en üst nokta, montaj_yuksekligi). Böylece `olustur`
    # mesh'i aynı yere oturtur; taslaktaki CoG, gövde ve çarpışma kutusu görselle tutarlı kalır.
    for g, *_ in govdeler:
        g.apply_translation(-merkez_xy)
    merkez = [(g, m) for g, m, _ in govdeler if m != "haric" and np.hypot(*g.centroid[:2]) < MERKEZ_ORANI * r]
    if not merkez:
        raise MeshHatasi("merkez gövde parçası bulunamadı")
    plakalar = _govde_plakalari(merkez)
    if plakalar:
        z0 = (min(g.bounds[0][2] for g in plakalar) + max(g.bounds[1][2] for g in plakalar)) / 2
        notlar.append(f"orijin {len(plakalar)} gövde plakasının orta düzleminde")
    else:
        z0 = float(np.mean(P[:, 2]))
        notlar.append("gövde plakası bulunamadı: orijin motor yuvası düzleminde")
    if motorlar is not None:   # K65: motorlu montajda hardpoint z = motor tepesi
        tepe = montaj_yuksekligi_xy(hepsi, P[:, :2])
        tepe = float(hepsi.bounds[1][2]) if tepe is None else tepe
    else:                      # K84: motor yuvası yüzeyi (K61 yuva katmanı; mesh hattının hizalamasıyla aynı tanım)
        tepe = float(np.median(P[:, 2]))
    for g, *_ in govdeler:
        g.apply_translation([0.0, 0.0, -z0])
    P[:, 2] = tepe - z0
    kanonik = duzen_hardpointleri(duzen, r, 0.0)
    hp, kullanilan = [], set()
    for k in kanonik:
        d = np.hypot(*(P[:, :2] - np.asarray(k["xyz_m"][:2])).T)
        d[list(kullanilan)] = np.inf
        j = int(np.argmin(d))
        kullanilan.add(j)
        hp.append({"motor_no": k["motor_no"], "xyz_m": [round(float(v), 4) for v in P[j]], "yon": k["yon"]})
    sapma = max(math.dist(h["xyz_m"][:2], k["xyz_m"][:2]) for h, k in zip(hp, kanonik))
    if sapma > 0.1 * r:
        notlar.append(f"motor konumları kanonik {duzen} düzeninden {sapma * 1000:.0f} mm sapıyor (asimetrik gövde?)")

    # merkez gövde: plaka aralığı içindeki merkez parçaları (iniş takımı, direk, tutucu dışarıda)
    if plakalar:
        zlo = min(g.bounds[0][2] for g in plakalar) - GOVDE_PAYI_M
        zhi = max(g.bounds[1][2] for g in plakalar) + GOVDE_PAYI_M
        icerik = [(g, m) for g, m in merkez if g.bounds[0][2] >= zlo and g.bounds[1][2] <= zhi] or merkez
    else:
        icerik = merkez
    mb = trimesh.util.concatenate([g for g, _ in icerik]).bounds
    govde_kutu = (mb[1] - mb[0]).round(4).tolist()
    govde_yaricap = round(float(max(np.hypot(*(np.vstack([g.vertices for g, _ in icerik])[:, :2]).T))), 4)

    govdeler = [(g, m) for g, m, _ in govdeler]
    toplam = hacim_ataleti(govdeler, 1.0)
    M = toplam["kutle_hesap_kg"]
    koken = {}
    dayanak = {}   # K78: hesap alanlarının tahmini girdileri (yoğunluk tablosu, merkez gövde eşiği)
    if bos_kutle_kg is not None:
        bos, koken["bos_kutle_kg"] = float(bos_kutle_kg), "beyan"
    elif M > 0 and toplam["kapali_oran"] >= HACIM_KAPALI_MIN:
        bos, koken["bos_kutle_kg"] = round(M, 4), "hesap"
        dayanak["bos_kutle_kg"] = ["sabit:YOGUNLUK"]
        notlar.append("boş kütle beyanı verilmedi: malzeme yoğunluklarından (tipik değerler) hesaplandı")
    else:
        raise MeshHatasi("boş kütle beyanı yok ve montaj kapalı değil: kütle hesaplanamaz (--kutle verin)")
    kol = sum(YOGUNLUK[m] * abs(g.volume) for g, m in govdeler
              if m != "haric" and g.is_watertight and np.hypot(*g.centroid[:2]) >= MERKEZ_ORANI * r)
    atalet = cog = None
    h = hacim_ataleti(govdeler, bos)
    if h["atalet"] is not None and h["kapali_oran"] >= HACIM_KAPALI_MIN and \
            HACIM_OLCEK_ARALIGI[0] <= h["olcek"] <= HACIM_OLCEK_ARALIGI[1]:
        atalet = [[float(f"{v:.6g}") for v in row] for row in np.asarray(h["atalet"])]
        cog = [round(float(v), 5) for v in h["cog"]]
        koken["atalet_3x3"] = koken["atalet_cog_m"] = "hesap"
        dayanak["atalet_3x3"] = dayanak["atalet_cog_m"] = ["alan:bos_kutle_kg", *yogunluk_dayanagi(h["malzeme_kutle"])]
    else:
        notlar.append(f"hacim ataleti kapı dışı (kapalı %{100 * h['kapali_oran']:.0f}, ölçek "
                      f"{h['olcek'] if h['olcek'] is None else round(h['olcek'], 3)}): parametrik atalet kullanılır")
    if M > 0 and toplam["kapali_oran"] >= HACIM_KAPALI_MIN:
        kol_orani, koken["kol_kutle_orani"] = round(float(kol / M), 3), "hesap"
        dayanak["kol_kutle_orani"] = ["sabit:MERKEZ_ORANI", *yogunluk_dayanagi(toplam["malzeme_kutle"])]
    else:   # K75: kapalı olmayan yüzeylerin kütlesi bilinmez; kapalı parçaların oranı temsili değil
        kol_orani, koken["kol_kutle_orani"] = KOL_KUTLE_ORANI_VARSAYILAN, "tahmin"
        notlar.append(f"kol kütle oranı tahmin {KOL_KUTLE_ORANI_VARSAYILAN} (kapalı yüzey "
                      f"%{100 * toplam['kapali_oran']:.0f})")

    tum = trimesh.util.concatenate([g for g, m in govdeler]).bounds
    carpisma = (tum[1] - tum[0]).round(4).tolist()
    carpisma_m = ((tum[1] + tum[0]) / 2).round(4).tolist()
    n = len(hp)
    komsu = 2 * r * math.sin(math.pi / n)
    if max_pervane_inc is not None:
        max_p, koken["max_pervane_inc"] = float(max_pervane_inc), "beyan"
    else:   # K77: ölçülen komşu motor mesafesi − uç açıklığı
        max_p, koken["max_pervane_inc"] = pervane_ust_siniri_inc(komsu), "tahmin"
        notlar.append(f"en büyük pervane tahmini {max_p}\" (komşu motor {komsu * 1000:.0f} mm − "
                      f"{PERVANE_UC_ACIKLIGI_M * 1000:.0f} mm uç açıklığı); üretici beyanı varsa --pervane verin")
    if vida is None:
        vida = [v for v in STANDART_VIDA if (v <= 19 if 2 * r < 0.55 else v >= 19)]
        koken["motor_vida_araligi_mm"] = "tahmin"
    else:
        koken["motor_vida_araligi_mm"] = "beyan"
    if mtow_kg is None:
        mtow_kg, koken["mtow_kg"] = round(max(5.5 * bos, bos + 0.8), 2), "tahmin"
    else:
        koken["mtow_kg"] = "beyan"
    koken |= {"govde_kutu_m": "hesap", "govde_yaricap_m": "hesap", "carpisma_kutusu_m": "hesap",
              "carpisma_merkezi_m": "hesap", "hardpointler": "hesap",
              "otopilot_montaj": "tahmin", "batarya_montaj": "tahmin"}
    sha = hashlib.sha256(yol.read_bytes()).hexdigest()
    sase = {
        "sema_surumu": "1.1", "id": sase_id, "ad": ad, "kategori": "multirotor", "frame_duzeni": duzen,
        "bos_kutle_kg": bos, "kol_kutle_orani": kol_orani, "govde_kutu_m": govde_kutu, "govde_yaricap_m": govde_yaricap,
        "atalet_3x3": atalet, "atalet_cog_m": cog, "carpisma_kutusu_m": carpisma, "carpisma_merkezi_m": carpisma_m,
        "mesh": {"yol_veya_url": yol_kaydi or str(yol), "sha256": sha, "birim": "m", "yukari_eksen": yukari,
                 "ileri_eksen": ileri, "lisans": lisans, "kaynak": kaynak, "carpisma": "konveks",
                 "motor_dahil": motorlar is not None},
        "max_pervane_inc": max_p, "motor_vida_araligi_mm": [float(v) for v in vida], "mtow_kg": float(mtow_kg),
        "hardpointler": hp,
        "otopilot_montaj": {"xyz_m": [0.0, 0.0, round(float(mb[1][2]), 4)], "boyut_m": [0.06, 0.06, 0.03]},
        "batarya_montaj": {"xyz_m": [0.0, 0.0, round(float(mb[0][2]), 4)], "boyut_m": None},
        "kaynak": f"dronev cad-taslak: {kaynak}", "dayanak": dict(sorted(dayanak.items())),
        "koken": dict(sorted(koken.items())),
    }
    if atalet is None:
        sase.pop("atalet_3x3"), sase.pop("atalet_cog_m")
    if not dayanak:
        sase.pop("dayanak")
    Sase.model_validate(sase)
    return sase, notlar
