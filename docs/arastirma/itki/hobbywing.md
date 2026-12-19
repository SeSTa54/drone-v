# Hobbywing itki tabloları (Aşama 1B, Problem 1)

Ayrıştırıcı: `dronev/itki_kaynak/hobbywing.py` (`ayristir(yol, kaynak_url)`), test:
`tests/test_itki_kaynak_hobbywing.py`. Ham kopyalar: `veri/ham/kaynak/hobbywing/*.txt` (10 dosya, 12 PDF).
Erişim 2026-12-12; ürün sayfaları ve PDF'ler `curl` ile tarayıcı User-Agent'ı kullanılarak indirildi (403 yok).
PDF'ler depoya girmez; `pdftotext -layout` (poppler 24.02) çıktısı değiştirilmeden saklanır.

## Kaynak yapısı

- Ürün sayfası `hobbywing.com/en/products/<ürün>` (XRotor FPV: `-xrotor2807`, `xrotor2812`, `-xrotor3110`,
  `xrotor3115`; multirotor: `m4006hp`, `m4006ul`). Sayfa HTML'i yalnız indirme bağlantılarını taşır
  ("2807 1300KV Technical Parameters", "M4006 HighProt Load Performance Parameters"); test verisi
  `hobbywing.com/en/uploads/file/<tarih>/<özet>.pdf` PDF'lerindedir. (M4006 sayfasında aynı tablo HTML olarak da var;
  tutarlılık için PDF kullanıldı.)
- **XRotor PDF'i** (1–2 sayfa): üstte `XRotor-2807 1300KV Specification` ve iki sütunlu özellik alanı (etiket satırı,
  değer bir alt satırda: `Motor Weight` -> `59g`, `Screw Diameter / Thread` -> `Φ19mm-4*M3`), altta `Load Performance`
  blokları. Her blok `Voltage (V) Propeller Throttle（%) Thrust(g) Current(A) Power(W) Speed(RPM) Efficiency(g/W)`
  başlığıyla başlar; gaz satırları `40%  596  5.3  128  10925  4.66`; voltaj (`24V`), pervane (`HQ7x3.5x3`) ve hücre
  (`(6S LIPO)`) bloğun ortasında ayrı satırlarda. Sol yandaki grafik ekseni sayıları (`900  3000`) aynı satırlara
  karışır. Tork sütunu yok.
- **M4006 yük PDF'i** (3 sayfa): her pervane için `330KV+MSC 16x5.4` başlıklı blok, 33%–100% gazda 22 satır, tork
  (`Torque(N·m)`) ve çıkış gücü sütunlu. Kütle ve vida deseni ayrı **özellik PDF'inde** (`Weight (with cable) 72 g`,
  `Motor Mounting Dimensions 4×M3@D25 mm`); iki PDF'in metni tek ham dosyada (`# kaynak:` yük PDF'i,
  `# kaynak-ek:` özellik PDF'i) art arda saklanır.

## Ayrıştırma yöntemi

1. `# ` ile başlayan başlık satırları atılır; model/KV `Model  M4006 HighProt-330KV` veya
   `XRotor-2807 1300KV Specification` satırından (bağlantı etiketinden değil, bkz. aşağıdaki 3110/3115 karışıklığı).
2. Başlık satırı (`Throttle` + `Thrust`) yeni blok açar; throttle'dan sonraki sütun sırası başlıktan okunur (Thrust,
   Current, Power, Speed/RPM, Efficiency, Torque, Output, Temperature), birim parantezden (`g`/`kg`/`N`, `N·m`/`kgf.cm`).
3. Gaz satırı: `NN%` belirtecinden sonraki boşlukla ayrılmış sayılar, sayı olmayan ilk belirteçte (`14s`, `71.2℃`)
   durulur; belirteçten önceki grafik ekseni sayıları okunmaz.
4. Voltaj (`24V`), hücre (`(6S LIPO)`) ve pervane adı (`HQ8x4.5x3`, `HQ9*4x3`, `MSC 16x5.4`) bloğun gaz satırı
   olmayan satırlarından alınır. Blok `The above data …` / `以上数据` notunda biter.
5. Kütle: `Weight` etiketinin aynı satırındaki veya bir alt satırdaki son `NNg`. Vida: `4×M3@D25` veya `Φ19mm-4*M3`.
   Pervane kütlesi PDF'lerde yok: `0.012·(D/10")^2.2·(kanat/2)` kg tahmini (`tahmini_alanlar`). ESC kütlesi
   `5 g + 0.8 g/A × I_max` tahmini. Tork satırlarında τ·ω > 1.02·V·I olursa tork bırakılır (M4006'da olmadı).

## Çıkarılan ikililer (`veri/ham/<id>.json` -> `veri/itki/<id>.json`)

`python -m dronev.cli katsayi veri/ham/<id>.json` ile üretildi. Vida aralığı ve motor kütlesi hepsinde PDF'ten
(ölçülmüş), tablo %100 gaz satırını içerir.

| id | motor | KV | pervane | hücre | kf (N·s²) | km (N·m·s²) | ω_max (rad/s) | kf R² | tork | ham dosya |
|---|---|---|---|---|---|---|---|---|---|---|
| `hobbywing_xrotor2807_1300kv_hq7x3_5x3_6s` | XRotor 2807 | 1300 | HQ7x3.5x3 | 6S | 4.934e-06 | 5.585e-08 | 2338.29 | 0.9960 | yok (K16 oranı) | xrotor2807_1300kv.txt |
| `hobbywing_xrotor2807_1700kv_hq7x4x3_4s` | XRotor 2807 | 1700 | HQ7x4x3 | 4S | 5.581e-06 | 6.317e-08 | 1937.63 | 0.9928 | yok (K16 oranı) | xrotor2807_1700kv.txt |
| `hobbywing_xrotor2812_900kv_hq9x5x3_6s` | XRotor 2812 | 900 | HQ9x5x3 | 6S | 1.495e-05 | 2.176e-07 | 1458.75 | 0.9923 | yok (K16 oranı) | xrotor2812_900kv.txt |
| `hobbywing_xrotor2812_1100kv_hq8x4_5x3_6s` | XRotor 2812 | 1100 | HQ8x4.5x3R | 6S | 1.096e-05 | 1.418e-07 | 1799.71 | 0.9964 | yok (K16 oranı) | xrotor2812_1100kv.txt |
| `hobbywing_xrotor3110_1150kv_hq8x4x3_6s` | XRotor 3110 | 1150 | HQ8x4x3 | 6S | 7.627e-06 | 9.866e-08 | 2102.14 | 0.9948 | yok (K16 oranı) | xrotor3110_1150kv.txt |
| `hobbywing_xrotor3115_900kv_hq10x5x3_6s` | XRotor 3115 | 900 | HQ10x5x3 | 6S | 2.234e-05 | 3.613e-07 | 1483.98 | 0.9930 | yok (K16 oranı) | xrotor3115_900kv.txt |
| `hobbywing_xrotor3115_1050kv_hq8x4_5x3_6s` | XRotor 3115 | 1050 | HQ8x4.5x3 | 6S | 1.079e-05 | 1.396e-07 | 1961.3 | 0.9950 | yok (K16 oranı) | xrotor3115_1050kv.txt |
| `hobbywing_m4006highprot_330kv_msc16x5_4_6s` | M4006 HighProt | 330 | MSC 16x5.4 | 6S | 6.258e-05 | 1.223e-06 | 577.63 | 0.9991 | ölçülmüş, R²=0.999 | m4006highprot.txt |
| `hobbywing_m4006highprot_330kv_msc17x5_8_6s` | M4006 HighProt | 330 | MSC 17x5.8 | 6S | 7.6e-05 | 1.558e-06 | 542.13 | 0.9993 | ölçülmüş, R²=0.999 | m4006highprot.txt |
| `hobbywing_m4006light_350kv_msc16x5_4_6s` | M4006 Light | 350 | MSC 16x5.4 | 6S | 6.224e-05 | 1.215e-06 | 588.32 | 0.9987 | ölçülmüş, R²=0.999 | m4006light.txt |

Ayrıştırıcı ham kopyalardan 20 kayıt çıkarır; seçilmeyen ve kuralları geçenler: XRotor 2807 1300KV + HQ7x4x3,
2807 1700KV + HQ7x3.5x3, 2812 900KV + HQ8x4.5x3, 3110 1150KV + HQ9x4x3, 3115 900KV + HQ9x4x3 / HQ9x5x3 /
HQ10x4.5x3 (R² 0.984–0.987) ve 3115 1050KV + HQ9x4x3 (R² 0.983). Seçimde R² ≥ 0.99 olanlar tercih edildi.

Not: XRotor FPV tablolarında itki/ω² gazla belirgin artıyor (3115 900KV HQ9x4x3: %40'ta 1.03e-5, %100'de 1.20e-5
g/rpm²); bu yüzden kf R²'leri T-Motor tablolarından düşük (0.983–0.996). Hover yakınında kf tahmini ±%5–10 sapabilir.

## Reddedilenler

| blok | neden |
|---|---|
| XRotor 2807 1500KV + HQ7x3.5x3 / HQ7x4x3 | 20 V (5S LiPo): `Hucre` şeması yalnız 3S/4S/6S |

## Erişilemeyen / işlenmeyen kaynaklar

- XRotor 2207.5SL 1780KV/1980KV "Technical Parameters" bağlantıları (`uploads/file/20250820/952e0cf6….pdf`,
  `…/feb50ba5….pdf`): PDF yerine JavaScript/HTML dosyası dönüyor (ikisi aynı içerik); veri alınamadı.
- XRotor 3110 900KV: ürün sayfasındaki "3110 900KV Technical Parameters" bağlantısı (`20251117/fa670e49….pdf`)
  XRotor-3115 900KV PDF'iyle bayt bayt aynı (md5 0637e051…); 3110 900KV verisi sitede yok. 3115 900KV ham kopyası
  3115 sayfasındaki bağlantıdan (`20251117/d033a5d8….pdf`) alındı.
- RTF serisi (2807/2810/2812/2814, 3110, 4214, 4215, 4218, 4315, 4320, 4720, 5315, 5320) ve XRotor 3110/3115/3120 Pro
  sayfalarındaki PDF'ler bu turda işlenmedi (aynı PDF düzeni; 4214 üstü motorlar çoğunlukla 8S–12S, şema dışı).
- Multirotor 52/62/81/138 serisi (X6/X8/X9 tarım güç sistemleri): 12S–14S ve 22" üstü, kapsam dışı.
