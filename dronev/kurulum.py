"""Üretilen PX4 paketini mevcut bir PX4-Autopilot ağacına ekler (yalnız ekleme, çekirdeğe dokunmaz).

Kurallar (uav-sim çekirdek koruma ilkesi):
- Var olan hiçbir dosya değiştirilmez; aynı adlı hedef varsa `uzerine_yaz=True` olmadan durulur.
- PX4 kaynak dosyaları (CMakeLists, varsayılan dünyalar, x500 modelleri) hiç açılmaz.
- Airframe yalnızca derleme klasörüne kopyalanır: PX4 yeniden derlenmeden çalışır, `make clean` sonrası tekrar kurulur.
"""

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
    af_id = airframe.name.split("_", 1)[0]
    hedef_model = px4_kok / MODEL_DIZINI / ad
    hedef_af = px4_kok / AIRFRAME_DIZINI / airframe.name

    cakisan = [p.name for p in (px4_kok / AIRFRAME_DIZINI).glob(f"{af_id}_*") if p.name != airframe.name]
    if cakisan:
        raise KurulumHatasi(f"airframe id {af_id} zaten kullanılıyor: {cakisan}. drone_build.json'da airframe_id verin")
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
    return KurulumSonucu(hedef_model, hedef_af, calistir)
