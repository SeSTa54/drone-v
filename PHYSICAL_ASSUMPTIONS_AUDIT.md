# Fiziksel Varsayımlar Denetimi (PHYSICAL_ASSUMPTIONS_AUDIT)

**Tarih:** 2026-12-19 · **Kapsam:** `dronev` paketi, `sablonlar/`, `veri/` (main 9e43d61: K75–K77 dahil) ·
**Yeniden üretim:** `python3 araclar/belirsizlik_analizi.py --n 2000 --tohum 7 --cikti docs/arastirma/fiziksel-varsayim-denetimi/belirsizlik-sonuclari.md`
(≈20 s) · **İlgili kararlar:** K78 (köken yayılımı), K79 (doğruluk modları, ESC kapsamı/konumu) (`docs/kararlar.md`).

Bu rapor, framework'ün fiziksel sonuçlarını (kütle, ağırlık merkezi, atalet tensörü, itki/tork katsayıları,
SDF motor parametreleri) belirleyen her sabit, sezgisel kural ve tamamlama yöntemini dosya ve satırıyla listeler;
dayanağını, alternatifini ve simülasyona etkisini nicel olarak verir. Çalışan algoritmaların hiçbiri bu denetimde
değiştirilmedi. Kod değişiklikleri: köken yayılımı (§8, sayısal sonucu değiştirmez), eklemeli doğruluk modları
(§7.1, varsayılan prototype bugünkü sonucu verir) ve S1000/S900 ESC çift sayımının düzeltilmesi (§9.1, bu iki
gövdenin kütlesi değişti).

---

## 0. Yönetici özeti

1. **0.45 kol kütle oranının deneysel veya bilimsel bir dayanağı yok.** Kodda ilk kez `kesif/taslak.py:104`'te
   gerekçesiz bir mertebe olarak girmiş; K75 aynı değeri `cad_taslak.py`'ye taşımış. Literatürdeki en yakın karşılık
   bir boyutlandırma ders notundaki `M_govde = 1.5·M_kol` (oran 0.40) varsayımı; o da ölçüme dayanmıyor (§2).
   Depodaki beş bağımsız veri noktası iki ayrı küme gösteriyor: **karbon borulu gövdeler 0.36–0.44**
   (X500 V2 STEP 0.356, S900 0.383, S1000 0.435), **kalıp plastik kollu DJI F serisi 0.61–0.74** (F550 0.614,
   F330 0.743). 0.45 karbon kümesinin üst ucunda, plastik kümenin çok altında.
2. **Oranın fiziksel etkisi sınırlı ama sıfır değil.** Kütle ve hover itki oranını hiç etkilemez (yalnız dağılım).
   Oran 0.30 → 0.65 aralığında tam aracın Ixx/Iyy/Izz değeri gövdeye göre %2–24 değişir (F450 %6, Hexsoon EDU650 %24).
   K75'in F450 DAE taslağındaki 0.45 ile katalogdaki 0.60 arasındaki fark tam araç ataletinde **−%2.7**. K50 SITL
   deneyleri, hover + dikey adım profilinin %40'lık atalet farkına bile duyarsız olduğunu gösterdi; yatay manevra ve
   autotune bu farkı görür (K59: %0.5 ayırt edildi).
3. **Atalet belirsizliğinin iki ortak baskın kaynağı kol oranı ve ESC kütlesi/konumu.** Izz varyansında (birinci
   dereceden Sobol) kol oranı 20 gövdenin 7'sinde birinci (S₁ 0.39–0.65; altıgen/büyük ve hafif itkili gövdeler),
   ESC 6'sında birinci (S₁ 0.42–0.86; DJI F serisi, FY650, S1000, S500 V2) ve 18'inde ilk üçte. ESC her motorun
   hardpoint'ine nokta kütle olarak konuyor (`fizik/kutle.py:51`); gerçek gövdelerde ESC çoğunlukla kol ortasında
   veya gövdededir. ESC kol ortasındaysa tam araç ataleti F450'de %13, X500'de %7–9 daha küçüktür.
4. **Hover itki oranının baskın belirsizliği batarya kütlesi ve kf.** Bütün batarya kayıtları (8/8) `tahmin`.
   Tahmini boş kütleli gövdelerde (Foxtech Hover 1, ZD680, S500 V2, XS690) boş kütle tek başına varyansın %42–73'ü.
5. **Boş kütle tahmin kuralı sistematik olarak düşük.** `m = 1.35·D²·√(n/4)` yalnız F450'ye ayarlanmış; 18 beyanlı
   gövdede ortalama **−%19**, standart sapma %28 (en kötü −%69). En küçük kareler `m = 1.96·D^2.04` veriyor (D² üssü
   doğrulanıyor, katsayı değil); motor sayısı terimi veriyle desteklenmiyor (üs −0.05). Saçılım ×/÷1.48 (1σ).
6. **MTOW kuralı (`max(5.5·boş, boş+0.8)`) beyanlara göre −%20 ile +%53 arası hatalı.** MTOW tahminse S500 V2'nin
   Monte Carlo örneklerinin %32'si MTOW kontrolünden kalıyor; F550 seçimi hover kapısının alt sınırına yakın
   (örneklerin %20'si itki oranı < 0.25).
7. **Köken mekanizması belirsizlik kaybediyordu.** Tahmini yoğunluklardan hesaplanan atalet ve kol oranı `hesap`
   etiketi alıyor, özette ve uyarılarda beyan girdili türetmeyle aynı sayılıyordu. K78 ile `dayanak` alanı eklendi:
   `hesap` etiketinin yanında girdiler yazılıyor ve etkin köken zincir boyunca yayılıyor (§8). Katalogda 4 alan
   (X500 V2 ve F550 atalet/CoG) artık "hesap←tahmin".
8. **K40'ın açık sorusu (tablo devri mekanik mi elektriksel mi) matematiksel olarak kapatılabildi.** 60/60 ham tabloda
   en yüksek devir / (KV·V) oranı 0.53–0.92; elektriksel devir kutup çifti sayısı kadar (≥3×) büyük çıkardı. Bütün
   tablolar mekanik devirle tutarlı (§4.4). `rpm_dayanagi: bilinmiyor` etiketi bu kanıtla `kv_tutarli` olabilir.
9. **Bulunan tutarsızlıklar:** S1000/S900 boş kütlesi ESC'leri içeriyor ve itki çifti ESC'yi bir kez daha ekliyordu
   (çift sayım: S1000 +0.19 kg, S900 +0.10 kg; **K79'da düzeltildi**, §9.1); S1000/S900 türetilmiş kütle ve kol oranı `beyan` etiketliydi (K78'da `hesap`
   yapıldı); PA66-GF kollu F330/F550 kesif kuralında "cam_elyaf" eşleşip 0.6 yerine 0.45 alıyor; pervane ataleti
   dolu disk (m·r²/2) olarak modelleniyor, ince kanat için m·r²/3 (×1.5 fazla).
10. **Strict modda bugünkü katalogdan hiçbir build geçemez**: batarya kütlesi, ESC kütlesi ve motor zaman sabitleri
    her kayıtta tahmin. Modlar K79'da eklemeli olarak uygulandı (`--dogruluk strict|engineering|prototype`,
    varsayılan prototype); Strict veri toplandıkça anlam kazanır (§7, §10). Engineering modda F550 seçimi kalıyor
    (kapıyı geçme olasılığı 0.83).

---

## 1. Yöntem ve terimler

**Köken sınıfları (K42):** `olculmus` (bu projede ölçüldü), `beyan` (üretici/üçüncü taraf değeri, yalnız birim
dönüşümü), `hesap` (açık yöntemle türetildi), `tahmin` (varsayım, aktarma, mertebe). K78 ile `hesap` alanların
girdileri (`dayanak`) ve **etkin köken** eklendi.

**Değerlendirilen bilgi kaynağı seçenekleri** (her parametre için tablolarda "Alternatif" sütunu):
Ö = doğrudan ölçüm, Ü = üretici verisi, C = CAD metadata/geometri, A = analitik hesap, D = deneysel model
(regresyon/ampirik ilişki), V = varsayım.

**Fiziksel etki ölçütü:** Tam araçta (şase + itki + batarya + 160 g sanal aviyonik) kütle, itki oranı
(hover itkisi / maksimum itki; K28 kapısı), Ixx/Iyy/Izz ve CoG z. Analiz her gövdenin `en_iyi_build` seçimi
üzerinde (`dronev olustur` ile aynı ölçüt).

**Duyarlılık yöntemi:** (a) tek seferde bir girdi (OAT), alt ve üst uç; (b) Monte Carlo, 2000 örnek, girdiler
etkin köken sınıfına göre düzgün dağılım; (c) birinci dereceden Sobol indeksi S₁ = Var(E[Y|Xᵢ])/Var(Y), 20 kantil
kutusuyla. Kutulama tahmincisi N=2000'de yaklaşık +0.01 yanlıdır; S₁ toplamının 1'i biraz aşması bu yüzdendir.

**Analizin kendi varsayımları** §6'da. Bu varsayımlar değiştiğinde yalnız aralıklar ölçeklenir; sıralama (hangi
girdinin baskın olduğu) aralıkların oranına bağlıdır ve §10'daki ölçüm önceliği buradan türetilmiştir.

---

## 2. K75: 0.45 kol kütle oranı

### 2.1 Nerede ve nasıl kullanılıyor

| Yer | Satır | Rol |
|---|---|---|
| `dronev/kesif/taslak.py` | 104 | Ölçüden taslak: `0.6 if malzeme == "plastik" else 0.45`, köken tahmin |
| `dronev/mesh/cad_taslak.py` | 30–33, 222 | K75: kapalı yüzey payı < %90 ise `KOL_KUTLE_ORANI_VARSAYILAN = 0.45` (K78'da adlandırıldı, değer aynı) |
| `dronev/mesh/cad_taslak.py` | 205–220 | Kapalı yüzey ≥ %90 ise oran = Σ(ρ·V, merkez dışı parçalar) / Σ(ρ·V) → `hesap` (K78: `dayanak` = YOGUNLUK, MERKEZ_ORANI) |
| `dronev/fizik/kutle.py` | 26–35 | Kayıtta atalet yoksa: gövde kutusu `m(1−r)` + n ince çubuk `m·r/n`, merkezden hardpoint'e |
| `docs/plan/faz-1.md` | 324 | F450 el kaydı: 0.6 tahmini (gerekçe yazılmamış) |
| Katalog | – | 22 gövdenin 17'sinde 0.45 tahmin, F450 0.6 tahmin, S1000 0.435 / S900 0.383 türetilmiş; X500 ve F550'de kayıtta atalet olduğu için oran kullanılmıyor |

`git log -S` ile değerin ilk girişi `b2942ea` (K30 keşif modülü); commit ve `docs/plan/katalog.md §6` tablosu
gerekçe vermiyor. Yani 0.45 **belgelenmiş bir kaynağa dayanmayan bir mertebe varsayımı**.

### 2.2 Literatür

- **Sizing Lab (sizinglab.github.io, "Frame selection" laboratuvarı):** kol kütlesi eğilme dayanımından boyutlanan
  ince cidarlı boru ile hesaplanıyor, gövde için `M_body = 1.5·M_arms` alınıyor ("40% of total mass is the arms").
  Bu bir ders varsayımı; ölçüm veya regresyon kaynağı verilmiyor.
- **Burela ve Sujit (arXiv 2607.22768, 2026):** aynı `C_body = 1.5` katsayısını kullanıyor, gövde ve iniş takımı
  için ayrıca γ = 0.15–1.20 ek payı ve sınıf başına kalibrasyon çarpanı (20 platformluk DIY kohortu) ekliyor. Atalet
  modeli vermiyor.
- Atalet ölçüm literatürü (bifilar sarkaç; Jardin ve Mueller, *J. Aircraft* 2009; UMN bifilar raporu) kol/gövde
  ayrıştırması yerine **tam aracın doğrudan ölçülmesini** öneriyor. Yaygın quadrotor tanımlama çalışmaları kolları
  çubuk, gövdeyi kutu/silindir alıyor ama oranı ölçülen kütlelerden kuruyor, sabit bir oran önermiyor.

Sonuç: Literatürde kol oranı için yayımlanmış ampirik dağılım bulunamadı. 0.40 tek "yayımlanmış" değer ve o da varsayım.

### 2.3 Depodaki veri

| Gövde | Yapı | Oran | Nasıl elde edildi | Köken (etkin) |
|---|---|---:|---|---|
| Holybro X500 V2 | karbon boru kol, karbon plaka | 0.356 | Holybro STEP, parça başına yoğunluk, `MERKEZ_ORANI` 0.35 (tests/test_mesh.py:537) | hesap←tahmin |
| DJI S900 | karbon boru, katlanır | 0.383 | 6×(316 − 171 g)/2274 g, kol kütlesi beyan (ESC dahil) | hesap |
| DJI S1000 | karbon boru, katlanır | 0.435 | 8×(325 − 171 g)/2832 g, kol kütlesi beyan (ESC dahil) | hesap |
| DJI F550 | PA66-GF30 kalıp kol, FR-4 plaka | 0.614 | ctu-mrs parça mesh'leri, kapalı %100, ρ 1360/1850; hesaplanan 527 g / beyan 478 g (ölçek 0.91) | hesap←tahmin |
| DJI F330 | PA66-GF30 kalıp kol, FR-4 plaka | 0.743 | Aynı yöntem; hesaplanan 105 g / beyan 156 g (ölçek 1.49: mesh vida ve bağlantıları içermiyor) | hesap←tahmin (düşük güven) |
| Tarot 650 Sport | karbon boru | – | Mesh kapalı yüzey %54: hesaplanamaz | – |

S900/S1000 değerleri ESC'yi kol kütlesine katıyor; ESC fizikte ayrıca hardpoint'e eklendiği için (§9.1) bu iki oran
"ESC hariç kol oranı" olarak yorumlanırsa 0.30–0.36'ya iner (ESC başına ≈25–30 g varsayımıyla).

### 2.4 Değerlendirme

| Seçenek | Uygulanabilirlik | Belirsizlik | Not |
|---|---|---|---|
| Ö: tek kolu tartmak | Kol sökülebilen her gövdede kolay (mutfak tartısı, ±1 g) | < %2 | **En iyi yol.** Gövde = boş − n·kol |
| Ü: yedek parça kütlesi | Bazı üreticiler yedek kol kütlesini yazar (S900/S1000 gibi) | %5 + kapsam belirsizliği (ESC, vida dahil mi) | Kapsam açıkça kaydedilmeli |
| C: CAD + yoğunluk | Kapalı (su geçirmez) parçalı CAD varsa | Yoğunluk ±%3–5, eksik bağlantı elemanları %10–50 | K53/K60 hattı; MERKEZ_ORANI eşiğine duyarlı |
| A: boru geometrisi | Kol boru çapı ve et kalınlığı biliniyorsa: m = ρ·π(D²−d²)/4·L | Et kalınlığı verisi yoksa yok (K63) | Kumpasla ölçülebilir |
| D: sınıf ortalaması | Karbon boru 0.38 ± 0.04 (n=3), kalıp plastik 0.61–0.74 (n=2) | n çok küçük | Malzeme sınıfına göre ayrılmalı |
| V: sabit 0.45 | Bugünkü durum | Aralık 0.30–0.65 (§6) | Bilgi eksikliğini gizler |

**Öneri (değer değiştirilmedi, onay bekliyor):** (1) Kol tartılabilen gövdelerde ölçüm; (2) ölçüm yoksa malzeme
sınıfına göre deneysel ortalama: karbon/alüminyum boru 0.38, kalıp plastik 0.62, bilinmiyorsa 0.45 ama Engineering
modda 0.30–0.65 aralığıyla taşınır; (3) kesif kuralı "PA66 + glass fiber" metnini plastik kol sınıfına almalı (§9.3).
Etki: F330 ve F550 parametrik ataleti +%4–6, karbon gövdeler −%1–3. Bu değişiklik SITL kabul modellerinin
ataletini değiştirdiği için ayrı bir karar olarak önerilir.

### 2.5 Bilgi eksikliğinin matematiksel olarak giderilemediği nokta

Yalnız toplam kütle ve dış geometri biliniyorsa kütle dağılımı **tek değerli değildir**: aynı kütle ve aynı dış
zarfa sahip sonsuz sayıda yoğunluk dağılımı vardır ve atalet tensörü yalnız `tr(I) ≤ 2·m·R²` (K74) ile sınırlanır.
Kapalı olmayan mesh'te hacim tanımsızdır; kabuk ataleti (K50) farklı bir varsayımdır, doğrulama değildir. Bu boşluk
ancak (a) parça tartımı, (b) su geçirmez parçalı CAD ve gerçek malzeme bilgisi veya (c) tam aracın atalet ölçümü
(bifilar/trifilar sarkaç, ya da uçuşta sistem tanılama, K59 autotune) ile kapanır.

---

## 3. Parametre envanteri

Sütunlar: **Köken** = koddaki/kayıttaki etiket; **Dayanak** = bilimsel veya deneysel gerekçe; **Alternatif** = §1
kısaltmalarıyla daha iyi kaynak; **Etki** = tam araç üzerindeki nicel etki (§4) veya niteliksel etki.

### 3.1 Değişmez proje sabitleri (`dronev/sabitler.py`)

| # | Parametre | Satır | Değer | Köken | Dayanak | Alternatif | Etki |
|---|---|---|---|---|---|---|---|
| S1 | `G` | 3 | 9.80665 m/s² | beyan | CGPM standart yerçekimi | – | Yerel g ±%0.3 (enlem); ihmal edilebilir |
| S2 | `AVIYONIK_KUTLE_KG` | 5 | 0.160 kg | tahmin (proje kuralı) | CLAUDE.md "sanal aviyonik"; gerçek FC+GPS+alıcı+PDB 60–250 g | Ö (gerçek aviyonik tartımı) | F450: 60 g → itki oranı 0.459→0.417, 250 g → 0.496 (±%9); X500 ±%6 |
| S3 | `AVIYONIK_BOYUT_M` | 6 | 0.06×0.06×0.03 | tahmin | Pixhawk sınıfı kutu | C/Ö | Atalette ihmal edilebilir (<%0.5) |
| S4 | `HOVER_ITKI_MIN/MAX` | 9–10 | 0.25 / 0.70 | tasarım kuralı (K28) | PX4/ArduPilot topluluk önerisi (hover %30–60 gaz); K4→K28 | – (politika) | Kapı; Monte Carlo'da F550 %20 kalıyor |
| S5 | `ATALET_MIN` | 12 | 1e-6 kg·m² | sayısal | Gazebo/ODE kararlılığı | – | Kapı |
| S6 | `UCGEN_TOLERANS` | 13 | 1e-9 göreli | sayısal | Düzlemsel quad'da eşitliğe yakınlık (K3) | – | Kapı |
| S7 | `HAVA_YOGUNLUGU` | 16 | 1.2041 kg/m³ | beyan | 20 °C deniz seviyesi kuru hava | Ölçüm koşulu (itki standının sıcaklığı/irtifası) | Yalnız lift_drag alanı kalibrasyonunda; kf zaten ölçüm koşulunun ρ'sunu içerir (bkz. §5.4) |
| S8 | `DUZENLER` | 20–29 | ArduPilot AP_MotorsMatrix | beyan | ArduPilot kaynak kodu (K32) | – | Doğruluk kontrolü (`motor_sirasi_kontrol`) |

### 3.2 Kütle dağılımı ve atalet modeli (`dronev/fizik/`)

| # | Varsayım | Dosya:satır | Köken | Dayanak | Alternatif | Etki |
|---|---|---|---|---|---|---|
| F1 | Şase = merkez kutu `m(1−r)` + n ince çubuk `m·r/n` (K3) | fizik/kutle.py:25–35 | model varsayımı | Yaygın birinci mertebe yaklaşım | C (hacim ataleti, K53), Ö (bifilar) | K50: kabuk/parametrik oran F450 1.2–1.4, X500 1.5–3.1, Tarot 2.1–2.5 (boş şase); tam araçta +%3–41 |
| F2 | Kol çubuğu merkezden (0,0,z_hp) başlar | fizik/kutle.py:33 | V | Basitlik | C: kolun kütlesi gövde plakası kenarından (a) başlamalı | Aynı kol kütlesi için merkeze göre atalet m·L²/3 yerine m·(L²+aL+a²)/3: a ≈ 0.3L'de kol katkısı ×1.39 (bugünkü model kolu **eksik** ağırlar; oranı düşük seçmekle benzer etki) |
| F3 | Kol ince çubuk (kesit ataleti yok) | fizik/atalet.py:19–26 | V | Narinlik > 15 | A: boru kesiti eklemek | < %0.1 |
| F4 | Motor + pervane + **ESC** hardpoint'te nokta kütle | fizik/kutle.py:49–53 | V | Motor/pervane için doğru | Ö/C: ESC konumu | ESC kol ortasındaysa I −%7–13 (F450 −%13, X500 −%7…−9). Izz varyansında 6 gövdede birinci (S₁ 0.42–0.86), 18 gövdede ilk üçte |
| F5 | Motor/pervane kendi ataleti sıfır (nokta) | fizik/kutle.py:51–53 | V | m·r² baskın | A: çan silindir | < %0.5 |
| F6 | Batarya kutu, `batarya_montaj` merkezinde | fizik/kutle.py:54–55 | V (konum tahmin) | – | Ö (montaj yüksekliği) | CoG z ve Ixx/Iyy: batarya z ±2 cm → Ixx varyansının %10–44'ü (S500 V2, Readytosky S500) |
| F7 | Kayıtta atalet varsa şase tek kütle, CoG `atalet_cog_m`'de | fizik/kutle.py:21–23 | – | K53 | – | K50 yan bulgusu: CoG z 5 mm kayabilir |
| F8 | Paralel eksen + simetrikleştirme | fizik/atalet.py:29–39 | A | Steiner teoremi | – | Kesin |
| F9 | Atalet zarfı `tr(I) ≤ 2mR²` (K74) | fizik/kontroller.py:39–48 | A | Kesin üst sınır | – | 20 gövde sınırın %10–19'unda |
| F10 | Asal üçgen eşitsizliği (K36) | fizik/kontroller.py:21–24 | A | Wensing ve ark. 2017 | – | Kesin |

### 3.3 Malzeme ve yoğunluk (`dronev/mesh/hat.py`)

| # | Parametre | Satır | Değer | Köken | Dayanak | Alternatif | Etki |
|---|---|---|---|---|---|---|---|
| M1 | `YOGUNLUK["karbon"]` | 128 | 1550 kg/m³ | tahmin | CFRP yarı izotropik laminat %55–60 lif: 1500–1600 | Ü (plaka/boru satıcı verisi), Ö (parça tartımı/hacim) | Atalet ölçeği beyan kütleye normalize edildiğinden toplamı değil **parçalar arası dağılımı** etkiler |
| M2 | `aluminyum` | 129 | 2700 | tahmin | 6061 2700, 7075 2810 | Ü | idem |
| M3 | `celik` | 130 | 7850 | beyan-benzeri | Karbon çeliği; paslanmaz 7900–8000 | – | Vidalar: X500'de 16 M3 vida CoG 8 mm kayık (K71) |
| M4 | `plastik` | 131 | 1100 | tahmin | ABS 1040, PA6 1140, PLA 1240 (±%10) | Ü (malzeme adı) | Plastik parçalı gövdede kol oranı |
| M5 | `plastik_cam_elyaf` | 132 | 1360 | beyan-benzeri | PA66-GF30 veri sayfaları 1350–1370 | – | F330/F550 kol oranı |
| M6 | `pcb` | 133 | 1850 | beyan-benzeri | FR-4 1800–1900 (bakır katmanı hariç) | Ö | F330/F550 plaka |
| M7 | `kaucuk`, `kopuk` | 134–135 | 1150, 150 | tahmin | NBR/silikon 1100–1250; EVA 100–300 (×3 aralık) | Ü | Küçük parçalar |
| M8 | Ad eşleşmezse **karbon** | 177 | – | V | "Şaselerin ana malzemesi" | C (CAD malzeme metadata'sı: STEP `MATERIAL`, glTF `material.name`) | Yanlış sınıf ×1.4–5 yerel yoğunluk hatası |
| M9 | Malzeme addan (`_ANAHTAR`, `_DESEN`) | 136–176 | – | sezgisel | K60 | C (STEP AP242 malzeme/yoğunluk özniteliği) | Sınıf hatası |
| M10 | `HACIM_KAPALI_MIN` | 180 | 0.9 | V | K53 | – | Hacim ataleti kapısı |
| M11 | `HACIM_OLCEK_ARALIGI` | 181 | 0.75–1.33 | V | K53: beyan/hesap tutarlılığı | – | Kapı; F330 ölçek 1.49 → reddediliyor (doğru) |
| M12 | `BORU_MIN_NARINLIK` | 580 | 3 | V | K63 | – | Boru iç boşluğu |
| M13 | Boru et kalınlığı | (K63) | veri yok | – | – | Ö (kumpas) | Tarot dolu boru modeli: hesap/beyan 0.69 → kapı dışı |

### 3.4 Eksik CAD/ölçü verisinin tamamlanması

**3.4.1 Ölçüden taslak (`dronev/kesif/taslak.py`)**

| # | Alan | Satır | Kural | Köken | Doğrulama (bu denetimde) | Alternatif | Etki |
|---|---|---|---|---|---|---|---|
| T1 | `bos_kutle_kg` | 33–36 | `1.35·D²·√(n/4)` (cam elyaf 1.6) | tahmin | 18 beyanlı gövde: ort. −%19, std %28, en kötü −%69 (EDU450). Regresyon `1.96·D^2.04`, log-std 0.39 (×/÷1.48); n terimi desteklenmiyor | Ö (tartı), Ü, D (yeni regresyon ±%48) | Tahmini gövdelerde itki oranı varyansının %42–73'ü |
| T2 | `kol_kutle_orani` | 104 | 0.6 plastik, aksi 0.45 | tahmin | §2 | §2.4 | I ±%2–24 |
| T3 | `max_pervane_inc` | 69–76 | K77: komşu motor mesafesi − 15 mm uç açıklığı (`sabitler.pervane_ust_siniri_inc`); bu denetim eski %80 kuralını beyanlarla karşılaştırdı: −2.5" … +3.5" | tahmin | Geometrik çakışma sınırı (üst sınır, önerilen pervane değil) | Ü | Seçim; pervane çakışma kontrolü geometriden ayrıca yapılır |
| T4 | `motor_vida_araligi_mm` | 16, 80–83 | D<0.55: 16/19, aksi 19/25 | tahmin | – | Ü, Ö | Seçim uyumu (fizik değil) |
| T5 | `mtow_kg` | 85–89 | `max(5.5·boş, boş+0.8)` | tahmin | 6 beyanla: −%20 … +%53 | Ü | MTOW kontrolü (S500 V2 Monte Carlo %32 kalıyor) |
| T6 | `carpisma_kutusu_m` yükseklik | 95 | `0.06 + 0.2·D` | tahmin | – | Ü (iniş takımı), C | Zemin teması; uçuş fiziğine etkisi yok |
| T7 | `govde_kutu_m` | 98, 109 | plaka `max(0.08, 0.25·D)`, yükseklik `min(0.08, 0.3·h)` | tahmin | – | Ü (plaka ölçüsü), C | Parametrik atalette: ±%30 → I %1–6 |
| T8 | `govde_yaricap_m` | 110 | `plaka/2·√2·0.6` | tahmin | – | Ü, C | Pervane–gövde çakışma kontrolü |
| T9 | `hardpointler.z` | 100 | 0.03 m | tahmin | – | C, Ö | CoG z, motor kolu momenti; I'ya etkisi küçük |
| T10 | `otopilot/batarya/payload` montaj | 116–118 | +0.035 / −0.04 / −0.6·h | tahmin | – | Ö, C | CoG z ±1–2 cm; Ixx batarya z'ye duyarlı (F6) |
| T11 | Düzen | 45 | n=4/6/8 → X | tahmin (n≠4) | K32 | Ü | Motor sırası/yön |

**3.4.2 CAD'den taslak (`dronev/mesh/cad_taslak.py`)**

| # | Parametre | Satır | Değer | Köken | Dayanak | Alternatif | Etki |
|---|---|---|---|---|---|---|---|
| C1 | `MERKEZ_ORANI` | 27 | 0.35·r | tahmin (K78 SABITLER) | Kol kökü sezgisi | C (bağlantı topolojisi: kol borusu ile plaka temas yüzeyi) | Kol oranı hesabına doğrudan girer; X500 0.356 bu eşiğe bağlı |
| C2 | `PLAKA_INCELIK`, `PLAKA_ALAN_ORANI` | 28–29 | 0.25, 0.5 | V | K64 ek | – | Orijin ve gövde kutusu |
| C3 | `GOVDE_PAYI_M` | 30 | 5 mm | V | Vida başları | – | Gövde kutusu |
| C4 | `KOL_KUTLE_ORANI_VARSAYILAN` | 33 | 0.45 | tahmin | §2 | §2.4 | §2 |
| C5 | Boş kütle beyan yoksa ρ·V | 197–203 | – | hesap←tahmin (K78) | Kapalı ≥%90 | Ö | Bağlantı elemanı eksikliği: F330'da −%33 |
| C6 | Hacim ataleti beyan kütleye ölçek | 207–214 | – | hesap←tahmin (K78) | K26/K53 | Ö (bifilar) | X500 Ixx varyansının %68'i (±%20 varsayımıyla) |
| C7 | `max_pervane_inc` (K77, `--pervane` beyanı yoksa), vida, MTOW | 224–242 | T3–T5 ile aynı | tahmin/beyan | – | Ü | – |
| C8 | `otopilot_montaj.boyut_m` | 254 | 0.06×0.06×0.03 | tahmin | S3 | – | ihmal |
| C9 | `MOTOR_KUME_M` | 77 | 3 cm | V | – | – | Motor parça kümeleme |

**3.4.3 Mesh hattı ve görsel (`dronev/mesh/`, `dronev/sdf/sablon.py`)**

| # | Parametre | Dosya:satır | Değer | Fiziğe etkisi |
|---|---|---|---|---|
| G1 | `KOL_TEPE_ORANI`, `UC_PENCERESI_M`, `KATMAN_M` … | mesh/motor_tespit.py:19–25 | geometrik eşikler | Hardpoint tespiti; X500 STEP'te ±1 mm (K64) |
| G2 | `ZEMIN_TABAN_M` | mesh/hat.py:253 | 2 cm | Zemin teması (K66) |
| G3 | `KABUK_UYUMSUZLUK` | mesh/hat.py:397 | 0.25 | Yalnız uyarı |
| G4 | `SADELESTIRME_TOLERANSI` | mesh/hat.py:474 | %1 köşegen | Görsel |
| G5 | `MOTOR_VARSAYILAN_M` | sdf/sablon.py:16 | 28×20 mm | Yalnız görsel |
| G6 | Pervane hatvesi `p = 0.45·D` | mesh/parametrik.py:96 | – | Yalnız görsel ("0.45" kol oranıyla ilgisiz) |

### 3.5 İtki, motor ve pervane (`dronev/katsayi.py`, `dronev/itki_kaynak/`)

| # | Parametre | Dosya:satır | Değer | Köken | Dayanak | Alternatif | Etki |
|---|---|---|---|---|---|---|---|
| P1 | `F = kf·ω²` orijinden | katsayi.py:31–36, 95 | – | hesap | Statik itkide C_T ≈ sabit (düşük Re etkisi hariç) | D: `F = a·ω² + b·ω` veya C_T(Re) | K37: alt dilim göreli yanlılık ±%10'u aşan tablolar uyarılı |
| P2 | `R2_ESIGI` | katsayi.py:18 | 0.98 | V | – | Artık denetimi (K37) | Kapı |
| P3 | `KAPSAM_MIN` | katsayi.py:19 | 1.4× | V | K34 | – | Kapı |
| P4 | `km` tork yoksa `kf·(C_P/C_T)·D/(2π)` | katsayi.py:107–110 | C_P/C_T 0.40/0.31/0.30 | tahmin | Q/T = (C_P/C_T)·D/2π kesin; oran UIUC+APC statik verisi (K35) | Ö (tork ölçümlü stand), Ü (APC PER3 tabloları) | Yaw yetkisi ve `momentConstant`; 46/62 kayıtta km tahmin |
| P5 | `omega_max` = tablodaki en yüksek devir | katsayi.py:113 | – | beyan | Tam gaz satırı | – | Tam gaz satırı yoksa itki oranı düşük tahmin |
| P6 | Tablo devri mekanik | K40 | `bilinmiyor` | – | **Bu denetimde kanıtlandı:** 60/60 tabloda rpm/(KV·V) 0.53–0.92 | – | Kutup çifti hatası (×36–49 kf) dışlandı; kalan belirsizlik takometre hassasiyeti (%1–2) |
| P7 | Zaman sabitleri | katsayi.py:117–118 | 12.5 ms yukarı, 25 ms aşağı | tahmin (62/62) | PX4 x500 SDF değerleri | Ö (ESC telemetrisiyle adım yanıtı), A (rotor ataleti / motor tork sabiti) | 22" pervanede gerçek τ 50–150 ms mertebesinde olabilir: kontrol bant genişliği iyimser |
| P8 | Pervane kütlesi `0.012·(D/10)^2.2·(kanat/2)` | itki_kaynak/tmotor.py:166–168 (sunnysky 189, hobbywing 93) | – | tahmin (61/62) | "Depodaki kayıtlarla aynı mertebe" | Ö (tartı), Ü (pervane sayfası) | S900/S1000 Ixx varyansının %22–32'si |
| P9 | ESC kütlesi `5 g + 0.8 g/A·I_max` | tmotor.py:171–173 (sunnysky 194, hobbywing 98) | – | tahmin (62/62) | Mertebe | Ö, Ü (ESC veri sayfası); 4'ü 1 arada ESC'de motor başına pay farklı | Kol oranıyla birlikte atalet varyansının ortak baskın kaynağı (F4) |
| P10 | Vida aralığı statordan | tmotor.py:158–163 | 16/19/25/30/35 mm | tahmin | Yaygın desenler | Ü | Seçim uyumu |
| P11 | `TAM_GAZ_TOLERANS` | tmotor.py:28 | 1.02 | V | τ·ω ≤ V·I (enerji korunumu) | – | Tutarsız tork sütunu elenir (doğru) |
| P12 | `MACH_SINIRI` | itki_kaynak/apc.py:20 | 0.6 | V | Sıkıştırılabilirlik | – | APC satır seçimi |

### 3.6 Gazebo/PX4 model parametreleri (`dronev/sdf/`, `sablonlar/`)

| # | Parametre | Dosya:satır | Değer | Köken | Dayanak | Alternatif | Etki |
|---|---|---|---|---|---|---|---|
| Z1 | `MMM_ROTOR_SURUKLEME` | sdf/motor_modeli.py:45 | 8.06428e-5 | tahmin (x500'den aktarma) | PX4 x500 SDF | D: pervane çapıyla ölçekleme yok; Ö: rüzgar tüneli/uçuş tanılama | Yatay hızda rotor sürüklemesi; hover'da etkisiz. **Bilinmeyen**: veri yok |
| Z2 | `MMM_YUVARLANMA_MOMENTI` | :46 | 1e-6 | tahmin | idem | idem | idem |
| Z3 | `PX4_EC_MIN_ORANI` | :48 | 0.15 | beyan (x500 parametresi) | SIM_GZ_EC_MIN/MAX | Ö (ESC en düşük kararlı devir) | THR_MDL_FAC hesabı (K38) |
| Z4 | LiftDrag `a0, cla, cda, alpha_stall` | :9–12 | iris değerleri | tahmin | ardupilot_gazebo iris örneği | Kalibrasyon kf'ye yapılıyor (alan) | Statik itki doğru; ileri uçuş aerodinamiği iris'e benzer varsayılıyor |
| Z5 | `CP_ORANI` | :13 | 0.66 | tahmin | iris 0.084/0.127 | A: kanat elemanı teorisinde itki merkezi ≈0.7–0.75R | kf kalibrasyonu ile telafi edilir |
| Z6 | `PID_P`, `PID_CMD_MAX` | :14–15 | 0.20, 2.5 | tahmin | iris | – | ArduPilot motor hız takibi |
| Z7 | Pervane ataleti dolu disk `m·r²/2` | sdf/sablon.py:75 | – | V | – | A: ince kanat `m·r²/3` (iki kanat, düzgün kütle) | Rotor link ataleti ×1.5 fazla; velocity motor tipinde motor dinamiğine etkisi zayıf, jiroskopik moment ×1.5 |
| Z8 | Rotor eklem sönümü | model.sdf.j2:151 | 0.004 | tahmin | x500 | – | Rotor serbest dönüşü |
| Z9 | IMU gürültüleri | model.sdf.j2:81–112 | PX4 varsayılanı | beyan | PX4 x500 | Ö (gerçek IMU Allan varyansı) | Kestirici; fizik değil |
| Z10 | `kalkis_z` +1 cm | sdf/sablon.py:112 | – | V | Zemin çakışmasını önler | – | Başlangıç |

### 3.7 Seçim ve kapı sezgileri

| # | Parametre | Dosya:satır | Değer | Not |
|---|---|---|---|---|
| K1 | Hedef itki oranı | orkestra.py:96 | 0.45 | Tasarım tercihi (kol oranıyla ilgisiz); hover %45 itki ≈ %67 devir |
| K2 | Köken cezaları | orkestra.py:92–93 | 0.1 / 0.02 | Sıralama sezgisi |
| K3 | `MTOW_ITKI_ORANI_MAX` | orkestra.py:72 | 0.70 | K58 |
| K4 | `MIN_PERVANE_ORANI` | sema/katalog.py:12 | 0.6 | K44 |

### 3.8 Batarya (`veri/bataryalar/`)

8/8 kayıtta `kapasite_mah`, `kutle_kg`, `boyut_m` tahmin ("yaygın LiPo paketlerinin mertebesi", ≈135 g/Ah·4S eşdeğeri).
Batarya, çoğu build'de en ağır tek bileşendir; itki oranı varyansının %29–62'si buradan. Alternatif: Ö (kullanılan
paketi tartmak), Ü (satıcı sayfası). `kapasite_mah`'ın `tahmin` etiketi anlamsal olarak yanlış (kapasite bir
tanım, tahmin değil); ürün kaydına bağlanınca `beyan` olmalı.

---

## 4. Belirsizlik yayılımı ve duyarlılık

Tam tablolar: `docs/arastirma/fiziksel-varsayim-denetimi/belirsizlik-sonuclari.md`.

### 4.1 Monte Carlo özeti (5.–95. yüzdelik)

| Grup | İtki oranı bandı | Kütle | Ixx / Izz | Kapı dışı |
|---|---|---|---|---|
| Beyan kütleli quad (F450, X500, Tarot 650) | ±%7 | ±%5–6 | ±%9–12 | %0 |
| Tahmini kütleli (Foxtech, ZD680, XS690, S500 V2) | ±%13–15 | ±%11–14 | ±%13–16 | S500 V2 %32 (MTOW) |
| Büyük gövdeler (S900, S1000) | ±%7–8 | ±%6 | ±%7–8 | %0 |
| Kapı sınırına yakın (F550 0.262, F330 0.298) | ±%8–9 | ±%7 | ±%10–11 | F550 %20 (hover alt sınırı), F330 %4 (MTOW) |

Yorum: Beyan verili gövdelerde bile itki oranı ±%7 belirsiz; bunun yarısı batarya ve ESC tahmininden geliyor ve
**ölçümle sıfıra yakın indirilebilir**. Kapı sonuçlarının "geçti/kaldı" olarak tek değerli raporlanması, sınıra yakın
gövdelerde (F550, S500 V2) yanıltıcıdır.

### 4.2 Baskın girdiler (birinci dereceden Sobol, gövde sayısı)

| Çıktı | 1. sırada en sık | 2. sırada en sık |
|---|---|---|
| İtki oranı | batarya kütlesi (10), kf (5), boş kütle (5) | kf (11), batarya (7) |
| Ixx | kol oranı (7), ESC kütlesi (5), boş kütle (3), batarya z (2), pervane (2), kayıttaki atalet (1) | ESC (7), kol oranı (6) |
| Izz | kol oranı (7), ESC kütlesi (6), boş kütle (3), pervane (3), kayıttaki atalet (1) | ESC (8), kol oranı (6) |

### 4.3 Kol oranı (0.30 → 0.65) tek başına

| Gövde | ΔIxx | ΔIzz | ΔCoG z |
|---|---:|---:|---:|
| Hexsoon EDU650 | +%22 | +%24 | +7.0 mm |
| ZD850, EDU450 | +%18 | +%18–19 | +4–5 mm |
| Tarot 650/680/XS690, ZD680, Q680 | +%13–15 | +%13–15 | +3–4 mm |
| F450 | +%6 | +%6 | +1.7 mm |
| S900, S1000 | +%2 | +%2 | +0.7 mm |

Kütle ve itki oranı değişmez. Büyük ve hafif gövdeli (EDU650: 1.6 kg şase, hafif itki) araçlarda etkili.

### 4.4 Kapatılan belirsizlik: devir dayanağı

Yük altındaki mekanik devir ideal boşta devri (KV·V) aşamaz. 60 ham tablonun hepsinde oran 0.53–0.92 (medyan 0.73);
elektriksel devir raporlanmış olsaydı oran kutup çifti sayısı (6–7) kadar büyük olurdu. Bu, K40'ın "devir 2 kat
hatalıysa kf 4 kat değişir" riskini kaba hata düzeyinde dışlar. Kalan belirsizlik takometre ve gerilim düşümü
kaynaklı birkaç yüzde. Öneri: `katsayi-denetim`'e bu kontrol eklenip `rpm_dayanagi` alanına `kv_tutarli` değeri
tanımlanması (şema değişikliği, onay bekliyor).

### 4.5 SITL'e etkisi

K50 ve K59 deneyleri: hover + dikey adım profili atalette %40 farka duyarsız; PX4 autotune %0.5 farkı ayırt ediyor.
Dolayısıyla atalet belirsizliği (±%10–16) bugünkü kabul uçuşunu (K47) etkilemez ama (a) rate kontrol kazançları,
(b) yatay manevra ve rüzgar tepkisi, (c) gerçek araca aktarılan PID değerleri üzerinde doğrudan etkilidir.
Kütle/itki oranı belirsizliği (±%7–15) hover gazını ve kontrol payını doğrudan değiştirir.

---

## 5. Matematiksel olarak giderilemeyen bilgi eksikleri

1. **Kütle dağılımı (yalnız toplam kütle + dış geometri):** tek değerli değil (§2.5). Sınırlar: `tr(I) ≤ 2mR²`,
   PSD ve asal üçgen eşitsizliği. Bu sınırlar Ixx'i ancak ×3–10 aralığına daraltır.
2. **Kapalı olmayan mesh'in hacmi/kütlesi:** tanımsız. Kabuk, voksel ve dolu kabuller farklı varsayımlardır; K50'de
   voksel yöntemi yakınsamadı.
3. **Rotor sürüklemesi ve yuvarlanma momenti (Z1, Z2):** statik itki tablosu ileri uçuş aerodinamiği hakkında
   bilgi taşımaz. Veri olmadan yalnız benzer araçtan aktarma yapılabilir.
4. **Motor zaman sabiti (P7):** itki tablosu durağan haldedir; dinamik yanıt ESC yazılımına (BLHeli/AM32 hızlanma
   sınırı) bağlıdır ve rotor ataletinden türetilemez.
5. **Üretici "toplam kütle" kapsamı:** ESC, iniş takımı, vida dahil olup olmadığı metinde yazmıyorsa çıkarılamaz
   (S1000 çift sayımı bunun örneği).
6. **Batarya paket kütlesi:** kapasite ve hücre sayısı aynı olan paketler markaya göre ±%15 farklıdır.

---

## 6. Analizin belirsizlik modeli (gerekçeler)

| Girdi | Aralık | Gerekçe |
|---|---|---|
| beyan | ±%5 | Üretici verisinin kapsam/tolerans belirsizliği; ölçüm değil |
| hesap (tahmin girdisiz) | ±%10 | Geometrik türetmeler; X500 dingil −%0.5, K71 B-rep hacim −%0.7, motor tespiti ±1 mm |
| tahmin (genel) | ±%30 | Mertebe kuralları |
| boş kütle tahmin | ±%40 | T1 regresyonunun log-std'si 0.39 |
| kol oranı tahmin | 0.30–0.65 | §2.3 verisi (0.36–0.74) ve 0.40 literatür değeri |
| kayıttaki atalet (hesap←tahmin) | ±%20 | K50 kabuk/parametrik ayrışması, yoğunluk tahmini |
| batarya kütlesi | ±%15 | Aynı kapasite/hücre paketlerin marka saçılımı |
| ESC | ±%50 | 4'ü 1 arada / tekli ve kablo kapsamı. Bu aralık geniştir; ESC'nin Sobol payı bu seçime duyarlıdır |
| batarya z | ±2 cm | Plaka üstü/altı montaj |
| kf (hesap) | ±%5 | Uydurma artıkları (K37) + stand belirsizliği |

Dağılımlar düzgün ve bağımsız alındı. Gerçekte boş kütle ile kol oranı, batarya kütlesi ile boyutu ilişkilidir;
bağımlılık eklemek bantları biraz genişletir, baskın girdi sıralamasını değiştirmez.

---

## 7. Doğruluk modları (Strict / Engineering / Prototype)

| | **Strict** | **Engineering** | **Prototype** |
|---|---|---|---|
| Amaç | Gerçek aracın sayısal ikizi, kontrolcü aktarımı | Tasarım karşılaştırması, belirsizlikli tahmin | Gazebo'da uçan model, hızlı deneme |
| Kritik alanlar¹ | Etkin köken `olculmus` veya `beyan` (hesap ancak girdileri beyan/ölçüm ise) | `tahmin` kabul, her biri aralıkla taşınır | Her köken kabul |
| Kapılar | Tek değerli kapı + tahmin varsa **üretim durur** | Monte Carlo: kapıyı geçme olasılığı ≥ %95, aksi halde durur; bantlar manifest'e yazılır | Bugünkü davranış: tek değerli kapı, tahmin uyarısı |
| Atalet | Ölçülmüş (bifilar/autotune) veya su geçirmez CAD + gerçek malzeme | Parametrik/hacim + aralık | Parametrik |
| Çıktı | SDF + kanıt zinciri | SDF + belirsizlik raporu (`belirsizlik-sonuclari` biçimi) | SDF |
| Bugünkü katalogla | **Hiçbir build geçmez** (batarya, ESC, zaman sabiti tahmin) | 20 gövde; F550 ve S500 V2 kalır (%20 ve %32) | 20 gövde geçer |

¹ Kritik alanlar: `bos_kutle_kg`, `kol_kutle_orani` (atalet kayıtta yoksa), `atalet_3x3`, batarya `kutle_kg`,
itki `kf`, `km`, `omega_max_rad_s`, `motor_kutle_kg`, `pervane_kutle_kg`, `esc_kutle_kg`. Zaman sabitleri Strict'te
"bilinmeyen" olarak açıkça raporlanır ve PX4 varsayılanı kullanıldığı yazılır (veri olmadan çözümü yok, §5.4).

### 7.1 Uygulama (K79)

- `DroneBuild.dogruluk_modu` (isteğe bağlı; yoksa prototype) ve `dronev fizik|uret|olustur --dogruluk <mod>`.
  `olustur` adayları prototype ile sıralar, seçilen build kendi modunda kapıdan geçer.
- `dronev/fizik/dogruluk.py`: **strict** → `dogruluk_strict` kontrolü (kritik alanların K78 etkin kökeni tahmin
  olamaz; aviyonik ve motor zaman sabiti için ayrıca uyarı). **engineering** → `dogruluk_engineering` kontrolü:
  `dronev/fizik/belirsizlik.py` Monte Carlo (n=400, sabit tohum, ≈0.2 s) ile bütün kapıları geçme olasılığı ≥ 0.95;
  mesaj itki oranı ve Ixx bantlarını verir. **prototype** → ek kontrol yok, sonuç birebir eski.
- Monte Carlo modeli `araclar/belirsizlik_analizi.py`'den `dronev/fizik/belirsizlik.py`'ye taşındı (betik onu
  kullanıyor). Kayıt başına `belirsizlik` aralığı alanı henüz yok; §6 sınıf varsayılanları kullanılıyor.
- Bugünkü katalogla: strict hiçbir gövdede geçmiyor; engineering F450, X500, S900, S1000'de P = 1.00, F550'de 0.83.

---

## 8. Köken mekanizmasının geliştirilmesi (K78, bu PR'da uygulandı)

**Sorun:** `hesap` etiketi, girdisi tahmin olan türetmeleri (yoğunluk tablosundan atalet, 0.35 eşiğiyle kol oranı)
beyan girdili geometriyle aynı sınıfa koyuyordu. Köken özeti 134 `hesap` alanını "güvenilir türetme" gibi
gösteriyordu.

**Çözüm (geri uyumlu, sayısal sonucu değiştirmez):**
- `Sase` ve `ItkiCifti` kayıtlarına isteğe bağlı `dayanak: {alan: [belirteç, ...]}`. Belirteçler `alan:<ad>`
  (aynı kaydın alanı, zincir izlenir), `sabit:<AD>` (`dronev/sema/dayanak.py` `SABITLER` tablosu, kökeni ve
  gerekçesiyle) ve `varsayim:<ad>` (her zaman tahmin).
- **Etkin köken:** `hesap` alanının etkin kökeni girdilerinin en zayıfıdır (olculmus < beyan < hesap < tahmin).
  Dosyadaki etiket değişmez. `Sase.etkin_koken_of(alan)`, `tahmin_girdili_alanlar`.
- Doğrulama: bilinmeyen sabit, bozuk belirteç, kökeni olmayan alana dayanak ve döngü şema hatasıdır.
- `cad_taslak` artık `bos_kutle_kg` (yoğunluktan), `kol_kutle_orani` ve `atalet_3x3/atalet_cog_m` için dayanağı yazar;
  `dronev mesh` atalet önerisi dayanağı da önerir.
- `fizik_hesapla` uyarısı: "şase 'holybro_x500_v2' tahmin girdili hesap alanları: atalet_3x3 ← sabit:YOGUNLUK; …".
- `dronev koken-ozeti`: `hesap←tahmin` sütunu ve toplamı.
- Veri: X500 V2 ve F550 atalet/CoG dayanağı eklendi; S1000/S900 türetilmiş `bos_kutle_kg` ve `kol_kutle_orani`
  `beyan` → `hesap` (K42 tanımı: beyan yalnız birim dönüşümü).
- Testler: `tests/test_dayanak.py` (zincir, sabit, varsayım, geçersiz biçimler, döngü, katalog, fizik uyarısı).

**Bilinçli olarak yapılmayan:** itki kayıtlarının `kf`'sine "devir dayanağı bilinmiyor" girdisi eklemek denendi ve
geri alındı: §4.4'teki KV sınırı kanıtı bu riski kaba hata düzeyinde dışlıyor; her build'e anlamsız uyarı eklerdi.

---

## 9. Bulunan hatalar ve tutarsızlıklar

| # | Bulgu | Yer | Etki | Öneri |
|---|---|---|---|---|
| 9.1 | **Düzeltildi (K79).** **S1000/S900 ESC çift sayımı:** boş kütle "ESC ve iniş takımı dahil" türetilmiş, itki çifti `esc_kutle_kg`'yi motor başına tekrar ekliyor | veri/saseler/dji_s1000.json, dji_s900.json `kaynak`; fizik/kutle.py:51 | Kayıttaki ESC tahminiyle S1000 +0.19 kg (tam aracın %4), S900 +0.10 kg (%2); itki oranı aynı oranda yüksek | `Sase.esc_bos_kutlede: true` (yalnız bu iki kayıtta); fizik itki çiftinin ESC payını eklemez. S1000 5.100 → 4.908 kg, itki oranı 0.328 → 0.313; S900 4.638 → 4.542 kg, 0.440 → 0.431. Seçim aynı kaldı. VM'deki iki SITL modeli eski kütleyle kurulu: yeniden kurulup uçurulmalı |
| 9.2 | S1000/S900 türetilmiş alanlar `beyan` etiketliydi | aynı | Köken özeti yanıltıcı | **Düzeltildi** (K78) |
| 9.3 | PA66-GF kollu gövdeler "cam_elyaf" eşleşiyor, kol oranı 0.45 kalıyor | kesif/olcu.py:225–229, kesif/taslak.py:104 | F330/F550 parametrik atalet −%4–6 | Kalıp plastik kol sınıfı (plastik + cam_elyaf) → 0.62 |
| 9.4 | Boş kütle kuralı tek gövdeye ayarlı, ort. −%19 | kesif/taslak.py:33–36 | Tahmini gövdelerde itki oranı düşük, MTOW tahmini de düşük | `1.96·D^2.04` (n=18) + ×/÷1.48 bant; kaynak kapsamı (ESC/iniş takımı) ayrı tutulmalı |
| 9.5 | Pervane ataleti dolu disk | sdf/sablon.py:75 | Rotor ataleti ×1.5 | `m·r²/3` (ince kanat) veya ölçüm; motor çanı ayrıca eklenebilir |
| 9.6 | ESC her zaman hardpoint'te | fizik/kutle.py | I +%7–13 fazla (ESC kol ortasındaysa) | K79: `Sase.esc_konumu: hardpoint|kol_ortasi|govde` seçimlik alanı eklendi, varsayılan hardpoint (değer değişmedi); ölçüm/fotoğraf gelince kayda yazılır |
| 9.7 | Batarya `kapasite_mah` tahmin etiketli | veri/bataryalar/*.json | Anlamsal | Kapasite tanımdır; kütle/boyut tahmin kalabilir |
| 9.8 | Zaman sabitleri tüm motorlara x500 değeri | katsayi.py:117–118 | Büyük pervanede kontrol bant genişliği iyimser | Ölçüm (§10) |

9.1 ve 9.2 düzeltildi, 9.6 için seçimlik alan eklendi. Kalanlar (kol oranı sınıf değerleri, boş kütle regresyonu,
pervane ataleti) varsayılanı değiştireceğinden ölçüm verisi gelene kadar uygulanmadı.

---

## 10. Veri toplama önceliği (sercan için)

Sıralama: Monte Carlo'daki varyans payı × etkilenen gövde sayısı / ölçüm zorluğu.

| Öncelik | Ölçüm | Araç | Hangi belirsizliği kapatır | Beklenen kazanç |
|---|---|---|---|---|
| 1 | Kullanılan bataryanın kütlesi, boyutu, montaj yüksekliği | Tartı (±1 g), cetvel | İtki oranı varyansının %29–62'si; CoG z | İtki oranı bandı ±%7 → ±%4 |
| 2 | ESC kütlesi (kablolu) ve konumu (gövde / kol ortası / kol ucu) | Tartı, fotoğraf | 6 gövdede Izz varyansının en büyük payı (S₁ 0.42–0.86) | Çift sayım (9.1) çözümü; atalet bandı yarıya yakın |
| 3 | Boş şase kütlesi (tahmini 4 gövde: Foxtech Hover 1, ZD680, S500 V2, XS690) | Tartı | Bu gövdelerde itki oranı varyansının %42–73'ü | ±%14 → ±%6 |
| 4 | Tek kol kütlesi (sökülebiliyorsa) ve gövde plakaları | Tartı | Kol oranı (0.45 varsayımı); 7 gövdede Izz varyansının en büyük payı | §4.3: %2–24 atalet |
| 5 | Pervane kütlesi | Tartı | Büyük gövdelerde Ixx varyansının %22–32'si | – |
| 6 | Tam aracın Ixx, Iyy, Izz'si | Bifilar sarkaç (iki ip, kronometre/telefon IMU) | Bütün atalet varsayımları | Ölçülmüş atalet (Strict mod için gerekli) |
| 7 | Motor adım yanıtı (zaman sabiti) | Bidirectional DShot/ESC telemetrisi veya optik takometre | P7, bilinmeyen | Kontrol bant genişliği |
| 8 | Statik itki ve tork | İtki standı (yük hücresi + tork) | kf, km (46/62 km tahmin) | Yaw yetkisi |

Hangi gövde ve parçaların fiziksel olarak elinizde olduğunu bilirsem bu listeyi o gövdelere göre daraltırım. Ölçüm
sonuçları `olculmus` kökenle kayda girer; bifilar sarkaç için ölçüm formu ve hesap (`I = m·g·d²·T²/(16π²·L)`)
ayrı bir belge olarak hazırlanabilir.

---

## 11. Açık problemler ve sonraki adımlar

1. **Veriye bağlı bekleyenler:** kol oranı sınıf değerleri (§2.4), boş kütle regresyonu (9.4), gerçek ESC konumları
   (9.6), pervane ataleti (9.5), `rpm_dayanagi: kv_tutarli` (§4.4). S1000/S900 VM SITL'i yeni kütleyle tekrarlanmalı.
2. K78 dayanağı şimdilik yalnız CAD hattında ve elle 4 kayıtta. Keşif taslağı (`kesif/taslak.py`) kuralları zaten
   `tahmin` yazıyor; dayanak gerekmez. `dronev mesh` önerisini kayda geçirmek elle bir adım olarak kaldı.
3. `MERKEZ_ORANI` (0.35) duyarlılığı X500 STEP üzerinde ölçülmedi (STEP depo dışında, VM'de).
4. Monte Carlo bağımsız düzgün dağılım varsayıyor; korelasyonlu model (kütle–boyut) Engineering modda eklenmeli.
5. Rotor sürüklemesi ve motor zaman sabiti için veri kaynağı yok; uçuş verisinden tanılama (PX4 ULog) ileride
   değerlendirilebilir.

---

## 12. Kaynaklar

- Sizing Lab, *Frame selection* laboratuvarı: https://sizinglab.github.io/sizing_course/laboratories/Lab-package_delivery_UAV/6d-frame_selection.html
- A. G. Burela, P. B. Sujit, *Multi-Domain Physics-Based MDO of Multirotor UAVs: A Deterministic Framework for Discrete COTS Sizing*, arXiv:2607.22768 (2026): https://arxiv.org/abs/2607.22768
- M. R. Jardin, E. R. Mueller, *Optimized Measurements of Unmanned-Air-Vehicle Mass Moment of Inertia with a Bifilar Pendulum*, J. Aircraft 46(3), 2009.
- *Moment of Inertia Estimation Using a Bifilar Pendulum*, University of Minnesota: https://conservancy.umn.edu/items/93c40732-5e50-4c4b-97dd-23a7ab4c05c2
- P. M. Wensing, S. Kim, J.-J. E. Slotine, *Linear Matrix Inequalities for Physically Consistent Inertial Parameter Identification*, IEEE RA-L 2017 (K36).
- Depo içi: K3, K26, K35, K37, K40, K42, K50, K53, K58, K59, K63, K71, K74, K75 (`docs/kararlar.md`); UIUC ve APC
  pervane verisi (`docs/arastirma/itki/`); ctu-mrs/mrs_uav_gazebo_simulator F330/F550 parça mesh'leri (BSD-3).
