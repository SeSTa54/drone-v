# Gövde araştırması: Tarot 650 Sport (`tarot_650_sport`)

Tarih: 2026-12-12 · Hardpoint kaynağı: **cad_olcum** · CAD yok: **hayır**

Ham veri: [`veri/katalog/cad/tarot_650_sport.json`](../../../veri/katalog/cad/tarot_650_sport.json). Kayıt: [`veri/saseler/tarot_650_sport.json`](../../../veri/saseler/tarot_650_sport.json).

## Özet

Kullanılabilir lisanslı (BSD-3) CAD bulundu: CTU-MRS `mrs_uav_gazebo_simulator` içindeki Tarot T650 parçalı DAE seti. Plaka ölçüsü (196x188 mm) ve dingil (600 mm) satıcı sayfasıyla uyuşuyor. Hardpoint'ler CAD'den ölçüldü ve dingille %0.1 içinde aynı. Set tek dosya değil (plakalar, kollar, motorlar, bacaklar ayrı; pozlar `t650.sdf.jinja`'da). `MeshKaynagi` tek dosya aldığı için kayda `mesh` alanı eklenmedi. Parçalar /tmp'de birleştirilip `dronev mesh` geçici bir veri kopyasıyla çalıştırıldı: hardpoint sapması 3.0 mm (< 1 cm).

## Bulunan kaynaklar ve lisans kararları

Lisans kararı `dronev/kesif/lisans.py` kurallarına göre verildi. Lisansı olmayan, GrabCAD'den gelen ya da kökeni belirsiz dosyalar yalnız ölçü referansıdır. Bu dosyalar yalnız /tmp'de açıldı, depoya mesh/CAD dosyası girmedi.

| URL | Biçim | Tam gövde | Lisans (sayfada yazan) | Karar | Erişim | Not |
|---|---|---|---|---|---|---|
| https://github.com/ctu-mrs/mrs_uav_gazebo_simulator/tree/ros2/models/mrs_robots_description/meshes/tarot/t650 | DAE (parçalı: tarot_t650_top_board, _bottom_board, _arm_black/_arm_red, _motor_black/_orange, _leg, _prop_low_poly; FBX COLLADA exporter, 2019-09-06, birim 0.001 m, Z-up) | evet | BSD 3-Clause License, Copyright (c) 2023, Multi-robot Systems (MRS) group at Czech Technical University in Prague (depo LICENSE) | kullanilabilir | indirildi (raw.githubusercontent.com, yalnız /tmp; depoya girmedi) | Tam gövde ama TEK DOSYA DEĞİL: parçalar t650.sdf.jinja pozlarıyla birleşir (https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/ros2/models/mrs_robots_description/sdf/drones/t650.sdf.jinja, sha256 bed88698…). Kimlik: üst plaka 196.1x188.1 mm (sayfa: 'Center body dimension: 190 x 200 x 2.0mm'), dingil 600 mm (arm_length 0.3) = 650 Sport. /tmp'de birleştirilen gövdeyle 'dronev mesh' (geçici veri kopyası) hardpoint sapması 0.0030 m, boyut 0.502x0.502x0.263 m, 20480→10000 üçgen, su geçirmez değil. MeshKaynagi tek dosya aldığı için kayda mesh alanı EKLENMEDİ (parçalı mesh desteği kod kararı). |
| https://raw.githubusercontent.com/neroUFV/robots_tarot650_m/master/CADmodels/tarotBody.obj | OBJ ('Exported from 3D Builder', mm, Y-up; tarotPaFD.obj/tarotPaFE.obj pervaneler) | evet | yok (depoda LICENSE dosyası yok; README: 'Modelo do robô Tarot 650 Sport') | olcu_referansi | indirildi (yalnız /tmp) | Plakalar MRS meshleriyle birebir aynı (alt 217.93–220.40, üst 242.93–245.42 mm; üst plaka 196.1x188.1): aynı kaynaktan türetilmiş. Motor kapakları x=±212.3, z=±212.3 mm (Y-up) → dingil 600.5 mm. |
| https://raw.githubusercontent.com/AkshayArjun/agile/main/custom_urdf/Tarot%20650%20Assembly_urdf_wts.SLDASM/urdf/Tarot%20650%20Assembly_urdf_wts.SLDASM.urdf | URDF + STL (SolidWorks URDF exporter) | evet | package.xml: license=BSD (SolidWorks URDF exporter şablon değeri; depoda LICENSE yok) | olcu_referansi | URDF indirildi (/tmp) | Motor eklemleri (±0.16752, ±0.15021) → köşegen 450 mm: 650 Sport ile UYUŞMUYOR, kullanılmadı. |
| https://www.printables.com/model/410225-tarot-650-sport-pixhawk-5x6x-mount | STL (parça: Pixhawk montajı) | hayır (parça) | okunamadı | olcu_referansi | erişilemedi (403) | Parça; otopilot montajı için ölçü olabilir. |
| https://www.thingiverse.com/thing:5370862 | STL (parça: Tarot 650/680 center arm mount) | hayır (parça) | okunamadı | olcu_referansi | erişilemedi (403) |  |
| https://www.thingiverse.com/thing:855034 | STL (parça: Tarot 650/680 battery plate) | hayır (parça) | okunamadı | olcu_referansi | erişilemedi (403) | Batarya montajı için ölçü olabilir. |
| https://www.thingiverse.com/thing:1657594 | STL (parça: battery holder plate Tarot 650/680) | hayır (parça) | okunamadı | olcu_referansi | erişilemedi (403) |  |
| https://www.thingiverse.com/thing:2173112 | STL (parça: Tarot 650 680 landing) | hayır (parça) | okunamadı | olcu_referansi | erişilemedi (403) |  |
| https://www.thingiverse.com/thing:3479698 | STL (parça: Tarot 650 cover) | hayır (parça) | okunamadı | olcu_referansi | erişilemedi (403) |  |
| https://www.tarotrc.com/ | üretici sitesi (kılavuz/çizim aranacak) | hayır (parça) | - | olcu_referansi | erişilemedi (ağ politikası 403) | TL65S01 kılavuzu bulunamadı. |

Ayrıca taranan, sonuç vermeyen yerler:

- Gazebo Fuel API https://fuel.gazebosim.org/1.0/models?q=<ad> (tarot, hexsoon, 650, 680, 690, edu, hexa): 0 eşleşme; PX4 hesabındaki 24 modelde Tarot/Hexsoon yok
- GitHub kod araması 'tarot extension:sdf|dae|urdf', 'hexsoon extension:sdf', 'tarot650 extension:xacro'
- GitHub depo araması (tarot 650/680/690, xs690, fy690, hexsoon, edu450/edu650, td650)
- ArduPilot/SITL_Models ve PX4 depolarında 'tarot'/'hexsoon' kod araması: 0
- stlfinder.com toplayıcı (tarot-650, tarot-680-pro, tarot+hexacopter)
- AircraftVerse (Zenodo, CC BY 4.0): tasarım-arama üretimi, ticari şase karşılığı yok, uygulanamaz

## Hardpoint tablosu

Orijin: gövde merkezi (iki merkez plakanın orta noktası). Eksenler ENU (+X ileri, +Y sol, +Z yukarı). `z`: motor üst yüzü, yani pervane düzlemi (dronev şablonu rotoru bu yüksekliğe koyar). Yönler ArduPilot düzenine göre (`dronev/sabitler.py` DUZENLER).

| Motor | x (m) | y (m) | z (m) | Yön |
|---|---|---|---|---|
| 1 | 0.2121 | -0.2121 | 0.032 | CCW |
| 2 | -0.2121 | 0.2121 | 0.032 | CCW |
| 3 | 0.2121 | 0.2121 | 0.032 | CW |
| 4 | -0.2121 | -0.2121 | 0.032 | CW |

XY yöntemi: cad_olcum. z: CAD ölçümü.

## Ölçümler ve kaynakları

| Alan | Değer | Birim | Kaynak | Yöntem |
|---|---|---|---|---|
| dingil_mm | 600 | mm | https://www.flyingtech.co.uk/product/tarot-650-sport-carbon-fibre-foldable-quadcopter-frame ; https://www.robotshop.com/products/tarot-650-sport-folding-carbon-fiber-quadcopter-frame | sayfa metni: 'Motor to motor: 600mm', 'Wheelbase Diameter: 600MM' |
| motor_xy_m | 0.2121 | m | https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/ros2/models/mrs_robots_description/sdf/drones/t650.sdf.jinja | CAD'den ölçüldü: arm_length 0.3 @45°; kol mesh'inde motor yuvası r≈0.300 m; neroUFV OBJ motor kapakları 0.2123 m (dingille %0.1 uyumlu) |
| motor_ust_z_m | 0.032 | m | https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/ros2/models/mrs_robots_description/meshes/tarot/t650/ | CAD'den ölçüldü: plakalar -0.0371..-0.0096 m (orta -0.0233), motor -0.021..+0.0087 m (base_link); gövde ortasına göre motor üstü +0.032 |
| motor_montaj_z_m | 0.0023 | m | https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/ros2/models/mrs_robots_description/meshes/tarot/t650/ | CAD'den ölçüldü: motor taban yüzü, gövde ortasına göre |
| motor_yonleri | M1 ön-sağ CCW, M2 arka-sol CCW, M3 ön-sol CW, M4 arka-sağ CW | - | https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/ros2/models/mrs_robots_description/sdf/drones/t650.sdf.jinja | CAD/SDF prop_list ile ArduPilot quad_x (dronev/sabitler.py DUZENLER) aynı |
| govde_plaka_mm | 196.1, 188.1, 2.5 | mm | https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/ros2/models/mrs_robots_description/meshes/tarot/t650/tarot_t650_top_board.dae | CAD'den ölçüldü; sayfa: 'Center body dimension: 190 x 200 x 2.0mm' (https://www.flyingtech.co.uk/product/tarot-650-sport-carbon-fibre-foldable-quadcopter-frame) |
| govde_yukseklik_m | 0.0275 | m | https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/ros2/models/mrs_robots_description/meshes/tarot/t650/ | CAD'den ölçüldü: alt plaka altı 217.93 mm – üst plaka üstü 245.42 mm |
| kol_boru_cap_mm | 16 | mm | https://www.flyingtech.co.uk/product/tarot-650-sport-carbon-fibre-foldable-quadcopter-frame | sayfa metni: 'Arms diameter: 16mm' |
| bos_kutle_kg | 0.75 | kg | https://www.flyingtech.co.uk/product/tarot-650-sport-carbon-fibre-foldable-quadcopter-frame | sayfa metni: 'Frame weight: 750g' (readymaderc 'Net Weight: 0.75kg' aynı) |
| mtow_kg | 2.8 | kg | https://www.flyingtech.co.uk/product/tarot-650-sport-carbon-fibre-foldable-quadcopter-frame | sayfa metni: 'All-up-weight: about 2.6~2.8kg' (üst sınır) |
| max_pervane_inc | 15 | inc | https://www.flyingtech.co.uk/product/tarot-650-sport-carbon-fibre-foldable-quadcopter-frame | sayfa metni: 'compatible with a propeller up to 15inch' (getfpv/readymaderc: özel yapılarda 17") |
| motor_vida_araligi_mm | – | mm | – | bulunamadı |
| otopilot_montaj | – | m | – | bulunamadı (MRS SDF'teki Pixhawk/NUC yerleşimi MRS'nin kendi yapısı, kit montajı değil) |
| batarya_montaj | – | m | – | bulunamadı (sayfa: 'sliding battery tray', ölçü yok) |
| mesh_testi | {"hardpoint_sapma_m": 0.003, "boyut_m": [0.502, 0.502, 0.263], "ucgen": [20480, 10000], "su_gecirmez": false} | - | https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/ros2/models/mrs_robots_description/meshes/tarot/t650/ | MRS parçaları /tmp'de birleştirildi, 'dronev mesh tarot_650_sport --veri &lt;geçici kopya>' ile ölçüldü |

## Kayıtta (`veri/saseler`) kalan tahmini alanlar

`batarya_montaj`, `carpisma_kutusu_m`, `govde_yaricap_m`, `kol_kutle_orani`, `motor_vida_araligi_mm`, `otopilot_montaj`

## Erişilemeyen kaynaklar (sercan'ın makinesinden indirilecek)

- https://www.printables.com/model/410225-tarot-650-sport-pixhawk-5x6x-mount: erişilemedi (403)
- https://www.thingiverse.com/thing:5370862: erişilemedi (403)
- https://www.thingiverse.com/thing:855034: erişilemedi (403)
- https://www.thingiverse.com/thing:1657594: erişilemedi (403)
- https://www.thingiverse.com/thing:2173112: erişilemedi (403)
- https://www.thingiverse.com/thing:3479698: erişilemedi (403)
- https://www.tarotrc.com/: erişilemedi (ağ politikası 403)
