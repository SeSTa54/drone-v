# Gövdelerin önerilen / kitle gelen bileşenleri (K80)

`dronev oneri-ozeti` ile üretilir; elle düzenlenmez. Veri: `veri/oneri_bilesen/<sase_id>.json` (köken beyan, her değerin kaynak URL'si ve alıntısı kayıtta). Seçim sütunu `dronev olustur`'un bugünkü ölçütüyle seçilen itki çifti + bataryadır; öneri seçimi değiştirmez, uyumsuzluk yalnız raporlanır.

Tolerans: pervane ±0.5 inç, tek KV beyanında ±%15.

## Öneri

| gövde | kit | motor (KV, kütle g) | ESC (A, kütle g, konum) | pervane (inç, kütle g) | batarya (hücre, mAh) |
|---|---|---|---|---|---|
| dji_f330 | belirsiz | – (920 KV, –) | 18 A, –, bilinmiyor | 8×4.5, – | 3S-4S, – |
| dji_f450 | arf | – (960 KV, 57) | 20 A, 27, bilinmiyor | 9.4×5, 13 | 3S-4S, – |
| dji_f550 | arf | DJI 2212 (E300) (920 KV, 50) | 15 A, –, bilinmiyor | 9.4×4.3, – | 3S-4S, – |
| dji_s1000 | arf | – (400 KV, 158) | 40 A, 35, kol | 15×5.2, 13 | 6S, 10000–20000 |
| dji_s900 | arf | – (400 KV, 158) | 40 A, 35, kol | 15×5.2, 13 | 6S, 10000–15000 |
| foxtech_hover1 | combo | T-Motor MN3508 KV380 (380 KV, 82) | 40 A, 15–18.5, bilinmiyor | 15×5, – | –, – |
| hexsoon_edu450 | arf | Hexsoon HS2216 (920 KV, –) | 20 A, –, bilinmiyor | 10×4.5, 17 | 3S (ArduPilot) / 4S (CubePilot) - çatışma, 3300–5300 |
| hexsoon_edu650 | arf | Hexsoon/T-MOTOR HS4012 (paket listesinde HS4010) (370 KV, –) | 40 A, –, bilinmiyor | 15×5.4, 24 | 6S, 8000–12000 |
| hobbyking_q680_v3 | yalniz_sase | öneri: 22~35 mm, 600~1000 KV (600–1000 KV, –) | 30 A, –, bilinmiyor | –×–, – | 3S, 2200–3300 |
| holybro_qav250 | combo | 2207 KV1950 (1950 KV, –) | 20 A, –, gövde | 5×–, – | 4S, 2200–3000 |
| holybro_s500_v2 | arf | Holybro 2216 KV920 (V2) (920 KV, –) | 20 A, –, bilinmiyor | 10×4.5, – | 4S, 3000–5000 |
| holybro_x500_v2 | arf | Holybro 2216 KV920 (920 KV, –) | 20 A, –, kol | 10×4.5, – | 4S, 3000–5000 |
| iflight_chimera7 | yalniz_sase | iFlight XING2 2809 1250KV (iFlight BNF ve ArduPilot referans yapısı) (1250 KV, 60.7) | 55 A, –, 4in1 | 7.5×3.7, – | 6S, 3000 |
| readytosky_s500 | yalniz_sase | önerilen (dahil değil): 2212 KV980; 2216 KV880/KV900; 3108 900KV (880–900–980 KV, –) | – A, –, – | 10–11–12×4.5–4.7–4.7–3.8, – | 3S-4S, 2200–5200 |
| readytosky_zd550 | yalniz_sase | 5010 750KV (bayi kitinde, marka yok); öneri: 3508 (750 KV, –) | 40 A, –, bilinmiyor | 12×4.5, – | 4S-6S, – |
| readytosky_zd680 | yalniz_sase | 5010 750KV (bayi kitinde, marka yok); kılavuz önerisi 3508 (750 KV, –) | 40 A, –, bilinmiyor | 15×5.5, – | 4S-6S, – |
| tarot_650_sport | yalniz_sase | Tarot 4006 620KV (TL68P02) (620 KV, 82) | 20–30 A, –, bilinmiyor | 12–15×–, – | 4S-6S, 4000–5000 |
| tarot_680pro | yalniz_sase | Tarot 4006 620KV (TL68P02) (620 KV, 82) | 20–30 A, –, bilinmiyor | 12–13×–, – | 4S, 4000–5000 |
| tarot_690 | yalniz_sase | 700KV 2814 - 550KV 4006 serisi (aralık; tek model yok) (550–700 KV, –) | 20–30 A, –, bilinmiyor | 11–13×–, – | 3S-4S, 2000–3000 |
| tarot_fy650_ironman | yalniz_sase | 620~980KV 2212~4006 brushless (aralık) (620–980 KV, –) | 20–30 A, –, bilinmiyor | 10–11×–, – | 3S-4S, 3000–5000 |
| tarot_xs690 | yalniz_sase | Tarot 4008 Martin 330KV (TL2955) (330 KV, 85) | 30–40 A, –, bilinmiyor | 14–17×–, – | 4S-6S, 4000–5000 |
| zd850_hexa | yalniz_sase | öneri: 38-42 sınıfı (en az 3508); robu.in combo: 5010 360KV (360 KV, –) | 40–50 A, –, bilinmiyor | 12–16×–, – | 2S-6S, – |

## Bugünkü seçimle karşılaştırma

| gövde | seçilen itki çifti | batarya | hücre | pervane | KV |
|---|---|---|---|---|---|
| dji_f330 | sunnysky_x2216iii_1250kv_apc8060_3s | tattu_3s_5300_35c | 3S: uyumlu | 8": uyumlu | 1250: uyumsuz |
| dji_f450 | sunnysky_x2216iii_880kv_apc9045_3s | tattu_3s_5300_35c | 3S: uyumlu | 9": uyumlu | 880: uyumlu |
| dji_f550 | tmotor_mn2212v2_920kv_9545_3s | tattu_3s_5300_35c | 3S: uyumlu | 9.5": uyumlu | 920: uyumlu |
| dji_s1000 | sunnysky_v4008_600kv_cn15x5_5_4s | tattu_4s_10000_25c | 4S: uyumsuz | 15": uyumlu | 600: uyumsuz |
| dji_s900 | sunnysky_v4008_600kv_cn15x5_5_4s | tattu_4s_10000_25c | 4S: uyumsuz | 15": uyumlu | 600: uyumsuz |
| foxtech_hover1 | tmotor_mn4004_300kv_15x5_6s | tattu_6s_10000_30c | 6S: öneri yok | 15": uyumlu | 300: uyumsuz |
| hexsoon_edu450 | sunnysky_x2212_980kv_apc9045_3s | tattu_3s_5300_35c | 3S: uyumlu | 9": uyumsuz | 980: uyumlu |
| hexsoon_edu650 | tmotor_mn2806_650kv_13x4_4_4s | tattu_4s_3700_45c | 4S: uyumsuz | 13": uyumsuz | 650: uyumsuz |
| hobbyking_q680_v3 | tmotor_mn2806_650kv_13x4_4_4s | tattu_4s_10000_25c | 4S: uyumsuz | 13": öneri yok | 650: uyumlu |
| holybro_qav250 | seçim yok (fizik kapısından geçen bileşim yok) | – | – | – | – |
| holybro_s500_v2 | sunnysky_x2212_980kv_apc9045_3s | tattu_3s_5300_35c | 3S: uyumsuz | 9": uyumsuz | 980: uyumlu |
| holybro_x500_v2 | sunnysky_x2220_980kv_apc9047_3s | tattu_3s_5300_35c | 3S: uyumsuz | 9": uyumsuz | 980: uyumlu |
| iflight_chimera7 | seçim yok (fizik kapısından geçen bileşim yok) | – | – | – | – |
| readytosky_s500 | tmotor_mn2806_400kv_12x4_6s | tattu_6s_6000_35c | 6S: uyumsuz | 12": uyumlu | 400: uyumsuz |
| readytosky_zd550 | tmotor_mn2806_650kv_13x4_4_4s | tattu_4s_10000_25c | 4S: uyumlu | 13": uyumsuz | 650: uyumlu |
| readytosky_zd680 | tmotor_mn2806_650kv_13x4_4_4s | tattu_4s_10000_25c | 4S: uyumlu | 13": uyumsuz | 650: uyumlu |
| tarot_650_sport | tmotor_mn3508_380kv_15x5_4s | tattu_4s_5200_35c | 4S: uyumlu | 15": uyumlu | 380: uyumsuz |
| tarot_680pro | tmotor_mn2806_400kv_12x4_6s | tattu_6s_10000_30c | 6S: uyumsuz | 12": uyumlu | 400: uyumsuz |
| tarot_690 | tmotor_mn2806_400kv_12x4_6s | tattu_6s_10000_30c | 6S: uyumsuz | 12": uyumlu | 400: uyumsuz |
| tarot_fy650_ironman | tmotor_air2216ii_920kv_t1045_4s | tattu_4s_10000_25c | 4S: uyumlu | 10": uyumlu | 920: uyumlu |
| tarot_xs690 | tmotor_mn2806_650kv_13x4_4_4s | tattu_4s_10000_25c | 4S: uyumlu | 13": uyumsuz | 650: uyumsuz |
| zd850_hexa | tmotor_mn2806_400kv_12x4_6s | tattu_6s_6000_35c | 6S: uyumlu | 12": uyumlu | 400: uyumlu |

Toplam: uyumlu 32, uyumsuz 26, öneri yok 2
