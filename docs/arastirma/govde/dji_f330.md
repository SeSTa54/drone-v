# Gövde araştırması: DJI Flame Wheel F330 (`dji_f330`)

Tarih: 2026-12-12 · Hardpoint kaynağı: **cad_olcum** · CAD yok: **hayır** · Görsel: parametrik (CAD var, kayıtta mesh yok)

Ham veri: [`veri/katalog/cad/dji_f330.json`](../../../veri/katalog/cad/dji_f330.json). Kayıt: [`veri/saseler/dji_f330.json`](../../../veri/saseler/dji_f330.json).

## Özet

Kullanılabilir lisanslı **parça** modeli bulundu: CTU MRS simülatöründeki F330 kol/plaka DAE dosyaları (BSD-3). Tam gövde tek dosya yok; mesh hattı tek dosya beklediği için kayda `mesh` eklenmedi (parametrik görsel sürer). Motor konumu ve z, MRS kol mesh'indeki motor delik deseninden ve plaka yığınından ölçüldü; dingil 328.4 mm, DJI 330 mm ile %0.5 uyumlu. Yerel montaj denemesinde (parçalar /tmp'de birleştirildi, depoya girmedi) hardpoint–mesh sapması 4.3 mm.

Görsel: kayıtta `mesh` yok → **parametrik görsel** (gövde kutusu + kollar) kullanılır.

## Bulunan kaynaklar ve lisans kararları

Lisans kararı `dronev/kesif/lisans.py` kurallarına göre: yalnız CC0/CC-BY/CC-BY-SA/MIT/BSD/Apache "kullanilabilir"; lisanssız, GrabCAD, NC, royalty-free/ücretli pazar modelleri ölçü referansı ya da uygun değil. İndirilen dosyalar yalnız /tmp'de açıldı; depoya mesh/CAD dosyası girmedi, yalnız ölçülen koordinatlar girdi. MIT/BSD depolarındaki mesh'lerin ilk kökeni çoğunlukla yazmıyor; lisans depo sahibinin beyanıdır.

| URL | Biçim | Tam gövde | Lisans (sayfada yazan) | Karar | Erişim | Not |
|---|---|---|---|---|---|---|
| https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/master/models/mrs_robots_description/meshes/dji/f330/f330_arm.dae | DAE (FBX COLLADA exporter, birim m, Z-up; kol, 2124 üçgen) | hayır (parça/belge) | BSD 3-Clause License, Copyright (c) 2023, Multi-robot Systems (MRS) group at Czech Technical University in Prague (depo LICENSE; mesh için ayrı lisans/yazar notu yok) | kullanilabilir | indirildi (yalnız /tmp) | Kol mesh'i kendi konumunda (şablon x=y=0, yaw ±45/±135). 4 motor deliği 14x14 mm kare (r≈1.2 mm), desen merkezi 164.2 mm; dış pad çember uydurması 166 mm. |
| https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/master/models/mrs_robots_description/meshes/dji/f330/f330_top_board.dae | DAE (üst plaka 83x83x1.1 mm) | hayır (parça/belge) | BSD 3-Clause License, Copyright (c) 2023, Multi-robot Systems (MRS) group at Czech Technical University in Prague (depo LICENSE; mesh için ayrı lisans/yazar notu yok) | kullanilabilir | indirildi (yalnız /tmp) | Kol kök delikleri üst plaka delikleriyle 46 mm yarıçapta çakışıyor (montaj tutarlı). |
| https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/master/models/mrs_robots_description/meshes/dji/f330/f330_bottom_board.dae | DAE (alt plaka/PDB 89x154 mm) | hayır (parça/belge) | BSD 3-Clause License, Copyright (c) 2023, Multi-robot Systems (MRS) group at Czech Technical University in Prague (depo LICENSE; mesh için ayrı lisans/yazar notu yok) | kullanilabilir | indirildi (yalnız /tmp) |  |
| https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/master/models/mrs_robots_description/sdf/drones/f330.sdf.jinja | Jinja SDF şablonu (montaj pozları) | hayır (parça/belge) | BSD 3-Clause License, Copyright (c) 2023, Multi-robot Systems (MRS) group at Czech Technical University in Prague (depo LICENSE; mesh için ayrı lisans/yazar notu yok) | kullanilabilir | indirildi (git, commit 941ff416) | arm_length 0.165 m; motor 0 ön-sağ ccw, 2 ön-sol cw (ArduPilot quad_x ile aynı). Kütle/itki değerleri MRS'in kendi aracına ait, kullanılmadı. |
| https://www.manualsdir.com/manuals/585912/dji-f330-v15-f330-v16.html?page=7 | Kılavuz sayfası (metin, ölçülü çizim yok) | hayır (parça/belge) | DJI telifli kılavuz | olcu_referansi | yalnız sayfa okundu (WebFetch; curl ile manualsdir.com engelli). Metin: veri/katalog/sayfalar/dji_f330_manual.txt | Dingil 330 mm, şase 156 g, kalkış 600–1200 g, pervane 8x4.5. |
| https://www.dji.com/downloads/products/flame-wheel-arf | Kılavuz PDF indirme sayfası | hayır (parça/belge) | DJI telifli | olcu_referansi | erişilemedi (302 → dl.djicdn.com bu oturumda engelli) | Resmî DJI CAD yok; kılavuzlarda ölçülü montaj çizimi beklenmiyor. |
| https://www.stlfinder.com/model/rosflight-f330-designs-YSnnyJUv/2285149 | STL (parça: ROSflight F330 aparatları) | hayır (parça/belge) | okunamadı | olcu_referansi | yalnız arama sonucu (sayfa açılmadı) | Parça; gövde ölçüsü vermez. |
| https://github.com/prashantgaihre5/Quardcopter | Belge (montaj rehberi) | hayır (parça/belge) | yok (depo lisanssız) | olcu_referansi | yalnız depo araması | CAD içermiyor. |
| https://grabcad.com/library?query=<ad> | STEP/SLDPRT/STL (kullanıcı modelleri) | bilinmiyor | GrabCAD (lisans yok; ticari kullanım tasarımcı izni ister) | olcu_referansi | erişilemedi (bu oturumda grabcad.com 403) | Arama sonuçlarında yalnız kullanıcı "likes" sayfaları çıktı; model sayfası okunamadı. |
| https://www.thingiverse.com/search?q=<ad> | STL | bilinmiyor | okunamadı | olcu_referansi | erişilemedi (403) |  |
| https://www.printables.com/search/models?q=<ad> | STL/3MF/STEP | bilinmiyor | okunamadı | olcu_referansi | erişilemedi (403; api.printables.com da 403) |  |

Ayrıca taranıp sonuç vermeyenler: Gazebo Fuel API (`fuel.gazebosim.org/1.0/models?q=`: f450, f330, f550, s900, s1000, s500, qav250, dji, flamewheel, hexa, octo, spreading → DJI/S500/QAV250 kaydı yok; yalnız PX4 x500 ailesi), GitHub depo ve kod araması (`<ad> extension:sdf|dae|stl|step|urdf`), Onshape public (arama sonucunda ilgili belge çıkmadı), AircraftVerse (tasarım-arama üretimi; ticari şase karşılığı yok, uygulanamaz), ArduPilot/PX4 belgeleri (ölçülü çizim yok).

## Hardpoint tablosu

Orijin: merkez gövdenin geometrik merkezi (yatayda plaka merkezi, düşeyde alt plakanın altı ile üst plakanın üstü arasındaki orta düzlem). Eksenler ENU (+X ileri, +Y sol, +Z yukarı). Hardpoint z = motor montaj yüzeyi (motor tabanının oturduğu yüzey; dronev/mesh/hat.py montaj_yuksekligi ile aynı anlam). Yönler ArduPilot düzenine göre (dronev/sabitler.py DUZENLER).

| Motor | x (m) | y (m) | z (m) | Yön |
|---|---|---|---|---|
| 1 | 0.1161 | -0.1161 | 0.0103 | CCW |
| 2 | -0.1161 | 0.1161 | 0.0103 | CCW |
| 3 | 0.1161 | 0.1161 | 0.0103 | CW |
| 4 | -0.1161 | -0.1161 | 0.0103 | CW |

XY yöntemi: **cad_olcum**. Montaj noktaları: otopilot [0.0, 0.0, 0.0105], batarya [0.0, 0.0, -0.0105] (ikisi de `tahmini_alanlar`'da: ölçülen değer plaka yüzeyi, bileşen merkezi değil). Hâlâ tahmini alanlar: `batarya_montaj, carpisma_kutusu_m, kol_kutle_orani, motor_vida_araligi_mm, otopilot_montaj`.

## Ölçümler ve kaynakları

| Alan | Değer | Birim | Kaynak | Yöntem |
|---|---|---|---|---|
| dingil_mm | 328.4 | mm | https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/master/models/mrs_robots_description/meshes/dji/f330/f330_arm.dae | CAD'den ölçüldü: kol mesh'inde 4 motor deliğinin merkezi 164.2 mm (x2) |
| dingil_mm_uretici | 330 | mm | https://www.manualsdir.com/manuals/585912/dji-f330-v15-f330-v16.html?page=7 | sayfa metni: "Frame Diagonal Wheelbase: 330mm" (CAD ile fark %-0.5) |
| motor_xy_m | 0.1161 | m | https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/master/models/mrs_robots_description/meshes/dji/f330/f330_arm.dae | CAD'den ölçüldü: 0.1642 m yarıçap, quad_x 45° |
| motor_montaj_z_m | 0.0103 | m | https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/master/models/mrs_robots_description/meshes/dji/f330/f330_arm.dae | CAD'den ölçüldü: motor pad üstü 16.1 mm; plaka yığını -4.7..16.3 mm (alt plaka şablonda +1 mm), orta düzlem 5.8 mm |
| motor_yonleri | M1 ön-sağ CCW, M2 arka-sol CCW, M3 ön-sol CW, M4 arka-sağ CW | - | https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/master/models/mrs_robots_description/sdf/drones/f330.sdf.jinja | ArduPilot quad_x (dronev/sabitler.py); MRS şablonundaki motor yönleriyle aynı |
| otopilot_montaj_z_m | 0.0105 | m | https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/master/models/mrs_robots_description/meshes/dji/f330/f330_top_board.dae | CAD'den ölçüldü: üst plaka üst yüzeyi (FC merkezi değil; bileşen yeri kullanıcıya bağlı → tahmini kalır) |
| batarya_montaj_z_m | -0.0105 | m | https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/master/models/mrs_robots_description/meshes/dji/f330/f330_bottom_board.dae | CAD'den ölçüldü: alt plaka alt yüzeyi (pil yeri kullanıcıya bağlı → tahmini kalır) |
| govde_plaka_mm | üst 83x83x1.1; alt 89x154x1.1; yığın 21 | mm | https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/master/models/mrs_robots_description/meshes/dji/f330/ | CAD'den ölçüldü |
| max_pervane_inc | 8 | inç | https://www.manualsdir.com/manuals/585912/dji-f330-v15-f330-v16.html?page=7 | sayfa metni: "Propeller: 8 × 4.5in" (önerilen; ayrı üst sınır yazılmamış) |
| motor_vida_araligi_mm | bulunamadı | mm | https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/master/models/mrs_robots_description/meshes/dji/f330/f330_arm.dae | resmî değer bulunamadı; MRS kol mesh'inde 14x14 mm kare desen görülüyor ama aynı DJI 2212 motoru F450 kolunda 16 mm → çelişkili, kayıtta [16,19] tahmini kaldı |
| mtow_kg | 1.2 | kg | https://www.manualsdir.com/manuals/585912/dji-f330-v15-f330-v16.html?page=7 | sayfa metni: "Takeoff Weight: 600g ~ 1200g" (üst sınır) |
| bos_kutle_kg | 0.156 | kg | https://www.manualsdir.com/manuals/585912/dji-f330-v15-f330-v16.html?page=7 | sayfa metni: "Frame Weight: 156g" |

## Erişilemeyen kaynaklar (sercan'ın makinesinde indirilecek)

- https://www.manualsdir.com/manuals/585912/dji-f330-v15-f330-v16.html?page=7 — yalnız sayfa okundu (WebFetch; curl ile manualsdir.com engelli). Metin: veri/katalog/sayfalar/dji_f330_manual.txt
- https://www.dji.com/downloads/products/flame-wheel-arf — erişilemedi (302 → dl.djicdn.com bu oturumda engelli)
- https://grabcad.com/library?query=<ad> — erişilemedi (bu oturumda grabcad.com 403)
- https://www.thingiverse.com/search?q=<ad> — erişilemedi (403)
- https://www.printables.com/search/models?q=<ad> — erişilemedi (403; api.printables.com da 403)
