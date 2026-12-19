# Readytosky ZD550 (`readytosky_zd550`): gövde 3D model / çizim araştırması

Tarih: 2026-12-12 · Hardpoint kaynağı: **dingilden_turetildi** · cad_yok: **true**

Makine okunur kayıt: `veri/katalog/cad/readytosky_zd550.json`. Şase kaydı: `veri/saseler/readytosky_zd550.json`.

## Sonuç

CAD yok: parametrik. Üretici/bayi sayfalarında ölçülü çizim yok; topluluk sitelerinde yalnız parça (iniş takımı bağlantısı, kamera tutucu) var ve lisansları belirsiz. GitHub'daki ZD550 depolarında model yok (URDF yalnız yol haritasında).

Motor delik aralığı hiçbir kaynakta yok (rcdrone sayfasındaki 16/19 mm motora ait).

## Bulunan kaynaklar ve lisans kararları

Karar `dronev/kesif/lisans.py` kurallarıyla verildi: yalnız CC0/CC-BY/CC-BY-SA/MIT/BSD/Apache tam gövde modeli kullanılabilir; GrabCAD, NC, Standard ve lisanssız kaynaklar en fazla ölçü referansıdır. Depoya hiçbir mesh/CAD dosyası girmedi.

| Kaynak | Biçim | Tam gövde | Lisans (sayfada yazan) | Karar | Erişim | Not |
|---|---|---|---|---|---|---|
| https://www.printables.com/model/914491-readytosky-zd550-landing-gear-mount | STL (+PDF) | hayır | sayfada belirli lisans yok (yalnız Printables genel koşulları bağlantısı) | uygun_degil | yalnız sayfa okundu (WebFetch) | Parça: iniş takımı bağlantısı (Yuri Rage). Tek ölçü: stok iniş takımı borusu Ø16 mm. Gövde modeli değil; lisans belirsiz. |
| https://cults3d.com/en/3d-model/game/droneframe-zd550-moving-fpv-camera-mount | STL | hayır | okunamadı | uygun_degil | erisilemedi (WebFetch client_error) | Parça: FPV kamera tutucu. Gövde modeli değil. |
| https://github.com/5i5j/zd550-jetson-uav | depo (URDF/xacro planlı) | hayır | README: "MIT — see LICENSE"; LICENSE dosyası boş, GitHub NOASSERTION | uygun_degil | README raw okundu; depo ağacı 403 | README yol haritasında "[ ] ZD550 URDF model" işaretsiz: model henüz yok. Lisans dosyası boş olduğundan belirsiz. |
| https://github.com/mohamme-Mechatronics/Search-and-Rescue-Drone-ZD550-Frame | SolidWorks Simulation (dosya listesi görülemedi) | bilinmiyor | depoda lisans yok (GitHub None) | uygun_degil | README raw okundu; depo ağacı 403 | Gerilme analizi projesi; ZD550 tabanlı kendi tasarımı olabilir, CAD varsa da lisanssız → en fazla ölçü referansı. Ağaç listesi sercan makinesinde kontrol edilmeli. |
| https://rcdrone.top/products/zd550-zd680-kit | ürün sayfası (görseller hash adlı .webp) | hayır | yok | olcu_referansi | WebFetch okundu | Ölçülü çizim yok; metin ölçüleri alındı. |
| https://manuals.plus/asin/B08L36D9FR | kurulum kılavuzu metni | hayır | yok | olcu_referansi | WebFetch okundu (önbellek kopyası) | Ölçülü çizim yok; M3x8 motor vidası, ürün kütlesi 1.76 lb (paketli) bilgisi. |

### Taranan yerler

| Yer | Sorgu | Sonuç |
|---|---|---|
| GrabCAD | https://grabcad.com/library?query=zd550 | erisilemedi: 403 (curl ve WebFetch) |
| Thingiverse | https://www.thingiverse.com/search?q=zd550&type=things | erisilemedi: 403; site filtreli web aramasında bu şasenin gövde modeli çıkmadı |
| Printables | https://www.printables.com/search/models?q=zd550 | sayfa JS ile yükleniyor (WebFetch 'No items found', doğrulanamadı); site filtreli web araması |
| Cults3D | https://cults3d.com/en/search?q=zd550 | erisilemedi: WebFetch client_error, curl engelli |
| Gazebo Fuel API | https://fuel.gazebosim.org/1.0/models?q=zd550 | 0 sonuç |
| GitHub arama API | https://api.github.com/search/repositories?q=zd550 | arama çalıştı; depo ağacı ve github.com HTML bu oturumda 403 (yalnız raw.githubusercontent.com açık) |
| PX4-gazebo-models / ArduPilot SITL_Models / AircraftVerse | https://github.com/PX4/PX4-gazebo-models | bu ürüne ait model yok (PX4 depoda yalnız x500 ailesi vb.; AircraftVerse tasarım-arama üretimi, ticari şase içermez) |

## Hardpoint ve ölçü tablosu

Eksenler ENU (+X ileri, +Y sol, +Z yukarı), metre; orijin gövde merkezi. Motor sırası ve CW/CCW ArduPilot düzeni (`dronev/sabitler.py` DUZENLER). Motor xy değerleri çapraz motor mesafesinden geometrik olarak türetildi ("dingilden_turetildi"); hiçbiri CAD'den ölçülmedi. z = 0.03 m hiçbir kaynakta yok (tahmini).

| Alan | Değer | Birim | Yöntem | Kaynak |
|---|---|---|---|---|
| dingil | 550 | mm | sayfa metni: "Diagonal wheelbase: 550mm" | https://rcdrone.top/products/zd550-zd680-kit |
| bos_kutle_kg | 0.63 | kg | sayfa metni: "Weight: 630 ±2 g" | https://rcdrone.top/products/zd550-zd680-kit |
| max_pervane_inc | 15 | inc | sayfa metni: "Prop: 12-15 inch CW CCW" (aralığın üstü) | https://rcdrone.top/products/zd550-zd680-kit |
| motor_vida_araligi_mm | bulunamadı |  | bulunamadi — ZD550 için motor delik aralığı hiçbir kaynakta yok (rcdrone sayfasındaki 16/19 mm motora ait). Kayıttaki [19,25] tahmini kalır. |  |
| mtow_kg | bulunamadı |  | bulunamadi |  |
| hardpoint_z | bulunamadı |  | bulunamadi — motor montaj yüzeyi yüksekliği hiçbir kaynakta yok; kayıttaki z=0.03 m tahmini kalır |  |
| otopilot_montaj | bulunamadı |  | bulunamadi — otopilot/batarya montaj merkezi hiçbir kaynakta ölçülü verilmiyor |  |
| batarya_montaj | bulunamadı |  | bulunamadi — otopilot/batarya montaj merkezi hiçbir kaynakta ölçülü verilmiyor |  |
| inis_takimi_yuksekligi | 260 | mm | sayfa metni: "Landing gear height: 260mm" | https://rcdrone.top/products/zd550-zd680-kit |
| ana_plaka_kalinligi | 1.5 | mm | sayfa metni: "thickness of the main board : 1.5mm" | https://rcdrone.top/products/zd550-zd680-kit |
| inis_takimi_boru_capi | 16 | mm | parça sayfası metni (stok borular Ø16 mm) | https://www.printables.com/model/914491-readytosky-zd550-landing-gear-mount |
| motor_1 | [0.1945, -0.1945, 0.03] (CCW) | m | dingilden_turetildi (ArduPilot quad_x açıları, dronev/sabitler.py DUZENLER; z tahmini) | https://rcdrone.top/products/zd550-zd680-kit ; https://www.desertcart.sg/products/372894574-zd550-folding-quadcopter-frame.md |
| motor_2 | [-0.1945, 0.1945, 0.03] (CCW) | m | dingilden_turetildi (ArduPilot quad_x açıları, dronev/sabitler.py DUZENLER; z tahmini) | https://rcdrone.top/products/zd550-zd680-kit ; https://www.desertcart.sg/products/372894574-zd550-folding-quadcopter-frame.md |
| motor_3 | [0.1945, 0.1945, 0.03] (CW) | m | dingilden_turetildi (ArduPilot quad_x açıları, dronev/sabitler.py DUZENLER; z tahmini) | https://rcdrone.top/products/zd550-zd680-kit ; https://www.desertcart.sg/products/372894574-zd550-folding-quadcopter-frame.md |
| motor_4 | [-0.1945, -0.1945, 0.03] (CW) | m | dingilden_turetildi (ArduPilot quad_x açıları, dronev/sabitler.py DUZENLER; z tahmini) | https://rcdrone.top/products/zd550-zd680-kit ; https://www.desertcart.sg/products/372894574-zd550-folding-quadcopter-frame.md |

## Erişilemeyen kaynaklar (sercan'ın makinesinde indirilecek/bakılacak)

- https://cults3d.com/en/3d-model/game/droneframe-zd550-moving-fpv-camera-mount — erisilemedi (WebFetch client_error)
- https://github.com/5i5j/zd550-jetson-uav — README raw okundu; depo ağacı 403
- https://github.com/mohamme-Mechatronics/Search-and-Rescue-Drone-ZD550-Frame — README raw okundu; depo ağacı 403
- GrabCAD: https://grabcad.com/library?query=zd550 — erisilemedi: 403 (curl ve WebFetch)
- Thingiverse: https://www.thingiverse.com/search?q=zd550&type=things — erisilemedi: 403; site filtreli web aramasında bu şasenin gövde modeli çıkmadı
- Printables: https://www.printables.com/search/models?q=zd550 — sayfa JS ile yükleniyor (WebFetch 'No items found', doğrulanamadı); site filtreli web araması
- Cults3D: https://cults3d.com/en/search?q=zd550 — erisilemedi: WebFetch client_error, curl engelli
- GitHub arama API: https://api.github.com/search/repositories?q=zd550 — arama çalıştı; depo ağacı ve github.com HTML bu oturumda 403 (yalnız raw.githubusercontent.com açık)
