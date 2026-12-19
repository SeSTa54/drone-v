"""K80: gövde başına üreticinin/satıcının önerdiği veya kitle gelen bileşenler (veri/oneri_bilesen/<sase_id>.json).

Kayıtlar yalnız beyan veridir: her bileşen değerinin yanında kaynak URL'si ve sayfadaki kısa alıntı durur, sayfada
olmayan değer null kalır ve `bulunamadi` listesine yazılır. Değerler çoğu zaman aralıktır (ör. "3S-4S", [12, 15] inç),
bu yüzden bileşen alanları serbest biçimlidir; burada yalnız karşılaştırmanın kullandığı alanlar yorumlanır.

`oneri_ozeti` kataloğun bugünkü seçimini (dronev olustur ölçütü) öneriyle karşılaştırır: hücre sayısı, pervane çapı,
motor KV'si. Seçimi değiştirmez; uyumsuzluk rapordur.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from .sema.parcalar import ID_DESENI

PERVANE_TOLERANS_INC = 0.5   # 9.4" kit pervanesi ile 9.5" katalog pervanesi aynı sınıf sayılır
KV_TOLERANS = 0.15           # tek KV beyanında ±%15 (aynı stator sınıfında KV varyantları bu aralıkta)


class OneriBileseni(BaseModel):
    model_config = ConfigDict(extra="allow")
    kaynak: str = Field(pattern=r"^https://")
    alinti: str = Field(min_length=1)


class ToplamKutle(BaseModel):
    model_config = ConfigDict(extra="allow")
    ne: str = Field(min_length=1)
    kutle_g: Any
    kaynak: str = Field(pattern=r"^https://")
    alinti: str = Field(min_length=1)


class OneriBilesenKaydi(BaseModel):
    model_config = ConfigDict(extra="forbid")
    sema_surumu: Literal["1.1"]
    sase_id: str = Field(pattern=ID_DESENI)
    koken: Literal["beyan"] = "beyan"
    kit_tipi: Literal["yalniz_sase", "arf", "combo", "belirsiz"]
    kit_notu: str = ""
    motor: OneriBileseni | None = None
    esc: OneriBileseni | None = None
    pervane: OneriBileseni | None = None
    batarya: OneriBileseni | None = None
    toplam_kutleler: list[ToplamKutle] = []
    itki_verisi: str | None = None
    bulunamadi: list[str] = []
    notlar: str = ""


def oneri_yukle(veri: Path) -> dict[str, OneriBilesenKaydi]:
    d = veri / "oneri_bilesen"
    kayitlar = {}
    for p in sorted(d.glob("*.json")):
        k = OneriBilesenKaydi.model_validate(json.loads(p.read_text(encoding="utf-8")))
        if k.sase_id != p.stem:
            raise ValueError(f"{p.name}: sase_id '{k.sase_id}' dosya adıyla aynı olmalı")
        kayitlar[k.sase_id] = k
    return kayitlar


def hucre_kumesi(metin: str | None) -> set[int] | None:
    """'3S-4S' → {3,4}; '4S' → {4}; '2S-6S' → {2..6}; '3S (ArduPilot) / 4S (CubePilot)' → {3,4}."""
    if not metin:
        return None
    kume: set[int] = set()
    for a, b in re.findall(r"(\d)S(?:\s*[-~]\s*(\d)S)?", metin):
        kume.update(range(int(a), int(b or a) + 1))
    return kume or None


def _aralik(v) -> tuple[float, float] | None:
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v), float(v)
    sayilar = [float(x) for x in v if isinstance(x, (int, float))]
    return (min(sayilar), max(sayilar)) if sayilar else None


def pervane_uyumu(oneri: OneriBileseni | None, cap_inc: float) -> str:
    r = _aralik(getattr(oneri, "cap_inc", None)) if oneri else None
    if r is None:
        return "öneri yok"
    return "uyumlu" if r[0] - PERVANE_TOLERANS_INC <= cap_inc <= r[1] + PERVANE_TOLERANS_INC else "uyumsuz"


def kv_uyumu(oneri: OneriBileseni | None, kv: int | None) -> str:
    v = getattr(oneri, "kv", None) if oneri else None
    r = _aralik(v)
    if r is None or kv is None:
        return "öneri yok" if r is None else "KV bilinmiyor"
    if isinstance(v, (int, float)):
        lo, hi = r[0] * (1 - KV_TOLERANS), r[1] * (1 + KV_TOLERANS)
    else:
        lo, hi = r
    return "uyumlu" if lo <= kv <= hi else "uyumsuz"


def hucre_uyumu(oneri: OneriBileseni | None, hucre: str) -> str:
    kume = hucre_kumesi(getattr(oneri, "hucre", None)) if oneri else None
    if kume is None:
        return "öneri yok"
    return "uyumlu" if int(_hucre_metni(hucre).rstrip("S")) in kume else "uyumsuz"


def _hucre_metni(h) -> str:
    return getattr(h, "value", h)


def _deger(b: OneriBileseni | None, alan: str) -> str:
    v = getattr(b, alan, None) if b else None
    if v is None:
        return "–"
    if isinstance(v, list):
        return "–".join(f"{x:g}" if isinstance(x, (int, float)) else str(x) for x in v)
    return f"{v:g}" if isinstance(v, (int, float)) else str(v)


def oneri_ozeti(veri: Path) -> str:
    from .orkestra import en_iyi_build
    from .sema import Katalog

    katalog = Katalog.yukle(veri)
    oneriler = oneri_yukle(veri)
    s = ["# Gövdelerin önerilen / kitle gelen bileşenleri (K80)", "",
         ("`dronev oneri-ozeti` ile üretilir; elle düzenlenmez. Veri: `veri/oneri_bilesen/<sase_id>.json` (köken "
          "beyan, her değerin kaynak URL'si ve alıntısı kayıtta). Seçim sütunu `dronev olustur`'un bugünkü ölçütüyle "
          "seçilen itki çifti + bataryadır; öneri seçimi değiştirmez, uyumsuzluk yalnız raporlanır."), "",
         f"Tolerans: pervane ±{PERVANE_TOLERANS_INC:g} inç, tek KV beyanında ±%{KV_TOLERANS * 100:.0f}.",
         "",
         "## Öneri", "",
         "| gövde | kit | motor (KV, kütle g) | ESC (A, kütle g, konum) | pervane (inç, kütle g) | batarya (hücre, mAh) |",
         "|---|---|---|---|---|---|"]
    for sid, o in oneriler.items():
        s.append(f"| {sid} | {o.kit_tipi} | {_deger(o.motor, 'model')} ({_deger(o.motor, 'kv')} KV, "
                 f"{_deger(o.motor, 'kutle_g')}) | {_deger(o.esc, 'surekli_akim_a')} A, {_deger(o.esc, 'kutle_g')}, "
                 f"{_deger(o.esc, 'konum')} | {_deger(o.pervane, 'cap_inc')}×{_deger(o.pervane, 'adim_inc')}, "
                 f"{_deger(o.pervane, 'kutle_g')} | {_deger(o.batarya, 'hucre')}, {_deger(o.batarya, 'kapasite_mah')} |")
    s += ["", "## Bugünkü seçimle karşılaştırma", "",
          "| gövde | seçilen itki çifti | batarya | hücre | pervane | KV |", "|---|---|---|---|---|---|"]
    sayac: dict[str, int] = {}
    for sid, o in oneriler.items():
        sase = katalog._sase.get(sid)
        secim = en_iyi_build(katalog, sase) if sase else None
        if secim is None:
            s.append(f"| {sid} | seçim yok (fizik kapısından geçen bileşim yok) | – | – | – | – |")
            continue
        b = secim[1]
        it, bat = katalog.itki_cifti(b.itki_cifti_id), katalog.batarya(b.batarya_id)
        kv = katalog._motor[it.motor_id].kv if it.motor_id in katalog._motor else None
        u = (hucre_uyumu(o.batarya, bat.hucre), pervane_uyumu(o.pervane, it.pervane_inc), kv_uyumu(o.motor, kv))
        for x in u:
            sayac[x] = sayac.get(x, 0) + 1
        s.append(f"| {sid} | {it.id} | {bat.id} | {_hucre_metni(bat.hucre)}: {u[0]} | {it.pervane_inc:g}\": {u[1]} | "
                 f"{kv if kv else '?'}: {u[2]} |")
    s += ["", "Toplam: " + ", ".join(f"{k} {v}" for k, v in sorted(sayac.items())), ""]
    return "\n".join(s)
