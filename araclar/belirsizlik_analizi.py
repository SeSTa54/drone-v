"""Fiziksel varsayım denetimi: tahmini girdilerin fizik sonucuna etkisi (duyarlılık + Monte Carlo).

Çalışan algoritmaları değiştirmez: katalogdaki her şase için `en_iyi_build` seçimini alır, kayıt alanlarını
`model_copy` ile bozar ve aynı `fizik_hesapla` fonksiyonunu çağırır. Çıktı Markdown tablolarıdır
(docs/arastirma/fiziksel-varsayim-denetimi/belirsizlik-sonuclari.md).

Belirsizlik modeli (BELIRSIZLIK) bir varsayımdır; gerekçeleri PHYSICAL_ASSUMPTIONS_AUDIT.md §6'da. Köken `beyan` ve
`hesap` olan alanlar dar, `tahmin` olanlar geniş aralıkla örneklenir. `olculmus` alan yok.

Kullanım: python3 araclar/belirsizlik_analizi.py [--n 2000] [--tohum 7] [--cikti dosya.md]
"""

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dronev import yollar
from dronev.fizik.hesapla import fizik_hesapla
from dronev.orkestra import en_iyi_build
from dronev.sema import Katalog
from dronev.sema.ortak import Koken

# (alan, köken) -> göreli yarı genişlik (düzgün dağılım ±w). kol_kutle_orani tahmini mutlak aralıktan örneklenir.
BELIRSIZLIK = {
    "beyan": 0.05,     # üretici beyanı: ölçüm kapsamı (ESC/iniş takımı dahil mi) ve tolerans belirsiz
    "hesap": 0.10,     # türetilmiş (girdileri beyan/tahmin karışık)
    "tahmin": 0.30,    # kural/mertebe
}
KOL_ORANI_ARALIGI = (0.30, 0.65)   # docs: X500 0.36, S900 0.38, S1000 0.44, F550 0.61, F330 0.74 (n=5)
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
    w = _w(b, "kutle_kg")
    g["batarya.kutle_kg"] = (b.kutle_kg * (1 - w / 2), b.kutle_kg * (1 + w / 2),   # LiPo kütle/kapasite saçılımı ±%15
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
    taban = _cikti(fizik_hesapla(cb, kati=False))
    sonuc = []
    for ad, (lo, hi, f) in girdiler(cb).items():
        a, u = _cikti(fizik_hesapla(f(cb, lo), kati=False)), _cikti(fizik_hesapla(f(cb, hi), kati=False))
        d = {k: (u[k] - a[k]) / abs(taban[k]) if taban[k] else 0.0 for k in CIKTILAR if k != "cog_z"}
        d["cog_z"] = u["cog_z"] - a["cog_z"]   # mutlak (m)
        sonuc.append((ad, d))
    return sonuc


def monte_carlo(cb, n: int, rng) -> dict:
    g = girdiler(cb)
    adlar = list(g)
    X = np.column_stack([rng.uniform(g[a][0], g[a][1], n) for a in adlar])
    Y = {k: np.empty(n) for k in (*CIKTILAR, "gecti")}
    kalan: dict[str, int] = {}
    for i in range(n):
        c = cb
        for j, a in enumerate(adlar):
            c = g[a][2](c, X[i, j])
        o = _cikti(fizik_hesapla(c, kati=False))
        for k, dizi in Y.items():
            dizi[i] = o[k]
        for ad in o["kalan"]:
            kalan[ad] = kalan.get(ad, 0) + 1
    # birinci dereceden Sobol indeksi, kantil kutulama tahmincisi: Var(E[Y|Xi]) / Var(Y)
    sobol = {}
    for k in ("itki_orani", "Ixx", "Izz"):
        y, vy = Y[k], Y[k].var()
        s = {}
        for j, a in enumerate(adlar):
            kut = np.quantile(X[:, j], np.linspace(0, 1, 21))
            idx = np.clip(np.searchsorted(kut, X[:, j], side="right") - 1, 0, 19)
            ort = np.array([y[idx == b].mean() for b in range(20) if np.any(idx == b)])
            agr = np.array([np.mean(idx == b) for b in range(20) if np.any(idx == b)])
            s[a] = float((agr * (ort - y.mean()) ** 2).sum() / vy) if vy > 0 else 0.0
        sobol[k] = s
    return {"Y": Y, "sobol": sobol, "kalan": kalan}


HUCRE_NOMINAL_V = {"3S": 11.1, "4S": 14.8, "6S": 22.2}


def rpm_kv_denetimi(kat) -> list[str]:
    """K40 açık sorusu: tablo devri mekanik mi, elektriksel mi? Yük altında mekanik devir KV·V'yi aşamaz (ideal boşta
    devir); elektriksel devir kutup çifti sayısı (22xx–41xx motorlarda 6–7) kadar büyük olurdu. Oran = en yüksek tablo
    devri / (KV · en yüksek tablo gerilimi; gerilim yoksa hücre nominali)."""
    import json
    satir = []
    for yol in sorted((yollar.VERI / "ham").glob("*.json")):
        h = json.loads(yol.read_text(encoding="utf-8"))
        m = kat._motor.get(h["motor_id"])
        rpm = max(s["rpm"] for s in h["satirlar"])
        v = max((s.get("voltaj_v") or 0) for s in h["satirlar"])
        kaynak = "tablo"
        if not v:
            v, kaynak = HUCRE_NOMINAL_V[h["hucre"]], "nominal"
        oran = rpm / (m.kv * v) if (m and m.kv) else None
        satir.append((h["id"], m.kv if m else None, v, kaynak, rpm, oran))
    oranlar = [s[5] for s in satir if s[5] is not None]
    L = ["## 4. Devir dayanağı denetimi (KV sınırı)", "",
         (f"{len(oranlar)}/{len(satir)} tablo: en yüksek devir / (KV·V) en küçük {min(oranlar):.2f}, medyan "
          f"{float(np.median(oranlar)):.2f}, en büyük {max(oranlar):.2f}. Mekanik devirde oran < 1 olmalı; elektriksel "
          "devir ≥ 3 verirdi. ") + ("Bütün tablolar mekanik devirle tutarlı." if max(oranlar) < 1
                                   else "Oranı 1'i aşan tablo var: devir dayanağını denetleyin."), "",
         "| Ham tablo | KV | V | V kaynağı | rpm_max | Oran |", "|---|---:|---:|---|---:|---:|"]
    L += [f"| {i} | {kv} | {v:.1f} | {k} | {r:.0f} | {o:.3f} |" if o is not None else f"| {i} | – | | | {r:.0f} | – |"
          for i, kv, v, k, r, o in satir]
    return L + [""]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, default=2000)
    p.add_argument("--tohum", type=int, default=7)
    p.add_argument("--cikti", type=Path)
    a = p.parse_args()
    rng = np.random.default_rng(a.tohum)
    kat = Katalog.yukle(yollar.VERI)
    L = ["# Belirsizlik ve duyarlılık sonuçları", "",
         f"`python3 araclar/belirsizlik_analizi.py --n {a.n} --tohum {a.tohum}` çıktısı. Elle düzenlemeyin.", "",
         ("Her şase için `en_iyi_build` seçimi (dronev olustur ile aynı) taban alınır. Girdiler etkin köken sınıfına "
          "göre (K78) "
          f"düzgün dağılımla bozulur: beyan ±%{BELIRSIZLIK['beyan']*100:.0f}, hesap ±%{BELIRSIZLIK['hesap']*100:.0f}, "
         f"tahmin ±%{BELIRSIZLIK['tahmin']*100:.0f} (boş kütle tahminse ±%{BOS_KUTLE_TAHMIN*100:.0f}); kol kütle oranı tahminse {KOL_ORANI_ARALIGI}; batarya kütlesi "
         f"±%15, ESC ±%50, batarya z ±{BATARYA_Z_M*100:.0f} cm, kf (hesap) ±%5. Aralıklar varsayımdır (rapor §6)."), ""]
    ozet, oat_satir, sobol_satir = [], [], []
    for sid, s in sorted(kat._sase.items()):
        sec = en_iyi_build(kat, s)
        if sec is None:
            ozet.append(f"| {sid} | seçim yok | | | | | | | |")
            continue
        _, b, fs = sec
        cb = kat.coz(b)
        mc = monte_carlo(cb, a.n, rng)
        Y = mc["Y"]

        def bant(k, Y=Y):
            q = np.percentile(Y[k], [5, 50, 95])
            return f"{(q[0] / q[1] - 1):+.0%} / {(q[2] / q[1] - 1):+.0%}"
        q = np.percentile(Y["itki_orani"], [5, 50, 95])
        ozet.append(f"| {sid} | {b.itki_cifti_id} + {b.batarya_id} | {fs.itki_orani:.3f} | {q[0]:.3f}–{q[2]:.3f} | "
                    f"{bant('toplam_kutle_kg')} | {bant('Ixx')} | {bant('Izz')} | {100 * (1 - Y['gecti'].mean()):.1f} | "
                    + (", ".join(f"{k} %{100 * v / a.n:.0f}" for k, v in sorted(mc["kalan"].items())) or "–") + " |")
        for ad, d in oat(cb):
            oat_satir.append(f"| {sid} | {ad} | {d['toplam_kutle_kg']:+.1%} | {d['itki_orani']:+.1%} | {d['Ixx']:+.1%} | "
                             f"{d['Iyy']:+.1%} | {d['Izz']:+.1%} | {d['cog_z'] * 1000:+.1f} |")
        for k in ("itki_orani", "Ixx", "Izz"):
            en = sorted(mc["sobol"][k].items(), key=lambda x: -x[1])[:3]
            sobol_satir.append(f"| {sid} | {k} | " + ", ".join(f"{ad} {v:.2f}" for ad, v in en) + " |")
    L += ["## 1. Monte Carlo özeti (5.–95. yüzdelik, medyana göre)", "",
          "| Şase | Seçim | İtki oranı (taban) | İtki oranı %5–%95 | Kütle | Ixx | Izz | Kapı dışı (%) | Kalan kontrol |",
          "|---|---|---:|---|---|---|---|---:|---|", *ozet, "",
          "## 2. Birinci dereceden Sobol indeksleri (en etkili 3 girdi)", "",
          "| Şase | Çıktı | Girdi S1 |", "|---|---|---|", *sobol_satir, "",
          "## 3. Tek seferde bir girdi (alt uç → üst uç değişimi)", "",
          "Göreli değişim (üst − alt) / taban; CoG z mutlak (mm).", "",
          "| Şase | Girdi | Kütle | İtki oranı | Ixx | Iyy | Izz | CoG z (mm) |", "|---|---|---:|---:|---:|---:|---:|---:|",
          *oat_satir, "", *rpm_kv_denetimi(kat)]
    metin = "\n".join(L)
    if a.cikti:
        a.cikti.parent.mkdir(parents=True, exist_ok=True)
        a.cikti.write_text(metin, encoding="utf-8")
    else:
        print(metin)


if __name__ == "__main__":
    main()
