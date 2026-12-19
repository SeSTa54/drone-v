"""K42: katalog kayıtlarının 1.0 → 1.1 göçü (alan bazlı köken) ve köken özeti."""

import json
from collections import Counter
from pathlib import Path

from ..hatalar import SemaHatasi
from .ortak import SEMA_SURUMU, Koken
from .parcalar import BataryaProfili, ItkiCifti, Sase

KLASORLER = {"saseler": Sase, "itki": ItkiCifti, "bataryalar": BataryaProfili}  # escler 1.1 ile başladı (K83)


def _yaz(yol: Path, d: dict) -> None:
    yol.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def katalog_goc(veri: Path) -> list[tuple[Path, str]]:
    """1.0 kayıtlarını yerinde 1.1'e çevirir. Ham tablosu olan itki kaydı katsayi ile yeniden üretilir
    (alan kökeni tablodan bilinir); olmayan kayıt `goc_1_0` kuralıyla çevrilir. Dönen: (yol, yöntem)."""
    from ..katsayi import uydur

    veri = Path(veri)
    yapilan = []
    for klasor, model in KLASORLER.items():
        for yol in sorted((veri / klasor).glob("*.json")):
            d = json.loads(yol.read_text(encoding="utf-8"))
            if d.get("sema_surumu") == SEMA_SURUMU:
                continue
            ham = veri / "ham" / yol.name
            if klasor == "itki" and ham.exists():
                yeni, _ = uydur(json.loads(ham.read_text(encoding="utf-8")))
                yontem = "katsayi (ham tablodan)"
            else:
                yeni = model.goc_1_0(d)
                yontem = "goc_1_0 kuralı"
            try:
                model.model_validate(yeni)
            except Exception as e:
                raise SemaHatasi(f"{yol}: göç sonrası kayıt geçersiz: {e}") from e
            _yaz(yol, yeni)
            yapilan.append((yol, yontem))
    return yapilan


def koken_ozeti(katalog) -> str:
    """Kataloğun alan kökeni dağılımı (docs/katalog/koken-ozeti.md). Veri boşluklarını görünür kılar."""
    sira = list(Koken)
    satirlar = ["# Katalog köken özeti", "", "`dronev koken-ozeti` tarafından üretildi. Elle düzenlemeyin.", "",
                ("Her sayı, kaydın zorunlu fiziksel alanlarından kaçının o kökene sahip olduğunu gösterir (K42). "
                 "olculmus: bu projede ölçüldü; beyan: üretici/kaynak değeri; hesap: açık bir yöntemle türetildi; "
                 "tahmin: varsayım veya mertebe. Alt alan etiketleri (ör. hardpointler.z) ayrıca listelenir. "
                 "K78: `hesap←tahmin` sütunu, etiketi hesap olup dayanağındaki girdilerden biri tahmin olan alanları "
                 "sayar (bunlar `hesap` sütununda da sayılır; etkin belirsizlikleri tahmin düzeyindedir)."), ""]
    toplam = Counter()
    for baslik, kayitlar in (("Şaseler", katalog._sase), ("İtki çiftleri", katalog._itki),
                             ("Motorlar", katalog._motor), ("Bataryalar", katalog._batarya),
                             ("ESC'ler (K83)", katalog._esc)):
        satirlar += [f"## {baslik}", "", "| Kayıt | " + " | ".join(k.value for k in sira)
                     + " | hesap←tahmin | Tahmin alanları |", "|---|" + "---:|" * (len(sira) + 1) + "---|"]
        for id_, k in sorted(kayitlar.items()):
            c = Counter(k.koken[a] for a in k.KOKEN_ZORUNLU if a in k.koken)
            tg = [a for a in k.tahmin_girdili_alanlar if a in k.KOKEN_ZORUNLU]
            toplam.update(c)
            toplam["hesap←tahmin"] += len(tg)
            satirlar.append(f"| {id_} | " + " | ".join(str(c[s]) for s in sira) + f" | {len(tg)} | "
                            + (", ".join(k.tahmini_alanlar + [f"{a} (hesap←tahmin)" for a in tg]) or "–") + " |")
        satirlar.append("")
    n = sum(toplam[s] for s in sira) or 1
    satirlar += ["## Toplam", "", "| Köken | Alan | Oran |", "|---|---:|---:|"]
    satirlar += [f"| {s.value} | {toplam[s]} | %{100 * toplam[s] / n:.0f} |" for s in sira]
    satirlar.append(f"| hesap←tahmin (hesabın alt kümesi, K78) | {toplam['hesap←tahmin']} | "
                    f"%{100 * toplam['hesap←tahmin'] / n:.0f} |")
    return "\n".join(satirlar) + "\n"
