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
**Durum:** Kabul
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
