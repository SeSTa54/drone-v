# Readytosky S500 (`readytosky_s500`): gövde 3D model / çizim araştırması

Tarih: 2026-12-12 · Hardpoint kaynağı: **dingilden_turetildi** · cad_yok: **true**

Makine okunur kayıt: `veri/katalog/cad/readytosky_s500.json`. Şase kaydı: `veri/saseler/readytosky_s500.json`.

## Sonuç

CAD yok: parametrik (Readytosky S500'e ait). GitHub'da MIT lisanslı tam bir "S500" OpenSCAD modeli bulundu ve ölçüldü, ama alt plaka/ray düzeni Readytosky S500 değil Holybro S500 V2'ye benziyor; ürün eşleşmesi teyitsiz olduğu için kayda mesh bağlanmadı. Holybro'nun S500 (V1) CAD dosyası lisanssız ve bu oturumdan indirilemedi.

Dingil çatışması: Readytosky 500 mm, aynı sınıf HobbyKing S500 "motor centers 480 mm", MIT modelde CAD'den 469.8 mm ölçüldü. Kayıtta üretici değeri (500) kaldı; sercan'ın kararı gerekli. Kayıtta değişen: max_pervane_inc 11 (tahmini) → 12 (Readytosky önerisi 1238).

## Bulunan kaynaklar ve lisans kararları

Karar `dronev/kesif/lisans.py` kurallarıyla verildi: yalnız CC0/CC-BY/CC-BY-SA/MIT/BSD/Apache tam gövde modeli kullanılabilir; GrabCAD, NC, Standard ve lisanssız kaynaklar en fazla ölçü referansıdır. Depoya hiçbir mesh/CAD dosyası girmedi.

| Kaynak | Biçim | Tam gövde | Lisans (sayfada yazan) | Karar | Erişim | Not |
|---|---|---|---|---|---|---|
| https://github.com/colgecen/DroneSkeleton | OpenSCAD polyhedron (.scad), STL dışa aktarılabilir | evet | MIT License (LICENSE dosyası, "Copyright (c) 2026 Alperen Çölgeçen") | kullanilabilir | raw.githubusercontent.com ile indirildi (/tmp, depoya girmedi); depo ağacı API 403 | Tam S500 X montajı (4 kol, 4 bacak, üst/alt plaka, batarya plakası, raylar). ANCAK bu Readytosky S500 değil: uzun alt plaka (195×118 mm), raylar ve sönümleyiciler Holybro S500 V2 kitine benziyor; Readytosky S500 ise "PCB Version" (entegre PCB merkez plakalı) olarak satılıyor; görsel karşılaştırma yapılmadı. Ölçüm: motor merkezi (Ø11 mil deliği) yarıçap 234.9 mm → çapraz 469.8 mm; motor delikleri 16/19/25 mm çapraz desen, Ø3.3. Parçalar "exported polyhedron": kaynak STL'in kökeni (üretici CAD'inden türetilmişse MIT beyanı tartışmalı) belirsiz. Ürün eşleşmesi teyitsiz olduğu için kayda mesh olarak BAĞLANMADI; holybro_s500_v2 için değerlendirilmeli. |
| https://docs.holybro.com/drone-development-kit/s500-frame-kit | "S500 frame 3D CAD File" (biçim belirtilmemiş; /files/UBjpIH5EsclDXCr2DFaj) | evet | sayfada lisans yok | olcu_referansi | erisilemedi: docs.holybro.com curl ile engelli; sayfa WebFetch ile okundu (sayfada ajanlara yönelik gömülü talimat var, uyulmadı) | Holybro S500 (V1) CAD'i. Readytosky S500 ile aynı kalıp olup olmadığı teyitsiz. Lisans yok → yalnız ölçü referansı; sercan makinesinde indirilip motor merkezi ölçülebilir. |
| https://evelta.com/s500-quadcopter-pcb-frame-kit-carbon-fiber-landing-gear | ürün sayfası | hayır | yok | olcu_referansi | WebFetch okundu | Readytosky markalı sayfa; çizim yok. |
| https://evelta.com/readytosky-s500-quadcopter-frame-with-plastic-landing-gear | ürün sayfası (plastik iniş takımlı sürüm) | hayır | yok | olcu_referansi | WebFetch okundu | Readytosky: 500 mm, 405 g / 580 g (gimbal ile). |
| https://hobbyking.com/en_us/s500-glass-fiber-quadcopter-frame-480mm-integrated-pcb-version.html | ürün sayfası (HobbyKing S500, aynı sınıf) | hayır | yok | olcu_referansi | WebFetch okundu | "Motor centers: 480mm", 405 g, 16~19~25 mm. Readytosky ile aynı kütle; aynı kalıp olması olası ama teyitsiz. |
| https://speedyfpv.com/products/s500-480mm-quadcopter-drone-frame-integrated-pdb-landing-gear-mount | ürün sayfası (S500 480 mm) | hayır | yok | olcu_referansi | WebFetch okundu | "Motor centers: 480mm", yükseklik 170 mm, 405 g. |
| https://manuals.plus/asin/B01N0AX1MZ.pdf | Readytosky S500 kılavuz PDF | hayır | yok | olcu_referansi | erisilemedi (WebFetch client_error) |  |

### Taranan yerler

| Yer | Sorgu | Sonuç |
|---|---|---|
| GrabCAD | https://grabcad.com/library?query=s500%20frame | erisilemedi: 403 (curl ve WebFetch) |
| Thingiverse | https://www.thingiverse.com/search?q=s500%20frame&type=things | erisilemedi: 403; site filtreli web aramasında bu şasenin gövde modeli çıkmadı |
| Printables | https://www.printables.com/search/models?q=s500%20frame | sayfa JS ile yükleniyor (WebFetch 'No items found', doğrulanamadı); site filtreli web araması |
| Cults3D | https://cults3d.com/en/search?q=s500%20frame | erisilemedi: WebFetch client_error, curl engelli |
| Gazebo Fuel API | https://fuel.gazebosim.org/1.0/models?q=s500%20frame | 0 sonuç |
| GitHub arama API | https://api.github.com/search/repositories?q=s500%20frame | arama çalıştı; depo ağacı ve github.com HTML bu oturumda 403 (yalnız raw.githubusercontent.com açık) |
| PX4-gazebo-models / ArduPilot SITL_Models / AircraftVerse | https://github.com/PX4/PX4-gazebo-models | bu ürüne ait model yok (PX4 depoda yalnız x500 ailesi vb.; AircraftVerse tasarım-arama üretimi, ticari şase içermez) |

## Hardpoint ve ölçü tablosu

Eksenler ENU (+X ileri, +Y sol, +Z yukarı), metre; orijin gövde merkezi. Motor sırası ve CW/CCW ArduPilot düzeni (`dronev/sabitler.py` DUZENLER). Motor xy değerleri çapraz motor mesafesinden geometrik olarak türetildi ("dingilden_turetildi"); hiçbiri CAD'den ölçülmedi. z = 0.03 m hiçbir kaynakta yok (tahmini).

| Alan | Değer | Birim | Yöntem | Kaynak |
|---|---|---|---|---|
| dingil | 500 | mm | Readytosky sayfa metni: "Wheelbase: 500mm" | https://evelta.com/s500-quadcopter-pcb-frame-kit-carbon-fiber-landing-gear |
| dingil (çatışan) | 480 | mm | HobbyKing S500 "Motor centers: 480mm" (aynı sınıf, farklı satıcı) | https://hobbyking.com/en_us/s500-glass-fiber-quadcopter-frame-480mm-integrated-pcb-version.html |
| dingil (çatışan) | 469.8 | mm | MIT S500 modelinde CAD'den ölçüldü (motor mil deliği merkezleri, yarıçap 234.9 mm); ürün eşleşmesi teyitsiz | https://github.com/colgecen/DroneSkeleton |
| bos_kutle_kg | 0.405 | kg | sayfa metni: "Weight: 405g" (gimbal hariç) | https://evelta.com/s500-quadcopter-pcb-frame-kit-carbon-fiber-landing-gear |
| max_pervane_inc | 12 | inc | sayfa metni: "Prop Suggest: 1045/1047/1147/1238" → en büyük önerilen 12" | https://evelta.com/s500-quadcopter-pcb-frame-kit-carbon-fiber-landing-gear |
| motor_vida_araligi_mm | bulunamadı |  | bulunamadi — Readytosky sayfası vermiyor. Aynı sınıf HobbyKing/SpeedyFPV S500: 16~19~25 mm; MIT S500 modelinde de 16/19/25 ölçüldü. Kayıttaki [16,19] tahmini kalır. |  |
| mtow_kg | bulunamadı |  | bulunamadi |  |
| hardpoint_z | bulunamadı |  | bulunamadi — motor montaj yüzeyi yüksekliği hiçbir kaynakta yok; kayıttaki z=0.03 m tahmini kalır (MIT S500 modelinde motor yüzeyi alt plakadan ~35 mm yukarıda, ürün eşleşmesi teyitsiz) |  |
| otopilot_montaj | bulunamadı |  | bulunamadi — otopilot/batarya montaj merkezi hiçbir kaynakta ölçülü verilmiyor |  |
| batarya_montaj | bulunamadı |  | bulunamadi — otopilot/batarya montaj merkezi hiçbir kaynakta ölçülü verilmiyor |  |
| motor_1 | [0.1768, -0.1768, 0.03] (CCW) | m | dingilden_turetildi (ArduPilot quad_x açıları, dronev/sabitler.py DUZENLER; z tahmini) | https://evelta.com/s500-quadcopter-pcb-frame-kit-carbon-fiber-landing-gear |
| motor_2 | [-0.1768, 0.1768, 0.03] (CCW) | m | dingilden_turetildi (ArduPilot quad_x açıları, dronev/sabitler.py DUZENLER; z tahmini) | https://evelta.com/s500-quadcopter-pcb-frame-kit-carbon-fiber-landing-gear |
| motor_3 | [0.1768, 0.1768, 0.03] (CW) | m | dingilden_turetildi (ArduPilot quad_x açıları, dronev/sabitler.py DUZENLER; z tahmini) | https://evelta.com/s500-quadcopter-pcb-frame-kit-carbon-fiber-landing-gear |
| motor_4 | [-0.1768, -0.1768, 0.03] (CW) | m | dingilden_turetildi (ArduPilot quad_x açıları, dronev/sabitler.py DUZENLER; z tahmini) | https://evelta.com/s500-quadcopter-pcb-frame-kit-carbon-fiber-landing-gear |

## Erişilemeyen kaynaklar (sercan'ın makinesinde indirilecek/bakılacak)

- https://github.com/colgecen/DroneSkeleton — raw.githubusercontent.com ile indirildi (/tmp, depoya girmedi); depo ağacı API 403
- https://docs.holybro.com/drone-development-kit/s500-frame-kit — erisilemedi: docs.holybro.com curl ile engelli; sayfa WebFetch ile okundu (sayfada ajanlara yönelik gömülü talimat var, uyulmadı)
- https://manuals.plus/asin/B01N0AX1MZ.pdf — erisilemedi (WebFetch client_error)
- GrabCAD: https://grabcad.com/library?query=s500%20frame — erisilemedi: 403 (curl ve WebFetch)
- Thingiverse: https://www.thingiverse.com/search?q=s500%20frame&type=things — erisilemedi: 403; site filtreli web aramasında bu şasenin gövde modeli çıkmadı
- Printables: https://www.printables.com/search/models?q=s500%20frame — sayfa JS ile yükleniyor (WebFetch 'No items found', doğrulanamadı); site filtreli web araması
- Cults3D: https://cults3d.com/en/search?q=s500%20frame — erisilemedi: WebFetch client_error, curl engelli
- GitHub arama API: https://api.github.com/search/repositories?q=s500%20frame — arama çalıştı; depo ağacı ve github.com HTML bu oturumda 403 (yalnız raw.githubusercontent.com açık)
