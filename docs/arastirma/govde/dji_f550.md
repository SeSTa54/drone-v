# Gövde araştırması: DJI Flame Wheel F550 (hexa) (`dji_f550`)

Tarih: 2026-12-12 · Hardpoint kaynağı: **cad_olcum** · CAD yok: **hayır** · Görsel: parametrik (CAD var, kayıtta mesh yok)

Ham veri: [`veri/katalog/cad/dji_f550.json`](../../../veri/katalog/cad/dji_f550.json). Kayıt: [`veri/saseler/dji_f550.json`](../../../veri/saseler/dji_f550.json).

## Özet

Kullanılabilir lisanslı **parça** modeli bulundu: CTU MRS F550 merkez plaka + kol DAE (BSD-3). Tam gövde tek dosya yok → `mesh` eklenmedi, parametrik görsel sürer. Motor yarıçapı plaka–kol delik eşleşmesi (109.7 mm) + kol motor deseni (163.8 mm) = 273.5 mm (dingil 547.1 mm, DJI 550 ile %-0.5). Yerel montaj denemesinde hardpoint–mesh sapması 4.6 mm. Not: MRS şablonu kolları ±30/±90/±150°'ye koyuyor ama plaka mesh'indeki kol delikleri 0/±60/±120/180°'de (plaka 30° dönük görünür; yalnız görsel kusur).

Görsel: kayıtta `mesh` yok → **parametrik görsel** (gövde kutusu + kollar) kullanılır.

## Bulunan kaynaklar ve lisans kararları

Lisans kararı `dronev/kesif/lisans.py` kurallarına göre: yalnız CC0/CC-BY/CC-BY-SA/MIT/BSD/Apache "kullanilabilir"; lisanssız, GrabCAD, NC, royalty-free/ücretli pazar modelleri ölçü referansı ya da uygun değil. İndirilen dosyalar yalnız /tmp'de açıldı; depoya mesh/CAD dosyası girmedi, yalnız ölçülen koordinatlar girdi. MIT/BSD depolarındaki mesh'lerin ilk kökeni çoğunlukla yazmıyor; lisans depo sahibinin beyanıdır.

| URL | Biçim | Tam gövde | Lisans (sayfada yazan) | Karar | Erişim | Not |
|---|---|---|---|---|---|---|
| https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/master/models/mrs_robots_description/meshes/dji/f550/dji_f550_central_board.dae | DAE (Blender 2.72, m; plaka 220x207x2.5 mm) | hayır (parça/belge) | BSD 3-Clause License, Copyright (c) 2023, Multi-robot Systems (MRS) group at Czech Technical University in Prague (depo LICENSE; mesh için ayrı lisans/yazar notu yok) | kullanilabilir | indirildi (yalnız /tmp) | Kol bağlantı delikleri her kol ekseninde 84 mm (±8) ve 104 mm (±12). |
| https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/master/models/mrs_robots_description/meshes/dji/f550/dji_f550_arm.dae | DAE (FBX, mm; 8458 üçgen) | hayır (parça/belge) | BSD 3-Clause License, Copyright (c) 2023, Multi-robot Systems (MRS) group at Czech Technical University in Prague (depo LICENSE; mesh için ayrı lisans/yazar notu yok) | kullanilabilir | indirildi (yalnız /tmp) | Kök delikleri -25.3 (±8.1) ve -6.1 (±11.5) mm; motor deseni 16 mm kare, merkez 163.8 mm; pad üstü +0.7 mm. |
| https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/master/models/mrs_robots_description/sdf/drones/f550.sdf.jinja | Jinja SDF şablonu | hayır (parça/belge) | BSD 3-Clause License, Copyright (c) 2023, Multi-robot Systems (MRS) group at Czech Technical University in Prague (depo LICENSE; mesh için ayrı lisans/yazar notu yok) | kullanilabilir | indirildi (git) | arm_length 0.275; motor 0 (0,-r) CW = ArduPilot hexa_x M1. |
| https://raw.githubusercontent.com/CPS2018/Simulation_F651/master/simulation_control/src/models/f550_amazing/f550_amazing.sdf | SDF + STL parçalar (Arm_CG, Top/Lower_plate_CG) | hayır (parça/belge) | BSD 2-Clause License, Copyright (c) 2018, CPS2018 Challenge by TeamHalmstad | kullanilabilir | indirildi (yalnız /tmp) | Rotorlar r=0.323 m'de (özel "F651" düzeni, F550 değil) → ölçüde kullanılmadı. arthurgomes4/hexacopter_models aynı mesh'lerin lisanssız kopyası. |
| https://github.com/zainhaider626/f550-hexacopter-frame | STEP/STL (yalnız Pixhawk.step görüldü) | bilinmiyor | yok (depo lisanssız) | olcu_referansi | dosya listesi okundu | Gövde CAD'i depoda görülmedi. |
| https://www.printables.com/model/1436460-dji-flame-wheel-f550 | bilinmiyor | bilinmiyor | okunamadı | olcu_referansi | erişilemedi (WebFetch client_error, curl 403) | Başlık "DJI Flame Wheel F550"; sercan'ın makinesinde açılmalı. |
| https://www.manualsdir.com/manuals/585908/dji-f550-v19.html?page=7 | Kılavuz (metin) | hayır (parça/belge) | DJI telifli | olcu_referansi | yalnız sayfa okundu (metin: veri/katalog/sayfalar/dji_f550_manual.txt) | Dingil 550, 478 g, kalkış 1200–2400 g, 10x3.8 / 8x4.5. |
| https://www.scribd.com/document/395847364/F550-User-Manual-v2-0-en-pdf | Kılavuz PDF | hayır (parça/belge) | DJI telifli | olcu_referansi | erişilmedi (Scribd giriş ister) |  |
| https://grabcad.com/library?query=<ad> | STEP/SLDPRT/STL (kullanıcı modelleri) | bilinmiyor | GrabCAD (lisans yok; ticari kullanım tasarımcı izni ister) | olcu_referansi | erişilemedi (bu oturumda grabcad.com 403) | Arama sonuçlarında yalnız kullanıcı "likes" sayfaları çıktı; model sayfası okunamadı. |
| https://www.thingiverse.com/search?q=<ad> | STL | bilinmiyor | okunamadı | olcu_referansi | erişilemedi (403) |  |
| https://www.printables.com/search/models?q=<ad> | STL/3MF/STEP | bilinmiyor | okunamadı | olcu_referansi | erişilemedi (403; api.printables.com da 403) |  |

Ayrıca taranıp sonuç vermeyenler: Gazebo Fuel API (`fuel.gazebosim.org/1.0/models?q=`: f450, f330, f550, s900, s1000, s500, qav250, dji, flamewheel, hexa, octo, spreading → DJI/S500/QAV250 kaydı yok; yalnız PX4 x500 ailesi), GitHub depo ve kod araması (`<ad> extension:sdf|dae|stl|step|urdf`), Onshape public (arama sonucunda ilgili belge çıkmadı), AircraftVerse (tasarım-arama üretimi; ticari şase karşılığı yok, uygulanamaz), ArduPilot/PX4 belgeleri (ölçülü çizim yok).

## Hardpoint tablosu

Orijin: merkez gövdenin geometrik merkezi (yatayda plaka merkezi, düşeyde alt plakanın altı ile üst plakanın üstü arasındaki orta düzlem). Eksenler ENU (+X ileri, +Y sol, +Z yukarı). Hardpoint z = motor montaj yüzeyi (motor tabanının oturduğu yüzey; dronev/mesh/hat.py montaj_yuksekligi ile aynı anlam). Yönler ArduPilot düzenine göre (dronev/sabitler.py DUZENLER).

| Motor | x (m) | y (m) | z (m) | Yön |
|---|---|---|---|---|
| 1 | 0.0 | -0.2735 | 0.0197 | CW |
| 2 | 0.0 | 0.2735 | 0.0197 | CCW |
| 3 | 0.2369 | 0.1367 | 0.0197 | CW |
| 4 | -0.2369 | -0.1367 | 0.0197 | CCW |
| 5 | 0.2369 | -0.1367 | 0.0197 | CCW |
| 6 | -0.2369 | 0.1367 | 0.0197 | CW |

XY yöntemi: **cad_olcum**. Montaj noktaları: otopilot [0.0, 0.0, 0.0202], batarya [0.0, 0.0, -0.0202] (ikisi de `tahmini_alanlar`'da: ölçülen değer plaka yüzeyi, bileşen merkezi değil). Hâlâ tahmini alanlar: `batarya_montaj, carpisma_kutusu_m, kol_kutle_orani, motor_vida_araligi_mm, otopilot_montaj`.

## Ölçümler ve kaynakları

| Alan | Değer | Birim | Kaynak | Yöntem |
|---|---|---|---|---|
| dingil_mm | 547.1 | mm | https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/master/models/mrs_robots_description/meshes/dji/f550/ | CAD'den ölçüldü: plaka–kol delik eşleşmesi 109.7 mm + kol motor deseni merkezi 163.8 mm = 273.5 mm (x2) |
| dingil_mm_uretici | 550 | mm | https://www.manualsdir.com/manuals/585908/dji-f550-v19.html?page=7 | sayfa metni: "Frame Diagonal Wheelbase: 550 mm" |
| motor_yaricap_m | 0.2735 | m | https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/master/models/mrs_robots_description/meshes/dji/f550/ | CAD'den ölçüldü; hexa_x açıları ±30/±90/±150° |
| motor_montaj_z_m | 0.0197 | m | https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/master/models/mrs_robots_description/sdf/drones/f550.sdf.jinja | CAD'den ölçüldü: pad üstü -11.3 mm, plakalar -51.2..-10.8 mm (şablon z), orta düzlem -31.0 mm |
| motor_yonleri | M1 sağ CW, M2 sol CCW, M3 ön-sol CW, M4 arka-sağ CCW, M5 ön-sağ CCW, M6 arka-sol CW | - | https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/master/models/mrs_robots_description/sdf/drones/f550.sdf.jinja | ArduPilot hexa_x (dronev/sabitler.py); MRS motor 0..5 ile birebir |
| otopilot_montaj_z_m | 0.0202 | m | https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/master/models/mrs_robots_description/meshes/dji/f550/dji_f550_central_board.dae | CAD: üst plaka üst yüzeyi (tahmini kalır) |
| batarya_montaj_z_m | -0.0202 | m | https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/master/models/mrs_robots_description/meshes/dji/f550/dji_f550_central_board.dae | CAD: alt plaka alt yüzeyi (tahmini kalır) |
| govde_plaka_mm | 220x207x2.5 (iki adet); yığın 40.4 | mm | https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/master/models/mrs_robots_description/meshes/dji/f550/dji_f550_central_board.dae | CAD'den ölçüldü |
| max_pervane_inc | 10 | inç | https://www.manualsdir.com/manuals/585908/dji-f550-v19.html?page=7 | sayfa metni: "10 × 3.8in (@3S); 8 × 4.5in (@4S)" |
| motor_vida_araligi_mm | bulunamadı | mm | https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/master/models/mrs_robots_description/meshes/dji/f550/dji_f550_arm.dae | resmî değer yok; CAD 16 mm kare; kayıtta [19,25] tahmini kaldı (önceki keşif değeri) |
| mtow_kg | 2.4 | kg | https://www.manualsdir.com/manuals/585908/dji-f550-v19.html?page=7 | sayfa metni: "Takeoff Weight: 1200g ~ 2400g" |
| bos_kutle_kg | 0.478 | kg | https://www.manualsdir.com/manuals/585908/dji-f550-v19.html?page=7 | sayfa metni: "Frame Weight: 478 g" |

## Erişilemeyen kaynaklar (sercan'ın makinesinde indirilecek)

- https://www.printables.com/model/1436460-dji-flame-wheel-f550 — erişilemedi (WebFetch client_error, curl 403)
- https://www.scribd.com/document/395847364/F550-User-Manual-v2-0-en-pdf — erişilmedi (Scribd giriş ister)
- https://grabcad.com/library?query=<ad> — erişilemedi (bu oturumda grabcad.com 403)
- https://www.thingiverse.com/search?q=<ad> — erişilemedi (403)
- https://www.printables.com/search/models?q=<ad> — erişilemedi (403; api.printables.com da 403)
