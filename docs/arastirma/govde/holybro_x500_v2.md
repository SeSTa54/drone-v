# Gövde araştırması: Holybro X500 V2 (`holybro_x500_v2`)

Tarih: 2026-12-12 · Hardpoint kaynağı: **dingilden_turetildi** · CAD yok: **hayır** · Görsel: mesh

Ham veri: [`veri/katalog/cad/holybro_x500_v2.json`](../../../veri/katalog/cad/holybro_x500_v2.json). Kayıt: [`veri/saseler/holybro_x500_v2.json`](../../../veri/saseler/holybro_x500_v2.json).

## Özet

Kayıtlı PX4 x500 mesh'i (BSD-3) doğrulandı ve sha256 eklendi. `dronev mesh holybro_x500_v2`: hardpoint sapması **2.3 mm**, 216 303 → 14 166 üçgen (>10k uyarısı). XY Holybro dingilinden (500 mm) türetildi çünkü iki CAD kaynağı ters yönlerde ayrışıyor: PX4 model.sdf rotorları ±0.174 m (492 mm, %-1.6; mesh aslında NXP HoverGames gövdesi), MRS x500v2 mesh'i ±0.1812 m (512.6 mm, %+2.5). Holybro'nun kendi STEP dosyası (x500v2-frame.step) bu oturumdan indirilemedi; sercan'ın makinesinde ölçülmesi en yüksek öncelik. z = +12 mm MRS x500v2 mesh'inden (plaka arası 28 mm Holybro metniyle uyumlu).

Görsel: kayıtta `mesh` var (https://raw.githubusercontent.com/PX4/PX4-gazebo-models/main/models/x500_base/meshes/NXP-HGD-CF.dae, BSD-3-Clause).

## Bulunan kaynaklar ve lisans kararları

Lisans kararı `dronev/kesif/lisans.py` kurallarına göre: yalnız CC0/CC-BY/CC-BY-SA/MIT/BSD/Apache "kullanilabilir"; lisanssız, GrabCAD, NC, royalty-free/ücretli pazar modelleri ölçü referansı ya da uygun değil. İndirilen dosyalar yalnız /tmp'de açıldı; depoya mesh/CAD dosyası girmedi, yalnız ölçülen koordinatlar girdi. MIT/BSD depolarındaki mesh'lerin ilk kökeni çoğunlukla yazmıyor; lisans depo sahibinin beyanıdır.

| URL | Biçim | Tam gövde | Lisans (sayfada yazan) | Karar | Erişim | Not |
|---|---|---|---|---|---|---|
| https://raw.githubusercontent.com/PX4/PX4-gazebo-models/main/models/x500_base/meshes/NXP-HGD-CF.dae | DAE (m, Z_UP; 179 000 üçgen; NXP HoverGames gövdesi, motor tabanları ayrı) | evet | BSD 3-Clause License, Copyright (c) 2022, PX4 Autopilot for Drones (depo LICENSE); Fuel PX4/x500: CC BY 4.0 | kullanilabilir | indirildi (yalnız /tmp), sha256 7321861b113866996dfa79b403def5666d4b796810840d2c057c7b51fc315b0a | Kayıtta zaten mesh. Motor pad merkezleri ±0.174 m (mesh ölçümü; model.sdf rotor pozlarıyla aynı). Gerçek X500 V2 değil, aynı sınıf gövde. |
| https://raw.githubusercontent.com/PX4/PX4-gazebo-models/main/models/x500_base/model.sdf | SDF (x500_base) | hayır (parça/belge) | BSD-3 | kullanilabilir | indirildi | rotor_0 (0.174,-0.174,0.06) ccw, rotor_1 (-0.174,0.174) ccw, rotor_2 (0.174,0.174) cw, rotor_3 (-0.174,-0.174) cw = ArduPilot quad_x M1..M4; motor tabanı z 0.025, rotor z 0.06. |
| https://2367252986-files.gitbook.io/~/files/v0/b/gitbook-x-prod.appspot.com/o/spaces%2FLIgtGDAvVGkCKGOJb1bR%2Fuploads%2F8i7OGwxNrtr6nOP4BgQ0%2Fx500v2-frame.step?alt=media&token=c06776fd-bd31-40e5-aaa3-9fb56c6ccf5a | STEP (üreticinin çerçeve CAD'i, holybro.com "3D CAD File" bağlantısı) | evet | sayfada lisans yok | olcu_referansi | erişilemedi (gitbook files host bu oturumda 403) | Gerçek X500 V2 geometrisi; lisans belirsiz → yalnız ölçü. sercan indirip motor merkezi + z ölçmeli. |
| https://cdn.shopify.com/s/files/1/0604/5905/7341/files/Holybro_X500_V2_3D_Print.rar?v=1665561017 | RAR (3D baskı parçaları) | hayır (parça/belge) | sayfada lisans yok | olcu_referansi | erişilemedi (cdn.shopify.com 403) |  |
| https://docs.holybro.com/drone-development-kit/px4-development-kit-x500v2/download | GitBook dosya ekleri (3 adet, ad/biçim yok) | bilinmiyor | yok | olcu_referansi | erişilemedi (docs.holybro.com/files/... çözülmedi) |  |
| https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/master/models/mrs_robots_description/meshes/x500v2/ | STL/DAE parçalar (kol karbon/plastik, plakalar, motor) | hayır (parça/belge) | BSD 3-Clause License, Copyright (c) 2023, Multi-robot Systems (MRS) group at Czech Technical University in Prague (depo LICENSE; mesh için ayrı lisans/yazar notu yok) | kullanilabilir | indirildi (yalnız /tmp) | Parçalar mutlak konumda: plakalar 0–2 ve 30–32 mm, motor tabanı z 28 mm, motor merkezi (±181.2, ±181.2) mm. |
| https://github.com/ctu-mrs/3D_models | STEP (X500 aksesuarları: bacak, pil tutucu, uzatılmış motor yuvası) | hayır (parça/belge) | yok (depo lisanssız) | olcu_referansi | yalnız kod araması | Gövde değil. |
| https://fuel.gazebosim.org/1.0/models?q=x500 | Fuel (PX4/x500, x500_base ve kullanıcı kopyaları) | evet | CC BY 4.0 / CC0 (Fuel kaydı) | kullanilabilir | API okundu | PX4 deposuyla aynı mesh. |
| https://cdn.shopifycdn.net/s/files/1/0604/5905/7341/files/X500_V2_Assembly_Guide_en.pdf?v=1720853913 | Montaj kılavuzu PDF | hayır (parça/belge) | Holybro telifli | olcu_referansi | yalnız WebFetch ile okundu | Motor tabanı vidaları M2.5x12/M2.5x10; boyut tablosu yok. |
| https://grabcad.com/library?query=<ad> | STEP/SLDPRT/STL (kullanıcı modelleri) | bilinmiyor | GrabCAD (lisans yok; ticari kullanım tasarımcı izni ister) | olcu_referansi | erişilemedi (bu oturumda grabcad.com 403) | Arama sonuçlarında yalnız kullanıcı "likes" sayfaları çıktı; model sayfası okunamadı. |
| https://www.thingiverse.com/search?q=<ad> | STL | bilinmiyor | okunamadı | olcu_referansi | erişilemedi (403) |  |
| https://www.printables.com/search/models?q=<ad> | STL/3MF/STEP | bilinmiyor | okunamadı | olcu_referansi | erişilemedi (403; api.printables.com da 403) |  |

Ayrıca taranıp sonuç vermeyenler: Gazebo Fuel API (`fuel.gazebosim.org/1.0/models?q=`: f450, f330, f550, s900, s1000, s500, qav250, dji, flamewheel, hexa, octo, spreading → DJI/S500/QAV250 kaydı yok; yalnız PX4 x500 ailesi), GitHub depo ve kod araması (`<ad> extension:sdf|dae|stl|step|urdf`), Onshape public (arama sonucunda ilgili belge çıkmadı), AircraftVerse (tasarım-arama üretimi; ticari şase karşılığı yok, uygulanamaz), ArduPilot/PX4 belgeleri (ölçülü çizim yok).

## Hardpoint tablosu

Orijin: merkez gövdenin geometrik merkezi (yatayda plaka merkezi, düşeyde alt plakanın altı ile üst plakanın üstü arasındaki orta düzlem). Eksenler ENU (+X ileri, +Y sol, +Z yukarı). Hardpoint z = motor montaj yüzeyi (motor tabanının oturduğu yüzey; dronev/mesh/hat.py montaj_yuksekligi ile aynı anlam). Yönler ArduPilot düzenine göre (dronev/sabitler.py DUZENLER).

| Motor | x (m) | y (m) | z (m) | Yön |
|---|---|---|---|---|
| 1 | 0.1768 | -0.1768 | 0.012 | CCW |
| 2 | -0.1768 | 0.1768 | 0.012 | CCW |
| 3 | 0.1768 | 0.1768 | 0.012 | CW |
| 4 | -0.1768 | -0.1768 | 0.012 | CW |

XY yöntemi: **dingilden_turetildi**. Montaj noktaları: otopilot [0.0, 0.0, 0.016], batarya [0.0, 0.0, -0.016] (ikisi de `tahmini_alanlar`'da: ölçülen değer plaka yüzeyi, bileşen merkezi değil). Hâlâ tahmini alanlar: `batarya_montaj, kol_kutle_orani, mtow_kg, otopilot_montaj`.

## Ölçümler ve kaynakları

| Alan | Değer | Birim | Kaynak | Yöntem |
|---|---|---|---|---|
| dingil_mm | 500 | mm | https://holybro.com/products/x500-v2-kits | sayfa metni: "Wheelbase: 500mm" |
| dingil_mm_px4 | 492.1 | mm | https://raw.githubusercontent.com/PX4/PX4-gazebo-models/main/models/x500_base/model.sdf | SDF rotor pozları ±0.174 m (çapraz kontrol) |
| dingil_mm_mrs | 512.6 | mm | https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/master/models/mrs_robots_description/meshes/x500v2/motor_bottom_mesh_file.stl | CAD'den ölçüldü: motor tabanı çember merkezi ±0.1812 m (çapraz kontrol) |
| motor_xy_m | 0.1768 | m | https://holybro.com/products/x500-v2-kits | dingilden türetildi |
| motor_montaj_z_m | 0.012 | m | https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/master/models/mrs_robots_description/meshes/x500v2/ | CAD'den ölçüldü: motor tabanı 28 mm, plakalar 0–32 mm, orta düzlem 16 mm |
| pervane_duzlemi_z_m | 0.047 | m | https://raw.githubusercontent.com/PX4/PX4-gazebo-models/main/models/x500_base/model.sdf | PX4: rotor z 0.06, motor tabanı 0.025 → montajın 35 mm üstü (motor modeline bağlı) |
| motor_yonleri | M1 ön-sağ CCW, M2 arka-sol CCW, M3 ön-sol CW, M4 arka-sağ CW | - | https://raw.githubusercontent.com/PX4/PX4-gazebo-models/main/models/x500_base/model.sdf | PX4 rotor_0..3 = ArduPilot quad_x M1..M4 |
| govde_plaka_mm | 144x144x2 (üst/alt), plaka arası 28 | mm | https://holybro.com/products/x500-v2-kits | sayfa metni |
| otopilot_montaj_z_m | 0.016 | m | https://holybro.com/products/x500-v2-kits | üst plaka üstü (plaka arası 28 + 2 + 2 mm, orta düzlemden +16 mm); FC merkezi tahmini |
| batarya_montaj_z_m | -0.016 | m | https://holybro.com/products/x500-v2-kits | alt plaka altı; gerçek pil tahtası raylarda daha aşağıda (ölçü yok) → tahmini |
| max_pervane_inc | 10 | inç | https://holybro.com/products/x500-v2-kits | sayfa metni: "1045 Propellers"; üst sınır yazmıyor |
| motor_vida_araligi_mm | [16, 19] | mm | https://holybro.com/products/x500-v2-kits | sayfa metni: "Motor mount pattern: 16x16mm & 19x19mm" |
| mtow_kg | bulunamadı | kg | https://docs.holybro.com/drone-development-kit/px4-development-kit-x500v2 | yalnız "Max payload ~1 kg (4S 5000 mAh, %70 gaz)" yazıyor; kayıtta 3.35 tahmini |
| bos_kutle_kg | 0.61 | kg | https://holybro.com/products/x500-v2-kits | sayfa metni: "Weight: 610g" (çerçeve kiti) |
| iniş_takimi_mm | 215 | mm | https://holybro.com/products/x500-v2-kits | sayfa metni: "Landing gear height: 215mm" |
| mesh_hatti | {"hardpoint_sapma_m": 0.0023, "ucgen": "216303 -> 14166", "yaw_derece": 0, "boyut_m": [0.3957, 0.396, 0.279], "uyarilar": ["montaj yüzeyi mesh üstünden +2.6 cm kaydırıldı", "su geçirmez değil", "üçgen 14166 > 10000"]} | - | https://raw.githubusercontent.com/PX4/PX4-gazebo-models/main/models/x500_base/meshes/NXP-HGD-CF.dae | python -m dronev.cli mesh holybro_x500_v2 (çıktı /tmp); önerilen carpisma_kutusu [0.3957, 0.396, 0.279] NXP gövdesine ait, kayda yazılmadı |

## Erişilemeyen kaynaklar (sercan'ın makinesinde indirilecek)

- https://2367252986-files.gitbook.io/~/files/v0/b/gitbook-x-prod.appspot.com/o/spaces%2FLIgtGDAvVGkCKGOJb1bR%2Fuploads%2F8i7OGwxNrtr6nOP4BgQ0%2Fx500v2-frame.step?alt=media&token=c06776fd-bd31-40e5-aaa3-9fb56c6ccf5a — erişilemedi (gitbook files host bu oturumda 403)
- https://cdn.shopify.com/s/files/1/0604/5905/7341/files/Holybro_X500_V2_3D_Print.rar?v=1665561017 — erişilemedi (cdn.shopify.com 403)
- https://docs.holybro.com/drone-development-kit/px4-development-kit-x500v2/download — erişilemedi (docs.holybro.com/files/... çözülmedi)
- https://grabcad.com/library?query=<ad> — erişilemedi (bu oturumda grabcad.com 403)
- https://www.thingiverse.com/search?q=<ad> — erişilemedi (403)
- https://www.printables.com/search/models?q=<ad> — erişilemedi (403; api.printables.com da 403)
