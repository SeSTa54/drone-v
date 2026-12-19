# Strict modu neden geçmiyor: veri eksikleri, kaynaklar ve öneriler (K81 önerisi)

Tarih: 2026-12-19. Temel: K78 denetimi (`PHYSICAL_ASSUMPTIONS_AUDIT.md`), K79 doğruluk modları, K80 bileşen önerileri.
Bu belge **rapordur**. Kabul kriterleri gevşetilmedi, hiçbir tahmin değeri yeniden etiketlenmedi ve katalog
değiştirilmedi. Önerilen değişiklikler §8'de, onay bekliyor.

## 0. Özet

- **Gövde bazında:** 20 kapsam içi gövdenin her biri strict'te 7–9 kritik alan yüzünden kalıyor.
- **Her gövdede ortak beş alan:**
  - batarya kütlesi ve batarya boyutu;
  - pervane kütlesi;
  - batarya montaj noktası ve otopilot montaj noktası.
- **Neredeyse hepsinde:** ESC kütlesi (18) ve kol kütle oranı (16).
- **Kapanma yolları:**
  - Batarya kütlesi/boyutu üretici verisiyle kapanabilir. Tattu ürün sayfalarından 6 paket bulundu; kütle ve ölçü beyanlı.
  - Pervane kütlesi üretici verisiyle kapanabilir (APC ve T-Motor kütle yayımlıyor).
  - Montaj noktaları ürün özelliği değil, aracın **yapılandırması**. Kullanıcı ölçmeli veya beyan etmeli.
  - ESC kütlesi bugün itki çiftine bağlı. ESC motor+pervane çiftinin parçası değil, ayrı bir üründür. Tasarım sorunu, bkz. §8 Ö4.
- **F550'nin engineering'de %83'te kalması belirsizlikten kaynaklanmıyor.** Kayıttaki **motor vida aralığı tahmini (19/25 mm) kendi CAD ölçümüyle (16 mm kare) çelişiyor.**
  - Bu yüzden 2212 sınıfı motorlar seçimden düşüyor ve geriye tek bir aşırı güçlü bileşim kalıyor (itki oranı 0.262, kapı sınırı 0.25).
  - CAD ölçümü kullanılırsa: P=1.00, oran 0.45 (§5).
- **Monte Carlo aralıkları kısmen dayanaklı.**
  - Beyan ±%5 gözlenen kaynak çatışmalarını kapsıyor.
  - Batarya tahmini ±%15 gerçek ürünlere göre dar (−%10…+%24 sapma).
  - Kol oranı aralığı 0.30–0.65 kendi verisini dışarıda bırakıyor (F330 CAD 0.74).
  - Atalet ±%20'nin yoğunluk payı tek malzemeli gövdede matematiksel olarak sıfır.
- **Referans drone:** Holybro X500 V2.
  - Üretici STEP montajı, beyan kütle ve motor, PX4 referans aracı.
  - Bulunabilen bütün beyan verileriyle bile 6 kritik alan kalıyor: 2 montaj, 2 atalet, pervane ve ESC kütlesi. Bunlar ölçüm veya üretici verisi istiyor (§7).

## 1. Strict başarısızlığı: gövde ve parametre bazında

Komut: `dronev fizik --dogruluk strict` mantığı (`dronev/fizik/dogruluk.py:kritik_tahminler`). Her gövde `dronev olustur`
seçimiyle değerlendirildi (K80 dalı, main 4fd82e1 + PR #46).

| gövde | kalan | tahmin kalan kritik alanlar | engineering P |
|---|---|---|---|
| dji_f330 | 8 | batarya_montaj, otopilot_montaj, kol_kutle_orani, km, pervane_kutle, esc_kutle, batarya kütle, batarya boyut | 0.97 |
| dji_f450 | 8 | aynı (kol oranı dahil) | 1.00 |
| dji_f550 | 8 | montaj×2, atalet_3x3, atalet_cog, pervane, ESC, batarya×2 | **0.83** |
| dji_s1000 | 7 | montaj×2, govde_kutu, km, pervane, batarya×2 (ESC boş kütlede, K79) | 1.00 |
| dji_s900 | 7 | s1000 ile aynı | 1.00 |
| foxtech_hover1 | 9 | **bos_kutle**, montaj×2, kol, govde_kutu, pervane, ESC, batarya×2 | 1.00 |
| hexsoon_edu450 | 9 | montaj×2, kol, govde_kutu, km, pervane, ESC, batarya×2 | 1.00 |
| hexsoon_edu650 | 8 | montaj×2, kol, govde_kutu, pervane, ESC, batarya×2 | 1.00 |
| hobbyking_q680_v3 | 9 | **hardpointler**, montaj×2, kol, govde_kutu, pervane, ESC, batarya×2 | 1.00 |
| holybro_s500_v2 | 8 | montaj×2, kol, km, pervane, ESC, batarya×2 | 1.00 |
| holybro_x500_v2 | 9 | montaj×2, atalet_3x3, atalet_cog, km, pervane, ESC, batarya×2 | 1.00 |
| readytosky_s500 | 8 | montaj×2, kol, govde_kutu, pervane, ESC, batarya×2 | 1.00 |
| readytosky_zd550 | 8 | aynı | 1.00 |
| readytosky_zd680 | 9 | **bos_kutle** + aynı | 1.00 |
| tarot_650_sport | 7 | montaj×2, kol, pervane, ESC, batarya×2 | 1.00 |
| tarot_680pro | 7 | aynı | 1.00 |
| tarot_690 | 8 | + govde_kutu | 1.00 |
| tarot_fy650_ironman | 8 | + govde_kutu | 1.00 |
| tarot_xs690 | 9 | **bos_kutle** + govde_kutu + aynı | 1.00 |
| zd850_hexa | 8 | + govde_kutu | 1.00 |

QAV250 ve Chimera7 kapsam dışı (K44, fizik kapısından geçen bileşim yok).

**Parametre sıklığı (20 gövde):** batarya_montaj 20, otopilot_montaj 20, pervane_kutle 20, batarya kütlesi 20,
batarya boyutu 20, ESC kütlesi 18, kol oranı 16, gövde kutusu 13, km 7, boş kütle 3, atalet 2+2, hardpoint 1.

**Nasıl kapanır:**

| sınıf | alanlar | kapanma yolu |
|---|---|---|
| A. Ürün verisi var, kataloğa girmemiş | batarya kütle/boyut, pervane kütlesi, km (tork sütunlu tablolar) | Üretici sayfası (beyan). §2 |
| B. Yöntemle kapanabilir | kol oranı (CAD veya yedek kol kütlesi), F330/F550 kol oranı ve atalet (CAD), gövde kutusu (çizim) | Hesap, dayanağı beyan veya CAD |
| C. Yapılandırma | batarya ve otopilot montaj noktası | Aracı kuran beyan eder veya ölçer. Üretici verisi olamaz |
| D. Model yapısı | ESC kütlesi itki çiftinde | ESC ayrı ürün kaydı olmalı (Ö4) |
| E. Ölçüm şart | 3 gövdenin boş kütlesi, kol tartımı, atalet (bifilar), ESC konumu | §6 |

## 2. Eksik parametreler için kaynak araştırması

### 2.1 Batarya kütlesi ve boyutu (20/20, hover oranının birinci Sobol kaynağı)
Katalogdaki 8 kayıt "yaygın LiPo mertebesi" tahmini. Gerçek ürünler (Tattu, üreticisi Grepow) kütle **ve** ölçü beyan
ediyor:

| ürün | hücre/mAh | kütle g | ölçü mm | kaynak | aynı sınıftaki tahminle fark |
|---|---|---|---|---|---|
| Tattu 25C 4S1P | 4S 10000 | 940 ±20 | 169×65×39 | grepow.com/uav-battery/tattu-4s-10000mah-14-8v-25c-lipo-drone-battery.html | lipo_4s_10000 850 g: **−%10** |
| Tattu G-Tech 35C | 4S 5200 | 436.5 | 133×45×33.5 | grepow.com/uav-battery/tattu-g-tech-4s-5200mah-14-8v-35c-lipo-drone-battery.html | lipo_4s_5000 520 g (5000'e ölçekli 420): **+%24** |
| Tattu G-Tech 45C | 4S 3700 | 361 | 136×44×29 | grepow.com (4S listesi) | – |
| Tattu G-Tech 30C | 6S 10000 | 1350 ±20 | 176×66×58 | grepow.com/uav-battery/tattu-g-tech-6s-10000mah-22-2v-30c-lipo-drone-battery.html | lipo_6s_10000 1350: %0 |
| Tattu 35C | 6S 6000 | 885 ±20 | 148×45×59 | grepow.com/uav-battery/tattu-6s-6000mah-22-2v-35c-lipo-drone-battery.html | lipo_6s_5000 750 (ölçekli 737): +%2 |
| Tattu 35C (bayi) | 3S 5300 | 415 | 135×41×31 | getfpv.com/tattu-5300mah-3s-35c-lipo-battery.html | lipo_3s_5000 400 (ölçekli 392): +%2 |

Ayrıca Hexsoon EDU650 için önerilen 6S 12000 paketi 1545 g beyanlı (ölçü yok, K80). Sonuç: batarya alanları **ürün
kaydıyla kapanır**. Bu yeniden etiketleme değil, yeni kayıttır. Genel tahmin kayıtları silinmez, ürün kayıtları eklenir.

**Deneme (katalog değiştirilmedi, bellekte):** generic bataryalar yerine bu 6 ürün ve F550 vida düzeltmesiyle 20/20 gövde
fizik kapısından geçiyor. Engineering P bütün gövdelerde 1.00. Strict'te kalan alan sayısı 7–9'dan 5–7'ye iniyor. Seçilen
batarya ve itki çifti 20 gövdenin çoğunda değişiyor, bu yüzden SITL kabulü yeniden gerekir.

### 2.2 Pervane kütlesi (20/20)
Bütün itki çiftlerinde tahmin. Üreticiler kütle yayımlıyor:
- **APC 9x4.5MR:** 0.39 oz = **11.1 g** (apcprop.com/product/9x4-5mr). Katalogdaki APC9045 çiftlerinde tahmin 9.5 g (−%14).
- **T-Motor:** pervane sayfaları kütle veriyor (ör. C13x12 38.6 g, C15x8 60.9 g; uav-en.tmotor.com). Ancak seçimde en çok kullanılan "P12x4/P13x4.4" (MN2806 tabloları) için kütle bulunamadı. store.tmotor.com otomatik istemciye 403 veriyor.
- **DJI:** 9.4x5.0 13 g (E305), 1552 13 g (S900/S1000; K80 verisi).
- **Hexsoon:** T1045 II 17 g (tekil/çift belirsiz, K80).

Kapanma: seçimde kullanılan 9 itki çiftinin pervanesi için üretici sayfasından kütle (beyan). Bulunmayan pervane
tartılır (mutfak terazisi, ±0.1 g yeter).

### 2.3 ESC kütlesi (18/20) ve konumu
- **Bugünkü model:** her itki çiftinde `esc_kutle_kg` var. Değer "5 g + 0.8 g/A" kuralından, köken tahmin. Oysa üretici tablolarındaki ESC test aparatıdır, araçtaki ESC değildir.
- **Beyan veriler (K80):**
  - DJI E305 20A: 12.5 g kablosuz, 27 g kablolu.
  - DJI S900/S1000 40A: 35 g (soğutuculu, kolda).
  - Hobbywing XRotor 40A: 15 g veya 18.5 g (sürüme göre).
- **Kural kontrolü:** 20A → 21 g (DJI'ye göre −%22…+%68). 40A → 37 g (S900'e göre +%6, XRotor'a göre +%100…+%147).
  - Kural, kablo ve soğutucunun dahil olup olmadığını ayırt edemiyor.
- **ESC konumu:** üretici beyanı yalnız üç gövdede var.
  - X500 V2: "ESC'ler kola takılı gelir".
  - S900/S1000: ESC kol içinde.
  - QAV250: güç kartında, gövdede.
  - Kol üzerindeki kesin yer yazmıyor; fotoğraf veya ölçüm gerekiyor.

### 2.4 Kol kütle oranı (16/20)
- **Literatür:** yalnız 0.40 varsayımı var (K78; Sizing Lab, Burela & Sujit 2026). Ölçülmüş yayımlanmış değer yok.
- **Yedek kol kütlesi (bayi):**
  - "F450/F550 replacement arm" 50 g (robu.in). Kopya parça, DJI orijinali değil. F450'de 4×50/282 = **0.71** verir; bugünkü kayıt 0.60 tahmin.
  - Tarot 680PRO kolu (TL68P05): 16 mm Toray 3K boru, 262 mm. Kütlesi yazmıyor.
- **DJI S900/S1000:** kol kütlesi beyanından çıkarılmış durumda (0.383 / 0.435, hesap).
- **CAD'den hesaplanabilenler:**
  - F330: 0.743, F550: 0.614. Bugünkü kayıtta 0.45 tahmin; parametrik model kullanılmıyor, atalet kayıtta.
  - X500: 0.36 (STEP).
- **Kapanma yolları:**
  - Yedek kol kütlesinin beyanı → kol oranı = n·m_kol / m_şase (hesap, dayanak beyan).
  - Veya kolu tartmak.

### 2.5 Malzeme yoğunluğu (atalet dayanağı)
Hacim ataleti beyan kütleye ölçekleniyor (K26). Bu yüzden **tek malzemeli gövdede yoğunluk sonucu hiç etkilemez**:
I = (M_beyan/ρV)·ρ∫r²dV, yani ρ sadeleşir. Ölçüm (bellekte, ctu-mrs parçalı mesh'leri):

| gövde | malzemeler | yoğunluk ±%20 → atalet değişimi |
|---|---|---|
| tarot_650_sport | yalnız karbon | **%0.0** |
| dji_f550 | PA66-GF 0.32 kg + PCB 0.20 kg | ±%5.4–7.1 |
| dji_f330 | PA66-GF + PCB | ±%3.5–5.4 |

Datasheet aralıkları dar: PA66-GF30 1.35–1.37 g/cm³ (±%0.7), FR-4 1.80–1.90. Asıl belirsizlik yoğunluk değil, iki şey:
1. Parçanın **hangi malzemeden** yapıldığı (DJI belirtmiyor).
2. CAD'in gerçek parçayı ne kadar temsil ettiği: eksik vidalar, kablolar, kızak.

Bugün `sabit:YOGUNLUK` dayanağı atalete tahmin kökeni yayıyor. Bu, tek malzemeli gövdede gereğinden kötümser.

### 2.6 Pervane ataleti
Rotor linki SDF'te dolu silindir olarak yazılıyor: I_z = m·r²/2 (`dronev/sdf/sablon.py`). İki kanatlı pervane için ince
çubuk modeli m·D²/12 = m·r²/3 verir. Uca doğru incelen kanat bunun da altındadır, yani dolu disk yaklaşık 1.5 kat fazla
tahmin ediyor.
- **Etkisi:** yalnız rotor dinamiği ve jiroskopik moment. Strict'in kritik alanı değil, toplam atalete katkısı ihmal edilebilir (K78 F5, <%0.5).
- **Güvenilir yöntem:** UIUC Propeller Data Site, APC'nin birçok boyutu için kanat geometrisi c/R ve β(r/R) yayımlıyor (9x4.5, 10x4.7, 8x6 dahil). I = ∫ρ·A(r)·r²dr ile hesaplanabilir. Ancak kalınlık dağılımı ve yoğunluk yine gerekir.
- **Doğrudan ölçüm:** bifilar sarkaç.

### 2.7 Açık deney veri setleri
- **UIUC Propeller Data Site** (m-selig.ae.illinois.edu/props): APC dahil çok sayıda pervanenin statik ve rüzgâr tüneli verisi var. C_T, C_P ölçülmüş, tork katsayısından türetilmiş. Yöntemi yayımlı (Brandt 2005).
  - Kullanım: katalogdaki APC çiftlerinin kf ve km'si için **bağımsız çapraz kontrol**.
  - Bu veri motor+ESC verimini vermez, yalnız pervane katsayısını verir.
- **Tyto Robotics veritabanı** (database.tytorobotics.com): kullanıcıların Series 1580/1780 standı ölçümleri (itki, tork, devir, akım).
  - Lisans belirtilmemiş, ham indirme yok, sayfa "doğrulayın" uyarısı veriyor. Yalnız karşılaştırma için kullanılabilir.
- **Holybro 2216 KV920 (X500 motoru):** bayide 64 g, 17 A, 272 W beyanı var. Holybro itki tablosu bulunamadı.

## 3. Sabit varsayım yerine kaynak verisi veya matematik kullanılabilecek alanlar

| alan | bugün | yerine | tür |
|---|---|---|---|
| batarya kütle/boyut | genel tahmin | ürün kaydı (Tattu, §2.1) | beyan |
| pervane kütlesi | tahmin | APC/T-Motor/DJI sayfası | beyan |
| F550 motor vida aralığı | 19/25 tahmin | kendi CAD ölçümü: 16 mm kare | hesap (CAD) |
| F330/F550 kol oranı | 0.45 tahmin (atalet kayıttaysa etkisiz) | CAD: 0.743 / 0.614 | hesap |
| tek malzemeli gövde ataleti | hesap←tahmin (YOGUNLUK) | yoğunluk dayanağı düşer, dayanak: beyan kütle + CAD geometrisi | hesap (matematiksel) |
| S900/S1000 ESC konumu | hardpoint | "kolda" beyanı → kol_ortasi (yer belirsizliği ayrıca) | beyan |
| X500 ESC konumu | hardpoint | "kola takılı" beyanı | beyan (yer ölçüm ister) |
| pervane ataleti | dolu disk m·r²/2 | ince çubuk m·r²/3 (üst sınır) veya UIUC geometrisi | analitik |
| kf (APC çiftleri) | üretici tablosundan hesap | UIUC C_T ile çapraz kontrol | dış ölçüm |

## 4. Monte Carlo dağılımlarının denetimi

**Dağılım biçimi:** Girdiler düzgün (dikdörtgen) dağılımla, bağımsız örnekleniyor. Yalnız sınırları bilinen nicelik için GUM'un
(JCGM 100:2008 §4.3.7) önerdiği yaklaşım bu; Monte Carlo yayılımı JCGM 101:2008'e uygun. Biçim dayanaklı. **Aralık
genişlikleri** ise veriye göre denetlendi:

| girdi | aralık | dayanak/kontrol | karar |
|---|---|---|---|
| beyan ±%5 | gözlenen kaynak çatışmaları: Tarot 650 700/750 g (±%3.4), 680PRO 780/810 (±%1.9), EDU650 1595/1600 (±%0.2), Tattu tolerans ±20 g/940 (±%2.1) | **dayanaklı** |
| hesap ±%10 | girdisi beyan olan hesaplar için makul. tahmin girdili hesaplar K78 ile zaten tahmin aralığıyla örnekleniyor | kısmen (deneysel kontrol yok) |
| tahmin ±%30 (genel) | pervane: APC 9045 −%14 | kapsıyor (n=1) |
| batarya tahmini ±%15 | Tattu ile −%10…+%24 (n=5) | **dar**: ±%25 önerilir |
| ESC ±%50 | DJI/XRotor ile −%60…+%68 (kablo/soğutucu kapsamı) | **dar**: ESC ürün kaydıyla değiştirilmeli |
| boş kütle tahmini ×/÷1.48 | 18 beyanlı şasede regresyon log std 0.39 | **dayanaklı** |
| kol oranı U(0.30, 0.65) | veri: 0.36, 0.38, 0.44 (karbon), 0.61, 0.74 (plastik), kopya F450 kolu 0.71 | **kendi verisini dışlıyor**: malzeme sınıfına göre ayrı aralık önerilir (karbon 0.30–0.50, kalıp plastik 0.55–0.80) |
| atalet ölçeği ±%20 | yoğunluk payı tek malzemede %0, iki malzemede ±%7. Geometri temsil hatası ölçülmedi. K50 kabuk/parametrik farkı 1.2–3.1×, ama bu yöntem farkı, belirsizlik değil | sayı dayanaksız. Ölçüm olmadan ancak senaryo olarak verilebilir |
| batarya z ±2 cm | geometrik kabul | yapılandırma, ölçümle kapanır |
| kf hesap ±%5 | eğri uydurma R² ≥ 0.98, stand doğruluğu ±%0.5–1 (Tyto 1580). Üreticiler arası tekrar edilebilirlik bilinmiyor | kısmen, UIUC ile denenebilir |

**Kabul eşiği 0.95:** Fiziksel bir dayanağı yok. GUM'un %95 kapsama alışkanlığından gelen bir uzlaşım. n=400'de P'nin
standart hatası P=0.95 için ±0.011, P=0.83 için ±0.019. Yani 0.93–0.97 arası ayırt edilemiyor: F550 n=400'de 0.833,
n=2000'de 0.81 verdi. Öneri: eşik değişmesin. Karar ya n=2000 ile verilsin ya da P'nin %95 Wilson alt sınırı ≥ 0.95
istensin. İkincisi daha sıkı, gevşetme değil.

**Örneklenmeyen belirsizlikler:** otopilot montaj noktası, km, motor zaman sabitleri, aviyonik 160 g, hardpoint konumu,
girdiler arası korelasyon (ör. batarya kapasitesi ile kütlesi). Engineering P bu yüzden iyimser yönde eksik.

## 5. F550 neden %83'te kalıyor

- Seçilen bileşim: T-Motor AIR2216 II 920KV + T1045, 4S 10000 mAh, 6 motor. Toplam 2.094 kg, **nominal itki oranı 0.262**. Hover kapısının alt sınırı 0.25 (K28); pay yalnız 0.012.
- Monte Carlo %5–%95 aralığı 0.239–0.286. Örneklerin %17'si (n=2000'de %19) kapının altına düşüyor. Kalan tek kontrol hover_kapisi.
- Sobol (itki oranı): batarya kütlesi 0.47, kf 0.33, ESC 0.15. Batarya ağırlaşırsa oran yükselir, hafiflerse kapının altına düşer.
- **Kök neden:**
  - F550'ye uyan 24 bileşimin yalnız biri kapıdan geçiyor; diğer 23'ü fazla güçlü (oran 0.09–0.22).
  - Sebep `motor_vida_araligi_mm = [19, 25]` (tahmin). Bu değer 2212 sınıfı (16 mm) motorları seçimden çıkarıyor.
  - Oysa F550'nin kendi araştırma belgesi (`docs/arastirma/govde/dji_f550.md`, ctu-mrs BSD-3 kol mesh'i) "motor deseni **16 mm kare**" ölçüyor. Üreticinin kendi E300 kiti de 2212 sınıfı motorla geliyor (K80).
- **Düzeltilirse** (bellekte deneme, [16, 19]):
  - Seçim T-Motor MN2212 V2 920KV + 9545, 3S 5000 olur: 1.61 kg, oran 0.450.
  - Engineering P=1.00, %5–%95 aralığı 0.416–0.484.
  - Kapı gevşetilmeden, tahmin yerine CAD ölçümü kullanılarak geçer.

## 6. Ölçüm gerektiren, elimizdeki imkanla belirlenemeyen parametreler

| parametre | neden hesaplanamaz | ölçüm yöntemi | gereç |
|---|---|---|---|
| batarya ve otopilot montaj noktası | araca nasıl kurulduğuna bağlı | cetvel/kumpas ile konum | kumpas |
| ESC'nin kol üzerindeki yeri | üretici "kolda" diyor, yeri yok | fotoğraf + cetvel | cetvel |
| kol kütle oranı (Tarot, Readytosky, ZD850, Hexsoon, Q680) | yedek kol kütlesi yayımlanmamış | kol tartımı | 0.1 g terazi |
| boş kütle (Hover 1, ZD680, XS690 birimsiz 675) | üretici vermiyor | tartım | terazi |
| atalet tensörü (bütün gövdeler) | CAD gerçek aracı tam temsil etmiyor. Gövdede kablo/vida/kızak eksik | bifilar/trifilar sarkaç | ip, kronometre |
| pervane kütlesi (P12x4, P13x4.4, EOLO CN15x5.5, Gemfan 9045) | sayfada yok | tartım | 0.1 g terazi |
| ESC kütlesi (araçta kullanılacak ürün) | ürün seçilmeden bilinemez | ürün sayfası veya tartım | terazi |
| km (SunnySky tabloları), motor zaman sabitleri | tabloda tork/adım yanıtı yok | tork ölçer stand, ESC telemetrisi | stand (yok) |
| sanal aviyonik 160 g | proje varsayımı (CLAUDE.md) | gerçek aviyonik tartımı | terazi |

Terazi ve cetvelle kapananlar: montaj, kol, boş kütle, pervane, ESC, aviyonik. Bifilar için ip ve kronometre yeter.
Yalnız km ve zaman sabitleri stand ister.

## 7. Referans drone: Holybro X500 V2

**Seçim gerekçesi:**
- Katalogda üretici CAD montajı (STEP) olan tek gövde.
- Beyan şase kütlesi 610 g; CAD'den hesaplanan kütle 542 g (K53).
- Hardpoint ve kütle merkezi CAD'den (K60b/K64).
- PX4'ün resmi referans aracı.
- Holybro motoru (2216 KV920, 64 g) ve kit içeriği beyanlı.

Alternatif DJI F450 + E305: bütün bileşen kütleleri beyanlı (motor 56 g, ESC 12.5/27 g, pervane 13 g, maks itki
850 g/rotor), ama itki eğrisi ve CAD montajı yok.

**Uçtan uca deneme** (bellekte, katalog değişmedi):
- **Bileşim:** X500 kaydı + T-Motor AIR2216 II 920KV + T1045 (tork ölçümlü tablo) + Tattu 4S 5200 (436.5 g, 133×45×33.5 mm, beyan).
- **Sonuç:** 1.61 kg, itki oranı 0.303, bütün kapılar geçti, engineering P=1.00.
- **Strict'te kalanlar (6):**
  - batarya_montaj, otopilot_montaj: yapılandırma.
  - atalet_3x3, atalet_cog_m: yoğunluk dayanağı. X500'de karbon dışında plastik/alüminyum/çelik parçalar var, yoğunluk tam sadeleşmez.
  - pervane_kutle: Holybro 1045 kütlesi yok.
  - esc_kutle: Holybro BLHeli S 20A kütlesi yok.
- **Önemli not:** AIR2216 II, Holybro 2216 değil. KV ve kütle aynı (920 KV, 64 g), ama aynı ürün olduğunu gösteren belge yok. Bu bir **yerine koyma varsayımı**. Holybro itki tablosu yayımlamıyor.

Sonuç: en iyi belgelenmiş gövdede bile strict, kullanıcıdan 2 konum ölçümü ve 2 tartım (pervane, ESC) istiyor. Atalet
ise ya bifilar ölçümüyle ya da Ö3'teki yöntem düzeltmesiyle ve parça malzemelerinin beyanıyla kapanır.

## 8. Önerilen değişiklikler (onay bekliyor)

| no | değişiklik | etkisi | tür |
|---|---|---|---|
| Ö1 | F550 `motor_vida_araligi_mm` = [16] (kendi CAD ölçümü, köken hesap + dayanak) | F550 engineering 0.83 → 1.00, seçim 2212 sınıfına döner. SITL tekrarı | veri düzeltmesi |
| Ö2 | Tattu ürün batarya kayıtları (6 adet, beyan). Generic kayıtlar kalır | batarya 2 alanı 20/20 kapanır. Seçim çoğu gövdede değişir (SITL kabulü tekrar) | yeni veri |
| Ö3 | Atalet dayanağında yoğunluk yalnız ≥2 malzemeli gövdede yazılsın (tek malzemede ρ sadeleşir, kanıt §2.5) | Tarot gibi tek malzemeli CAD gövdelerinde atalet tahmin → hesap. X500/F550/F330 değişmez | yöntem (matematiksel). Etiket değil, dayanak düzeltmesi |
| Ö4 | ESC'yi itki çiftinden ayırıp ürün kaydı yapmak (motor kaydı gibi); build ESC seçer | ESC alanı ürün beyanıyla kapanır. Şema değişikliği | yapı (yeni özellik sayılabilir, ayrı onay) |
| Ö5 | Seçimde kullanılan 9 çiftin pervane kütlesini üretici sayfasından girmek | pervane alanı kısmen kapanır. Kalan pervaneler tartılır | veri |
| Ö6 | Monte Carlo: batarya tahmini ±%25, kol oranı malzeme sınıfına göre aralık, karar n=2000 veya Wilson alt sınırı | engineering daha sıkı, P biraz düşebilir. Kriter gevşemez | dayanak düzeltmesi |
| Ö7 | F330 ve F550 `kol_kutle_orani`: CAD değeri (0.743 / 0.614) | F550'de etkisiz (atalet kayıtta); F330 parametrik: atalet +%3 (uygulamada ölçüldü, §10) | veri düzeltmesi |
| Ö8 | Montaj noktaları için kullanıcı beyanı/ölçümü (build dosyasında) | strict'in her gövdede kalan 2 alanı | yapılandırma. Kullanıcıdan veri |

Kullanıcıdan istenecek ölçümler, öncelik sırasıyla:
1. Kullanılacak gerçek batarya: model ve tartım.
2. Pervane ve ESC tartımı.
3. Batarya ve otopilotun araçtaki konumu.
4. Kol tartımı.
5. Bifilar atalet ölçümü.

## 9. Kaynaklar

- **Tattu/Grepow ürün sayfaları:**
  - grepow.com/uav-battery/tattu-4s-10000mah-14-8v-25c-lipo-drone-battery.html
  - grepow.com/uav-battery/tattu-4s-lipo-drone-battery.html
  - grepow.com/uav-battery/tattu-g-tech-6s-10000mah-22-2v-30c-lipo-drone-battery.html
  - grepow.com/uav-battery/tattu-6s-6000mah-22-2v-35c-lipo-drone-battery.html
  - getfpv.com/tattu-5300mah-3s-35c-lipo-battery.html
- **Pervaneler:**
  - APC 9x4.5MR: apcprop.com/product/9x4-5mr
  - T-Motor: uav-en.tmotor.com/2026/fpv-propellers_0228/1366.html, 1367.html
  - T-Motor MN2806 EVO tablosu (P12/P13, tork sütunlu): uav-en.tmotor.com/2025/Antigravity_0108/1268.html
- **Kol ve motor:**
  - F450/F550 yedek kol (kopya), 50 g: robu.in/?p=32630
  - Tarot 680PRO kolu TL68P05: indianrobostore.com
  - Holybro 2216 KV920, 64 g: studiosport.fr/moteur-2216-920kv-pour-x500-ou-s500-holybro-a24760.html; flyingtech.co.uk/product/holybro-brushless-motor-2216-920kv-cw-ccw
- **Açık veri setleri ve standartlar:**
  - UIUC Propeller Data Site: m-selig.ae.illinois.edu/props/propDB.html (Brandt 2005, UIUC MS tezi)
  - Tyto Robotics veritabanı: database.tytorobotics.com
  - JCGM 100:2008 (GUM) §4.3.7; JCGM 101:2008 (Monte Carlo ile yayılım)
- **Depo içi:**
  - `PHYSICAL_ASSUMPTIONS_AUDIT.md` (K78)
  - `docs/katalog/oneri-bilesen.md` (K80)
  - `docs/arastirma/govde/dji_f550.md`

## 10. Uygulananlar (K81, 2026-12-19)

sercan önerilen seçeneği seçti: Ö1, Ö2, Ö3, Ö5, Ö6 ve Ö7 uygulandı. Ö4 (ESC ayrı ürün kaydı) ve Ö8 (montaj
noktaları kullanıcı ölçümü) uygulanmadı.

- **Ö1:** F550 `motor_vida_araligi_mm` = [16] (hesap, ctu-mrs kol mesh'i).
  - Seçim: MN2212 V2 + 9545 + Tattu 3S 5300; 1.62 kg, oran 0.454.
  - Engineering P = 1.00.
- **Ö2:** 6 Tattu ürün bataryası eklendi (`veri/bataryalar/tattu_*.json`, beyan).
  - Genel tahmin kayıtları kaldı.
  - Seçimde, kütlesi tahmin olan bataryaya 0.05 ceza eklendi (`orkestra.BATARYA_TAHMIN_CEZASI`). Bu, K44'teki kf kökeni cezasının bataryaya uygulanmış hali.
  - 20 gövdenin 20'si artık beyanlı batarya seçiyor. Strict'te batarya kütlesi ve boyutu hiçbir gövdede kalmıyor.
- **Ö3:** `mesh.hat.yogunluk_dayanagi`: yoğunluk dayanağı yalnız ≥2 malzeme sınıfı kütle taşıyorsa yazılır.
  - Kapsam: `cad-taslak` atalet ve kol oranı, `dronev mesh` önerisi.
  - Bugünkü katalogda etkisi yok: X500 ve F550 çok malzemeli.
- **Ö5:** Yalnız T-Motor T1045 bulundu: 13 g. Aynı takım sayfasında AIR 20A ESC 21 g; ham kayıtta `esc_beyan`.
  - Diğer pervanelerin (APC "9045/8060/9047" türü belirtilmemiş; T-Motor P12x4/P13x4.4; EOLO CN15x5.5) kaynakta kütlesi yok.
  - Bunlar uydurulmadı, tartım gerekiyor.
- **Ö6:**
  - Batarya tahmini ±%25, beyan ±%2.5.
  - Kol oranı aralığı 0.30–0.80.
  - Engineering kararı P'nin %95 Wilson alt sınırı ≥ 0.95 (n=400; P=1.00 → 0.990, P=0.97 → 0.948 kalır).
- **Ö7:** F330 0.743, F550 0.614 (hesap; dayanak beyan kütle + yoğunluk, iki malzeme olduğu için etkin köken tahmin kalır).
  - F330'un parametrik ataleti +%3.

**Sonuç:**
- Strict'te kalan alanlar gövde başına 4–7 (önce 7–9).
- 20 gövdede kalanlar:
  - batarya_montaj 20, otopilot_montaj 20;
  - pervane kütlesi 19, ESC kütlesi 17;
  - kol oranı 16, gövde kutusu 13, km 9;
  - boş kütle 3, atalet 2+2, hardpoint 1.
- Engineering 20/20 geçiyor (Wilson alt sınırıyla).
- Strict hâlâ hiçbir gövdede geçmiyor. Kalanlar ölçüm (§6) veya Ö4/Ö8 ister.
- Seçimi değişen gövdelerin SITL kabulü VM'de yeniden koşulmalı.

## 11. Ö4 uygulandı (K83)
Koordinatör kararıyla (sercan kararı ona bıraktı) ESC ayrı ürün kaydı oldu. Ö8 kullanıcı ölçümü beklediği için açık.

- 5 üretici beyanlı ESC kaydı (`veri/escler/`), itki çiftlerinde `akim_max_a` (56/61).
- Seçimde çift ve batarya değişmedi; ESC sonradan eklendi (öneri > en küçük yeterli akım sınıfı > hafif).
- Strict'te `itki.esc_kutle_kg` 17 → 2 gövde. Kalanlar: F550 (MN2212 V2) ve Tarot 650 Sport (MN3508 380KV) çiftlerinin
  akım tablosu yok; ESC uyumu kanıtlanamadığı için çiftin tahmini kalıyor.
- K83 sonrası strict eksikleri (20 gövde): batarya montajı 20, otopilot montajı 20, pervane kütlesi 19, kol oranı 16,
  gövde kutusu 13, km 9, boş kütle 3, atalet 2+2, ESC 2, hardpoint 1. Gövde başına 4–7.
- Ölçümsüz kapanabilecek kalan alan: pervane kütlesi K81 araştırmasında (§2, Ö5) yalnız T1045 için bulundu. SunnySky
  tabloları APC pervanenin türünü (MR/E/SF) belirtmiyor, T-Motor P12x4/P13x4.4 ve EOLO CN15x5.5 sayfalarında kütle
  yok. K83'te bulunan T-Motor MF9545 değeri ("3.36 g") 9.5" plastik pervane için akla yatkın değil. Montaj noktaları,
  kol oranı ve gövde kutusu ölçüm ya da CAD ister (§6). km için tork tablosu gerekir.

