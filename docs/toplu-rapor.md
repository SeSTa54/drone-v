# Toplu çalışma raporu

`dronev rapor` tarafından üretildi (2026-12-12). Elle düzenlemeyin.

| Şase | Düzen | Boş kütle | Seçilen itki + batarya | Toplam | İtki oranı | Paket | Sıradaki |
|---|---|---|---|---|---|---|---|
| DJI Flame Wheel F330 (`dji_f330`) | quad_x | 0.156 kg | – | – | – | yok | fizik |
| DJI Flame Wheel F450 (`dji_f450`) | quad_x | 0.282 kg | tmotor_mn2212v2_920kv_9545_3s + lipo_3s_3300 | 1.09 kg | 0.46 | var | ucus_testi |
| DJI Flame Wheel F550 (`dji_f550`) | hexa_x | 0.478 kg | tmotor_air2216ii_920kv_t1045_4s + lipo_4s_10000 | 2.09 kg | 0.26 | var | ucus_testi |
| DJI Spreading Wings S1000 (`dji_s1000`) | octo_x | 2.832 kg | tmotor_mn2806_650kv_13x4_4_4s + lipo_4s_5000 | 4.17 kg | 0.46 | var | ucus_testi |
| DJI Spreading Wings S900 (`dji_s900`) | hexa_x | 2.274 kg | tmotor_air2216ii_920kv_t1045_4s + lipo_4s_5000 | 3.56 kg | 0.45 | var | ucus_testi |
| Foxtech Hover 1 (`foxtech_hover1`) | quad_x | 0.502 kg (tahmini) | tmotor_mn2806_400kv_12x4_6s + lipo_6s_5000 | 1.71 kg | 0.45 | var | sase_kutlesi |
| Hexsoon EDU-450 (`hexsoon_edu450`) | quad_x | 0.87 kg | tmotor_air2213_1000kv_9_5x4_5_4s + lipo_4s_10000 | 2.17 kg | 0.44 | var | ucus_testi |
| Hexsoon EDU-650 (`hexsoon_edu650`) | quad_x | 1.595 kg | tmotor_air2216ii_920kv_t1045_4s + lipo_4s_2200 | 2.40 kg | 0.45 | var | ucus_testi |
| HobbyKing Q680 V3 (cam elyaf) (`hobbyking_q680_v3`) | quad_x | 0.56 kg | tmotor_mn2806_400kv_12x4_6s + lipo_6s_5000 | 1.77 kg | 0.46 | var | ucus_testi |
| Holybro QAV250 (`holybro_qav250`) | quad_x | 0.148 kg | – | – | – | yok | fizik |
| Holybro S500 V2 (`holybro_s500_v2`) | quad_x | 0.311 kg (tahmini) | tmotor_mn2212v2_920kv_9545_3s + lipo_3s_2200 | 1.04 kg | 0.44 | var | sase_kutlesi |
| Holybro X500 V2 (`holybro_x500_v2`) | quad_x | 0.61 kg | tmotor_air2213_1000kv_9_5x4_5_4s + lipo_4s_10000 | 1.91 kg | 0.39 | var | ucus_testi |
| iFlight Chimera7 Pro V2 (`iflight_chimera7`) | quad_x | 0.175 kg | – | – | – | yok | fizik |
| Readytosky S500 (cam elyaf) (`readytosky_s500`) | quad_x | 0.405 kg | sunnysky_v2806_400kv_cn12x5_6s + lipo_6s_5000 | 1.61 kg | 0.43 | var | ucus_testi |
| Readytosky ZD550 (`readytosky_zd550`) | quad_x | 0.63 kg | tmotor_mn3508_380kv_15x5_4s + lipo_4s_5000 | 2.00 kg | 0.44 | var | ucus_testi |
| Readytosky ZD680 (680 mm, 3K karbon, katlanır) (`readytosky_zd680`) | quad_x | 0.6 kg (tahmini) | tmotor_mn3508_380kv_15x5_4s + lipo_4s_5000 | 1.97 kg | 0.43 | var | sase_kutlesi |
| Tarot 650 Sport (`tarot_650_sport`) | quad_x | 0.75 kg | tmotor_mn2806_650kv_13x4_4_4s + lipo_4s_10000 | 2.09 kg | 0.46 | var | ucus_testi |
| Tarot 680PRO hexacopter (`tarot_680pro`) | hexa_x | 0.81 kg | tmotor_mn2806_400kv_12x4_6s + lipo_6s_10000 | 2.76 kg | 0.48 | var | ucus_testi |
| Tarot 690 hexacopter (`tarot_690`) | hexa_x | 0.6 kg | sunnysky_v2806_400kv_cn12x5_6s + lipo_6s_10000 | 2.56 kg | 0.45 | var | ucus_testi |
| Tarot FY650 Iron Man (`tarot_fy650_ironman`) | quad_x | 0.476 kg | tmotor_air2216ii_920kv_t1045_4s + lipo_4s_10000 | 1.89 kg | 0.36 | var | ucus_testi |
| Tarot XS690 (`tarot_xs690`) | quad_x | 0.675 kg (tahmini) | tmotor_mn3508_380kv_15x5_4s + lipo_4s_5000 | 2.05 kg | 0.45 | var | sase_kutlesi |
| ZD850 katlanır hexacopter (`zd850_hexa`) | hexa_x | 1.21 kg | tmotor_mn2806_400kv_12x4_6s + lipo_6s_5000 | 2.56 kg | 0.45 | var | ucus_testi |

## İnsan incelemesi bekleyenler

- **dji_f330**
  - fizik: hiçbir motor/pervane/batarya bileşimi fizik kapısından geçmiyor: başka itki çifti veya batarya ekle
  - 8" pervane + 16/19 mm vida için 3S/4S itki tablosu katalogda yok; yalnız 7" 6S F90 uyuyor ve fazla güçlü
- **dji_f450**
  - MIT lisanslı tam gövde mesh'i var (Open-UAV f450.dae, 12.7 MB); kayda bağlanmadı, karar bekliyor (docs/arastirma/govde-modelleri.md)
- **dji_s1000**
  - catisma (dingil_mm): kaynaklar farklı değer veriyor: seçilen 1045.0, diğerleri [460.0]
  - catisma (bos_kutle_g): kaynaklar farklı değer veriyor: seçilen 1330.0, diğerleri [325.0]
  - boş şase kütlesi DJI sayılarından türetildi: 4.2 kg toplam − 8×(motor+pervane) (docs/arastirma/govde/dji_s1000.md)
  - DJI'nin kendi itki sistemi (4114 400KV, 15x5.2, 6S) katalogda yok; en yakın datasheet'li ikili seçildi
- **dji_s900**
  - catisma (dingil_mm): kaynaklar farklı değer veriyor: seçilen 900.0, diğerleri [460.0]
  - catisma (bos_kutle_g): kaynaklar farklı değer veriyor: seçilen 1200.0, diğerleri [316.0, 316.0]
  - boş şase kütlesi DJI sayılarından türetildi: 3.3 kg toplam − 6×(158+13 g) motor+pervane (docs/arastirma/govde/dji_s900.md)
  - DJI'nin kendi itki sistemi (4114 400KV, 15x5.2, 6S) katalogda yok; en yakın datasheet'li ikili seçildi
- **foxtech_hover1**
  - sase_kutlesi: şase kütlesi tahmini (0.502 kg): tartım değeri iste, gelene kadar tahminle devam et
  - hazır uçak (RTF), çıplak şase değil; 'Take-off Weight 1.4 kg (battery excluded)' MTOW sayılmadı
- **hexsoon_edu450**
  - 870 g 'bataryasız, motor/ESC/pervane takılı' kütle; fizik motorları ayrıca eklediği için toplam fazla sayılıyor
- **hexsoon_edu650**
  - 1595 g 'bataryasız, motor/ESC/pervane takılı' kütle (çift sayım)
  - dingil sayfada sayı olarak yok, addan 650 mm
  - gerçek yapı 6S + 4010/4012 370KV; katalogdaki seçim 4S AIR2216
- **hobbyking_q680_v3**
  - sayfa yalnız 'Width: 680mm' veriyor; dingil addan 680 mm
- **holybro_qav250**
  - fizik: hiçbir motor/pervane/batarya bileşimi fizik kapısından geçmiyor: başka itki çifti veya batarya ekle
  - 5" pervane için itki tablosu katalogda yok (T-Motor sayfaları pervane belirtmiyor)
- **holybro_s500_v2**
  - sase_kutlesi: şase kütlesi tahmini (0.311 kg): tartım değeri iste, gelene kadar tahminle devam et
- **iflight_chimera7**
  - fizik: hiçbir motor/pervane/batarya bileşimi fizik kapısından geçmiyor: başka itki çifti veya batarya ekle
  - catisma (bos_kutle_g): kaynaklar farklı değer veriyor: seçilen 175.0, diğerleri [355.0]
  - kütle çatışması: iFlight 175 g (TPU hariç), GetFPV 355 g
  - 7" F90 1300KV 6S itki sistemi bu hafif şasede itki oranını %25 altına düşürüyor (fazla güçlü); daha uygun itki tablosu gerekli
- **readytosky_s500**
  - tohum adı 'cam elyaf' diyor ama bulunan sayfa PCB + karbon iniş takımlı sürüm
- **readytosky_zd680**
  - sase_kutlesi: şase kütlesi tahmini (0.6 kg): tartım değeri iste, gelene kadar tahminle devam et
- **tarot_650_sport**
  - BSD-3 parçalı mesh seti var (CTU-MRS T650); dronev mesh tek dosya aldığı için bağlanmadı
- **tarot_680pro**
  - catisma (bos_kutle_g): kaynaklar farklı değer veriyor: seçilen 810.0, diğerleri [780.0]
  - boş kütle 0.81 kg (Net Weight) seçildi; HobbyKing 780 g diyor
  - hardpoint z tahmini: lisanssız CAD motor ÜST yüzünü veriyor (0.037 m), katalog tanımı motor MONTAJ yüzeyi (K35)
- **tarot_xs690**
  - sase_kutlesi: şase kütlesi tahmini (0.675 kg): tartım değeri iste, gelene kadar tahminle devam et
  - Flyingtech 'Weight: 675' birimsiz yazıyor; tartım değeri gerekli

## Uçuş testi bekleyenler (VM)

Her biri için VM'de: `dronev kur --paket ciktilar/<model> --px4 ~/src/PX4-Autopilot`, sonra komutun yazdırdığı PX4 satırı. Test raporu `ciktilar/test-raporu/<model>.md` içinde GEÇTİ yazınca adım kapanır.

`dji_f450`, `dji_f550`, `dji_s1000`, `dji_s900`, `hexsoon_edu450`, `hexsoon_edu650`, `hobbyking_q680_v3`, `holybro_x500_v2`, `readytosky_s500`, `readytosky_zd550`, `tarot_650_sport`, `tarot_680pro`, `tarot_690`, `tarot_fy650_ironman`, `zd850_hexa`
