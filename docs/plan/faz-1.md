# Faz 1 – Çekirdek fizik + parametrik SDF (DJI F450 ile ilk uçuş)

> **Güncelleme (2026-12-12):** K13 ile motor modeli varsayılanı `lift_drag` oldu; aşağıdaki `MMM` varsayılanı geçersizdir.
> Uygulanan iş kalemleri ve durumları için `BENI_OKU.md` > Yapılanlar.
> **Güncelleme (2026-12-12, K22):** F1-02 (CI) → Faz 2'de F2-01. F1-20 K21 ile kapandı (yerine F2-23..F2-25).
> F1-03 ve F1-24..F1-28 bu fazda kalır.

Sahibi: `mimar` · Tarih: 2026-12-12 · Durum: Taslak (uygulamaya hazır)
İlgili: `CLAUDE.md`, `docs/ajanlar.md`, `docs/kararlar.md` (K1–K12)

## 1. Amaç ve çıkış ölçütü

Tek komutla (`dronev uret veri/ornekler/f450_3s.json`) üretilen DJI F450 modeli, Gazebo Harmonic +
ArduPilot SITL'de GUIDED modda arm olur, 5 m'ye kalkar ve 20 s hover yapar.

**Faz 1 bitti sayılır, eğer:**
1. `pytest -m "not gazebo and not sitl"` CI'da yeşil (Python 3.10 ve 3.12).
2. `pytest -m "gazebo or sitl"` sim kurulu makinede yeşil ve `ciktilar/test-raporu/f450_3s.md` "GEÇTİ" diyor:
   irtifa hatası < 0.5 m, roll/pitch salınımı < 5°, yaw kayması < 10°/10 s,
   ölçülen hover gazı (ω_hover/ω_max, bkz. K8) fizik tahmininin ±%15'i içinde.
3. `docs/kararlar.md` K2 (motor modeli) "Kabul" durumunda ve SITL ölçümleriyle destekli.
4. Üretilen SDF'de elle düzenleme yok (paket her çalıştırmada sıfırdan üretilir, test bunu doğrular).

**Faz 1 kapsamında değil (Faz 2'ye veya sonrasına yazıldı):**
tam uyum filtresi ve 15–20 şaselik veritabanı (Faz 2), datasheet'ten kf/km uydurma (`katsayi`, Faz 2),
gerçek mesh/.dae boru hattı (`mesh`, Faz 3; Faz 1'de basit kutu/silindir görseller), sabit kanat,
farklı voltajda ω_max ölçekleme (K5), Gazebo Jetty, PX4, rüzgar, batarya deşarjı, gimbal/kamera/LiDAR.

## 2. Önerilen paket yapısı

```
drone-v/
├── pyproject.toml              # paket: dronev ; giriş noktası: dronev = dronev.cli:main
├── dronev/
│   ├── __init__.py             # __version__
│   ├── sabitler.py             # G, AVIYONIK_*, HOVER_GAZ_MIN/MAX, ATALET_MIN, QUAD_X tablosu, paylar
│   ├── hatalar.py              # DronevHatasi ve alt sınıfları (çıkış kodlarıyla)
│   ├── yollar.py               # depo kökü, veri/, sablonlar/, ciktilar/ çözümlemesi (K10)
│   ├── sema/                   # [sema] sözleşme modelleri – tüm ajanların ortak dili
│   │   ├── ortak.py            # Vec3, Matris3, Yon, Hucre, Kategori, MotorModeli
│   │   ├── parcalar.py         # Hardpoint, MontajNoktasi, Sase, ItkiCifti, BataryaProfili
│   │   ├── build.py            # DroneBuild, CozulmusBuild
│   │   ├── sonuc.py            # BilesenKutle, KontrolSonucu, FizikSonucu
│   │   ├── katalog.py          # Katalog (veri/ yükleme, id çözümleme)
│   │   └── disa_aktar.py       # Pydantic → sema/*.schema.json
│   ├── fizik/                  # [fizik] saf Python + numpy, Gazebo bağımlılığı yok
│   │   ├── kutle.py            # bileşen listesi, toplam kütle, CoG
│   │   ├── atalet.py           # kutu/silindir/çubuk/nokta + paralel eksen + toplama
│   │   ├── hover.py            # itki_orani, hover_gazi, kapı
│   │   ├── kontroller.py       # atalet, tork/sıra, çakışma, MTOW
│   │   └── hesapla.py          # fizik_hesapla(): tek giriş noktası
│   ├── sdf/                    # [sdf-uretici]
│   │   ├── motor_modeli.py     # (a)/(b) stratejileri: FizikSonucu+veri → şablon bağlamı
│   │   ├── sablon.py           # Jinja2 ortamı (StrictUndefined), süzgeçler
│   │   ├── paket.py            # ciktilar/<model>/ yazımı, zip, doğrulama
│   │   └── dogrula.py          # gz sdf -k / xmllint sarmalayıcı
│   ├── sim/                    # [test-ucus] yalnızca sim testlerinin kullandığı yardımcılar
│   │   ├── gazebo.py           # headless gz sim başlat/durdur, poz/eklem hızı okuma
│   │   ├── sitl.py             # sim_vehicle.py başlat, pymavlink ile arm/kalkış/hover
│   │   └── rapor.py            # ölçütler + markdown rapor + grafik
│   └── cli.py                  # dronev uret | fizik | sema-disa-aktar
├── sablonlar/                  # Jinja2 (K10)
│   ├── model.sdf.j2
│   ├── _base_link.sdf.j2  _sensorler.sdf.j2  _rotor.sdf.j2
│   ├── _motor_mmm.sdf.j2       # (b) gz-sim-multicopter-motor-model-system
│   ├── _motor_liftdrag.sdf.j2  # (a) gz-sim-lift-drag-system
│   ├── _ardupilot.sdf.j2       # ArduPilotPlugin bloğu (VELOCITY | COMMAND)
│   ├── model.config.j2
│   ├── dunya.sdf.j2            # test dünyası (gerekli sistemler + spherical_coordinates)
│   └── ardupilot.parm.j2       # FRAME_CLASS/TYPE, MOT_THST_HOVER vb. başlangıç parametreleri
├── veri/
│   ├── saseler/dji_f450.json
│   ├── itki/e2212_920kv_1045_3s.json
│   ├── bataryalar/{lipo_3s_2200,lipo_3s_3300,lipo_3s_5000,lipo_4s_2200,lipo_4s_5000}.json
│   └── ornekler/{f450_3s.json,f450_4s.json}
├── sema/                       # üretilmiş JSON Schema (depoya girer, testle senkron tutulur)
│   └── {sase,itki_cifti,batarya_profili,drone_build,fizik_sonucu}.schema.json
├── deneyler/motor_modeli/      # K2 spike'ları (elle yazılmış, üretim kodu değildir, Faz 1 sonunda silinir)
├── araclar/                    # ortam_kur.md, ortam_kontrol.sh
├── tests/
│   ├── conftest.py             # işaretler: gazebo, sitl ; ortak F450 fixture'ları
│   ├── test_sema.py  test_katalog.py  test_veri.py
│   ├── test_fizik_kutle.py  test_fizik_atalet.py  test_fizik_hover.py
│   ├── test_fizik_kontroller.py  test_fizik_f450_referans.py
│   ├── test_sdf_sablon.py  test_sdf_paket.py  test_cli.py  test_statik_model.py
│   └── sim/test_gazebo_yukleme.py  sim/test_sitl_hover.py
└── ciktilar/                   # .gitignore'da; üretilen paketler ve raporlar
```

Bağımlılıklar: çekirdek `pydantic>=2.6`, `numpy`, `jinja2`; `dev` ekstrası `pytest`, `ruff`;
`sim` ekstrası `pymavlink`, `matplotlib` (yalnızca sim testleri ve rapor grafiği). Gazebo Python bağları
(`gz.transport13`, `gz.msgs10`) pip'ten değil, Harmonic apt paketlerinden gelir; yoksa sim testleri atlanır.

## 3. Sözleşmeler (sahibi: mimar)

Aşağıdaki imzalar bağlayıcıdır. Değişiklik `mimar` onayı + `docs/kararlar.md` kaydı gerektirir;
geriye uyumsuz değişiklik `SEMA_SURUMU`'nu artırır. Tüm modeller `model_config = ConfigDict(extra="forbid", frozen=True)`.
Koordinatlar `base_link` çerçevesinde, ENU (+X ileri, +Y sol, +Z yukarı), metre. `base_link` orijini şasenin
geometrik merkezidir (K6); CoG ayrı tutulur ve SDF'de `<inertial><pose>` olarak yazılır.

### 3.1 Ortak tipler (`dronev/sema/ortak.py`)
```python
SEMA_SURUMU = "1.0"
Vec3    = Annotated[tuple[float, float, float], ...]         # m veya m/s, alan adında belirtilir
Matris3 = Annotated[tuple[Vec3, Vec3, Vec3], ...]            # simetrik, kg·m²
class Yon(str, Enum):        CW = "CW"; CCW = "CCW"          # üstten bakışla
class Hucre(str, Enum):      S3 = "3S"; S4 = "4S"; S6 = "6S"
class Kategori(str, Enum):   MULTIROTOR = "multirotor"; SABIT_KANAT = "sabit_kanat"   # Faz 1: yalnız multirotor
class FrameDuzeni(str, Enum): QUAD_X = "quad_x"                                       # Faz 1: yalnız quad_x
class MotorModeli(str, Enum): MMM = "multicopter_motor_model"; LIFT_DRAG = "lift_drag" # K2
```

### 3.2 Parça kayıtları (`dronev/sema/parcalar.py`)
```python
class Hardpoint(BaseModel):
    motor_no: int                 # 1 tabanlı ArduPilot motor numarası (1..8)
    xyz_m: Vec3                   # motor ekseni / pervane düzlemi merkezi
    yon: Yon

class MontajNoktasi(BaseModel):
    xyz_m: Vec3                   # montaj merkezi
    boyut_m: Vec3 | None = None   # atalet için kutu yaklaşımı (yoksa nokta kütle)

class Sase(BaseModel):
    sema_surumu: str
    id: str                       # ^[a-z0-9_]+$
    ad: str
    kategori: Kategori
    frame_duzeni: FrameDuzeni
    bos_kutle_kg: float           # > 0
    kol_kutle_orani: float        # 0..1 ; boş kütlenin kollara düşen payı (K3)
    govde_kutu_m: Vec3            # merkez plaka kutusu (x, y, z boyu)
    govde_yaricap_m: float        # pervane–gövde çakışma testi için
    atalet_3x3: Matris3 | None = None  # ölçülmüşse K3 yaklaşımını geçersiz kılar (şase CoG'sinde)
    carpisma_kutusu_m: Vec3
    mesh_yolu: str | None = None  # Faz 1'de None (basit görsel)
    max_pervane_inc: float
    motor_vida_araligi_mm: list[float]
    mtow_kg: float
    hardpointler: list[Hardpoint] # len == frame düzenindeki motor sayısı
    otopilot_montaj: MontajNoktasi    # 160 g sanal aviyonik buraya konur
    batarya_montaj: MontajNoktasi
    payload_mount: MontajNoktasi | None = None
    kaynak: str                   # URL veya "elle ölçüm"
    tahmini_alanlar: list[str] = []   # doğrulanmamış alan adları

class ItkiCifti(BaseModel):
    sema_surumu: str
    id: str
    motor_id: str                 # örn. "dji_2212_920kv"
    pervane_inc: float            # çap
    pervane_adim_inc: float
    hucre: Hucre                  # kf/omega_max'in ölçüldüğü gerilim (K5)
    kf: float                     # N/(rad/s)²   ; F = kf·ω²
    km: float                     # N·m/(rad/s)² ; τ = km·ω²
    omega_max_rad_s: float
    motor_kutle_kg: float
    pervane_kutle_kg: float
    esc_kutle_kg: float           # kola monteli ESC; motorla aynı noktada nokta kütle sayılır
    motor_vida_araligi_mm: float
    zaman_sabiti_yukari_s: float
    zaman_sabiti_asagi_s: float
    tahmini: bool
    kaynak: str

class BataryaProfili(BaseModel):
    sema_surumu: str
    id: str
    hucre: Hucre
    kapasite_mah: int
    kutle_kg: float
    boyut_m: Vec3
    kaynak: str
```
Doğrulayıcılar (Pydantic `field_validator`/`model_validator`): pozitif kütle ve katsayılar; hardpoint
`motor_no` benzersiz ve 1..n ardışık; `atalet_3x3` simetrik; `pervane_inc ≤ 30`; hatalı kayıt açık mesajla reddedilir,
sessiz düzeltme yok.

### 3.3 Build ve çözümleme (`dronev/sema/build.py`, `katalog.py`)
```python
class DroneBuild(BaseModel):                 # drone_build.json
    sema_surumu: str
    model_adi: str                           # ^[a-z0-9_]+$ ; ciktilar/<model_adi>/
    sase_id: str
    itki_cifti_id: str
    batarya_id: str
    otopilot: Literal["ardupilot"] = "ardupilot"
    motor_modeli: MotorModeli = MotorModeli.MMM   # K2

class CozulmusBuild(BaseModel):
    build: DroneBuild
    sase: Sase
    itki: ItkiCifti
    batarya: BataryaProfili

class Katalog:
    @classmethod
    def yukle(cls, kok: Path) -> "Katalog": ...          # veri/ altını tarar; id tekrarı → KatalogHatasi
    def sase(self, id: str) -> Sase: ...
    def itki_cifti(self, id: str) -> ItkiCifti: ...
    def batarya(self, id: str) -> BataryaProfili: ...
    def coz(self, build: DroneBuild) -> CozulmusBuild: ...
        # eksik id, hücre uyumsuzluğu (K5), pervane > max_pervane_inc,
        # motor vida aralığı şasede yok → KatalogHatasi (sayısal açıklamalı)

def build_oku(yol: Path) -> DroneBuild: ...              # JSON → DroneBuild, hata: SemaHatasi
```

### 3.4 Fizik çıktısı (`dronev/sema/sonuc.py`) – `ciktilar/<model>/fizik_sonucu.json`
```python
class BilesenKutle(BaseModel):
    ad: str                      # "sase_govde", "kol_1", "motor_1", "batarya", "aviyonik" ...
    kutle_kg: float
    konum_m: Vec3                # bileşen kütle merkezi
    atalet_kendi_3x3: Matris3    # kendi CoG'sinde
    model: Literal["kutu", "silindir", "cubuk", "nokta", "olculmus"]

class KontrolSonucu(BaseModel):
    ad: str                      # "atalet_pozitif", "atalet_ucgen", "tork_dengesi", "motor_sirasi",
                                 # "pervane_pervane", "pervane_govde", "mtow", "hover_kapisi"
    gecti: bool
    deger: float | None
    sinir: str                   # örn. "0.25 ≤ x ≤ 0.70"
    mesaj: str                   # sayılarla neden

class FizikSonucu(BaseModel):
    sema_surumu: str
    model_adi: str
    toplam_kutle_kg: float
    cog_m: Vec3
    atalet_3x3: Matris3          # CoG'de, base_link eksenlerinde
    bilesenler: list[BilesenKutle]
    motor_sayisi: int
    hover_itki_motor_basi_n: float
    max_itki_motor_basi_n: float # kf·ω_max²
    itki_orani: float            # hover / max
    hover_gazi: float            # √itki_orani (K4)
    omega_hover_rad_s: float
    itki_agirlik_orani: float    # n·F_max / (m·g)
    kontroller: list[KontrolSonucu]
    uyarilar: list[str]
    @property
    def gecti(self) -> bool: ... # tüm kontroller gecti
```

### 3.5 Fizik API (`dronev/fizik/`)
```python
# atalet.py  (hepsi kendi CoG'sinde 3x3 np.ndarray döndürür)
def kutu_ataleti(m: float, boyut_m: Vec3) -> np.ndarray
def silindir_ataleti(m: float, r_m: float, h_m: float, eksen: Literal["x","y","z"] = "z") -> np.ndarray
def cubuk_ataleti(m: float, bas_m: Vec3, son_m: Vec3) -> tuple[np.ndarray, Vec3]   # (atalet, kütle merkezi)
def paralel_eksen(I_cog: np.ndarray, m: float, d_m: np.ndarray) -> np.ndarray      # I + m(|d|²E − d dᵀ)
def ataletleri_topla(bilesenler: list[BilesenKutle], cog_m: np.ndarray) -> np.ndarray

# kutle.py
def bilesenleri_olustur(cb: CozulmusBuild) -> list[BilesenKutle]   # K3 ayrıştırması
def kutle_ve_cog(bilesenler: list[BilesenKutle]) -> tuple[float, np.ndarray]

# hover.py
def hover_hesapla(toplam_kutle_kg: float, itki: ItkiCifti, n: int) -> dict[str, float]
    # anahtarlar: hover_itki_motor_basi_n, max_itki_motor_basi_n, itki_orani, hover_gazi, omega_hover_rad_s, itki_agirlik_orani
def hover_kapisi(hover_gazi: float) -> KontrolSonucu

# kontroller.py  (her biri KontrolSonucu döndürür, istisna atmaz)
def atalet_kontrol(I: np.ndarray) -> list[KontrolSonucu]          # >1e-6, üçgen eşitsizliği (tolerans K3)
def tork_dengesi_kontrol(sase: Sase, itki: ItkiCifti) -> KontrolSonucu
def motor_sirasi_kontrol(sase: Sase) -> KontrolSonucu             # sabitler.QUAD_X ile karşılaştırma
def pervane_cakisma_kontrol(sase: Sase, itki: ItkiCifti) -> list[KontrolSonucu]
def mtow_kontrol(toplam_kutle_kg: float, sase: Sase) -> KontrolSonucu

# hesapla.py
def fizik_hesapla(cb: CozulmusBuild, *, kati: bool = True) -> FizikSonucu
    # kati=True iken herhangi bir kontrol kalırsa FizikKapisiHatasi(sonuc) fırlatır;
    # hata mesajı kalan kontrollerin `mesaj` alanlarını içerir.
```

### 3.6 SDF API (`dronev/sdf/`)
```python
class MotorStratejisi(Protocol):
    ad: MotorModeli
    def baglam(self, cb: CozulmusBuild, fs: FizikSonucu) -> dict: ...   # şablona giden tüm sayılar

class MmmStratejisi:       # (b) motorConstant = kf ; momentConstant = km / kf (K12) ; maxRotVelocity = ω_max
class LiftDragStratejisi:  # (a) pervane başına lift-drag, katsayılar kf'ye kalibre edilir (F1-21)

def strateji_sec(m: MotorModeli) -> MotorStratejisi
def sdf_uret(cb: CozulmusBuild, fs: FizikSonucu, sablon_dizini: Path) -> str          # model.sdf metni
def paket_yaz(cb: CozulmusBuild, fs: FizikSonucu, cikti_kok: Path, *, zip_: bool = False) -> Path
    # ciktilar/<model>/{model.sdf, model.config, dunya.sdf, ardupilot.parm, fizik_sonucu.json, meshes/}
    # hedef dizin varsa önce silinir (elle düzenleme kalıcı olamaz)
def sdf_dogrula(yol: Path) -> None   # gz sdf -k ; yoksa xmllint well-formed + yapısal test ; hata: SdfHatasi
```

### 3.7 CLI (`dronev/cli.py`)
```
dronev uret <drone_build.json> [--veri veri/] [--cikti ciktilar/] [--motor-modeli multicopter_motor_model|lift_drag] [--zip]
dronev fizik <drone_build.json> [--veri veri/]          # FizikSonucu JSON'unu stdout'a yazar, SDF üretmez
dronev sema-disa-aktar [--hedef sema/]
```
Çıkış kodları: 0 başarı, 2 şema hatası, 3 katalog/çözümleme hatası, 4 fizik kapısı, 5 SDF doğrulama, 1 diğer.
Hata mesajları Türkçe, tek satır özet + kalan kontrollerin sayısal ayrıntısı.

### 3.8 Örnek `drone_build.json`
```json
{ "sema_surumu": "1.0", "model_adi": "f450_3s", "sase_id": "dji_f450",
  "itki_cifti_id": "e2212_920kv_1045_3s", "batarya_id": "lipo_3s_2200",
  "otopilot": "ardupilot", "motor_modeli": "multicopter_motor_model" }
```

## 4. F450 örnek değerleri

"Kaynak" sütunu veri kaydının `kaynak` alanına; "tahmini" olanlar `tahmini_alanlar`/`tahmini: true` ile işaretlenir.
Faz 2'de `katsayi` ajanı gerçek datasheet tablolarıyla değiştirir.

| Değer | Sayı | Kaynak |
|---|---|---|
| Şase boş kütle | 0.282 kg | DJI Flame Wheel F450 spesifikasyonu (dji.com/flame-wheel-arf/spec) – teyit edilecek |
| Dingil mesafesi (çapraz) | 0.450 m → motor yarıçapı 0.225 m | DJI F450 spesifikasyonu |
| Önerilen kalkış ağırlığı | 0.8–1.6 kg → `mtow_kg` = 1.6 | DJI F450 spesifikasyonu |
| Önerilen pervane / batarya | 10×4.5 (veya 8×4.5) / 3S–4S LiPo | DJI F450 spesifikasyonu |
| `max_pervane_inc` | 10 | DJI F450 spesifikasyonu |
| Motor vida aralığı | [16, 19] mm | tahmini (22xx motor standardı) |
| Merkez plaka kutusu / gövde yarıçapı | 0.14×0.14×0.05 m / 0.07 m | tahmini |
| `kol_kutle_orani` | 0.6 | tahmini |
| Hardpoint'ler (ENU, z = 0.03 m) | M1 (+0.1591, −0.1591) CCW · M2 (−0.1591, +0.1591) CCW · M3 (+0.1591, +0.1591) CW · M4 (−0.1591, −0.1591) CW | 0.225/√2 = 0.1591 ; sıra/yön ArduPilot Quad-X; z tahmini |
| Motor 2212 920KV kütlesi | 0.056 kg | tahmini |
| Pervane 10×4.5 kütlesi | 0.012 kg | tahmini |
| ESC (30 A) kütlesi | 0.025 kg | tahmini |
| ω_max (3S, yük altında) | 800 rad/s (≈7640 rpm) | tahmini |
| kf | 1.3e-5 N/(rad/s)² → F_max ≈ 8.32 N (≈848 g) | tahmini (C_T≈0.10, ρ=1.225, D=0.254 m) |
| km | 2.08e-7 N·m/(rad/s)² (km/kf = 0.016 m) | tahmini (iris/PX4 momentConstant mertebesi) |
| Zaman sabitleri yukarı/aşağı | 0.0125 / 0.025 s | tahmini (gz-sim örnek değerleri mertebesi) |
| Batarya 3S 2200 / 3S 3300 / 3S 5000 | 0.185 / 0.270 / 0.400 kg | tahmini |
| Batarya 4S 2200 / 4S 5000 | 0.240 / 0.520 kg | tahmini |
| Sanal aviyonik | 0.160 kg, kutu 0.06×0.06×0.03 m | CLAUDE.md (kütle); boyut tahmini |

**Beklenen F450 3S 2200 sonuçları (fizik referans testi için kaba hedef, F1-17 elle kesinleştirir):**
- Toplam kütle = 0.282 + 4×(0.056+0.012+0.025) + 0.185 + 0.160 = **0.999 kg**
- Hover itkisi/motor = 0.999×9.80665/4 = 2.449 N ; itki_orani = 2.449/8.32 = **0.294** ; hover_gazi = √0.294 = **0.543** (kapıdan geçer)
- ω_hover ≈ 434 rad/s ; itki/ağırlık ≈ 3.4
- Atalet mertebesi: Ixx ≈ Iyy ≈ 0.011–0.013, Izz ≈ 0.021–0.024 kg·m² (düzlemsel dağılım → Ixx+Iyy ≈ Izz; K3 toleransı gerekli)
- Komşu motor mesafesi 0.318 m > pervane çapı 0.254 m (pay 0.064 m) ; motor yarıçapı − pervane yarıçapı = 0.098 m > gövde yarıçapı 0.07 m

`f450_4s.json` negatif örnektir: itki çifti 3S'te ölçüldüğü için `Katalog.coz` K5 gereği reddeder (çıkış kodu 3).

## 5. İş kalemleri

Ajan kısaltmaları: sema, fizik, sdf (sdf-uretici), test (test-ucus), mimar. Her kalem ≤ 1 gün.
"pytest X" = ilgili testin CI'da geçmesi. Sim kalemleri yalnızca sim kurulu makinede doğrulanır.

### A. Altyapı ve ortam
| No | İş | Ajan | Girdi | Çıktı | Bitti ölçütü | Bağımlılık |
|---|---|---|---|---|---|---|
| F1-01 | Depo iskeleti: `pyproject.toml` (ekstralar dev/sim), `dronev/{__init__,sabitler,hatalar,yollar,cli}.py`, `tests/conftest.py` (gazebo/sitl işaretleri), `.gitignore` (ciktilar/) | sema | Bölüm 2–3 | İskelet | `pip install -e .[dev]` sonrası `dronev --help` 0 döner; `pytest` duman testi geçer; `sabitler.py` değerleri testle sabitlenmiş (0.160, 0.25, 0.70, 1e-6) | – |
| F1-02 | CI: GitHub Actions, Python 3.10 ve 3.12, `ruff` + `pytest -m "not gazebo and not sitl"` | test | F1-01 | `.github/workflows/ci.yml` | Bir PR'da iş akışı yeşil; bilerek bozulan testle kırmızı olduğu bir kez gösterilmiş | F1-01 |
| F1-03 | Sim ortamı: Gazebo Harmonic + `ardupilot_gazebo` (derleme) + ArduPilot SITL kurulum notu ve kontrol betiği | test | CLAUDE.md hedef ortam | `araclar/ortam_kur.md`, `araclar/ortam_kontrol.sh` | Betik `gz sim --version` (8.x), `sim_vehicle.py`, `GZ_SIM_SYSTEM_PLUGIN_PATH` içinde `libArduPilotPlugin.so` bulur, 0 döner; ArduPilot'un kendi `iris_runway.sdf` örneği SITL ile arm + kalkış yapar (temel çizgi, Gazebo'da gözlenir) | – |

### B. Motor modeli kararı (K2) – kritik yol başı
| No | İş | Ajan | Girdi | Çıktı | Bitti ölçütü | Bağımlılık |
|---|---|---|---|---|---|---|
| F1-04 | Spike (b): elle yazılmış F450 benzeri SDF, `gz-sim-multicopter-motor-model-system` + `ArduPilotPlugin` COMMAND. Önce teyit: COMMAND tipinin yayınladığı mesaj türü (gz.msgs.Double?) ile motor modelinin beklediği (gz.msgs.Actuators?) uyuşuyor mu; `multiplier`/`rotorVelocitySlowdownSim` ilişkisi | sdf | Bölüm 4 değerleri, gz-sim ve ardupilot_gazebo kaynakları | `deneyler/motor_modeli/b/` (SDF, parm, log, kısa not) | Gazebo'da SITL ile arm + 2 m kalkış + 10 s hover gözlenir ve log kaydedilir; ya da engel (mesaj türü uyuşmazlığı vb.) kaynak satırı referansıyla belgelenir | F1-03 |
| F1-05 | Spike (a): aynı gövde, iris tarzı pervane başına `gz-sim-lift-drag-system` + `ArduPilotPlugin` VELOCITY | sdf | iris_with_ardupilot (LGPL-3, kopya değil referans) | `deneyler/motor_modeli/a/` | Aynı ölçüt: arm + 2 m kalkış + 10 s hover gözlenir, log kaydedilir | F1-03 |
| F1-06 | K2 kesinleştirme: iki spike'ın irtifa/salınım/hover ω ölçümlerini karşılaştır, varsayılanı onayla veya (a)'ya çevir; MOT_THST_EXPO/MOT_THST_HOVER başlangıç değerleri kararı | mimar | F1-04, F1-05 logları | `docs/kararlar.md` K2 durum "Kabul", ölçüm tablosu | K2 kaydı iki spike'ın ölçülen sayılarını içerir ve F1-20/F1-21'in hangi şablonu varsayılan yapacağını söyler | F1-04, F1-05 |

### C. Şema ve veri
| No | İş | Ajan | Girdi | Çıktı | Bitti ölçütü | Bağımlılık |
|---|---|---|---|---|---|---|
| F1-07 | `ortak.py` + `Hardpoint`, `MontajNoktasi`, `Sase` ve doğrulayıcıları | sema | Bölüm 3.1–3.2 | `dronev/sema/ortak.py`, `parcalar.py` | pytest `test_sema.py`: geçerli F450 sözlüğü kabul; negatif kütle, tekrarlı motor_no, asimetrik atalet, bilinmeyen alan (extra) → anlamlı mesajla `ValidationError` (≥8 test) | F1-01 |
| F1-08 | `ItkiCifti`, `BataryaProfili`, `DroneBuild`, `CozulmusBuild` | sema | Bölüm 3.2–3.3 | `parcalar.py`, `build.py` | pytest: kf/km/ω_max ≤ 0 reddi, geçersiz `model_adi`, `otopilot != ardupilot` reddi, `motor_modeli` varsayılanı MMM | F1-07 |
| F1-09 | `FizikSonucu` ve yardımcıları + JSON Schema dışa aktarımı (`dronev sema-disa-aktar`) | sema | Bölüm 3.4 | `sonuc.py`, `disa_aktar.py`, `sema/*.schema.json` | pytest: depodaki şemalar yeniden üretilenle bayt bayt aynı (senkron testi); FizikSonucu JSON gidiş-dönüşü kayıpsız | F1-08 |
| F1-10 | `Katalog` yükleyici ve `coz()`: id tekrarı, eksik id, hücre uyumu (K5), pervane ≤ max, vida aralığı | sema | F1-08 | `katalog.py`, `test_katalog.py` | pytest: her ret nedeni için ayrı test, mesaj sayısal değer içerir (örn. "pervane 12.0 inç > şase sınırı 10.0 inç") | F1-08 |
| F1-11 | F450 örnek verisi: şase, itki çifti, 5 batarya profili, `f450_3s.json`, `f450_4s.json` (negatif) | sema | Bölüm 4 tablosu | `veri/**` | pytest `test_veri.py`: tüm kayıtlar şemadan geçer, her kayıtta `kaynak` dolu, tahmini alanlar işaretli; `f450_3s` çözülür, `f450_4s` K5 ile reddedilir | F1-10 |

### D. Fizik
| No | İş | Ajan | Girdi | Çıktı | Bitti ölçütü | Bağımlılık |
|---|---|---|---|---|---|---|
| F1-12 | Atalet ilkelleri: kutu, silindir, çubuk, nokta; paralel eksen; toplama | fizik | Bölüm 3.5 | `fizik/atalet.py`, `test_fizik_atalet.py` | pytest: ders kitabı formülleriyle analitik karşılaştırma (rel. tol 1e-9); paralel eksen simetri/pozitif-tanımlılık; rastgele dönmede iz (trace) korunur | F1-01 |
| F1-13 | Bileşen ayrıştırma (K3) + toplam kütle + CoG; aviyonik 160 g ve batarya her zaman dahil | fizik | F1-08, F1-12 | `fizik/kutle.py`, `test_fizik_kutle.py` | pytest: 160 g aviyonik ve batarya listede yoksa test kırılır; simetrik quad'da CoG xy = 0 (1e-12); el hesabı kütle 0.999 kg (F450 3S 2200) | F1-08, F1-12 |
| F1-14 | Hover hesabı ve kapısı (K4) | fizik | F1-08 | `fizik/hover.py`, `test_fizik_hover.py` | pytest: F450 → itki_orani 0.294, hover_gazi 0.543 (tol %1); 0.249 ve 0.701 sınır dışı → kontrol kalır, mesaj iki değeri ve sınırı yazar | F1-08 |
| F1-15 | Kontroller: atalet (>1e-6, üçgen, tolerans), tork dengesi, Quad-X motor sırası/yönü, pervane–pervane, pervane–gövde, MTOW | fizik | F1-07, F1-08 | `fizik/kontroller.py`, `test_fizik_kontroller.py` | pytest: her kontrol için en az bir geçen ve bir kalan örnek; M1/M3 yön takası tork veya sıra kontrolünü kırar; 11 inç pervane F450'de çakışmadan kalır | F1-07, F1-08 |
| F1-16 | `fizik_hesapla` + F450 elle referans hesabı + `dronev fizik` komutu | fizik | F1-09, F1-11, F1-13–15 | `fizik/hesapla.py`, `test_fizik_f450_referans.py` (el hesabı yorum olarak testte) | pytest: F450 3S 2200 kütle, CoG, atalet köşegenleri, hover_gazi el hesabına %1 içinde; `dronev fizik veri/ornekler/f450_3s.json` geçerli FizikSonucu JSON'u basar, kapıyı geçmeyen sentetik build'de çıkış kodu 4 | F1-09, F1-11, F1-13, F1-14, F1-15 |

### E. SDF üretimi
| No | İş | Ajan | Girdi | Çıktı | Bitti ölçütü | Bağımlılık |
|---|---|---|---|---|---|---|
| F1-17 | Şablon altyapısı: Jinja2 ortamı (StrictUndefined), sayı biçim süzgeçleri, "şablonda sabit sayı yok" denetimi | sdf | F1-01 | `sdf/sablon.py`, `test_sdf_sablon.py` | pytest: tanımsız değişken → hata; `sablonlar/*.j2` içinde izin listesi (0, 1, SDF sürümü) dışında sayısal sabit bulunursa test kırılır | F1-01 |
| F1-18 | `base_link` (kütle/atalet/CoG pose = FizikSonucu), basit görsel/çarpışma kutusu, sensörler (IMU zorunlu; NavSat/AirPressure/Magnetometer K7), aviyonik bloğu | sdf | F1-09, F1-17 | `_base_link.sdf.j2`, `_sensorler.sdf.j2`, `model.sdf.j2` | pytest: üretilen XML'deki `<mass>`/`<inertia>`/`<inertial><pose>` FizikSonucu ile 1e-9 içinde eşit; sensör adları ArduPilotPlugin `imuName` ile eşleşir | F1-09, F1-17 |
| F1-19 | Rotor linkleri + `revolute` eklemler + (K2 varsayılanı) motor eklentisi + `ArduPilotPlugin` bloğu (Quad-X kanal sırası, ENU→NED etiketleri) | sdf | F1-06, F1-18 | `_rotor.sdf.j2`, `_motor_mmm.sdf.j2` (veya lift-drag), `_ardupilot.sdf.j2`, `sdf/motor_modeli.py` | pytest: 4 rotor, kanal i ↔ motor_no i+1, yönler hardpoint'le aynı, `momentConstant` = km/kf, `motorConstant` = kf, eklenti adları `gz-sim-*-system` biçiminde, `ignition` dizgesi yok | F1-06, F1-18 |
| F1-20 | Diğer motor modeli varyantı (K2 yedeği): lift-drag katsayılarının kf'ye kalibrasyonu (veya MMM, K2 sonucuna göre) | sdf | F1-19, F1-05 notları | ikinci strateji + şablon | pytest: `--motor-modeli` ile iki varyant da geçerli SDF üretir; kalibrasyon testi: varyantın verdiği statik itki modeli ω_max'ta kf·ω_max²'ye %5 içinde | F1-19 |
| F1-21 | `model.config`, `dunya.sdf` (physics, user-commands, scene-broadcaster, imu, navsat, air-pressure, magnetometer sistemleri + spherical_coordinates), `ardupilot.parm` (FRAME_CLASS=1, FRAME_TYPE=1, MOT_THST_HOVER = F1-06 kararı), paket yazıcı + zip | sdf | F1-19 | `sdf/paket.py`, `model.config.j2`, `dunya.sdf.j2`, `ardupilot.parm.j2` | pytest `test_sdf_paket.py`: dizin içeriği tam; ikinci çalıştırma elle eklenmiş dosyayı siler; zip açılınca aynı ağaç | F1-19 |
| F1-22 | `sdf_dogrula` + `dronev uret` uçtan uca (şema → katalog → fizik → SDF → paket → doğrulama), çıkış kodları | sdf | F1-16, F1-21 | `sdf/dogrula.py`, `cli.py`, `test_cli.py` | pytest: `dronev uret veri/ornekler/f450_3s.json` 0 döner ve paketi üretir; f450_4s → 3; kapı dışı sentetik → 4; `gz` kuruluysa `gz sdf -k` geçer (yoksa xmllint, atlama raporlanır) | F1-16, F1-21 |

### F. Doğrulama ve ilk uçuş
| No | İş | Ajan | Girdi | Çıktı | Bitti ölçütü | Bağımlılık |
|---|---|---|---|---|---|---|
| F1-23 | Statik model testleri: SDF ↔ FizikSonucu birebir, motor sayısı, CW/CCW ↔ hardpoint, kanal sırası | test | F1-22 çıktısı | `test_statik_model.py` | pytest (CI): F450 paketi için tüm statik denetimler geçer; bir hardpoint yönü bozulmuş sentetik veriyle en az bir test kalır | F1-22 |
| F1-24 | Gazebo yükleme testi: headless `gz sim -s -r dunya.sdf`, 10 s, NaN/patlama yok, model yerde durur | test | F1-03, F1-22 | `dronev/sim/gazebo.py`, `tests/sim/test_gazebo_yukleme.py` | pytest -m gazebo: 10 s boyunca poz sonlu, z sapması < 0.01 m, hız < 0.05 m/s; Gazebo yoksa SKIP ve nedeni çıktıda | F1-03, F1-22 |
| F1-25 | SITL koşum aracı: `sim_vehicle.py -v ArduCopter -f JSON --add-param-file=ardupilot.parm`, pymavlink ile GUIDED → arm → 5 m → 20 s hover; telemetri + Gazebo'dan rotor ω kaydı | test | F1-24 | `dronev/sim/sitl.py`, `tests/sim/test_sitl_hover.py` | pytest -m sitl: koşum tamamlanır, CSV telemetri (zaman, irtifa, roll, pitch, yaw, ω_1..4) üretilir; SITL yoksa SKIP | F1-24 |
| F1-26 | Ölçüt değerlendirme + rapor: irtifa hatası, roll/pitch salınımı, yaw kayması, ölçülen hover gazı (K8) vs. tahmin; markdown + grafik | test | F1-25 CSV | `dronev/sim/rapor.py`, `ciktilar/test-raporu/<model>.md` | pytest: kayıtlı örnek CSV'lerle (biri geçen, biri kalan) rapor doğru hükmü verir; SKIP'li koşum asla "GEÇTİ" yazmaz | F1-25 |
| F1-27 | F450 kabul uçuşu ve hata döngüsü: kalan ölçütleri ilgili ajana geri gönder, düzeltme veri/şablon üzerinden | test (+ilgili ajan) | F1-26 | `ciktilar/test-raporu/f450_3s.md` (GEÇTİ) | Bölüm 1 çıkış ölçütü 2 sağlanır; eşik gevşetilmeden | F1-26 |
| F1-28 | Faz kapanışı: `BENI_OKU.md` Yapılanlar, kararların durumu, `deneyler/` temizliği, Faz 2 taslağı başlatma | mimar | F1-27 | `docs/plan/faz-2.md` (taslak), güncel kararlar | Bölüm 1'deki 4 çıkış ölçütü işaretli; `deneyler/` üretim kodundan referans almıyor (grep testi) | F1-27 |

### Kritik yol ve paralellik
- Kritik yol: F1-03 → F1-04/05 → F1-06 → F1-19 → F1-21 → F1-22 → F1-24 → F1-25 → F1-26 → F1-27 → F1-28.
- Paralel kol 1 (sema): F1-01 → F1-07 → F1-08 → F1-09/F1-10 → F1-11.
- Paralel kol 2 (fizik): F1-12 (F1-01'den hemen sonra) → F1-13/14/15 → F1-16.
- F1-17, F1-18 spike'lar sürerken başlayabilir; F1-19 K2 kararını bekler.

## 6. Riskler
| Risk | Etki | Önlem |
|---|---|---|
| R1: `ArduPilotPlugin` COMMAND tipi ile `MulticopterMotorModel` komut mesaj türleri uyuşmayabilir (Double vs Actuators) | (b) doğrudan çalışmaz; süreç dışı köprü lockstep'i bozabilir | F1-04'ün ilk saati bu teyit; uyuşmazsa K2 yedeği (a) varsayılan olur, (b) Faz 2'ye ayrı iş olarak yazılır |
| R2: kf/km/ω_max değerleri tahmini | Hover gazı karşılaştırması yanıltıcı olabilir | Karşılaştırma model içi (Gazebo'daki ω, aynı kf ile) yapılır (K8); gerçek değerler Faz 2'de `katsayi` ile |
| R3: Düzlemsel kütle dağılımında Ixx+Iyy ≈ Izz | Üçgen eşitsizliği sayısal gürültüyle yanlış kalabilir | K3 göreli tolerans |
| R4: ArduPilot itki doğrusallaştırması (MOT_THST_EXPO) ile ω ∝ PWM eşlemesi | Kontrolcü salınımı, hover gazı uyuşmazlığı | F1-06'da parm başlangıç değerleri belirlenir, `ardupilot.parm.j2` ile üretilir |
| R5: Sim ortamı CI'da yok | Sim testleri yalnız yerelde | SKIP raporlanır, kabul F1-27'de sim kurulu makinede elle tetiklenen pytest ile |
