"""K71: STEP montajında B-rep (analitik yüzey) hacim özellikleri ve üçgenlenmiş hesapla çapraz kontrol.

K60 kütle özellikleri cascadio'nun üçgenlediği ağdan hesaplanır; kavisli yüzeylerde üçgenleme hacmi küçültür. CAD-to-SIM
(GEOMETRI, TASARIM) STEP için OCCT BRepGProp ile kesin hacim ister. Bu modül her katının hacmini, ağırlık merkezini ve
birim yoğunluklu atalet tensörünü B-rep'ten hesaplar ve aynı dosyanın ağ hesabıyla karşılaştırır. Yoğunluk/malzeme
seçimi K60'taki gibi parça adından yapılır; burada yalnız geometri (hacim, CoG) karşılaştırılır.

OCP (cadquery-ocp, Apache-2.0 sarmalayıcı, OCCT LGPL-2.1 + istisna) isteğe bağlıdır: yoksa BrepYok hatası.
"""

from pathlib import Path

import numpy as np

UZUNLUK_M = {"MM": 1e-3, "CM": 1e-2, "M": 1.0, "INCH": 0.0254, "IN": 0.0254}


class BrepYok(RuntimeError):
    """OCP kurulu değil."""


def brep_katilari(yol: Path) -> list[dict]:
    """STEP'teki her katı: hacim_m3, cog_m (kaynak eksenleri, metre), atalet_birim_3x3 (yoğunluk 1 kg/m³, CoG'de)."""
    try:
        from OCP.BRepGProp import BRepGProp
        from OCP.GProp import GProp_GProps
        from OCP.IFSelect import IFSelect_ReturnStatus
        from OCP.Interface import Interface_Static
        from OCP.STEPControl import STEPControl_Reader
        from OCP.TopAbs import TopAbs_SOLID
        from OCP.TopExp import TopExp_Explorer
    except ImportError as e:  # pragma: no cover - ortam bağımlı
        raise BrepYok("B-rep kontrolü için OCP gerekli: pip install cadquery-ocp-novtk") from e
    okuyucu = STEPControl_Reader()
    if okuyucu.ReadFile(str(yol)) != IFSelect_ReturnStatus.IFSelect_RetDone:
        raise ValueError(f"{Path(yol).name}: STEP okunamadı")
    okuyucu.TransferRoots()
    L = UZUNLUK_M[Interface_Static.CVal_s("xstep.cascade.unit").upper()]   # OCCT çıktı birimi (varsayılan MM)
    kesif = TopExp_Explorer(okuyucu.OneShape(), TopAbs_SOLID)
    katilar = []
    while kesif.More():
        p = GProp_GProps()
        BRepGProp.VolumeProperties_s(kesif.Current(), p)
        c = p.CentreOfMass()
        M = p.MatrixOfInertia()                      # CoG'de, birim yoğunluk, OCCT uzunluk birimi^5
        I = np.array([[M.Value(i, j) for j in (1, 2, 3)] for i in (1, 2, 3)])
        katilar.append({"hacim_m3": abs(p.Mass()) * L ** 3, "cog_m": [c.X() * L, c.Y() * L, c.Z() * L],
                        "atalet_birim_3x3": (I * L ** 5).tolist()})
        kesif.Next()
    return katilar


def brep_karsilastir(yol: Path, yukari: str = "+z", ileri: str = "+x", esik_m: float = 0.002) -> dict:
    """B-rep katıları ile ağ parçalarını (K60, yalnız kapalı olanlar) CoG yakınlığıyla eşler (esik_m içinde, en
    yakın; her ağ parçası bir kez). Döner: toplam hacimler ve göreli fark, eşleşen parça sayısı, en büyük parça hacim
    farkı, eşleşmeyenler."""
    from .hat import eksen_matrisi, parca_kutle_ozellikleri

    E = eksen_matrisi(yukari, ileri)[:3, :3]
    katilar = brep_katilari(yol)
    ag = [p for p in parca_kutle_ozellikleri(yol, yukari=yukari, ileri=ileri)["parcalar"] if p["kapali"]]
    agC = np.array([p["cog_m"] for p in ag]) if ag else np.zeros((0, 3))
    kullanildi, eslesme = set(), []
    for k in katilar:
        c = E @ np.asarray(k["cog_m"])
        if not len(agC):
            break
        d = np.linalg.norm(agC - c, axis=1)
        d[list(kullanildi)] = np.inf
        j = int(np.argmin(d))
        if d[j] <= esik_m and abs(ag[j]["hacim_m3"] - k["hacim_m3"]) <= 0.5 * k["hacim_m3"]:
            kullanildi.add(j)
            eslesme.append((k, ag[j]))
    Vb = sum(k["hacim_m3"] for k in katilar)
    Va = sum(p["hacim_m3"] for p in ag)
    farklar = [(a["hacim_m3"] - k["hacim_m3"]) / k["hacim_m3"] for k, a in eslesme if k["hacim_m3"] > 0]
    en = max(range(len(farklar)), key=lambda i: abs(farklar[i])) if farklar else None
    return {"brep_kati": len(katilar), "ag_kapali_parca": len(ag), "eslesen": len(eslesme),
            "brep_hacim_m3": Vb, "ag_hacim_m3": Va, "toplam_goreli_fark": (Va - Vb) / Vb if Vb else None,
            "eslesen_goreli_fark_ort": float(np.mean(farklar)) if farklar else None,
            "en_buyuk_parca_farki": None if en is None else {"ad": eslesme[en][1]["ad"], "goreli": farklar[en]},
            "eslesmeyen_brep": len(katilar) - len(eslesme)}
