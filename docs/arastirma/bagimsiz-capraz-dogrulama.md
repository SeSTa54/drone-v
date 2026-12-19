# Bağımsız referanslarla çapraz doğrulama: X500 V2 ve 450 sınıfı

Tarih: 2026-12-19. drone-v main 2d2b56a. Yalnız rapor: model değerleri, eşikler ve kökenler bu karşılaştırmaya göre
değiştirilmedi. Bir referansın kendisi tahminse öyle yazıldı.

## 0. Özet
- **PX4'ün resmî x500 modeli X500 V2'nin ölçümü değil.**
  - Motor sabitleri RotorS'un AscTec Firefly heksakopter değerleri, birebir aynı: `motorConstant 8.54858e-06`,
    `momentConstant 0.016`, zaman sabitleri 0.0125/0.025 s, `rotorDragCoefficient 8.06428e-05`,
    `rollingMomentCoefficient 1e-06`. Yalnız `maxRotVelocity` 838 yerine 1000.
  - Gövde ataleti 2.0 kg'lık düzgün yoğunluklu bir kutunun formülü: 0.346 × 0.346 × 0.100 m kutu Ixx = Iyy = 0.02167,
    Izz = 0.0400 kg·m² verir.
  - Görsel mesh'ler 5010 motor ve 13" pervane gösteriyor. Holybro kiti 2216 KV920 motor ve 1045 pervaneyle geliyor.
  - Bu yüzden PX4 x500 bir **referans model** sayılır, bir **ölçüm** sayılmaz. Uyuşma ya da fark drone-v'yi
    doğrulamaz ya da çürütmez.
- **Motor konumu:** PX4 ±0.174 m, drone-v ±0.1784 m.
  - drone-v değeri Holybro'nun STEP montajından ölçüldü (K64). Fark 4.4 mm, %2.5.
  - PX4 değeri dingil 500 mm'den hesaplanan ±0.177 m'ye de tam uymuyor. Kaynağı belirtilmemiş.
- **Atalet:** 450 sınıfı tek ölçülmüş referansta (Salunkhe ve ark.) Izz'nin dönme yarıçapı drone-v'ye %2 yakın.
  - Ixx ve Iyy'de ölçüm drone-v'den %9–18 büyük. Aynı makalenin CAD değerleri ise drone-v ile örtüşüyor.
  - Makale ölçümle CAD arasındaki bu farkı açıklamıyor; ölçüm düzeneği (gimbal) kendi katkısını içeriyor olabilir.
- **İtki sabiti:** drone-v'nin 10" tablosundan D⁴ ile ölçeklenen kf, Salunkhe'nin 9.4×5 pervanede ölçtüğü değere %1
  yakın. Bu yöntemin dışında bağımsız bir uyuşma.
- **km/kf:** Aynı makalede ölçülen 0.0267 m, drone-v'nin 0.0146–0.0160 m'sinden %67–83 büyük. drone-v'de km tahmin.
  - Fark çözülmedi: makale tork ölçümünün belirsizliğini vermiyor, düzenek kaldıraçlı tartı.
- **Holybro'nun yük beyanı:** "~1 kg yük, 4S 5000 mAh ile, %70 gazda". drone-v'nin kite en yakın yapılandırmasıyla
  tutarlı. Zayıf bir denetim: motor farklı ve gaz-itki eğrisi varsayılıyor (§4).

## 1. Kaynaklar ve neye dayandıkları

| Kaynak | Ne verir | Dayanak | Kullanılabilirlik |
|---|---|---|---|
| PX4 x500 (PX4-gazebo-models, v1.18'in sabitlediği bb0b9cf; `x500/model.sdf` main ile aynı, `x500_base` yalnız manyetometre gürültüsünde farklı) | kütle, atalet, rotor konumu, kf, km, zaman sabitleri | atalet: kutu formülü; motor: RotorS Firefly (ethz-asl/rotors_simulator `firefly.xacro`, master cd813b7) | referans model; ölçüm değil |
| Holybro X500 V2 PX4 geliştirme kiti sayfası (docs.holybro.com) | şase 610 g, 2216 KV920, 1045, BLHeli S 20A, "~1 kg yük @%70 gaz, 4S 5000" | üretici beyanı | beyan; ölçüm yöntemi yok |
| Salunkhe ve ark., "Design, Trajectory Generation and Control of Quadrotor Research Platform" (450 mm X, 1.12 kg, 9.4×5) | Ixx/Iyy (gimbal düzeneği), Izz (bifilar), CAD ataleti, kf ve km (kaldıraç + lazer takometre) | ölçüm | ölçüm; gövde adı yok, motor adı yok |
| robokitchen (blog), bifilar | 0.958 kg, I_pitch 0.0112 kg·m² | ölçüm | gövde adı yok: zayıf |
| Leshikar ve ark., ICUAS 2021 (değiştirilmiş F450, asimetrik) | Ixx 54.7, Iyy 15.6, Izz 57.2 "kg·m²" | bileşik sarkaç | **kullanılamaz**: 2.5 kg'lık araç için birim hatalı ya da gövde değişmiş |
| NASA (Herz, 2025 sunumu), değiştirilmiş X500 V2 | 4.5 lb, CT 0.0117–0.0126, CQ 0.00137–0.00143, uçuş verisinden tanımlama | ölçüm (uçuş) | **karşılaştırılamaz**: APC 12×8E pervane, CT normalizasyonu sunumda tanımlı değil |

## 2. X500 V2: drone-v ve PX4 x500

drone-v seçimi: SunnySky X2220 980KV + APC 9047, Tattu 3S 5300, T-Motor AIR 20A (K83). Kite yakın yapılandırma:
T-Motor Air2216 II 920KV + T1045, Tattu 4S 5200. Kitteki Holybro 2216 KV920 katalogda yok.

| Parametre | drone-v seçim | drone-v kite yakın | PX4 x500 | drone-v kaynağı | PX4 kaynağı |
|---|---|---|---|---|---|
| Toplam kütle (kg) | 1.647 | 1.599 | 2.064 (gövde 2.0 + 4 × 0.0161 rotor) | şase 0.61 beyan + parça beyanları + 160 g aviyonik | yuvarlak değer, dayanak yok |
| Motor konumu xy (m) | ±0.1784 | ±0.1784 | ±0.174 | STEP montajından ölçü (K64) | dayanak yok |
| Rotor z, CoG'ye göre (m) | +0.023 | +0.025 | +0.058 | STEP (motor tepesi) | dayanak yok |
| Ixx / Iyy / Izz (kg·m²) | 0.0234 / 0.0240 / 0.0406 | 0.0212 / 0.0217 / 0.0362 | 0.0238 / 0.0239 / 0.0440 | şase: STEP hacim ataleti, beyan kütleye ölçekli (K60b); diğerleri nokta/kutu | kutu formülü + rotorlar |
| Dönme yarıçapı x / y / z (m) | 0.119 / 0.121 / 0.157 | 0.115 / 0.117 / 0.151 | 0.108 / 0.108 / 0.146 | – | – |
| kf (N·s²/rad²) | 8.33e-6 | 1.225e-5 | 8.549e-6 | üretici tablosundan uydurma (hesap) | Firefly |
| km/kf (m) | 0.0146 | 0.0137 | 0.016 | tahmin (C_P/C_T oranı) | Firefly |
| ω_max (rad/s) | 1052 | 1032 | 1000 | tablodaki en yüksek devir (beyan) | Firefly 838'den değiştirilmiş |
| En yüksek itki / motor (N) | 9.23 | 13.05 | 8.55 | – | – |
| Hover itki oranı | 0.438 | 0.300 | 0.592 | – | – |
| Zaman sabiti yukarı / aşağı (s) | 0.0125 / 0.025 | aynı | 0.0125 / 0.025 | **PX4'ten alındı (tahmin)** | Firefly |

Yorum:
- Dönme yarıçapları drone-v'de %4–11 büyük. Kütleler farklı olduğundan karşılaştırma dönme yarıçapıyla yapıldı.
  - PX4'ün kutu ataleti kütleyi kutunun içine düzgün yayar.
  - drone-v'de motorlar ±0.178 m'de nokta kütle, şase ataleti CAD hacminden geliyor.
  - Farkın yönü bu iki modelin farkıyla tutarlı. İkisi de ölçüm değil.
- PX4'ün 2.06 kg'ı, 0.59 hover oranı ve 13" mesh'i Holybro kitine uymuyor. Kitin kalkış kütlesi beyan edilmemiş.
  - drone-v'nin kite yakın hesabı (şase 610 g beyan, Air2216 II + T1045, 4S 5200, 160 g aviyonik) 1.60 kg.
- Zaman sabitleri iki tarafta da aynı kaynaktan geliyor (Firefly). drone-v bunu "tahmin" olarak işaretli tutuyor
  (`dogruluk.strict_uyarilari`).

## 3. 450 sınıfı: drone-v DJI F450 ve yayımlanmış ölçümler

drone-v: DJI F450 + DJI E2212 920KV + 1045 + Tattu 3S 5300 (DJI'nin kendi takımı, faz-1 referans çifti), 1.229 kg.
Seçilen yapılandırma (X2216III 880KV + 9045 + AIR 20A, 1.249 kg) aynı mertebede.

| Parametre | drone-v F450 (E2212) | Salunkhe ölçüm | Salunkhe CAD | robokitchen ölçüm | Fark (drone-v / ölçüm) |
|---|---|---|---|---|---|
| Kütle (kg) | 1.229 | 1.12 | 1.12 | 0.958 | – |
| Ixx (kg·m²) | 0.0116 | 0.0157 | 0.010 | – | – |
| Iyy (kg·m²) | 0.0122 | 0.0134 | 0.011 | 0.0112 (pitch) | – |
| Izz (kg·m²) | 0.0229 | 0.022 (bifilar) | 0.021 | – | – |
| Dönme yarıçapı x (m) | 0.097 | 0.118 | 0.094 | – | −18 % |
| Dönme yarıçapı y (m) | 0.100 | 0.109 | 0.099 | 0.108 | −9 % / −8 % |
| Dönme yarıçapı z (m) | 0.137 | 0.140 | 0.137 | – | −2 % |

- drone-v F450 ataleti parametrik model: şase boş kütlesi 0.282 kg beyan, kol oranı 0.45 tahmin. Kayıtta CAD ataleti yok.
- Izz, makalenin tek bifilar ölçümüyle %2 içinde.
- Ixx/Iyy ölçümü üç eksenli gimbal düzeneğinde yapılmış. Makalenin kendi CAD değerleri ölçümden %30 küçük ve drone-v
  ile örtüşüyor (%3 içinde). Makale bu farkı açıklamıyor. Gimbalin kendi ataletinin çıkarılıp çıkarılmadığı
  yazılmamış. Bu yüzden Ixx/Iyy farkı drone-v'nin hatası diye okunmamalı, çözülmemiş bir tutarsızlık.
- robokitchen gövde adı vermiyor (b = 0.235 m, 0.958 kg). Pitch dönme yarıçapı 0.108 m, drone-v 0.100 m ile aynı mertebede.

### İtki ve tork sabitleri (450 sınıfı)

| Parametre | drone-v | Salunkhe ölçüm (9.4×5) | Not |
|---|---|---|---|
| kf (N·s²/rad²) | E2212 + 1045: 1.300e-5. D⁴ ile 9.4"e ölçekli: 1.015e-5 | 1.10e-7 N/rpm² = 1.003e-5 | %1. Birim N/rpm² olarak okundu (makale birim vermiyor; ω² ile uydurma ve tablo değerleri bununla tutarlı) |
| km (N·m·s²/rad²) | 2.080e-7 (E2212, tahmin oran) | 2.94e-9 N·m/rpm² = 2.68e-7 | – |
| km/kf (m) | 0.0160 (E2212), 0.0146 (X2216III) | 0.0267 | ölçüm %67–83 büyük; drone-v km tahmin |

- kf uyuşması iki bağımsız yoldan gelen bir doğrulama: DJI'nin 1045 tablosu ve 9.4×5 pervanede kaldıraçlı ölçüm. Adım
  farkı (4.5 / 5) ve D⁴ ölçeklemesi (aynı C_T varsayımı) birkaç yüzdelik belirsizlik taşır.
- km/kf farkı büyük. km/kf = (C_P/C_T)·D/(2π) ilişkisiyle Salunkhe'nin değeri 9.4"te C_P/C_T ≈ 0.70 demek.
  - drone-v ≤11" için 0.40 kullanıyor: UIUC statik ölçümleri 0.36–0.42 (K35, `katsayi.cp_ct_varsayilan`,
    docs/arastirma/itki/uiuc.md). Salunkhe'nin değeri bu aralığın ~1.7 katı.
  - Makale tork ölçümünün belirsizliğini ve uydurma kalitesini vermiyor. Bu tek ölçümle drone-v'nin km'si değiştirilmez.
  - km yalnız yaw tepkisini etkiler, hover ve kütleyi etkilemez. Ölçüm gerektiren listede kalıyor (§5).

## 4. Holybro yük beyanıyla tutarlılık (zayıf)
Holybro: "Max payload ~1 kg (4S 5000 mAh @ %70 gaz)".
- drone-v kite yakın yapılandırma (Air2216 II 920KV + T1045, 4S 5200) 1.599 kg, motor başına en yüksek itki 13.05 N.
- 1 kg yükle toplam 2.6 kg olur. Hover itki oranı 2.6 × 9.81 / (4 × 13.05) = 0.49.
- İtki gazın karesiyle orantılı varsayılırsa (THR_MDL_FAC = 1 sınırı) %70 gaz yaklaşık 0.49 oran verir.
- İki sayı tutarlı. Ama motor farklı (T-Motor Air2216 II, kitteki Holybro 2216 KV920 değil), gaz-itki eğrisi
  varsayım, beyan "~". Bu bir doğrulama değil, çelişki olmadığını gösterir.

## 5. Sonuç ve açık kalanlar
- drone-v'nin X500 V2 değerleri PX4 x500'den farklı. PX4 x500'ün kendisi tahmin ve başka araçtan aktarma olduğu için bu
  fark bir hata işareti değil. PX4 x500 X500 V2'nin doğrulama referansı olarak kullanılmamalı.
- Bağımsız ölçümle uyuşanlar:
  - 450 sınıfında Izz (bifilar, %2).
  - kf (D⁴ ölçekli, %1).
- Çözülmeyen farklar:
  - 450 sınıfında Ixx/Iyy (ölçüm %9–18 büyük, aynı makalenin CAD'i drone-v ile aynı).
  - km/kf (ölçüm 1.7 kat).
- Köken değişikliği gerekmiyor: drone-v'de km ve zaman sabitleri zaten tahmin, atalet hesap←tahmin/beyan olarak
  işaretli.
- Ölçümle kapanacaklar (değişmedi): X500 V2 ve F450 için bifilar atalet (üç eksen), itki standında tork (km),
  motor zaman sabiti. Gerçek X500 V2'de PX4 autotune (K59/K67) ataleti dolaylı tanır.
- X500 V2 için atalet ölçümü yayımlanmış bir kaynak bulunamadı.
  - NASA'nın değiştirilmiş X500 V2 tanımlaması atalet vermiyor.
  - Aynı tanımlamanın itki katsayıları 12×8E pervaneyle elde edilmiş, CT normalizasyonu sunumda tanımlı değil.

## Kaynaklar
- PX4-gazebo-models x500: https://github.com/PX4/PX4-gazebo-models/blob/bb0b9cf974acf4f1bcb5f5fcf80b88841562dea9/models/x500_base/model.sdf ve .../models/x500/model.sdf (PX4 v1.18.0 alt modül işaretçisi bb0b9cf)
- RotorS firefly.xacro: https://github.com/ethz-asl/rotors_simulator/blob/master/rotors_description/urdf/firefly.xacro
- Holybro X500 V2 PX4 geliştirme kiti: https://docs.holybro.com/drone-development-kit/px4-development-kit-x500v2
- Salunkhe ve ark.: https://salunkhedurgesh.com/projects/main/resources/papers/raha16_salunkhe.pdf
- robokitchen bifilar: https://robokitchen.tumblr.com/post/99593827730/moment-of-inertia-with-respect-to-the-rollpitch
- Leshikar ve ark., ICUAS 2021: https://par.nsf.gov/servlets/purl/10318610
- NASA, değiştirilmiş X500 V2 tanımlaması (2025 sunumu): https://ntrs.nasa.gov/api/citations/20250008286/downloads/SageHerzSummer2025PresentationPDF.pdf
