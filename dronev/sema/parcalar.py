"""Parça kayıtları (sözleşme: docs/plan/faz-1.md §3.2)."""

from typing import ClassVar, Literal

from pydantic import BaseModel, Field, field_validator, model_validator

from .ortak import (
    MODEL_AYAR,
    SEMA_SURUMU,
    FrameDuzeni,
    Hucre,
    Kategori,
    Koken,
    Matris3,
    SemaSurumu,
    Vec3,
    Yon,
)

ID_DESENI = r"^[a-z0-9_]+$"
Pozitif = Field(gt=0)


def _tahmini_kaynak(d: dict) -> bool:
    return str(d.get("kaynak", "")).lower().startswith("tahmini")


class KokenliKayit(BaseModel):
    """K42: alan bazlı köken. `KOKEN_ZORUNLU` içindeki her dolu alan `koken`de yer almak zorunda.

    Anahtar üst alan adı ya da nokta ile alt alan olabilir ("hardpointler.z"); en özel eşleşme geçerlidir.
    """
    model_config = MODEL_AYAR
    KOKEN_ZORUNLU: ClassVar[tuple[str, ...]] = ()
    # alt sınıflar `koken: dict[str, Koken] = {}` alanını en sona tanımlar (JSON'da alan sırası)

    @classmethod
    def goc_1_0(cls, d: dict) -> dict:  # alt sınıflar uygular
        raise NotImplementedError

    @model_validator(mode="before")
    @classmethod
    def _surum_gocu(cls, d):
        if isinstance(d, dict) and d.get("sema_surumu") == "1.0":
            return cls.goc_1_0(d)
        return d

    @model_validator(mode="after")
    def _koken_tam(self):
        if self.sema_surumu != SEMA_SURUMU:  # göç sonrası her kayıt güncel sürümde olmalı
            raise ValueError(f"sema_surumu {self.sema_surumu!r} göç edilemedi")
        alanlar = type(self).model_fields
        yabanci = sorted(k for k in self.koken if k.split(".")[0] not in alanlar)
        if yabanci:
            raise ValueError(f"koken bilinmeyen alan(lar) içeriyor: {yabanci}")
        eksik = [a for a in self.KOKEN_ZORUNLU if getattr(self, a) is not None and a not in self.koken]
        if eksik:
            raise ValueError(f"koken eksik (K42): {eksik}. Her dolu fiziksel alanın kökeni "
                             f"{[k.value for k in Koken]} değerlerinden biri olmalı")
        dayanak = getattr(self, "dayanak", None)
        if dayanak:  # K78
            from .dayanak import belirtec_dogrula, etkin_koken
            belirtec_dogrula(alanlar, dayanak)
            etiketsiz = sorted(a for a in dayanak if self.koken_of(a) is None)
            if etiketsiz:
                raise ValueError(f"dayanak kökeni olmayan alan(lar) için yazılmış: {etiketsiz}")
            for a in dayanak:
                etkin_koken(self, a)  # döngü denetimi
        return self

    def koken_of(self, alan: str) -> Koken | None:
        """Alanın kökeni; alt alan için en özel eşleşme ("hardpointler.z" yoksa "hardpointler")."""
        parcalar = alan.split(".")
        for i in range(len(parcalar), 0, -1):
            k = ".".join(parcalar[:i])
            if k in self.koken:
                return self.koken[k]
        return None

    @property
    def tahmini_alanlar(self) -> list[str]:
        return sorted(k for k, v in self.koken.items() if v is Koken.TAHMIN)

    def etkin_koken_of(self, alan: str) -> Koken | None:
        """K78: `hesap` alan için girdilerinin en zayıf kökeni (dayanak yoksa etiketin kendisi)."""
        from .dayanak import etkin_koken
        return etkin_koken(self, alan)[0]

    @property
    def tahmin_girdili_alanlar(self) -> dict[str, list[str]]:
        """K78: etiketi `hesap` ama girdilerinden biri tahmin olan alanlar → tahmin kaynakları."""
        from .dayanak import tahmin_girdili_alanlar
        return tahmin_girdili_alanlar(self)

    @classmethod
    def _koken_uret(cls, d: dict, tahmin: set[str], hesap: frozenset[str] = frozenset(),
                    varsayilan: Koken = Koken.BEYAN) -> dict:
        """1.0 sözlüğünden 1.1 sözlüğü: anahtar sırası korunur, koken sona eklenir."""
        yeni = {k: v for k, v in d.items() if k not in ("tahmini_alanlar", "tahmini", "koken")}
        yeni["sema_surumu"] = SEMA_SURUMU
        koken = {}
        for a in cls.KOKEN_ZORUNLU:
            if d.get(a) is None:
                continue
            koken[a] = (Koken.TAHMIN if a in tahmin else Koken.HESAP if a in hesap else varsayilan).value
        for a in sorted(tahmin):  # alt alan etiketleri ("hardpointler.z") ve zorunlu olmayan alanlar
            if a in cls.KOKEN_ZORUNLU and d.get(a) is None:
                continue  # değeri olmayan alanın kökeni olmaz (bilinmiyor = None)
            koken.setdefault(a, Koken.TAHMIN.value)
        yeni["koken"] = dict(sorted(koken.items()))
        return yeni


class Hardpoint(BaseModel):
    model_config = MODEL_AYAR
    motor_no: int = Field(ge=1, le=8)
    xyz_m: Vec3
    yon: Yon


class MontajNoktasi(BaseModel):
    model_config = MODEL_AYAR
    xyz_m: Vec3
    boyut_m: Vec3 | None = None


EksenAdi = Literal["+x", "-x", "+y", "-y", "+z", "-z"]


class MeshParcasi(BaseModel):
    """K49: parçalı yayımlanan şase modelinin bir parçası. Montaj pozu kaynağın kendi montaj dosyasından alınır
    (ör. SDF <pose>); dönüşüm sırası: olcek → roll-pitch-yaw (sabit eksen, SDF ile aynı) → xyz_m öteleme."""
    model_config = MODEL_AYAR
    yol_veya_url: str = Field(min_length=1)
    sha256: str = Field(pattern=r"^[0-9a-f]{64}$")  # parça indirilip birleştirildiği için zorunlu
    xyz_m: Vec3 = (0.0, 0.0, 0.0)
    rpy_rad: Vec3 = (0.0, 0.0, 0.0)
    olcek: float = Field(default=1.0, gt=0)  # dosya birimi → montaj birimi (ör. COLLADA <unit meter="0.001">)
    renk: tuple[float, float, float] | None = None  # K52: montaj dosyasındaki görsel renk (RGB 0–1); None: dosyanınki
    # K54: hacim ataleti için malzeme (mesh.hat.MALZEMELER); None: parça adından
    malzeme: Literal["karbon", "aluminyum", "celik", "plastik", "plastik_cam_elyaf", "pcb", "kaucuk", "kopuk",
                     "haric"] | None = None
    # K63: kaynak modelde dolu çizilmiş boruların gerçek et kalınlığı (m). Yalnız uzun (boy ≥ 3 çap) kapalı gövdelere
    # uygulanır; değer veri olduğu için kaynağı zorunlu (ürün sayfası URL'si veya "elle ölçüm"); uydurulmaz.
    boru_et_m: float | None = Field(default=None, gt=0, lt=0.01)
    boru_et_kaynagi: str | None = None

    @model_validator(mode="after")
    def _boru_et_kaynakli(self):
        if self.boru_et_m is not None and not self.boru_et_kaynagi:
            raise ValueError("boru_et_m verildiyse boru_et_kaynagi (URL veya 'elle ölçüm') zorunlu")
        return self


class MeshKaynagi(BaseModel):
    """Şasenin görsel 3D modeli (K26). Dosya depoya girmez; yerel yol veya https URL, talep anında önbelleğe.
    `parcalar` doluysa (K49) `yol_veya_url` montaj tanımının kaynağıdır, indirilmez; görsel parçaların birleşimidir."""
    model_config = MODEL_AYAR
    yol_veya_url: str = Field(min_length=1)
    sha256: str | None = None
    birim: Literal["m", "cm", "mm", "inc", "otomatik"] = "otomatik"
    yukari_eksen: EksenAdi = "+z"
    ileri_eksen: EksenAdi | Literal["otomatik"] = "otomatik"  # otomatik: hardpoint'lere en iyi uyan 90° adımı
    olcek_carpani: float = Field(default=1.0, gt=0)  # SDF <scale> karşılığı (ör. PX4 standard_vtol 0.001)
    ofset_m: Vec3 = (0.0, 0.0, 0.0)
    # K51: sadeleştirme yalnız bu sınırın üstünde; PX4 x500 kendi 178k üçgenli mesh'iyle VirGL'de sorunsuz
    max_ucgen: int = Field(default=250000, ge=100)
    lisans: str = Field(min_length=1)
    kaynak: str = Field(min_length=1)
    parcalar: list[MeshParcasi] = []
    # K62: çarpışma geometrisi. "kutu": sınır kutusu (varsayılan); "konveks": CoACD ile en çok max_konveks konveks
    # parçaya ayrıştırılmış mesh (her parça ayrı <collision>, STL)
    carpisma: Literal["kutu", "konveks"] = "kutu"
    max_konveks: int = Field(default=16, ge=1, le=64)
    # K65: mesh motorları da içeriyorsa (CAD montajı) temsili motor çanı çizilmez; hardpoint z motor tepesidir,
    # pervane görseli doğrudan onun üstünde
    motor_dahil: bool = False


class Sase(KokenliKayit):
    KOKEN_ZORUNLU: ClassVar[tuple[str, ...]] = (
        "bos_kutle_kg", "kol_kutle_orani", "govde_kutu_m", "govde_yaricap_m", "atalet_3x3", "carpisma_kutusu_m",
        "carpisma_merkezi_m", "atalet_cog_m",
        "max_pervane_inc", "motor_vida_araligi_mm", "mtow_kg", "hardpointler", "otopilot_montaj", "batarya_montaj",
        "payload_mount")
    # 1.0'da tahmini_alanlar dışındaki alanlar kaynaktan alınmış sayılırdı; bunlar ise beyan edilen ölçülerden türetilir
    _HESAP_1_0: ClassVar[frozenset[str]] = frozenset({"hardpointler", "govde_yaricap_m", "carpisma_kutusu_m", "carpisma_merkezi_m",
                                                    "atalet_3x3", "atalet_cog_m"})
    sema_surumu: SemaSurumu
    id: str = Field(pattern=ID_DESENI)
    ad: str
    kategori: Kategori
    frame_duzeni: FrameDuzeni
    bos_kutle_kg: float = Pozitif
    kol_kutle_orani: float = Field(ge=0, le=1)
    govde_kutu_m: Vec3
    govde_yaricap_m: float = Pozitif
    atalet_3x3: Matris3 | None = None
    # K53: atalet_3x3'ün ait olduğu boş şase ağırlık merkezi (base_link çerçevesi); None = orijin
    atalet_cog_m: Vec3 | None = None
    carpisma_kutusu_m: Vec3
    # K49: kutu merkezi base_link çerçevesinde; None = orijinde. İniş takımı gibi simetrik olmayan gövdede gerekli
    carpisma_merkezi_m: Vec3 | None = None
    mesh_yolu: str | None = None
    mesh: MeshKaynagi | None = None  # None: şase ölçülerinden parametrik görsel mesh üretilir
    max_pervane_inc: float = Field(gt=0, le=30)
    motor_vida_araligi_mm: list[float]
    mtow_kg: float = Pozitif
    hardpointler: list[Hardpoint]
    otopilot_montaj: MontajNoktasi
    batarya_montaj: MontajNoktasi
    payload_mount: MontajNoktasi | None = None
    # K79: ESC kütlesi beyan boş kütlenin içinde mi (ör. DJI S1000/S900 "ESC dahil" toplam kütle). True ise itki
    # çiftinin esc_kutle_kg'si fiziğe ikinci kez eklenmez (çift sayım).
    esc_bos_kutlede: bool = False
    # K79: ESC'nin konumu. Varsayılan hardpoint (bugünkü model: motorla aynı nokta). Ölçüm/fotoğrafla kol_ortasi
    # (hardpoint'in yarısı) veya govde (orijin) yazılabilir; atalet farkı F450'de %13 (denetim §3.2 F4).
    esc_konumu: Literal["hardpoint", "kol_ortasi", "govde"] = "hardpoint"
    # K80: beyan boş kütle motor+pervane+ESC dahil ARF/kit kütlesi mi (ör. Hexsoon EDU450 "870 g without battery").
    # True ise fizik, şase kütlesinden seçilen itki çiftinin n·(motor+pervane+ESC) kütlesini düşer ve bileşenleri
    # hardpoint'e koyar: toplam kütle beyan kalır, dağılım için kit bileşenlerinin yerine çiftin kütlesi kullanılır.
    itki_bos_kutlede: bool = False
    kaynak: str = Field(min_length=1)
    # K78: hesap alanlarının girdileri (alan:<ad>, sabit:<AD>, varsayim:<ad>); dronev/sema/dayanak.py
    dayanak: dict[str, list[str]] = {}
    koken: dict[str, Koken] = {}

    @classmethod
    def goc_1_0(cls, d: dict) -> dict:
        # payload_mount 1.0'da hiçbir kaynaktan alınmadı (yerleşim varsayımı); listede olmasa da tahmin sayılır
        tahmin = set(d.get("tahmini_alanlar", [])) | ({"payload_mount"} if d.get("payload_mount") else set())
        if _tahmini_kaynak(d):
            tahmin |= set(cls.KOKEN_ZORUNLU)
        return cls._koken_uret(d, tahmin, cls._HESAP_1_0)

    @field_validator("hardpointler")
    @classmethod
    def _ardisik(cls, v):
        nolar = sorted(h.motor_no for h in v)
        if nolar != list(range(1, len(v) + 1)):
            raise ValueError(f"motor_no değerleri 1..{len(v)} ardışık ve benzersiz olmalı, gelen: {nolar}")
        return v

    @model_validator(mode="after")
    def _motor_sayisi(self):
        from ..sabitler import duzen_motor_sayisi

        n = duzen_motor_sayisi(self.frame_duzeni.value)
        if len(self.hardpointler) != n:
            raise ValueError(f"{self.frame_duzeni.value} {n} hardpoint ister, gelen {len(self.hardpointler)}")
        if self.itki_bos_kutlede and self.esc_bos_kutlede:
            raise ValueError("itki_bos_kutlede ESC'yi de kapsar; esc_bos_kutlede ile birlikte verilmez (K80)")
        return self


class ItkiCifti(KokenliKayit):
    KOKEN_ZORUNLU: ClassVar[tuple[str, ...]] = (
        "pervane_inc", "pervane_adim_inc", "kf", "km", "omega_max_rad_s", "omega_min_olculmus_rad_s",
        "motor_kutle_kg", "pervane_kutle_kg", "esc_kutle_kg", "motor_vida_araligi_mm",
        "zaman_sabiti_yukari_s", "zaman_sabiti_asagi_s", "akim_max_a")
    sema_surumu: SemaSurumu
    id: str = Field(pattern=ID_DESENI)
    motor_id: str
    pervane_inc: float = Field(gt=0, le=30)
    pervane_adim_inc: float = Pozitif
    hucre: Hucre
    kf: float = Pozitif
    km: float = Pozitif
    omega_max_rad_s: float = Pozitif
    # K41: tablodaki en düşük ölçülmüş devir; None = tablo yok (tahmini kayıt). Hover bunun altındaysa dışdeğerleme
    omega_min_olculmus_rad_s: float | None = Field(default=None, gt=0)
    # K83: üretici itki tablosundaki en yüksek akım (A, tek motor); ESC uyumu bununla denetlenir. None = tablo yok
    akim_max_a: float | None = Field(default=None, gt=0)
    motor_kutle_kg: float = Pozitif
    pervane_kutle_kg: float = Pozitif
    esc_kutle_kg: float = Field(ge=0)
    motor_vida_araligi_mm: float = Pozitif
    zaman_sabiti_yukari_s: float = Pozitif
    zaman_sabiti_asagi_s: float = Pozitif
    kaynak: str = Field(min_length=1)
    # K78: hesap alanlarının girdileri (alan:<ad>, sabit:<AD>, varsayim:<ad>); dronev/sema/dayanak.py
    dayanak: dict[str, list[str]] = {}
    koken: dict[str, Koken] = {}

    @classmethod
    def goc_1_0(cls, d: dict) -> dict:
        # 1.0'daki `tahmini` kayıt düzeyindeydi, hangi alanın tahmin olduğunu söylemez: göç kesinlik uydurmaz,
        # tahmini kayıtta bütün fiziksel alanlar tahmin sayılır. katsayi ile üretilenler ham tablodan yeniden üretilir.
        tahmin = set(cls.KOKEN_ZORUNLU) if d.get("tahmini", True) else set()
        return cls._koken_uret(d, tahmin)

    @property
    def tahmini(self) -> bool:
        """Uçuş katsayılarından (kf, km, ω_max) biri tahmin mi (faz-2 §3.1). Zaman sabitleri her kayıtta tahmin
        olduğundan ayırt edici değildir; tam liste `tahmini_alanlar`."""
        return any(self.koken.get(a) is Koken.TAHMIN for a in ("kf", "km", "omega_max_rad_s"))


class Motor(KokenliKayit):
    """K43: motor kaydı. İtki çiftleri `motor_id` ile bağlanır; kütle ve vida aralığı tek yerde tutulur."""
    KOKEN_ZORUNLU: ClassVar[tuple[str, ...]] = ("kv", "kutle_kg", "vida_araligi_mm")
    sema_surumu: SemaSurumu
    id: str = Field(pattern=ID_DESENI)
    uretici: str = Field(pattern=ID_DESENI)
    kv: int | None = Field(default=None, gt=0)  # rpm/V; None: bilinmiyor
    kutle_kg: float = Pozitif                   # kablolu motor kütlesi
    vida_araligi_mm: list[float] = Field(min_length=1)
    kaynak: str = Field(min_length=1)
    koken: dict[str, Koken] = {}

    @classmethod
    def goc_1_0(cls, d: dict) -> dict:
        raise ValueError("motor kayıtları 1.1 ile başladı (K43), 1.0 motor kaydı yok")


class Esc(KokenliKayit):
    """K83: ESC ürün kaydı (motor kaydı gibi; itki çiftinden ayrı). Tek motor kanalı; kütle bir ESC'nin kütlesi.
    Build `esc_id` verirse itki çiftinin `esc_kutle_kg` tahmini yerine bu kayıt kullanılır."""
    KOKEN_ZORUNLU: ClassVar[tuple[str, ...]] = ("hucre_min", "hucre_max", "surekli_akim_a", "kutle_kg")
    sema_surumu: SemaSurumu
    id: str = Field(pattern=ID_DESENI)
    uretici: str = Field(pattern=ID_DESENI)
    model: str = Field(min_length=1)
    hucre_min: int = Field(ge=1, le=14)
    hucre_max: int = Field(ge=1, le=14)
    surekli_akim_a: float = Pozitif
    kutle_kg: float = Pozitif
    kablo_dahil: bool                     # beyan kütle güç/motor kablolarını içeriyor mu
    kaynak: str = Field(min_length=1)
    koken: dict[str, Koken] = {}

    @classmethod
    def goc_1_0(cls, d: dict) -> dict:
        raise ValueError("ESC kayıtları 1.1 ile başladı (K83), 1.0 ESC kaydı yok")

    @model_validator(mode="after")
    def _hucre_araligi(self):
        if self.hucre_min > self.hucre_max:
            raise ValueError(f"hucre_min {self.hucre_min} > hucre_max {self.hucre_max}")
        return self

    def uyumlu_mu(self, itki: "ItkiCifti") -> str | None:
        """Uyumsuzluk nedeni; uyumluysa None. Hücre aralığı ve sürekli akım ≥ tablodaki en yüksek akım.
        Akımı bilinmeyen çiftte uyum kanıtlanamaz: ret (tahmini ESC kütlesiyle kalır)."""
        n = int(itki.hucre.value.rstrip("S"))
        if not self.hucre_min <= n <= self.hucre_max:
            return f"ESC '{self.id}' {self.hucre_min}–{self.hucre_max}S, itki çifti {itki.hucre.value}"
        if itki.akim_max_a is None:
            return f"itki çifti '{itki.id}' en yüksek akımı bilinmiyor; ESC uyumu denetlenemez"
        if itki.akim_max_a > self.surekli_akim_a:
            return (f"itki çifti '{itki.id}' en yüksek akımı {itki.akim_max_a} A > ESC '{self.id}' sürekli akımı "
                    f"{self.surekli_akim_a} A")
        return None


class BataryaProfili(KokenliKayit):
    KOKEN_ZORUNLU: ClassVar[tuple[str, ...]] = ("kapasite_mah", "kutle_kg", "boyut_m")
    sema_surumu: SemaSurumu
    id: str = Field(pattern=ID_DESENI)
    hucre: Hucre
    kapasite_mah: int = Field(gt=0)
    kutle_kg: float = Pozitif
    boyut_m: Vec3
    kaynak: str = Field(min_length=1)
    koken: dict[str, Koken] = {}

    @classmethod
    def goc_1_0(cls, d: dict) -> dict:
        return cls._koken_uret(d, set(cls.KOKEN_ZORUNLU) if _tahmini_kaynak(d) else set())
