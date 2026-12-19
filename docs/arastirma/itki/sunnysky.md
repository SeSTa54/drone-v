# SunnySky (rcsunnysky.com) itki tabloları

Ayrıştırıcı: `dronev/itki_kaynak/sunnysky.py` · Ham kaynak: `veri/ham/kaynak/sunnysky/` · Test:
`tests/test_itki_kaynak_sunnysky.py` · Erişim: 2026-12-12 (curl, tarayıcı User-Agent'ı; site 200 döndü, WebFetch
gerekmedi).

## Kaynak sayfa yapısı
- Seri listeleri: `/v-multi-rotorefficiencytype/`, `/xs-multi-rotorpowered/`, `/r-fpvracingmachineseries/`,
  `/M-industrialdroneseries/` (Çince ana site; ürün sayfası `/<seri>/<no>.html`).
- Ürün sayfası **HTML tablosu** içerir (Word'den yapıştırılmış biçim). Sıra:
  1. KV karşılaştırma tablosu: satır başlığı + KV başına sütun (`V2806/ KV400`); kablolu motor kütlesi
     `电机重量（含线）` satırında.
  2. Her KV için özellik tablosu (`电机KV`, `定子外径`, ...) ve hemen ardından o KV'nin test tablosu.
- Test tablosu sütunları sayfadan sayfaya değişir; başlıktan eşlenir: pervane `螺旋桨`, voltaj `电压`, akım `电流`,
  itki `拉力` (g/gf), devir `RPM`/`转速`, bazen tork `转矩 (N.m)`, gaz `油门点`, tam gaz yük sıcaklığı
  `全油门负载温度`. Pervane ve voltaj hücreleri `rowspan` ile bloğu kapsar.
- Çoğu tablo **gaz yüzdesi değil sabit itki noktaları** verir (200, 300, ... g); son satır tam gaz değeridir.
- Tork sütunu yalnız X6215S (KV220 + C18x6.5), X8020S ve X8030S sayfalarında var.
- Yalnız **görsel** (jpg/png) tablolu sayfalar ayrıştırılmadı (OCR yok): V3508 `2163`, X3108 `2158`,
  X4108 `2160`, 0705 `2171`. Tablosu olan ama test tablosu RPM sütunsuz olan mikro motorlar (0703, R1104, R1106:
  `2170`, `2172`, `2173`) 1–3" pervaneli, kapsam dışı.

## Ayrıştırma yöntemi
1. Ham dosya: sayfadaki `<table>` blokları sırasıyla; biçim öznitelikleri ve hücre içi `<p>/<span>` atıldı, hücre
   metni ve `rowspan/colspan` aynen (`sunnysky.ham_dosya_metni(sayfa_html, url)`; yöntem dosyanın ilk satırında da
   yazılı). İlk satır kaynak URL'si. 34 sayfa, 624 KB.
2. `rowspan/colspan` açılarak ızgara kurulur; her hücrenin köken numarası tutulur.
3. Blok = ardışık satırlarda aynı pervane hücresi ve aynı (rowspan'li) voltaj hücresi. Voltaj her satırda ölçülmüşse
   (X8020S/X8030S) blok, boş satır ya da itkinin düşmesiyle ayrılır.
4. Birim dönüşümleri ayrıştırıcıda: itki g/gf/kg/kgf/N/lbf/ozf → g; tork N·m/kgf·cm/g·cm/ozf·in → N·m.
5. Hücre sayısı: 3.0n ≤ V ≤ 4.35n (K16) olan standart n'lerden V/3.95'e en yakını (22.2 V ve 25 V → 6S,
   14.8/16/16.8 V → 4S, 44.4/48 V → 12S). Nominal olmayan voltaj (25 V, 16.8 V) kimliğe `_25v0` eki olarak girer.
6. **Tam gaz satırı:** yük sıcaklığı hücresi dolu, gaz 100, ya da önceki itkiler ortak adımın (EBOB ≥ 50 g) katıyken
   son değer değil (ör. 200…700, **834**). Hiçbiri yoksa `omega_max_rad_s` `tahmini_alanlar`'a girer.
7. **Tork tutarlılık kapısı:** bir satırda τ·ω > 1.02·V·I ise (mekanik güç elektrik gücünü aşıyor) tork sütunu
   o blok için kullanılmaz, `kaynak`'a not düşülür. X6215S KV220 + C18x6.5 tablosu bu yüzden tork kullanmaz
   (%100 gazda τ·ω = 3776 W, V·I = 2028 W; tablonun kendi "输出功率" sütunu da girişten büyük).
8. Kaynakta olmayan alanlar `tahmini_alanlar`'da: pervane kütlesi 0.012·(D/10")^2.2·(kanat/2) kg, motor vida
   aralığı stator çapından (≤23 mm → 16, ≤30 → 19, ≤45 → 25, ≤55 → 30, ≤70 → 35 mm), ESC kütlesi
   5 g + 0.8 g/A × en yüksek akım (katsayi.py ESC'yi her zaman tahmini sayar).
9. Seçim (`SECILENLER`): şemanın kabul ettiği hücreler (3S/4S/6S), nominal voltaj bloğu, 5"–22", farklı motor
   sınıfları. Tüm bloklar ayrıştırılır; seçilenler `veri/ham/<id>.json`'a yazılıp `python -m dronev.cli katsayi`
   ile `veri/itki/<id>.json` üretildi. Test, iki dosyanın da ayrıştırıcı çıktısıyla aynı olduğunu denetler.

## Çıkarılan ikililer (12)
Hiçbirinde tork ölçümü yok; km, K16 oranıyla (C_P/C_T = 0.40) hesaplandı ve `tahmini` işaretli. Hepsinde son satır
tam gaz kabul edildi (adım dışı itki kuralı).

| id | motor | KV | pervane | hücre | kf (N/(rad/s)²) | km (N·m/(rad/s)²) | ω_max (rad/s) | R² | tork ölçümlü | motor kg |
|---|---|---|---|---|---|---|---|---|---|---|
| `sunnysky_r2207_2580kv_gf5040x3_4s` | R2207 | 2580 | GF5040*3 | 4S | 1.111e-06 | 8.981e-09 | 3329.67 | 0.999 | hayır (K16 oranı 0.40) | 0.0375 |
| `sunnysky_er2207_1800kv_gf5045x3_6s` | E-R2207 | 1800 | GF5045*3 | 6S | 1.564e-06 | 1.264e-08 | 3249.77 | 1.000 | hayır (K16 oranı 0.40) | 0.0368 |
| `sunnysky_v2806_400kv_cn12x5_6s` | V2806 | 400 | EOLO CN12*5 | 6S | 2.293e-05 | 4.45e-07 | 633.55 | 0.998 | hayır (K16 oranı 0.40) | 0.047 |
| `sunnysky_x3510s_700kv_13x5_4s` | X3510S | 700 | EOLO13*5 | 4S | 3.183e-05 | 6.692e-07 | 732.1 | 0.999 | hayır (K16 oranı 0.40) | 0.132 |
| `sunnysky_v4006_380kv_cn15x5_5_4s` | V4006 | 380 | EOLO CN15*5.5 | 4S | 5.08e-05 | 1.232e-06 | 438.78 | 0.997 | hayır (K16 oranı 0.40) | 0.066 |
| `sunnysky_v3508_380kv_cn15x5_5_6s` | V3508 | 380 | EOLO CN15*5.5 | 6S | 5.265e-05 | 1.277e-06 | 572.08 | 0.995 | hayır (K16 oranı 0.40) | 0.097 |
| `sunnysky_x4110s_400kv_cn15x5_5_6s` | X4110S | 400 | EOLO CN15*5.5 | 6S | 5.085e-05 | 1.233e-06 | 739.01 | 0.997 | hayır (K16 oranı 0.40) | 0.149 |
| `sunnysky_v4014_400kv_cn15x5_5_6s` | V4014 | 400 | EOLO CN15*5.5 | 6S | 5.333e-05 | 1.293e-06 | 709.27 | 0.996 | hayır (K16 oranı 0.40) | 0.166 |
| `sunnysky_x4112s_400kv_cn16x6_6s` | X4112S | 400 | EOLO CN16*6 | 6S | 8.009e-05 | 2.072e-06 | 703.19 | 0.999 | hayır (K16 oranı 0.40) | 0.169 |
| `sunnysky_v5208_340kv_c18x6_5_6s` | V5208 | 340 | EOLO C18*6.5 | 6S | 9.742e-05 | 2.836e-06 | 573.76 | 0.999 | hayır (K16 oranı 0.40) | 0.175 |
| `sunnysky_x6215s_350kv_c20x6_2_6s` | X6215S | 350 | EOLO C20*6.2 | 6S | 0.0001365 | 4.414e-06 | 637.43 | 0.999 | hayır (K16 oranı 0.40) | 0.35 |
| `sunnysky_x5212s_340kv_cn22x6_5_6s` | X5212S | 340 | EOLO CN22*6.5 | 6S | 0.0002257 | 8.028e-06 | 567.37 | 0.998 | hayır (K16 oranı 0.40) | 0.234 |

Karşılaştırma: T-Motor MN4014 400KV + 15x5 6S (depoda) kf = 5.24e-5; SunnySky V4014 400KV + CN15x5.5 6S kf = 5.33e-5.

## Reddedilenler
Ayrıştırılan 458 bloktan 168'i `katsayi.uydur`'dan geçmedi (uydurma yok, tablo düzeltilmedi):

- **rpm gaz artarken azalıyor (10):** tabloda hatalı satır. Örnekler: `sunnysky_v2806_400kv_cn12x5_6s_25v0`
  (3920, 3546, 4050 …: ilk satır), `sunnysky_v5210_300kv_cn22x6_5_6s` (22" nominal blok; bu yüzden 22" için
  X5212S seçildi), `sunnysky_v3506_650kv_cn15x5_5_4s`, `sunnysky_r2205_2300kv_gf5045x3_4s_16v8`,
  `sunnysky_r2204_2300kv_gf5040x3_4s_16v8`, `sunnysky_x8020s_120kv_c30x10_12s`, V8110/X5212S 12S blokları.
- **R² < 0.98 (3):** `sunnysky_v3508_580kv_cn12x5_4s_16v0` (0.958), `sunnysky_v4006_320kv_cn13x5_6s` (0.969),
  `sunnysky_x8016s_90kv_cn32x11_12s_48v0` (0.968).
- **Şema dışı hücre (132):** 5S (X4110S 580KV), 8S (X6215S 275KV) ve 12S (V8110, V8117, X5212S 230KV, X6212S 180KV,
  X6215S 170/195/220KV, X8012S, X8016S, X8020S, X8030S, X8318S). `Hucre` yalnız 3S/4S/6S; tablolar temiz
  (çoğu R² > 0.99), şema genişlerse doğrudan kullanılabilir.
- **Pervane > 30" (23):** 32–36" (X8016S/X8020S/X8030S/X8318S); ayrıca 12S.
- M serisi `2185` ve `2187` sayfaları aynı tabloyu içeriyor (4006 380KV), tek kayıt sayıldı.

## Ölçülmüş torkla C_P/C_T doğrulaması (yalnız 12S, kayıt yazılmadı)
X8020S/X8030S tork tabloları fiziksel tutarlı (verim %74–88). `katsayi.uydur` ile (hücre kapısı yalnız hesap için
atlanarak) km tork tablosundan, oran = (km/kf)·2π/D:

| blok | pervane | kf | km | R² kf | km yöntemi | C_P/C_T |
|---|---|---|---|---|---|---|
| sunnysky_x8020s_120kv_cn30x9_5_12s_44v4 | 30x9.5 | 0.0007488 | 2.738e-05 | 0.9999 | tork tablosu, R²=0.999 | 0.302 |
| sunnysky_x8020s_120kv_cn30x9_5_12s_47v6 | 30x9.5 | 0.0007477 | 2.774e-05 | 0.9999 | tork tablosu, R²=0.999 | 0.306 |
| sunnysky_x8020s_120kv_c30x10_12s_47v5 | 30x10 | 0.0008415 | 3.167e-05 | 0.9992 | tork tablosu, R²=0.999 | 0.310 |
| sunnysky_x8030s_100kv_cn30x9_5_12s_44v7 | 30x9.5 | 0.0007557 | 2.781e-05 | 0.9993 | tork tablosu, R²=0.999 | 0.303 |
| sunnysky_x8030s_100kv_cn30x9_5_12s_47v7 | 30x9.5 | 0.000752 | 2.74e-05 | 0.9996 | tork tablosu, R²=1.000 | 0.300 |
| sunnysky_x8030s_100kv_c30x10_12s_44v6 | 30x10 | 0.0008256 | 3.175e-05 | 0.9992 | tork tablosu, R²=0.999 | 0.317 |
| sunnysky_x8030s_100kv_c30x10_12s_47v9 | 30x10 | 0.0008304 | 3.167e-05 | 0.9996 | tork tablosu, R²=0.998 | 0.314 |
| sunnysky_x8030s_120kv_cn30x9_5_12s_44v9 | 30x9.5 | 0.0007579 | 2.665e-05 | 0.9990 | tork tablosu, R²=0.998 | 0.290 |
| sunnysky_x8030s_120kv_cn30x9_5_12s_47v4 | 30x9.5 | 0.0007585 | 2.672e-05 | 0.9994 | tork tablosu, R²=0.999 | 0.290 |
| sunnysky_x8030s_120kv_c30x10_12s | 30x10 | 0.0008235 | 3.104e-05 | 0.9983 | tork tablosu, R²=0.998 | 0.311 |
| sunnysky_x8030s_120kv_c30x10_12s_47v6 | 30x10 | 0.0008387 | 3.12e-05 | 0.9988 | tork tablosu, R²=0.997 | 0.307 |

30" EOLO pervanelerde ölçülmüş C_P/C_T = 0.29–0.32; UIUC/APC'nin 16–22" değerleriyle (0.29–0.31) aynı, K16
varsayılanı 0.40'ın altında (bkz. `uiuc.md`).

## Erişilemeyen / ayrıştırılamayan
- Görsel tablolu sayfalar (yukarıda); İngilizce alt alan `en.rcsunnysky.com` denenmedi (Çince sayfa yeterli).
- Motor taban vida aralığı ve pervane kütlesi sayfada metin olarak yok (çizim görselinde) → tahmini.
- `matplotlib` kurulu olmadığından `ciktilar/katsayi/*.png` uydurma grafikleri üretilmedi.
