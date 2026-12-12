# Readytosky ZD680 (`readytosky_zd680`): gövde 3D model / çizim araştırması

Tarih: 2026-12-12 · Hardpoint kaynağı: **dingilden_turetildi** · cad_yok: **true**

Makine okunur kayıt: `veri/katalog/cad/readytosky_zd680.json`. Şase kaydı: `veri/saseler/readytosky_zd680.json`.

## Sonuç

CAD yok: parametrik. Rotorama'daki İngilizce kullanım kılavuzu okundu: ölçülü çizim yok, ama 680 mm çapraz, 15–17" pervane, 19–25 mm M3 motor delikleri, Ø20 mm kol, FC 30.5×30.5 mm teyit edildi.

Kütle: studiosport.fr 690 g diyor (tek bayi kaynağı; üretici kütle vermiyor). Kayda UYGULANMADI: 0.69 yazılınca iki test kırılıyor (test_orkestra::test_zd680_kutle_sorusu_bloklamaz kütlenin tahmini olmasını, test_zd680::test_olustur_urun_adindan_uctan_uca 0.60 kg ile seçilen itki çiftini bekliyor); kayıtta 0.60 tahmini kaldı.

## Bulunan kaynaklar ve lisans kararları

Karar `dronev/kesif/lisans.py` kurallarıyla verildi: yalnız CC0/CC-BY/CC-BY-SA/MIT/BSD/Apache tam gövde modeli kullanılabilir; GrabCAD, NC, Standard ve lisanssız kaynaklar en fazla ölçü referansıdır. Depoya hiçbir mesh/CAD dosyası girmedi.

| Kaynak | Biçim | Tam gövde | Lisans (sayfada yazan) | Karar | Erişim | Not |
|---|---|---|---|---|---|---|
| https://www.rotorama.com/assets/docs/a859c18f89a30ad85a1bbf23ec185e25/53559-1/manual-zd680-en.pdf | kullanım kılavuzu PDF (EN) | hayır | yok | olcu_referansi | WebFetch okundu; curl ile indirme engelli (rotorama.com ağ politikası) | Ölçülü çizim YOK: yalnız fotoğraf ve 1-7 numaralı parça şeması. Teknik veri tablosu okundu. |
| https://www.rotorama.com/product/readytosky-zd680 | ürün sayfası | hayır | yok | olcu_referansi | WebFetch okundu |  |
| https://www.studiosport.fr/chassis-quadcoptere-zd680-a16798.html | ürün sayfası | hayır | yok | olcu_referansi | WebFetch okundu | Kütle 690 g veren tek kaynak. |
| https://robocraze.com/products/zd680-680mm-carbon-fiber-fpv-quadcopter-frame-kit | ürün sayfası | hayır | yok | olcu_referansi | WebFetch okundu | Ek ölçü yok. |

### Taranan yerler

| Yer | Sorgu | Sonuç |
|---|---|---|
| GrabCAD | https://grabcad.com/library?query=zd680 | erisilemedi: 403 (curl ve WebFetch) |
| Thingiverse | https://www.thingiverse.com/search?q=zd680&type=things | erisilemedi: 403; site filtreli web aramasında bu şasenin gövde modeli çıkmadı |
| Printables | https://www.printables.com/search/models?q=zd680 | sayfa JS ile yükleniyor (WebFetch 'No items found', doğrulanamadı); site filtreli web araması |
| Cults3D | https://cults3d.com/en/search?q=zd680 | erisilemedi: WebFetch client_error, curl engelli |
| Gazebo Fuel API | https://fuel.gazebosim.org/1.0/models?q=zd680 | 0 sonuç |
| GitHub arama API | https://api.github.com/search/repositories?q=zd680 | arama çalıştı; depo ağacı ve github.com HTML bu oturumda 403 (yalnız raw.githubusercontent.com açık) |
| PX4-gazebo-models / ArduPilot SITL_Models / AircraftVerse | https://github.com/PX4/PX4-gazebo-models | bu ürüne ait model yok (PX4 depoda yalnız x500 ailesi vb.; AircraftVerse tasarım-arama üretimi, ticari şase içermez) |

## Hardpoint ve ölçü tablosu

Eksenler ENU (+X ileri, +Y sol, +Z yukarı), metre; orijin gövde merkezi. Motor sırası ve CW/CCW ArduPilot düzeni (`dronev/sabitler.py` DUZENLER). Motor xy değerleri çapraz motor mesafesinden geometrik olarak türetildi ("dingilden_turetildi"); hiçbiri CAD'den ölçülmedi. z = 0.03 m hiçbir kaynakta yok (tahmini).

| Alan | Değer | Birim | Yöntem | Kaynak |
|---|---|---|---|---|
| dingil | 680 | mm | kılavuz teknik veri: çapraz motor mesafesi 680 mm | https://www.rotorama.com/assets/docs/a859c18f89a30ad85a1bbf23ec185e25/53559-1/manual-zd680-en.pdf |
| bos_kutle_kg | 0.69 | kg | sayfa metni: "690 grammes" (tek bayi kaynağı; üretici kütle vermiyor) — KAYDA UYGULANMADI: kayıtta 0.60 tahmini kaldı; tests/test_orkestra.py::test_zd680_kutle_sorusu_bloklamaz kütlenin tahmini olmasını, tests/test_zd680.py::test_olustur_urun_adindan_uctan_uca 0.60 kg ile seçilen itki çiftini bekliyor. Test sahibinin kararı gerekli. | https://www.studiosport.fr/chassis-quadcoptere-zd680-a16798.html |
| max_pervane_inc | 17 | inc | kılavuz: 15–17" (max 17"), önerilen 15" | https://www.rotorama.com/assets/docs/a859c18f89a30ad85a1bbf23ec185e25/53559-1/manual-zd680-en.pdf |
| motor_vida_araligi_mm | [19, 25] | mm | kılavuz: motor delikleri 19–25 mm, M3 | https://www.rotorama.com/assets/docs/a859c18f89a30ad85a1bbf23ec185e25/53559-1/manual-zd680-en.pdf |
| mtow_kg | bulunamadı |  | bulunamadi |  |
| hardpoint_z | bulunamadı |  | bulunamadi — motor montaj yüzeyi yüksekliği hiçbir kaynakta yok; kayıttaki z=0.03 m tahmini kalır |  |
| otopilot_montaj | bulunamadı |  | bulunamadi — otopilot/batarya montaj merkezi hiçbir kaynakta ölçülü verilmiyor; yalnız FC delik deseni 30.5×30.5 mm M3 (kılavuz) |  |
| batarya_montaj | bulunamadı |  | bulunamadi — otopilot/batarya montaj merkezi hiçbir kaynakta ölçülü verilmiyor |  |
| kol_boru_capi | 20 | mm | kılavuz: Ø20 mm karbon kol | https://www.rotorama.com/assets/docs/a859c18f89a30ad85a1bbf23ec185e25/53559-1/manual-zd680-en.pdf |
| ust_plaka_kalinligi | 1.5 | mm | kılavuz | https://www.rotorama.com/assets/docs/a859c18f89a30ad85a1bbf23ec185e25/53559-1/manual-zd680-en.pdf |
| alt_plaka_kalinligi | 3 | mm | kılavuz | https://www.rotorama.com/assets/docs/a859c18f89a30ad85a1bbf23ec185e25/53559-1/manual-zd680-en.pdf |
| inis_takimi_yuksekligi | bulunamadı |  | bulunamadi — ZD680 için iniş takımı yüksekliği kaynaklarda yok |  |
| motor_1 | [0.2404, -0.2404, 0.03] (CCW) | m | dingilden_turetildi (ArduPilot quad_x açıları, dronev/sabitler.py DUZENLER; z tahmini) | https://www.rotorama.com/assets/docs/a859c18f89a30ad85a1bbf23ec185e25/53559-1/manual-zd680-en.pdf |
| motor_2 | [-0.2404, 0.2404, 0.03] (CCW) | m | dingilden_turetildi (ArduPilot quad_x açıları, dronev/sabitler.py DUZENLER; z tahmini) | https://www.rotorama.com/assets/docs/a859c18f89a30ad85a1bbf23ec185e25/53559-1/manual-zd680-en.pdf |
| motor_3 | [0.2404, 0.2404, 0.03] (CW) | m | dingilden_turetildi (ArduPilot quad_x açıları, dronev/sabitler.py DUZENLER; z tahmini) | https://www.rotorama.com/assets/docs/a859c18f89a30ad85a1bbf23ec185e25/53559-1/manual-zd680-en.pdf |
| motor_4 | [-0.2404, -0.2404, 0.03] (CW) | m | dingilden_turetildi (ArduPilot quad_x açıları, dronev/sabitler.py DUZENLER; z tahmini) | https://www.rotorama.com/assets/docs/a859c18f89a30ad85a1bbf23ec185e25/53559-1/manual-zd680-en.pdf |

## Erişilemeyen kaynaklar (sercan'ın makinesinde indirilecek/bakılacak)

- https://www.rotorama.com/assets/docs/a859c18f89a30ad85a1bbf23ec185e25/53559-1/manual-zd680-en.pdf — WebFetch okundu; curl ile indirme engelli (rotorama.com ağ politikası)
- GrabCAD: https://grabcad.com/library?query=zd680 — erisilemedi: 403 (curl ve WebFetch)
- Thingiverse: https://www.thingiverse.com/search?q=zd680&type=things — erisilemedi: 403; site filtreli web aramasında bu şasenin gövde modeli çıkmadı
- Printables: https://www.printables.com/search/models?q=zd680 — sayfa JS ile yükleniyor (WebFetch 'No items found', doğrulanamadı); site filtreli web araması
- Cults3D: https://cults3d.com/en/search?q=zd680 — erisilemedi: WebFetch client_error, curl engelli
- GitHub arama API: https://api.github.com/search/repositories?q=zd680 — arama çalıştı; depo ağacı ve github.com HTML bu oturumda 403 (yalnız raw.githubusercontent.com açık)
