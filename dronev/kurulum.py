"""Üretilen PX4 paketini mevcut bir PX4-Autopilot ağacına ekler (yalnız ekleme, çekirdeğe dokunmaz).

Kurallar (uav-sim çekirdek koruma ilkesi):
- Var olan hiçbir dosya değiştirilmez; aynı adlı hedef varsa `uzerine_yaz=True` olmadan durulur.
- PX4 kaynak dosyaları (CMakeLists, varsayılan dünyalar, x500 modelleri) hiç açılmaz.
- Airframe yalnızca derleme klasörüne kopyalanır: PX4 yeniden derlenmeden çalışır, `make clean` sonrası tekrar kurulur.
"""

import json
import shutil
from dataclasses import dataclass
from pathlib import Path

from .hatalar import DronevHatasi

MODEL_DIZINI = Path("Tools/simulation/gz/models")
AIRFRAME_DIZINI = Path("build/px4_sitl_default/etc/init.d-posix/airframes")


class KurulumHatasi(DronevHatasi):
    cikis_kodu = 7


@dataclass
class KurulumSonucu:
    model_dizini: Path
    airframe_dosyasi: Path
    calistir: str
    airframe_id: int
    notlar: list[str]


def _kullanilan_idler(af_dizini: Path) -> dict[int, list[str]]:
    idler: dict[int, list[str]] = {}
    for p in af_dizini.iterdir():
        no = p.name.split("_", 1)[0]
        if p.is_file() and no.isdigit():
            idler.setdefault(int(no), []).append(p.name)
    return idler


def airframe_id_sec(af_dizini: Path, ad: str, istenen: int, otomatik: bool) -> tuple[int, list[str]]:
    """K56: kurulacak airframe id'si. Döner: (id, notlar).
    - Aynı model daha önce kurulmuşsa (`<id>_gz_<ad>`) ve id otomatikse o id korunur: yeniden kurulum id değiştirmez.
    - İstenen id boşsa kullanılır.
    - Otomatik id başka bir airframe'le çakışıyorsa 4900-4999'da istenenden sonraki ilk boş id seçilir (kararlı:
      aynı PX4 ağacında aynı sonuç). Elle verilmiş id çakışırsa durulur."""
    from .sdf.sablon import OTOMATIK_ID_ARALIGI as aralik

    idler = _kullanilan_idler(af_dizini)
    kendi = sorted(i for i, adlar in idler.items() if f"{i}_gz_{ad}" in adlar)
    if otomatik and kendi:
        if kendi[0] != istenen:
            return kendi[0], [f"{ad} daha önce {kendi[0]} ile kurulmuş, aynı id korundu (paketteki {istenen})"]
        return istenen, []
    baskalari = [n for n in idler.get(istenen, []) if n != f"{istenen}_gz_{ad}"]
    if not baskalari:
        return istenen, []
    if not otomatik:
        raise KurulumHatasi(f"airframe id {istenen} zaten kullanılıyor: {baskalari}. drone_build.json'da başka "
                            "airframe_id verin")
    sira = list(aralik)
    bas = sira.index(istenen) if istenen in aralik else 0
    for i in sira[bas + 1:] + sira[:bas]:
        if i not in idler:
            return i, [f"otomatik airframe id {istenen} dolu ({', '.join(baskalari)}), {i} kullanıldı"]
    raise KurulumHatasi(f"{aralik.start}-{aralik.stop - 1} aralığında boş airframe id kalmadı; drone_build.json'da "
                        "airframe_id verin")


def kur(paket: Path, px4_kok: Path, *, uzerine_yaz: bool = False, render_engine: str = "ogre") -> KurulumSonucu:
    paket, px4_kok = Path(paket), Path(px4_kok).expanduser()
    af = list((paket / "airframe").glob("*_gz_*"))
    if not (paket / "model.sdf").exists() or len(af) != 1:
        raise KurulumHatasi(f"{paket} bir PX4 paketi değil (model.sdf ve tek airframe dosyası gerekli)")
    if not (px4_kok / MODEL_DIZINI).is_dir():
        raise KurulumHatasi(f"{px4_kok / MODEL_DIZINI} yok: PX4-Autopilot kökünü verin")
    if not (px4_kok / AIRFRAME_DIZINI).is_dir():
        raise KurulumHatasi(f"{px4_kok / AIRFRAME_DIZINI} yok: önce PX4'ü derleyin (make px4_sitl_default)")

    from .sdf.paket import MANIFEST, paket_dogrula

    if (paket / MANIFEST).exists() and (sorun := paket_dogrula(paket)):  # K39: elle düzenlenmiş paket kurulmaz
        raise KurulumHatasi(f"{paket} manifestle uyuşmuyor, yeniden üretin (dronev uret/olustur): {sorun}")
    ad = paket.name
    airframe = af[0]
    paket_id = int(airframe.name.split("_", 1)[0])
    otomatik = False  # manifestsiz/eski paket: id elle verilmiş sayılır, çakışmada durulur
    if (paket / MANIFEST).exists():
        otomatik = bool(json.loads((paket / MANIFEST).read_text(encoding="utf-8")).get("airframe_id_otomatik"))
    af_id, notlar = airframe_id_sec(px4_kok / AIRFRAME_DIZINI, ad, paket_id, otomatik)
    hedef_model = px4_kok / MODEL_DIZINI / ad
    hedef_af = px4_kok / AIRFRAME_DIZINI / f"{af_id}_gz_{ad}"
    var = [str(p) for p in (hedef_model, hedef_af) if p.exists()]
    if var and not uzerine_yaz:
        raise KurulumHatasi(f"hedef zaten var: {var}. Yalnızca dronev'in kurduğu modeli güncellemek için --uzerine-yaz")
    if hedef_model.exists():
        if not (hedef_model / "model.config").read_text(encoding="utf-8").count("dronev"):
            raise KurulumHatasi(f"{hedef_model} dronev tarafından kurulmamış, dokunulmadı")
        shutil.rmtree(hedef_model)

    shutil.copytree(paket, hedef_model, ignore=shutil.ignore_patterns("airframe", "fizik_sonucu.json", MANIFEST))
    shutil.copy2(airframe, hedef_af)
    hedef_af.chmod(0o755)
    calistir = (f"cd {px4_kok} && PX4_GZ_SIM_RENDER_ENGINE={render_engine} "
                f"PX4_SYS_AUTOSTART={af_id} PX4_SIM_MODEL=gz_{ad} ./build/px4_sitl_default/bin/px4")
    return KurulumSonucu(hedef_model, hedef_af, calistir, af_id, notlar)
