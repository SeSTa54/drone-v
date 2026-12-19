"""Fiziksel varsayım denetimi: tahmini girdilerin fizik sonucuna etkisi (duyarlılık + Monte Carlo).

Model `dronev/fizik/belirsizlik.py`'de (K79). Çalışan algoritmaları değiştirmez: katalogdaki her şase için `en_iyi_build` seçimini alır, kayıt alanlarını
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
from dronev.fizik.belirsizlik import (
    BATARYA_TAHMIN,
    BATARYA_Z_M,
    BELIRSIZLIK,
    BOS_KUTLE_TAHMIN,
    KOL_ORANI_ARALIGI,
    monte_carlo,
    oat,
)
from dronev.orkestra import en_iyi_build
from dronev.sema import Katalog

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
         f"tahminse ±%{BATARYA_TAHMIN*100:.0f}, beyansa ±%{BELIRSIZLIK['beyan']*50:.1f} (K81), ESC ±%50, batarya z ±{BATARYA_Z_M*100:.0f} cm, kf (hesap) ±%5. Aralıklar varsayımdır (rapor §6)."), ""]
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
