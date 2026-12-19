# Mimari kararlar

Biçim: kısa ADR. Durum: Önerildi | Kabul | Değiştirildi (yerine Kn) | Reddedildi.
Sahibi: `mimar`. Kayıtlar silinmez; değişen karar yeni kayıtla geçersiz kılınır.

---

## K1 – Dil, simülatör ve otopilot (2026-12-12)
**Durum:** Kabul
**Bağlam:** MVP'nin tek bir hedef ortamda uçtan uca çalışması gerekiyor; kullanıcı seçimi bize bıraktı.
**Karar:** Python 3.10+ (pydantic v2, numpy, jinja2, pytest); Gazebo Harmonic (LTS, `gz-sim-*-system` eklenti adları);
yalnızca ArduPilot SITL, köprü `ArduPilot/ardupilot_gazebo` içindeki `ArduPilotPlugin` (JSON arabirimi).
**Sonuç:** Gazebo Classic, `ignition-*` adları, ROS 1/RotorS ve PX4 MVP dışı. Jetty uyumu ve ikinci otopilot Faz 4.
CI yalnızca saf Python testlerini koşar; Gazebo/SITL testleri `gazebo`/`sitl` işaretiyle, kurulum yoksa SKIP.

## K2 – Motor modeli: iki şablon seçeneği, varsayılan (b) (2026-12-12)
**Durum:** Değiştirildi (yerine K13)
**Bağlam:** Mimari doküman kf/km katsayılarına dayalı `MulticopterMotorModel` öneriyor; ArduPilot'un resmi
örneği (`iris_with_ardupilot`) pervane başına LiftDrag + `ArduPilotPlugin` VELOCITY kontrolü kullanıyor.
**Karar:** `DroneBuild.motor_modeli` alanıyla iki yaklaşım da şablon seçeneği olarak desteklenir:
- (a) `lift_drag`: pervane başına `gz-sim-lift-drag-system`, rotor eklemi `ArduPilotPlugin` VELOCITY (PID) ile sürülür.
  Lift-drag katsayıları, statik itki kf·ω²'ye uyacak şekilde kalibre edilir (F1-20).
- (b) `multicopter_motor_model` (**varsayılan**): `gz-sim-multicopter-motor-model-system`
  (motorConstant = kf, momentConstant = km/kf (K12), maxRotVelocity = ω_max) + `ArduPilotPlugin` COMMAND tipi.
Varsayılan (b), çünkü veri modelimiz ve `katsayi` ajanının çıktısı doğrudan kf/km/ω_max; (a) yedek.
**Doğrulama:** F1-04/F1-05'te F450 ile arm + 2 m kalkış + 10 s hover. Bilinen risk: COMMAND tipinin yayınladığı
mesaj türü ile motor modelinin beklediği komut türü uyuşmayabilir (gz-sim ve ardupilot_gazebo kaynağından teyit
edilecek). Uyuşmazlık süreç dışı bir köprü gerektirirse (lockstep riski) varsayılan (a)'ya çevrilir ve (b) Faz 2 işi olur.
**Sonuç:** Şablon katmanı strateji arayüzüyle (`MotorStratejisi`) yazılır; fizik ve şema katmanı motor modelinden bağımsız kalır.

## K3 – Atalet: basit katı yaklaşımı (2026-12-12)
**Durum:** Kabul
**Bağlam:** MVP'de mesh tabanlı atalet yok (Faz 3); yine de gerçekçi ve tekrarlanabilir bir tensör gerekiyor.
**Karar:** Bileşenler `base_link` çerçevesinde basit katılarla modellenir, Paralel Eksen Teoremi ile ortak CoG'ye taşınıp toplanır:
- Şase: `bos_kutle_kg × (1 − kol_kutle_orani)` merkez kutusu (`govde_kutu_m`) + kalan kütle n eşit ince çubuk
  (merkezden her hardpoint'e). `Sase.atalet_3x3` verilmişse (ölçülmüş) bu ayrıştırmanın yerine geçer.
- Motor + pervane + ESC: hardpoint'te nokta kütle.
- Batarya: `batarya_montaj` merkezinde kutu (`BataryaProfili.boyut_m`).
- Sanal aviyonik 0.160 kg: `otopilot_montaj` merkezinde kutu (her zaman dahil).
Üçgen eşitsizliği göreli toleransla denetlenir: `Ixx + Iyy ≥ Izz·(1 − 1e-9)` (düzlemsel quad'da eşitliğe çok yakın).
**Sonuç:** Gazebo'ya bağımlılık yok, el hesabıyla doğrulanabilir (F450 referans testi, tolerans %1).

## K4 – Hover kapısı hover_gazi = √itki_orani üzerinden (2026-12-12)
**Durum:** Değiştirildi (yerine K28)
**Bağlam:** Doküman "itki oranı"nı tanımlıyor, CLAUDE.md "hover gaz oranı %25–%70" diyor; itki ∝ ω² olduğundan ikisi farklı.
**Karar:** itki_orani = (m·g/n) / (kf·ω_max²); hover_gazi = ω_hover/ω_max = √itki_orani. Kapı hover_gazi'ne uygulanır:
0.25 ≤ hover_gazi ≤ 0.70 değilse `FizikKapisiHatasi`, mesaj iki değeri ve sınırı sayıyla yazar. İkisi de FizikSonucu'nda raporlanır.
**Sonuç:** "Gaz", PWM/RC gazı değil rotor hızı oranıdır; ölçüm de buna göre yapılır (K8).

## K5 – İtki çifti tek gerilime bağlı (2026-12-12)
**Durum:** Kabul
**Bağlam:** kf ve özellikle ω_max batarya gerilimine bağlı; 2212 920KV + 10" pervane 3S için tasarlanmış.
**Karar:** `ItkiCifti.hucre` zorunlu; `Katalog.coz` batarya hücresi farklıysa reddeder (çıkış kodu 3). Gerilim ölçekleme Faz 2.
**Sonuç:** `f450_4s.json` Faz 1'de bilinçli negatif örnektir.

## K6 – Çerçeve ve orijin kuralları (2026-12-12)
**Durum:** Kabul
**Karar:** Tüm veri koordinatları `base_link` çerçevesinde ENU. `base_link` orijini şasenin geometrik merkezi; CoG
`FizikSonucu.cog_m` olarak ayrı tutulur ve SDF'de `<inertial><pose>` ile yazılır. Motor numarası 1 tabanlı ArduPilot
numarasıdır; `ArduPilotPlugin` kanalı = motor_no − 1. Quad-X (ENU): M1 ön-sağ CCW, M2 arka-sol CCW, M3 ön-sol CW, M4 arka-sağ CW.
ENU→NED dönüşümü yalnızca `ArduPilotPlugin` etiketlerinde (`gazeboXYZToNED`, `modelXYZToAirplaneXForwardZDown`).

## K7 – Sanal sensörler (2026-12-12)
**Durum:** Önerildi (F1-04'te teyit)
**Bağlam:** `ArduPilotPlugin` JSON köprüsü IMU sensörünü ve model durumunu kullanır; GPS/baro/manyetometre SDF sensörlerini
okuduğu varsayılmamalı.
**Karar:** IMU zorunlu ve adı `ArduPilotPlugin` `imuName` ile eşleşir. NavSat, AirPressure, Magnetometer doküman gereği SDF'de
bulunur (ilgili `gz-sim-*-system` dünya şablonunda), ancak MVP uçuş kabulü bunlara dayanmaz.

## K8 – Hover gazının ölçümü (2026-12-12)
**Durum:** Kabul
**Karar:** Simülasyonda ölçülen hover gazı = hover sırasında Gazebo'dan okunan ortalama rotor ω / ω_max (gerekirse
`rotorVelocitySlowdownSim` ile düzeltilmiş). MAVLink gaz/PWM değeri karşılaştırmada kullanılmaz (ArduPilot itki
doğrusallaştırması ve MOT_SPIN_* nedeniyle farklıdır). Ölçüt: fizik tahmininin ±%15'i.

## K9 – Sözleşmelerin yeri ve sürümü (2026-12-12)
**Durum:** Kabul
**Karar:** Tüm ajanlar arası modeller (`Sase`, `Hardpoint`, `MontajNoktasi`, `ItkiCifti`, `BataryaProfili`, `DroneBuild`,
`CozulmusBuild`, `FizikSonucu`) `dronev/sema/` altında; `sdf` paketi `fizik`'i değil yalnızca `sema` modellerini içe aktarır.
Her kayıt ve çıktıda `sema_surumu` (ilk: "1.0"); JSON Schema `sema/*.schema.json` depoda tutulur ve testle senkron.
Modeller `extra="forbid"`, `frozen=True`. Değişiklik `mimar` onayı ve yeni K kaydı gerektirir.

## K10 – Veri ve şablon yerleşimi (2026-12-12)
**Durum:** Kabul
**Karar:** `veri/` ve `sablonlar/` depo kökünde; MVP `pip install -e .` (editable) ile kullanılır, yollar `dronev/yollar.py`
üzerinden (CLI `--veri` ile geçersiz kılınabilir). Wheel paketleme (şablonları paket verisine taşıma) Faz 2 sonrası.
Üretilen paketler `ciktilar/` altında, depoya girmez; her üretimde hedef dizin silinip yeniden yazılır.

## K11 – Faz 1 kapsam sınırı (2026-12-12)
**Durum:** Kabul
**Karar:** Faz 1'de yalnızca multirotor/quad_x ve tek örnek (F450). Tam uyum filtresi ve geniş veritabanı Faz 2;
sabit kanat şablonu Faz 2 sonrası; mesh boru hattı Faz 3; CLAUDE.md "Kapsam dışı" listesi reddedilir.
Faz 1 kayıtlarındaki tahmini değerler `tahmini`/`tahmini_alanlar` ile işaretlenir ve Faz 2'de `katsayi` ile değiştirilir.

## K12 – km'den momentConstant'a dönüşüm (2026-12-12)
**Durum:** Kabul
**Bağlam:** Projede km, τ = km·ω² olarak tanımlı (N·m/(rad/s)²). `gz-sim` MulticopterMotorModel'deki `momentConstant`
ise tork/itki oranıdır (m).
**Karar:** Şablona `momentConstant = km / kf` yazılır; dönüşüm yalnızca `dronev/sdf/motor_modeli.py` içinde yapılır ve testlenir.
Veride km'nin anlamı değişmez.

## K13 – Motor modeli varsayılanı (a) lift_drag (2026-12-12)
**Durum:** Kabul (SITL uçuşuyla teyit edilecek: F1-26)
**Bağlam:** K2'deki risk kaynak koddan doğrulandı: `ardupilot_gazebo/src/ArduPilotPlugin.cc` COMMAND tipinde
`gz.msgs.Double` yayınlıyor; `gz-sim` `MulticopterMotorModel.cc` ise `gz.msgs.Actuators` bekliyor. Doğrudan bağlanamazlar.
**Karar:** Faz 1 varsayılanı ve tek desteklenen yol (a) `lift_drag`. Her pervane iki LiftDrag kanadıyla modellenir;
profil (a0=0.3, cla=4.25, cda=0.10) iris örneğinden, basınç merkezi cp = 0.66·r, kanat alanı kf'ye kalibre edilir:
`area = kf / (ρ·cp²·cla·a0)` (hover'da dikey hız ≈ 0 varsayımı). `ArduPilotPlugin` VELOCITY, multiplier = ±ω_max (CCW +, CW −).
(b) seçilirse `SdfHatasi` (çıkış kodu 5) verilir. (b) için ileride Double→Actuators çeviren küçük bir gz-sim sistemi
(C++) gerekir; Faz 2 adayı. km/kf (K12) (b) gelene kadar yalnızca fizik raporunda kullanılır.
**Sonuç:** Yaw torku LiftDrag sürüklemesinden gelir, km ile birebir eşleşmez; F1-26'da yaw davranışı ayrıca gözlenir.

---
Faz 2 kararları (plan: `docs/plan/faz-2.md`)

## K14 – Gerilim: her hücre için ayrı kayıt, otomatik ölçekleme yok (2026-12-12)
**Durum:** Kabul
**Bağlam:** K5 ölçeklemeyi Faz 2'ye bırakmıştı. Seçenekler: (a) K5'i genişletip ω_max'ı KV·V ile çözümleme anında
ölçeklemek, (b) her (motor, pervane, hücre) için ölçülmüş ayrı kayıt.
**Karar:** (b). K5 aynen geçerli: `ItkiCifti.hucre` ölçüm hücresidir, farklı hücreli batarya `Katalog.coz`'da reddedilir.
Çözümleme anında ölçekleme yapılmaz.
**Gerekçe:** ω_max yük altında gerilimle doğrusal değil (motor direnci, ESC, akım sınırı); ω_max'taki %10 hata itki
oranında ~%20 hataya dönüşüp hover kapısı kararını çevirebilir. Üreticiler gerilim başına ayrı tablo yayımlıyor.
Üst hücrede akım/ısı sınırı aşılabilir; ölçekleme güvensiz kombinasyonu "uyumlu" gösterir.
**Sonuç:** Kayıt sayısı artar; aynı `motor_id`'li kayıtların kütle/KV/vida tutarlılığı testle korunur (F2-26).
Ölçekleme gerekirse ileride `tahmini` işaretli türetilmiş kayıt üreten ayrı bir araç olarak düşünülür (Faz 4 adayı).

## K15 – Şema 2.0: ItkiCifti genişletmesi (2026-12-12)
**Durum:** Kabul
**Karar:** `SEMA_SURUMU = "2.0"` (yalnız 2.0 kabul, 1.0 göç mesajıyla reddedilir). `ItkiCifti`: `motor_kv` eklenir;
`motor_vida_araligi_mm` float → list (motorun sunduğu desenler; uyum = şaseyle kesişim, tolerans 0.5 mm);
`tahmini: bool` alanı yerine `tahmini_alanlar: list[str]` (Sase ile aynı) ve `tahmini` salt-okunur özellik;
`uydurma: Uydurma | None` (ham tablo yolu, nokta sayısı, R², km yöntemi, km/kf, ölçüm voltajı, araç sürümü).
`uydurma` yoksa kf/km/ω_max tahmini işaretli olmak zorunda. `FrameDuzeni.HEXA_X` eklenir (K18).
`Sase` `kategori: sabit_kanat` kayıtlarını reddeder (K19). Faz 1 verisi F2-02'de göç ettirilir; Faz 1 tahmini F450
kayıtları el hesabı referans testi için `tests/veri/`'de dondurulur.
**Sonuç:** Ayrı `Motor` kaydı (normalizasyon) Faz 2'de yok; tekrar eden motor alanları tutarlılık testiyle korunur.

## K16 – Katsayı uydurma yöntemi ve ham tablo biçimi (2026-12-12)
**Durum:** Kabul
**Karar:**
- Ham CSV `veri/ham/<itki_id>.csv`, meta `veri/ham/<itki_id>.meta.yaml`. Değerler kaynaktaki birimle değiştirilmeden
  yazılır; birim sütun sonekinde (`itki_g|kgf|n|lbf|ozf`, `tork_nm|kgfcm|gcm|ozfin`, `rpm`). Zorunlu: `rpm` + tek itki
  sütunu; opsiyonel: `gaz_yuzde`, `voltaj_v`, `akim_a`, tork (boş hücre olabilir). Bilinmeyen sütun hata.
  Kaynak PDF/görseli depoya girmez. Dönüşümler yalnız `dronev/katsayi/birimler.py`'de.
- F = kf·ω² ve τ = km·ω² orijinden geçen en küçük karelerle; R² merkezli tanımla (1 − SS_res/SS_tot, SS_tot ortalamaya
  göre); eşik 0.98, CLI'dan gevşetilemez. En az 4 nokta, ω kapsamı ≥ 1.5×, gaz artarken rpm azalamaz, voltaj ortalaması
  hücreyle tutarlı ([3.0·n, 4.35·n] V), verilmişse üretici max itkisiyle ±%5.
- ω_max = tablodaki en yüksek ω (yük altında, %100 gaz). %100 gaz satırı yoksa `omega_max_rad_s` tahmini işaretlenir.
- Tork yoksa (veya < 4 dolu nokta): km = kf·(C_P/C_T)·D/(2π) (statik pervane katsayılarından türetilir);
  C_P/C_T meta'da kaynağıyla verilir, yoksa `VARSAYILAN_CP_CT = 0.40` (UIUC statik verisi mertebesi, F2-06'da kaynakla
  sabitlenir). Her iki durumda `"km"` `tahmini_alanlar`'a girer, `uydurma.km_yontemi = "oran"`.
- Çıkış kodu 6 (`KatsayiHatasi`) uydurma reddi içindir; biçim hataları 2.
**Sonuç:** Her ölçülmüş kayıt ham tablodan bayt bayt yeniden üretilebilir olmalı (F2-09); kayıt elle düzeltilmez,
ham tablo veya meta düzeltilip yeniden üretilir (CLAUDE.md "elle düzenlenmez" kuralının veri karşılığı).

## K17 – Uyum filtresi katmanları ve sıralama (2026-12-12)
**Durum:** Kabul (hedef hover gazı: Önerildi, F2-28 sonrası gözden geçirilir)
**Karar:** Aşamalar ucuzdan pahalıya: HUCRE → PERVANE → VIDA (saf veri, `dronev/sema/uyum_kurallari.py`, `Katalog.coz`
ile ortak) → GEOMETRI (pervane–pervane, pervane–gövde) → FIZIK (`fizik_hesapla(kati=False)`; hover kapısı, MTOW,
atalet, sıra, tork kontrollerinin hepsi geçmeli). Fizik içeren filtre `dronev/uyum/` paketinde; `sema` paketi `fizik`'i
içe aktarmaz (K9 yönü korunur). Sonuç sözleşmesi `UyumRaporu` (`sema/uyum_raporu.schema.json`).
Sıralama: geçenler `|hover_gazi − 0.50|` artan, eşitlikte itki/ağırlık azalan, sonra id. 0.50 ≈ itki/ağırlık 4,
kapının (0.25–0.70) ortasına yakın; `--hedef-gaz` ile değiştirilebilir. Geçen aday yoksa çıkış kodu 3.
**Sonuç:** Tek ölçütlü, açıklanabilir sıralama; çok ölçütlü puanlama (uçuş süresi, akım) Faz 2 dışı.

## K18 – Frame düzenleri: Faz 2'de hexa_x, octa/X8/H dışarıda (2026-12-12)
**Durum:** Kabul (hexa_x SITL teyidi F2-28)
**Karar:** Motor sırası `sabitler.FRAME_TANIMLARI` tablosundan gelir (frame_class, frame_type, motor_no → açı, yön;
açı önden saat yönünde, ArduPilot gösterimi). `motor_sirasi_kontrol` işaret yerine açıya bakar (±20°). Quad-X tablosu
K6 ile aynı. Hexa-X (FRAME_CLASS 2, TYPE 1): M1 90° CW, M2 −90° CCW, M3 −30° CW, M4 150° CCW, M5 30° CCW, M6 −150° CW
(ArduPilot wiki ile F2-17'de teyit; AP_MotorsMatrix GPL-3, yalnız referans). `ardupilot.parm.j2` FRAME_CLASS/TYPE'ı
tablodan alır.
**Gerekçe:** Hexa, motor sırası kodunu genelleştirmeye zorlar ve yeni fizik gerektirmez (düzlemsel). Düzlemsel octa
yalnız tablo satırı + veri ister, Faz 2'de veri ihtiyacı yok. X8 koaksiyel itki kaybı ve çakışma muafiyeti gibi
yeni fizik ister (Faz 3 sonrası, ayrı karar). H-frame farklı FRAME_TYPE ve yaw işareti ister; kapsam dışı.

## K19 – Sabit kanat Faz 2'ye alınmaz (2026-12-12)
**Durum:** Kabul
**Bağlam:** K11 sabit kanadı "Faz 2 sonrası" demişti; Faz 2 planında yeniden değerlendirildi.
**Karar:** Faz 2'de yok. Ayrı fizik (C_L/C_D, statik marj, tutunma hızı), ayrı şablon (kanat ve kumanda yüzeyi LiftDrag,
yüzey eklemleri, ArduPlane servo eşlemesi) ve ayrı güvenlik kapısı gerekir. CLAUDE.md'deki hover gazı kapısı sabit
kanatta anlamsız; kural değişikliği proje sahibinin onayını ister. `kategori: sabit_kanat` kayıtları Faz 2'de açık
mesajla reddedilir. Faz 3 sonunda `mimar` ayrı plan taslağı yazar.

## K20 – Veri kaynakları ve lisans kuralları (2026-12-12)
**Durum:** Kabul
**Karar:**
- Birincil: üreticinin yayımladığı itki test tabloları (gerilim başına), şase ve batarya üretici spesifikasyon sayfaları,
  kit belgeleri. Yardımcı: UIUC Propeller Data Site (akademik, atıfla; yalnız C_P/C_T), APC performans dosyaları
  (hesaplanmış, yalnız C_P/C_T yedeği). Kendi ölçümümüz "elle ölçüm".
- Yalnız sayısal ölçüm değerleri atıfla transkript edilir; PDF, görsel ve tablo düzeni depoya girmez.
- Her meta: `kaynak` (URL), `erisim_tarihi`, `lisans_notu`. İzinli alan adları `veri/KAYNAKLAR.md`'de; test, liste dışı
  kaynaklı kaydı reddeder.
- Kullanılmaz: eCalc vb. hesaplayıcı çıktıları, forum/video ölçümleri, kullanım koşulu veri yeniden kullanımını yasaklayan
  veya koşulu teyit edilmemiş kaynaklar (koşul teyit edilince bu karar yeni kayıtla genişletilir).
- Faz 2'de transkripsiyon elle veya yarı otomatiktir; site ayrıştırıcıları (adaptörler) Faz 4.

## K21 – lift_drag sürüklemesinin km'ye kalibrasyonu; MMM köprüsü koşullu (2026-12-12)
**Durum:** Önerildi (F2-24 yaw testiyle teyit)
**Bağlam:** K13 ile LiftDrag kanat alanı kf'ye kalibre edildi ama `cda = 0.10` sabit; hover'da (α ≈ a0) iki kanadın
tork/itki oranı τ/F = cp·cda/cla. F450'de cp ≈ 0.084 m ile τ/F ≈ 0.002 m çıkıyor; gerçek km/kf ≈ 0.016 m. Yaw otoritesi
~8 kat düşük modelleniyor. Faz 2'de ölçülmüş/kaynaklı km geldiği için bu fark artık kapatılabilir.
**Karar:** `cda = (km/kf)·cla/cp` ile kalibre edilir (F2-23); `PID_CMD_MAX ≥ 1.5·km·ω_max²` statik olarak denetlenir.
Sim yaw testi (F2-24) ölçülen oranı km/kf'nin ±%30'u içinde bulursa "Kabul" ve MMM köprüsü (Double→Actuators gz-sim
sistemi, K13) gerekmez; bulamazsa F2-25'te köprü Faz 3 sonrası iş olarak planlanır. F1-20 bu kararla kapanır.

## K22 – Faz 1'den devralınan işler (2026-12-12)
**Durum:** Kabul
**Karar:** F1-02 (CI) Faz 2'nin ilk işi F2-01 olur. F1-03 ve F1-24..F1-28 (sim ortamı, uçuş testleri, kapanış)
Faz 1'de kalır; Faz 2'nin Python kalemleri bunları beklemez, ancak Faz 2'nin sim kalemleri (F2-24, F2-28) ve
kapanışı F1-27'ye bağlıdır. F1-20 K21 ile kapanır.

## K23 – Birincil otopilot PX4 v1.18, ortam UTM ARM64 (2026-12-12)
**Durum:** Kabul (K1'in otopilot kısmını değiştirir)
**Bağlam:** sercan'ın çalışan ortamı: Apple Silicon + UTM Ubuntu 24.04 ARM64, Gazebo Harmonic 8.15, PX4 v1.18 SITL, ROS 2 Jazzy,
Micro XRCE-DDS. Copilot çalışmaları (SafeMAV-MCP) PX4 Offboard üzerine kurulu.
**Karar:** `DroneBuild.otopilot` varsayılanı `px4`. PX4 için motor modeli `gz-sim-multicopter-motor-model-system`: PX4 gz_bridge
`command/motor_speed` (gz.msgs.Actuators) yayınladığı için doküman yaklaşımı (b) doğrudan çalışır, K13 yalnız ArduPilot için geçerli kalır.
Çıktı: `model.sdf`, `model.config` ve `airframe/<id>_gz_<ad>` (CA_ROTOR* gövde FRD: PX = x, PY = −y; KM = ±km/kf;
SIM_GZ_EC_MAX = ω_max, EC_MIN = 0.15·ω_max; MPC_THR_HOVER = (ω_hover − ω_min)/(ω_max − ω_min)).
Airframe id verilmezse model adından kararlı 4900–4999 (PX4 gz örnekleri 4001–4099). Referans: PX4/PX4-gazebo-models x500 (BSD-3).
IMU sensörü PX4'te döndürülmez (ArduPilot'ta 180° roll).

## K24 – uav-sim'e kurulum: yalnız ekleme (2026-12-12)
**Durum:** Kabul
**Karar:** `dronev kur` modeli `Tools/simulation/gz/models/<ad>/`, airframe'i `build/px4_sitl_default/etc/init.d-posix/airframes/`
altına kopyalar; PX4 kaynakları ve CMakeLists değişmez, yeniden derleme gerekmez. Çalıştırma:
`PX4_GZ_SIM_RENDER_ENGINE=ogre PX4_SYS_AUTOSTART=<id> PX4_SIM_MODEL=gz_<ad> ./build/px4_sitl_default/bin/px4`.
Çakışan id, var olan hedef ve dronev dışı model durumunda durur (çıkış kodu 7). `make clean` sonrası tekrar `dronev kur`.

## K25 – Kapsam: model üretici + ajanlar (2026-12-12)
**Durum:** Kabul (sercan'ın seçimi)
**Karar:** drone-v, PX4 için Gazebo modeli üreten araç ve onu geliştiren ajanlardır. SafeMAV-MCP copilot, CBF-QP güvenlik
kalkanı, YOLO algılama ve VLM işleri uav-sim deposunda kalır. drone-v'nin ürettiği modeller copilot'un uçurduğu araç olabilir;
arayüz yalnızca PX4 model adı (`PX4_SIM_MODEL`) ve airframe id'sidir.

## K26 – Mesh'ten gövde ataleti: şekil mesh'ten, kütle veriden (2026-12-12)
**Durum:** Kabul (sercan teknik kararları Claude'a bıraktı)
**Bağlam:** Araştırma 2 (`docs/arastirma/3d-sdf-donusum.md`). Faz 1'de gövde ataleti kutu yaklaşımıyla hesaplanıyor;
mesh ajanı tanımı "mesh kütle/atalet kaynağı değildir" diyordu.
**Karar:**
- Kütle her zaman veritabanından (datasheet veya tartım) gelir; mesh kütle kaynağı değildir.
- Watertight bir gövde mesh'i varsa boş şasenin atalet tensörü ve ağırlık merkezi, homojen yoğunluk
  (`yogunluk = bos_kutle_kg / hacim`) ile mesh'ten hesaplanıp `Sase.atalet_3x3` alanına yazılır ve `tahmini_alanlar`
  listesine `atalet_3x3` eklenir. Motor, batarya ve aviyonik (160 g) fizik modülünde noktasal kütle olarak eklenmeye devam eder.
- Mesh watertight değilse ve onarılamıyorsa Faz 1 kutu yaklaşımı kullanılır.
- Gazebo'nun `<inertial auto="true">` özelliği kullanılmaz; sayılar SDF'ye açık yazılır (test edilebilirlik).
- Giriş yolları: X500 için PX4'ün BSD-3 mesh'i referansla, F450 için parametrik üretilen mesh, kullanıcı CAD'i için tam boru hattı.
**Uygulama (`dronev/mesh/`):** 3D model yalnız görsel (`meshes/<sase_id>.dae`) ve çarpışma kutusu boyutu için kullanılır. Mesh su geçirmezse
homojen yoğunlukla (yoğunluk = `bos_kutle_kg` / hacim) boş şase ataleti hesaplanır ve `dronev mesh <sase_id>` bunu
**öneri** olarak yazar; veri kaydına (`Sase.atalet_3x3`) alınırsa `tahmini_alanlar`'a `atalet_3x3` eklenir. Üretim
sırasında mesh'ten atalet otomatik alınmaz (veri depoda, sonuç tekrarlanabilir). Lisanslı CAD'i olmayan şaseler
(F450) için görsel mesh şase ölçülerinden parametrik üretilir. Çarpışma varsayılanı kutu; CoACD isteğe bağlı (sonraki iş).
Hat: oku (trimesh; STEP için cascadio) → onar → `olcek_carpani` (SDF `<scale>`, ör. PX4 VTOL 0.001) → birim
(belirtilmezse dingil mesafesine en yakın m/cm/mm/inç) → yukarı ekseni +Z → orijin (yatay merkez, üst yüz = hardpoint
düzlemi) → ileri yön (belirtilmezse 0/90/180/270° içinden hardpoint'lere en yakın) → sadeleştirme (≤10k) → .dae.
PyMeshLab (GPL) kullanılmaz.

## K27 – Hover kapısı PX4 x500 referansını reddediyor (2026-12-12)
**Durum:** Kapandı (K28)
**Bağlam:** PX4 x500 sabitleriyle (kf 8.54858e-06, ω_max 1000 rad/s, ≈2.06 kg) itki_orani ≈ 0.59, hover_gazi = √0.59 ≈ 0.77.
K4 kapısı (hover_gazi ≤ 0.70) PX4'ün kendi referans modelini reddeder; itki_orani'na uygulansaydı geçerdi.
**Seçenekler:** (a) K4 aynen kalsın (x500 sınırda sayılır); (b) kapı itki_orani'na uygulansın (doküman ifadesine daha yakın).

## K28 – Hover kapısı itki oranına uygulanır (2026-12-12)
**Durum:** Kabul (K4'ü değiştirir; sercan teknik kararları Claude'a bıraktı, K27'deki önerilen seçenek)
**Karar:** Kapı `itki_orani = (m·g/n) / (kf·ω_max²)` üzerinden: 0.25 ≤ itki_orani ≤ 0.70. `hover_gazi = √itki_orani`
(rotor hızı oranı) raporlanmaya ve PX4 MPC_THR_HOVER tahmininde kullanılmaya devam eder. Gerekçe: doküman "itki oranı"
diyor ve PX4'ün test edilmiş x500 modeli (itki_orani ≈ 0.59) geçmeli; testle sabitlendi. F450 3S: 0.294, geçer.

## K29 – Otonom orkestratör: varsayılan "bütün modeller" (2026-12-12)
**Durum:** Kabul (sercan: "bütün modeller için yapmasını istiyorum")
**Karar:** Giriş noktası Claude Code'da `/dronev` komutudur (`.claude/commands/dronev.md`). Argümansız çalışınca
toplu moddadır: seçili kaynaklarda şase ürünlerini keşfeder, `veri/kuyruk.json` kuyruğuna ekler, her ürün için
kesif → sase_kutlesi → itki → mesh → fizik → paket → kur → ucus_testi adımlarını yürütür. Hangi adımın sırada olduğunu
LLM değil `dronev durum --json` (deterministik, depodaki dosyalardan) söyler; böylece her çalıştırma kaldığı yerden devam
eder. Toplu modda insan soruları (tahmini kütle, belirsiz lisans, uçuş testi onayı) bloklamaz: tahminle/parametrik
görselle devam edilir, `insan_incelemesi` listesine düşer. İki denemede ilerlemeyen veya hata veren ürün
`atlandi` işaretlenip geçilir. `/dronev <ürün>` tek hedef modu olarak kalır. Alt ajanlar alt ajan çağıramadığı için
orkestrasyonu ana oturum yapar.

## K30 – Şase keşif ve katalog modülü (2026-12-12)
**Durum:** Kabul (sercan: "bunu framework yapacak", "bütün modeller için")
**Karar:** Keşif `dronev/kesif/` modülüdür (`dronev kesfet`, katalog ajanı). Kaynaklar yalnız
`veri/katalog/kaynaklar.json` izinli listesidir (üretici 3 > doküman/açık depo 2 > bayi 1 önceliği); toplu modda
adaylar tohum listesi, Shopify `products.json` ve HTML mağaza katalogları ile (anahtar varsa) Brave/SearXNG
aramasından gelir, durum `veri/kuyruk.json`dadır. Ölçüler kural tabanlı desenlerle, alıntı ve kaynakla çıkarılır;
LLM sayı üretmez (ağ yoksa ajan yalnız sayfa metnini `--metin` ile verir). 3D model yalnız `uygun`/`kosullu`
lisansla seçilir, `belirsiz` ve NC/ND/Standard/GrabCAD kullanılmaz. Model yoksa ölçüden parametrik gövde. Ölçülmeyen
alanlar kurallı tahminle doldurulup `tahmini_alanlar`a yazılır. İnsan kararı `karar_noktalari` ile yapısal döner:
`engel` (hexa/octo, dingil yok) kataloğa yazdırmaz, `soru` bloklamaz. Mevcut `veri/saseler` kaydı ezilmez, taslak
`veri/katalog/taslaklar/`a yazılır. Ayrıntı: `docs/plan/katalog.md`.

## K31 – SDF sensörlerine gürültü zorunlu (2026-12-12)
İlk PX4 SITL uçuşunda gürültüsüz IMU/baro/mag değerleri PX4 sensör doğrulayıcısında `STALE` sayıldı ve EKF2 başlamadı.
Şablon her otopilot için IMU, barometre ve manyetometreye Gauss gürültüsü ekler; değerler PX4-gazebo-models x500_base
(BSD-3-Clause) ile aynıdır. PX4 hedefinde IMU 250 Hz (x500 ile aynı), ArduPilot'ta 1000 Hz. Testle sabitlendi.

## K32 – Hexa ve octo düzenleri (2026-12-12)
**Durum:** Kabul (sercan: "devam et"; F550, Tarot 680PRO/690 işlenebilsin)
**Karar:** `frame_duzeni` artık quad_x, quad_plus, hexa_x, hexa_plus, octo_x, octo_plus. Motor sırası ve dönüş yönleri
ArduPilot AP_MotorsMatrix tablosundan (`sabitler.DUZENLER`, açı burundan saat yönünde); motor sırası kontrolü ±15°
açı toleransıyla bu tabloya bakar. PX4 tarafında CA_ROTOR_COUNT/CA_ROTORn konumdan üretildiği için ek ayar yok,
airframe `@type` Hexarotor/Octorotor olur; ArduPilot için FRAME_CLASS 1/2/3, FRAME_TYPE X=1, +=0. Keşifte 6/8 motorlu
ürün varsayılan olarak X düzeniyle alınır ve `frame_duzeni` tahmini işaretlenir (+ düzen sayfada açıkça yazmıyorsa).
Desteklenmeyen motor sayısı (3, 12 vb.) yine engeldir.

## K33 – Mesh düşey hizalaması montaj yüzeyinden (2026-12-12)
**Durum:** Kabul (X500 mesh kayması düzeltmesi)
**Bağlam:** K26 hattı mesh'in en üst noktasını hardpoint düzlemine oturtuyordu. PX4 x500 mesh'inde orta üst plaka/GPS
bölümü motor montaj yüzeyinden 2.6 cm yüksekte; motorlar 2.7 cm aşağıda kalıyordu.
**Karar:** Yaw seçildikten sonra her hardpoint'in 2 cm yatay çevresindeki mesh yüzeyinin tepesi bulunur, medyanı
hardpoint düzlemine oturtulur (bir hardpoint'in yakınında yüzey yoksa eski kural kalır; elle `ofset_m` verilmişse
dokunulmaz). X500: sapma 2.7 cm → 0.2 cm. Açık kenarlı CAD'de sadeleştirme birkaç geçiş yapar (X500 216k → 14k üçgen;
10k hedefi açık kenarlar korunduğu için tam tutmuyor, uyarı olarak raporlanır).

## K34 – Katsayı uydurma, itki seçimi ve ilk tam tarama (2026-12-12)
**Durum:** Kabul
**Karar:**
- `dronev katsayi veri/ham/<id>.json` üretici tablosundan kf (F = kf·ω², orijinden en küçük kareler, R² ≥ 0.98),
  km (≥4 tork noktası varsa tork tablosundan, yoksa K16 oranı) ve ω_max (tablodaki en yüksek rpm) çıkarır. K16'daki
  CSV + YAML yerine tek JSON (meta + satırlar) kullanılır: ek bağımlılık yok, ajan tek dosya yazar. ω kapsamı eşiği
  1.5× → 1.4× (üretici tabloları %50 gazdan başlıyor: T-Motor MN4014 1.49×). `tests/test_sema.py` her kaydın ham
  tablodan bayt bayt yeniden üretildiğini denetler.
- Otomatik parça seçimi (`dronev olustur`, orkestratör) itki oranı 0.45'e en yakını seçer; yalnız tahmine dayanan
  (`kaynak` "tahmini" ile başlayan) itki kaydı 0.1 ceza alır, böylece datasheet'li kayıt tercih edilir.
- İlk tam tarama: bu bulut konteyneri mağaza sitelerine erişemediği için (proxy 403) ürün sayfaları katalog
  ajanlarınca WebFetch ile okundu, özellik metinleri `veri/katalog/sayfalar/` altına kaynak URL'siyle kondu ve
  `dronev kesfet --metin` ile işlendi (değerleri ayrıştırıcı çıkarır, ajan yorumlamaz). Ajanların bulduğu ayrıştırıcı
  hataları (±'lı kütle, "weighing", tireli "all-up-weight", "battery excluded" MTOW değil, "Full Weight" boş kütle değil,
  `5" Plastic Props`, "10" will not fit") düzeltildi ve testlendi.
- Kodun bilemeyeceği veri uyarıları (ör. S900 kütlesi yalnız merkez gövde, EDU kütlesi motorlar dahil)
  `veri/katalog/toplu-rapor-notlari.json`a yazılır; `dronev rapor` bunları `docs/toplu-rapor.md`ye taşır.

## K35 – Aşama 1 araştırması: CAD kaynak kaydı, hardpoint z tanımı, itki ayrıştırıcıları (2026-12-12)
**Durum:** Kabul (sercan: önce gövde modelleri dokümandaki Aşama 1'e göre araştırılacak)
**Karar:**
- Her şasenin bütün 3D model/çizim adayları `veri/katalog/cad/<id>.json`a lisans kararıyla (kullanilabilir / olcu_referansi /
  uygun_degil) ve erişim durumuyla yazılır; `hardpoint_kaynagi` cad_olcum | cizim | dingilden_turetildi | bulunamadi,
  `cad_yok` işaretli. Lisanssız/belirsiz CAD yalnız ölçü referansıdır: dosya depoya girmez, ölçülen koordinat girer.
- Hardpoint z = motor montaj yüzeyi (mesh hattıyla aynı); orijin gövde plaka yığınının orta düzlemi. Motor üstü ayrıca
  `olcumler.motor_ust_z_m` olarak tutulur.
- İtki verisi kaynak başına özel ayrıştırıcıyla (`dronev/itki_kaynak/`: tmotor HTML, hobbywing PDF, sunnysky HTML, uiuc, apc)
  `veri/ham/` biçimine çevrilir; ham sayfalar `veri/ham/kaynak/` altında saklanır.
- Tork tablosu yoksa km için C_P/C_T çapa bağlı: ≤11" 0.40, 12–16" 0.31, ≥17" 0.30 (UIUC ölçümü + APC; K16'yı günceller).
**Sonuç:** 22 şase, 171 aday kaynak; 6 şasede CAD ölçümlü hardpoint; 38 datasheet'li motor-pervane ikilisi (15 torklu).
Rapor: `docs/arastirma/govde-modelleri.md`.

## K36 – v0.3/v0.4 inceleme bulgularından fizik tutarlılık düzeltmeleri (2026-12-19)
**Durum:** Kabul (sercan: "frameworkü düzenlemeye devam edelim", kurulum ve değişiklik izni)
**Bağlam:** Codex v0.3 paketi ve Claude v0.4 bağımsız incelemesi (proje dosyaları `INCELEME_v0.4.md`) drone-v'den ayrı bir
"veri katmanı" çerçevesi tarif ediyordu. Ayrı ikinci bir framework yazmak yerine bulgular drone-v'ye taşınıyor.
Eşleme ve kalan işler: `docs/arastirma/v03-v04-inceleme.md`.
**Karar:**
- Atalet: mevcut köşegen üçgen testine ek olarak `atalet_asal_ucgen` kontrolü. İkinci moment S_C = tr(I)/2·E − I yarı-pozitif
  tanımlı olmalı (asal momentlerde üçgen eşitsizliği). Köşegen testi döndürülmüş eksenlerde fiziksel olmayan tensörü kaçırıyordu
  (ör. asal (1,1,3), x etrafında 45° → köşegen (1,2,2)). Kaynak: Wensing, Kim, Slotine 2017.
- PX4 airframe: `CA_ROTORn_PX/PY/PZ` artık ağırlık merkezine göre FRD (PX4 v1.18 `control_allocator/module.yaml`:
  "relative to center of gravity"). Önceden base_link orijinine göreydi; simetrik şaselerde PX/PY değişmez, PZ yeni yazılıyor.
- Katsayı: tork kısmi ölçülmüşse `momentConstant = km/kf` oranı yalnız itki ve torkun birlikte bulunduğu satırlardan
  (km = kf_tüm · km_ortak / kf_ortak). Mevcut 15 torklu tabloda tork her satırda var; kayıtlar değişmedi (test_sema bayt kontrolü).
**Sonuç:** 267 test geçiyor (+4), mevcut veri kayıtları bayt bayt aynı. Yeni airframe'lerde PZ satırı var; mevcut kurulu
modeller `dronev kur --uzerine-yaz` ile yenilenmedikçe değişmez.

## K37 – Katsayı uydurmasında artık denetimi (2026-12-19)
**Durum:** Kabul
**Bağlam:** Kabul yalnız R² ≥ 0.98 idi. v0.3 denetimi (Tyto rwm) R² yüksekken düşük devirde itkinin ~2.7 kat fazla tahmin
edildiğini gösterdi; orijinden OLS ω⁴ ağırlıkla yüksek devirleri kayırır.
**Karar:** `uydur` raporuna `denetim` eklenir: satır artıkları (ölçüm − tahmin), MAE, RMSE, yanlılık, en kötü nokta ve ω'ya göre
sıralı üç eşit dilimde (alt/orta/üst) yanlılık, RMSE ve ortalama göreli hata. Ortalama göreli hatası %10'u aşan dilim uyarıdır
(red değil; kayıtlar değişmez). `dronev katsayi-denetim` bütün ham tabloları `docs/itki-fit-denetimi.md`ye yazar.
**Sonuç:** 38 kayıttan 4'ü alt dilimde −10…−18 % (model fazla itki tahmin ediyor): hobbywing xrotor3110, tmotor F90,
FPV2810, FPV3110. Bunların hiçbiri şu anki toplu raporda seçili değil. Seçilirse hover ω'nın alt dilime düşüp düşmediği kontrol edilmeli.

## K38 – PX4 itki eğrisi THR_MDL_FAC (2026-12-19)
**Durum:** Kabul, varsayılan açık (F450 3S ve X500 V2 SITL ile doğrulandı)
**Bağlam:** gz_bridge normalize çıktı x'i ω = ω_min + x(ω_max − ω_min) ile doğrusal eşler (SIM_GZ_EC_MIN/MAX), MulticopterMotorModel
itkiyi ω² ile üretir. PX4 THR_MDL_FAC=0 iken itkiyi x ile doğrusal sanar; kontrol kazancı gazla değişir. PX4 v1.18
`mixer_module/functions/FunctionMotors.hpp`: bağıl itki = f·x² + (1−f)·x. PX4'ün x500 airframe'i bu parametreyi yazmıyor.
**Karar:** f, r(x) = (c + (1−c)x)², c = ω_min/ω_max için [0,1] aralığında en küçük kareler ile hesaplanır (c=0.15 → 0.666, model
hatası ≤ c²). Airframe'de öneri her zaman yorum satırıdır. `drone_build.px4_itki_egrisi: true` ise `THR_MDL_FAC` yazılır ve
`MPC_THR_HOVER` itki uzayına çevrilir (f·u² + (1−f)·u). Varsayılan kapalı, çünkü uçuşla doğrulanmış mevcut davranışı değiştirir.
**Doğrulama planı:** VM'de F450 için kapalı/açık iki paket: hover tahmini (MPC_THR_HOVER ile PX4 hover estimator farkı), 1 m adım
cevabı aşımı, düşük ve yüksek gazda roll/pitch salınımı. İyileşme görülürse varsayılan açılır.

## K39 – Paket manifesti ve atomik yazım (2026-12-19)
**Durum:** Kabul
**Karar:** `paket_yaz` önce aynı klasörde gizli geçici dizine yazar, SDF'i doğrular, `dronev_manifest.json` ekler (her dosyanın
sha256 ve boyutu, dronev sürümü, build/şase/itki/batarya kayıtlarının kanonik JSON sha256'sı), sonra tek `os.replace` ile yerine
koyar. Hata olursa eski paket aynen kalır, geçici dizin silinir. `dronev paket-dogrula <dizin>` değişmiş, eksik ve fazla dosyayı
bulur. `dronev kur` manifestle uyuşmayan paketi kurmaz (CLAUDE.md "üretilen SDF elle düzenlenmez" kuralının denetimi); manifest
PX4 ağacına kopyalanmaz.

## K40 – RPM dayanağı (2026-12-19)
**Durum:** Kabul
**Bağlam:** Üretici tabloları devrin mekanik takometreden mi ESC elektriksel devrinden mi geldiğini söylemiyor. 2 kat hata kf ve
km'yi 4 kat değiştirir, oranı değiştirmez (v0.3 ADR-037).
**Karar:** Ham tabloda isteğe bağlı `rpm_dayanagi`: `mekanik_olcum` | `uretici_beyani` | `bilinmiyor` (varsayılan). Geçersiz değer
reddedilir. Değer denetim raporunda ve tabloda görünür; itki kayıtları değişmez. Teyit kaynağı bulunan tablolar güncellenir.

## K41 – Hover devrinin ölçülen tablo aralığına göre denetimi (2026-12-19)
**Durum:** Kabul
**Karar:** `ItkiCifti.omega_min_olculmus_rad_s` (isteğe bağlı) `dronev katsayi` tarafından tablonun en düşük devrinden yazılır;
38 itki kaydı ham tablolardan yeniden üretildi (yalnız bu alan eklendi). Fizik sonucunda hover ω bu değerin altındaysa
dışdeğerleme uyarısı verilir (kapı değil). Ham tablosu olmayan tahmini kayıtlarda alan boştur.
**Sonuç:** Toplu rapordaki 19 seçimin hiçbiri tablonun altında hover etmiyor; hepsi yeni atalet kontrolünden (K36) de geçiyor.

**SITL sonucu (2026-12-19, sercan'ın VM'i: Ubuntu 24.04 ARM64, PX4 v1.18, Gazebo Harmonic, F450 3S, her ayar n=1):**
- Hover ve 1 m adım: fark yok (hover tahmini/MPC_THR_HOVER farkı −0.05 % / −0.09 %, aşım 0.5 / 0.8 %, aynı fiziksel devir 433.9 rad/s).
- Dinamik uçuş (8 m tırmanış/iniş, yükseltilmiş hız/ivme sınırları), PX4'ün varsaydığı itki oranı ile gövde ivmesinden ölçülen oran:
  doğrusal eğim 1.418 → 0.971 (ideal 1), RMS fark 0.054 → 0.007; yüksek gazda kazanç hatası +56…+70 % → ±1 %.
  z takip RMS/maks 7.6/38 cm → 4.1/18 cm, vz 0.133/0.81 → 0.043/0.24 m/s. Kapalı ayardaki sapma (0.15+0.85x)² modelinin
  öngörüsüyle örtüşüyor (öngörülen 1.506 ve 0.351, ölçülen 1.532 ve 0.359). Tırmanışta açısal hız RMS'i 2.5 → 3.1 °/s (küçük artış).
- X500 V2 teyidi (AIR2213 1000KV + 4S 10000 mAh, 1.909 kg, dinamik uçuş, GUI açık): eğim 1.511 → 0.966, RMS fark 0.059 → 0.008;
  yüksek gazda kazanç hatası +67…+87 % → ±1.5 %; z takip RMS/maks 8.2/45 → 3.9/19 cm; vz 0.147/0.96 → 0.045/0.26 m/s; tırmanışta açısal
  hız RMS 3.56 → 2.70 °/s; doyum yok (tepe 790/918 rad/s); RTF ort./min. 0.98/0.86.
- Karar: `px4_itki_egrisi` varsayılanı true. Sınırlar: her ayarda n=1; itki katsayıları tahmini olduğundan test PX4–simülasyon
  tutarlılığını doğrular, gerçek motor fiziğini değil.

## K42 – Alan bazlı köken, şema 1.1 (2026-12-19)
**Durum:** Kabul
**Bağlam:** Proje kuralı ölçülen, beyan edilen, hesaplanan, tahmin edilen ve bilinmeyen verinin ayrılmasını istiyor. 1.0'da
şasede yalnız `tahmini_alanlar` listesi, itki çiftinde kayıt düzeyinde `tahmini: true` vardı (40 kaydın 40'ı true); bir
değerin üretici beyanı mı, tablodan uydurma mı, varsayım mı olduğu görünmüyordu (v0.3 ilkesi: provenance alan düzeyinde).
**Karar:**
- `Koken` = `olculmus` (bu projede ölçüldü) | `beyan` (üretici/kaynak değeri, yalnız birim dönüşümü) | `hesap` (açık bir
  yöntemle türetildi: eğri uydurma, geometri) | `tahmin` (varsayım, aktarma, mertebe). Bilinmeyen değer None kalır, kökeni yazılmaz.
- `Sase`, `ItkiCifti`, `BataryaProfili` → `koken: {alan: Koken}`. Her sınıfın `KOKEN_ZORUNLU` listesindeki dolu her fiziksel alan
  için köken zorunlu; bilinmeyen alan adı reddedilir. Anahtar alt alan olabilir (`hardpointler.z`), en özel eşleşme geçerli.
  `tahmini_alanlar` (ve itki çiftinde `tahmini`) artık türetilmiş özellik; okuyan kod değişmedi.
  `ItkiCifti.tahmini` faz-2 §3.1'deki tanımla: kf, km veya ω_max'tan biri tahminse true (40 kaydın 25'i).
- `SEMA_SURUMU = "1.1"`. 1.0 kayıt okunurken göç eder (eski build/parça dosyaları çalışmaya devam eder), yazılan her kayıt 1.1.
  Göç kesinlik uydurmaz: şasede `tahmini_alanlar` → tahmin, `payload_mount` → tahmin (hiçbir kaynakta yok), dingilden türeyen
  `hardpointler`, `govde_yaricap_m`, `carpisma_kutusu_m` → hesap, kalanı beyan (1.0'da "listede değil = kaynaktan" anlamındaydı);
  kaynağı "tahmini" ile başlayan kayıt ve ayrıntısız `tahmini: true` itki kaydı → bütün alanlar tahmin.
- `dronev katsayi` kökeni tablodan yazar: devir, pervane ve parça ölçüleri beyan; kf, tork tablosu varsa km hesap, yoksa km
  tahmin; ESC kütlesi ve zaman sabitleri tahmin; ham tablonun `tahmini_alanlar`ı tahmin. 38 kayıt ham tablolardan yeniden
  üretildi (fark yalnız `tahmini` → `koken`); `tmotor_mn3508` el kaydının kökeni kaynak metnine göre elle yazıldı.
- `dronev katalog-goc` (yerinde, tekrar çalıştırmak güvenli) ve `dronev koken-ozeti` → `docs/katalog/koken-ozeti.md`.
  Fizik sonucu şase, itki ve batarya için tahmin alanlarını ayrı ayrı uyarır.
**Sonuç:** Kataloğun 766 zorunlu fiziksel alanından 0'ı ölçülmüş, 266'sı (%35) beyan, 93'ü (%12) hesap, 407'si (%53) tahmin.
Veri toplama önceliği bu tablodan okunur. JSON Schema'da köken tamlığı ifade edilemez; denetim Pydantic doğrulayıcısında.
**İlişki:** faz-2 §3.1'deki `tahmini_alanlar: list` önerisinin yerini alır; ayrı motor/pervane/ESC kayıtları (şema 2.0) sonraki adım.

## K43 – Motor kataloğu (2026-12-19)
**Durum:** Kabul
**Bağlam:** Motor kütlesi ve vida aralığı her itki çiftinde tekrar ediyordu; aynı motorun iki çiftte farklı değerle görünmesini
hiçbir şey engellemiyordu. faz-2 §3.1 ayrı parça kayıtlarını öngörüyordu.
**Karar:**
- `Motor` kaydı (`veri/motorlar`, şema 1.1): `uretici`, `kv` (id'den; yoksa None), `kutle_kg`, `vida_araligi_mm` (liste),
  `kaynak`, alan bazlı `koken` (K42). `dronev motor-katalogu` kayıtları itki çiftlerinden üretir; aynı motor iki çiftte
  çelişirse üretim durur, iki çift farklı kökenle aynı değeri veriyorsa daha kesin köken kalır.
- `Katalog.yukle` her çiftin motorunun katalogda olduğunu ve kütle/vida aralığının motor kaydıyla aynı olduğunu denetler.
  `Katalog.motor(id)` eklendi. 39 motor üretildi; 40 çift tutarlı.
- Pervane ve ESC için ayrı kayıt şimdilik açılmadı: 38 çiftin 37'sinde pervane kütlesi, 40'ının 40'ında ESC kütlesi tahmin;
  ayrı kayıt bilgi eklemez, yalnız tahmini çoğaltır. Ölçülmüş ya da beyan edilmiş pervane/ESC verisi geldiğinde aynı
  desenle (`veri/pervaneler`, `veri/escler`) eklenir. Pervane aerodinamiği zaten çifte özgüdür (kf/km çiftten ölçülür).

## K44 – 3S/4S itki verisi, köken tabanlı seçim cezası, pervane alt sınırı (2026-12-19)
**Durum:** Kabul (alt madde "küçük şaseler" açık soru)
**Bağlam:** Katalogda 40 itki çiftinin yalnız 10'u 3S/4S idi. Kaydedilmiş SunnySky ve T-Motor sayfalarında ayrıştırılmış ama
seçilmemiş 100'den fazla 4S tablo vardı (yeni sayfa indirilmedi).
**Karar:**
- Katalogda olmayan motorlardan, nominal voltajlı, ≥5 noktalı, K37 dilim uyarısı vermeyen ve motor başına en çok noktalı
  13 çift eklendi (SunnySky 12, T-Motor MN5006 1, ayrıştırıcı `SECILENLER`). 3S/4S: 10 → 23 çift, motor 39 → 52.
  SunnySky tablolarında tork yok: km K16 oranıyla (tahmin).
- `secim_puani` cezası alan kökeninden: kf tahminse 0.1 (K34 ile aynı), km ve ω_max'ın her biri tahminse 0.02. Eskiden
  yalnız kaynağı "tahmini" ile başlayan kayıt cezalanıyordu; tork ölçümü olmayan elle kayıt ölçümlü kayıtla eşit sayılıyordu.
- Otomatik seçimde pervane çapı ≥ 0.6 × `max_pervane_inc` (`MIN_PERVANE_ORANI`). Yeni 5" FPV çiftleri 10"lik X500'ün üst
  sınırına uyduğu için seçiliyordu. Açıkça verilen `--itki` bu sınıra tabi değil.
- Toplu seçimde değişen şaseler: ZD680, ZD550, XS690, S500 (Readytosky), Tarot 690. Hepsi tork ölçümlü T-Motor MN2806
  çiftlerine geçti (km hesap). F450 ve X500 seçimi aynı.
**Açık soru (sercan):** F330, QAV250 ve Chimera7 hâlâ seçimsiz. Uyumlu 3S/4S/6S FPV çiftlerinin hepsinde hover itki oranı
0.11–0.21; K28 alt sınırı %25. Yarış/FPV gövdeleri doğaları gereği bu aralıkta. Ya K28 bu sınıf için gevşetilir, ya bu
gövdeler kapsam dışı sayılır, ya da F330 için 8" düşük KV (2212 sınıfı, 3S) tablo verisi eklenir (yalnız sonuncusu veri işi).

## K45 – F330/F450 sınıfı 3S veri; küçük FPV gövdeleri kapsam dışı (2026-12-19)
**Durum:** Kabul (sercan K44 açık sorusunda "F330 verisi ekle, FPV dışı" seçeneğini onayladı)
**Karar:**
- K28 hover kapısı değişmedi. QAV250 ve Chimera7 (yarış/FPV) seçimsiz kalır; katalogda veri olarak durur.
- SunnySky X serisi sayfaları (rcsunnysky.com x-fixedwingseries 38, 44, 53; erişim 2026-12-19) kaydedildi. Bu sayfalar
  pervaneyi ayraçsız 4 haneli kodla yazar ("APC8038", "EOLO 1038"); ayrıştırıcıya kural eklendi: "1" ile başlayan kod iki
  haneli çap (10–19"), diğerleri d.d çap, son iki hane d.d adım.
- 9 çift eklendi: X2212 800/980/1250/1400KV, X2216-III 880/950/1250KV, X2220 980KV; 3S 8" ve 9", 4S 9". Tork yok, km K16 oranı.
  3S/4S çift 23 → 32, motor 52 → 60.
- Sonuç: F330 seçim alıyor (X2216-III 1250KV + APC 8×6, 3S 5000 mAh, itki oranı 0.30). S500 V2 ve X500 V2 seçimi
  X2212 800KV + 9×4.5 4S'ye geçti (oran 0.45–0.46). X500 SITL testleri (K38) AIR2213 ile yapılmıştı; o paket elle `--itki`
  ile yeniden üretilebilir.
- APC 8×6 ve 9×6 sabit kanat (E) pervaneleri; itki tabloları gerçek ölçüm ama çok rotorlu kullanımda adım yüksek. Seçim
  ölçütü bunu bilmez; pervane kaydı geldiğinde (K43) `tur` alanıyla ayrılabilir.
- Ayrıştırılamayan sayfalar: A serisi 1114 ve X serisi 54 (tablo düzeni farklı), atlandı.

## K46 – F450 gerçek gövde mesh'i ve işlenmiş mesh önbelleği (2026-12-19)
**Durum:** Kabul
**Karar:**
- `dji_f450.mesh` = Open-UAV/sitl_gazebo `f450.dae` (MIT, sha256 53476ff4…; CAD değerlendirmesi 2026-12-12'de
  "kullanilabilir"). Mesh hattı: 175 117 → 12 851 üçgen, burun +X, hardpoint'ler mesh motor merkezleriyle 3.4 mm içinde
  (ölçek ve konum doğrulaması), montaj yüzeyi +0.7 cm. Mesh su geçirmez değil: atalet parametrik kalır (K26).
- Çarpışma kutusu mesh sınır kutusundan: 0.32×0.32×0.08 (tahmin) → 0.360×0.360×0.151 m (hesap).
- Mesh hattı paket başına ~8 s sürüyordu ve F450 testlerin çoğunda kullanılıyor (test süresi 5 s → 97 s). İşlenmiş mesh
  önbelleğe alındı: anahtar = kaynak dosya sha256 + şase kaydının tamamı + `dronev/mesh/*.py` kaynak kodu. Kod veya
  kayıt değişince önbellek kendiliğinden geçersiz. Paket çıktısı bayt bayt aynı (test).
- Üçgen sayısı 10 000 sınırının üstünde kalıyor (`max_ucgen` 8000 de 12 851 verdi; sadeleştirme bileşen sayısında
  doyuyor). VirGL RTF etkisi SITL'de ölçülecek.
- Diğer gövdeler: Tarot 650 Sport için ctu-mrs parçalı DAE (BSD-3) kullanılabilir ama parçaların birleştirilmesi gerekiyor;
  ayrı iş. Kütlesi tahmini 4 şase için izinli kaynaklarda yeni kütle bulunamadı (S500 V2: Holybro yalnız ARF kit kütlesi
  782 g veriyor, motor/ESC/pervane dahil; çıplak şase için üst sınır).

## K47 – Yeni katalogla SITL kabul uçuşu (2026-12-19)
**Durum:** Kabul
Sercan'ın VM'i (PX4 v1.18, Gazebo Harmonic, GUI açık), `katalog-mesh` dalı, otomatik seçim, THR_MDL_FAC 0.666, her model n=1.
Profil: 2.5 m kalkış, 30 s hover, +1 m adım, 20 s, iniş.

| Ölçüt | f450_mesh | f330 | x500_x2212 |
|---|---|---|---|
| Seçim | MN2212 V2 920KV + 9545, 3S 3300 | X2216-III 1250KV + APC 8×6, 3S 5000 | X2212 800KV + 9×4.5, 4S 5000 |
| Kütle / itki-ağırlık | 1.092 kg / 2.18 | 1.117 kg / 3.35 | 1.624 kg / 2.21 |
| MPC_THR_HOVER → PX4 tahmini | 0.4634 → 0.4625 | 0.3004 → 0.2997 | 0.4563 → 0.4563 |
| Hover z std / yatay maks kayma | 7.9 mm / 4.6 cm | 8.4 mm / 6.3 cm | 7.1 mm / 4.6 cm |
| Roll / pitch RMS | 0.15° / 0.09° | 0.13° / 0.15° | 0.14° / 0.12° |
| 1 m adım: aşma / yerleşme (±5 cm) | %2.3 / 5.8 s | %1.4 / 6.2 s | %1.9 / 6.4 s |
| RTF ort. / min. | 0.97 / 0.87 | 0.99 / 0.89 | 0.97 / 0.84 |

Üretilen hover gazı PX4'ün uçuşta öğrendiği değerle %0.25 içinde: kütle ve itki verisi kendi içinde tutarlı (gerçek motor
fiziği değil; katsayılar üretici tablosu ve tahmin). F450 mesh'i GUI'de +X hizalı, motorlar kol uçlarında, ayaklar zeminde;
yandan bakışta mesh parçalı/delikli görünüyor (kapalı hacim değil veya normaller; açık görsel kalite konusu).

## K48 – Geometri toleranslı mesh sadeleştirme (2026-12-19)
**Durum:** Kabul (VirGL RTF etkisi SITL'de ölçülecek)
**Bağlam:** K47 kabul uçuşunda F450 mesh'i GUI'de "delikli" göründü. Arka yüz ayıklamalı izdüşüm çizimiyle incelendi:
neden normaller değil sadeleştirmeydi. Eski yöntem varsayılan agresiflikte art arda geçişlerle 10 000 üçgene iniyordu;
F450'de (175k → 12.9k) ve X500'de (216k → 14k) kollar ve plakalar çökmüştü. X500'de ek neden: CAD dışa aktarımı sert
kenarlarda köşeyi her normal için ayrı yazmış, `merge_vertices()` normali farklı köşeleri birleştirmediği için yüzey
122 744 açık kenara bölünmüştü.
**Karar:**
- `onar`: `merge_vertices(merge_tex=True, merge_norm=True)`; X500 açık kenar 122 744 → 124.
- `sadelestir`: agresiflik 7, 5, 4, 3, 2, 1 sırasıyla denenir; iki yönlü yüzey sapmasının %99'u (30 000 örnek, en yakın
  komşu, rtree gerekmez) sınır kutusu köşegeninin %1'ini aşmayan ilk sonuç alınır. Hiçbiri sağlamazsa mesh olduğu gibi kalır.
- Sonuç: F450 25 675 üçgen (sapma ~4 mm), X500 30 013 üçgen (~4 mm). Kollar ve iniş takımı yerinde. X500 hardpoint'leri
  artık mesh ile karşılaştırılabiliyor: 4.4 mm (önceden mesh bozuk olduğu için hesaplanamıyordu).
- Üçgen sayısı `max_ucgen` hedefinin 2.5–3 katı. Görsel doğruluk sayıdan önce gelir; VirGL'de RTF düşerse çözüm hedefi
  düşürmek değil, toleransı mesh başına (`MeshKaynagi`) ayarlanabilir yapmaktır.
- SITL teyidi (sercan'ın VM'i, GUI açık, n=1): RTF ort./min. F450 0.97/0.85 (eski 0.97/0.87), X500 0.99/0.87 (eski
  0.97/0.84): üçgen artışı VirGL'de yavaşlatmadı. Yakın planda F450 ve X500 kolları, plakaları ve iniş takımı tam; uçuş
  metrikleri tek uçuşluk dağılım içinde (mesh yalnız görsel). Kalan: F450 kolu üstten kafes gibi görünüyor (ince açılı
  yüzler veya sadeleştirme, belirsiz).

## K49 – Parçalı mesh birleştirme ve kaydırılmış çarpışma kutusu (2026-12-19)
**Durum:** Kabul (SITL teyitli)
**Bağlam:** Tarot 650 Sport için tek açık lisanslı model ctu-mrs/mrs_uav_gazebo_simulator'daki parçalı DAE'ler (BSD-3).
Parçalar ayrı dosyalar; montaj pozları depo içindeki `t650.sdf.jinja` şablonunda. Ayrıca iniş takımı gövdenin altına
~20 cm indiği için base_link merkezli çarpışma kutusu ayakları zemine gömüyordu.
**Karar:**
- `MeshParcasi` (yol_veya_url, zorunlu sha256, xyz_m, rpy_rad, olcek) ve `MeshKaynagi.parcalar`. Parçalar doluysa
  `yol_veya_url` montaj tanımının kaynağıdır (indirilmez); `kaynak_mesh` her parçayı indirip sha256 ile doğrular,
  olcek → SDF roll-pitch-yaw (R = Rz·Ry·Rx) → öteleme sırasıyla yerleştirir, birleşimi önbelleğe PLY yazar. Mesh hattı
  (K46 önbelleği dahil) bu dosyayı tek parçalı mesh gibi işler.
- DAE'lerin `<unit meter="0.001">` bilgisini trimesh uygulamıyor; parça başına `olcek: 0.001` yazılır.
- Tarot 650 Sport (commit 941ff416, arm_length 0.3, body_height 0.15, leg_offset_r 0.05): alt/üst plaka, 4 kol (önde
  siyah, arkada kırmızı) ve 4 ayak. Motor, pervane, NUC, Pixhawk ve sensör tutucuları alınmadı (şase dışı veya ayrı
  bileşen). 19 056 → 8 000 üçgen (K48 toleransı içinde), hardpoint sapması 6.9 mm, ileri yön montaj şablonundan +X.
- `Sase.carpisma_merkezi_m` (isteğe bağlı, köken hesap): mesh sınır kutusu merkezi. Şablon çarpışma kutusuna `<pose>`
  ekler; kalkış yüksekliği kutunun alt yüzünü zemine 1 cm mesafeye koyar. None iken eski davranış (orijinde) aynen sürer.
  Tarot: kutu 0.502 × 0.502 × 0.245 m, merkez z −0.078 m.
- Mesh su geçirmez değil: atalet yine parametrik. `bos_kutle_kg` (0.75 kg, beyan) iniş takımını içerip içermediği
  kaynakta açık değil; değiştirilmedi.
- SITL teyidi (sercan'ın VM'i, GUI açık, n=1; tmotor_mn2806_650kv_13x4_4_4s + lipo_4s_10000, 2.090 kg, airframe
  4912): yükleme, arming, 2.5 m kalkış, 30 s hover, +1 m adım ve iniş başarılı; ULog'da uyarı/hata yok. Hover gazı
  0.4650 (PX4 tahmini ve motor komutu ortalaması), MPC_THR_HOVER 0.4656, statik oran 0.461. Hover z std 9.6 mm, adımda
  aşma %1.1, RTF ort./min. 0.99/0.88. Kalkışta zıplama/devrilme yok (en büyük roll 0.59°); GUI'de plakalar, kollar ve
  ayaklar tam, ayak uçları zeminde, gömülme yok.
- Dingil 600 mm (merkez–rotor 0.30 m): ad "650" olsa da satıcı ölçüsü ve iki bağımsız CAD 600 mm veriyor
  (docs/arastirma/govde/tarot_650_sport.md); hardpoint'ler değiştirilmedi.

## K50 – Su geçirmez olmayan mesh için kabuk ataleti: karşılaştırma, kayda yazılmaz (2026-12-19)
**Durum:** Kabul (SITL duyarlılık uçuşu yapıldı)
**Bağlam:** Katalogdaki gerçek mesh'lerin hiçbiri su geçirmez değil (F450, X500 V2, Tarot 650), bu yüzden K26 hacim
ataleti hiç üretilemedi ve şase ataleti parametrik (gövde kutusu + hardpoint'e uzanan çubuk kollar, `kol_kutle_orani`
tahmin) kaldı. Voksel doldurma denendi: 2 mm plakalar voksel boyutunda kalın sayıldığı için çözünürlükle yakınsamadı
(Tarot Izz 150/250/400 bölmede 0.0315/0.0341/0.0355, %13 kayma), elendi.
**Karar:**
- `kabuk_ataleti`: kütle yüzeye alanla orantılı (ince kabuk), üçgen başına kapalı form ikinci moment; sadeleştirmeden
  önceki tam mesh'te hesaplanır. Sabit kalınlıklı karbon plaka/boru şasede makul; kalın dolu parçaları eksik ağırlar,
  çift yüzlü plakada iki yüzü eşit sayar (oran değişmez). Analitik plaka ve açık boru testleriyle %0.1 içinde.
- Mesh raporu `atalet_kabuk_3x3`, `cog_kabuk_m`, `atalet_parametrik_3x3` taşır; köşegenler %25'ten fazla ayrışırsa uyarı.
  Kabuk ataleti **kayda yazılmaz ve fiziğe girmez**: kütlenin yüzeye dağılımı da bir varsayım, iki tahminden hangisinin
  doğru olduğunu yalnız ölçüm (bifilar sarkaç) söyler; düzenekte ölçüm yok.
- Bulgular (boş şase, kabuk/parametrik Ixx, Iyy, Izz): F450 1.26/1.44/1.20, X500 V2 3.12/2.74/1.50, Tarot 650
  2.46/2.45/2.11. Ayrışmanın büyük kısmı parametrik modelde olmayan iniş takımı ve geniş plakalardan geliyor.
- Duyarlılık (tam araç, şase ataleti kabukla değiştirilince): F450 3S +%3–6, Tarot 650 4S +%34–41. Hafif gövdeli
  F450'de önemsiz, Tarot'ta belirgin. Şase ataletinin tahmini olduğu köken sisteminde zaten işaretli (`kol_kutle_orani`).
- SITL duyarlılık uçuşu (GUI açık, n=1 her biri): Tarot kabuk ataletiyle (base_link Ixx/Iyy/Izz parametriğin 1.46/1.43/
  1.38 katı) ve parametrikle aynı betik (2.5 m kalkış, 30 s hover, +1 m adım, iniş). Hover gazı 0.4651 / 0.4650, z std
  5.9 / 7.3 mm, roll-pitch RMS 0.13°/0.12° / 0.15°/0.13°, adım aşması %1.4 / %1.1, RTF 0.97 / 0.98; ULog uyarısı yok.
  Farklar aynı modelin iki uçuşu arasındaki dağılım kadar: bu profil (hover + dikey adım) atalete duyarsız. Kararlılık
  payı için yatay adım veya agresif roll/pitch manevrası gerekir (yapılmadı).
- Yan bulgu: kayıtta `atalet_3x3` verilince şase tek kütle olarak orijinde sayılır; parametrik modelde kol kütleleri
  hardpoint düzlemindedir. Bu yüzden CoG z 5.4 mm değişti (−4.9 → −10.3 mm). Hata değil, model farkı; ama atalet
  kayda yazılacaksa şase CoG'si de (`cog_kabuk_m` gibi) birlikte yazılmalı. Şimdilik kayda yazılmadığı için etkisi yok.

## K51 – Mesh sadeleştirme yalnız çok büyük mesh'te; motor çanı ve pervane görseli (2026-12-19)
**Durum:** Kabul (SITL ve GUI teyitli)
**Bağlam:** sercan GUI'de görüntü bozulması ve X500 V2'de eksik parçalar gördü. Gölgeli çizimle karşılaştırma: K48
toleransına (%1 köşegen, p99) rağmen sadeleştirme Tarot üst plakasının oyuklarını yıldız biçimli artefakta, X500 iniş
takımı kızaklarını ve batarya tablasını buruşuk yüzeye çeviriyordu (p99.9 sapma Tarot 8.7 mm, X500 5.7 mm; p99
yerel bozulmayı gizliyor). Eksik parçalar: PX4'ün kendi x500'ünde ayrı görseller olan motor gövdeleri ve pervaneler;
dronev yalnız gövde mesh'i ve yarı saydam pervane diski çiziyordu.
**Karar:**
- `MeshKaynagi.max_ucgen` varsayılanı 250 000 (kayıtlarda da). Gerekçe: sercan'ın VM'inde PX4 x500 aynı 178k üçgenli
  NXP-HGD-CF.dae'yi sadeleştirmeden zaten sorunsuz çiziyor. Katalogdaki mesh'ler (F450 175k, X500 178k, Tarot 19k)
  artık hiç sadeleştirilmez; K48 yolu yalnız çok büyük CAD için kalır.
- Motor çanı: her hardpoint'te gövde link'inde silindir. Boyut stator kodundan (mn2806 → 28×6 mm; çap +6 mm, boy +12 mm),
  kod yoksa 28×20 mm. Yalnız görsel; motor kütlesi fizikte nokta kütle olarak kalır.
- Pervane: itki kaydındaki çapta iki kanatlı parametrik mesh (kökten uca daralan, yerel hatve açısı atan(p/2πr), p=0.45·D);
  CW, CCW'nin aynası. Rotor link'inde çanın üstüne görsel ofsetle konur; rotor link'i, itki noktası ve çarpışma diski
  hardpoint'te kalır. Pervane mesh'leri çap + kod özetiyle önbellekten kopyalanır (COLLADA zaman damgası, K46 bayt eşitliği).
- trimesh yoksa eski yarı saydam disk kullanılır.
- Çarpışma kutusu: X500 V2 (kutu z 0.215, merkez yok) ve F450 (merkez yok) kayıtlarında kutu base_link'e ortalıydı; mesh
  aşağı taştığı için ayaklar zemine X500'de ~13.5 cm, F450'de ~4.9 cm gömülüyordu (VM'de görüldü). Kayıtlara mesh
  raporunun kutusu ve merkezi yazıldı (X500 0.396×0.396×0.279 m, z −0.102; F450 z −0.049; köken hesap). Mesh hattı artık
  kayıttaki kutu mesh'i 1 cm'den fazla kapsamıyorsa uyarır.
- Bilinen eksik: şablon gövdeye tek tip gri malzeme basıyor; PX4 x500'deki karbon dokusu ve beyaz kızak rengi yok.
- SITL teyidi (GUI açık, n=1, 2.5 m kalkış + 30 s hover + 1 m adım + iniş): Tarot 19k üçgen RTF 0.98/0.88, X500 178k
  0.99/0.90 (K48 30k'da 0.99/0.87), F450 175k 0.99/0.87 (K48 26k'da 0.97/0.85): sadeleştirmesiz mesh VirGL'de
  yavaşlatmadı. Hover gazı PX4 tahminiyle %0.2 içinde, ULog uyarısı yok. GUI: Tarot plakası temiz, X500 kızakları ve
  F450 ayakları zeminde, motorlar ve iki kanatlı pervaneler yerinde, renkler çapraz eşleşiyor. Kalan: pervane kenarları
  12 kesitli yapı yüzünden basamaklı görünüyor; gövde dokusu yok.

## K52 – Parça renkleri ve düzgün pervane kanadı (2026-12-19)
**Durum:** Kabul (SITL ve GUI teyitli)
**Bağlam:** K51 sonrası iki görsel eksik kaldı: şablon gövdeye tek tip gri malzeme basıyordu (PX4 x500'ün parça
renkleri kayboluyordu), pervane kanadı 12 kutu kesitten oluştuğu için kenarları basamaklıydı.
**Karar:**
- `yukle` her kaynak geometrinin malzeme rengini yüz rengine çevirir; renk onarım, birleştirme ve (gerekirse)
  sadeleştirme boyunca taşınır (sadeleştirmede en yakın özgün yüzeyden). `renkli_disa_aktar` her renk için ayrı PBR
  malzemeli geometri yazar; rapor `renkli: true` ise SDF `<material>` basmaz ve Gazebo DAE malzemesini kullanır.
- Doku resmi gelmeyen karbon fiber parça (temel rengi beyaz, desen CF.png dokusunda) adından tanınıp koyu karbon
  griye (38, 38, 41) çevrilir. Doku dosyası kopyalanmaz: lisansı ve yolu modele göre değişir, görsel kazancı küçük.
- Parçalı mesh'te `MeshParcasi.renk` (RGB 0–1) montaj dosyasındaki rengi verir. Tarot: ctu-mrs şablonundaki Gazebo
  malzemeleri (DarkGrey 0.175; arka ayaklar Orange 1/0.509/0.047).
- Renksiz kaynak (F450 Open-UAV tek geometri) eskisi gibi gri kalır; renk uydurulmaz.
- Pervane: kanat, 28 istasyon × 16 noktalı mercek kesitlerinden örülmüş kapalı yüzey (veter kökten %35R'ye genişler,
  uçta yuvarlanır; kalınlık veterin %8'i; hatve atan(p/2πr)). 1 920 üçgen, su geçirmez. Yalnız görüntü.
- SITL/GUI teyidi (n=1, ogre): RTF Tarot 0.99/0.85, X500 0.98/0.85, F450 0.97/0.86; hover gazı tahminle %0.2 içinde,
  ULog uyarısı yok. X500 karbon gövde, gri kızak, sarı anten tutucu, FMU kartı görünüyor; Tarot turuncu arka ayaklar;
  pervane kenarı düzgün ve dönüyor; siyah/görünmez malzeme yok. Kalan fark: kızak ve FMU kartı PX4 x500'e göre daha
  koyu (DAE'de yalnız diffuse yazılıyor, ambient/specular yok); görsel önem düşük.

## K53 – Parça malzemesine göre hacim ataleti; X500 V2 kaydına yazıldı (2026-12-19)
**Durum:** Kabul (SITL teyitli)
**Bağlam:** K50: kabuk ve parametrik şase ataleti 1.2–3 kat ayrışıyordu, ikisi de doğrulanamıyordu. İnceleme:
mesh'ler bütün olarak su geçirmez değil, ama parçalar (bağlı bileşenler) tek tek kapalı. Bütünü birleştirince birbirine
değen parçalar ortak köşe alıp kapalılığı bozuyordu (X500 kapalı yüzey payı birleştirilmiş mesh'te %82, parça içinde %100).
**Karar:**
- `yukle` her kaynak geometriyi kendi içinde birleştirip bağlı bileşenlere ayırır, sahne düğüm dönüşümüyle yerleştirir;
  mesh hattının bütün dönüşümleri (eksen, ölçek, orijin, yaw, montaj ayarı) bu gövdelere de uygulanır.
- Malzeme parça adından (anahtar sözcük): karbon 1550, alüminyum 2700, çelik 7850, plastik 1100, kauçuk 1150, köpük
  150 kg/m³ (tipik değerler, köken tahmin); ad yoksa karbon. FMU/GPS/motor/pervane/batarya parçaları hariç (fizikte
  ayrıca sayılır).
- Kapalı gövdeler yoğunlukla tartılır, toplam beyan boş kütleye ölçeklenir (dağılım malzemeden, toplam veriden; K26).
  Öneri koşulları: kapalı gövde yüzey payı ≥ %90 ve beyan/hesap oranı 0.75–1.33. Oran tutmuyorsa (ör. boru dolu
  modellenmiş) dağılım güvenilmez sayılır, öneri yapılmaz. Öneri `atalet_3x3` + yeni `atalet_cog_m` (köken hesap);
  fizik şaseyi bu CoG'de tek kütle olarak alır (K50'deki CoG kayması sorunu böylece çözülür). `BilesenKutle.model`
  artık atalet kökenini taşır.
- Sonuçlar:
  - X500 V2: %100 kapalı, malzemeden 542 g (karbon 274, alüminyum 138, plastik 93, kauçuk 25, köpük 12), beyan 610 g
    (oran 1.12) → kayda yazıldı. Şase Ixx/Iyy/Izz 0.0096/0.0086/0.0103, CoG z −5.2 cm (iniş takımı). Tam araç
    (4S 5000): 0.0216/0.0216/0.0328 (parametrikle 0.0146/0.0156/0.0295; ×1.48/1.39/1.11).
  - Tarot 650: %100 kapalı ama 1.089 kg vs beyan 0.75 (oran 0.69): borular dolu modellenmiş, önerilmedi; parametrik kalır.
  - F450 (Open-UAV): kapalı yüzey payı %24, önerilmedi.
- Doğrulama sınırı: kütle tutarlılığı (%12) dağılımı dolaylı destekler, doğrudan ölçüm değildir.
- SITL (GUI açık, n=1 her biri; x500_x2212, 1.624 kg): yeni atalet (base_link ×1.52/1.42/1.12) ile parametrik kıyas
  modeli aynı betikle: hover, +1 m irtifa, ±2 m yatay adım, offboard 15° roll ve pitch adımı. İkisi de kararlı, açı
  adımlarında aşma %0, ±1°'ye yerleşme 0.55–0.58 s, yükselme 0.40–0.44 s; farklar uçuşlar arası gürültü düzeyinde, motor
  doyumu yok. Sonuç: PX4 varsayılan kazançlarıyla bu manevralar %50 atalet farkını ayırt etmiyor; atalet doğruluğu
  burada kararlılık için kritik değil ama kontrolcü ayarı ve agresif manevra için önemli. Ayırt etmek için rate döngüsü
  frekans taraması veya doyuma yakın manevra gerekir (açık iş). Yeni modelin uçuşunda RTF min 0.76 (tek koşu, ekran
  görüntüsü alınırken), tekrarlanmadı.

## K54 – F330 ve F550'ye parçalı gerçek mesh; parça malzemesi (2026-12-19)
**Durum:** Kabul; SITL teyitli (katalog kabul uçuşu, GUI açık: F330 ve F550 mesh'li sürümler kalktı, hover etti, indi; ULog uyarısı yok)
**Bağlam:** Araştırma kayıtlarında (docs/arastirma/govde) F330 ve F550 için ctu-mrs BSD-3 parçalı DAE'ler "kullanılabilir"
işaretliydi; K49 parçalı mesh desteğiyle bağlanabilir hale geldi. DJI kolları karbon değil PA66-GF30, plakalar FR-4 PCB;
parça adından malzeme çıkmıyor ve birleşik PLY parça kimliğini taşımıyor.
**Karar:**
- `MeshParcasi.malzeme` (yeni sınıflar `plastik_cam_elyaf` 1360, `pcb` 1850 kg/m³). Parçalı mesh'te hacim ataleti
  gövdeleri birleşik dosyadan değil parçalardan kurulur (`parca_govdeleri`, `mesh_isle(..., veri_koku)`).
- F330 (commit 941ff416, f330.sdf.jinja): 2 plaka + 4 kol, ctu renkleri (ön kollar siyah, arka kollar kırmızı). 18.6k
  üçgen, hardpoint sapması 4.3 mm. Malzemeden 105 g, beyan 156 g (oran 1.49): kapı dışı, atalet parametrik kalır.
  Çarpışma kutusu ve merkezi mesh'ten (hesap). 110 mm ayaklar DJI kitinde olmadığı için alınmadı.
- F550 (hexa, f550.sdf.jinja): 2 plaka (yaw 30°) + 6 kol (kol DAE'si mm, olcek 0.001; ön/orta beyaz, arka kırmızı).
  59k üçgen, hardpoint sapması 4.6 mm. Malzemeden 528 g, beyan 478 g (oran 0.91): kapı içi, atalet ve şase CoG'si
  kayda yazıldı (Ixx/Iyy/Izz 0.00638/0.00638/0.01254). Ayaklar alınmadı.
- İçi boş borular (Tarot) için duvar kalınlığı verisi yok; kalınlık uydurulmadı, Tarot parametrik kalır.

## K55 – OpenSCAD polyhedron okuma; Holybro S500 V2 gerçek mesh (2026-12-19)
**Durum:** Kabul; SITL teyitli (katalog kabul uçuşu, GUI açık: S500 V2 mesh'li sürüm kalktı, hover etti, indi; ULog uyarısı yok)
**Bağlam:** S500 V2 için tek açık lisanslı model colgecen/DroneSkeleton (MIT): parçalar son konumlarında, her biri tek
`polyhedron` içeren .scad dosyası. trimesh .scad okumuyor; VM'de OpenSCAD kurulu değil (kurmak ek bağımlılık).
**Karar:**
- `yukle` tek polyhedron içeren .scad'ı doğrudan okur (points/faces JSON uyumlu; OpenSCAD saat yönü sarımı çevrilir,
  çokgen yüzler yelpazelenir). Modül/CSG içeren .scad reddedilir.
- S500 V2 (commit 15d139b): kollar, ayaklar, üst/alt plaka; drone.scad renkleri; batarya tablası, raylar, pervane
  koruması alınmadı. 195k üçgen, hardpoint sapması 5.5 mm. Çarpışma kutusu/merkezi mesh'ten (ayaklar 4.3 cm gömülecekti).
- S500 V2'nin boş kütlesi tahmin (0.311 kg): malzemeden hesap (0.332 kg, karbon varsayımı) ile kıyas anlamsız; kütlesi
  tahmin olan şasede hacim ataleti önerilmez (yeni kural). Atalet parametrik.

## K56 – Katalog SITL kabulü; airframe id çakışmasını kurulum çözer (2026-12-19)
**Durum:** Kabul
**Bağlam:** Kapsamdaki 20 gövdenin toplu kabul uçuşu (tablo: `docs/sitl-kabul.md`) hepsini geçirdi; ancak dört
modelin otomatik airframe id'si (`4900 + crc32(model_adi) % 100`) dolu bir id'ye denk geldi ve `dronev kur`
reddetti: üçü dronev'in daha önce kurduğu test modelleriyle, biri (zd850_hexa ↔ tarot_xs690, 4957) katalog içinde.
100 yuvaya 20+ model düştüğünde çakışma beklenen durum (doğum günü olasılığı ~%87).
**Seçenekler:** (a) aralığı genişletmek: olasılığı düşürür, sıfırlamaz, PX4'ün kendi aralıklarına taşabilir;
(b) katalogda sabit id tablosu: her yeni şasede elle bakım; (c) id'yi kurulum anında hedef PX4 ağacına göre seçmek.
**Karar:** (c).
- Paket manifesti `airframe_id_otomatik` taşır. Otomatik id dolu ise `kur` 4900–4999'da sonraki ilk boş id'yi
  seçer, airframe dosyasını o adla kopyalar (içerik değişmez; id yalnız dosya adında) ve not basar.
- Aynı model önceden kurulmuşsa eski id korunur (yeniden kurulum id değiştirmez).
- Elle verilmiş `airframe_id` çakışırsa eskisi gibi durulur; manifestsiz eski paketler elle verilmiş sayılır.
- Aralık dolarsa durulur ve `airframe_id` verilmesi istenir.
**SITL:** Kabul uçuşunun kendisi (20/20 + 3 mesh sürümü geçti); id seçimi PX4 davranışını değiştirmez, ayrı uçuş
gerekmedi. Testler: `test_kurulum.py` (çakışmada boş id, yeniden kurulumda id korunur, elle id çakışması durur,
aralık dolu, katalog içi çakışma).

## K57 – Parametrik gövdelere temsili iniş takımı görseli (2026-12-19)
**Durum:** Kabul; GUI teyitli (VM: 14 parametrik gövdede görsel alt = çarpışma alt, boşluk 1.9–14 cm → 0, gömülme
yok; S900, EDU650, Q680 GUI açık uçtu: hover gazı tahminle %0.1 içinde, maks eğim < 0.7°, RTF min 0.85, ULog uyarısı yok)
**Bağlam:** Kabul turunun görünüm kontrolünde (ekran kilidi kapatıldıktan sonra, 23 model, GUI açık) bozulma,
eksik parça veya gömülme yok; ancak 3D modeli olmayan parametrik gövdeler zeminden 1.9–14 cm yukarıda asılı
görünüyordu. Çarpışma kutusu iniş takımı yüksekliğini içeriyor (fizik doğru, kutu zemine değiyor), görselde ayak yoktu.
**Karar:** `inis_takimi_mesh`: gövde kutusunun altından çarpışma kutusunun tabanına inen 4 dikme (gövde ölçüsünün
±%40'ında) ve iki kızak borusu (r 5 mm, boy min(1.6·gövde x, kutu x)). Boşluk 1 cm'den azsa çizilmez. Yalnız görsel;
kütle/atalet/çarpışma değişmez. Gerçek iniş takımı şekli bilinmiyor, temsilidir (uydurulmuş ölçü yok: yükseklik
çarpışma kutusundan). Katalogda 15 parametrik gövdede kızak çiziliyor, QAV250'de boşluk yok.

## K58 – Seçimde beyan MTOW'u taşıma ölçütü (2026-12-19)
**Durum:** Kabul; SITL teyitli (GUI açık: S1000 8 rotor 5.10 kg hover 0.3279 → PX4 0.3280; S900 6 rotor 4.64 kg
0.4445 → 0.4440; yatay sapma < 6 cm, maks eğim < 0.6°, RTF min 0.74, ULog uyarısı yok)
**Bağlam:** Kabul turunda dji_s1000 4.17 kg ve MN2806 650KV 13" ile seçilmişti: hover oranı 0.46 kapı içinde ama
toplam itki ~9 kg, DJI'nin beyan ettiği MTOW 11 kg'da oran 1.21 (araç kalkamaz). S900 de MTOW 8.2 kg'da 1.03.
Seçim yalnız boş araçta 0.45'e en yakın oranı arıyordu, gövde sınıfını bilmiyordu. Katalogda uygun büyük itki
verisi zaten var (V4008/V4014/MN4014 15"); sorun veri değil seçim ölçütüydü.
**Karar:** `secim_puani`'na yumuşak ceza: beyan (veya ölçülmüş) MTOW'da itki oranı `oran·MTOW/kütle` 0.70'i (K28
üst sınırı) aşarsa aşım kadar puan eklenir. MTOW kökeni tahminse ceza yok (tahmin seçimi yönlendirmez). Sert kapı
değil: aday yoksa eski davranış sürer.
**Etki (beyan MTOW'lu 6 şase):** yalnız iki seçim değişti. S1000: SunnySky V4008 600KV 15x5.5 4S + 10 Ah, 5.10 kg,
oran 0.33 (MTOW'da 0.70). S900: SunnySky V3508 380KV 15x5.5 6S + 10 Ah, 4.64 kg, oran 0.44 (MTOW'da 0.78).
F330, F450, F550, Tarot 650 Sport aynı kaldı (MTOW'da 0.32–0.67). Gerçek S1000/S900 4114 400KV 15" 6S kullanır;
katalogda 4114 kaydı yok, en yakın sınıf seçildi.

## K59 – Atalet SITL'de tanımlanabilir: PX4 autotune ile iki varyant ayrımı (2026-12-19)
**Durum:** Kabul (deney; kod değişikliği yok)
**Bağlam:** K53'te hacim ataleti ile parametrik atalet arasındaki ~%30–50 fark adım tepkilerinde gürültü düzeyinde
kalmıştı; ataletin simülasyonda gerçekten etkili ve ölçülebilir olduğu gösterilmemişti (açık iş: frekans taraması).
**Yöntem:** X500 V2 iki varyant, aynı itki/batarya (1.624 kg): A kayıttaki hacim ataleti, B parametrik (geçici veri
kopyası, depoya yazılmadı). GUI açık hover'da PX4 `mc_autotune_attitude_control` (MAV_CMD_DO_AUTOTUNE_ENABLE,
MC_AT_APPLY=0, SDLOG_PROFILE=9 ile 243 Hz kayıt); her varyant 2 uçuş. Tanımlanan 2. derece ARX modelinden
normalize torktan açısal hıza kazanç |H| 2 ve 5 Hz'de; |H| ∝ 1/I olduğundan A/B oranı I_B/I_A'yı vermeli.
**Sonuç** (SDF bileşik atalet, CoG etrafında):
| Eksen | I_A | I_B | Beklenen A/B | Autotune |H| 5 Hz A/B | Tekrar saçılması | LS ω̇=k·τ A/B (R²) |
|---|---|---|---|---|---|---|
| roll | 0.02171 | 0.01474 | 0.679 | 0.676 | <%0.3 | 0.816 (0.80–0.85) |
| pitch | 0.02170 | 0.01569 | 0.723 | 0.719 | <%0.2 | 0.837 (0.81–0.85) |
| yaw | 0.03307 | 0.02973 | 0.899 | 0.898 | <%0.6 | 0.899 (0.99) |
- Autotune modeli ataleti her eksende %0.5 içinde ayırt ediyor; önerilen roll rate kazancı da ölçekleniyor (A 0.120,
  B 0.092–0.097). Basit en küçük kareler roll/pitch'te motor dinamiğini sabit gecikmeyle modellediği için sapmalı.
- PX4 autotune'un yaw evresi dört uçuşta da 20 s zaman aşımıyla FAIL verdi (fitness 0.05–0.06); model yine de
  tanımlandı ve oranı doğru. Hiçbir kazanç uygulanmadı.
**Karar ve anlamı:** SDF ataleti PX4 kontrol döngüsünün gördüğü dinamiğe birebir yansıyor; simülasyon zinciri
ataleti doğru taşıyor. Hangi ataletin gerçek araca uyduğunu bu deney söyleyemez: aynı autotune gerçek araçta
koşturulup A/B tahminleriyle karşılaştırılırsa (fiziksel düzenek gerektirmeyen, uçuşla ölçüm) ölçülmüş atalet
elde edilir. Yöntem ve betikler sercan'ın makinesinde (k58 klasörü), gerçek uçuş verisi gelince kullanılacak.

## K60 – STEP montajından parça başına kütle özellikleri (2026-12-19)
**Durum:** Kabul (birim test; gerçek STEP ile VM doğrulaması aşağıda)
**Bağlam:** Yol haritasının model oluşturma adımı: üreticinin STEP montajından geometri ve kütle özelliklerinin
otomatik çıkarılması. Hat STEP'i zaten cascadio ile okuyordu (`[step]` ekstrası) ama parça bazında kütle dökümü
yoktu; içi boş borular ancak gerçek CAD'de doğru temsil edilir (ctu/PX4 mesh'lerinde dolu).
**Seçenekler:** (a) OCP/OpenCascade `GProp` ile B-rep üzerinde kesin hacim (doğru ama ~70 MB bağımlılık, VM'de
ek kurulum); (b) cascadio (OpenCascade tabanlı, aarch64/abi3 tekerleği var, ~10 MB) ile üçgenleyip trimesh ile
hacim/atalet. Seçilen (b): analitik örnekte hacim sapması <%0.05, atalet <%0.1; ek bağımlılık yok.
**Karar:**
- `parca_kutle_ozellikleri(yol, kutle_kg=None)` ve `dronev kutle-ozellikleri DOSYA [--kutle KG] [--json]`: her sahne
  yerleşimi için ad, malzeme (K53 adlandırma), kapalılık, hacim, kütle, CoG, kendi ataleti; toplam kütle/CoG/atalet
  (motor ve aviyonik hariç). `--kutle` ile beyan boş kütleye ölçeklenir. Yoğunluklar tahmin kökenli.
- Malzeme adı eşleşmesinde hata düzeltildi: "plate" içindeki "pla" parçayı PLA (plastik) sayıyordu. Kısa anahtarlar
  (pla, abs, alu, cf, tpu) artık yalnız tam sözcük; "alumin" eklendi. Katalog etkisi: X500, F550, F330, S500 hacim
  kütleleri değişmedi (bu adlar katalogdaki parçalarda yoktu).
- Test montajı `tests/veri/quad_step_ornek.step` dronev'in kendi çizimi (`araclar/step_ornek_uret.py`, OCP yalnız
  üretimde): içi boş Ø16/14 mm borular hacimde doğru (dolu boru 4.3 kat olurdu).

## K60 ek – Gerçek STEP bulguları: standart parça adları ve eksen seçimi (2026-12-19)
**Bağlam:** Holybro X500 V2 STEP montajı (lisans belirsiz, yalnız VM'de ölçü için; depoya girmez) ile doğrulama:
244 parça okundu, kapalı pay 0.987, 4.8 s. Ancak 232 parça karbon sayıldı: vidalar (GB70-M3), somunlar (ZSLM),
4 motor (DJ-2216-KV880, 196 g), EVA ayak köpüğü (113 g), silikon halkalar, güç modülü ve XT60 konektör; adlar pinyin.
Ölçek 0.714 (kapı dışı). STEP'in yukarı ekseni +Y idi; çevrilmeden atalet yanlış eksenlere düşer.
**Karar:** `_DESEN`: DIN/GB/ISO vida kodları ve metrik diş (M2–M6), KV/motor kodu, XT konektör, ESC, PM güç
modülü, kablo, "dian" (elektrik) → hariç/çelik; pinyin nilong (naylon), guijiao (silikon), EVA (köpük). Sınıflanamayan
adlar eskisi gibi karbon (aluminyum olabilecek "MUJU"/"GUAN" parçalar için yoğunluk uydurulmadı). `kutle-ozellikleri`
`--yukari/--ileri` (veya `otomatik`: en kısa eksen yukarı) ile sonuçları ENU'da verir. Yeniden ölçüm VM'de.

## K61 – Motor bağlantı noktalarının mesh'ten otomatik tespiti (2026-12-19)
**Durum:** Kabul (6 gerçek mesh + sentetik STEP; SITL etkisi yok: kayıt değişmedi)
**Bağlam:** Hardpoint'ler şimdiye dek ürün sayfası, CAD ölçümü veya elle mesh incelemesinden geliyordu. Yeni bir
gövde modeli geldiğinde motor noktalarının otomatik bulunması ve mevcut kayıtların mesh'le çapraz denetimi gerekli.
**Seçenekler:** (a) adlandırılmış motor parçaları (yalnız montajlarda, ad güvenilmez); (b) vida deliği deseni
(B-rep gerekir, üçgen mesh'te delik duvarı kapalı yüzey); (c) geometri: kol ucu + uçtaki düz yukarı yüzey. Seçilen (c),
(a) ve (b) gerektirmez.
**Karar:** `dronev/mesh/motor_tespit.py`: XY kutup yarıçapının açısal tepeleri kol uçlarını ve sayısını verir (uç
köşesi kayması ortalama yönle düzeltilir); uç penceresinde (6 cm, ±4 cm) n_z>0.9 yüzler 2 mm katmanlara ayrılır,
en yüksek 15 mm içinde alanı en büyük katmanın %25'inden az olmayan en üst katmanın alan merkezi motor merkezidir
(küçük kelepçe dudakları elenir; Tarot'ta 30 → 3.5 mm). Büyük üçgenler 5 mm'ye bölünür. Katman alanı motor tabanının
yarısından küçükse güven "dusuk". `mesh_isle` raporu `motor_tespit` ve `motor_tespit_sapma_m` verir; kol sayısı
kayıttan farklıysa veya sapma >1 cm ise uyarır.
**Sonuç (kayıtlı hardpoint'e en büyük XY uzaklığı):** F450 0.0, F330 5.1, F550 5.0, X500 V2 5.7, S500 V2 5.5,
Tarot 650 3.0 mm; kol sayıları hepsinde doğru (4/4/6/4/4/4). Sentetik STEP'te motor üst yüzü ±2 mm. Parametrik
kutu gövdelerde düz kol üstü uca kadar sürdüğünden merkez pencere ortasına (3 cm içeri) düşer: yöntem gerçek CAD için.

## K62 – Konveks ayrıştırılmış çarpışma geometrisi (2026-12-19)
**Durum:** Kabul; SITL teyitli (aşağıda)
**Bağlam:** Çarpışma şimdiye dek tek sınır kutusuydu (X500'de 43.7 L; gövdenin gerçek hacmi ~2 L). Kutu, kalkış/iniş
ve zemin teması için yeterli ama ayaklar arası boşluk, kollar ve yere değen kızaklar temsil edilmiyor.
**Seçenekler:** (a) Gazebo Harmonic'in kendi `<mesh optimization="convex_decomposition">` özniteliği (sdformat14,
SDF 1.11; ayrıştırma her yüklemede, 178k üçgenli görsel mesh'le yükleme yavaşlar, sonuç dosyada görünmez, ArduPilot
ve eski sürümlerde yok); (b) çevrimdışı ayrıştırma, parçalar STL olarak pakette. Seçilen (b): deterministik,
test edilebilir, motor bağımsız. Algoritma: CoACD (MIT, Wei vd. 2022, arXiv:2205.02961; V-HACD'den daha az parça ile
çarpışmaya duyarlı), aarch64 tekerleği var, numpy 1.26 ile `--no-deps` kurulur.
**Karar:** `MeshKaynagi.carpisma: kutu|konveks` (varsayılan kutu), `max_konveks` (16). konveks seçiliyse işlenmiş
mesh 25k üçgene sadeleştirilip CoACD (eşik 0.05, seed 0) ile ayrıştırılır; her parça `meshes/<sase>_carpisma_NN.stl`
ve ayrı `<collision>`. Rapor: parça sayısı, toplam hacim, görsel yüzeyin 1 cm içinde kalan payı. Kalkış yüksekliği
kutu ölçüsünden (parçaların alt sınırı kutuyla ±3 mm). Gerçek mesh'li 6 gövdede açıldı. X500: 16 parça, 1.86 L,
yüzeyin %94'ü 1 cm, %98'i 2 cm içinde (dışarıda kalanlar gövde ortasındaki ince ayrıntılar), ~15 s (önbellekli).
**İlk SITL (GUI açık, 6 gövde):** hepsi kalktı/hover/indi, hover gazı aynı, RTF düşmedi (min 0.87–0.89, kutuda
0.41–0.80). Ancak F450, F550, S500 ve Tarot'ta arm öncesi yerde IMU ivme std 0.3–0.5 m/s² (kutuda 0.0045), 12 s'de
16'ya varan temas kopması: ayaklarda birden çok küçük mesh–düzlem teması. X500 (2 uzun kızak) ve F330'da yok.
**Düzeltme:** alt noktası en alttakine 5 mm yakın parçalar, alt yüzleri ortak zemin düzleminde eksen hizalı kutu olur
(`zemin_temasini_kutula`, parça listesi `meshes/<sase>_carpisma.json`); üstteki parçalar konveks mesh kalır.
**SITL (düzeltmeden sonra, GUI açık, 6 gövde):** yerde arm öncesi ve iniş sonrası ivme std 0.0043–0.0048 m/s² (sensör
gürültüsü), temas kopması 0, Gazebo konumunda kayma yok; hepsi kalktı/hover/indi, hover gazı PX4 tahminiyle aynı,
RTF min 0.85–0.90, ULog uyarısı yok. Zemin kutusu sayısı F450/F330/S500/Tarot 4, F550 6, X500 2. X500 K60b
ataletiyle uçtu. Bilinen sınır: S500'ün kavisli ayaklarında eksen hizalı kutu ayağın kendisinden hacimli (yandan
bacak arası dolu); yerde durmayı etkilemiyor, yana devrilme/engel temasında gövde gerçeğinden geniş.
## K63 – Dolu çizilmiş borulara et kalınlığı ile içi boş boru ataleti (2026-12-19)
**Durum:** Kabul (analitik test); katalogda uygulanacak veri yok (açık iş)
**Bağlam:** Tarot 650 (ctu-mrs) gibi açık modellerde karbon kol/ayak boruları dolu çiziliyor; hacimden kütle ~4 kat
fazla çıkar (K53'te Tarot bu yüzden kapıdan geçmedi). STEP gibi gerçek CAD'de borular zaten içi boş (K60).
**Karar:** `MeshParcasi.boru_et_m` + zorunlu `boru_et_kaynagi`. Parçanın narin (boy ≥ 3 çap), kapalı gövdeleri boru
kabul edilir; iç boşluk, gövdenin yönlü sınır kutusu ekseni etrafında dik yönde (R−t)/R ölçeklenmiş kopyasıdır ve
hacim ataletine eksi yoğunlukla girer (kütle ve atalet toplanabilir). Silindirde kesin: analitik içi boş boruyla
kütle %0.2, atalet %0.5 içinde. Kısa gövdeler (kelepçe, bağlantı) dokunulmaz.
**Veri durumu:** Katalogdaki hiçbir ürün sayfası et kalınlığı vermiyor (yalnız dış çap: Tarot 650 16 mm, ZD850 20 mm,
Tarot 680Pro "16 mm hollow"). Et kalınlığı uydurulmadı; Tarot ayrıca plakaları açık yüzey olduğundan (%54 kapalı)
hacim kapısından geçemez. Et kalınlığı ölçülünce (kumpas, "elle ölçüm") kayda yazılıp hat çalıştırılır.

## K60b – X500 V2 ataleti üreticinin STEP montajından (2026-12-19)
**Durum:** Kabul; SITL teyitli (STEP ataletiyle iki GUI açık kabul uçuşu: hover gazı 0.4563 = PX4 tahmini, sapma < 6 cm)
**Bağlam:** X500 kaydındaki atalet (K53) PX4 x500 görsel mesh'inden: dolu borular, malzemeden kütle beyanın 1.125 katı.
Holybro'nun STEP montajı (lisans belirsiz, yalnız ölçü; dosya depoya girmez, K33'teki hardpoint ölçümüyle aynı
statü) içi boş boruları, vidaları ve gerçek parçaları içeriyor: K60 ek ad kurallarıyla malzemeden 0.6185 kg (beyan
0.61, ölçek 0.986), kapalı pay 0.991.
**Karar:** atalet_3x3 = STEP toplamı (motor/aviyonik hariç, 0.61 kg'a ölçekli; yukarı +y, ileri −x → ENU), köşegen
0.007872 / 0.007858 / 0.010441 (eski 0.009596 / 0.008614 / 0.010297; ×0.82, ×0.91, ×1.01). atalet_cog_m: STEP
orijini alt plaka altı, model orijini plaka yığını orta düzlemi (z −0.016 m): (0.00007, −0.00004, −0.0351). Köken
hesap. Belirsizlik: kamera tutucu, kol yuvası kalıpları ve bağlantılar (~150 g) adlardan malzemesi çıkmadığı için
karbon sayıldı (alüminyumsa Ixx/Iyy birkaç % artar).

## K64 – CAD montajından şase kaydı taslağı (`dronev cad-taslak`) (2026-12-19)
**Durum:** Kabul (uçtan uca test; gerçek STEP ile VM'de GUI açık uçuş aşağıda)
**Bağlam:** K60–K62 ile STEP'ten kütle, motor yuvası ve çarpışma ayrı ayrı çıkıyordu; şase kaydı yine elle ya da ürün
sayfasından kuruluyordu. CAD-to-SIM'in amacı montaj dosyasından doğrudan simülasyon modeli.
**Karar:** `cad_taslagi()` / `dronev cad-taslak DOSYA --id --ad --lisans --kaynak [--kutle] [--mtow] [--vida]
[--yukari/--ileri] [--yaz]`. Çerçeve mesh hattıyla aynı (xy sınır kutusu merkezi, z motor yuvası = hardpoint z);
motor/aviyonik parçaları yuva aramasından çıkarılır; kol açılarından X/+ düzen; ArduPilot sırası ve dönüş yönü en yakın
kanonik konuma eşlenerek; merkez gövde (kol ucu yarıçapının %35'i içi) → govde_kutu/yarıçap; kol kütle oranı
malzemeden; atalet/CoG K53 kapısından geçerse; çarpışma konveks (K62). Köken: geometri hesap, kurallar (pervane sınırı,
otopilot/batarya yeri, beyan yoksa vida/MTOW) tahmin, verilen değerler beyan. Taslak şemayla doğrulanır; var olan
kaydın üzerine yazılmaz. Sentetik STEP'ten paket üretimi testte; motor yuvası çizilmemiş montajda yuva boru ucunun üst
yüzüne düşer (not edilir).


**K64 ek (2026-12-19, VM bulgusu):** Holybro X500 V2 STEP'inde taslak hardpoint'leri ±0.1587 m çıktı (katalog ±0.1784,
`olustur`'un mesh tespiti ±0.177). Neden: "haric" sınıfına düşen motor ve motor plakaları (BAN-DJ-DIAN) yuva aramasından
çıkarılınca arama kol borusunun ucuna kaydı; yanlış yarıçap 7" pervane/6S seçimine yol açtı. Düzeltme: (1) adı motor
deseni (motor, KV/stator kodu) taşıyan parçalar XY'de 3 cm ile kümelenir; 4/6/8 küme çıkarsa motor ekseni = küme
merkezi, yuva z = motor alt yüzü (koken hesap). (2) Geometrik tespit artık bütün montajda (haric dahil) yapılır ve
çapraz kontrol olarak çalışır; iki yöntem 1 cm'den fazla ayrışırsa uyarı yazılır. (3) Motor parçası yoksa geometrik
tespit esas, notta "düşük güven". Sentetik STEP testinde eksen r = 0.256 m ve z = 0 doğrulanır.

**K64 ek 2 (2026-12-19, VM bulgusu):** Düzeltilmiş taslakla X500 STEP ±0.1774 m verdi (katalog ±0.1784) ve GUI açık
uçuş geçti (hover gazı PX4 tahmininin %0.06 içinde). Kalan üç tutarsızlık giderildi: (1) `govde_kutu_m` iniş takımını
içeriyordu (0.25×0.25×0.23 m): merkez gövde artık ana plakalardan (z kalınlığı < yatay boyutun %25'i, yatay alanı en
büyük plakanın ≥%50'si) tanımlanır; plaka aralığının 5 mm dışına taşan merkez parçaları (iniş takımı, GPS direği, kamera
tutucu) gövde kutusuna girmez, çarpışma kutusuna girer. (2) Orijin plaka orta düzlemi (katalog kuralı); otopilot ve
batarya montajı gövde kutusunun üst/alt yüzü (eskiden en alt parça → batarya iniş takımı tabanındaydı). (3) Hardpoint z
artık mesh hattının montaj yüzeyi tanımıyla (`montaj_yuksekligi`: hardpoint çevresinde 2 cm içindeki en üst nokta)
hesaplanır. Önceden taslak "motor alt yüzü"nü, hat ise motor tepesini hardpoint düzlemine oturtuyordu; mesh 4.3 cm
kayıyor ve çarpışma kutusu mesh'i 5.1 cm kapsamıyordu. Montajda motor varsa hardpoint z motor tepesidir (itki noktası
pervane düzlemine daha yakın; katalogdaki yuva yüzeyinden ~3 cm farkın uçuşa etkisi ihmal edilebilir).

## K65 – Motorlu CAD mesh'inde temsili motor görseli çizilmez (2026-12-19)
**Durum:** Kabul (birim test; VM'de GUI teyidi aşağıda)
**Bağlam:** K64 ek 2 ile CAD taslağında hardpoint z motor tepesi oldu. SDF'teki temsili motor çanı (K51) ise
hardpoint'in üstüne çizildiği için X500 STEP modelinde montajın kendi motorunun üstüne ikinci bir motor biniyor,
pervane de 3.6 cm yukarıda dönüyordu.
**Karar:** `MeshKaynagi.motor_dahil` (varsayılan false). `cad-taslak` montajda motor parçası bulduğunda true yazar.
Görsel mesh kullanılan ve `motor_dahil` olan modelde `motor_N_gorsel` çizilmez, pervane görseli hardpoint'in 6 mm
üstünde. Fizik (rotor link'i, itki noktası) değişmez. Mesh hattının "montaj yüzeyi" uyarısı bir kayma değil bilgi
olduğu için yeniden yazıldı: montaj yüzeyi mesh tepesinin N cm altında, hizalama montaj yüzeyine göre.

## K66 – Zemine değen konveks parçada yalnız alt dilim kutu (2026-12-19)
**Durum:** Kabul (VM: 6 gövde GUI açık uçuş geçti; yerde ivme std 0.0042–0.0046 m/s², temas kopması 0; S500 ayakları eğriyi izleyen konveks parçalar + tabanda 2 cm kutu)
**Bağlam:** K62 ek'te zemine değen konveks parçanın tamamı eksen hizalı kutuya çevrilmişti. S500 V2'nin eğri ayaklarında
bu kutu ayak ile gövde arasındaki boşluğu da dolduruyordu (açık bulgu).
**Karar:** Zemine değen parça z = zemin + 2 cm düzleminde ikiye ayrılır. Alt dilim, parçanın o dilimdeki kesitinin xy
sınırlarıyla ortak tabanlı kutu olur (kararlı kutu–düzlem teması korunur). Üst kısım konveks kalır: parçanın üstteki
köşeleri ile kenarların kesit düzlemini deldiği noktaların konveks zarfı (konveks ∩ yarı uzay konvekstir, ek bağımlılık
gerekmez; trimesh'in slice_plane kapaması shapely istiyor). Parça 2 cm'den kısaysa ya da üst kısım dejenere ise eski
davranış (bütün parça kutu).

## K67 – PX4 autotune yaw evresi zaman aşımı: zayıf uyarım (2026-12-19)
**Durum:** Kabul (VM deneyi, X500 STEP ataletli katalog modeli, MC_AT_APPLY=0, GUI açık)
**Bağlam:** K59'da autotune yaw evresi 20 s zaman aşımıyla FAIL oluyordu. PX4 yaw evresi 5 sys-id katsayı varyansının
hepsi < 50 olunca biter; uyarım MC_AT_SYSID_AMP × 1/(MC_YAWRATE_P·MC_YAWRATE_K) (mc_autotune_attitude_control.cpp).
**Bulgu:** AMP 0.7 ve 1.5'te yaw FAIL (20 s sonunda en büyük varyans 1217 / 391), 3.0'da 7.5 s'de bitti ve COMPLETE.
3.0'da yaw ±30°, motor komutu 0'a doyuyor (SITL'de kararlı, gerçek araçta güvenli değil). Roll/pitch tanımlaması
genlikten bağımsız (%1). Yeni STEP ataleti ölçülen |H| oranlarıyla %0.3 içinde (roll 1.118/1.115, pitch 1.065/1.064,
yaw 0.997/0.997).
**Karar:** Varsayılan 0.7 değişmez. Yaw tanımlaması gerekirse yalnız SITL'de AMP 2.0–3.0 ya da uçuş log'undan en küçük
kareler (K59'da R² 0.99). Gerçek araçta yüksek genlik kullanılmaz.

## K68 – CAD-to-SIM v0.3 ile drone-v tamamlayıcı mimari (2026-12-19)
**Durum:** Öneri (inceleme; yeni modül kodlaması kullanıcı onayıyla)
**Karar:** `docs/arastirma/cad-to-sim-entegrasyon.md`. CAD-to-SIM şartnamesi drone-v'nin veri dönüşüm katmanına kabul
ölçütü olarak uygulanır; araç üretimi drone-v'de kalır. Pydantic tek şema kaynağı; CAD-to-SIM şemaları dış sözleşme
olarak dışa aktarılır. Eksikler: itki fit raporu (row_id, input_sha256, status_by_use, bulgu kodları), profil alanları,
manifest revizyon/yayın durumu, STEP için BRepGProp çapraz kontrolü.

## K69 – CAD-to-SIM statik itki raporu (`dronev itki-rapor`) (2026-12-19)
**Durum:** Kabul (birim testler; CAD-to-SIM altın kaydı N1 toleransıyla birebir)
**Bağlam:** K68'in ilk eksiği: itki kaydı sonucu ve kökeni taşıyor, CAD-to-SIM FR-03/04'ün istediği satır soy zinciri ve
kullanım başına durum yok.
**Karar:** `dronev/itki_rapor.py`, rapor şeması 0.2.0 (`static_run`, `origin-ols-v1`). İki giriş: CAD-to-SIM
`static-si-v1` CSV + profil, ve drone-v `veri/ham/*.json` (profil ham meta'dan: `rpm_dayanagi=mekanik_olcum` →
mechanical, yoksa unknown; tork dayanağı `tork_dayanagi=mil_torku` yoksa unknown; itki_g → N, gf=0.00980665).
Kurallar FR-02/04'ten: sıfır hız ZERO_SPEED; boş kanal NO_F/NO_Q; hatalı hücre BAD_NUMBER (inspect review, kanal
rejected); pozitif hızda negatif değer SIGN_CONFLICT; hız kanıtı yok SPEED_UNKNOWN (fitler incomplete); aggregate/forward
WRONG_SCOPE (rejected); tork dayanağı yok MISSING_INPUT (tork/çift incomplete); onaylı hız sınırı yok MISSING_LIMIT
(gazebo_mapping incomplete); fit varsa en iyi review (SYNTHETIC/UNVALIDATED). Öncelik rejected > incomplete > review.
CAD-to-SIM örnek dosyaları ve şemaları `tests/veri/cad_to_sim/` altında (kullanıcının kendi sentetik belgeleri).
**Bulgu:** 60 ham tablonun hiçbirinde mekanik hız kanıtı (`rpm_dayanagi`) yok: CAD-to-SIM kurallarıyla 60/60 itki
fiti `incomplete` (SPEED_UNKNOWN). drone-v bu tabloları köken `beyan`/`tahmin` etiketiyle kullanmayı sürdürür
(K42); rapor, hangi kaydın fiziksel aktarım için kanıt eksik olduğunu makinece okunur kılar. Üreticilerin test yöntemi
sayfaları teyit edilirse `rpm_dayanagi` doldurulur (K40 açık işi).

## K70 – Paket manifestinde revizyon, yayın durumu ve itki raporu özeti (2026-12-19)
**Durum:** Kabul (birim test)
**Bağlam:** K68'in üçüncü eksiği: CAD-to-SIM manifesti (`revision`, `policy_revision`, `publication_status`) ile K39
manifesti arasındaki fark; ayrıca K68'de önerilen katman sınırı (araç katmanı itki kaydının aktarım durumunu görsün).
**Karar:** `dronev_manifest.json`'a `revizyon` (dosya (yol, sha256) listesinin sha256'sının ilk 16 hanesi: aynı içerik
aynı revizyon), `politika_revizyonu` (`dronev-<sürüm>`), `yayin_durumu` (her zaman `local_only`; dış yayın kullanıcı
kararı, FR-07) ve `itki_raporu` (ham tablo varsa K69 raporunun input_sha256'sı, status_by_use ve bulgu kodları) eklenir.
`paket-dogrula` revizyonu yeniden hesaplar. Manifest sürümü değişmez (alanlar eklendi, eski manifestler geçerli).
Üretim, itki raporu durumuna göre durdurulmaz: bugün 60/60 tablo SPEED_UNKNOWN; durdurmak bütün katalogu kapatırdı.
Durum pakette görünür, karar kullanıcıda.

## K71 – STEP B-rep kesin hacim çapraz kontrolü (`kutle-ozellikleri --brep`) (2026-12-19)
**Durum:** Kabul (sentetik STEP testi; gerçek X500 STEP VM'de aşağıda)
**Bağlam:** K68'in dördüncü eksiği. K60 kütle özellikleri cascadio'nun üçgenlediği ağdan hesaplanıyor; CAD-to-SIM
STEP için OCCT BRepGProp ile analitik yüzeyden kesin hacim istiyor.
**Karar:** `dronev/mesh/brep.py`: OCP `STEPControl_Reader` + `BRepGProp.VolumeProperties` ile her katının hacmi, CoG'si
ve birim yoğunluklu ataleti (OCCT çıktı birimi `xstep.cascade.unit`'ten metreye). Katılar ağ parçalarıyla CoG
yakınlığı (2 mm) ve hacim benzerliğiyle eşlenir; toplam ve parça bazlı göreli hacim farkı raporlanır. Ağ hesabı kayıtta
kalır (kütle/atalet yolu değişmez); B-rep yalnız kontrol. OCP isteğe bağlı (`pip install .[brep]`, cadquery-ocp-novtk;
aarch64 tekerleği var). Sentetik STEP: B-rep hacmi analitik değere 1e-9 içinde eşit; ağ %0.026 küçük (borular %0.05).
**VM (X500 V2 STEP, depo dışı):** OCP aarch64 `--no-deps` sorunsuz (numpy 1.26 korunur), 18.8 s, 1.3 GB. 244 katı,
223 eşleşti. Toplam hacim B-rep 574.56 cm³, ağ 570.42 cm³ (−%0.72; eşleşenlerde ortalama −%0.19; en büyük M3 vida
−%4.9, üçgenleme kaybı). Eşleşmeyen 21: 5 açık ağ parçası (MAO-JIAO ×4, XT60 kablo; ağ hesabında zaten dışarıda) ve
16 M3×38 vida (hacim aynı, B-rep CoG ağdan vida ekseninde sistematik 8.32 mm aşağıda: alt montaj yerleşiminin iki
okuyucuda farklı uygulanması ya da çift temsil olabilir, doğrulanmadı; kütle etkisi 16×0.4 g, CoG etkisi < 0.1 mm).
Sonuç: K60 ağ yolu X500 için %1 altında hacim hatası taşıyor; K53 kütle ölçeği (beyan kütleye) bu farkı zaten emiyor.
Açık iş: M3×38 grubunun yerleşimi XCAF ile ayrıca denetlenebilir.

## K72 – ros2-agent-kit'ten proje düzeyi ajan kapıları ve kanıt defteri (2026-12-19)
**Durum:** Kabul (sercan isteği: "uygun olanları proje seviyesinde entegre et")
**Karar:** `docs/arastirma/ros2-agent-kit-degerlendirme.md`. Eklenti kurulmaz (global ayar, ROS'a özgü); fikirler
`araclar/ajan_kapisi.py` (stdlib, Apache-2.0 kaynaktan kopya değil, yeniden yazım) ve `.claude/settings.json` kancalarıyla
uygulanır: DV0 oturum özeti, DV1 commit gizlilik taraması + `--no-verify` yasağı, DV2 korunan dallara zorla push engeli
(kanıtsız push yalnız uyarı), DV3 PR açma/birleştirme tam pytest kanıtı ister, DV4 üretilmiş SDF elle düzenlenmez,
DV5 ruff + veri `kaynak` uyarısı, DV6 kanıtsız "testler geçti" iddiası bir kez geri çevrilir. Kanıt özeti git tree
nesnesidir (commit'ten bağımsız). Skill'ler: dogrulama, kod-inceleme, pr-hazirla, dal-temizlik; alt ajan: denetci.
**Gerekçe:** Proje ilkesi "ölçülen/hesaplanan/varsayılan ayrımı"nın ajan raporlarına uygulanması; CLAUDE.md'deki
gizlilik ve "SDF elle düzenlenmez" kurallarının yazılı kural olmaktan çıkıp denetlenmesi.

## K73 – GitHub Actions test iş akışı (2026-12-19)
**Durum:** Kabul
**Bağlam:** Depoda CI yoktu; testler yalnız geliştirme kabında ve VM'de koşuyordu (K72 kanıt defteri yerel).
**Karar:** `.github/workflows/testler.yml`: push (main, ajan-tasarimi), PR ve elle tetiklemede tam `pytest -q`.
Matris `ubuntu-24.04-arm` (sercan'ın UTM ARM64 VM'ine en yakın) ve `ubuntu-24.04`; Python 3.12; NumPy 1.26.4 kısıt
dosyasıyla sabit (CLAUDE.md VM kuralı) ve sürüm doğrulanır. Ekstralar mesh, step, dev; OCP (B-rep, K71) kurulamazsa ilgili
testler atlanır. Gazebo/PX4 SITL testleri kurulum olmadığı için CI'da atlanır; SITL kabulü VM'de kalır.
## K74 – Atalet zarfı kontrolü ve CAD-to-SIM T08/T18/T19/T25 sınamaları (2026-12-19)
**Durum:** Kabul
**Bağlam:** CAD-to-SIM TESTLER'de drone-v'de karşılığı olmayan kurallar: T25 (PSD olsa bile aracın boyutuyla uyumsuz
atalet, "zarf ihlali"), T08 (kutu, döndürme, taşıma kesin örneği), T18/T19 (itki raporu tek hız, hız dayanağı).
**Karar:** Fizik kapısına `atalet_zarfi`: tr(I) ≤ 2·m·R², R = CoG'den çarpışma kutusu köşeleri, rotor diski kenarı
(hardpoint + pervane yarıçapı) ve bileşen konumlarının en uzağı (bütün kütle bu kürede olduğundan sınır kesin). Katalogdaki
20 seçimli gövdenin hepsi geçiyor (sınırın %10–19'u). T08 ve T25 `tests/test_fizik.py`'de; T18, T19 `test_itki_rapor.py`'de.
İtki raporu profil alanlarını 0.2.0 sayımlarına göre denetler (şema dışı yazım dosya hatası).

## K75 – Tek parça mesh'ten CAD taslağı (2026-12-19)
**Durum:** Kabul (birim test + VM GUI açık uçuşu geçti)
**Bağlam:** CAD'den otomatik üretim (K64) yalnız parçalı STEP'te (X500) denenmişti. Open-UAV `f450.dae` (MIT) tek
geometri; plaka/kol ayrımı yapılamadığı için gövde kutusu bütün araç çıkıyordu.
**Karar:** Sahnede tek geometri varsa bağlı bileşenlerine ayrılır (her bileşen bir parça, ad ve malzeme mirası).
Kapalı yüzey payı K53 kapısının altındaysa kol kütle oranı malzemeden hesaplanmaz, 0.45 tahmin (eskiden yalnız kapalı
parçalardan 0.147 çıkıyordu). F450 DAE taslağı: hardpoint ±0.1597 (katalog ±0.1597), quad_x, yönler doğru, 3 gövde
plakası, gövde kutusu 0.18×0.12×0.045 (katalog 0.116×0.116×0.039; alt PCB plakasının uzun kenarı dahil), atalet
parametrik (kapalı %24). Seçim T-Motor MN2212 920KV 9.5" + 3S 3300, 1.09 kg, itki oranı 0.46.
**SITL (VM, GUI açık):** taslak → `olustur` → `kur` → kabul uçuşu geçti; hover gazı 0.4634 / PX4 0.4625 (katalog F450
ile birebir), z std 9.9 mm, xy maks 5.7 cm, yerde ivme std 0.0045, temas kopması yok, çift motor yok. Taslak orijini
(3 plakanın orta düzlemi) katalog F450 orijininden 2.49 cm aşağıda; hardpoint z ve çarpışma merkezi aynı farkla
tutarlı. Açık: katalog F450 orijini taslak tanımına çekilmedi (uçuşu etkilemiyor).


## K76 – CAD taslağı ↔ katalog çapraz denetimi (2026-12-19)
**Durum:** Kabul
**Bağlam:** CAD → kayıt zinciri (K64/K75) yalnız X500 STEP'inde ve F450 DAE'sinde denenmişti. Katalogdaki gerçek mesh'li
6 gövdenin (parçalı DAE/SCAD montajları, tek parça DAE, bir hexa) her biri aynı zincirden geçirilebilir.
**Karar:** `dronev cad-capraz [id...]`: parçalı kayıtta parçalar kaydın montaj pozlarıyla adlandırılmış düğümler olarak
GLB sahnesine dizilir (önbellek `capraz/`), `cad_taslagi` kaydın beyan kütlesi/MTOW/vida aralığıyla çalıştırılır;
düzen, motor yarıçapı, hardpoint z ve gövde kutusu kayıtla karşılaştırılır. Kayıt değişmez, çıktı rapordur. Ölçüt:
düzen aynı ve |Δr| ≤ max(%3, 6 mm); 6 mm K61 geometrik tespitin gerçek mesh'lerde ölçülen doğruluğu.

| Gövde | Kaynak | Düzen | r taslak / kayıt (m) | Δr | Δz hardpoint |
|---|---|---|---|---|---|
| DJI F330 | ctu-mrs parçalı DAE | quad_x | 0.1591 / 0.1642 | −5.1 mm (%3.1) | 0 |
| DJI F450 | Open-UAV tek DAE | quad_x | 0.2258 / 0.2258 | 0 | +24.9 mm |
| DJI F550 | ctu-mrs parçalı DAE | hexa_x | 0.2685 / 0.2735 | −5.0 mm (%1.8) | 0 |
| Holybro S500 V2 | DroneSkeleton SCAD | quad_x | 0.2376 / 0.2349 | +2.7 mm (%1.1) | −7.3 mm |
| Holybro X500 V2 | PX4 tek DAE | quad_x | 0.2467 / 0.2523 | −5.6 mm (%2.2) | +24.7 mm |
| Tarot 650 Sport | ctu-mrs parçalı DAE | quad_x | 0.303 / 0.300 | +3.0 mm (%1.0) | −30.6 mm |

**Bulgular:** Düzen 6/6 doğru (hexa dahil). Motor yarıçapı kayıttan en çok 5.6 mm ayrışıyor; kayıtlar üreticinin beyan
dingilinden (F330 0.165, F550 0.275, T650 0.300 m), taslak motor yuvası yüzeyinin alan merkezinden. F330/F550/X500'de
taslak 5 mm içeride: yuva plakası kol tarafına uzadığı için alan merkezi içe kayıyor. Delik merkezlerinden (vida
deliği çiftleri) eksen bulma denendi: kol üzerindeki kablo/hafifletme delikleri karıştığı için daha kötü sonuç verdi,
elendi. Δz farkları orijinden değil hardpoint z tanımından (inceleme, 2026-12-19): orijin her iki tarafta plaka
yığınının orta düzlemi (K45 kuralı). Katalogda F450 (0.019) ve X500 (0.011) hardpoint z'si motor yuvası üst yüzü,
Tarot (0.032) motor üstü (`veri/katalog/cad/*.json` olcumler); taslak ise `montaj_yuksekligi` ile hardpoint çevresinde
2 cm içindeki en üst noktayı alır: motorları adsız içeren tek parça mesh'lerde (F450, X500 DAE) bu motor üstüdür
(+25 mm), motorsuz Tarot parçalarında yuva yüzüdür (−31 mm). Hat mesh'i hardpoint'e göre hizaladığından görsel ve uçuş
değişmez (K75/K76 uçuşları). Açık iş: hardpoint z tanımını kayıtlarda tekleştirmek (yuva yüzü önerilir; motor üstü
ayrı alan) ve taslakta adsız motor gövdesini ayırt etmek; kayıt + SITL tablosu birlikte değişeceği için ayrı iş.

**SITL (VM, GUI açık) – F550 hexa, CAD montajından taslak:** taslak hexa_x, yönler M1..M6 CW CCW CW CCW CCW CW (katalogla
aynı; KM toplamı 0), hardpoint z birebir. Taslak olduğu gibi `olustur`'dan geçemedi: (1) pervane sınırı 0.8×komşu
kuralıyla 8.5" çıktı, bu sınırda fizik kapısından geçen bileşim yok; (2) `--yol-kaydi` verilmeyince göreli mesh yolu
depo `veri/` altında arandı. İkisi K77'de düzeltildi. Geçici kopyada pervane 10" (beyan) yapılınca seçim katalogla
aynı (Air2216 II 920KV T1045 + 4S 10000, 2.094 kg) ve kabul uçuşu geçti: hover 0.2631 / PX4 0.2629 (katalog 0.2631 /
0.2628), z std 9.5 mm, xy maks 4.5 cm, RTF 0.975 / 0.863, yerde ivme std 0.0046, temas kopması 0. Taslakta kol kütle
oranı malzemeden hesaplandı (0.684, girdisi tipik yoğunluk) ve atalet katalogdan ~%9 büyük çıktı; katalog 0.45
tahminini kullanıyor (ölçüm olmadan hangisinin doğru olduğu bilinmez).

**Ek – mesh'i olmayan 15 gövde için açık lisanslı CAD araması (2026-12-19):** Aranan kaynaklar ve sonuç:
Gazebo Fuel (tarot/hexa/octo/s1000/s900/f450 sorguları: yalnız x500 türevleri ve X3/X4 genel modelleri, katalog
gövdesi yok); GitHub depo araması (Tarot 680/690, ZD550/680, S1000/S900, Hexsoon EDU450/650: bulunan depolarda gövde
CAD'i yok ya da lisans yok — lisanssız depo kullanılamaz); ctu-mrs (yalnız katalogda olan F330/F450/F550/T650/X500 ve
katalogda olmayan T-Drones M690B; M690B'nin rotor ofsetleri 0.245×0.26 m asimetrik, beyan dingille doğrulanamadığı
için eklenmedi). Printables ve Thingiverse bu ortamdan erişilemiyor (site tarayıcı olmayan istemciye 403; UA taklidi
yapılmaz). GrabCAD modellerinin lisansı ticari kullanıma açık değil (CLAUDE.md: kullanılmaz). Sonuç: 15 gövde
parametrik görselle kalır; açık iş: üreticiden (Holybro/Hexsoon/Tarot) resmi STEP veya kullanıcının elle eklediği
lisanslı dosya gelirse `cad-taslak` + `cad-capraz` zinciri hazır.

## K77 – Pervane üst sınırı ve taslak mesh yolu (2026-12-19)
**Durum:** Kabul
**Bağlam:** K76 F550 hexa uçuşunda taslağın pervane sınırı 8.5" çıktı (0.8 × komşu motor mesafesi; hexa'da komşu
mesafe = r). DJI F550'nin beyanı 10" ve bu sınırda geçerli bileşim yok. 0.8 katsayısının dayanağı yoktu.
**Karar:** Beyan yoksa sınır = komşu motor mesafesi − 15 mm uç açıklığı, 0.5" aşağı yuvarlanır
(`sabitler.pervane_ust_siniri_inc`; `cad-taslak` ve keşif taslağı ortak). 15 mm katalog beyanlarından: 17 beyandan
16'sında uç açıklığı ≥ 14.8 mm (F550 19.4, S1000 18.8, Tarot 680 Pro 17.2, Tarot 690 14.8, ZD850 18.6 mm; istisna ZD550
8 mm). Sonuç üst sınırdır (F450 11.5", beyan 10"), köken `tahmin`; `cad-taslak --pervane` beyanı alır (köken `beyan`).
Uyarı: CAD'den ölçülen F550 yarıçapı 5 mm kısa olduğundan (K76) taslakta sınır 9.5" çıkar; üretici beyanı verilmeli.
`cad-taslak` mesh yolunu `--veri` köküne göre göreli yazar; dosya kök dışındaysa mutlak yol yazar ve depoya eklemeden
önce taşınması için uyarır (depo herkese açık).
**Ek (VM teyidi):** `olustur`/`uret`/`kur --build` paket yazımına `--veri` kökünü geçirmiyordu; göreli mesh yolu depo
`veri/` altında aranıyordu. Düzeltildi (`paket_yaz(..., veri_koku=a.veri)`), kopya veriyle test eklendi. Teyit uçuşu
(F550 taslak, `--pervane 10`, göreli yol): hover 0.2631 / PX4 0.2628, z std 6.8 mm, xy maks 3.7 cm, geçti.
`--pervane` verilmezse sınır 9.5" (CAD yarıçapı 5 mm kısa) ve katalogda bu sınırda kapıdan geçen çift yok: 9 uyumlu
çiftin hepsi 7–9.5" FPV motoru, hover itki oranı 0.10–0.20 (< %25). Eksik veri: 2216 sınıfı 9–9.5" itki tablosu.


## K78 – Köken yayılımı (dayanak) ve fiziksel varsayım denetimi (2026-12-19)
**Durum:** Kabul (dayanak); denetim önerileri onay bekliyor
**Bağlam:** sercan bütün fiziksel tahminlerin ve sabitlerin denetlenmesini, özellikle K75'teki 0.45 kol kütle oranının
dayanağının araştırılmasını ve tahmini girdiden hesaplanan bir değerin yalnız "hesap" etiketiyle belirsizliğini
kaybetmesinin önlenmesini istedi. Rapor: `PHYSICAL_ASSUMPTIONS_AUDIT.md`; analiz: `araclar/belirsizlik_analizi.py`.
**Karar:**
- `Sase` ve `ItkiCifti`'ye isteğe bağlı `dayanak: {alan: [alan:<ad> | sabit:<AD> | varsayim:<ad>]}`. Etkin köken:
  `hesap` alanında girdilerin en zayıfı; tahmin girdili hesap alanları fizik uyarısında ve `koken-ozeti`'nde
  (`hesap←tahmin`) ayrıca görünür. Etiket dosyada değişmez; sabitlerin kökeni `dronev/sema/dayanak.py` SABITLER'de.
- `cad_taslak` yoğunluktan hesaplanan boş kütle, kol oranı ve atalet için dayanağı yazar; 0.45 adlandırıldı
  (`KOL_KUTLE_ORANI_VARSAYILAN`, değer aynı). X500 V2 ve F550 atalet/CoG dayanağı eklendi. S1000/S900 türetilmiş boş
  kütle ve kol oranı `beyan` → `hesap` (K42 tanımı).
- 0.45 değiştirilmedi. Veri: karbon boru 0.36–0.44 (X500 STEP, S900, S1000), kalıp plastik 0.61–0.74 (F550, F330).
- Devir dayanağı: 60/60 ham tabloda rpm_max/(KV·V) 0.53–0.92; elektriksel devir dışlandı. kf'ye "devir bilinmiyor"
  dayanağı eklenmedi (her build'e anlamsız uyarı olurdu).
**Açık (onay gerekir):** kol oranı malzeme sınıfı değerleri; boş kütle regresyonu `1.96·D^2.04`; ESC konumu ve
S1000/S900 ESC çift sayımı; pervane ataleti m·r²/3; Strict/Engineering/Prototype doğruluk modları; `rpm_dayanagi:
kv_tutarli`.

## K79 – Doğruluk modları ve ESC kütle kapsamı/konumu (2026-12-19)
**Durum:** Kabul (birim test); S1000/S900 VM SITL tekrarı açık
**Bağlam:** K78 denetiminin önerileri. Koordinatör kararı: ESC çift sayımı düzeltilir; Strict/Engineering/Prototype
modları varsayılanı değiştirmeden eklenir; kol oranı, boş kütle formülü ve ESC konumu varsayılanları ölçüm gelene
kadar değişmez.
**Karar:**
- `DroneBuild.dogruluk_modu` (yoksa prototype) ve `--dogruluk` (`fizik`, `uret`, `olustur`). strict: kritik
  alanların etkin kökeni (K78) tahminse `dogruluk_strict` kalır. engineering: Monte Carlo (n=400, tohum 79) ile
  bütün kapıları geçme olasılığı ≥ 0.95 (`dogruluk_engineering`). prototype: ek kontrol yok, sonuç birebir eski.
  Monte Carlo `dronev/fizik/belirsizlik.py`'ye taşındı.
- `Sase.esc_bos_kutlede` (varsayılan false): true ise itki çiftinin ESC kütlesi eklenmez. DJI S1000 ve S900 kayıtları
  true (boş kütle üreticinin "ESC dahil" toplamından türetilmişti): S1000 5.100 → 4.908 kg (itki oranı 0.328 → 0.313),
  S900 4.638 → 4.542 kg (0.440 → 0.431); seçilen itki/batarya aynı.
- `Sase.esc_konumu` (hardpoint | kol_ortasi | govde, varsayılan hardpoint = önceki model).
**Bugünkü katalog:** strict hiçbir gövdede geçmez (batarya, ESC, pervane kütlesi tahmin); engineering F450, X500,
S900, S1000'de P = 1.00, F550'de 0.83 (hover alt sınırı).

## K80 – Gövdelerin önerilen/kit bileşenleri ve ARF boş kütlesinin çift sayımı (2026-12-19)
**Durum:** Kabul (birim test); EDU450, EDU650, S500 V2 VM SITL tekrarı açık
**Bağlam:** sercan: her gövdenin üreticisinin önerdiği veya kitle gelen motor/ESC/pervane/batarya listeleri var.
22 gövdenin üretici, kılavuz ve satıcı sayfaları tarandı; değer uydurulmadı, bulunamayan null.
**Karar:**
- `veri/oneri_bilesen/<sase_id>.json` (köken beyan; her bileşende `kaynak` https URL ve sayfa alıntısı zorunlu,
  `dronev/oneri.py`). `dronev oneri-ozeti` öneriyi bugünkü seçimle karşılaştırır (hücre, pervane ±0.5", KV ±%15) →
  `docs/katalog/oneri-bilesen.md`. Seçim ölçütü değişmedi: 58 karşılaştırmada 33 uyumlu, 25 uyumsuz, 2 öneri yok.
- `Sase.itki_bos_kutlede` (varsayılan false): beyan boş kütle motor+pervane+ESC dahil ARF kütlesiyse şase kütlesinden
  n·(çiftin motor+pervane+ESC) düşülür, bileşenler hardpoint'e konur; toplam = beyan + batarya + aviyonik. Kalan pay
  %25'in altındaysa bileşim reddedilir. Hexsoon EDU450 (870 g), EDU650 (1595 g) true; Holybro S500 V2 boş kütlesi
  0.311 kg tahmin → 0.782 kg beyan ARF + true. Aynı bileşimde EDU450 2.169 → 1.880 kg, EDU650 2.399 → 1.995 kg.
- Kapanan tahminler (5 alan): S500 V2 bos_kutle_kg; EDU450 ve Foxtech Hover 1 max_pervane_inc (kit pervanesi);
  koken-ozeti beyan %41 → %42.
**Kapanmayanlar:** itki çiftlerindeki ESC kütlesi (kit ESC'leri katalog çiftleriyle aynı ürün değil; beyanlı olanlar
DJI E305 27 g, S900/S1000 35 g, XRotor 40A 15/18.5 g); batarya kayıtları (boyut beyanı yok; EDU650 6S 12000 1545 g
var); DJI E300 2212 50 g beyanı katalogdaki `e2212` referans çiftine işlenmedi (faz-1 elle hesap testinin sabiti).
Hiçbir gövdede üretici itki tablosu yok (Foxtech için T-Motor MN3508 tablosu).

## K81 – Strict veri eksikleri: onaylanan veri ve yöntem düzeltmeleri (2026-12-19)
**Durum:** Kabul; VM SITL 18/20 geçti, EDU450 ve S500 V2 üretimde durdu → K82
**Bağlam:** `docs/arastirma/strict-mod-veri-eksikleri.md`. sercan önerilen seçeneği seçti (Ö1, Ö2, Ö3, Ö5, Ö6, Ö7).
Kabul kriteri gevşetilmedi; hiçbir tahmin yeniden etiketlenmedi.
**Karar:**
- Ö1: F550 motor vida aralığı [16] mm (kendi CAD ölçümü; eski [19,25] tahmini 2212 sınıfını dışlıyordu). F550
  engineering 0.83 → 1.00, seçim MN2212 V2 + Tattu 3S 5300.
- Ö2: 6 Tattu ürün bataryası (beyan kütle+ölçü). Seçimde kütlesi tahmin olan bataryaya 0.05 ceza (K44 kökeni cezası
  gibi): 20/20 gövde beyanlı batarya seçiyor.
- Ö3: yoğunluk dayanağı yalnız çok malzemeli gövdede (tek malzemede ρ ölçekte sadeleşir).
- Ö5: T1045 13 g ve AIR 20A ESC 21 g (aynı takım sayfası; ham `esc_beyan`). Diğer pervanelerin kütlesi kaynakta yok.
- Ö6: Monte Carlo batarya tahmini ±%25, beyan ±%2.5; kol oranı 0.30–0.80; engineering kararı Wilson %95 alt sınırı.
- Ö7: F330 kol oranı 0.743 (parametrik atalet +%3), F550 0.614 (atalet kayıtta, etkisiz).
**Sonuç:** strict hâlâ geçmez; kalan 4–7 alan montaj noktaları, pervane/ESC kütlesi, kol oranı, gövde kutusu, km.
Ö4 (ESC ayrı ürün kaydı) ve Ö8 (montaj ölçümü) açık.

## K82 – Kit kütlesine sığmayan çift seçimde elenir (2026-12-19)
**Durum:** Kabul; iki gövde VM'de GUI açık uçtu ve geçti (K81+K82 ile 20/20)
**Bağlam:** K81 VM kabulünde Hexsoon EDU450 ve Holybro S500 V2 `dronev olustur`da durdu: K80'in `kit_disi_sase`
denetimi (kit kütlesinden çift düşülünce şaseye < %25 kalıyorsa ret) `fizik_hesapla` içinde hata fırlatıyor, ama
`olustur`'un aday döngüsü yalnız `Katalog.coz` hatasını yakalıyordu. Seçici kit kütlesine sığmayan ağır 6S çifti
(EDU450: XRotor 3115, 0.792 kg; S500 V2: XRotor 2812, 0.603 kg) en iyi aday sanıp üretimi durduruyordu.
`orkestra.en_iyi_build` aynı hatayı zaten yakalıyordu; iki seçim yolu farklıydı.
**Karar:** `olustur` döngüsünde `fizik_hesapla` da `try` içinde; reddedilen bileşim aday olmaz, sıradaki adaya
geçilir. Eşik (%25) değişmedi.
**Sonuç:** EDU450 → SunnySky X2212 980KV + APC 9045 + Tattu 3S 5300 (1.445 kg, itki oranı 0.460); S500 V2 → aynı
çift (1.357 kg, 0.432).

## K83 – ESC ayrı ürün kaydı (strict raporu Ö4) (2026-12-19)
**Durum:** Kabul; ESC'si değişen 15 gövde VM'de GUI açık uçtu ve geçti (docs/sitl-kabul.md)
**Bağlam:** ESC kütlesi itki çiftinin alanıydı ve 61 çiftin 60'ında `5 g + 0.8 g/A × en yüksek akım` tahminiydi
(strict'te 17/20 gövdede kalan alan). ESC motor+pervane çiftinin parçası değil, ayrı bir üründür. Koordinatör kararı
(sercan kararı ona bıraktı): Ö4 uygulanır, Ö8 (montaj ölçümü) kullanıcı ölçümüne bağlı olduğu için açık kalır.
**Karar:**
- `veri/escler/` + `Esc` şeması (`sema/esc.schema.json`): hücre aralığı, sürekli akım, kütle (bir ESC), kablo dahil
  mi, kaynak alıntısı, alan kökeni. 5 üretici beyanlı kayıt: T-Motor AIR 20A (21 g, 3–4S, 20 A), T-Motor ALPHA 40A 6S
  (54.5 g, 6S, 20 A sürekli), Hobbywing XRotor 40A (18.5 g, 2–6S, 40 A), DJI E305 ESC (27 g, 3–4S, 20 A), DJI E310 ESC
  (43 g, 2–4S, 20 A). Kütleler kablo dahil.
- İtki çiftine `akim_max_a` (üretici tablosundaki en yüksek akım, beyan; `dronev katsayi` yazar, 56/61 çift).
  Uyum: hücre sayısı ESC aralığında ve sürekli akım ≥ `akim_max_a`. Akımı bilinmeyen çiftte uyum kanıtlanamaz:
  ESC eklenmez, çiftin tahmini kalır. Ek güvenlik payı uydurulmadı (üretici sürekli akımı sınırdır).
- `DroneBuild.esc_id` seçimlik. None = eski davranış (çiftin `esc_kutle_kg`); eski build dosyaları aynen çalışır,
  göç gerekmez. Verilirse `Katalog.coz` etkin çifti üretir: `esc_kutle_kg` ve kökeni ESC kaydından. Fizik, Monte
  Carlo ve strict kapısı aynı alanı okumaya devam eder. Manifestte `girdiler.esc`.
- Seçim: çift ve batarya önce, ESC'siz ölçütle (değişmedi). Sonra ESC eklenir: gövde üreticisinin önerdiği ESC
  (`oneri_bilesen` `esc.katalog_esc_id`; şimdilik Hover 1 → XRotor 40A), yoksa akımı karşılayan en küçük akım
  sınıfı, eşitlikte hafif olan. Fizik kapısından geçen ilk ESC alınır. ESC şase boş kütlesine dahilse (S1000/S900)
  ESC seçilmez. `olustur --esc` ile açıkça verilebilir.
- Alınmayanlar: Hobbywing XRotor 20A sayfası 40A ile birebir aynı ölçü/kütle tablosunu veriyor (sayfa hatası
  olası, kayda girmedi). XRotor Pro 40A sayfasında iki sürümün kütlesi (50/45 g) sürümle eşleştirilemedi. Holybro
  BLHeli S 20A (X500 V2/S500 V2 kiti) kütlesi üretici sayfasında yok. T-Motor MF9545 pervane sayfasında "3.36 g"
  9.5" plastik pervane için akla yatkın değil, kayda girmedi.
**Sonuç:** 16/20 gövdede ESC kütlesi beyan; strict'te ESC alanı 17 → 2 gövde (F550 MN2212 V2 ve Tarot 650 Sport
MN3508: akım tablosu yok). Çift ve batarya seçimi 20/20 aynı; toplam kütle 0–0.27 kg arttı (6S'de ALPHA 40A),
itki oranı 0.297–0.527 (kapı içinde). Engineering 20/20 geçiyor.


## K84 – Hardpoint z tek tanım: motor yuvası yüzeyi (2026-12-19)
**Durum:** Kabul
**Bağlam:** K76 çapraz denetiminde taslak ile kayıt arasında 25–31 mm hardpoint z farkı çıktı. İnceleme: (1) mesh hattı
hizalamada hardpoint çevresindeki (2 cm) en üst noktayı kullanıyordu; motor içeren mesh'te bu motor tepesi, vida başı
olan yuvada vida başıdır. (2) F450 Open-UAV DAE motorları içeriyor (yuva üstünde 2 cm boyunca r 14.2 mm silindir) ama
kayıt motor_dahil değildi ve hardpoint z yuva yüzüydü (0.019): motor tepesi 0.019'a oturduğu için gövde plakaları
base_link'in 24.9 mm altında kalıyor, temsili motor çanı mesh motorunun üstüne çiziliyordu. (3) Tarot 650 kaydı
hardpoint z'ye motor tepesini (0.032) yazmıştı, parçalarda motor yok: plakalar 30.3 mm yukarıda kalıyordu.
**Karar:** Hardpoint z = motor yuvası yüzeyi (K45); yalnız mesh motorları içeriyorsa (`motor_dahil`, K65) motor
tepesi. Hat hizalaması bunu izler: `motor_dahil` değilse K61 yuva katmanının z'si (`hat.yuva_yuksekligi`: her
hardpoint'in 2 cm içinde yüksek güvenli yuva, medyan), yoksa eski en üst nokta. `cad-taslak` adlandırılmış motor
parçası yoksa aynı yuva z'sini kullanır. Kayıtlar: F450 `motor_dahil: true`, hardpoint z 0.0471 (CAD ölçümü motor
üstü, veri/katalog/cad/dji_f450.json), çarpışma merkezi z −0.0211; Tarot 650 hardpoint z 0.0023 (CAD ölçümü motor
taban yüzü), çarpışma merkezi −0.108, otopilot/batarya üst/alt plaka yüzleri (+0.0147/−0.0129), payload aynı
geometriye göre −0.1374 (hepsi tahmin köken korunur).
**Sonuç (üretilen modelde plaka yığını orta düzlemi, base_link'e göre):** F330 −0.2, F550 0.0, S500 −0.7, X500 −1.7,
Tarot +0.9 (önce +30.3), F450 +3.2 mm (önce −24.9; 3. plaka alt PCB). K76'daki X500 Δz (+24 mm) taslağın PX4 HGD
mesh'inde tek plaka bulmasından: üretilen modelde X500 plakaları zaten yerinde. Testler: vida başlı yuva sentetik
mesh'i yuva yüzüne hizalanır; F450 paketinde temsili motor çizilmez.
**SITL (VM, GUI açık):** F450 / Tarot 650 / S500 yeniden üretilip uçtu, üçü geçti; seçimler ve hover gazları K66 ile
aynı (F450 0.4634, Tarot 0.4656, S500 0.465), z std 7.6–10.4 mm, xy maks 3.7–5.1 cm, yerde ivme std 0.0044–0.0046,
temas kopması 0. Görsel: F450'de yalnız mesh motoru + hemen üstünde pervane (ikinci çan yok); Tarot/S500'de temsili
çan yuva üst yüzünde, gömülme yok. Not: F450 iniş sonrası gyro tepesi 0.14 → 0.47 (tek tepe, ivme std ve temas
değişmedi; S500 K66'da da 0.46).

## K85 – ROS 2 + PX4 SITL uçtan uca entegrasyon test paketi, çekirdekten ayrı (2026-12-19)
**Durum:** Kabul
**Bağlam:** sercan uçtan uca entegrasyon testi istedi (ROS 2 keşfi, DDS, px4_msgs, sensörler, QoS/zaman/kayıp,
ENU/NED, Offboard, QGC, performans). Denetim: önceki SITL testleri yalnız MAVLink ile; Micro XRCE-DDS, ROS 2,
px4_msgs, QoS ve QGC VM'de kurulu ama hiç çalıştırılmamış; `tests/sim`'deki SITL testi yalnız `skip` taslağı.
**Karar:** `e2e/dronev_e2e` ayrı paket (setuptools `dronev*` bulmaz; rclpy/px4_msgs yalnız `ros_probe`/`offboard`'da).
Tek komut (`python -m dronev_e2e run`) bir SITL oturumu açar (ortam meşgulse açmaz, yalnız kendi süreç gruplarını
kapatır, PX4 kaynaklarına dokunmaz), T00–T10 testlerini koşar, sonuçları `results.json`'a yazar; çalıştırılmayan
test `gecti` olamaz (kodla). Alıcı rclpy `EventsExecutor` (MultiThreaded alıcıda %50–60 sahte kayıp üretti).
`PX4_PARAM_NAV_DLL_ACT=0` varsayılan (airframe'ler 2 ayarlıyor, GCS'siz hazır olmuyor). QGC testi çalışma zamanında
`mavlink start -t <QGC ip>` ile. Katalog: `e2e/kos_katalog.sh`. pytest: `-m ros2_sitl`, `DRONEV_E2E=1` ile.
**Sonuç (VM, GUI açık, 3 referans + 20 gövde):** 506 sonuç, 437 geçti, 24 kaldı, 45 atlandı. Keşif, DDS (gidiş-dönüş
p95 12–17 ms), px4_msgs, sensörler, QoS, frekans/kayıp, ENU/NED eksen kuralı, Offboard (tutma xy ≤ 0.14 m) ve
performans (RTF ort 0.94–1.02) her koşuda geçti; QGC referansta geçti. Kalanlar: EKF yaw yerde Gazebo'dan ~7° sapıyor
(T06c, 23/23; dönüşüm hatası değil), bir koşuda senkron ofseti 573 ms (T05c). Barometre PX4 v1.18'de ROS 2'ye
yayınlanmıyor (atlandı; MAVLink ile doğrulandı). Rapor `INTEGRATION_TEST_REPORT.md`.

## K86 – EKF yaw ~7° sapması: neden simülasyonda, düzeltme çekirdek dışında (2026-12-19)

**Bağlam:** K85 entegrasyon testlerinde T06c (mutlak yönelim, EKF ↔ Gazebo) 23/23 koşuda yerde ~7° ile kaldı.

**Bulgu (yalnız SITL, `dronev_e2e.yaw_deney`, rapor `INTEGRATION_TEST_REPORT.md` 6.1):** EKF yaw hatası her
koşuda `EKF2_MAG_DECL − D_sim` ile 0.03° içinde örtüşüyor. PX4 WMM sapması +3.41°. gz-sim 8.15 manyetometresi,
`spherical_coordinates` varken kendi tablosunu kullanıyor (+2.56°). NED vektörünü ENU pozla döndürdüğü ve GZBridge
`(−y, −x, z)` eşlemesi yaptığı için PX4 sapmayı −2.56° görüyor. VM'de öğrenilmiş `CAL_MAG0_XOFF` buna −1.05° ekliyor.
PX4 v1.18'de `EKF2_MAG_DECL` yalnız DECL_TYPE bit 1 ile kullanılıyor ve açılışta WMM ile bir kez eziliyor.

**Karar:** T06c ölçütü gevşetilmez ve "kaldı" kalır; neden raporda yazılı. PX4 kaynağı, dünya ve x500 modelleri
değiştirilmez (çekirdek koruma). Düzeltme upstream'e bağlı (gz-sim PR 2460 / GZBridge). Deneyler kalıcı yazdığı
EKF2 parametrelerini geri alır.

**Açık:** Y6'da koşu ortasında sapma verilince manyetometre çıktısının kayması ve z bileşeni farkı açıklanmadı.
