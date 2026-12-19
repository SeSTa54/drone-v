# APC Propellers performans dosyaları (PER3_*.dat)

Ayrıştırıcı: `dronev/itki_kaynak/apc.py` · Ham kaynak: `veri/ham/kaynak/apc/` (20 dosya) · Test:
`tests/test_itki_kaynak_uiuc.py` · Erişim: 2026-12-12 (curl; site 200).

## Kaynak yapısı
- https://www.apcprop.com/technical-information/performance-data/ sayfası 454 `PER3_<ad>.dat` dosyasına bağlanır
  (`/files/PER3_10x45MR.dat`). Düz metin; başlıkta pervane adı (`10x4.5MR`), tanımlar (Ct, Cp UIUC ile aynı),
  sonra her devir için `PROP RPM = N` bloğu ve hız taraması: V (mph), J, Pe, Ct, Cp, PWR (Hp), Torque (In-Lbf),
  Thrust (Lbf), PWR (W), Torque (N-m), Thrust (N), THR/PWR (g/W), Mach, Reyn, FOM.
- **Değerler ölçüm değildir:** APC'nin kendi pala-eleman/girdap hesabı ("AIRFOIL AERO DATA GENERATED USING: POLAR
  DIAGRAMS", simülasyon tarihi 2022). Motor verisi yok, ItkiCifti üretilmez.

## Yöntem
- Ham dosya: başlık satırları + `PROP RPM` satırları + V = 0 (statik) satırları, satırlar değiştirilmeden
  (sondaki boşluklar silindi; dosya başında kaynak URL'si ve süzme notu). Tam dosya 80–260 KB, süzülmüş 3–6 KB.
- Statik satırlardan itki Thrust (N) → g, tork Torque (In-Lbf) × 0.1129848 → N·m (In-Lbf sütunu N-m sütunundan
  daha çok anlamlı basamak taşıyor). Uç Mach > 0.6 satırları uydurmaya girmez (çok rotorlu kullanım dışı,
  sıkıştırılabilirlik). Uydurma `uiuc.katsayilar` ile aynı.
- Seçim: tüm MR (multirotor) serisi 8"–18" ve 5"–22" E serisi örnekleri (20 pervane).

## Sonuçlar
| pervane | D (") | P (") | rpm aralığı | kf | km | R² kf | R² km | C_P/C_T (uydurma) | C_P/C_T (medyan) |
|---|---|---|---|---|---|---|---|---|---|
| 10x4.5mr | 10 | 4.5 | 1000–15000 | 1.426e-05 | 2.033e-07 | 1.000 | 1.000 | 0.352 | 0.360 |
| 10x5.5mr | 10 | 5.5 | 1000–15000 | 1.623e-05 | 2.513e-07 | 1.000 | 1.000 | 0.383 | 0.389 |
| 10x5e | 10 | 5 | 1000–15000 | 1.343e-05 | 1.896e-07 | 1.000 | 1.000 | 0.349 | 0.359 |
| 11x4.5mr | 11 | 4.5 | 1000–13000 | 1.883e-05 | 2.796e-07 | 1.000 | 1.000 | 0.334 | 0.342 |
| 12x4.5mr | 12 | 4.5 | 1000–12000 | 2.487e-05 | 3.875e-07 | 1.000 | 1.000 | 0.321 | 0.329 |
| 12x6e | 12 | 6 | 1000–12000 | 2.543e-05 | 4.129e-07 | 1.000 | 1.000 | 0.335 | 0.344 |
| 13x5.5mr | 13 | 5.5 | 1000–11000 | 3.518e-05 | 6.040e-07 | 1.000 | 1.000 | 0.327 | 0.334 |
| 14x5.5mr | 14 | 5.5 | 1000–10000 | 4.535e-05 | 8.133e-07 | 1.000 | 1.000 | 0.317 | 0.324 |
| 14x7e | 14 | 7 | 1000–10000 | 4.370e-05 | 7.981e-07 | 1.000 | 1.000 | 0.323 | 0.331 |
| 15x5.5mr | 15 | 5.5 | 1000–10000 | 5.798e-05 | 1.085e-06 | 1.000 | 1.000 | 0.309 | 0.315 |
| 15x6e | 15 | 6 | 1000–10000 | 4.942e-05 | 8.804e-07 | 1.000 | 1.000 | 0.294 | 0.303 |
| 16x5.5mr | 16 | 5.5 | 1000–9000 | 6.983e-05 | 1.351e-06 | 1.000 | 1.000 | 0.299 | 0.306 |
| 16x6e | 16 | 6 | 1000–9000 | 6.049e-05 | 1.120e-06 | 1.000 | 1.000 | 0.286 | 0.296 |
| 18x5.5mr | 18 | 5.5 | 1000–8000 | 1.016e-04 | 2.109e-06 | 1.000 | 1.000 | 0.285 | 0.293 |
| 18x8e | 18 | 8 | 1000–8000 | 1.090e-04 | 2.387e-06 | 1.000 | 1.000 | 0.301 | 0.308 |
| 20x8e | 20 | 8 | 1000–7000 | 1.520e-04 | 3.532e-06 | 1.000 | 1.000 | 0.287 | 0.295 |
| 22x10e | 22 | 10 | 1000–6000 | 2.414e-04 | 6.428e-06 | 1.000 | 1.000 | 0.299 | 0.306 |
| 5x4.5e | 5 | 4.5 | 1000–30000 | 1.580e-06 | 1.799e-08 | 1.000 | 1.000 | 0.563 | 0.571 |
| 8x4.5mr | 8 | 4.5 | 1000–19000 | 6.718e-06 | 8.505e-08 | 1.000 | 1.000 | 0.391 | 0.399 |
| 9.5x5mr | 9.5 | 5 | 1000–16000 | 1.312e-05 | 1.876e-07 | 1.000 | 1.000 | 0.372 | 0.378 |

APC hesapları UIUC ölçümleriyle aynı mertebede ama genelde biraz düşük C_P/C_T veriyor (10x5E: APC 0.349, UIUC
0.383; 14x7E: 0.323 / 0.309; 18x8E: 0.301 / 0.288). Değerlendirme ve K16 önerisi `uiuc.md`'de.

## Erişilemeyen
Yok (`/technical-information/performance-data/` 307 yönlendirmesiyle 200 döndü). APC'nin ölçülmüş statik
itki verisi bu turda aranmadı; buradaki değerler yalnız hesaptır.
