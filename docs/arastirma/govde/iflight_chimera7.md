# iFlight Chimera7 Pro V2 (`iflight_chimera7`): gövde 3D model / çizim araştırması

Tarih: 2026-12-12 · Hardpoint kaynağı: **dingilden_turetildi** · cad_yok: **true**

Makine okunur kayıt: `veri/katalog/cad/iflight_chimera7.json`. Şase kaydı: `veri/saseler/iflight_chimera7.json`.

## Sonuç

CAD yok: parametrik. iFlight ürün sayfası ve indirme merkezinde 3D/çizim yok. Topluluk modelleri yalnız parça ve lisansları uygun değil (Standard, CC BY-NC, belirsiz).

ÖNEMLİ: Rotorama yedek kol sayfası çerçevenin "deadcat" geometrili olduğunu söylüyor (ön/arka kollar farklı). Kayıttaki kare X motor konumları (327 mm çaprazdan) yalnız yaklaşık; hardpointler tahmini_alanlar'a eklendi. Kütle çatışması: iFlight 175 g (TPU hariç) / GetFPV 355 g ±5 g. Kayıtta değişen: max_pervane_inc kaynaklı oldu (7.5").

## Bulunan kaynaklar ve lisans kararları

Karar `dronev/kesif/lisans.py` kurallarıyla verildi: yalnız CC0/CC-BY/CC-BY-SA/MIT/BSD/Apache tam gövde modeli kullanılabilir; GrabCAD, NC, Standard ve lisanssız kaynaklar en fazla ölçü referansıdır. Depoya hiçbir mesh/CAD dosyası girmedi.

| Kaynak | Biçim | Tam gövde | Lisans (sayfada yazan) | Karar | Erişim | Not |
|---|---|---|---|---|---|---|
| https://www.iflight.com/en-chimera7-pro-hd-v2.html | ürün sayfası | hayır | yok | olcu_referansi | WebFetch okundu | İndirilebilir 3D/çizim yok. |
| https://www.iflight.com/technical-support | iFlight indirme merkezi | hayır | yok | olcu_referansi | WebFetch okundu | Chimera7 için bağlantı yok. |
| https://shop.iflight.com/Chimera7-Pro-V2-Frame-Kit-Pro1890 | ürün sayfası | hayır | yok | olcu_referansi | WebFetch okundu; curl engelli |  |
| https://www.getfpv.com/iflight-chimera7-pro-v2-7-5-lr-frame-kit.html | ürün sayfası (O4 sürümü) | hayır | yok | olcu_referansi | WebFetch okundu | Kütle 355 g ±5 g (TPU dahil olabilir). |
| https://www.rotorama.com/product/iflight-chimera-arms | yedek kol sayfası | hayır | yok | olcu_referansi | WebFetch okundu | "deadcat geometry", ön/arka kol çiftleri ayrı satılıyor, "V2 slightly longer arms". |
| https://raw.githubusercontent.com/ArduPilot/ardupilot/master/Tools/Frame_params/iflight-chimera7-4.2.param | ArduPilot frame parametre dosyası | hayır | GPL-3 (ArduPilot deposu; yalnız okundu) | uygun_degil | raw.githubusercontent.com ile okundu | FRAME_CLASS 1, FRAME_TYPE 12 (BetaFlightX motor sırası), MOT_THST_HOVER 0.12. Geometri vermiyor. |
| https://makerworld.com/models/1174457 | yan panel (parça) | hayır | "Standard Digital File License" (paylaşım/dağıtım yasak) | uygun_degil | yalnız sayfa okundu | Chimera 7/7 Pro (V1) yan paneli; tasarımcı "iFlight'ın orijinal STL'lerinden" başladığını yazıyor. |
| https://makerworld.com/models/1788381 | GPS tutucu (parça) | hayır | CC BY-NC 4.0 | uygun_degil | yalnız sayfa okundu |  |
| https://printables.com/model/215548-iflight-chimera-7-dji-sma-bardpole-bn880-gps | kuyruk tutucu (parça), STL | hayır | sayfada belirli lisans yok | uygun_degil | yalnız sayfa okundu |  |
| https://cults3d.com/:2295220 | bilinmiyor | bilinmiyor | okunamadı | uygun_degil | erisilemedi (client_error) |  |

### Taranan yerler

| Yer | Sorgu | Sonuç |
|---|---|---|
| GrabCAD | https://grabcad.com/library?query=chimera7 | erisilemedi: 403 (curl ve WebFetch) |
| Thingiverse | https://www.thingiverse.com/search?q=chimera7&type=things | erisilemedi: 403; site filtreli web aramasında bu şasenin gövde modeli çıkmadı |
| Printables | https://www.printables.com/search/models?q=chimera7 | sayfa JS ile yükleniyor (WebFetch 'No items found', doğrulanamadı); site filtreli web araması |
| Cults3D | https://cults3d.com/en/search?q=chimera7 | erisilemedi: WebFetch client_error, curl engelli |
| Gazebo Fuel API | https://fuel.gazebosim.org/1.0/models?q=chimera7 | 0 sonuç |
| GitHub arama API | https://api.github.com/search/repositories?q=chimera7 | arama çalıştı; depo ağacı ve github.com HTML bu oturumda 403 (yalnız raw.githubusercontent.com açık) |
| PX4-gazebo-models / ArduPilot SITL_Models / AircraftVerse | https://github.com/PX4/PX4-gazebo-models | bu ürüne ait model yok (PX4 depoda yalnız x500 ailesi vb.; AircraftVerse tasarım-arama üretimi, ticari şase içermez) |

## Hardpoint ve ölçü tablosu

Eksenler ENU (+X ileri, +Y sol, +Z yukarı), metre; orijin gövde merkezi. Motor sırası ve CW/CCW ArduPilot düzeni (`dronev/sabitler.py` DUZENLER). Motor xy değerleri çapraz motor mesafesinden geometrik olarak türetildi ("dingilden_turetildi"); hiçbiri CAD'den ölçülmedi. z = 0.03 m hiçbir kaynakta yok (tahmini).

| Alan | Değer | Birim | Yöntem | Kaynak |
|---|---|---|---|---|
| dingil | 327 | mm | sayfa metni: "Wheelbase: 327mm"; rotorama: "Diagonal motor distance: 327mm" | https://shop.iflight.com/Chimera7-Pro-V2-Frame-Kit-Pro1890 |
| geometri | deadcat | - | yedek kol sayfası: "deadcat geometry", ön ve arka kollar farklı. Kare X varsayımıyla türetilen motor konumları YAKLAŞIK; gerçek ön/arka açı ve yarıçaplar bulunamadı | https://www.rotorama.com/product/iflight-chimera-arms |
| cerceve_olcusu | [270, 199, 34] | mm | sayfa metni: "Frame Dimension: L270*W199*H34 mm" (dış ölçü, motor merkezi değil) | https://shop.iflight.com/Chimera7-Pro-V2-Frame-Kit-Pro1890 |
| bos_kutle_kg | 0.175 | kg | sayfa metni: "175grams (not including TPU parts)" | https://shop.iflight.com/Chimera7-Pro-V2-Frame-Kit-Pro1890 |
| bos_kutle_kg (çatışan) | 0.355 | kg | "Weight: 355g±5g" (O4 kiti, TPU dahil olabilir) | https://www.getfpv.com/iflight-chimera7-pro-v2-7-5-lr-frame-kit.html |
| max_pervane_inc | 7.5 | inc | sayfa metni: "Maximum propeller size: 7.5\"" | https://www.rotorama.com/product/iflight-chimera7-pro-v2 |
| motor_vida_araligi_mm | [16, 19] | mm | sayfa metni: "Motor Mounting: 16x16mm / 19*19mm Φ3mm" | https://www.getfpv.com/iflight-chimera7-pro-v2-7-5-lr-frame-kit.html |
| mtow_kg | bulunamadı |  | bulunamadi |  |
| hardpoint_z | bulunamadı |  | bulunamadi — motor montaj yüzeyi yüksekliği hiçbir kaynakta yok; kayıttaki z=0.03 m tahmini kalır |  |
| batarya_montaj | bulunamadı |  | bulunamadi — otopilot/batarya montaj merkezi hiçbir kaynakta ölçülü verilmiyor |  |
| otopilot_montaj | bulunamadı |  | bulunamadi — konum yok; yalnız "Flight Stack Mounting: 30*30/Φ3mm", "Max Flight Stack Height: 21mm" (getfpv) |  |
| motor_1 | [0.1156, -0.1156, 0.03] (CCW) | m | dingilden_turetildi (ArduPilot quad_x açıları, dronev/sabitler.py DUZENLER; z tahmini) | https://shop.iflight.com/Chimera7-Pro-V2-Frame-Kit-Pro1890 |
| motor_2 | [-0.1156, 0.1156, 0.03] (CCW) | m | dingilden_turetildi (ArduPilot quad_x açıları, dronev/sabitler.py DUZENLER; z tahmini) | https://shop.iflight.com/Chimera7-Pro-V2-Frame-Kit-Pro1890 |
| motor_3 | [0.1156, 0.1156, 0.03] (CW) | m | dingilden_turetildi (ArduPilot quad_x açıları, dronev/sabitler.py DUZENLER; z tahmini) | https://shop.iflight.com/Chimera7-Pro-V2-Frame-Kit-Pro1890 |
| motor_4 | [-0.1156, -0.1156, 0.03] (CW) | m | dingilden_turetildi (ArduPilot quad_x açıları, dronev/sabitler.py DUZENLER; z tahmini) | https://shop.iflight.com/Chimera7-Pro-V2-Frame-Kit-Pro1890 |

## Erişilemeyen kaynaklar (sercan'ın makinesinde indirilecek/bakılacak)

- https://shop.iflight.com/Chimera7-Pro-V2-Frame-Kit-Pro1890 — WebFetch okundu; curl engelli
- https://cults3d.com/:2295220 — erisilemedi (client_error)
- GrabCAD: https://grabcad.com/library?query=chimera7 — erisilemedi: 403 (curl ve WebFetch)
- Thingiverse: https://www.thingiverse.com/search?q=chimera7&type=things — erisilemedi: 403; site filtreli web aramasında bu şasenin gövde modeli çıkmadı
- Printables: https://www.printables.com/search/models?q=chimera7 — sayfa JS ile yükleniyor (WebFetch 'No items found', doğrulanamadı); site filtreli web araması
- Cults3D: https://cults3d.com/en/search?q=chimera7 — erisilemedi: WebFetch client_error, curl engelli
- GitHub arama API: https://api.github.com/search/repositories?q=chimera7 — arama çalıştı; depo ağacı ve github.com HTML bu oturumda 403 (yalnız raw.githubusercontent.com açık)
