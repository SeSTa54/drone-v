"""veri/ klasöründen parça kataloğu yükleme ve build çözümleme."""

import json
from pathlib import Path

from pydantic import ValidationError

from ..hatalar import KatalogHatasi, SemaHatasi
from .build import CozulmusBuild, DroneBuild
from .parcalar import BataryaProfili, Esc, ItkiCifti, Motor, Sase

MIN_PERVANE_ORANI = 0.6  # K44

_KLASORLER = {"saseler": Sase, "itki": ItkiCifti, "bataryalar": BataryaProfili, "motorlar": Motor, "escler": Esc}


class Katalog:
    def __init__(self, saseler, itkiler, bataryalar, motorlar=None, escler=None):
        self._sase = saseler
        self._itki = itkiler
        self._batarya = bataryalar
        self._motor = motorlar or {}
        self._esc = escler or {}
        self._oneri_esc: dict[str, str] = {}

    @classmethod
    def yukle(cls, kok: Path, motor_denetimi: bool = True) -> "Katalog":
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
        k = cls(tablolar["saseler"], tablolar["itki"], tablolar["bataryalar"], tablolar["motorlar"],
                tablolar["escler"])
        k._oneri_esc = _oneri_esc_yukle(kok / "oneri_bilesen")
        if motor_denetimi:
            k.motor_denetimi()
        return k

    def motor_denetimi(self) -> None:
        """K43: her itki çiftinin motoru katalogda olmalı ve kütle/vida aralığı motor kaydıyla aynı olmalı."""
        if not self._motor:
            return  # motor kataloğu olmayan eski veri kökleri (yalnız uyumluluk)
        hatalar = []
        for i in self._itki.values():
            m = self._motor.get(i.motor_id)
            if m is None:
                hatalar.append(f"itki çifti '{i.id}': motor '{i.motor_id}' veri/motorlar'da yok")
            elif abs(m.kutle_kg - i.motor_kutle_kg) > 1e-9 or not any(
                    abs(v - i.motor_vida_araligi_mm) < 0.5 for v in m.vida_araligi_mm):
                hatalar.append(f"itki çifti '{i.id}': motor kütlesi {i.motor_kutle_kg} kg / vida "
                               f"{i.motor_vida_araligi_mm} mm, motor kaydında {m.kutle_kg} kg / {m.vida_araligi_mm} mm")
        if hatalar:
            raise KatalogHatasi("motor kataloğu tutarsız (K43; `dronev motor-katalogu` ile yeniden üretin):\n  "
                                + "\n  ".join(hatalar))

    @staticmethod
    def _al(tablo, id_, tur):
        try:
            return tablo[id_]
        except KeyError:
            raise KatalogHatasi(f"{tur} '{id_}' katalogda yok. Mevcut: {sorted(tablo)}") from None

    def sase(self, id_: str) -> Sase:
        return self._al(self._sase, id_, "şase")

    def motor(self, id_: str) -> Motor:
        return self._al(self._motor, id_, "motor")

    def itki_cifti(self, id_: str) -> ItkiCifti:
        return self._al(self._itki, id_, "itki çifti")

    def batarya(self, id_: str) -> BataryaProfili:
        return self._al(self._batarya, id_, "batarya")

    def esc(self, id_: str) -> Esc:
        return self._al(self._esc, id_, "ESC")

    def onerilen_esc(self, sase_id: str) -> str | None:
        """K83: gövde üreticisinin önerdiği/kitle gelen ESC'nin katalog kaydı (oneri_bilesen esc.katalog_esc_id)."""
        return self._oneri_esc.get(sase_id)

    def uyumlu_escler(self, itki: ItkiCifti) -> list[Esc]:
        """K83: hücre aralığı ve akımı itki çiftine uyan ESC kayıtları (id sırasıyla)."""
        return [e for _, e in sorted(self._esc.items()) if e.uyumlu_mu(itki) is None]

    def uyumlu_itki_ciftleri(self, sase: Sase) -> list[ItkiCifti]:
        """Şasenin pervane ve motor vida aralığı kısıtına uyan itki çiftleri (doküman 2B).

        K44: otomatik seçimde pervane çapı alt sınırı MIN_PERVANE_ORANI × max_pervane_inc. Şase üreticileri bir pervane
        aralığı önerir; yalnız üst sınırla 10"lik X500'e 5"lik FPV pervanesi seçilebiliyordu (disk yükü 4 kat, verim
        düşük, gerçek bir yapılandırma değil). `--itki` ile açıkça verilen çift bu sınıra tabi değildir (`coz`)."""
        alt = MIN_PERVANE_ORANI * sase.max_pervane_inc
        return [i for i in self._itki.values()
                if alt <= i.pervane_inc <= sase.max_pervane_inc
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
        esc = None
        if build.esc_id is not None:
            esc = self.esc(build.esc_id)
            if (neden := esc.uyumlu_mu(itki)) is not None:
                raise KatalogHatasi(neden)
            itki = esc_ile(itki, esc)
        return CozulmusBuild(build=build, sase=sase, itki=itki, batarya=bat, esc=esc)


def _oneri_esc_yukle(dizin: Path) -> dict[str, str]:
    sonuc = {}
    for yol in sorted(dizin.glob("*.json")):
        d = json.loads(yol.read_text(encoding="utf-8"))
        if (e := d.get("esc")) and e.get("katalog_esc_id"):
            sonuc[d["sase_id"]] = e["katalog_esc_id"]
    return sonuc


def esc_ile(itki: ItkiCifti, esc: Esc) -> ItkiCifti:
    """K83: etkin itki çifti: ESC kütlesi ve kökeni ESC ürün kaydından. Fizik, Monte Carlo ve strict kapısı
    `itki.esc_kutle_kg` okumaya devam eder; çift kaydı diskte değişmez."""
    koken = dict(itki.koken)
    koken["esc_kutle_kg"] = esc.koken_of("kutle_kg")
    dayanak = {k: v for k, v in itki.dayanak.items() if k != "esc_kutle_kg"}
    return itki.model_copy(update={"esc_kutle_kg": esc.kutle_kg, "koken": koken, "dayanak": dayanak})
