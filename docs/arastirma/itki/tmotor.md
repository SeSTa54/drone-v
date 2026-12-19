# T-Motor itki tabloları (Aşama 1B, Problem 1)

Ayrıştırıcı: `dronev/itki_kaynak/tmotor.py` (`ayristir(yol, kaynak_url)`), test: `tests/test_itki_kaynak_tmotor.py`.
Ham kopyalar: `veri/ham/kaynak/tmotor/*.html` (28 sayfa). Erişim tarihi 2026-12-12; sayfalar `curl` ile tarayıcı
User-Agent'ı kullanılarak indirildi (403 yok, WebFetch gerekmedi).

## Kaynak sayfa yapısı

| Site | Sayfa türü | Test verisi |
|---|---|---|
| `store.tmotor.com/product/<ad>.html` | MN Navigator (MN40xx, MN41xx, MN501-S…MN701-S), Antigravity (MN2806, MN4004, MN4006, MN5006, MN5008), Air Gear kombo setleri | HTML `<table>` |
| `uav-en.tmotor.com/2026/fpv-motor_0126/<no>.html` | FPV / long-range motorları (2807, 2810, 2812, 2814, 3110, 3115, 4214, 4720, 5315, 5318) | HTML `<table>` |
| `uav-en.tmotor.com/2026/fpv-motor_0806/<no>.html` | 4320, 4218, 3215, 2207 | yalnız özellik tablosu; test tablosu HTML'de yok |

- Test tablosu: başlık satırında `RPM` ve `Thrust` var; sütun sırası sayfadan sayfaya değişiyor (ör. MN4014:
  `Item No. | Voltage | Prop | Throttle | Current | Power | Thrust (G) | RPM …`; MN2806: `… Thrust (g) | Torque (N*m) |
  Current | RPM …`; FPV: `Type | Propeller | Voltage | Throttle (%) | Current | RPM | Thrust | … | Torque (N.m)`).
  Sütunlar başlıktan anahtar sözcükle eşleniyor, birim başlıktaki parantezden (`g`, `kgf`, `N`; `N*m`, `N.m`, `kgf.cm`).
- Motor/voltaj/pervane hücreleri `rowspan` ile blok kapsıyor (MN4014: `rowspan="15"` motor, `rowspan="5"` pervane);
  ızgara açılıp blok = ardışık aynı (motor, pervane) satırları.
- Her tablo sayfada iki kez var (masaüstü + mobil görünüm). Ham kopyada farklı tablolar bir kez saklanır; ayrıştırıcı
  aynı (motor, pervane) bloğunu ilk görüldüğü yerden alır.
- Motor kütlesi özellik tablolarından: `Weight (Incl. Cable)`, `Weight Including Cables`, `Motor Weight (indl. Cable)`,
  `Motor Weight（g） | 46g Weight (incl. cables)`. Çok KV'li sayfada `KV | 450` / `Test Item | MN4014 KV330` /
  `Recommended Voltage | KV1250` satırı o andaki KV'yi belirler (MN5006: KV300 108 g, KV450 106 g).
- Vida aralığı yalnız FPV sayfalarında metin (`Screw Diameter | Φ19-M3-4` -> 19 mm); MN/Air sayfalarında yalnız çizim
  görselinde, bu yüzden tahmini (stator çapına göre 16/19/25/30/35 mm; `tahmini_alanlar`'da).
- Pervane kütlesi yalnız Air Gear kombo sayfasında (`Weight (Single Propeller) | 3.36g`, tek pervaneli sayfada
  kullanılır); diğerlerinde `0.012·(D/10")^2.2·(kanat/2)` kg tahmini. ESC kütlesi her zaman tahmini
  (`5 g + 0.8 g/A × I_max`; katsayi zaten `esc_kutle_kg`'yi tahmini sayar).
- Hücre sayısı: tablo voltajının medyanından, `3.0n ≤ V ≤ 4.35n` olan standart n'lerden V/3.95'e en yakını
  (22.2 V, 24 V -> 6S; 16 V -> 4S; 29.6 V -> 8S; 44.4 V, 48 V -> 12S). Sunnysky ayrıştırıcısıyla aynı kural.
- Pervane adı: `15*5CF`, `P13*4.4`, `c7.5*4.6*3` (3 kanat), 4 haneli kod `MF9545` / `T1045` (ÇÇAA; ÇÇ > 30 ise Ç.Ç).
  Adımı olmayan adlar (`P12`, `P15`) çözülmez, adım uydurulmaz.
- Tork kontrolü: bir satırda bile τ·ω > 1.02·V·I (mekanik güç elektrik gücünü aşıyor) ise tork sütunu bırakılır,
  km K16 oranına düşer ve kayıt `kaynak` notunda belirtilir.

## Çıkarılan ikililer (`veri/ham/<id>.json` -> `veri/itki/<id>.json`)

`python -m dronev.cli katsayi veri/ham/<id>.json` ile üretildi. Hepsinde tablo %100 gaz satırını içerir.

| id | motor | KV | pervane | hücre | kf (N·s²) | km (N·m·s²) | ω_max (rad/s) | kf R² | tork | ham dosya |
|---|---|---|---|---|---|---|---|---|---|---|
| `tmotor_air2213_1000kv_9_5x4_5_4s` | AIR2213 | 1000 | MF9545 (9.5x4.5) | 4S | 1.424e-05 | 1.873e-07 | 918.18 | 0.9997 | ölçülmüş, R²=0.998 | air-gear-355-combo-set.html |
| `tmotor_mn2806_400kv_12x4_6s` | MN2806 | 400 | P12x4 | 6S | 2.206e-05 | 3.583e-07 | 652.93 | 0.9996 | ölçülmüş, R²=0.986 | mn2806-motor-antigravity-type.html |
| `tmotor_mn2806_650kv_13x4_4_4s` | MN2806 | 650 | P13x4.4 | 4S | 2.759e-05 | 4.556e-07 | 634.71 | 0.9996 | ölçülmüş, R²=0.993 | mn2806-motor-antigravity-type.html |
| `tmotor_mn4004_300kv_15x5_6s` | MN4004 | 300 | 15x5 CF | 6S | 5.218e-05 | 9.842e-07 | 493.33 | 0.9992 | ölçülmüş, R²=0.993 | mn4004-kv300-motor-antigravity-type.html |
| `tmotor_mn4006_380kv_15x5_6s` | MN4006 | 380 | 15x5 CF | 6S | 5.167e-05 | 9.623e-07 | 646.85 | 0.9995 | ölçülmüş, R²=0.999 | mn4006-kv380-motor-antigravity-type.html |
| `tmotor_mn4014_330kv_17x5_8_6s` | MN4014 | 330 | 17x5.8 CF | 6S | 8.08e-05 | 2.221e-06 | 565.49 | 0.9927 | yok (K16 oranı) | mn4014-kv330-motor-navigator-type.html |
| `tmotor_mn4110_300kv_17x5_8_6s` | MN4110 | 300 | P17x5.8 | 6S | 8.237e-05 | 1.657e-06 | 585.07 | 0.9977 | ölçülmüş, R²=0.998 | mn4110-motor-navigator-type.html |
| `tmotor_mn5008_400kv_16x5_4_6s` | MN5008 | 400 | P16x5.4 | 6S | 6.194e-05 | 1.183e-06 | 750.32 | 0.9994 | ölçülmüş, R²=0.998 | mn5008-kv170-motor-antigravity-type.html |
| `tmotor_mn605s_320kv_22x6_6_6s` | MN605-S | 320 | P22x6.6 | 6S | 0.0001737 | 4.089e-06 | 629.16 | 0.9987 | ölçülmüş, R²=0.996 | mn605-s-kv170-motor-navigator-type.html |
| `tmotor_fpv2807_1250kv_7_5x4_6x3_6s` | 2807 (FPV) | 1250 | C7.5x4.6x3 | 6S | 7.571e-06 | 1.169e-07 | 1671.96 | 0.9996 | ölçülmüş, R²=0.999 | uav-en_fpv-motor_0126_1333.html |
| `tmotor_fpv2810_900kv_9_5x5x3_6s` | 2810 (FPV) | 900 | C9.5x5x3 | 6S | 1.551e-05 | 2.688e-07 | 1212.24 | 0.9993 | ölçülmüş, R²=0.999 | uav-en_fpv-motor_0126_1334.html |
| `tmotor_fpv3110_1580kv_7_5x4_6x3_6s` | 3110 (FPV) | 1580 | C7.5x4.6x3 | 6S | 7.736e-06 | 1.197e-07 | 1934.17 | 0.9996 | ölçülmüş, R²=0.999 | uav-en_fpv-motor_0126_1337.html |

12 ikilinin 11'i tork ölçümlü. Ayrıştırıcı ham kopyalardan 91 kayıt (+4 ayrıştırma reddi) çıkarır; seçilmeyen ve kuralları geçen
blokların (ör. MN4110/4112/4116, MN5006, MN601-S, MN701-S 6S) kaydı gerektiğinde `SECILENLER`'e eklenip aynı yolla
yazılabilir.

Çapraz denetim: depodaki elle yazılmış `tmotor_mn4014_400kv_15x5_6s` ve `tmotor_air2216ii_920kv_t1045_4s` kayıtlarının
satırları ayrıştırıcı çıktısında aynen bulunur (test `test_elle_yazilmis_kayitlarla_tutarli`). Bu iki kayıt
değiştirilmedi.

## Reddedilenler

| blok | neden |
|---|---|
| MN2806 EVO + P12 / P13, MN4006 EVO + P15 / P16 | tabloda KV yok ("MN2806 EVO"), pervane adı adımsız ("P12", "P15"): KV ve adım uydurulmaz |
| `tmotor_mn4006_380kv_13x4_4_6s` | kf R²=0.941 < 0.98 (50%->55% gazda rpm 3719->4528 sıçrıyor, itki 544->656: tutarsız satır) |
| `tmotor_mn501s_240kv_22x6_6_6s` | kf R²=0.978 < 0.98 (%90->%100 itki 3454->4187 g, rpm yalnız 4173->4478) |
| `tmotor_mn501s_300kv_20x6_6s` | %60->%62 gazda rpm 3742->3736 azalıyor (tablo hatası) |
| `tmotor_mn701s_135kv_24x7_2_12s` | %58->%60 gazda rpm 3469->3456 azalıyor; ayrıca 12S |
| MN5008 KV170, MN501-S KV240 (14", 15"), MN601-S/MN605-S KV170, MN701-S KV135 26", FPV 4720 KV320, 5315, 5318 | 12S (44–48 V): `Hucre` şeması yalnız 3S/4S/6S |
| FPV 2814 KV900, 4214 KV380/KV400, 4720 KV380 | 8S (29.6 V): şemada yok |

Uyarılar (kayıt yazılmadı, kurallardan geçiyor): `tmotor_mn501s_360kv_18x6_1_6s` ve `tmotor_mn505s_380kv_18x6_1_6s`
tork uydurması R²=0.896 / 0.880 (katsayi yalnız kf R²'sini denetliyor); `tmotor_mn505s_380kv_17x5_8_6s` tork sütunu
τ·ω > V·I nedeniyle bırakıldı. Torklar 0.01 N·m çözünürlükte; düşük gazda bağıl hata büyük.

## Erişilemeyen / işlenmeyen sayfalar

- `store.tmotor.com/goods.php?id=…` (depodaki elle yazılmış F90 ve AIR2216II kayıtlarının adresleri): robots.txt
  `/goods.php*` yolunu yasaklıyor; indirilmedi. AIR2216II tablosu Air Gear 450II kombo sayfasından ayrıştırılabiliyor.
- F serisi FPV yarış motorları (F60, F90 …) ve tek başına AIR 2213/2216 ürün sayfaları store.tmotor.com kategori
  listelerinde yok; uav-en'de FPV yalnız `fpv-motor_0126` ve `fpv-motor_0806` altındaki motorlar var.
- `uav-en.tmotor.com/2026/fpv-motor_0806/1436–1439.html` (4320, 4218, 3215, 2207): HTML'de test tablosu yok
  (yalnız özellik tabloları), ham kopyası alınmadı.
- U serisi (U8, U10, U12 …), P serisi tarım motorları ve MN1010+ büyük motorlar: 12S üstü / 22" üstü, kapsam dışı
  bırakıldı (şema 6S'te sınırlı).
