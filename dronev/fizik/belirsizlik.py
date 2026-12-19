"""K79: tahmini girdilerin fizik sonucuna yayılımı (OAT, Monte Carlo, birinci dereceden Sobol).

Engineering doğruluk modu (`dogruluk.py`) ve `araclar/belirsizlik_analizi.py` bunu kullanır. Belirsizlik modeli bir
varsayımdır; aralıkların gerekçesi PHYSICAL_ASSUMPTIONS_AUDIT.md §6. Girdiler etkin kökene göre (K78) örneklenir.
Her örnek `fizik_hesapla(..., mod=prototype)` ile hesaplanır: iç döngü doğruluk kapısını yeniden çağırmaz.
"""

import numpy as np

from ..sema.ortak import DogrulukModu, Koken
from .hesapla import fizik_hesapla

PROTOTYPE = DogrulukModu.PROTOTYPE

# (alan, köken) -> göreli yarı genişlik (düzgün dağılım ±w). kol_kutle_orani tahmini mutlak aralıktan örneklenir.
BELIRSIZLIK = {
    "beyan": 0.05,     # üretici beyanı: ölçüm kapsamı (ESC/iniş takımı dahil mi) ve tolerans belirsiz
    "hesap": 0.10,     # türetilmiş (girdileri beyan/tahmin karışık)
    "tahmin": 0.30,    # kural/mertebe
}
# K81: veri X500 0.36, S900 0.38, S1000 0.44 (karbon boru), F550 0.61, F330 0.74, kopya F450 kolu 0.71 (kalıp
# plastik). Kayıtta malzeme sınıfı yok: aralık iki kümenin birleşimi (eski 0.30–0.65 kendi verisini dışlıyordu).
KOL_ORANI_ARALIGI = (0.30, 0.80)
BATARYA_TAHMIN = 0.25            # K81: genel tahmin paketleri Tattu beyanlarına göre −%10…+%24 (n=5)
BOS_KUTLE_TAHMIN = 0.40          # 18 beyanlı şasede log-artık std 0.39 (×/÷1.48)
BATARYA_Z_M = 0.02                 # batarya montaj yüksekliği ±2 cm (kayıtlarda hep tahmin)
CIKTILAR = ("toplam_kutle_kg", "itki_orani", "Ixx", "Iyy", "Izz", "cog_z")


def _cikti(fs) -> dict:
    I = np.asarray(fs.atalet_3x3)
    return {"toplam_kutle_kg": fs.toplam_kutle_kg, "itki_orani": fs.itki_orani, "Ixx": I[0, 0], "Iyy": I[1, 1],
            "Izz": I[2, 2], "cog_z": fs.cog_m[2], "gecti": fs.gecti,
            "kalan": [k.ad for k in fs.kontroller if not k.gecti]}


def _w(kayit, alan) -> float:
    k = kayit.etkin_koken_of(alan)   # K78: hesap ama tahmin girdili alan tahmin aralığıyla örneklenir
    return BELIRSIZLIK[k.value] if k is not None else BELIRSIZLIK["tahmin"]


def girdiler(cb) -> dict:
    """Bozulabilir girdiler: ad -> (alt, üst, uygula(cb, değer) -> cb). Kayıttaki atalet_3x3 varsa kol oranı etkisizdir."""
    s, it, b = cb.sase, cb.itki, cb.batarya

    def sase_g(**kw):
        return lambda c, v: c.model_copy(update={"sase": c.sase.model_copy(update={k: f(v) for k, f in kw.items()})})

    def itki_g(alan):
        return lambda c, v: c.model_copy(update={"itki": c.itki.model_copy(update={alan: v})})

    g = {}
    w = _w(s, "bos_kutle_kg")
    if s.koken_of("bos_kutle_kg") is Koken.TAHMIN:
        w = BOS_KUTLE_TAHMIN   # k·D² kuralının beyanlara göre saçılımı (rapor §3.1)
    g["sase.bos_kutle_kg"] = (s.bos_kutle_kg * (1 - w), s.bos_kutle_kg * (1 + w), sase_g(bos_kutle_kg=lambda v: v))
    if s.atalet_3x3 is None:
        if s.koken_of("kol_kutle_orani") is Koken.TAHMIN:
            lo, hi = KOL_ORANI_ARALIGI
        else:
            w = _w(s, "kol_kutle_orani")
            lo, hi = s.kol_kutle_orani * (1 - w), min(1.0, s.kol_kutle_orani * (1 + w))
        g["sase.kol_kutle_orani"] = (lo, hi, sase_g(kol_kutle_orani=lambda v: v))
        w = _w(s, "govde_kutu_m")
        g["sase.govde_kutu_m (ölçek)"] = (1 - w, 1 + w, sase_g(govde_kutu_m=lambda v: tuple(x * v for x in s.govde_kutu_m)))
    else:
        w = 0.20  # K50: kabuk/parametrik ayrışması ve yoğunluk tahmini; ölçüm yok
        g["sase.atalet_3x3 (ölçek)"] = (1 - w, 1 + w, sase_g(atalet_3x3=lambda v: tuple(tuple(x * v for x in r)
                                                                                           for r in s.atalet_3x3)))
    w = BATARYA_TAHMIN if b.etkin_koken_of("kutle_kg") is Koken.TAHMIN else _w(b, "kutle_kg") / 2
    g["batarya.kutle_kg"] = (b.kutle_kg * (1 - w), b.kutle_kg * (1 + w),   # beyan ±%2.5 (Tattu toleransı ±20 g/940 g)
                             lambda c, v: c.model_copy(update={"batarya": c.batarya.model_copy(update={"kutle_kg": v})}))
    z0 = s.batarya_montaj.xyz_m

    def bat_z(c, v):
        m = c.sase.batarya_montaj.model_copy(update={"xyz_m": (z0[0], z0[1], z0[2] + v)})
        return c.model_copy(update={"sase": c.sase.model_copy(update={"batarya_montaj": m})})
    g["sase.batarya_montaj.z (m)"] = (-BATARYA_Z_M, BATARYA_Z_M, bat_z)
    for alan, ek in (("motor_kutle_kg", 1.0), ("pervane_kutle_kg", 1.0), ("esc_kutle_kg", 5 / 3), ("kf", 1.0)):
        v0 = getattr(it, alan)
        w = _w(it, alan) * ek    # ESC: 5 g + 0.8 g/A kuralı, kapsam (4in1/tekli) belirsiz → ±%50
        if alan == "kf" and it.koken_of("kf") is Koken.HESAP:
            w = 0.05             # eğri uydurma + üretici stand belirsizliği; rpm dayanağı ayrı senaryo (K40)
        g[f"itki.{alan}"] = (v0 * (1 - w), v0 * (1 + w), itki_g(alan))
    return g


def oat(cb) -> list[tuple[str, dict]]:
    """Tek seferde bir girdi: alt ve üst uçta çıktıların göreli değişimi (üst − alt) / taban."""
    taban = _cikti(fizik_hesapla(cb, kati=False, mod=PROTOTYPE))
    sonuc = []
    for ad, (lo, hi, f) in girdiler(cb).items():
        a, u = _cikti(fizik_hesapla(f(cb, lo), kati=False, mod=PROTOTYPE)), _cikti(fizik_hesapla(f(cb, hi), kati=False, mod=PROTOTYPE))
        d = {k: (u[k] - a[k]) / abs(taban[k]) if taban[k] else 0.0 for k in CIKTILAR if k != "cog_z"}
        d["cog_z"] = u["cog_z"] - a["cog_z"]   # mutlak (m)
        sonuc.append((ad, d))
    return sonuc


def monte_carlo(cb, n: int, rng, sobol: bool = True) -> dict:
    g = girdiler(cb)
    adlar = list(g)
    X = np.column_stack([rng.uniform(g[a][0], g[a][1], n) for a in adlar])
    Y = {k: np.empty(n) for k in (*CIKTILAR, "gecti")}
    kalan: dict[str, int] = {}
    for i in range(n):
        c = cb
        for j, a in enumerate(adlar):
            c = g[a][2](c, X[i, j])
        o = _cikti(fizik_hesapla(c, kati=False, mod=PROTOTYPE))
        for k, dizi in Y.items():
            dizi[i] = o[k]
        for ad in o["kalan"]:
            kalan[ad] = kalan.get(ad, 0) + 1
    if not sobol:
        return {"Y": Y, "sobol": {}, "kalan": kalan}
    # birinci dereceden Sobol indeksi, kantil kutulama tahmincisi: Var(E[Y|Xi]) / Var(Y)
    sobol_ = {}
    for k in ("itki_orani", "Ixx", "Izz"):
        y, vy = Y[k], Y[k].var()
        s = {}
        for j, a in enumerate(adlar):
            kut = np.quantile(X[:, j], np.linspace(0, 1, 21))
            idx = np.clip(np.searchsorted(kut, X[:, j], side="right") - 1, 0, 19)
            ort = np.array([y[idx == b].mean() for b in range(20) if np.any(idx == b)])
            agr = np.array([np.mean(idx == b) for b in range(20) if np.any(idx == b)])
            s[a] = float((agr * (ort - y.mean()) ** 2).sum() / vy) if vy > 0 else 0.0
        sobol_[k] = s
    return {"Y": Y, "sobol": sobol_, "kalan": kalan}
