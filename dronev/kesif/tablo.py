"""Keşif raporlarından insan okunur katalog tablosu (docs/katalog/sase-katalogu.md). Elle düzenlenmez."""

import json
import time
from pathlib import Path


def _d(r, alan, bicim="{}"):
    o = r["olculer"].get(alan)
    if not o:
        return "~4 (varsayılan)" if alan == "motor_sayisi" else "–"
    v = o["deger"]
    if isinstance(v, list):
        v = "/".join(f"{x:g}" if isinstance(x, (int, float)) else str(x) for x in v)
    elif isinstance(v, float):
        v = f"{v:g}"
    isaret = {"yuksek": "", "orta": "", "dusuk": "~"}[o["guven"]]
    return isaret + bicim.format(v) + (" ⚠" if o.get("catisma") else "")


def tablo_yaz(veri: Path, hedef: Path) -> Path:
    raporlar = []
    for y in sorted((veri / "katalog").glob("*.json")):
        try:
            d = json.loads(y.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        if "karar_noktalari" in d:
            raporlar.append(d)
    satir = ["# Şase kataloğu", "",
             (f"`dronev kesif-tablo` ile {time.strftime('%Y-%m-%d')} tarihinde `veri/katalog/*.json` keşif raporlarından "
             "üretildi. Elle düzenlemeyin; `dronev kesfet` ile güncelleyin."), "",
             "Gösterim: `~` düşük güven (zayıf desen veya yalnız ürün adı), `⚠` kaynaklar arası çatışma, `–` bulunamadı.",
             "", ("| Şase | Motor | Dingil mm | Kütle g | Max pervane \" | Motor vida mm | Hücre | 3D model (lisans) | "
                 "Yol | Durum | Açık karar |"),
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(raporlar, key=lambda r: r["sase_id"]):
        m = r.get("secilen_model")
        model = f"{m['kaynak']} ({m['lisans']['kimlik']})" if m else (
            "belirsiz lisanslı aday var" if any(k["kod"] == "lisans_belirsiz" for k in r["karar_noktalari"]) else "yok")
        acik = ", ".join(sorted({k["kod"] for k in r["karar_noktalari"]})) or "–"
        satir.append(f"| {r['ad']} (`{r['sase_id']}`) | {_d(r, 'motor_sayisi')} | {_d(r, 'dingil_mm')} | "
                     f"{_d(r, 'bos_kutle_g')} | {_d(r, 'max_pervane_inc')} | {_d(r, 'motor_vida_mm')} | {_d(r, 'hucre')} | "
                     f"{model} | {r['entegrasyon_yolu']} | {r['durum']} | {acik} |")
    satir += ["", "## Kaynaklar", ""]
    for r in sorted(raporlar, key=lambda r: r["sase_id"]):
        okunan = [s["url"] for s in r["sayfalar"] if s["durum"] != "erisilemedi"]
        satir.append(f"- **{r['ad']}**: " + (", ".join(f"<{u}>" if u.startswith("http") else u for u in okunan)
                                             or "okunan sayfa yok"))
    hedef.parent.mkdir(parents=True, exist_ok=True)
    hedef.write_text("\n".join(satir) + "\n", encoding="utf-8")
    return hedef
