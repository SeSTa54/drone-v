# Foxtech Hover 1 (`foxtech_hover1`): gövde 3D model / çizim araştırması

Tarih: 2026-12-12 · Hardpoint kaynağı: **dingilden_turetildi** · cad_yok: **true**

Makine okunur kayıt: `veri/katalog/cad/foxtech_hover1.json`. Şase kaydı: `veri/saseler/foxtech_hover1.json`.

## Sonuç

CAD yok: parametrik. Foxtech sayfasında kılavuz/3D/çizim yok. Sketchfab'daki "hover 1" adlı model bu ürün olduğu teyit edilemedi ve lisanssız.

Hover 1 hazır uçak (RTF): 1.4 kg (batarya hariç) kalkış kütlesi motor/ESC/pervane dahil; çıplak şase kütlesi bulunamadı.

## Bulunan kaynaklar ve lisans kararları

Karar `dronev/kesif/lisans.py` kurallarıyla verildi: yalnız CC0/CC-BY/CC-BY-SA/MIT/BSD/Apache tam gövde modeli kullanılabilir; GrabCAD, NC, Standard ve lisanssız kaynaklar en fazla ölçü referansıdır. Depoya hiçbir mesh/CAD dosyası girmedi.

| Kaynak | Biçim | Tam gövde | Lisans (sayfada yazan) | Karar | Erişim | Not |
|---|---|---|---|---|---|---|
| https://store.foxtech.com/hover-1-quadcopter | ürün sayfası | hayır | yok | olcu_referansi | WebFetch okundu; curl engelli | İndirilebilir kılavuz/3D/çizim yok. |
| https://sketchfab.com/3d-models/hover-1-a604f51adefe47ed9f27146f7449d195 | Sketchfab modeli (164k üçgen, 2017) | bilinmiyor | sayfada lisans görünmüyor | uygun_degil | yalnız sayfa okundu; indirme seçeneği görünmüyor | Başlık yalnız "hover 1"; Foxtech Hover 1 olduğu teyit edilemedi. Lisans yok → kullanılmaz. |

### Taranan yerler

| Yer | Sorgu | Sonuç |
|---|---|---|
| GrabCAD | https://grabcad.com/library?query=foxtech%20hover%201 | erisilemedi: 403 (curl ve WebFetch) |
| Thingiverse | https://www.thingiverse.com/search?q=foxtech%20hover%201&type=things | erisilemedi: 403; site filtreli web aramasında bu şasenin gövde modeli çıkmadı |
| Printables | https://www.printables.com/search/models?q=foxtech%20hover%201 | sayfa JS ile yükleniyor (WebFetch 'No items found', doğrulanamadı); site filtreli web araması |
| Cults3D | https://cults3d.com/en/search?q=foxtech%20hover%201 | erisilemedi: WebFetch client_error, curl engelli |
| Gazebo Fuel API | https://fuel.gazebosim.org/1.0/models?q=foxtech%20hover%201 | 0 sonuç |
| GitHub arama API | https://api.github.com/search/repositories?q=foxtech%20hover%201 | arama çalıştı; depo ağacı ve github.com HTML bu oturumda 403 (yalnız raw.githubusercontent.com açık) |
| PX4-gazebo-models / ArduPilot SITL_Models / AircraftVerse | https://github.com/PX4/PX4-gazebo-models | bu ürüne ait model yok (PX4 depoda yalnız x500 ailesi vb.; AircraftVerse tasarım-arama üretimi, ticari şase içermez) |

## Hardpoint ve ölçü tablosu

Eksenler ENU (+X ileri, +Y sol, +Z yukarı), metre; orijin gövde merkezi. Motor sırası ve CW/CCW ArduPilot düzeni (`dronev/sabitler.py` DUZENLER). Motor xy değerleri çapraz motor mesafesinden geometrik olarak türetildi ("dingilden_turetildi"); hiçbiri CAD'den ölçülmedi. z = 0.03 m hiçbir kaynakta yok (tahmini).

| Alan | Değer | Birim | Yöntem | Kaynak |
|---|---|---|---|---|
| dingil | 610 | mm | sayfa metni: "Wheelbase 610 mm" | https://store.foxtech.com/hover-1-quadcopter |
| katlanmis_olcu | [285, 285, 175] | mm | sayfa metni: "Folding Size 285*285*175 mm" | https://store.foxtech.com/hover-1-quadcopter |
| bos_kutle_kg | bulunamadı |  | bulunamadi — yalnız "Take-off Weight 1.4 kg (battery excluded)" var: motor/ESC/pervane dahil hazır uçak kütlesi, çıplak şase değil. Kayıttaki 0.502 tahmini kalır. |  |
| max_pervane_inc | bulunamadı |  | bulunamadi — resmi üst sınır yok; kitle gelen pervane "Foxtech Supreme C/F Propeller (15x5.0) V2" / "1552 Folding Propeller". Kayıttaki 15 tahmini kalır. |  |
| motor_vida_araligi_mm | bulunamadı |  | bulunamadi — sayfada yok (motor T-Motor MN3508 KV380) |  |
| mtow_kg | bulunamadı |  | bulunamadi |  |
| hardpoint_z | bulunamadı |  | bulunamadi — motor montaj yüzeyi yüksekliği hiçbir kaynakta yok; kayıttaki z=0.03 m tahmini kalır |  |
| otopilot_montaj | bulunamadı |  | bulunamadi — otopilot/batarya montaj merkezi hiçbir kaynakta ölçülü verilmiyor |  |
| batarya_montaj | bulunamadı |  | bulunamadi — otopilot/batarya montaj merkezi hiçbir kaynakta ölçülü verilmiyor |  |
| motor_1 | [0.2157, -0.2157, 0.03] (CCW) | m | dingilden_turetildi (ArduPilot quad_x açıları, dronev/sabitler.py DUZENLER; z tahmini) | https://store.foxtech.com/hover-1-quadcopter |
| motor_2 | [-0.2157, 0.2157, 0.03] (CCW) | m | dingilden_turetildi (ArduPilot quad_x açıları, dronev/sabitler.py DUZENLER; z tahmini) | https://store.foxtech.com/hover-1-quadcopter |
| motor_3 | [0.2157, 0.2157, 0.03] (CW) | m | dingilden_turetildi (ArduPilot quad_x açıları, dronev/sabitler.py DUZENLER; z tahmini) | https://store.foxtech.com/hover-1-quadcopter |
| motor_4 | [-0.2157, -0.2157, 0.03] (CW) | m | dingilden_turetildi (ArduPilot quad_x açıları, dronev/sabitler.py DUZENLER; z tahmini) | https://store.foxtech.com/hover-1-quadcopter |

## Erişilemeyen kaynaklar (sercan'ın makinesinde indirilecek/bakılacak)

- https://store.foxtech.com/hover-1-quadcopter — WebFetch okundu; curl engelli
- GrabCAD: https://grabcad.com/library?query=foxtech%20hover%201 — erisilemedi: 403 (curl ve WebFetch)
- Thingiverse: https://www.thingiverse.com/search?q=foxtech%20hover%201&type=things — erisilemedi: 403; site filtreli web aramasında bu şasenin gövde modeli çıkmadı
- Printables: https://www.printables.com/search/models?q=foxtech%20hover%201 — sayfa JS ile yükleniyor (WebFetch 'No items found', doğrulanamadı); site filtreli web araması
- Cults3D: https://cults3d.com/en/search?q=foxtech%20hover%201 — erisilemedi: WebFetch client_error, curl engelli
- GitHub arama API: https://api.github.com/search/repositories?q=foxtech%20hover%201 — arama çalıştı; depo ağacı ve github.com HTML bu oturumda 403 (yalnız raw.githubusercontent.com açık)
