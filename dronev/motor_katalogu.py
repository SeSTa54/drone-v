"""K43: itki çiftlerinden motor kataloğu (veri/motorlar) üretimi ve tutarlılık denetimi.

Motorun kütlesi ve vida aralığı her itki çiftinde tekrar ediyordu; aynı motorun iki çiftte farklı değerle görünmesi
sessizce kabul ediliyordu. Motor kaydı bu değerlerin tek kaynağıdır; çift ile motor çelişirse katalog yüklenmez.
"""

import json
import re
from pathlib import Path

from .hatalar import KatalogHatasi
from .sema import SEMA_SURUMU
from .sema.ortak import Koken
from .sema.parcalar import ItkiCifti, Motor

_KV = re.compile(r"(?:^|_)kv(\d+)$|_(\d+)kv$")
_KAYNAK_ALANI = ("kv", "kutle_kg", "vida_araligi_mm")


def kv_coz(motor_id: str) -> int | None:
    m = _KV.search(motor_id)
    return int(m.group(1) or m.group(2)) if m else None


def _koken_birlestir(a: str | None, b: str | None) -> str | None:
    """İki çiftten gelen köken: daha kesin olan kalır (olculmus > beyan > hesap > tahmin)."""
    sira = [k.value for k in Koken]
    adaylar = [k for k in (a, b) if k is not None]
    return min(adaylar, key=sira.index) if adaylar else None


def motorlari_turet(itkiler: list[ItkiCifti]) -> dict[str, dict]:
    """Her motor_id için motor sözlüğü. Aynı motor için çelişen kütle veya vida aralığı hata verir."""
    motorlar: dict[str, dict] = {}
    for i in sorted(itkiler, key=lambda x: x.id):
        kv = kv_coz(i.motor_id)
        yeni = {
            "sema_surumu": SEMA_SURUMU, "id": i.motor_id, "uretici": i.motor_id.split("_")[0], "kv": kv,
            "kutle_kg": i.motor_kutle_kg, "vida_araligi_mm": [float(i.motor_vida_araligi_mm)],
            "kaynak": f"itki çifti {i.id}: {i.kaynak.split(' | ')[0]}",
            "koken": {"kutle_kg": i.koken_of("motor_kutle_kg").value,
                      "vida_araligi_mm": i.koken_of("motor_vida_araligi_mm").value}
                     | ({"kv": Koken.BEYAN.value} if kv is not None else {}),
        }
        eski = motorlar.get(i.motor_id)
        if eski is None:
            motorlar[i.motor_id] = yeni
            continue
        if abs(eski["kutle_kg"] - yeni["kutle_kg"]) > 1e-9 or eski["vida_araligi_mm"] != yeni["vida_araligi_mm"]:
            raise KatalogHatasi(
                f"motor '{i.motor_id}' itki çiftlerinde çelişiyor: kütle {eski['kutle_kg']} / {yeni['kutle_kg']} kg, "
                f"vida {eski['vida_araligi_mm']} / {yeni['vida_araligi_mm']} mm ({i.id})")
        for a in _KAYNAK_ALANI:
            k = _koken_birlestir(eski["koken"].get(a), yeni["koken"].get(a))
            if k is not None:
                eski["koken"][a] = k
    for d in motorlar.values():
        d["koken"] = dict(sorted(d["koken"].items()))
        Motor.model_validate(d)
    return motorlar


def motor_katalogu_yaz(veri: Path) -> list[Path]:
    """veri/itki kayıtlarından veri/motorlar/*.json üretir (tekrar üretim bayt bayt aynı)."""
    from .sema import Katalog

    veri = Path(veri)
    k = Katalog.yukle(veri, motor_denetimi=False)
    hedef = veri / "motorlar"
    hedef.mkdir(exist_ok=True)
    yazilan = []
    for id_, d in sorted(motorlari_turet(list(k._itki.values())).items()):
        y = hedef / f"{id_}.json"
        y.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        yazilan.append(y)
    return yazilan
