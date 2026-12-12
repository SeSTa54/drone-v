# Faz 2 – Katsayı dönüştürücü + parça veritabanı + uyumluluk filtresi

> **Güncelleme (2026-12-12, K23–K25):** Birincil hedef PX4 v1.18 oldu ve PX4 yolu (MulticopterMotorModel + airframe +
> `dronev kur`) yazıldı. Bu planda ArduPilot'a özgü kalemler (K21 LiftDrag `cda` kalibrasyonu, F2-23..F2-25 MMM köprüsü)
> ikincil öncelikli; sim kalemleri PX4 SITL ile yapılır. Hexa için ek olarak PX4 airframe'inde CA_ROTOR_COUNT=6 ve
> 6 motorlu SIM_GZ_EC_* gerekir. Diğer kalemler (katsayı modülü, şema 2.0, uyum filtresi, veritabanı) aynen geçerli.

Sahibi: `mimar` · Tarih: 2026-12-12 · Durum: Taslak (uygulamaya hazır)
İlgili: `CLAUDE.md`, `docs/ajanlar.md`, `docs/kararlar.md` (K1–K22; bu fazın kararları K14–K22), `docs/plan/faz-1.md`
Doküman karşılığı: Bölüm 7 madde 2; Aşama 1B (katsayı), 2A–2C (veritabanı, uyum), Problem 3.

## 0. Faz 1 ile ilişki (K22)

Faz 1'in saf Python kısmı bitti; Gazebo/SITL kalemleri (F1-03, F1-24..F1-28) Gazebo kurulu makine bekliyor.
Faz 2'nin Python işleri Faz 1 uçuş testlerini **beklemeden** başlar; Faz 2'nin sim kalemleri ve çıkışı ise Faz 1
kapanışına (F1-27 GEÇTİ) bağlıdır.

| Faz 1 kalemi | Nereye gitti |
|---|---|
| F1-02 CI | **F2-01** (Faz 2'nin ilk işi; veri büyümeden önce CI şart) |
| F1-03, F1-24..F1-28 (sim ortamı, uçuş testleri, kapanış) | Faz 1'de kalır; sim kurulu makinede yapılır. F2-28 bunlara bağlı |
| F1-20 (MMM, ikinci motor modeli) | Kapatıldı. Yerine F2-23 (lift_drag sürüklemesinin km'ye kalibrasyonu, K21), F2-24 (yaw doğrulaması, sim) ve F2-25 (MMM köprüsü karar kapısı). MMM köprüsü yalnızca F2-25 gerekli görürse, Faz 3 sonrası ayrı iş olarak açılır |
| F1-04..F1-06 SITL teyidi | Faz 1'de kalır (F1-26 içinde) |

## 1. Amaç ve çıkış ölçütü

Üretici itki tablolarından (CSV) tek komutla doğrulanmış `ItkiCifti` kaydı üretmek; 15–20 şase, 20–30 itki çifti ve
≥10 batarya profilinden oluşan kaynaklı bir veritabanı kurmak; bir şase için uyumlu (itki çifti, batarya)
kombinasyonlarını fizik kapısından geçirip sıralı listelemek.

**Faz 2 bitti sayılır, eğer:**
1. CI (F2-01) Python 3.10 ve 3.12'de yeşil; `pytest -m "not gazebo and not sitl"` tüm Faz 2 testlerini içerir.
2. Veritabanı: ≥15 şase (≥12 quad_x, 2–3 hexa_x), ≥20 itki çifti, ≥10 batarya; hepsi şema 2.0'dan geçer, her
   kayıtta `kaynak` dolu, kaynağın alan adı `veri/KAYNAKLAR.md` izin listesinde (otomatik test).
3. İtki çiftlerinin ≥%80'inde `uydurma` dolu (ham tablodan üretilmiş, kf ve ω_max ölçümden); her biri
   `dronev katsayi` ile ham tablodan bayt bayt yeniden üretilebiliyor (test). Faz 1'in tahmini F450 kaydı ölçülmüş
   kayıtla değiştirilmiş.
4. Her şase için `dronev uyumlu <sase_id>` en az bir geçen aday döndürür; her şasenin en iyi adayıyla
   `dronev uret` 0 döner ve statik model testleri geçer (parametrik test, CI'da).
5. Sim kurulu makinede üç temsilci model (5" mini quad, ölçülmüş verili F450, bir hexa_x) Faz 1 uçuş ölçütleriyle
   (irtifa hatası < 0.5 m, roll/pitch < 5°, yaw kayması < 10°/10 s, hover gazı tahminin ±%15'i) "GEÇTİ".
6. Faz 1 kapanmış (F1-28), K14–K22 durumları güncel.

**Faz 2 kapsamında değil:**
sabit kanat (K19), octa/X8/koaksiyel ve H-frame (K18), otomatik gerilim ölçekleme (K14), mesh ve hardpoint arayüzü
(Faz 3), web'den otomatik veri çekme/scraping (Faz 4; Faz 2'de transkripsiyon elle veya yarı otomatik), PX4,
ESC/akım uyumu, batarya deşarjı, wheel paketleme (K10), CLAUDE.md "Kapsam dışı" listesi.

## 2. Paket yapısı (yeni/değişen)

```
dronev/
├── sabitler.py              # + R2_ESIGI, MIN_NOKTA, VIDA_TOLERANS_MM, HEDEF_HOVER_GAZI, VARSAYILAN_CP_CT,
│                            #   FRAME_TANIMLARI (QUAD_X tablosunun yerine, K18)
├── hatalar.py               # + KatsayiHatasi (çıkış kodu 6)
├── sema/
│   ├── ortak.py             # SEMA_SURUMU "2.0", FrameDuzeni.HEXA_X
│   ├── parcalar.py          # ItkiCifti 2.0, Uydurma; Sase sabit_kanat reddi, motor sayısı tablodan
│   ├── uyum_kurallari.py    # [yeni] saf veri ön elemesi (hücre, pervane, vida) – Katalog.coz da kullanır
│   └── uyum.py              # [yeni] UyumAdayi, UyumRaporu (sonuç sözleşmesi)
├── katsayi/                 # [yeni, katsayi ajanı]
│   ├── birimler.py  oku.py  uydur.py  kayit.py  grafik.py
├── uyum/                    # [yeni] sema + fizik'i birleştiren filtre (sema → fizik yönü korunur, K17)
│   └── filtre.py
└── cli.py                   # + dronev katsayi | uyumlu
veri/
├── KAYNAKLAR.md             # izinli kaynak listesi + kullanım koşulu notları (K20)
├── ham/<itki_id>.csv        # ham itki tablosu (kaynaktan değiştirilmeden transkript)
├── ham/<itki_id>.meta.yaml  # KatsayiMeta
├── saseler/ itki/ bataryalar/ ornekler/
tests/
├── veri/                    # Faz 1 F450 tahmini kayıtlarının dondurulmuş kopyası (el hesabı referans testi için)
├── test_katsayi_*.py  test_uyum.py  test_veri_butunluk.py  test_veri_ham.py  test_toplu_uretim.py
```
Yeni çekirdek bağımlılık: `pyyaml` (meta dosyaları). `matplotlib` yalnız `sim` ekstrasında kalır; grafik opsiyoneldir.

## 3. Sözleşmeler (sahibi: mimar)

Faz 1 kuralları geçerli: `extra="forbid"`, `frozen=True`, SI birimleri, ENU, Türkçe hata mesajları sayı içerir.

### 3.1 Şema 2.0 (K15)
```python
SEMA_SURUMU = "2.0"     # yalnız "2.0" kabul; "1.0" → "sema_surumu '1.0' artık desteklenmiyor, 2.0'a göç: docs/plan/faz-2.md §3.1"

class FrameDuzeni(str, Enum):
    QUAD_X = "quad_x"
    HEXA_X = "hexa_x"       # K18

class Uydurma(BaseModel):                 # ItkiCifti içinde; ham tablodan üretildiğini kanıtlar
    ham_tablo: str                        # veri/ köküne göre göreli, ör. "ham/tmotor_mn3110_700kv_12x40_4s.csv"
    nokta_sayisi: int                     # ≥ MIN_NOKTA (4), rpm > 0 satırları
    r2_itki: float                        # ≥ R2_ESIGI (0.98)
    r2_tork: float | None                 # tork ölçümü yoksa None
    km_yontemi: Literal["olcum", "oran"]  # "oran" → "km" tahmini_alanlar'da olmak zorunda
    km_kf_orani_m: float                  # km/kf (m); K12'deki momentConstant ile aynı büyüklük
    max_gaz_yuzde: float | None           # tablodaki en yüksek gaz; < 100 ise "omega_max_rad_s" tahmini
    olcum_voltaj_v: float | None          # tablodaki voltaj ortalaması (sütun varsa)
    arac_surumu: str                      # dronev.__version__

class ItkiCifti(BaseModel):
    sema_surumu: SemaSurumu
    id: str                               # "{motor_id}_{pervane_kodu}_{hucre_kucuk}", ör. "tmotor_mn3110_700kv_12x40_4s"
                                          # pervane_kodu: çap ve adım, ondalık nokta silinerek ("10x45" = 10×4.5)
    motor_id: str                         # ^[a-z0-9_]+$ ; üretici_model_kv
    motor_kv: int | None                  # [yeni]
    pervane_inc: float
    pervane_adim_inc: float
    hucre: Hucre                          # ölçüm hücre sayısı; K5 + K14: başka hücrede kullanılamaz
    kf: float
    km: float
    omega_max_rad_s: float
    motor_kutle_kg: float
    pervane_kutle_kg: float
    esc_kutle_kg: float
    motor_vida_araligi_mm: list[float]    # [değişti: float → list] motorun sunduğu desenler, ör. [16, 19]
    zaman_sabiti_yukari_s: float
    zaman_sabiti_asagi_s: float
    uydurma: Uydurma | None = None        # [yeni] None → elle girilmiş/tahmini kayıt
    tahmini_alanlar: list[str] = []       # [yeni, `tahmini: bool` yerine] Sase ile aynı mantık
    kaynak: str

    @property
    def tahmini(self) -> bool: ...        # "kf", "km" veya "omega_max_rad_s" tahmini_alanlar'daysa True
                                          # (fizik uyarı metni ve uyum çıktısı bunu kullanır; API değişmez)
```
Doğrulayıcılar: `uydurma is None` ise `kf`, `km`, `omega_max_rad_s` üçü de `tahmini_alanlar`'da olmalı;
`uydurma.km_yontemi == "oran"` ise `"km"` listede olmalı; `tahmini_alanlar` yalnız var olan alan adlarını içerir;
`id` `motor_id` ile başlar ve `hucre` ile biter.

`Sase` değişiklikleri: `kategori == sabit_kanat` → "sabit kanat Faz 2 kapsamı dışında (K19)" ile ret; hardpoint
sayısı `FRAME_TANIMLARI[frame_duzeni].motor_sayisi` ile eşit olmalı. Diğer alanlar aynı.
`BataryaProfili`, `DroneBuild`, `CozulmusBuild`: yalnız `sema_surumu` değişir.

Göç: Faz 1'in tüm `veri/**` kayıtları F2-02'de 2.0'a çevrilir (`tahmini: true` → `tahmini_alanlar: ["kf","km","omega_max_rad_s",...]`,
`motor_vida_araligi_mm: 16` → `[16]`). Fizik sonucu değişmemeli (regresyon testi).

### 3.2 Frame tanımları (`dronev/sabitler.py`, K18)
```python
@dataclass(frozen=True)
class FrameTanimi:
    frame_class: int                    # ArduPilot FRAME_CLASS
    frame_type: int                     # ArduPilot FRAME_TYPE (1 = X)
    motorlar: dict[int, tuple[float, str]]   # motor_no → (açı_derece, yön); açı: önden saat yönünde (+sağ), ArduPilot gösterimi

FRAME_TANIMLARI = {
    FrameDuzeni.QUAD_X: FrameTanimi(1, 1, {1: (45, "CCW"), 2: (-135, "CCW"), 3: (-45, "CW"), 4: (135, "CW")}),
    FrameDuzeni.HEXA_X: FrameTanimi(2, 1, {1: (90, "CW"), 2: (-90, "CCW"), 3: (-30, "CW"),
                                           4: (150, "CCW"), 5: (30, "CCW"), 6: (-150, "CW")}),
}
ACI_TOLERANS_DERECE = 20.0   # geniş/dar X gövdeler için; H-frame kapsam dışı
```
Hardpoint açısı ENU'dan: `aci = degrees(atan2(-y, x))`. Quad-X tablosu K6 ile birebir aynıdır (M1 ön-sağ CCW).
Hexa-X değerleri F2-17'de ArduPilot wiki "Connect ESCs and Motors" sayfasıyla teyit edilir (AP_MotorsMatrix GPL-3:
yalnız referans, kod kopyalanmaz; motor açıları belgelenmiş olgudur).

### 3.3 Katsayı dönüştürücü (`dronev/katsayi/`, K16)

**Ham CSV biçimi** (`veri/ham/<itki_id>.csv`): UTF-8, virgül ayraç, ondalık nokta, ilk satır başlık, `#` ile başlayan
satırlar yorum. Değerler kaynaktaki birimiyle, değiştirilmeden yazılır; birim sütun adının sonekindedir.

| Sütun | Zorunlu | İzinli adlar (birim soneki) |
|---|---|---|
| rpm | evet | `rpm` |
| itki | evet, tam bir tane | `itki_g` (varsayılan), `itki_kgf`, `itki_n`, `itki_lbf`, `itki_ozf` |
| tork | hayır, en çok bir tane; hücre boş olabilir | `tork_nm` (varsayılan), `tork_kgfcm`, `tork_gcm`, `tork_ozfin` |
| gaz | hayır | `gaz_yuzde` |
| voltaj | hayır | `voltaj_v` |
| akım | hayır | `akim_a` |

Bilinmeyen sütun → hata (sessiz yok sayma yok). `rpm = 0` satırları uydurmaya girmez.

```python
# birimler.py – tüm dönüşümler yalnız burada
ITKI_CARPAN_N  = {"g": 9.80665e-3, "kgf": 9.80665, "n": 1.0, "lbf": 4.4482216152605, "ozf": 0.27801385095378}
TORK_CARPAN_NM = {"nm": 1.0, "kgfcm": 0.0980665, "gcm": 9.80665e-5, "ozfin": 7.0615518333e-3}
def rpm_rad_s(rpm: float) -> float                     # rpm·2π/60
def itki_n(deger: float, birim: str) -> float          # bilinmeyen birim → KatsayiHatasi (izinli liste mesajda)
def tork_nm(deger: float, birim: str) -> float

# oku.py
@dataclass(frozen=True)
class HamSatir:
    satir_no: int; omega_rad_s: float; itki_n: float; tork_nm: float | None
    gaz_yuzde: float | None; voltaj_v: float | None; akim_a: float | None
@dataclass(frozen=True)
class HamTablo:
    yol: Path; satirlar: tuple[HamSatir, ...]; itki_birimi: str; tork_birimi: str | None
def tablo_oku(yol: Path) -> HamTablo                   # biçim hatası → SemaHatasi (dosya:satır:sütun)

# uydur.py
@dataclass(frozen=True)
class UydurmaSonucu:
    kf: float; km: float | None; omega_max_rad_s: float
    r2_itki: float; r2_tork: float | None; nokta_sayisi: int; tork_nokta_sayisi: int
    max_gaz_yuzde: float | None; olcum_voltaj_v: float | None; uyarilar: tuple[str, ...]
def orijinden_en_kucuk_kareler(omega: np.ndarray, y: np.ndarray) -> tuple[float, float]
    # k = Σ(y·ω²)/Σ(ω⁴) ; R² = 1 − SS_res/SS_tot, SS_tot ortalamaya göre (merkezli, daha katı tanım)
def uydur(tablo: HamTablo, hucre: Hucre, *, beklenen_max_itki_n: float | None = None) -> UydurmaSonucu
    # KatsayiHatasi: nokta < 4 ; max ω / min ω < 1.5 ; gaz artarken rpm azalıyor (transkripsiyon hatası) ;
    #   r2_itki < 0.98 ; tork noktası ≥ 4 iken r2_tork < 0.98 ;
    #   voltaj ortalaması [3.0·n, 4.35·n] dışında (n = hücre sayısı) ;
    #   beklenen_max_itki verilmişse tablodaki en yüksek itki ondan %5'ten fazla sapıyor.
    # ω_max = tablodaki en yüksek ω (100 % gaz satırı). Gaz sütunu yoksa veya en yüksek gaz < 100 → uyarı.
    # Tork kısmen doluysa yalnız dolu satırlar kullanılır; < 4 dolu satır → km=None (oran yöntemine düşer).

# kayit.py
class KatsayiMeta(BaseModel):                          # veri/ham/<id>.meta.yaml (YAML veya JSON)
    sema_surumu: SemaSurumu
    id: str; motor_id: str; motor_kv: int | None
    pervane_inc: float; pervane_adim_inc: float; hucre: Hucre
    motor_kutle_kg: float; pervane_kutle_kg: float; esc_kutle_kg: float
    motor_vida_araligi_mm: list[float]
    zaman_sabiti_yukari_s: float | None = None          # yoksa Faz 1 değeri (0.0125) + tahmini_alanlar
    zaman_sabiti_asagi_s: float | None = None           # yoksa 0.025 + tahmini_alanlar
    cp_ct_orani: float | None = None                    # tork yoksa km için; verilirse cp_ct_kaynak zorunlu
    cp_ct_kaynak: str | None = None
    beklenen_max_itki_g: float | None = None            # kaynak tablosundaki "max thrust" – çapraz kontrol
    kaynak: str                                         # URL (tablonun bulunduğu sayfa)
    erisim_tarihi: date
    lisans_notu: str                                    # sitenin kullanım koşulu özeti (K20)
    tahmini_alanlar: list[str] = []                     # meta düzeyinde tahmin (ör. esc_kutle_kg)

def meta_oku(yol: Path) -> KatsayiMeta                  # hata: SemaHatasi
def km_tahmin(kf: float, pervane_inc: float, cp_ct_orani: float = VARSAYILAN_CP_CT) -> float
    # km = kf · (C_P/C_T) · D / (2π)   (T = C_T ρ n² D⁴, Q = C_P ρ n² D⁵ / 2π ⇒ km/kf = C_P·D / (2π·C_T))
def itki_cifti_uret(tablo: HamTablo, meta: KatsayiMeta, ham_goreli_yol: str) -> ItkiCifti
def kayit_yaz(ic: ItkiCifti, hedef_dizin: Path, *, uzerine_yaz: bool = False) -> Path
    # deterministik JSON (anahtar sırası şema sırası, float repr, sonda \n); var olan id + uzerine_yaz=False → KatalogHatasi

# grafik.py (opsiyonel, matplotlib yoksa KatsayiHatasi değil açık ImportError mesajı)
def uydurma_grafigi(tablo: HamTablo, sonuc: UydurmaSonucu, hedef: Path) -> Path   # ciktilar/katsayi/<id>.png
```
Sabitler: `R2_ESIGI = 0.98`, `MIN_NOKTA = 4`, `MIN_OMEGA_KAPSAMI = 1.5`, `VARSAYILAN_CP_CT = 0.40`
(UIUC statik verisinde 10" APC pervaneleri için C_P/C_T ≈ 0.35–0.45; F2-06'da kaynakla sabitlenir; 10×4.5 için
km/kf ≈ 0.016 m verir, Faz 1 tahminiyle tutarlı). Eşik CLI'dan gevşetilemez.

### 3.4 Uyum filtresi (K17)
```python
# dronev/sema/uyum_kurallari.py  – saf veri, fizik içe aktarmaz
class Asama(str, Enum):
    HUCRE = "hucre"; PERVANE = "pervane"; VIDA = "vida"; GEOMETRI = "geometri"; FIZIK = "fizik"
@dataclass(frozen=True)
class Elenme:
    asama: Asama
    mesaj: str                                   # sayısal, ör. "pervane 12.0 inç > şase sınırı 10.0 inç"
def on_eleme(sase: Sase, itki: ItkiCifti, batarya: BataryaProfili | None = None) -> list[Elenme]
    # HUCRE (batarya verilmişse), PERVANE (≤ max_pervane_inc), VIDA (kesişim, tolerans VIDA_TOLERANS_MM = 0.5)
# Katalog.coz bu fonksiyonu kullanır, ilk elenmenin mesajıyla KatalogHatasi (çıkış 3) – mesajlar Faz 1 ile aynı kalır.

# dronev/sema/uyum.py  – sonuç sözleşmesi (JSON Schema: sema/uyum_raporu.schema.json)
class UyumAdayi(BaseModel):
    itki_cifti_id: str
    batarya_id: str
    gecti: bool
    elendigi_asama: Asama | None                 # gecti=True ise None
    neden: str                                   # elenmede sayısal neden; geçende boş
    toplam_kutle_kg: float | None                # FIZIK aşamasına ulaşanlarda dolu
    hover_gazi: float | None
    itki_agirlik_orani: float | None
    puan: float | None                           # |hover_gazi − hedef_hover_gazi| ; küçük daha iyi
    tahmini_veri: bool                           # itki.tahmini veya kütle alanları tahmini
class UyumRaporu(BaseModel):
    sema_surumu: SemaSurumu
    sase_id: str
    hedef_hover_gazi: float
    adaylar: list[UyumAdayi]                     # önce geçenler (puan ↑, itki_agirlik ↓, id'ler), sonra elenenler (aşama sırası)

# dronev/uyum/filtre.py
def uyumlu_adaylar(katalog: Katalog, sase_id: str, *,
                   batarya_idleri: Sequence[str] | None = None,     # None → katalogdaki tüm bataryalar
                   hucre: Hucre | None = None,
                   hedef_hover_gazi: float = HEDEF_HOVER_GAZI) -> UyumRaporu
    # Aşamalar (ucuzdan pahalıya): on_eleme → GEOMETRI (fizik.kontroller.pervane_cakisma_kontrol)
    #   → FIZIK: fizik_hesapla(cb, kati=False); herhangi bir kontrol kalırsa elenir (hover kapısı, MTOW, atalet, sıra, tork)
def aday_build(rapor: UyumRaporu, aday: UyumAdayi, *, model_adi: str | None = None,
               motor_modeli: MotorModeli = MotorModeli.LIFT_DRAG) -> DroneBuild
    # model_adi verilmezse f"{sase_id}_{itki_cifti_id}_{batarya_id}"
```
`HEDEF_HOVER_GAZI = 0.50` (itki/ağırlık ≈ 4; kapının ortasına yakın, K17). Sıralama ölçütü bir sayı olduğu için
açıklanabilir; ağırlıklı çok ölçütlü puanlama Faz 2 dışı.

### 3.5 CLI ve çıkış kodları
```
dronev katsayi <tablo.csv> --meta <meta.yaml|json> [--yaz veri/itki/] [--uzerine-yaz] [--grafik ciktilar/katsayi/]
    # --yaz yoksa ItkiCifti JSON'u stdout'a; uyarılar stderr'e
dronev uyumlu <sase_id> [--veri veri/] [--batarya ID ...] [--hucre 3S|4S|6S] [--hedef-gaz 0.50]
              [--ilk N] [--hepsi] [--json] [--build-yaz DIZIN]
    # varsayılan: geçenlerin tablosu (sıra, itki_cifti_id, batarya_id, kütle, hover_gazi, T/W, veri: ölçülmüş/tahmini)
    # --hepsi: elenenler de, aşama + neden ile ; --json: UyumRaporu ; --build-yaz: en iyi adayın drone_build.json'u
```
Çıkış kodları: 0 başarı, 1 diğer, 2 şema/biçim (CSV, meta, kayıt), 3 katalog (olmayan id, **geçen aday yok** – mesaj
en çok aday eleyen aşamayı ve en yakın adayın nedenini yazar, var olan kayda yazma), 4 fizik kapısı, 5 SDF,
**6 katsayı uydurma** (R², nokta sayısı, monotonluk, voltaj–hücre tutarsızlığı, çapraz kontrol).

### 3.6 Örnek meta (`veri/ham/<id>.meta.yaml`)
```yaml
sema_surumu: "2.0"
id: ornek_2216_920kv_10x45_4s
motor_id: ornek_2216_920kv
motor_kv: 920
pervane_inc: 10
pervane_adim_inc: 4.5
hucre: 4S
motor_kutle_kg: 0.067
pervane_kutle_kg: 0.012
esc_kutle_kg: 0.025
motor_vida_araligi_mm: [16, 19]
beklenen_max_itki_g: 1200      # kaynak tablodaki değer (çapraz kontrol)
kaynak: https://<üretici>/<ürün sayfası>
erisim_tarihi: 2026-12-15
lisans_notu: "Üretici sayfasında yayımlanmış test tablosu; sayısal değerler atıfla transkript edildi, görsel/PDF depoda yok"
tahmini_alanlar: [esc_kutle_kg]
```
(Sayılar biçim örneğidir, veri değildir.)

## 4. Gerilim ölçekleme kararı (özet, ayrıntı K14)
**Her hücre için ayrı kayıt; K5 korunur; otomatik ölçekleme yapılmaz.**
- kf aerodinamik olarak gerilimden büyük ölçüde bağımsızdır, fakat ω_max gerilimle doğrusal değil (KV·V yüksüz değerdir;
  yük altında motor direnci, ESC ve akım sınırı belirler). ω_max'taki %10 hata itki oranında ~%20 hataya dönüşür ve
  hover kapısı kararını (0.25/0.70) çevirebilir.
- Üreticiler zaten gerilim başına ayrı tablo yayımlıyor; ölçülmüş veri varken modellenmiş veri üretmek gereksiz.
- Birçok motor üst hücrede (ör. 3S motoru 4S'de) akım/ısı sınırını aşar; otomatik ölçekleme güvensiz kombinasyonu
  "uyumlu" gösterebilir.
- Bedeli: kayıt sayısı artar (aynı motor+pervane için 2 kayıt). Aynı `motor_id`'li kayıtların kütle/KV/vida alanlarının
  tutarlılığı testle korunur (F2-26). Ölçekleme ihtiyacı doğarsa ileride ayrı, `tahmini` işaretli türetilmiş kayıt
  üreten bir araç olarak düşünülür (Faz 4 adayı), çözümleme anında asla.

## 5. Veritabanı genişletme (K18, K20)

### 5.1 Hedef kapsam
| Sınıf | Şase (aday örnekler; kesin liste F2-15/16/19'da kaynak ve lisans kontrolüyle) | Tipik itki çifti | Hücre |
|---|---|---|---|
| 5" mini (210–250 mm) | Lumenier QAV250 sınıfı, 5" freestyle X (açık spesifikasyonlu bir üretici) | 2205–2306, 2300–2600KV + 5×4.x | 4S, 6S |
| 7" uzun menzil (≈300 mm) | 7" X gövde | 2806.5–2807, 1300–1700KV + 7×3.5–4 | 4S, 6S |
| 330–450 mm | DJI F330, DJI F450 (mevcut), 450 mm genel gövde | 2212/2216 800–960KV + 8–10" | 3S, 4S |
| 500–550 mm | Holybro X500 V2, Holybro S500 V2, ZD550 sınıfı | 2216/2312 880–960KV + 10–12" | 4S |
| 650–700 mm | Tarot FY650 (Iron Man 650) sınıfı, Holybro geliştirme kiti sınıfı | 3508/4006 380–700KV + 13–15" | 4S, 6S |
| Hexa X | DJI F550, Tarot 680 Pro, (ops.) 550 mm genel hexa | 2212/3508 + 10–13" | 3S/4S, 6S |

Hedef: 12–15 quad_x + 2–3 hexa_x = 15–18 şase; 10–13 motor+pervane eşleşmesi × 2 hücre ≈ 22–28 itki çifti;
≥10 batarya (4S 1300/1500, 6S 1100/1300, 3S/4S 2200–5000, 6S 4000–10000). Her sınıfta en az bir şase için
hover kapısından geçen bir kombinasyon bulunmalı (160 g sanal aviyonik küçük gövdelerde belirleyici; bilinçli olarak
hiçbir kombinasyonu geçmeyen şase veritabanına girmez, negatif örnek olarak `tests/veri/`'de tutulur).

### 5.2 Kaynak öncelikleri (ayrıntı K20)
1. **Üreticinin yayımladığı itki test tabloları** (gaz %, V, A, rpm, itki, çoğunlukla tork): T-Motor, KDE Direct,
   SunnySky, BrotherHobby, iFlight, EMAX vb. Gerilim başına ayrı tablo → doğrudan K14 ile uyumlu. Birincil kaynak.
2. **UIUC Propeller Data Site** (akademik, C_T/C_P – rpm): yalnız `cp_ct_orani` (tork yoksa km) için, atıfla.
3. **APC Propellers performans dosyaları**: hesaplanmış (teorik) veri; yalnız `cp_ct_orani` yedeği, `lisans_notu`'nda
   "hesaplanmış" yazılır.
4. **Şase**: üretici spesifikasyon sayfaları ve kit belgeleri (ArduPilot/PX4 dokümanlarındaki kit sayfaları dahil).
   Ölçülemeyen geometri (`govde_kutu_m`, `kol_kutle_orani`, hardpoint z) `tahmini_alanlar`'a yazılır.
5. **Batarya**: üretici ürün sayfaları (kütle, boyut).
6. **Kullanılmaz**: eCalc ve benzeri hesaplayıcılar (modellenmiş, ticari), forum/video ölçümleri (doğrulanamaz),
   kullanım koşulu veri yeniden kullanımını yasaklayan siteler, kullanım koşulu teyit edilmemiş topluluk veritabanları
   (ör. Tyto/RCbenchmark kamu veritabanı – koşul teyit edilirse K20 güncellenerek eklenebilir).

### 5.3 Hexa/X8 için sözleşme değişiklikleri
- **hexa_x (Faz 2'de):** `FrameDuzeni.HEXA_X`; `FRAME_TANIMLARI` tablosu (§3.2); `Sase` motor sayısı doğrulaması tablodan;
  `motor_sirasi_kontrol` işaret yerine açı tabanlı (±20°); `ardupilot.parm.j2` `FRAME_CLASS/FRAME_TYPE` değerini
  tablodan alır; ArduPilotPlugin `<control>` blokları n motor için (n ≤ 16, `have_32_channels` 0 kalır);
  tork dengesi ve pervane–pervane kontrolleri zaten geneldir (değişmez, testle teyit). `sema_surumu` 2.0 içinde.
- **octa_x (düzlemsel, sonraki faz):** yalnız tabloya bir satır (FRAME_CLASS 3) + veri; kod değişikliği gerekmez.
  Veri ihtiyacı olmadığı için Faz 2'de yok.
- **X8 / koaksiyel (Faz 3 sonrası):** aynı xy'de iki rotor. Gerekenler: `Hardpoint.koaksiyel_cift: int | None` ve
  dikey ayrım; pervane–pervane çakışma testinden koaksiyel çiftlerin muafiyeti; alt rotor itki kaybı katsayısı
  (fizik modeline yeni terim, hover kapısını etkiler); FRAME_CLASS 4 tablo satırı; şablonda üst üste iki rotor linki.
  Fizik modeli değiştiği için ayrı karar ve SITL teyidi gerekir.

## 6. Sabit kanat kararı (özet, ayrıntı K19)
**Faz 2'ye alınmaz.** Ayrı fizik (C_L/C_D, statik marj, tutunma hızı), ayrı şablon (kanat/kumanda yüzeyi LiftDrag,
kontrol yüzeyi eklemleri, ArduPlane SERVOn_FUNCTION eşlemesi) ve ayrı kapı gerektirir; CLAUDE.md'deki hover gazı kapısı
sabit kanatta anlamsızdır ve kural değişikliği proje sahibinin onayını ister. Faz 2 veri boru hattına odaklanır.
Faz 2'de `kategori: sabit_kanat` kaydı açık mesajla reddedilir. Faz 3 sonunda `mimar` ayrı bir plan taslağı yazar.

## 7. İş kalemleri

Ajan kısaltmaları: mimar, sema, fizik, sdf (sdf-uretici), test (test-ucus), katsayi. Her kalem ≤ 1 gün.
"pytest X" = ilgili testin CI'da geçmesi. Sim kalemleri yalnız sim kurulu makinede doğrulanır.

### A. Altyapı ve şema göçü
| No | İş | Ajan | Girdi | Çıktı | Bitti ölçütü | Bağımlılık |
|---|---|---|---|---|---|---|
| F2-01 | CI (devralınan F1-02): GitHub Actions, Python 3.10 ve 3.12, `ruff check` + `pytest -m "not gazebo and not sitl"` | test | pyproject, mevcut testler | `.github/workflows/ci.yml` | Bir PR'da iş akışı yeşil; bilerek bozulan testle kırmızı olduğu bir kez gösterilmiş (PR bağlantısı BENI_OKU'da) | – |
| F2-02 | Şema 2.0: `SEMA_SURUMU`, `ItkiCifti` (§3.1: motor_kv, liste vida, `Uydurma`, `tahmini_alanlar` + `tahmini` property), `Sase` sabit_kanat reddi; Faz 1 verisinin göçü; Faz 1 tahmini F450 kayıtlarının `tests/veri/`'ye dondurulmuş kopyası; JSON Schema yeniden üretimi | sema | §3.1, K15 | `sema/ortak.py`, `parcalar.py`, `veri/**`, `tests/veri/**`, `sema/*.schema.json` | pytest: "1.0" kayıt göç mesajıyla reddedilir; `uydurma=None` iken kf/km/ω_max tahmini_alanlar'da değilse ret; `km_yontemi="oran"` + "km" eksik → ret; sabit_kanat → ret; F450 fizik sonucu (tests/veri ile) Faz 1 değerleriyle 1e-12 içinde aynı; şema senkron testi geçer | – |
| F2-03 | Sabitler ve hata: `R2_ESIGI`, `MIN_NOKTA`, `MIN_OMEGA_KAPSAMI`, `VIDA_TOLERANS_MM`, `HEDEF_HOVER_GAZI`, `VARSAYILAN_CP_CT`; `KatsayiHatasi` (6); `pyyaml` bağımlılığı | katsayi | §3.3–3.5 | `sabitler.py`, `hatalar.py`, `pyproject.toml` | pytest: sabit değerleri testle sabitlenmiş; `KatsayiHatasi().cikis_kodu == 6`; Katalog'daki 0.5 mm sihirli sayı sabite taşınmış (grep testi) | – |

### B. Katsayı dönüştürücü
| No | İş | Ajan | Girdi | Çıktı | Bitti ölçütü | Bağımlılık |
|---|---|---|---|---|---|---|
| F2-04 | Birim modülü | katsayi | §3.3 tablo | `katsayi/birimler.py`, `tests/test_katsayi_birimler.py` | pytest: her birim için bilinen dönüşüm (1 kgf = 9.80665 N, 1000 rpm = 104.7198 rad/s, 1 ozf·in = 7.0616e-3 N·m) rel 1e-12; bilinmeyen birim → KatsayiHatasi, mesaj izinli listeyi içerir | F2-03 |
| F2-05 | CSV okuyucu: başlık doğrulama (zorunlu/opsiyonel/tekil sütunlar), yorum satırı, boş tork hücresi, satır:sütun numaralı hata | katsayi | F2-04 | `katsayi/oku.py`, `tests/test_katsayi_oku.py`, `tests/veri/ham/*.csv` (sentetik) | pytest ≥8 vaka: eksik rpm, iki itki sütunu, bilinmeyen sütun, metin değer, negatif itki, virgüllü ondalık, kısmi tork (kabul), yorum satırı (kabul); hata mesajı dosya:satır içerir | F2-04 |
| F2-06 | Uydurma: orijinden en küçük kareler, merkezli R², ω_max, nokta/kapsam/monotonluk/voltaj–hücre/çapraz kontroller; `VARSAYILAN_CP_CT` değerinin UIUC kaynağıyla belgelenmesi | katsayi | F2-05, §3.3 | `katsayi/uydur.py`, `tests/test_katsayi_uydur.py` | pytest: kf=1.3e-5, km=2.1e-7 ile üretilmiş %1 gürültülü sentetik tablo → kf, km rel 1e-2; gürültüsüz → 1e-9; R²≈0.97 sentetik → KatsayiHatasi, mesaj R² değerini ve 0.98'i yazar; 3 nokta → ret; 4S voltajlı tablo + meta 3S → ret; gaz < 100 → uyarı | F2-05 |
| F2-07 | Meta şeması + `km_tahmin` + `itki_cifti_uret` + deterministik `kayit_yaz` | katsayi | F2-02, F2-06 | `katsayi/kayit.py`, `tests/test_katsayi_kayit.py` | pytest: üretilen kayıt ItkiCifti 2.0'dan geçer; tork yok → `km_yontemi="oran"`, "km" tahmini_alanlar'da, km = kf·0.40·D/2π; zaman sabiti yok → tahmini_alanlar'da; aynı girdi iki kez → bayt bayt aynı dosya; var olan id → KatalogHatasi | F2-02, F2-06 |
| F2-08 | CLI `dronev katsayi` (+ opsiyonel `--grafik`) | katsayi | F2-07 | `cli.py`, `katsayi/grafik.py`, `tests/test_cli.py` | pytest: geçerli → 0 ve stdout JSON; `--yaz` dosya yazar; R² < 0.98 → 6; bozuk CSV → 2; var olan id `--uzerine-yaz` olmadan → 3; matplotlib yoksa grafik testi SKIP, diğerleri koşar | F2-07 |
| F2-09 | Yeniden üretilebilirlik testi: `uydurma` dolu her kayıt ham tablo + meta'dan yeniden üretilince depodakiyle bayt bayt aynı | test | F2-08 | `tests/test_veri_ham.py` | pytest: depodaki tüm ölçülmüş kayıtlar için geçer; bir ham CSV'de tek sayı değiştirilince test kalır (negatif test, geçici kopya üzerinde) | F2-08 |

### C. Veri
| No | İş | Ajan | Girdi | Çıktı | Bitti ölçütü | Bağımlılık |
|---|---|---|---|---|---|---|
| F2-10 | Kaynak kuralları ve izin listesi (K20): kaynak başına kullanım koşulu notu, erişim tarihi, kullanılmayacaklar | mimar | K20, §5.2 | `veri/KAYNAKLAR.md` | pytest `test_veri_butunluk.py::kaynak_izinli`: her kayıt/meta `kaynak` URL'sinin alan adı izin listesinde ya da değer "elle ölçüm"; liste dışı alan adlı sentetik kayıtla test kalır | – |
| F2-11 | İtki verisi parti 1: 330–550 mm sınıfı (2212/2216/2312, 8–10", 3S ve 4S), ≈8 kayıt; F450 için ölçülmüş kayıt; Faz 1 tahmini itki kaydı kaldırılır, `f450_3s.json` yeni id'ye geçer; `f450_4s.json` negatif örneği `tests/veri/`'ye taşınır | katsayi | F2-08, F2-10, üretici tabloları | `veri/ham/*`, `veri/itki/*`, `veri/ornekler/*` | pytest: her kayıt R² ≥ 0.98, F2-09 geçer; `dronev uret veri/ornekler/f450_3s.json` 0 döner ve hover gazı 0.25–0.70 içinde; K5 negatif testi `tests/veri` ile hâlâ 3 döner | F2-08, F2-10 |
| F2-12 | İtki verisi parti 2: 5" ve 7" (22xx/28xx, 4S ve 6S), ≈8 kayıt | katsayi | F2-08, F2-10 | `veri/ham/*`, `veri/itki/*` | F2-11 ile aynı ölçütler (uret hariç) | F2-08, F2-10 |
| F2-13 | İtki verisi parti 3: 650 mm+ ve hexa sınıfı (35xx/40xx, 12–15", 4S ve 6S), ≈8 kayıt | katsayi | F2-08, F2-10 | `veri/ham/*`, `veri/itki/*` | F2-11 ile aynı ölçütler (uret hariç) | F2-08, F2-10 |
| F2-14 | Batarya profilleri: ≥10 (mevcut 5 + 4S 1300/1500, 6S 1100/1300, 6S 4000–10000), kaynaklı kütle ve boyut | sema | F2-02, F2-10 | `veri/bataryalar/*` | pytest: şema, kaynak izinli; her hücre (3S/4S/6S) için ≥2 profil | F2-02, F2-10 |
| F2-15 | Şase parti 1: quad_x ≈8 (mini, 330–450, 500–550 sınıfları), hardpoint'ler Quad-X sırasıyla | sema | F2-02, F2-10, §5.1 | `veri/saseler/*` | pytest: şema; `motor_sirasi`, `tork_dengesi` her şasede geçer; ölçülmeyen geometri tahmini_alanlar'da; kaynak izinli | F2-02, F2-10 |
| F2-16 | Şase parti 2: quad_x 4–7 (650 mm+, 7" ve eksik sınıflar) | sema | F2-15 | `veri/saseler/*` | F2-15 ile aynı; toplam quad_x ≥12 | F2-15 |

### D. Hexa-X desteği
| No | İş | Ajan | Girdi | Çıktı | Bitti ölçütü | Bağımlılık |
|---|---|---|---|---|---|---|
| F2-17 | `FRAME_TANIMLARI` (§3.2), açı tabanlı `motor_sirasi_kontrol`, `Sase` motor sayısı doğrulaması tablodan; hexa açılarının ArduPilot wiki ile teyidi | fizik | §3.2, K18 | `sabitler.py`, `fizik/kontroller.py`, `sema/parcalar.py`, testler | pytest: tüm Quad-X testleri değişmeden geçer; sentetik hexa_x geçer; hexa'da M1↔M2 takası kalır; 25° kaymış hardpoint kalır, 15° kaymış geçer; 5 hardpoint'li hexa şema hatası verir | F2-02 |
| F2-18 | SDF/parm genelleme: `FRAME_CLASS/TYPE` tablodan, n rotorlu ArduPilotPlugin kanal blokları | sdf | F2-17 | `sablonlar/ardupilot.parm.j2`, `_motor_lift_drag.sdf.j2`, `sdf/paket.py` | pytest: hexa paketinde 6 rotor, kanal i ↔ motor_no i+1, yönler hardpoint'le aynı, parm `FRAME_CLASS 2` `FRAME_TYPE 1`; F450 paketi önceki üretimle bayt bayt aynı (golden test) | F2-17 |
| F2-19 | Hexa şase verisi: 2–3 hexa_x (DJI F550, Tarot 680 Pro sınıfı) | sema | F2-17, F2-10 | `veri/saseler/*` | pytest: şema, motor sırası, tork dengesi, kaynak izinli | F2-17, F2-10 |

### E. Uyum filtresi
| No | İş | Ajan | Girdi | Çıktı | Bitti ölçütü | Bağımlılık |
|---|---|---|---|---|---|---|
| F2-20 | `uyum_kurallari.on_eleme` (hücre, pervane, vida kesişimi) ve `Katalog.coz` / `uyumlu_itki_ciftleri`'nin buna geçirilmesi | sema | §3.4, F2-02 | `sema/uyum_kurallari.py`, `sema/katalog.py` | pytest: Faz 1 katalog testleri mesajlarıyla değişmeden geçer; vida [16,19]∩[19,25] → geçer, [16]∩[25] → VIDA elenmesi sayılarla; her aşama için ayrı test | F2-02 |
| F2-21 | `dronev/uyum/filtre.py`: aşamalar + GEOMETRI + FIZIK ön geçişi, `UyumAdayi`/`UyumRaporu`, sıralama, `aday_build`; `sema/uyum_raporu.schema.json` | sema (+fizik gözden geçirme) | F2-20, §3.4 | `uyum/filtre.py`, `sema/uyum.py`, `tests/test_uyum.py` | pytest: sentetik katalog (1 şase, 4 itki, 3 batarya) ile beklenen sıra; her aşamada elenen örnek doğru `elendigi_asama` ve sayısal `neden`; aynı girdi → aynı rapor; `aday_build` çıktısı `Katalog.coz`'dan geçer; uyum modülü dışında `sema` paketinin `fizik`'i içe aktarmadığı grep testi | F2-20 |
| F2-22 | CLI `dronev uyumlu` (tablo, `--hepsi`, `--json`, `--batarya`, `--hucre`, `--hedef-gaz`, `--ilk`, `--build-yaz`) | sema | F2-21 | `cli.py`, `tests/test_cli.py` | pytest: F450 → 0 ve tablo, ilk satır en küçük puan; olmayan şase → 3; aday yok (sentetik ağır şase) → 3, mesaj aşama sayımını içerir; `--build-yaz` dosyası ile `dronev uret` 0; tam katalogda bir şase < 2 s (CI'da süre testi) | F2-21 |

### F. Motor modeli (Faz 1 devri)
| No | İş | Ajan | Girdi | Çıktı | Bitti ölçütü | Bağımlılık |
|---|---|---|---|---|---|---|
| F2-23 | lift_drag sürükleme katsayısının km'ye kalibrasyonu (K21): `cda = (km/kf)·cla/cp`; `PID_CMD_MAX ≥ 1.5·km·ω_max²` kontrolü | sdf | K21, F2-02 | `sdf/motor_modeli.py`, testler | pytest: statik model τ/F = cp·cda/cla, km/kf'ye rel 1e-9; F450'de kalibre cda raporlanır; cmd_max yetersizse SdfHatasi (5) sayılarla; itki kalibrasyonu (kf) değişmeden %5 içinde | F2-02 |
| F2-24 | Yaw doğrulaması (sim): F450 ölçülmüş veriyle 90° yaw adımı; ölçülen yaw ivmesinden türetilen tork/itki oranı km/kf ile karşılaştırma; K21'in durumunu güncelle | test | F1-27, F2-23, F2-11 | `ciktilar/test-raporu/f450_yaw.md`, K21 güncellemesi | pytest -m sitl: rapor üretilir; oran km/kf'nin ±%30'u içindeyse K21 "Kabul"; değilse rapor sayıları ve F2-25'e girdi | F1-27, F2-23, F2-11 |
| F2-25 | MMM köprüsü karar kapısı: F2-24 sonucuna göre Double→Actuators gz-sim sistemi (C++) gerekli mi; gerekirse Faz 3 sonrası iş kalemleri taslağı | mimar | F2-24 raporu | `docs/kararlar.md` yeni kayıt | Karar kaydı F2-24'ün ölçülen sayılarını içerir; "gerekli değil" ya da "Faz N'de, şu kalemlerle" der | F2-24 |

### G. Doğrulama ve kapanış
| No | İş | Ajan | Girdi | Çıktı | Bitti ölçütü | Bağımlılık |
|---|---|---|---|---|---|---|
| F2-26 | Katalog bütünlük testleri: id ↔ dosya adı; aynı `motor_id`'li kayıtlarda kütle/KV/vida aynı; her şase için ≥1 geçen aday; ölçülmüş itki oranı ≥%80; sayım (≥15/≥20/≥10) | test | F2-11..F2-16, F2-19, F2-21 | `tests/test_veri_butunluk.py` | pytest yeşil; her alt testin bilerek bozulmuş sentetik veriyle kaldığı bir kez gösterilmiş | F2-11, F2-12, F2-13, F2-14, F2-16, F2-19, F2-21 |
| F2-27 | Toplu üretim duman testi: her şasenin en iyi adayı → `dronev uret` → statik model testleri (parametrik); `gz sdf -k` `gazebo` işaretli | test | F2-26, F2-18, F2-23 | `tests/test_toplu_uretim.py` | pytest (CI): tüm şaseler için 0 ve statik testler geçer; Gazebo varsa `gz sdf -k` geçer | F2-26, F2-18, F2-23 |
| F2-28 | Temsilci uçuşlar (sim): 5" quad, F450 (ölçülmüş), hexa_x; Faz 1 SITL aracı ve ölçütleriyle; hexa için `FRAME_CLASS 2` SITL'de doğrulanır | test (+ilgili ajan) | F1-27, F2-27 | `ciktilar/test-raporu/<model>.md` ×3 | Üç rapor "GEÇTİ", eşik gevşetilmeden; kalan ölçüt ilgili ajana geri döner | F1-27, F2-27 |
| F2-29 | Faz kapanışı: BENI_OKU Yapılanlar, K14–K22 durumları, F2-25 kararı, Faz 3 taslağı (mesh + hardpoint arayüzü) | mimar | F2-25, F2-28 | `docs/plan/faz-3.md` (taslak), güncel kararlar | §1'deki 6 çıkış ölçütü işaretli; Faz 3 taslağı Faz 2'de ertelenen konuları (X8, sabit kanat planı, ölçekleme aracı) listeler | F2-25, F2-28 |

### Kritik yol ve paralellik
- Kritik yol (CI'da kapanabilen kısım): F2-03 → F2-04 → F2-05 → F2-06 → F2-07 → F2-08 → F2-11/12/13 → F2-26 → F2-27.
- Sim kolu: (Faz 1) F1-03 → F1-24..F1-27 → F2-24 → F2-25 ; F2-28 → F2-29.
- Paralel kol 1 (sema): F2-02 → F2-20 → F2-21 → F2-22 ; F2-02 → F2-14/F2-15 → F2-16.
- Paralel kol 2 (fizik/sdf): F2-17 → F2-18 → F2-19 ; F2-23.
- F2-01, F2-02, F2-03, F2-10 ilk gün paralel başlar. F2-02 erken birleşmeli (bütün veri ve testler ona bağlı).

## 8. Riskler
| Risk | Etki | Önlem |
|---|---|---|
| R1: Üretici tablolarının çoğunda tork yok | km çoğunlukla oran yöntemiyle tahmini; yaw sadakati düşük | C_P/C_T kaynaklı (UIUC); `km_yontemi="oran"` işaretli; F2-24 yaw testi oranı sim'de sınar |
| R2: Kaynak sitelerin kullanım koşulları belirsiz/kısıtlayıcı | Veri sayısı hedefin altında kalabilir | K20 izin listesi; birden fazla üretici; koşulu belirsiz kaynak kullanılmaz; gerekirse "elle ölçüm" (kendi test standı) |
| R3: Test standı ω_max'ı uçuştakinden yüksek (gerilim düşümü, soğutma) | Hover gazı iyimser | K14 nominal; kapı payları; F2-28'de ölçülen/tahmin farkı raporlanır |
| R4: Transkripsiyon hatası | Yanlış kf/ω_max | Monotonluk, R², voltaj–hücre ve `beklenen_max_itki_g` çapraz kontrolleri (F2-06); yeniden üretim testi (F2-09) |
| R5: 160 g sabit aviyonik küçük gövdelerde kapıyı kaldırır | Mini sınıfında az aday | Bilinçli; veri seçimi sınıf başına ≥1 geçen kombinasyonu hedefler; geçmeyen şase negatif örnek olur |
| R6: Hexa'nın JSON SITL ile davranışı (FRAME_CLASS 2, kanal sırası) doğrulanmamış | Hexa uçmayabilir | F2-18 statik kanal testi; F2-28 sim; başarısızsa hexa verisi "sim teyitsiz" uyarısıyla kalır, kapanış ölçütü için K18 yeniden değerlendirilir |
| R7: km'ye kalibre cda (≈0.8) Faz 1'deki 0.10'dan çok büyük; LiftDrag'da beklenmeyen etkiler (tırmanışta sürükleme, PID doygunluğu) | Yaw/irtifa salınımı | F2-23 statik kontroller; F2-24 sim; sorun olursa cda kalibrasyonu bayrakla kapatılır ve MMM köprüsü (F2-25) öne alınır |
| R8: Şema 2.0 göçü ile Faz 1 sim dallarının çakışması | Birleştirme çatışmaları | F2-02 küçük ve ilk gün; Faz 1 sim dalları göçten sonra yeniden tabanlanır |
| R9: Faz 1 uçuş testleri gecikirse Faz 2 kapanamaz | Çıkış ölçütü 5–6 bekler | Python kalemleri bağımsız ilerler; sim kalemleri tek makinede toplu koşulur |
