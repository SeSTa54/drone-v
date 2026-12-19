# Belirsizlik ve duyarlılık sonuçları

`python3 araclar/belirsizlik_analizi.py --n 2000 --tohum 7` çıktısı. Elle düzenlemeyin.

Her şase için `en_iyi_build` seçimi (dronev olustur ile aynı) taban alınır. Girdiler etkin köken sınıfına göre (K78) düzgün dağılımla bozulur: beyan ±%5, hesap ±%10, tahmin ±%30 (boş kütle tahminse ±%40); kol kütle oranı tahminse (0.3, 0.8); batarya kütlesi tahminse ±%25, beyansa ±%2.5 (K81), ESC ±%50, batarya z ±2 cm, kf (hesap) ±%5. Aralıklar varsayımdır (rapor §6).

## 1. Monte Carlo özeti (5.–95. yüzdelik, medyana göre)

| Şase | Seçim | İtki oranı (taban) | İtki oranı %5–%95 | Kütle | Ixx | Izz | Kapı dışı (%) | Kalan kontrol |
|---|---|---:|---|---|---|---|---:|---|
| dji_f330 | sunnysky_x2216iii_1250kv_apc8060_3s + tattu_3s_5300_35c | 0.302 | 0.283–0.323 | -4% / +4% | -11% / +11% | -10% / +10% | 0.3 | mtow %0 |
| dji_f450 | sunnysky_x2216iii_880kv_apc9045_3s + tattu_3s_5300_35c | 0.426 | 0.403–0.450 | -3% / +3% | -9% / +9% | -8% / +8% | 0.0 | – |
| dji_f550 | tmotor_mn2212v2_920kv_9545_3s + tattu_3s_5300_35c | 0.454 | 0.426–0.484 | -4% / +4% | -10% / +9% | -10% / +9% | 0.0 | – |
| dji_s1000 | sunnysky_v4008_600kv_cn15x5_5_4s + tattu_4s_10000_25c | 0.319 | 0.296–0.343 | -5% / +5% | -7% / +7% | -7% / +6% | 0.0 | – |
| dji_s900 | sunnysky_v4008_600kv_cn15x5_5_4s + tattu_4s_10000_25c | 0.355 | 0.330–0.382 | -5% / +5% | -7% / +7% | -7% / +7% | 0.0 | – |
| foxtech_hover1 | tmotor_mn4004_300kv_15x5_6s + tattu_6s_10000_30c | 0.460 | 0.419–0.507 | -8% / +7% | -13% / +15% | -11% / +14% | 0.0 | – |
| hexsoon_edu450 | sunnysky_x2212_980kv_apc9045_3s + tattu_3s_5300_35c | 0.460 | 0.436–0.487 | -3% / +3% | -11% / +12% | -10% / +10% | 0.0 | – |
| hexsoon_edu650 | tmotor_mn2806_650kv_13x4_4_4s + tattu_4s_3700_45c | 0.467 | 0.439–0.497 | -3% / +3% | -15% / +14% | -16% / +14% | 0.0 | – |
| hobbyking_q680_v3 | tmotor_mn2806_650kv_13x4_4_4s + tattu_4s_10000_25c | 0.439 | 0.417–0.464 | -3% / +3% | -13% / +12% | -13% / +12% | 0.0 | – |
| holybro_qav250 | seçim yok | | | | | | | |
| holybro_s500_v2 | sunnysky_x2212_980kv_apc9045_3s + tattu_3s_5300_35c | 0.432 | 0.408–0.457 | -3% / +3% | -12% / +11% | -10% / +9% | 0.0 | – |
| holybro_x500_v2 | sunnysky_x2220_980kv_apc9047_3s + tattu_3s_5300_35c | 0.435 | 0.412–0.459 | -3% / +3% | -8% / +9% | -8% / +8% | 0.0 | – |
| iflight_chimera7 | seçim yok | | | | | | | |
| readytosky_s500 | tmotor_mn2806_400kv_12x4_6s + tattu_6s_6000_35c | 0.455 | 0.432–0.480 | -2% / +2% | -12% / +12% | -10% / +10% | 0.0 | – |
| readytosky_zd550 | tmotor_mn2806_650kv_13x4_4_4s + tattu_4s_10000_25c | 0.454 | 0.431–0.479 | -2% / +3% | -13% / +13% | -12% / +12% | 0.0 | – |
| readytosky_zd680 | tmotor_mn2806_650kv_13x4_4_4s + tattu_4s_10000_25c | 0.448 | 0.394–0.504 | -11% / +11% | -15% / +17% | -15% / +17% | 0.0 | – |
| tarot_650_sport | tmotor_mn3508_380kv_15x5_4s + tattu_4s_5200_35c | 0.447 | 0.419–0.478 | -4% / +5% | -11% / +12% | -12% / +12% | 0.0 | – |
| tarot_680pro | tmotor_mn2806_400kv_12x4_6s + tattu_6s_10000_30c | 0.480 | 0.456–0.507 | -3% / +2% | -12% / +12% | -11% / +10% | 0.0 | – |
| tarot_690 | tmotor_mn2806_400kv_12x4_6s + tattu_6s_10000_30c | 0.444 | 0.421–0.467 | -2% / +2% | -11% / +10% | -10% / +10% | 0.0 | – |
| tarot_fy650_ironman | tmotor_air2216ii_920kv_t1045_4s + tattu_4s_10000_25c | 0.370 | 0.352–0.389 | -2% / +2% | -8% / +8% | -7% / +7% | 0.0 | – |
| tarot_xs690 | tmotor_mn2806_650kv_13x4_4_4s + tattu_4s_10000_25c | 0.464 | 0.407–0.525 | -12% / +11% | -15% / +19% | -15% / +18% | 0.0 | – |
| zd850_hexa | tmotor_mn2806_400kv_12x4_6s + tattu_6s_6000_35c | 0.469 | 0.445–0.495 | -3% / +3% | -13% / +13% | -13% / +13% | 0.0 | – |

## 2. Birinci dereceden Sobol indeksleri (en etkili 3 girdi)

| Şase | Çıktı | Girdi S1 |
|---|---|---|
| dji_f330 | itki_orani | itki.kf 0.54, itki.esc_kutle_kg 0.38, itki.motor_kutle_kg 0.06 |
| dji_f330 | Ixx | itki.esc_kutle_kg 0.79, sase.batarya_montaj.z (m) 0.11, itki.motor_kutle_kg 0.07 |
| dji_f330 | Izz | itki.esc_kutle_kg 0.86, itki.motor_kutle_kg 0.08, sase.kol_kutle_orani 0.05 |
| dji_f450 | itki_orani | itki.kf 0.74, itki.esc_kutle_kg 0.16, batarya.kutle_kg 0.05 |
| dji_f450 | Ixx | itki.esc_kutle_kg 0.43, sase.kol_kutle_orani 0.28, sase.batarya_montaj.z (m) 0.14 |
| dji_f450 | Izz | itki.esc_kutle_kg 0.50, sase.kol_kutle_orani 0.33, itki.motor_kutle_kg 0.12 |
| dji_f550 | itki_orani | itki.kf 0.55, itki.esc_kutle_kg 0.33, sase.bos_kutle_kg 0.06 |
| dji_f550 | Ixx | itki.esc_kutle_kg 0.65, sase.atalet_3x3 (ölçek) 0.20, itki.motor_kutle_kg 0.09 |
| dji_f550 | Izz | itki.esc_kutle_kg 0.67, sase.atalet_3x3 (ölçek) 0.21, itki.motor_kutle_kg 0.10 |
| dji_s1000 | itki_orani | sase.bos_kutle_kg 0.53, itki.kf 0.41, itki.pervane_kutle_kg 0.04 |
| dji_s1000 | Ixx | itki.pervane_kutle_kg 0.40, sase.bos_kutle_kg 0.19, sase.govde_kutu_m (ölçek) 0.17 |
| dji_s1000 | Izz | itki.pervane_kutle_kg 0.42, sase.bos_kutle_kg 0.19, sase.govde_kutu_m (ölçek) 0.15 |
| dji_s900 | itki_orani | sase.bos_kutle_kg 0.53, itki.kf 0.47, itki.pervane_kutle_kg 0.04 |
| dji_s900 | Ixx | itki.pervane_kutle_kg 0.40, sase.govde_kutu_m (ölçek) 0.19, sase.bos_kutle_kg 0.16 |
| dji_s900 | Izz | itki.pervane_kutle_kg 0.43, sase.bos_kutle_kg 0.17, sase.govde_kutu_m (ölçek) 0.17 |
| foxtech_hover1 | itki_orani | sase.bos_kutle_kg 0.70, itki.kf 0.24, batarya.kutle_kg 0.05 |
| foxtech_hover1 | Ixx | sase.bos_kutle_kg 0.32, sase.kol_kutle_orani 0.24, itki.pervane_kutle_kg 0.18 |
| foxtech_hover1 | Izz | sase.bos_kutle_kg 0.37, sase.kol_kutle_orani 0.27, itki.pervane_kutle_kg 0.22 |
| hexsoon_edu450 | itki_orani | itki.kf 0.74, sase.bos_kutle_kg 0.27, batarya.kutle_kg 0.03 |
| hexsoon_edu450 | Ixx | sase.kol_kutle_orani 0.50, sase.batarya_montaj.z (m) 0.25, itki.esc_kutle_kg 0.20 |
| hexsoon_edu450 | Izz | sase.kol_kutle_orani 0.65, itki.esc_kutle_kg 0.27, itki.pervane_kutle_kg 0.05 |
| hexsoon_edu650 | itki_orani | itki.kf 0.65, sase.bos_kutle_kg 0.34, batarya.kutle_kg 0.01 |
| hexsoon_edu650 | Ixx | sase.kol_kutle_orani 0.81, itki.esc_kutle_kg 0.06, itki.pervane_kutle_kg 0.05 |
| hexsoon_edu650 | Izz | sase.kol_kutle_orani 0.84, itki.esc_kutle_kg 0.06, itki.pervane_kutle_kg 0.05 |
| hobbyking_q680_v3 | itki_orani | itki.kf 0.75, itki.esc_kutle_kg 0.08, sase.bos_kutle_kg 0.08 |
| hobbyking_q680_v3 | Ixx | sase.kol_kutle_orani 0.47, itki.esc_kutle_kg 0.26, itki.pervane_kutle_kg 0.17 |
| hobbyking_q680_v3 | Izz | sase.kol_kutle_orani 0.50, itki.esc_kutle_kg 0.29, itki.pervane_kutle_kg 0.20 |
| holybro_s500_v2 | itki_orani | itki.kf 0.74, sase.bos_kutle_kg 0.26, batarya.kutle_kg 0.03 |
| holybro_s500_v2 | Ixx | sase.kol_kutle_orani 0.46, sase.batarya_montaj.z (m) 0.33, itki.esc_kutle_kg 0.21 |
| holybro_s500_v2 | Izz | sase.kol_kutle_orani 0.60, itki.esc_kutle_kg 0.32, itki.motor_kutle_kg 0.05 |
| holybro_x500_v2 | itki_orani | itki.kf 0.71, itki.esc_kutle_kg 0.13, sase.bos_kutle_kg 0.07 |
| holybro_x500_v2 | Ixx | sase.atalet_3x3 (ölçek) 0.60, itki.esc_kutle_kg 0.33, itki.motor_kutle_kg 0.09 |
| holybro_x500_v2 | Izz | itki.esc_kutle_kg 0.47, sase.atalet_3x3 (ölçek) 0.41, itki.motor_kutle_kg 0.13 |
| readytosky_s500 | itki_orani | itki.kf 0.81, itki.pervane_kutle_kg 0.07, batarya.kutle_kg 0.07 |
| readytosky_s500 | Ixx | sase.batarya_montaj.z (m) 0.38, sase.kol_kutle_orani 0.31, itki.pervane_kutle_kg 0.17 |
| readytosky_s500 | Izz | sase.kol_kutle_orani 0.45, itki.pervane_kutle_kg 0.27, itki.esc_kutle_kg 0.23 |
| readytosky_zd550 | itki_orani | itki.kf 0.77, sase.bos_kutle_kg 0.08, itki.esc_kutle_kg 0.08 |
| readytosky_zd550 | Ixx | sase.kol_kutle_orani 0.44, sase.batarya_montaj.z (m) 0.21, itki.esc_kutle_kg 0.16 |
| readytosky_zd550 | Izz | sase.kol_kutle_orani 0.56, itki.esc_kutle_kg 0.22, itki.pervane_kutle_kg 0.19 |
| readytosky_zd680 | itki_orani | sase.bos_kutle_kg 0.82, itki.kf 0.17, itki.esc_kutle_kg 0.03 |
| readytosky_zd680 | Ixx | sase.bos_kutle_kg 0.38, sase.kol_kutle_orani 0.32, itki.esc_kutle_kg 0.13 |
| readytosky_zd680 | Izz | sase.bos_kutle_kg 0.40, sase.kol_kutle_orani 0.35, itki.esc_kutle_kg 0.15 |
| tarot_650_sport | itki_orani | itki.kf 0.52, itki.esc_kutle_kg 0.32, itki.pervane_kutle_kg 0.08 |
| tarot_650_sport | Ixx | itki.esc_kutle_kg 0.59, sase.kol_kutle_orani 0.25, itki.pervane_kutle_kg 0.12 |
| tarot_650_sport | Izz | itki.esc_kutle_kg 0.62, sase.kol_kutle_orani 0.25, itki.pervane_kutle_kg 0.12 |
| tarot_680pro | itki_orani | itki.kf 0.80, sase.bos_kutle_kg 0.08, batarya.kutle_kg 0.06 |
| tarot_680pro | Ixx | sase.kol_kutle_orani 0.55, itki.pervane_kutle_kg 0.18, sase.batarya_montaj.z (m) 0.16 |
| tarot_680pro | Izz | sase.kol_kutle_orani 0.60, itki.pervane_kutle_kg 0.22, itki.esc_kutle_kg 0.15 |
| tarot_690 | itki_orani | itki.kf 0.80, itki.esc_kutle_kg 0.06, itki.pervane_kutle_kg 0.06 |
| tarot_690 | Ixx | sase.kol_kutle_orani 0.41, itki.pervane_kutle_kg 0.23, itki.esc_kutle_kg 0.17 |
| tarot_690 | Izz | sase.kol_kutle_orani 0.45, itki.pervane_kutle_kg 0.28, itki.esc_kutle_kg 0.21 |
| tarot_fy650_ironman | itki_orani | itki.kf 0.88, batarya.kutle_kg 0.07, sase.bos_kutle_kg 0.06 |
| tarot_fy650_ironman | Ixx | sase.kol_kutle_orani 0.61, sase.batarya_montaj.z (m) 0.29, itki.motor_kutle_kg 0.07 |
| tarot_fy650_ironman | Izz | sase.kol_kutle_orani 0.81, itki.motor_kutle_kg 0.10, itki.esc_kutle_kg 0.05 |
| tarot_xs690 | itki_orani | sase.bos_kutle_kg 0.84, itki.kf 0.13, itki.motor_kutle_kg 0.02 |
| tarot_xs690 | Ixx | sase.bos_kutle_kg 0.41, sase.kol_kutle_orani 0.32, itki.esc_kutle_kg 0.11 |
| tarot_xs690 | Izz | sase.bos_kutle_kg 0.42, sase.kol_kutle_orani 0.35, itki.esc_kutle_kg 0.13 |
| zd850_hexa | itki_orani | itki.kf 0.75, sase.bos_kutle_kg 0.15, itki.pervane_kutle_kg 0.06 |
| zd850_hexa | Ixx | sase.kol_kutle_orani 0.74, itki.esc_kutle_kg 0.10, itki.pervane_kutle_kg 0.10 |
| zd850_hexa | Izz | sase.kol_kutle_orani 0.77, itki.esc_kutle_kg 0.10, itki.pervane_kutle_kg 0.10 |

## 3. Tek seferde bir girdi (alt uç → üst uç değişimi)

Göreli değişim (üst − alt) / taban; CoG z mutlak (mm).

| Şase | Girdi | Kütle | İtki oranı | Ixx | Iyy | Izz | CoG z (mm) |
|---|---|---:|---:|---:|---:|---:|---:|
| dji_f330 | sase.bos_kutle_kg | +1.4% | +1.4% | +0.9% | +0.8% | +0.9% | +0.1 |
| dji_f330 | sase.kol_kutle_orani | -0.0% | -0.0% | +4.4% | +4.0% | +4.3% | +0.6 |
| dji_f330 | sase.govde_kutu_m (ölçek) | +0.0% | +0.0% | +0.1% | +0.1% | +0.1% | +0.0 |
| dji_f330 | batarya.kutle_kg | +1.8% | +1.8% | +0.1% | +0.5% | +0.3% | -0.2 |
| dji_f330 | sase.batarya_montaj.z (m) | +0.0% | +0.0% | -6.9% | -6.3% | +0.0% | +14.7 |
| dji_f330 | itki.motor_kutle_kg | +2.4% | +2.4% | +6.0% | +5.5% | +5.9% | +0.2 |
| dji_f330 | itki.pervane_kutle_kg | +1.5% | +1.5% | +3.8% | +3.5% | +3.7% | +0.1 |
| dji_f330 | itki.esc_kutle_kg | +8.5% | +8.5% | +20.9% | +19.2% | +20.4% | +0.7 |
| dji_f330 | itki.kf | +0.0% | -10.0% | +0.0% | +0.0% | +0.0% | +0.0 |
| dji_f450 | sase.bos_kutle_kg | +2.3% | +2.3% | +1.4% | +1.4% | +1.4% | +0.2 |
| dji_f450 | sase.kol_kutle_orani | +0.0% | +0.0% | +9.3% | +8.9% | +9.3% | +2.2 |
| dji_f450 | sase.govde_kutu_m (ölçek) | +0.0% | +0.0% | +0.2% | +0.2% | +0.2% | +0.0 |
| dji_f450 | batarya.kutle_kg | +1.7% | +1.7% | +0.1% | +0.4% | +0.2% | -0.4 |
| dji_f450 | sase.batarya_montaj.z (m) | +0.0% | +0.0% | -7.0% | -6.6% | +0.0% | +13.6 |
| dji_f450 | itki.motor_kutle_kg | +2.2% | +2.2% | +6.1% | +5.8% | +6.2% | +0.3 |
| dji_f450 | itki.pervane_kutle_kg | +1.9% | +1.9% | +5.2% | +4.9% | +5.2% | +0.3 |
| dji_f450 | itki.esc_kutle_kg | +4.3% | +4.3% | +11.8% | +11.3% | +11.9% | +0.6 |
| dji_f450 | itki.kf | +0.0% | -10.0% | +0.0% | +0.0% | +0.0% | +0.0 |
| dji_f550 | sase.bos_kutle_kg | +2.9% | +2.9% | +0.0% | +0.0% | +0.0% | +0.0 |
| dji_f550 | sase.atalet_3x3 (ölçek) | +0.0% | +0.0% | +9.0% | +8.8% | +9.0% | +0.0 |
| dji_f550 | batarya.kutle_kg | +1.3% | +1.3% | +0.1% | +0.2% | +0.1% | -0.3 |
| dji_f550 | sase.batarya_montaj.z (m) | +0.0% | +0.0% | -3.0% | -3.0% | +0.0% | +10.2 |
| dji_f550 | itki.motor_kutle_kg | +2.4% | +2.4% | +5.2% | +5.1% | +5.2% | +0.3 |
| dji_f550 | itki.pervane_kutle_kg | +2.2% | +2.2% | +4.8% | +4.7% | +4.8% | +0.3 |
| dji_f550 | itki.esc_kutle_kg | +7.4% | +7.4% | +16.0% | +15.6% | +16.0% | +1.0 |
| dji_f550 | itki.kf | +0.0% | -10.0% | +0.0% | +0.0% | +0.0% | +0.0 |
| dji_s1000 | sase.bos_kutle_kg | +11.3% | +11.3% | +6.2% | +6.1% | +6.1% | +0.6 |
| dji_s1000 | sase.kol_kutle_orani | +0.0% | +0.0% | +4.5% | +4.5% | +4.6% | +1.5 |
| dji_s1000 | sase.govde_kutu_m (ölçek) | +0.0% | +0.0% | +5.5% | +5.5% | +5.1% | +0.0 |
| dji_s1000 | batarya.kutle_kg | +0.9% | +0.9% | +0.1% | +0.1% | +0.0% | -0.4 |
| dji_s1000 | sase.batarya_montaj.z (m) | +0.0% | +0.0% | -1.7% | -1.6% | +0.0% | +7.5 |
| dji_s1000 | itki.motor_kutle_kg | +1.7% | +1.7% | +5.3% | +5.2% | +5.4% | +0.4 |
| dji_s1000 | itki.pervane_kutle_kg | +2.8% | +2.8% | +8.9% | +8.9% | +9.1% | +0.6 |
| dji_s1000 | itki.esc_kutle_kg | +0.0% | +0.0% | +0.0% | +0.0% | +0.0% | +0.0 |
| dji_s1000 | itki.kf | +0.0% | -10.0% | +0.0% | +0.0% | +0.0% | +0.0 |
| dji_s900 | sase.bos_kutle_kg | +10.9% | +10.9% | +6.1% | +6.0% | +6.0% | +0.8 |
| dji_s900 | sase.kol_kutle_orani | +0.0% | +0.0% | +4.3% | +4.2% | +4.4% | +1.3 |
| dji_s900 | sase.govde_kutu_m (ölçek) | +0.0% | +0.0% | +6.6% | +6.5% | +6.0% | +0.0 |
| dji_s900 | batarya.kutle_kg | +1.1% | +1.1% | +0.1% | +0.2% | +0.1% | -0.5 |
| dji_s900 | sase.batarya_montaj.z (m) | +0.0% | +0.0% | -2.8% | -2.7% | +0.0% | +9.0 |
| dji_s900 | itki.motor_kutle_kg | +1.5% | +1.5% | +5.3% | +5.2% | +5.4% | +0.4 |
| dji_s900 | itki.pervane_kutle_kg | +2.5% | +2.5% | +8.9% | +8.8% | +9.1% | +0.6 |
| dji_s900 | itki.esc_kutle_kg | +0.0% | +0.0% | +0.0% | +0.0% | +0.0% | +0.0 |
| dji_s900 | itki.kf | +0.0% | -10.0% | +0.0% | +0.0% | +0.0% | +0.0 |
| foxtech_hover1 | sase.bos_kutle_kg | +16.8% | +16.8% | +14.6% | +13.1% | +13.8% | +4.5 |
| foxtech_hover1 | sase.kol_kutle_orani | +0.0% | +0.0% | +15.1% | +13.5% | +14.5% | +3.2 |
| foxtech_hover1 | sase.govde_kutu_m (ölçek) | +0.0% | +0.0% | +2.9% | +2.6% | +2.7% | +0.0 |
| foxtech_hover1 | batarya.kutle_kg | +2.8% | +2.8% | +0.4% | +0.9% | +0.4% | -0.8 |
| foxtech_hover1 | sase.batarya_montaj.z (m) | +0.0% | +0.0% | -11.8% | -10.5% | +0.0% | +22.6 |
| foxtech_hover1 | itki.motor_kutle_kg | +0.9% | +0.9% | +4.1% | +3.7% | +4.2% | +0.4 |
| foxtech_hover1 | itki.pervane_kutle_kg | +2.9% | +2.9% | +13.7% | +12.2% | +14.0% | +1.3 |
| foxtech_hover1 | itki.esc_kutle_kg | +1.8% | +1.8% | +8.5% | +7.6% | +8.7% | +0.8 |
| foxtech_hover1 | itki.kf | +0.0% | -10.0% | +0.0% | +0.0% | +0.0% | +0.0 |
| hexsoon_edu450 | sase.bos_kutle_kg | +6.0% | +6.0% | +3.4% | +3.3% | +3.5% | +0.6 |
| hexsoon_edu450 | sase.kol_kutle_orani | +0.0% | +0.0% | +17.4% | +16.6% | +18.2% | +5.6 |
| hexsoon_edu450 | sase.govde_kutu_m (ölçek) | +0.0% | +0.0% | +3.6% | +3.4% | +3.5% | +0.0 |
| hexsoon_edu450 | batarya.kutle_kg | +1.4% | +1.4% | +0.4% | +0.6% | +0.2% | -0.6 |
| hexsoon_edu450 | sase.batarya_montaj.z (m) | +0.0% | +0.0% | -12.1% | -11.5% | +0.0% | +11.5 |
| hexsoon_edu450 | itki.motor_kutle_kg | +0.0% | +0.0% | +4.0% | +3.8% | +4.3% | +0.3 |
| hexsoon_edu450 | itki.pervane_kutle_kg | +0.0% | +0.0% | +4.0% | +3.8% | +4.3% | +0.3 |
| hexsoon_edu450 | itki.esc_kutle_kg | +0.0% | +0.0% | +10.4% | +10.0% | +11.4% | +0.7 |
| hexsoon_edu450 | itki.kf | +0.0% | -10.0% | +0.0% | +0.0% | +0.0% | +0.0 |
| hexsoon_edu650 | sase.bos_kutle_kg | +7.5% | +7.5% | +5.0% | +4.9% | +5.0% | +0.4 |
| hexsoon_edu650 | sase.kol_kutle_orani | +0.0% | +0.0% | +31.0% | +30.5% | +33.2% | +9.0 |
| hexsoon_edu650 | sase.govde_kutu_m (ölçek) | +0.0% | +0.0% | +7.4% | +7.3% | +6.3% | +0.0 |
| hexsoon_edu650 | batarya.kutle_kg | +0.9% | +0.9% | +0.2% | +0.2% | +0.1% | -0.4 |
| hexsoon_edu650 | sase.batarya_montaj.z (m) | +0.0% | +0.0% | -4.5% | -4.5% | +0.0% | +6.8 |
| hexsoon_edu650 | itki.motor_kutle_kg | +0.0% | +0.0% | +2.6% | +2.6% | +2.7% | +0.1 |
| hexsoon_edu650 | itki.pervane_kutle_kg | +0.0% | +0.0% | +7.2% | +7.1% | +7.6% | +0.4 |
| hexsoon_edu650 | itki.esc_kutle_kg | -0.0% | -0.0% | +8.5% | +8.3% | +8.9% | +0.5 |
| hexsoon_edu650 | itki.kf | +0.0% | -10.0% | +0.0% | +0.0% | +0.0% | +0.0 |
| hobbyking_q680_v3 | sase.bos_kutle_kg | +2.8% | +2.8% | +2.2% | +2.0% | +2.2% | +0.6 |
| hobbyking_q680_v3 | sase.kol_kutle_orani | +0.0% | +0.0% | +18.6% | +17.4% | +18.2% | +4.2 |
| hobbyking_q680_v3 | sase.govde_kutu_m (ölçek) | +0.0% | +0.0% | +3.3% | +3.1% | +3.4% | +0.0 |
| hobbyking_q680_v3 | batarya.kutle_kg | +2.4% | +2.4% | +0.3% | +0.6% | +0.2% | -0.8 |
| hobbyking_q680_v3 | sase.batarya_montaj.z (m) | +0.0% | +0.0% | -9.0% | -8.4% | +0.0% | +18.9 |
| hobbyking_q680_v3 | itki.motor_kutle_kg | +0.9% | +0.9% | +4.0% | +3.7% | +4.1% | +0.3 |
| hobbyking_q680_v3 | itki.pervane_kutle_kg | +2.6% | +2.6% | +11.1% | +10.4% | +11.4% | +1.0 |
| hobbyking_q680_v3 | itki.esc_kutle_kg | +3.0% | +3.0% | +13.0% | +12.2% | +13.3% | +1.1 |
| hobbyking_q680_v3 | itki.kf | +0.0% | -10.0% | +0.0% | +0.0% | +0.0% | +0.0 |
| holybro_s500_v2 | sase.bos_kutle_kg | +5.8% | +5.8% | +3.2% | +3.0% | +3.2% | +1.0 |
| holybro_s500_v2 | sase.kol_kutle_orani | +0.0% | +0.0% | +15.6% | +14.9% | +15.8% | +4.4 |
| holybro_s500_v2 | sase.govde_kutu_m (ölçek) | +0.0% | +0.0% | +0.5% | +0.5% | +0.5% | +0.0 |
| holybro_s500_v2 | batarya.kutle_kg | +1.5% | +1.5% | +0.5% | +0.6% | +0.1% | -0.8 |
| holybro_s500_v2 | sase.batarya_montaj.z (m) | +0.0% | +0.0% | -13.1% | -12.5% | -0.0% | +12.2 |
| holybro_s500_v2 | itki.motor_kutle_kg | +0.0% | +0.0% | +4.1% | +3.9% | +4.5% | +0.2 |
| holybro_s500_v2 | itki.pervane_kutle_kg | +0.0% | +0.0% | +4.1% | +3.9% | +4.5% | +0.2 |
| holybro_s500_v2 | itki.esc_kutle_kg | +0.0% | +0.0% | +10.7% | +10.3% | +11.8% | +0.6 |
| holybro_s500_v2 | itki.kf | +0.0% | -10.0% | +0.0% | +0.0% | +0.0% | +0.0 |
| holybro_x500_v2 | sase.bos_kutle_kg | +3.7% | +3.7% | +0.1% | +0.1% | +0.0% | -0.8 |
| holybro_x500_v2 | sase.atalet_3x3 (ölçek) | +0.0% | +0.0% | +13.7% | +13.3% | +10.5% | +0.0 |
| holybro_x500_v2 | batarya.kutle_kg | +1.3% | +1.3% | +0.0% | +0.1% | +0.1% | -0.0 |
| holybro_x500_v2 | sase.batarya_montaj.z (m) | +0.0% | +0.0% | -0.5% | -0.5% | +0.0% | +10.2 |
| holybro_x500_v2 | itki.motor_kutle_kg | +2.1% | +2.1% | +4.8% | +4.7% | +5.4% | +0.5 |
| holybro_x500_v2 | itki.pervane_kutle_kg | +1.4% | +1.4% | +3.2% | +3.1% | +3.6% | +0.3 |
| holybro_x500_v2 | itki.esc_kutle_kg | +4.4% | +4.4% | +10.1% | +9.9% | +11.5% | +1.0 |
| holybro_x500_v2 | itki.kf | +0.0% | -10.0% | +0.0% | +0.0% | +0.0% | +0.0 |
| readytosky_s500 | sase.bos_kutle_kg | +2.3% | +2.3% | +1.8% | +1.6% | +1.8% | +0.5 |
| readytosky_s500 | sase.kol_kutle_orani | +0.0% | +0.0% | +15.1% | +13.6% | +14.9% | +3.5 |
| readytosky_s500 | sase.govde_kutu_m (ölçek) | +0.0% | +0.0% | +2.9% | +2.6% | +2.8% | +0.0 |
| readytosky_s500 | batarya.kutle_kg | +2.5% | +2.5% | +0.5% | +0.9% | +0.4% | -0.8 |
| readytosky_s500 | sase.batarya_montaj.z (m) | +0.0% | +0.0% | -15.9% | -14.4% | +0.0% | +20.3 |
| readytosky_s500 | itki.motor_kutle_kg | +1.1% | +1.1% | +4.4% | +3.9% | +4.7% | +0.4 |
| readytosky_s500 | itki.pervane_kutle_kg | +2.5% | +2.5% | +10.2% | +9.2% | +10.9% | +1.0 |
| readytosky_s500 | itki.esc_kutle_kg | +2.3% | +2.3% | +9.5% | +8.6% | +10.1% | +0.9 |
| readytosky_s500 | itki.kf | +0.0% | -10.0% | +0.0% | +0.0% | +0.0% | +0.0 |
| readytosky_zd550 | sase.bos_kutle_kg | +3.1% | +3.1% | +2.4% | +2.2% | +2.3% | +0.6 |
| readytosky_zd550 | sase.kol_kutle_orani | +0.0% | +0.0% | +19.1% | +17.3% | +19.4% | +4.6 |
| readytosky_zd550 | sase.govde_kutu_m (ölçek) | +0.0% | +0.0% | +4.5% | +4.1% | +3.7% | +0.0 |
| readytosky_zd550 | batarya.kutle_kg | +2.3% | +2.3% | +0.4% | +0.8% | +0.4% | -0.8 |
| readytosky_zd550 | sase.batarya_montaj.z (m) | +0.0% | +0.0% | -12.9% | -11.8% | -0.0% | +18.3 |
| readytosky_zd550 | itki.motor_kutle_kg | +0.9% | +0.9% | +3.7% | +3.4% | +3.9% | +0.3 |
| readytosky_zd550 | itki.pervane_kutle_kg | +2.5% | +2.5% | +10.3% | +9.4% | +10.8% | +0.9 |
| readytosky_zd550 | itki.esc_kutle_kg | +2.9% | +2.9% | +12.1% | +11.0% | +12.7% | +1.1 |
| readytosky_zd550 | itki.kf | +0.0% | -10.0% | +0.0% | +0.0% | +0.0% | +0.0 |
| readytosky_zd680 | sase.bos_kutle_kg | +23.6% | +23.6% | +18.6% | +17.4% | +18.2% | +6.0 |
| readytosky_zd680 | sase.kol_kutle_orani | +0.0% | +0.0% | +19.1% | +17.9% | +19.2% | +4.4 |
| readytosky_zd680 | sase.govde_kutu_m (ölçek) | +0.0% | +0.0% | +3.8% | +3.5% | +3.6% | +0.0 |
| readytosky_zd680 | batarya.kutle_kg | +2.3% | +2.3% | +0.3% | +0.6% | +0.2% | -0.9 |
| readytosky_zd680 | sase.batarya_montaj.z (m) | +0.0% | +0.0% | -10.2% | -9.5% | +0.0% | +18.5 |
| readytosky_zd680 | itki.motor_kutle_kg | +0.9% | +0.9% | +3.8% | +3.6% | +4.0% | +0.4 |
| readytosky_zd680 | itki.pervane_kutle_kg | +2.5% | +2.5% | +10.7% | +10.1% | +11.3% | +1.1 |
| readytosky_zd680 | itki.esc_kutle_kg | +3.0% | +3.0% | +12.5% | +11.8% | +13.1% | +1.2 |
| readytosky_zd680 | itki.kf | +0.0% | -10.0% | +0.0% | +0.0% | +0.0% | +0.0 |
| tarot_650_sport | sase.bos_kutle_kg | +3.7% | +3.7% | +1.7% | +1.7% | +1.7% | +0.1 |
| tarot_650_sport | sase.kol_kutle_orani | +0.0% | +0.0% | +11.7% | +11.3% | +11.8% | +5.9 |
| tarot_650_sport | sase.govde_kutu_m (ölçek) | +0.0% | +0.0% | +0.6% | +0.7% | +0.7% | +0.0 |
| tarot_650_sport | batarya.kutle_kg | +1.1% | +1.1% | +0.2% | +0.2% | +0.0% | -0.5 |
| tarot_650_sport | sase.batarya_montaj.z (m) | +0.0% | +0.0% | -4.5% | -4.4% | +0.0% | +8.6 |
| tarot_650_sport | itki.motor_kutle_kg | +2.0% | +2.0% | +4.8% | +4.7% | +4.9% | +0.4 |
| tarot_650_sport | itki.pervane_kutle_kg | +3.5% | +3.5% | +8.3% | +8.2% | +8.6% | +0.8 |
| tarot_650_sport | itki.esc_kutle_kg | +7.8% | +7.8% | +18.5% | +18.2% | +19.0% | +1.7 |
| tarot_650_sport | itki.kf | +0.0% | -10.0% | +0.0% | +0.0% | +0.0% | +0.0 |
| tarot_680pro | sase.bos_kutle_kg | +2.9% | +2.9% | +2.4% | +2.2% | +2.3% | +0.7 |
| tarot_680pro | sase.kol_kutle_orani | +0.0% | +0.0% | +18.8% | +17.5% | +18.3% | +4.4 |
| tarot_680pro | sase.govde_kutu_m (ölçek) | +0.0% | +0.0% | +0.7% | +0.7% | +0.8% | +0.0 |
| tarot_680pro | batarya.kutle_kg | +2.4% | +2.4% | +0.3% | +0.6% | +0.3% | -0.8 |
| tarot_680pro | sase.batarya_montaj.z (m) | +0.0% | +0.0% | -8.6% | -8.0% | +0.0% | +19.5 |
| tarot_680pro | itki.motor_kutle_kg | +1.0% | +1.0% | +4.3% | +4.0% | +4.4% | +0.4 |
| tarot_680pro | itki.pervane_kutle_kg | +2.3% | +2.3% | +10.1% | +9.4% | +10.4% | +0.9 |
| tarot_680pro | itki.esc_kutle_kg | +2.2% | +2.2% | +9.4% | +8.8% | +9.6% | +0.8 |
| tarot_680pro | itki.kf | +0.0% | -10.0% | +0.0% | +0.0% | +0.0% | +0.0 |
| tarot_690 | sase.bos_kutle_kg | +2.3% | +2.3% | +1.9% | +1.7% | +1.8% | +0.6 |
| tarot_690 | sase.kol_kutle_orani | +0.0% | +0.0% | +15.4% | +14.2% | +15.1% | +3.5 |
| tarot_690 | sase.govde_kutu_m (ölçek) | +0.0% | +0.0% | +3.0% | +2.8% | +2.8% | +0.0 |
| tarot_690 | batarya.kutle_kg | +2.6% | +2.6% | +0.3% | +0.6% | +0.3% | -0.8 |
| tarot_690 | sase.batarya_montaj.z (m) | +0.0% | +0.0% | -8.8% | -8.1% | +0.0% | +21.1 |
| tarot_690 | itki.motor_kutle_kg | +1.1% | +1.1% | +4.7% | +4.3% | +4.7% | +0.4 |
| tarot_690 | itki.pervane_kutle_kg | +2.5% | +2.5% | +10.9% | +10.0% | +11.1% | +1.0 |
| tarot_690 | itki.esc_kutle_kg | +2.3% | +2.3% | +10.1% | +9.3% | +10.3% | +1.0 |
| tarot_690 | itki.kf | +0.0% | -10.0% | +0.0% | +0.0% | +0.0% | +0.0 |
| tarot_fy650_ironman | sase.bos_kutle_kg | +2.4% | +2.4% | +1.7% | +1.6% | +1.6% | +0.5 |
| tarot_fy650_ironman | sase.kol_kutle_orani | +0.0% | +0.0% | +14.0% | +13.1% | +13.9% | +3.6 |
| tarot_fy650_ironman | sase.govde_kutu_m (ölçek) | +0.0% | +0.0% | +2.9% | +2.7% | +2.6% | +0.0 |
| tarot_fy650_ironman | batarya.kutle_kg | +2.4% | +2.4% | +0.3% | +0.6% | +0.2% | -0.8 |
| tarot_fy650_ironman | sase.batarya_montaj.z (m) | +0.0% | +0.0% | -8.9% | -8.3% | +0.0% | +19.1 |
| tarot_fy650_ironman | itki.motor_kutle_kg | +1.3% | +1.3% | +5.0% | +4.7% | +5.1% | +0.5 |
| tarot_fy650_ironman | itki.pervane_kutle_kg | +0.3% | +0.3% | +1.0% | +0.9% | +1.0% | +0.1 |
| tarot_fy650_ironman | itki.esc_kutle_kg | +0.7% | +0.7% | +2.7% | +2.6% | +2.8% | +0.3 |
| tarot_fy650_ironman | itki.kf | +0.0% | -10.0% | +0.0% | +0.0% | +0.0% | +0.0 |
| tarot_xs690 | sase.bos_kutle_kg | +25.7% | +25.7% | +20.3% | +19.1% | +19.9% | +5.1 |
| tarot_xs690 | sase.kol_kutle_orani | +0.0% | +0.0% | +21.0% | +19.7% | +21.0% | +4.8 |
| tarot_xs690 | sase.govde_kutu_m (ölçek) | +0.0% | +0.0% | +4.2% | +3.9% | +3.9% | +0.0 |
| tarot_xs690 | batarya.kutle_kg | +2.2% | +2.2% | +0.3% | +0.5% | +0.2% | -0.8 |
| tarot_xs690 | sase.batarya_montaj.z (m) | +0.0% | +0.0% | -8.7% | -8.1% | +0.0% | +17.9 |
| tarot_xs690 | itki.motor_kutle_kg | +0.9% | +0.9% | +3.8% | +3.6% | +3.9% | +0.3 |
| tarot_xs690 | itki.pervane_kutle_kg | +2.4% | +2.4% | +10.6% | +10.0% | +11.0% | +0.9 |
| tarot_xs690 | itki.esc_kutle_kg | +2.9% | +2.9% | +12.4% | +11.7% | +12.8% | +1.0 |
| tarot_xs690 | itki.kf | +0.0% | -10.0% | +0.0% | +0.0% | +0.0% | +0.0 |
| zd850_hexa | sase.bos_kutle_kg | +4.5% | +4.5% | +3.2% | +3.1% | +3.2% | +0.6 |
| zd850_hexa | sase.kol_kutle_orani | +0.0% | +0.0% | +25.9% | +25.3% | +26.6% | +6.7 |
| zd850_hexa | sase.govde_kutu_m (ölçek) | +0.0% | +0.0% | +5.5% | +5.4% | +5.0% | +0.0 |
| zd850_hexa | batarya.kutle_kg | +1.6% | +1.6% | +0.1% | +0.3% | +0.1% | -0.7 |
| zd850_hexa | sase.batarya_montaj.z (m) | +0.0% | +0.0% | -4.5% | -4.4% | +0.0% | +13.1 |
| zd850_hexa | itki.motor_kutle_kg | +1.0% | +1.0% | +4.0% | +4.0% | +4.2% | +0.3 |
| zd850_hexa | itki.pervane_kutle_kg | +2.4% | +2.4% | +9.4% | +9.2% | +9.7% | +0.7 |
| zd850_hexa | itki.esc_kutle_kg | +2.2% | +2.2% | +8.8% | +8.6% | +9.1% | +0.7 |
| zd850_hexa | itki.kf | +0.0% | -10.0% | +0.0% | +0.0% | +0.0% | +0.0 |

## 4. Devir dayanağı denetimi (KV sınırı)

60/60 tablo: en yüksek devir / (KV·V) en küçük 0.53, medyan 0.73, en büyük 0.92. Mekanik devirde oran < 1 olmalı; elektriksel devir ≥ 3 verirdi. Bütün tablolar mekanik devirle tutarlı.

| Ham tablo | KV | V | V kaynağı | rpm_max | Oran |
|---|---:|---:|---|---:|---:|
| hobbywing_m4006highprot_330kv_msc16x5_4_6s | 330 | 23.0 | tablo | 5516 | 0.727 |
| hobbywing_m4006highprot_330kv_msc17x5_8_6s | 330 | 23.0 | tablo | 5177 | 0.682 |
| hobbywing_m4006light_350kv_msc16x5_4_6s | 350 | 23.0 | tablo | 5618 | 0.698 |
| hobbywing_xrotor2807_1300kv_hq7x3_5x3_6s | 1300 | 24.0 | tablo | 22329 | 0.716 |
| hobbywing_xrotor2807_1700kv_hq7x4x3_4s | 1700 | 16.0 | tablo | 18503 | 0.680 |
| hobbywing_xrotor2812_1100kv_hq8x4_5x3_6s | 1100 | 24.0 | tablo | 17186 | 0.651 |
| hobbywing_xrotor2812_900kv_hq9x5x3_6s | 900 | 24.0 | tablo | 13930 | 0.645 |
| hobbywing_xrotor3110_1150kv_hq8x4x3_6s | 1150 | 24.0 | tablo | 20074 | 0.727 |
| hobbywing_xrotor3115_1050kv_hq8x4_5x3_6s | 1050 | 24.0 | tablo | 18729 | 0.743 |
| hobbywing_xrotor3115_900kv_hq10x5x3_6s | 900 | 24.0 | tablo | 14171 | 0.656 |
| sunnysky_er2205_2500kv_gf5040x3_4s | 2500 | 14.8 | tablo | 29573 | 0.799 |
| sunnysky_er2207_1800kv_gf5045x3_6s | 1800 | 22.2 | tablo | 31033 | 0.777 |
| sunnysky_m4006_740kv_cn15x5_5_4s | 740 | 14.8 | tablo | 6236 | 0.569 |
| sunnysky_r2205_2300kv_gf5045x3_4s | 2300 | 14.8 | tablo | 25404 | 0.746 |
| sunnysky_r2207_2580kv_gf5040x3_4s | 2580 | 14.8 | tablo | 31796 | 0.833 |
| sunnysky_v2806_400kv_cn12x5_6s | 400 | 22.2 | tablo | 6050 | 0.681 |
| sunnysky_v2806_650kv_cn12x5_4s | 650 | 14.8 | tablo | 6448 | 0.670 |
| sunnysky_v3506_400kv_cn15x5_5_4s | 400 | 14.8 | tablo | 4056 | 0.685 |
| sunnysky_v3506_650kv_cn13x5_4s | 650 | 14.8 | tablo | 6273 | 0.652 |
| sunnysky_v3508_380kv_cn15x5_5_6s | 380 | 22.2 | tablo | 5463 | 0.648 |
| sunnysky_v3508_580kv_cn15x5_5_4s | 580 | 14.8 | tablo | 5472 | 0.637 |
| sunnysky_v3508_700kv_cn15x5_5_4s | 700 | 14.8 | tablo | 5638 | 0.544 |
| sunnysky_v4006_380kv_cn15x5_5_4s | 380 | 14.8 | tablo | 4190 | 0.745 |
| sunnysky_v4006_740kv_cn13x5_4s | 740 | 14.8 | tablo | 7239 | 0.661 |
| sunnysky_v4008_380kv_cn17x6_2_4s | 380 | 14.8 | tablo | 4078 | 0.725 |
| sunnysky_v4008_600kv_cn15x5_5_4s | 600 | 14.8 | tablo | 5757 | 0.648 |
| sunnysky_v4014_400kv_cn15x5_5_6s | 400 | 22.2 | tablo | 6773 | 0.763 |
| sunnysky_v5208_340kv_c18x6_5_6s | 340 | 22.2 | tablo | 5479 | 0.726 |
| sunnysky_x2212_1250kv_apc8060_3s | 1250 | 11.1 | tablo | 11277 | 0.813 |
| sunnysky_x2212_1250kv_apc9045_3s | 1250 | 11.1 | tablo | 11234 | 0.810 |
| sunnysky_x2212_1400kv_apc8060_3s | 1400 | 11.1 | tablo | 12025 | 0.774 |
| sunnysky_x2212_800kv_gf9045_4s | 800 | 14.8 | tablo | 9828 | 0.830 |
| sunnysky_x2212_980kv_apc9045_3s | 980 | 11.1 | tablo | 9308 | 0.856 |
| sunnysky_x2216iii_1250kv_apc8060_3s | 1250 | 11.1 | tablo | 11303 | 0.815 |
| sunnysky_x2216iii_880kv_apc9045_3s | 880 | 11.1 | tablo | 8836 | 0.905 |
| sunnysky_x2216iii_950kv_apc9045_4s | 950 | 14.8 | tablo | 11593 | 0.825 |
| sunnysky_x2220_980kv_apc9047_3s | 980 | 11.1 | tablo | 10050 | 0.924 |
| sunnysky_x3510s_700kv_13x5_4s | 700 | 14.8 | tablo | 6991 | 0.675 |
| sunnysky_x4110s_400kv_cn15x5_5_6s | 400 | 22.2 | tablo | 7057 | 0.795 |
| sunnysky_x4110s_680kv_cn13x5_4s | 680 | 14.8 | tablo | 7865 | 0.781 |
| sunnysky_x4112s_400kv_cn16x6_6s | 400 | 22.2 | tablo | 6715 | 0.756 |
| sunnysky_x5212s_340kv_cn22x6_5_6s | 340 | 22.2 | tablo | 5418 | 0.718 |
| sunnysky_x6215s_350kv_c20x6_2_6s | 350 | 22.2 | tablo | 6087 | 0.783 |
| tmotor_air2213_1000kv_9_5x4_5_4s | 1000 | 16.0 | tablo | 8768 | 0.548 |
| tmotor_air2216ii_920kv_t1045_4s | 920 | 14.8 | nominal | 9857 | 0.724 |
| tmotor_f90_1300kv_hq7040x3_6s | 1300 | 22.2 | nominal | 19617 | 0.680 |
| tmotor_fpv2807_1250kv_7_5x4_6x3_6s | 1250 | 22.3 | tablo | 15966 | 0.574 |
| tmotor_fpv2810_900kv_9_5x5x3_6s | 900 | 22.3 | tablo | 11576 | 0.578 |
| tmotor_fpv3110_1580kv_7_5x4_6x3_6s | 1580 | 22.2 | tablo | 18470 | 0.526 |
| tmotor_mn2212v2_920kv_9545_3s | 920 | 11.1 | nominal | 7800 | 0.764 |
| tmotor_mn2806_400kv_12x4_6s | 400 | 23.6 | tablo | 6235 | 0.661 |
| tmotor_mn2806_650kv_13x4_4_4s | 650 | 15.5 | tablo | 6061 | 0.601 |
| tmotor_mn4004_300kv_15x5_6s | 300 | 24.0 | tablo | 4711 | 0.654 |
| tmotor_mn4006_380kv_15x5_6s | 380 | 24.0 | tablo | 6177 | 0.677 |
| tmotor_mn4014_330kv_17x5_8_6s | 330 | 22.2 | tablo | 5400 | 0.737 |
| tmotor_mn4014_400kv_15x5_6s | 400 | 22.2 | nominal | 6700 | 0.755 |
| tmotor_mn4110_300kv_17x5_8_6s | 300 | 23.8 | tablo | 5587 | 0.783 |
| tmotor_mn5006_450kv_17x5_8_4s | 450 | 15.7 | tablo | 5153 | 0.730 |
| tmotor_mn5008_400kv_16x5_4_6s | 400 | 23.5 | tablo | 7165 | 0.764 |
| tmotor_mn605s_320kv_22x6_6_6s | 320 | 23.8 | tablo | 6008 | 0.788 |
