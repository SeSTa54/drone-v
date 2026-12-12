"""veri/ klasöründen parça kataloğu yükleme ve build çözümleme."""

import json
from pathlib import Path

from pydantic import ValidationError

from ..hatalar import KatalogHatasi, SemaHatasi
from .build import CozulmusBuild, DroneBuild
from .parcalar import BataryaProfili, ItkiCifti, Sase

_KLASORLER = {"saseler": Sase, "itki": ItkiCifti, "bataryalar": BataryaProfili}


class Katalog:
    def __init__(self, saseler, itkiler, bataryalar):
        self._sase = saseler
        self._itki = itkiler
        self._batarya = bataryalar

    @classmethod
    def yukle(cls, kok: Path) -> "Katalog":
        kok = Path(kok)
        tablolar = {}
        for klasor, model in _KLASORLER.items():
            tablo = {}
            for yol in sorted((kok / klasor).glob("*.json")):
                try:
                    kayit = model.model_validate(json.loads(yol.read_text(encoding="utf-8")))
                except (ValidationError, json.JSONDecodeError) as e:
                    raise SemaHatasi(f"{yol}: geçersiz kayıt: {e}") from e
                if kayit.id in tablo:
                    raise KatalogHatasi(f"{klasor}: '{kayit.id}' id'si iki kez tanımlı ({yol.name})")
                tablo[kayit.id] = kayit
            tablolar[klasor] = tablo
        return cls(tablolar["saseler"], tablolar["itki"], tablolar["bataryalar"])

    @staticmethod
    def _al(tablo, id_, tur):
        try:
            return tablo[id_]
        except KeyError:
            raise KatalogHatasi(f"{tur} '{id_}' katalogda yok. Mevcut: {sorted(tablo)}") from None

    def sase(self, id_: str) -> Sase:
        return self._al(self._sase, id_, "şase")

    def itki_cifti(self, id_: str) -> ItkiCifti:
        return self._al(self._itki, id_, "itki çifti")

    def batarya(self, id_: str) -> BataryaProfili:
        return self._al(self._batarya, id_, "batarya")

    def uyumlu_itki_ciftleri(self, sase: Sase) -> list[ItkiCifti]:
        """Şasenin pervane ve motor vida aralığı kısıtına uyan itki çiftleri (doküman 2B)."""
        return [i for i in self._itki.values()
                if i.pervane_inc <= sase.max_pervane_inc
                and any(abs(i.motor_vida_araligi_mm - v) < 0.5 for v in sase.motor_vida_araligi_mm)]

    def coz(self, build: DroneBuild) -> CozulmusBuild:
        sase = self.sase(build.sase_id)
        itki = self.itki_cifti(build.itki_cifti_id)
        bat = self.batarya(build.batarya_id)
        if itki.hucre != bat.hucre:
            raise KatalogHatasi(
                f"itki çifti '{itki.id}' {itki.hucre.value} için ölçülmüş, batarya '{bat.id}' {bat.hucre.value} (K5)")
        if itki.pervane_inc > sase.max_pervane_inc:
            raise KatalogHatasi(
                f"pervane {itki.pervane_inc} inç > şase sınırı {sase.max_pervane_inc} inç")
        if not any(abs(itki.motor_vida_araligi_mm - v) < 0.5 for v in sase.motor_vida_araligi_mm):
            raise KatalogHatasi(
                f"motor vida aralığı {itki.motor_vida_araligi_mm} mm şasede yok ({sase.motor_vida_araligi_mm} mm)")
        return CozulmusBuild(build=build, sase=sase, itki=itki, batarya=bat)
