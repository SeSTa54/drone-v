# İtki uydurma denetimi

`dronev katsayi-denetim` tarafından üretildi (2026-12-19). Elle düzenlemeyin.

F = kf·ω² orijinden en küçük kareler (K16, K34). Artık işareti ölçüm − tahmin. Dilimler ω'ya göre sıralı eşit sayılı alt/orta/üst gruplardır. Ortalama göreli hatası %10'u aşan dilim uyarı verir; R² tek başına kabul ölçütü değildir (K37). RPM dayanağı (K40): üretici tablolarında devrin mekanik takometreyle mi, ESC elektriksel devrinden mi geldiği belirtilmez; teyit edilene kadar `bilinmiyor`. Devir 2 kat hatalıysa kf ve km 4 kat değişir, km/kf oranı değişmez.

| İtki çifti | n | ω aralığı (rad/s) | R² | RMSE F (N) | alt / orta / üst göreli yanlılık | km yöntemi | RPM dayanağı | Uyarı |
|---|---:|---|---:|---:|---|---|---|---|
| `hobbywing_m4006highprot_330kv_msc16x5_4_6s` | 22 | 227–578 | 0.9991 | 0.163 | -5.5% / -1.0% / +0.6% | tork tablosu, R²=0.999 | bilinmiyor | – |
| `hobbywing_m4006highprot_330kv_msc17x5_8_6s` | 22 | 220–542 | 0.9993 | 0.148 | -3.1% / -0.3% / +0.1% | tork tablosu, R²=0.999 | bilinmiyor | – |
| `hobbywing_m4006light_350kv_msc16x5_4_6s` | 22 | 243–588 | 0.9987 | 0.197 | -4.7% / -0.8% / +0.4% | tork tablosu, R²=0.999 | bilinmiyor | – |
| `hobbywing_xrotor2807_1300kv_hq7x3_5x3_6s` | 7 | 1144–2338 | 0.9960 | 0.470 | -6.2% / -2.0% / +1.8% | oran (C_P/C_T=0.4, K16/K35) | bilinmiyor | – |
| `hobbywing_xrotor2807_1700kv_hq7x4x3_4s` | 7 | 951–1938 | 0.9928 | 0.499 | -9.5% / -1.9% / +2.4% | oran (C_P/C_T=0.4, K16/K35) | bilinmiyor | – |
| `hobbywing_xrotor2812_1100kv_hq8x4_5x3_6s` | 7 | 899–1800 | 0.9964 | 0.575 | -5.1% / -1.6% / +1.6% | oran (C_P/C_T=0.4, K16/K35) | bilinmiyor | – |
| `hobbywing_xrotor2812_900kv_hq9x5x3_6s` | 7 | 722–1459 | 0.9923 | 0.778 | -9.4% / -1.8% / +2.4% | oran (C_P/C_T=0.4, K16/K35) | bilinmiyor | – |
| `hobbywing_xrotor3110_1150kv_hq8x4x3_6s` | 7 | 964–2102 | 0.9948 | 0.707 | -10.2% / -1.8% / +1.9% | oran (C_P/C_T=0.4, K16/K35) | bilinmiyor | 964–1367 rad/s diliminde ortalama göreli hata -10.2% |
| `hobbywing_xrotor3115_1050kv_hq8x4_5x3_6s` | 7 | 903–1961 | 0.9950 | 0.852 | -7.8% / -2.2% / +2.0% | oran (C_P/C_T=0.4, K16/K35) | bilinmiyor | – |
| `hobbywing_xrotor3115_900kv_hq10x5x3_6s` | 7 | 733–1484 | 0.9930 | 1.176 | -8.8% / -1.9% / +2.4% | oran (C_P/C_T=0.4, K16/K35) | bilinmiyor | – |
| `sunnysky_er2205_2500kv_gf5040x3_4s` | 11 | 918–3097 | 0.9996 | 0.066 | +1.4% / -0.8% / +0.2% | oran (C_P/C_T=0.4, K16/K35) | bilinmiyor | – |
| `sunnysky_er2207_1800kv_gf5045x3_6s` | 13 | 820–3250 | 0.9998 | 0.061 | -1.3% / +0.6% / +0.0% | oran (C_P/C_T=0.4, K16/K35) | bilinmiyor | – |
| `sunnysky_m4006_740kv_cn15x5_5_4s` | 11 | 204–653 | 0.9964 | 0.383 | -6.2% / -2.5% / +1.5% | oran (C_P/C_T=0.31, K16/K35) | bilinmiyor | – |
| `sunnysky_r2205_2300kv_gf5045x3_4s` | 11 | 811–2660 | 0.9997 | 0.053 | -1.8% / +0.0% / -0.1% | oran (C_P/C_T=0.4, K16/K35) | bilinmiyor | – |
| `sunnysky_r2207_2580kv_gf5040x3_4s` | 11 | 932–3330 | 0.9995 | 0.078 | +1.6% / +0.2% / -0.3% | oran (C_P/C_T=0.4, K16/K35) | bilinmiyor | – |
| `sunnysky_v2806_400kv_cn12x5_6s` | 8 | 303–634 | 0.9979 | 0.108 | -5.7% / -0.1% / +0.7% | oran (C_P/C_T=0.31, K16/K35) | bilinmiyor | – |
| `sunnysky_v2806_650kv_cn12x5_4s` | 10 | 302–675 | 0.9968 | 0.159 | -6.0% / -0.9% / +1.0% | oran (C_P/C_T=0.31, K16/K35) | bilinmiyor | – |
| `sunnysky_v3506_400kv_cn15x5_5_4s` | 8 | 200–425 | 0.9933 | 0.199 | -5.6% / -1.9% / +1.7% | oran (C_P/C_T=0.31, K16/K35) | bilinmiyor | – |
| `sunnysky_v3506_650kv_cn13x5_4s` | 11 | 246–657 | 0.9990 | 0.115 | -1.5% / -0.5% / -0.0% | oran (C_P/C_T=0.31, K16/K35) | bilinmiyor | – |
| `sunnysky_v3508_380kv_cn15x5_5_6s` | 13 | 206–572 | 0.9952 | 0.333 | -8.1% / -3.2% / +1.2% | oran (C_P/C_T=0.31, K16/K35) | bilinmiyor | – |
| `sunnysky_v3508_580kv_cn15x5_5_4s` | 13 | 202–573 | 0.9977 | 0.227 | -8.1% / -1.7% / +1.4% | oran (C_P/C_T=0.31, K16/K35) | bilinmiyor | – |
| `sunnysky_v3508_700kv_cn15x5_5_4s` | 14 | 197–590 | 0.9888 | 0.587 | -9.5% / -6.3% / +2.2% | oran (C_P/C_T=0.31, K16/K35) | bilinmiyor | – |
| `sunnysky_v4006_380kv_cn15x5_5_4s` | 9 | 201–439 | 0.9971 | 0.138 | -4.5% / +0.5% / +0.3% | oran (C_P/C_T=0.31, K16/K35) | bilinmiyor | – |
| `sunnysky_v4006_740kv_cn13x5_4s` | 13 | 256–758 | 0.9968 | 0.282 | -6.3% / -2.9% / +0.9% | oran (C_P/C_T=0.31, K16/K35) | bilinmiyor | – |
| `sunnysky_v4008_380kv_cn17x6_2_4s` | 12 | 162–427 | 0.9972 | 0.215 | -8.6% / -1.5% / +0.9% | oran (C_P/C_T=0.3, K16/K35) | bilinmiyor | – |
| `sunnysky_v4008_600kv_cn15x5_5_4s` | 14 | 202–603 | 0.9961 | 0.338 | -8.1% / -3.4% / +1.5% | oran (C_P/C_T=0.31, K16/K35) | bilinmiyor | – |
| `sunnysky_v4014_400kv_cn15x5_5_6s` | 10 | 322–709 | 0.9963 | 0.433 | -6.7% / -1.8% / +1.6% | oran (C_P/C_T=0.31, K16/K35) | bilinmiyor | – |
| `sunnysky_v5208_340kv_c18x6_5_6s` | 11 | 229–574 | 0.9990 | 0.253 | -2.7% / -0.6% / +0.5% | oran (C_P/C_T=0.3, K16/K35) | bilinmiyor | – |
| `sunnysky_x2212_1250kv_apc8060_3s` | 9 | 401–1181 | 0.9973 | 0.135 | -7.7% / -2.0% / +0.8% | oran (C_P/C_T=0.4, K16/K35) | bilinmiyor | – |
| `sunnysky_x2212_1250kv_apc9045_3s` | 11 | 361–1176 | 0.9979 | 0.148 | -7.2% / -1.9% / +1.5% | oran (C_P/C_T=0.4, K16/K35) | bilinmiyor | – |
| `sunnysky_x2212_1400kv_apc8060_3s` | 10 | 407–1259 | 0.9984 | 0.115 | -6.9% / -0.7% / +1.1% | oran (C_P/C_T=0.4, K16/K35) | bilinmiyor | – |
| `sunnysky_x2212_800kv_gf9045_4s` | 8 | 363–1029 | 0.9967 | 0.151 | -8.2% / -2.6% / +1.6% | oran (C_P/C_T=0.4, K16/K35) | bilinmiyor | – |
| `sunnysky_x2212_980kv_apc9045_3s` | 6 | 357–975 | 0.9992 | 0.060 | -5.3% / -0.6% / +0.8% | oran (C_P/C_T=0.4, K16/K35) | bilinmiyor | – |
| `sunnysky_x2216iii_1250kv_apc8060_3s` | 9 | 399–1184 | 0.9971 | 0.142 | -5.6% / -2.5% / +1.0% | oran (C_P/C_T=0.4, K16/K35) | bilinmiyor | – |
| `sunnysky_x2216iii_880kv_apc9045_3s` | 7 | 359–925 | 0.9962 | 0.125 | -5.6% / -2.7% / +1.6% | oran (C_P/C_T=0.4, K16/K35) | bilinmiyor | – |
| `sunnysky_x2216iii_950kv_apc9045_4s` | 12 | 362–1214 | 0.9963 | 0.225 | -9.2% / -3.1% / +1.0% | oran (C_P/C_T=0.4, K16/K35) | bilinmiyor | – |
| `sunnysky_x2220_980kv_apc9047_3s` | 9 | 359–1052 | 0.9973 | 0.136 | +3.6% / +1.0% / -0.9% | oran (C_P/C_T=0.4, K16/K35) | bilinmiyor | – |
| `sunnysky_x3510s_700kv_13x5_4s` | 12 | 258–732 | 0.9985 | 0.188 | -6.0% / -2.2% / +0.6% | oran (C_P/C_T=0.31, K16/K35) | bilinmiyor | – |
| `sunnysky_x4110s_400kv_cn15x5_5_6s` | 14 | 207–739 | 0.9972 | 0.441 | -8.4% / -1.4% / +0.9% | oran (C_P/C_T=0.31, K16/K35) | bilinmiyor | – |
| `sunnysky_x4110s_680kv_cn13x5_4s` | 11 | 264–824 | 0.9972 | 0.334 | -7.8% / -2.1% / +1.5% | oran (C_P/C_T=0.31, K16/K35) | bilinmiyor | – |
| `sunnysky_x4112s_400kv_cn16x6_6s` | 13 | 255–703 | 0.9992 | 0.286 | -3.2% / +0.4% / +0.0% | oran (C_P/C_T=0.31, K16/K35) | bilinmiyor | – |
| `sunnysky_x5212s_340kv_cn22x6_5_6s` | 11 | 216–567 | 0.9983 | 0.850 | -4.6% / -1.9% / +0.9% | oran (C_P/C_T=0.3, K16/K35) | bilinmiyor | – |
| `sunnysky_x6215s_350kv_c20x6_2_6s` | 9 | 269–637 | 0.9992 | 0.396 | -0.9% / -0.4% / +0.3% | oran (C_P/C_T=0.3, K16/K35) | bilinmiyor | – |
| `tmotor_air2213_1000kv_9_5x4_5_4s` | 15 | 358–918 | 0.9997 | 0.054 | -2.3% / -0.6% / +0.3% | tork tablosu, R²=0.998 | bilinmiyor | – |
| `tmotor_air2216ii_920kv_t1045_4s` | 4 | 423–1032 | 0.9995 | 0.094 | -4.5% / +0.9% / +0.1% | tork tablosu, R²=1.000 | bilinmiyor | – |
| `tmotor_f90_1300kv_hq7040x3_6s` | 11 | 858–2054 | 0.9948 | 0.466 | -10.4% / -2.2% / +1.7% | oran (C_P/C_T=0.4, K16/K35) | bilinmiyor | 858–1227 rad/s diliminde ortalama göreli hata -10.4% |
| `tmotor_fpv2807_1250kv_7_5x4_6x3_6s` | 10 | 241–1672 | 0.9996 | 0.140 | -8.1% / -1.3% / +0.5% | tork tablosu, R²=0.999 | bilinmiyor | – |
| `tmotor_fpv2810_900kv_9_5x5x3_6s` | 10 | 173–1212 | 0.9993 | 0.202 | -17.8% / -1.3% / +0.6% | tork tablosu, R²=0.999 | bilinmiyor | 173–654 rad/s diliminde ortalama göreli hata -17.8% |
| `tmotor_fpv3110_1580kv_7_5x4_6x3_6s` | 10 | 310–1934 | 0.9996 | 0.206 | -13.4% / -1.1% / +0.6% | tork tablosu, R²=0.999 | bilinmiyor | 310–1107 rad/s diliminde ortalama göreli hata -13.4% |
| `tmotor_mn2212v2_920kv_9545_3s` | 5 | 461–817 | 0.9916 | 0.137 | -5.0% / -2.5% / +3.5% | oran (C_P/C_T=0.4, K16/K35) | bilinmiyor | – |
| `tmotor_mn2806_400kv_12x4_6s` | 13 | 323–653 | 0.9996 | 0.044 | -1.3% / -0.4% / +0.4% | tork tablosu, R²=0.986 | bilinmiyor | – |
| `tmotor_mn2806_650kv_13x4_4_4s` | 13 | 314–635 | 0.9996 | 0.054 | -1.5% / -0.4% / +0.4% | tork tablosu, R²=0.993 | bilinmiyor | – |
| `tmotor_mn4004_300kv_15x5_6s` | 7 | 299–493 | 0.9992 | 0.076 | -0.6% / -0.3% / +0.1% | tork tablosu, R²=0.993 | bilinmiyor | – |
| `tmotor_mn4006_380kv_15x5_6s` | 7 | 392–647 | 0.9995 | 0.106 | -0.6% / -0.5% / +0.3% | tork tablosu, R²=0.999 | bilinmiyor | – |
| `tmotor_mn4014_330kv_17x5_8_6s` | 5 | 356–565 | 0.9927 | 0.457 | +2.2% / +0.4% / -1.3% | oran (C_P/C_T=0.3, K16/K35) | bilinmiyor | – |
| `tmotor_mn4014_400kv_15x5_6s` | 5 | 471–702 | 0.9938 | 0.381 | +3.9% / -1.2% / -0.4% | oran (C_P/C_T=0.31, K16/K35) | bilinmiyor | – |
| `tmotor_mn4110_300kv_17x5_8_6s` | 23 | 294–585 | 0.9977 | 0.256 | -3.4% / -0.7% / +0.7% | tork tablosu, R²=0.998 | bilinmiyor | – |
| `tmotor_mn5006_450kv_17x5_8_4s` | 11 | 246–540 | 0.9994 | 0.131 | -2.7% / -0.6% / +0.5% | tork tablosu, R²=0.999 | bilinmiyor | – |
| `tmotor_mn5008_400kv_16x5_4_6s` | 11 | 359–750 | 0.9994 | 0.208 | -1.5% / -1.0% / +0.7% | tork tablosu, R²=0.998 | bilinmiyor | – |
| `tmotor_mn605s_320kv_22x6_6_6s` | 20 | 297–629 | 0.9987 | 0.511 | -2.5% / -0.7% / +0.3% | tork tablosu, R²=0.996 | bilinmiyor | – |

Uyarılı kayıt sayısı: 4.
