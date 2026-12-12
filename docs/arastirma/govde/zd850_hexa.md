# ZD850 katlanır hexacopter (`zd850_hexa`): gövde 3D model / çizim araştırması

Tarih: 2026-12-12 · Hardpoint kaynağı: **dingilden_turetildi** · cad_yok: **true**

Makine okunur kayıt: `veri/katalog/cad/zd850_hexa.json`. Şase kaydı: `veri/saseler/zd850_hexa.json`.

## Sonuç

CAD yok: parametrik. Ölçülü çizim yok; openelab wiki metni merkez plaka 245×180×~35 mm, kollar 5° yukarı, Ø20 mm kol, iniş takımı 350 mm veriyor.

Hexa X mi + mı belirtilmiyor (frame_duzeni tahmini kalır). Kol boyu verilmediği için 5° eğimden motor z'si türetilemedi.

## Bulunan kaynaklar ve lisans kararları

Karar `dronev/kesif/lisans.py` kurallarıyla verildi: yalnız CC0/CC-BY/CC-BY-SA/MIT/BSD/Apache tam gövde modeli kullanılabilir; GrabCAD, NC, Standard ve lisanssız kaynaklar en fazla ölçü referansıdır. Depoya hiçbir mesh/CAD dosyası girmedi.

| Kaynak | Biçim | Tam gövde | Lisans (sayfada yazan) | Karar | Erişim | Not |
|---|---|---|---|---|---|---|
| https://wiki.openelab.io/drone-fpv/zd850-850mm-compact-folding-hexacopter-drone-frame-kit-full-carbon-fiber | wiki sayfası | hayır | yok | olcu_referansi | WebFetch okundu (önceki tur metni veri/katalog/sayfalar) | Ölçülü çizim yok; metin: merkez plaka 245×180 mm, ~35 mm yükseklik, kol Ø20 mm, kollar 5° yukarı, tripod Ø16 mm 350 mm, tripod çubuğu 500 mm. |
| https://manuals.plus/asin/B08QZ83BXT | kılavuz metni | hayır | yok | olcu_referansi | önceki turda okundu |  |
| https://manuals.plus/ae/32654661799 | Readytosky ZD850 kılavuz sayfası | hayır | yok | olcu_referansi | erisilemedi (WebFetch client_error) |  |
| https://speedyfpv.com/products/zd850-850mm-compact-folding-hexacopter-drone-frame-kit-full-carbon-fiber | ürün sayfası | hayır | yok | olcu_referansi | önceki turda okundu |  |
| https://www.robozar.com/public/products/zd850-hexa-rotor-frame-for-drone | ürün sayfası | hayır | yok | olcu_referansi | önceki turda okundu |  |

### Taranan yerler

| Yer | Sorgu | Sonuç |
|---|---|---|
| GrabCAD | https://grabcad.com/library?query=zd850 | erisilemedi: 403 (curl ve WebFetch) |
| Thingiverse | https://www.thingiverse.com/search?q=zd850&type=things | erisilemedi: 403; site filtreli web aramasında bu şasenin gövde modeli çıkmadı |
| Printables | https://www.printables.com/search/models?q=zd850 | sayfa JS ile yükleniyor (WebFetch 'No items found', doğrulanamadı); site filtreli web araması |
| Cults3D | https://cults3d.com/en/search?q=zd850 | erisilemedi: WebFetch client_error, curl engelli |
| Gazebo Fuel API | https://fuel.gazebosim.org/1.0/models?q=zd850 | 0 sonuç |
| GitHub arama API | https://api.github.com/search/repositories?q=zd850 | arama çalıştı; depo ağacı ve github.com HTML bu oturumda 403 (yalnız raw.githubusercontent.com açık) |
| PX4-gazebo-models / ArduPilot SITL_Models / AircraftVerse | https://github.com/PX4/PX4-gazebo-models | bu ürüne ait model yok (PX4 depoda yalnız x500 ailesi vb.; AircraftVerse tasarım-arama üretimi, ticari şase içermez) |

## Hardpoint ve ölçü tablosu

Eksenler ENU (+X ileri, +Y sol, +Z yukarı), metre; orijin gövde merkezi. Motor sırası ve CW/CCW ArduPilot düzeni (`dronev/sabitler.py` DUZENLER). Motor xy değerleri çapraz motor mesafesinden geometrik olarak türetildi ("dingilden_turetildi"); hiçbiri CAD'den ölçülmedi. z = 0.03 m hiçbir kaynakta yok (tahmini).

| Alan | Değer | Birim | Yöntem | Kaynak |
|---|---|---|---|---|
| dingil | 850 | mm | sayfa metni: "850mm diagonally motor-to-motor" | https://wiki.openelab.io/drone-fpv/zd850-850mm-compact-folding-hexacopter-drone-frame-kit-full-carbon-fiber |
| bos_kutle_kg | 1.21 | kg | sayfa metni: "Approximately 1210g" | https://manuals.plus/asin/B08QZ83BXT |
| max_pervane_inc | 16 | inc | sayfa metni: "support up to 16 inch paddle" | https://wiki.openelab.io/drone-fpv/zd850-850mm-compact-folding-hexacopter-drone-frame-kit-full-carbon-fiber |
| motor_vida_araligi_mm | bulunamadı |  | bulunamadi — "8 holes motor mount" deniyor, aralık verilmiyor; kayıttaki [19,25] tahmini kalır |  |
| mtow_kg | bulunamadı |  | bulunamadi |  |
| hardpoint_z | bulunamadı |  | bulunamadi — motor montaj yüzeyi yüksekliği hiçbir kaynakta yok; kayıttaki z=0.03 m tahmini kalır; kollar 5° yukarı eğik (openelab) ama kol boyu verilmediği için z türetilemez |  |
| otopilot_montaj | bulunamadı |  | bulunamadi — otopilot/batarya montaj merkezi hiçbir kaynakta ölçülü verilmiyor |  |
| batarya_montaj | bulunamadı |  | bulunamadi — otopilot/batarya montaj merkezi hiçbir kaynakta ölçülü verilmiyor |  |
| merkez_plaka | [245, 180, 35] | mm | sayfa metni: "245mm*180mm", "middle height of about 35mm" | https://wiki.openelab.io/drone-fpv/zd850-850mm-compact-folding-hexacopter-drone-frame-kit-full-carbon-fiber |
| kol_egimi | 5 | derece | sayfa metni: "The arm is up 5°" | https://wiki.openelab.io/drone-fpv/zd850-850mm-compact-folding-hexacopter-drone-frame-kit-full-carbon-fiber |
| inis_takimi_yuksekligi | 350 | mm | sayfa metni | https://wiki.openelab.io/drone-fpv/zd850-850mm-compact-folding-hexacopter-drone-frame-kit-full-carbon-fiber |
| frame_duzeni | bulunamadı |  | bulunamadi — X mi + mı belirtilmiyor; merkez plakanın 245 uzun kenarının hangi eksende olduğu bilinmiyor. hexa_x tahmini kalır. |  |
| motor_1 | [0.0, -0.425, 0.03] (CW) | m | dingilden_turetildi (ArduPilot hexa_x açıları, dronev/sabitler.py DUZENLER; z tahmini) | https://wiki.openelab.io/drone-fpv/zd850-850mm-compact-folding-hexacopter-drone-frame-kit-full-carbon-fiber |
| motor_2 | [0.0, 0.425, 0.03] (CCW) | m | dingilden_turetildi (ArduPilot hexa_x açıları, dronev/sabitler.py DUZENLER; z tahmini) | https://wiki.openelab.io/drone-fpv/zd850-850mm-compact-folding-hexacopter-drone-frame-kit-full-carbon-fiber |
| motor_3 | [0.3681, 0.2125, 0.03] (CW) | m | dingilden_turetildi (ArduPilot hexa_x açıları, dronev/sabitler.py DUZENLER; z tahmini) | https://wiki.openelab.io/drone-fpv/zd850-850mm-compact-folding-hexacopter-drone-frame-kit-full-carbon-fiber |
| motor_4 | [-0.3681, -0.2125, 0.03] (CCW) | m | dingilden_turetildi (ArduPilot hexa_x açıları, dronev/sabitler.py DUZENLER; z tahmini) | https://wiki.openelab.io/drone-fpv/zd850-850mm-compact-folding-hexacopter-drone-frame-kit-full-carbon-fiber |
| motor_5 | [0.3681, -0.2125, 0.03] (CCW) | m | dingilden_turetildi (ArduPilot hexa_x açıları, dronev/sabitler.py DUZENLER; z tahmini) | https://wiki.openelab.io/drone-fpv/zd850-850mm-compact-folding-hexacopter-drone-frame-kit-full-carbon-fiber |
| motor_6 | [-0.3681, 0.2125, 0.03] (CW) | m | dingilden_turetildi (ArduPilot hexa_x açıları, dronev/sabitler.py DUZENLER; z tahmini) | https://wiki.openelab.io/drone-fpv/zd850-850mm-compact-folding-hexacopter-drone-frame-kit-full-carbon-fiber |

## Erişilemeyen kaynaklar (sercan'ın makinesinde indirilecek/bakılacak)

- https://manuals.plus/ae/32654661799 — erisilemedi (WebFetch client_error)
- GrabCAD: https://grabcad.com/library?query=zd850 — erisilemedi: 403 (curl ve WebFetch)
- Thingiverse: https://www.thingiverse.com/search?q=zd850&type=things — erisilemedi: 403; site filtreli web aramasında bu şasenin gövde modeli çıkmadı
- Printables: https://www.printables.com/search/models?q=zd850 — sayfa JS ile yükleniyor (WebFetch 'No items found', doğrulanamadı); site filtreli web araması
- Cults3D: https://cults3d.com/en/search?q=zd850 — erisilemedi: WebFetch client_error, curl engelli
- GitHub arama API: https://api.github.com/search/repositories?q=zd850 — arama çalıştı; depo ağacı ve github.com HTML bu oturumda 403 (yalnız raw.githubusercontent.com açık)
