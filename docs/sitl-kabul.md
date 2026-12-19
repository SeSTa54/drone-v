# Katalog SITL kabul tablosu (2026-12-19)

Kapsamdaki 20 gövde otomatik seçimle (`dronev olustur`) üretildi, `dronev kur` ile PX4 v1.18'e eklendi ve
Gazebo Harmonic 8.15 (ogre, GUI açık) altında Ubuntu 24.04 ARM64 VM'de uçuruldu. Senaryo: arming, 2.5 m'ye
kalkış, 20 s hover, iniş, disarm. F330, F550 ve S500 V2 gerçek 3D modelli sürümleriyle (K54, K55) ayrıca uçtu.
Yeni uçuş verisi değil, VM'deki özet dosyalarından (`kabul_20/ozet.json`, `kabul_20/mesh/ozet.json`) aktarıldı.

Sütunlar: kütle = model.sdf'teki linklerin toplamı; hover (üretim) = airframe'e yazılan `MPC_THR_HOVER`;
hover (PX4) = PX4 hover gazı tahmini, hover'ın son 10 s ortalaması; z std ve xy maks = 20 s hover penceresinde
dikey standart sapma ve en büyük yatay sapma; RTF = simülasyon hızı (1 = gerçek zaman).

| Model | Sürüm | Airframe | Rotor | Kütle (kg) | Hover (üretim) | Hover (PX4) | İrtifa (m) | z std (m) | xy maks (m) | RTF ort | RTF min | Sonuç |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| dji_f330_lipo_3s_5000 | parametrik | 4925 | 4 | 1.117 | 0.3004 | 0.2997 | 2.496 | 0.0061 | 0.063 | 0.973 | 0.753 | geçti |
| dji_f450_lipo_3s_3300 | mesh | 4903 | 4 | 1.092 | 0.4634 | 0.4625 | 2.526 | 0.0064 | 0.057 | 0.913 | 0.412 | geçti |
| dji_f550_lipo_4s_10000 | parametrik | 4928 | 6 | 2.094 | 0.2631 | 0.2628 | 2.581 | 0.0088 | 0.042 | 0.929 | 0.742 | geçti |
| dji_s1000_lipo_4s_5000 | parametrik | 4988 | 8 | 4.171 | 0.4647 | 0.4642 | 2.503 | 0.0073 | 0.046 | 1.013 | 0.803 | geçti |
| dji_s900_lipo_4s_5000 | parametrik | 4930* | 6 | 3.560 | 0.4504 | 0.4501 | 2.543 | 0.0095 | 0.050 | 0.953 | 0.787 | geçti |
| foxtech_hover1_lipo_6s_5000 | parametrik | 4950 | 4 | 1.708 | 0.4497 | 0.4492 | 2.580 | 0.0062 | 0.051 | 0.963 | 0.782 | geçti |
| hexsoon_edu450_lipo_4s_10000 | parametrik | 4967 | 4 | 2.169 | 0.4476 | 0.4472 | 2.499 | 0.0073 | 0.051 | 1.026 | 0.747 | geçti |
| hexsoon_edu650_lipo_4s_2200 | parametrik | 4910 | 4 | 2.399 | 0.4553 | 0.4550 | 2.470 | 0.0063 | 0.042 | 0.942 | 0.735 | geçti |
| hobbyking_q680_v3_lipo_6s_5000 | parametrik | 4905 | 4 | 1.766 | 0.4650 | 0.4645 | 2.476 | 0.0070 | 0.045 | 0.932 | 0.726 | geçti |
| holybro_s500_v2_lipo_4s_10000 | parametrik | 4932 | 4 | 1.655 | 0.4650 | 0.4650 | 2.459 | 0.0073 | 0.057 | 0.883 | 0.721 | geçti |
| holybro_x500_v2_lipo_4s_5000 | mesh | 4977 | 4 | 1.624 | 0.4563 | 0.4563 | 2.488 | 0.0067 | 0.052 | 0.861 | 0.801 | geçti |
| readytosky_s500_lipo_6s_5000 | parametrik | 4970 | 4 | 1.611 | 0.4242 | 0.4237 | 2.597 | 0.0130 | 0.038 | 0.934 | 0.721 | geçti |
| readytosky_zd550_lipo_4s_10000 | parametrik | 4931* | 4 | 1.970 | 0.4389 | 0.4384 | 2.513 | 0.0100 | 0.045 | 0.941 | 0.757 | geçti |
| readytosky_zd680_lipo_6s_5000 | parametrik | 4933* | 4 | 1.806 | 0.4755 | 0.4750 | 2.468 | 0.0061 | 0.062 | 0.965 | 0.715 | geçti |
| tarot_650_sport_lipo_4s_10000 | mesh | 4912 | 4 | 2.090 | 0.4656 | 0.4650 | 2.556 | 0.0076 | 0.055 | 0.925 | 0.780 | geçti |
| tarot_680pro_lipo_6s_10000 | parametrik | 4953 | 6 | 2.763 | 0.4851 | 0.4846 | 2.498 | 0.0063 | 0.066 | 0.932 | 0.756 | geçti |
| tarot_690_lipo_6s_10000 | parametrik | 4956 | 6 | 2.553 | 0.4483 | 0.4479 | 2.491 | 0.0047 | 0.049 | 0.937 | 0.815 | geçti |
| tarot_fy650_ironman_lipo_4s_10000 | parametrik | 4901 | 4 | 1.890 | 0.3583 | 0.3581 | 2.459 | 0.0060 | 0.048 | 0.964 | 0.753 | geçti |
| tarot_xs690_lipo_4s_10000 | parametrik | 4957 | 4 | 2.015 | 0.4490 | 0.4484 | 2.526 | 0.0113 | 0.055 | 1.002 | 0.783 | geçti |
| zd850_hexa_lipo_6s_5000 | parametrik | 4934* | 6 | 2.563 | 0.4501 | 0.4496 | 2.420 | 0.0050 | 0.052 | 0.912 | 0.782 | geçti |
| dji_f330_lipo_3s_5000 | mesh (K54) | 4925 | 4 | 1.117 | 0.3004 | 0.2998 | 2.551 | 0.0126 | 0.060 | 0.981 | 0.777 | geçti |
| dji_f550_lipo_4s_10000 | mesh (K54) | 4928 | 6 | 2.094 | 0.2631 | 0.2628 | 2.544 | 0.0083 | 0.080 | 0.968 | 0.793 | geçti |
| holybro_s500_v2_lipo_4s_10000 | mesh (K55) | 4932 | 4 | 1.655 | 0.4650 | 0.4650 | 2.489 | 0.0076 | 0.057 | 0.967 | 0.801 | geçti |

\* Otomatik airframe id'si dolu bir id'ye denk geldiği için o uçuşta elle verildi; K56'dan sonra `dronev kur`
boş id'yi kendisi seçer.

"Sürüm" sütununda mesh, o tarihte gövdenin gerçek 3D modelle üretildiğini (F450 K46, X500 K33, Tarot K49), parametrik
ise ölçülerden kurulan basit gövdeyi gösterir. F330, F550 ve S500 V2'nin parametrik satırları K54/K55 öncesi `main`
ile, mesh satırları `mesh-f330-f550` dalıyla üretildi.

## K58 sonrası yeni seçimler (GUI açık, aynı senaryo)

| Model | Airframe | Rotor | Kütle (kg) | Hover (üretim) | Hover (PX4) | İrtifa (m) | z std (m) | xy maks (m) | RTF ort | RTF min | Sonuç |
|---|---|---|---|---|---|---|---|---|---|---|---|
| dji_s1000_lipo_4s_10000 | 4951 | 8 | 5.100 | 0.3279 | 0.3280 | 2.540 | 0.0080 | 0.055 | 0.97 | 0.74 | geçti |
| dji_s900_lipo_6s_10000 | 4913 | 6 | 4.638 | 0.4445 | 0.4440 | 2.455 | 0.0052 | 0.058 | 0.96 | 0.79 | geçti |

S1000 kurulumunda otomatik id 4950 doluydu, K56 kuralıyla 4951 seçildi.

## Özet
- 20/20 gövde ve 3 mesh sürümü geçti; ULog'da uyarı yok.
- Üretilen hover gazı ile PX4'ün uçuşta bulduğu arasındaki fark en çok %0.24: kütle, itki katsayısı ve K38 itki
  eğrisi zinciri kendi içinde tutarlı. Bu, gerçek araçla uyum anlamına gelmez; itki verisinin çoğu beyan/tahmin
  (`docs/katalog/koken-ozeti.md`) ve fiziksel test düzeneği yok.
- `CA_ROTOR_COUNT`, SDF rotorları ve dönüş yönleri tutarlı: 13 quad, 6 hexa, 1 octo (S1000).
- Hover'da yatay sapma en çok 8 cm, dikey standart sapma en çok 1.3 cm; irtifa 2.42–2.60 m (hedef 2.5).
- RTF ortalaması 0.86–1.03. En düşük anlık değer F450'de 0.41; büyük olasılıkla önceki koşulardan asılı kalan
  Gazebo arayüz süreçleri, tekrar ölçülmedi.

## Açık bulgular
1. Airframe id çakışması (4 model) → K56 ile düzeltildi.
2. dji_s1000 seçimi 4.17 kg ve MN2806 13" motorlarla beyan MTOW'u (11 kg) taşıyamıyordu → K58 ile düzeltildi
   (yukarıdaki tablo).
3. F550'de tek aday var (itki oranı 0.26, T/W 3.8), F330'da itki oranı 0.30: alt sınıra yakın, kapıdan geçiyor.
4. Görünüm kontrolü kilit kapatıldıktan sonra yapıldı: bozulma/eksik parça/gömülme yok; parametrik gövdeler havada
   asılı görünüyordu → K57 kızak.

## CAD montajından doğrudan model (K64–K65, 2026-12-19)
Holybro X500 V2 STEP montajı (lisans belirsiz, yalnız ölçü; depo dışında) → `dronev cad-taslak` → `olustur` → `kur`,
GUI açık kabul uçuşu. Geçici veri kopyasında yapıldı, kataloğa girmedi.

| Aşama | Hardpoint xy (m) | Gövde kutusu (m) | Toplam (kg) | Hover (üretim / PX4) | z std (m) | xy maks (m) | RTF ort / min | Sonuç |
|---|---|---|---|---|---|---|---|---|
| K64 (ilk) | ±0.1587 | 0.25×0.145×0.081 | 2.37 (7", 6S) | – | – | – | – | uçtu, ölçü hatalı |
| K64 ek | ±0.1774 | 0.25×0.249×0.232 | 2.018 | 0.3934 / 0.3932 | 0.0073 | 0.048 | 0.99 / 0.87 | geçti |
| K64 ek 2 | ±0.1774 | 0.145×0.145×0.037 | 1.909 | 0.3939 / 0.3935 | 0.0094 | 0.043 | 0.99 / 0.87 | geçti |
| K65 | ±0.1774 | 0.145×0.145×0.037 | 1.909 | 0.3939 / 0.3935 | 0.0068 | 0.045 | 0.97 / 0.89 | geçti |

Katalog kaydı: hardpoint ±0.1784, gövde 0.144×0.144×0.032. K64 ek 2'den sonra atalet ve CoG katalogla birebir
(K60b ile aynı STEP), otopilot/batarya yüksekliği 5 mm içinde. Yerde ivme std 0.0045 m/s², temas kopması yok.
Mesh motor tespiti taslaktan 0.7 mm sapıyor.

Taslak seçimi (T-Motor Air2213 + 4S 10000 mAh, 1.91 kg) katalog seçiminden (SunnySky X2212 + 4S 5000, 1.62 kg)
farklı. Neden: taslağa `--mtow 3.35` beyan olarak verildi; katalogda aynı değer `tahmin` olduğu için K58 MTOW cezası
uygulanmıyor. X2212 seçimi 3.35 kg'da itki oranı ≈0.93 verdiğinden taslakta cezalanıyor. İki seçim de kendi
girdisine göre doğru; Holybro'nun beyan ettiği bir MTOW bulunmadıkça katalog kaydı değişmez.

### Tek parça açık lisanslı mesh'ten (K75, DJI F450, Open-UAV DAE, MIT)

| Kayıt | Hardpoint xy (m) | Toplam (kg) | Hover (üretim / PX4) | z std (m) | xy maks (m) | RTF ort / min | Sonuç |
|---|---|---|---|---|---|---|---|
| Taslak (K75) | ±0.1597 | 1.092 | 0.4634 / 0.4625 | 0.0099 | 0.057 | 1.01 / 0.93 | geçti |
| Katalog dji_f450 (K66) | ±0.1597 | 1.092 | 0.4634 / 0.4625 | 0.0075 | 0.047 | 0.99 / 0.87 | geçti |

Seçim aynı (MN2212 920KV 9.5" + 3S 3300). Taslak orijini katalogdan 2.49 cm aşağıda (plaka orta düzlemi); yerde
Gazebo z farkı da 2.49 cm, kayıt kendi içinde tutarlı. Yerde ivme std 0.0045, temas kopması 0, iniş sonrası aynı.

## K81 seçimleriyle toplu kabul (2026-12-19, main 0901bb1)
Senaryo `kabul_20` ile aynı (kalkış, 2.5 m, 20 s hover, iniş), GUI açık. K81 ile 20 gövdenin hepsinde seçim değişti
(çoğu batarya: Tattu ürün kayıtları). Model adları bataryayla değiştiği için hepsi yeni airframe id'si aldı.

| Gövde | İtki çifti | Batarya | Kütle kg | İtki oranı | Hover üretim / PX4 | Sonuç |
|---|---|---|---|---|---|---|
| dji_f330 | X2216III 1250KV + 8060 | Tattu 3S 5300 | 1.132 | 0.302 | 0.3045 / 0.3039 | geçti |
| dji_f450 | X2216III 880KV + 9045 | Tattu 3S 5300 | 1.217 | 0.426 | 0.4299 / 0.4297 | geçti |
| dji_f550 | MN2212 V2 920KV + 9545 | Tattu 3S 5300 | 1.623 | 0.454 | 0.4591 / 0.4583 | geçti |
| dji_s1000 | V4008 600KV + 15x5.5 | Tattu 4S 10000 | 4.998 | 0.319 | 0.3213 / 0.3213 | geçti |
| dji_s900 | V4008 600KV + 15x5.5 | Tattu 4S 10000 | 4.174 | 0.355 | 0.3582 / 0.3582 | geçti |
| foxtech_hover1 | MN4004 300KV + 15x5 | Tattu 6S 10000 | 2.385 | 0.460 | 0.4652 / 0.4654 | geçti |
| hexsoon_edu650 | MN2806 650KV + 13x4.4 | Tattu 4S 3700 | 2.116 | 0.467 | 0.4715 / 0.4709 | geçti |
| hobbyking_q680_v3 | MN2806 650KV + 13x4.4 | Tattu 4S 10000 | 1.990 | 0.439 | 0.4434 / 0.4429 | geçti |
| holybro_x500_v2 | X2220 980KV + 9047 | Tattu 3S 5300 | 1.635 | 0.435 | 0.4390 / 0.4389 | geçti |
| readytosky_s500 | MN2806 400KV + 12x4 | Tattu 6S 6000 | 1.746 | 0.455 | 0.4597 / 0.4592 | geçti |
| readytosky_zd550 | MN2806 650KV + 13x4.4 | Tattu 4S 10000 | 2.060 | 0.454 | 0.4590 / 0.4584 | geçti |
| readytosky_zd680 | MN2806 650KV + 13x4.4 | Tattu 4S 10000 | 2.030 | 0.448 | 0.4523 / 0.4517 | geçti |
| tarot_650_sport | MN3508 380KV + 15x5 | Tattu 4S 5200 | 2.038 | 0.447 | 0.4519 / 0.4516 | geçti |
| tarot_680pro | MN2806 400KV + 12x4 | Tattu 6S 10000 | 2.763 | 0.480 | 0.4851 / 0.4846 | geçti |
| tarot_690 | MN2806 400KV + 12x4 | Tattu 6S 10000 | 2.553 | 0.444 | 0.4483 / 0.4479 | geçti |
| tarot_fy650_ironman | Air2216 II 920KV + T1045 | Tattu 4S 10000 | 1.968 | 0.370 | 0.3733 / 0.3730 | geçti |
| tarot_xs690 | MN2806 650KV + 13x4.4 | Tattu 4S 10000 | 2.105 | 0.464 | 0.4690 / 0.4684 | geçti |
| zd850_hexa | MN2806 400KV + 12x4 | Tattu 6S 6000 | 2.698 | 0.469 | 0.4737 / 0.4732 | geçti |
| hexsoon_edu450 | X2212 980KV + 9045 (K82) | Tattu 3S 5300 | 1.445 | 0.460 | 0.4649 / 0.4644 | geçti |
| holybro_s500_v2 | X2212 980KV + 9045 (K82) | Tattu 3S 5300 | 1.357 | 0.432 | 0.4367 / 0.4362 | geçti |

- Hover gazı üretim/PX4 farkı en fazla %0.21; ULog'da hata/uyarı yok. Hover z std ≤ 0.0094 m, xy sapma ≤ 0.063 m.
  RTF ortalaması 0.95–1.01, anlık en düşük 0.73.
- F550 (K81 Ö1): itki oranı 0.263 → 0.454, itki/ağırlık 2.20.
- S1000/S900 K79 kütleleriyle, EDU650 K80 kit düzeltmesiyle uçtu.
- EDU450 ve S500 V2 ilk koşuda üretimde durdu: seçici kit kütlesine sığmayan 6S çifti seçiyordu. K82 (main f2a2dff)
  sonrası ikisi de uçtu ve geçti (z std 0.0087 / 0.0095 m, xy maks 0.054 / 0.046 m, RTF 0.99/0.78 ve 1.01/0.84).
  **Sonuç: 20/20 gövde geçti.**

## K83: ESC ürün kaydıyla kabul (2026-12-19, main 8cbdf68)
Çift ve batarya K81 ile aynı; ESC ayrı ürün kaydından (K83). ESC'si değişen 15 gövde GUI açık uçtu, senaryo aynı.
Kalan 5 gövde (F550, S1000, S900, Tarot 650 Sport, FY650) çiftin ESC değerini kullanıyor, model değişmedi.

| Gövde | ESC | Kütle kg (K81→K83) | İtki oranı (K81→K83) | Hover üretim / PX4 | z std m | xy maks m | RTF ort/min | Sonuç |
|---|---|---|---|---|---|---|---|---|
| dji_f330 | hobbywing_xrotor_40a | 1.132→1.110 | 0.302→0.297 | 0.2985 / 0.2978 | 0.0070 | 0.036 | 0.96/0.77 | geçti |
| dji_f450 | tmotor_air_20a | 1.217→1.249 | 0.426→0.437 | 0.4412 / 0.4410 | 0.0068 | 0.045 | 0.97/0.76 | geçti |
| foxtech_hover1 | hobbywing_xrotor_40a | 2.385→2.415 | 0.460→0.466 | 0.4710 / 0.4712 | 0.0102 | 0.042 | 1.00/0.82 | geçti |
| hexsoon_edu450 | tmotor_air_20a | 1.445→1.445 | 0.460→0.460 | 0.4649 / 0.4645 | 0.0082 | 0.047 | 0.97/0.75 | geçti |
| hexsoon_edu650 | tmotor_air_20a | 2.116→2.116 | 0.467→0.467 | 0.4715 / 0.4709 | 0.0067 | 0.074 | 0.97/0.81 | geçti |
| hobbyking_q680_v3 | tmotor_air_20a | 1.990→2.014 | 0.439→0.444 | 0.4487 / 0.4482 | 0.0076 | 0.041 | 0.98/0.70 | geçti |
| holybro_s500_v2 | tmotor_air_20a | 1.357→1.357 | 0.432→0.432 | 0.4367 / 0.4362 | 0.0096 | 0.056 | 0.97/0.75 | geçti |
| holybro_x500_v2 | tmotor_air_20a | 1.635→1.647 | 0.435→0.438 | 0.4422 / 0.4421 | 0.0070 | 0.047 | 0.98/0.81 | geçti |
| readytosky_s500 | tmotor_alpha_40a_6s | 1.746→1.924 | 0.455→0.501 | 0.5064 / 0.5059 | 0.0090 | 0.045 | 0.97/0.84 | geçti |
| readytosky_zd550 | tmotor_air_20a | 2.060→2.084 | 0.454→0.460 | 0.4643 / 0.4637 | 0.0059 | 0.042 | 0.97/0.79 | geçti |
| readytosky_zd680 | tmotor_air_20a | 2.030→2.054 | 0.448→0.453 | 0.4576 / 0.4571 | 0.0065 | 0.054 | 0.94/0.77 | geçti |
| tarot_680pro | tmotor_alpha_40a_6s | 2.763→3.030 | 0.480→0.527 | 0.5317 / 0.5311 | 0.0066 | 0.049 | 1.00/0.83 | geçti |
| tarot_690 | tmotor_alpha_40a_6s | 2.553→2.820 | 0.444→0.490 | 0.4951 / 0.4946 | 0.0083 | 0.047 | 0.96/0.79 | geçti |
| tarot_xs690 | tmotor_air_20a | 2.105→2.129 | 0.464→0.470 | 0.4743 / 0.4737 | 0.0069 | 0.054 | 0.97/0.73 | geçti |
| zd850_hexa | tmotor_alpha_40a_6s | 2.698→2.965 | 0.469→0.515 | 0.5204 / 0.5199 | 0.0082 | 0.054 | 0.97/0.71 | geçti |

- Hover gazı üretim/PX4 farkı en fazla %0.23; ULog'da hata/uyarı yok. Airframe id'leri K81'deki değerinde kaldı.
- 6S gövdelerde ALPHA 40A 6S (54.5 g) kütleyi 0.18–0.27 kg artırdı, itki oranı 0.49–0.53 (kapı %25–70 içinde).
- EDU450, EDU650, S500 V2: kit kütlesi ESC'yi içerdiği için (K80) toplam kütle değişmedi; şase payı değişti.
- **Sonuç: 20/20 gövde K83 ile kabul uçuşunu geçiyor.**

