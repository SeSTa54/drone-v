# UIUC Propeller Database: statik C_T/C_P ve km oranı doğrulaması

Ayrıştırıcı: `dronev/itki_kaynak/uiuc.py` · Ham kaynak: `veri/ham/kaynak/uiuc/` (18 dosya) · Test:
`tests/test_itki_kaynak_uiuc.py` · Erişim: 2026-12-12 (curl; site 200).

Kaynak: J.B. Brandt, R.W. Deters, G.K. Ananda, O.D. Dantsker, M.S. Selig, *UIUC Propeller Database*, Vols 1–4,
University of Illinois at Urbana-Champaign, https://m-selig.ae.illinois.edu/props/propDB.html (sitenin önerdiği atıf).
Akademik ölçüm verisi; dosyalar değiştirilmeden, başa kaynak satırı eklenerek saklandı.

## Kaynak yapısı
- Ana sayfa dört cilde bağlanır (`volume-1..4/propDB-volume-N.html`); her pervane için "Static" bağlantısı düz metin
  `volume-N/data/<marka>_<D>x<P>_static_<kod>.txt` dosyasıdır: başlık `RPM CT CP`, ardından satırlar.
- Tanımlar: C_T = T/(ρ n² D⁴), C_P = P/(ρ n³ D⁵), n dev/s. Volume 1'deki bazı statik eğriler grafikten
  sayısallaştırılmıştır (ana sayfa notu). Tüm veritabanı ayrıca zip olarak indirilebiliyor (`download/UIUC-propDB.zip`,
  91 MB; yalnız dosya listesini çıkarmak için kullanıldı, depoya girmedi).
- **Motor verisi yok:** ItkiCifti kaydı üretilmez (motor kütlesi, hücre, ω_max uydurmak gerekirdi).

## Yöntem
kf = C_T ρ D⁴/(4π²), km = C_P ρ D⁵/(8π³) (ω = 2πn). Ayrıştırıcı satırları ρ = 1.2041 kg/m³ (`sabitler.HAVA_YOGUNLUGU`)
ile itki (g) ve torka (N·m) çevirip katsayi.py ile aynı orijinden-geçen en küçük kareleri uygular; `cp_ct` =
(km/kf)·2π/D, yani katsayi.py'nin tork ölçümsüz kayıtlarda kullandığı K16 oranıyla aynı büyüklük (ρ'dan bağımsız).
Dosya adlarında nokta bazen yazılmaz (`13x65` = 13x6.5, `125x6` = 12.5x6): çap > 30" ise /10, adım > 2.5·çap ise /10.

Seçim: çok rotorlu sınıfına uygun 5"–21" pervaneler: APC E (ince elektrik) 9–21", APC SF ve GWS SF (yavaş uçuş,
çok rotorluda yaygın) 9–11", GWS DD 5x3 ve MI 5x3.5.

## Sonuçlar (UIUC ölçüm + APC hesap)
APC satırları `apc.md`'de açıklanıyor; karşılaştırma için burada birlikte.

| kaynak | pervane | D (") | P (") | rpm aralığı | kf | km | R² kf | R² km | C_P/C_T (uydurma) | C_P/C_T (medyan) |
|---|---|---|---|---|---|---|---|---|---|---|
| uiuc | apce_10x5 | 10 | 5 | 2508–6708 | 1.239e-05 | 1.917e-07 | 0.999 | 0.999 | 0.383 | 0.384 |
| uiuc | apce_10x7 | 10 | 7 | 1975–6542 | 1.402e-05 | 2.659e-07 | 0.996 | 0.998 | 0.469 | 0.509 |
| uiuc | apce_11x5.5 | 11 | 5.5 | 1868–6473 | 1.644e-05 | 2.629e-07 | 0.999 | 0.999 | 0.360 | 0.362 |
| uiuc | apce_12x6 | 12 | 6 | 1047–7547 | 2.729e-05 | 4.221e-07 | 0.999 | 0.999 | 0.319 | 0.319 |
| uiuc | apce_13x6.5 | 13 | 6.5 | 1053–7467 | 3.663e-05 | 6.103e-07 | 0.999 | 0.999 | 0.317 | 0.317 |
| uiuc | apce_14x7 | 14 | 7 | 980–7480 | 4.776e-05 | 8.365e-07 | 0.999 | 0.998 | 0.309 | 0.309 |
| uiuc | apce_16x8 | 16 | 8 | 980–6953 | 8.219e-05 | 1.596e-06 | 0.998 | 0.997 | 0.300 | 0.300 |
| uiuc | apce_18x8 | 18 | 8 | 973–5947 | 1.236e-04 | 2.588e-06 | 0.999 | 0.999 | 0.288 | 0.290 |
| uiuc | apce_20x10 | 20 | 10 | 1060–4473 | 2.081e-04 | 5.217e-06 | 0.999 | 0.999 | 0.310 | 0.311 |
| uiuc | apce_21x13 | 21 | 13 | 1053–3940 | 2.723e-04 | 7.595e-06 | 1.000 | 1.000 | 0.329 | 0.334 |
| uiuc | apce_9x4.5 | 9 | 4.5 | 2499–6922 | 8.276e-06 | 1.175e-07 | 0.999 | 1.000 | 0.390 | 0.395 |
| uiuc | apcsf_10x4.7 | 10 | 4.7 | 2377–6528 | 1.589e-05 | 2.608e-07 | 0.993 | 0.992 | 0.406 | 0.405 |
| uiuc | apcsf_11x4.7 | 11 | 4.7 | 1666–6021 | 2.243e-05 | 3.867e-07 | 0.993 | 0.991 | 0.388 | 0.386 |
| uiuc | apcsf_9x4.7 | 9 | 4.7 | 2763–6768 | 9.894e-06 | 1.463e-07 | 1.000 | 1.000 | 0.407 | 0.410 |
| uiuc | gwsdd_5x3 | 5 | 3 | 1547–9477 | 8.876e-07 | 7.377e-09 | 1.000 | 0.999 | 0.411 | 0.425 |
| uiuc | gwssf_10x4.7 | 10 | 4.7 | 2209–6298 | 1.715e-05 | 2.911e-07 | 0.998 | 0.999 | 0.420 | 0.420 |
| uiuc | gwssf_11x4.7 | 11 | 4.7 | 2014–6192 | 2.266e-05 | 4.009e-07 | 0.997 | 0.998 | 0.398 | 0.399 |
| uiuc | mi_5x3.5 | 5 | 3.5 | 1507–7850 | 8.397e-07 | 6.962e-09 | 0.991 | 0.984 | 0.410 | 0.408 |
| apc | 10x4.5mr | 10 | 4.5 | 1000–15000 | 1.426e-05 | 2.033e-07 | 1.000 | 1.000 | 0.352 | 0.360 |
| apc | 10x5.5mr | 10 | 5.5 | 1000–15000 | 1.623e-05 | 2.513e-07 | 1.000 | 1.000 | 0.383 | 0.389 |
| apc | 10x5e | 10 | 5 | 1000–15000 | 1.343e-05 | 1.896e-07 | 1.000 | 1.000 | 0.349 | 0.359 |
| apc | 11x4.5mr | 11 | 4.5 | 1000–13000 | 1.883e-05 | 2.796e-07 | 1.000 | 1.000 | 0.334 | 0.342 |
| apc | 12x4.5mr | 12 | 4.5 | 1000–12000 | 2.487e-05 | 3.875e-07 | 1.000 | 1.000 | 0.321 | 0.329 |
| apc | 12x6e | 12 | 6 | 1000–12000 | 2.543e-05 | 4.129e-07 | 1.000 | 1.000 | 0.335 | 0.344 |
| apc | 13x5.5mr | 13 | 5.5 | 1000–11000 | 3.518e-05 | 6.040e-07 | 1.000 | 1.000 | 0.327 | 0.334 |
| apc | 14x5.5mr | 14 | 5.5 | 1000–10000 | 4.535e-05 | 8.133e-07 | 1.000 | 1.000 | 0.317 | 0.324 |
| apc | 14x7e | 14 | 7 | 1000–10000 | 4.370e-05 | 7.981e-07 | 1.000 | 1.000 | 0.323 | 0.331 |
| apc | 15x5.5mr | 15 | 5.5 | 1000–10000 | 5.798e-05 | 1.085e-06 | 1.000 | 1.000 | 0.309 | 0.315 |
| apc | 15x6e | 15 | 6 | 1000–10000 | 4.942e-05 | 8.804e-07 | 1.000 | 1.000 | 0.294 | 0.303 |
| apc | 16x5.5mr | 16 | 5.5 | 1000–9000 | 6.983e-05 | 1.351e-06 | 1.000 | 1.000 | 0.299 | 0.306 |
| apc | 16x6e | 16 | 6 | 1000–9000 | 6.049e-05 | 1.120e-06 | 1.000 | 1.000 | 0.286 | 0.296 |
| apc | 18x5.5mr | 18 | 5.5 | 1000–8000 | 1.016e-04 | 2.109e-06 | 1.000 | 1.000 | 0.285 | 0.293 |
| apc | 18x8e | 18 | 8 | 1000–8000 | 1.090e-04 | 2.387e-06 | 1.000 | 1.000 | 0.301 | 0.308 |
| apc | 20x8e | 20 | 8 | 1000–7000 | 1.520e-04 | 3.532e-06 | 1.000 | 1.000 | 0.287 | 0.295 |
| apc | 22x10e | 22 | 10 | 1000–6000 | 2.414e-04 | 6.428e-06 | 1.000 | 1.000 | 0.299 | 0.306 |
| apc | 5x4.5e | 5 | 4.5 | 1000–30000 | 1.580e-06 | 1.799e-08 | 1.000 | 1.000 | 0.563 | 0.571 |
| apc | 8x4.5mr | 8 | 4.5 | 1000–19000 | 6.718e-06 | 8.505e-08 | 1.000 | 1.000 | 0.391 | 0.399 |
| apc | 9.5x5mr | 9.5 | 5 | 1000–16000 | 1.312e-05 | 1.876e-07 | 1.000 | 1.000 | 0.372 | 0.378 |

Ölçülmüş tork (SunnySky X8020S/X8030S, EOLO 30"): 0.29–0.32 (`sunnysky.md`).

## K16 varsayılanı (VARSAYILAN_CP_CT = 0.40) için değerlendirme
- **9–11", P/D ≈ 0.45–0.5:** UIUC 0.36–0.42, APC 0.33–0.39 → 0.40 makul (üst sınırda).
- **12–16":** UIUC 0.30–0.32, APC 0.29–0.34 → 0.40 km'yi **%25–35 fazla** verir.
- **18–22":** UIUC 0.29–0.33, APC 0.29–0.30, SunnySky ölçümü (30") 0.29–0.32 → 0.40 **%30–40 fazla**.
- **5":** düşük adımda (5x3, 5x3.5) 0.41; yüksek adımda (APC 5x4.5E, P/D 0.9) 0.56 → 0.40 FPV 3 kanatlılarda km'yi
  az verebilir (3 kanatlı statik veri bu kaynaklarda yok).
- Yüksek adım oranı oranı büyütür (UIUC 10x7: 0.47 ve 10x5: 0.38).

Etkisi: km yalnız yaw torku ve motor yaw kontrol otoritesini belirler; kf ve ω_max'ı etkilemez. Öneri katsayi.py
için rapora yazıldı (çapa göre varsayılan ya da ham kayıtta kaynaklı `cp_ct`).

## Erişilemeyen
Yok. Volume 3 (Aeronaut CAM katlanır) ve volume 2'nin araştırma pervaneleri (DA4002/4052, NR640) çok rotorlu
pervanesi olmadığı için alınmadı.
