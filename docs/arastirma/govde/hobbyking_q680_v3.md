# HobbyKing Q680 V3 (`hobbyking_q680_v3`): gövde 3D model / çizim araştırması

Tarih: 2026-12-12 · Hardpoint kaynağı: **dingilden_turetildi** · cad_yok: **true**

Makine okunur kayıt: `veri/katalog/cad/hobbyking_q680_v3.json`. Şase kaydı: `veri/saseler/hobbyking_q680_v3.json`.

## Sonuç

CAD yok: parametrik. HobbyKing sayfasında ürüne özel dosya/kılavuz görülmedi.

Sayfa yalnız "Width: 680mm" diyor; bunun çapraz motor mesafesi olduğu teyitsiz, bu yüzden hardpointler tahmini_alanlar'da kalır.

## Bulunan kaynaklar ve lisans kararları

Karar `dronev/kesif/lisans.py` kurallarıyla verildi: yalnız CC0/CC-BY/CC-BY-SA/MIT/BSD/Apache tam gövde modeli kullanılabilir; GrabCAD, NC, Standard ve lisanssız kaynaklar en fazla ölçü referansıdır. Depoya hiçbir mesh/CAD dosyası girmedi.

| Kaynak | Biçim | Tam gövde | Lisans (sayfada yazan) | Karar | Erişim | Not |
|---|---|---|---|---|---|---|
| https://hobbyking.com/en_us/q680-v3-glass-fiber-quadcopter-frame-680mm-integrated-pcb-version.html | ürün sayfası ("Files" sekmesinde ürüne özel dosya görülmedi) | hayır | yok | olcu_referansi | WebFetch okundu; curl engelli | Ölçülü çizim yok. |
| https://hobbyking.com/product-instruction-manuals.html | genel kılavuz dizini | hayır | yok | olcu_referansi | listelenmedi | Q680 V3 kılavuzu bulunamadı. |

### Taranan yerler

| Yer | Sorgu | Sonuç |
|---|---|---|
| GrabCAD | https://grabcad.com/library?query=q680 | erisilemedi: 403 (curl ve WebFetch) |
| Thingiverse | https://www.thingiverse.com/search?q=q680&type=things | erisilemedi: 403; site filtreli web aramasında bu şasenin gövde modeli çıkmadı |
| Printables | https://www.printables.com/search/models?q=q680 | sayfa JS ile yükleniyor (WebFetch 'No items found', doğrulanamadı); site filtreli web araması |
| Cults3D | https://cults3d.com/en/search?q=q680 | erisilemedi: WebFetch client_error, curl engelli |
| Gazebo Fuel API | https://fuel.gazebosim.org/1.0/models?q=q680 | 0 sonuç |
| GitHub arama API | https://api.github.com/search/repositories?q=q680 | arama çalıştı; depo ağacı ve github.com HTML bu oturumda 403 (yalnız raw.githubusercontent.com açık) |
| PX4-gazebo-models / ArduPilot SITL_Models / AircraftVerse | https://github.com/PX4/PX4-gazebo-models | bu ürüne ait model yok (PX4 depoda yalnız x500 ailesi vb.; AircraftVerse tasarım-arama üretimi, ticari şase içermez) |

## Hardpoint ve ölçü tablosu

Eksenler ENU (+X ileri, +Y sol, +Z yukarı), metre; orijin gövde merkezi. Motor sırası ve CW/CCW ArduPilot düzeni (`dronev/sabitler.py` DUZENLER). Motor xy değerleri çapraz motor mesafesinden geometrik olarak türetildi ("dingilden_turetildi"); hiçbiri CAD'den ölçülmedi. z = 0.03 m hiçbir kaynakta yok (tahmini).

| Alan | Değer | Birim | Yöntem | Kaynak |
|---|---|---|---|---|
| dingil | 680 | mm | sayfa metni yalnız "Width: 680mm"; çapraz motor mesafesi olduğu teyitsiz (ad ve sınıf geleneğinden) | https://hobbyking.com/en_us/q680-v3-glass-fiber-quadcopter-frame-680mm-integrated-pcb-version.html |
| bos_kutle_kg | 0.56 | kg | sayfa metni: "560g (Without electronics)" | https://hobbyking.com/en_us/q680-v3-glass-fiber-quadcopter-frame-680mm-integrated-pcb-version.html |
| max_pervane_inc | bulunamadı |  | bulunamadi — sayfada yok; kayıttaki 15 tahmini kalır |  |
| motor_vida_araligi_mm | [16, 19, 25] | mm | sayfa metni: "Motor Mount Bolt Holes: 16/19/25mm" | https://hobbyking.com/en_us/q680-v3-glass-fiber-quadcopter-frame-680mm-integrated-pcb-version.html |
| mtow_kg | bulunamadı |  | bulunamadi |  |
| hardpoint_z | bulunamadı |  | bulunamadi — motor montaj yüzeyi yüksekliği hiçbir kaynakta yok; kayıttaki z=0.03 m tahmini kalır |  |
| otopilot_montaj | bulunamadı |  | bulunamadi — otopilot/batarya montaj merkezi hiçbir kaynakta ölçülü verilmiyor |  |
| batarya_montaj | bulunamadı |  | bulunamadi — otopilot/batarya montaj merkezi hiçbir kaynakta ölçülü verilmiyor |  |
| yukseklik | 55 | mm | sayfa metni: "Height: 55mm" | https://hobbyking.com/en_us/q680-v3-glass-fiber-quadcopter-frame-680mm-integrated-pcb-version.html |
| motor_1 | [0.2404, -0.2404, 0.03] (CCW) | m | dingilden_turetildi (ArduPilot quad_x açıları, dronev/sabitler.py DUZENLER; z tahmini) | https://hobbyking.com/en_us/q680-v3-glass-fiber-quadcopter-frame-680mm-integrated-pcb-version.html |
| motor_2 | [-0.2404, 0.2404, 0.03] (CCW) | m | dingilden_turetildi (ArduPilot quad_x açıları, dronev/sabitler.py DUZENLER; z tahmini) | https://hobbyking.com/en_us/q680-v3-glass-fiber-quadcopter-frame-680mm-integrated-pcb-version.html |
| motor_3 | [0.2404, 0.2404, 0.03] (CW) | m | dingilden_turetildi (ArduPilot quad_x açıları, dronev/sabitler.py DUZENLER; z tahmini) | https://hobbyking.com/en_us/q680-v3-glass-fiber-quadcopter-frame-680mm-integrated-pcb-version.html |
| motor_4 | [-0.2404, -0.2404, 0.03] (CW) | m | dingilden_turetildi (ArduPilot quad_x açıları, dronev/sabitler.py DUZENLER; z tahmini) | https://hobbyking.com/en_us/q680-v3-glass-fiber-quadcopter-frame-680mm-integrated-pcb-version.html |

## Erişilemeyen kaynaklar (sercan'ın makinesinde indirilecek/bakılacak)

- https://hobbyking.com/en_us/q680-v3-glass-fiber-quadcopter-frame-680mm-integrated-pcb-version.html — WebFetch okundu; curl engelli
- GrabCAD: https://grabcad.com/library?query=q680 — erisilemedi: 403 (curl ve WebFetch)
- Thingiverse: https://www.thingiverse.com/search?q=q680&type=things — erisilemedi: 403; site filtreli web aramasında bu şasenin gövde modeli çıkmadı
- Printables: https://www.printables.com/search/models?q=q680 — sayfa JS ile yükleniyor (WebFetch 'No items found', doğrulanamadı); site filtreli web araması
- Cults3D: https://cults3d.com/en/search?q=q680 — erisilemedi: WebFetch client_error, curl engelli
- GitHub arama API: https://api.github.com/search/repositories?q=q680 — arama çalıştı; depo ağacı ve github.com HTML bu oturumda 403 (yalnız raw.githubusercontent.com açık)
