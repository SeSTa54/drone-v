# Gövde araştırması: Tarot 680PRO hexacopter (`tarot_680pro`)

Tarih: 2026-12-12 · Hardpoint kaynağı: **dingilden_turetildi** · CAD yok: **evet** · **CAD yok: parametrik**

Ham veri: [`veri/katalog/cad/tarot_680pro.json`](../../../veri/katalog/cad/tarot_680pro.json). Kayıt: [`veri/saseler/tarot_680pro.json`](../../../veri/saseler/tarot_680pro.json).

## Özet

CAD yok: parametrik (lisanslı model yok). Aynı geometrinin üç kopyası bulundu (rotorSv1 Autodesk STL, arthurgomes4 Blender STL, musyafaarif MIT etiketli kopya). Muhtemel kökleri GrabCAD 'Tarot 680 Hexacopter Frame' (Cole B, Fusion 360) olduğu için lisans zinciri belirsiz; yalnız ölçü referansı olarak kullanıldı. XY dingilden (695 mm) türetildi; z, gövde plakası ve yüksekliği CAD'den ölçüldü.

## Bulunan kaynaklar ve lisans kararları

Lisans kararı `dronev/kesif/lisans.py` kurallarına göre verildi. Lisansı olmayan, GrabCAD'den gelen ya da kökeni belirsiz dosyalar yalnız ölçü referansıdır. Bu dosyalar yalnız /tmp'de açıldı, depoya mesh/CAD dosyası girmedi.

| URL | Biçim | Tam gövde | Lisans (sayfada yazan) | Karar | Erişim | Not |
|---|---|---|---|---|---|---|
| https://grabcad.com/library/tarot-680-hexacopter-frame-1 | Fusion 360, STEP/IGES | evet | GrabCAD (lisans yok; ticari kullanım tasarımcı izni ister) | olcu_referansi | erişilemedi (403); bilgi stlfinder'dan: https://www.stlfinder.com/model/tarot-680-hexacopter-frame/8122451 | Yazar Cole B, açıklama 'Model of the Tarot 680 drone frame kit'. sercan'ın makinesinden indirilip ölçülmeli. |
| https://raw.githubusercontent.com/zahirmahammad/rotorSv1/main/CrazyS/rotors_description/meshes/tarot680.stl | STL ikili ('STLB ATF 12.9.0.99' Autodesk, mm, 720 044 üçgen) | evet | Depo alt klasörü CrazyS/LICENSE: Apache License 2.0; mesh için ayrı lisans/yazar yok | olcu_referansi | indirildi (yalnız /tmp) | Motorlar r=357.3 mm (4 adet, 60° adım) ve r=343.4 mm (2 adet, ±x) → tutarsız yerleşim, köşegen 687–715 mm (ort. 705). Plakalar 195x194.7 mm, z 219.4/243.8; kol boruları Ø16x275 mm; motor üstü plaka ortasından +37 mm, motor tabanı +7 mm. |
| https://raw.githubusercontent.com/arthurgomes4/hexacopter_models/main/models/tarot_680/components/hexacopter_tarot680/meshes/tarot680.stl | STL ('Exported from Blender-2.92.0', m, 121 516 üçgen, motorsuz) | evet | yok (depo lisanssız) | olcu_referansi | indirildi (yalnız /tmp) | rotorSv1 modeliyle aynı geometri (plakalar 194.7x195, boru 275, iniş takımı 280x10). SDF rotor pozları r=0.3425 m, z=0.235 (plakalar 217.2/240.8 mm). |
| https://raw.githubusercontent.com/musyafaarif/workspace/master/simulator_extras/models/hexacopter_tarot680/meshes/tarot680.stl | STL (yukarıdakiyle aynı dosya, sha256 b385b27d…) | evet | MIT License, Copyright (c) 2021 Musyafa Arif Huda (depo LICENSE) | olcu_referansi | indirildi (yalnız /tmp) | lisans.py 'MIT'i uygun sayar, ama dosya lisanssız depodaki ve Autodesk-başlıklı modelle aynı geometride (muhtemel kök GrabCAD): lisans zinciri belirsiz, kullanılmadı. İnsan kararı gerekir. |
| https://github.com/gerardvalade/tarot680pro | STL (parçalar: clamper, XT90Holder, GPS bracket, px4-controller-plate, pillar...) | hayır (parça) | GPL-3.0 | uygun_degil | yalnız dosya adları (GitHub kod araması) | Parça + GPL (depoya kopyalanmaz). |
| https://www.thingiverse.com/thing:2560954 | STL (parça: Tarot 680 Pro canopy) | hayır (parça) | okunamadı | olcu_referansi | erişilemedi (403) | Üst plaka ölçüsü için. |
| https://www.stlfinder.com/model/tarot-680pro-centre-mounting-plate/7745472 | STL (parça: centre mounting plate, Thingiverse) | hayır (parça) | okunamadı | olcu_referansi | yalnız toplayıcı sayfası | Merkez plaka delik deseni için. |
| https://www.thingiverse.com/thing:619718 | STL (parça: ESC mounts) | hayır (parça) | okunamadı | olcu_referansi | erişilemedi (403) |  |
| https://www.thingiverse.com/thing:2008434 | STL (parça: Pixhawk mount) | hayır (parça) | okunamadı | olcu_referansi | erişilemedi (403) |  |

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
| 1 | 0.0 | -0.3475 | 0.037 | CW |
| 2 | 0.0 | 0.3475 | 0.037 | CCW |
| 3 | 0.3009 | 0.1737 | 0.037 | CW |
| 4 | -0.3009 | -0.1737 | 0.037 | CCW |
| 5 | 0.3009 | -0.1737 | 0.037 | CCW |
| 6 | -0.3009 | 0.1737 | 0.037 | CW |

XY yöntemi: dingilden_turetildi. z: CAD ölçümü.

## Ölçümler ve kaynakları

| Alan | Değer | Birim | Kaynak | Yöntem |
|---|---|---|---|---|
| dingil_mm | 695 | mm | https://rcdrone.top/products/tarot-680-pro-hexacopter-frame-kit-tl68p00 ; https://qwinout.com/products/tarot-680pro-six-axle-6-axle-folding-hexacopter-aircraft-frame ; http://hobbywowcom.blogspot.com/2014/01/tarot-680pro-6-axis-folding-rack.html | sayfa metni: 'Wheelbase Diameter: 695mm' (HobbyKing: 'Size motor to motor: 685mm' → çatışma) |
| motor_xy_m | 0.3475 | m | https://rcdrone.top/products/tarot-680-pro-hexacopter-frame-kit-tl68p00 | dingilden türetildi: hexa_x, 60° adım; CAD çapraz kontrolü 0.343–0.357 m |
| motor_ust_z_m | 0.037 | m | https://raw.githubusercontent.com/zahirmahammad/rotorSv1/main/CrazyS/rotors_description/meshes/tarot680.stl | CAD'den ölçüldü (lisanssız ölçü referansı): plaka ortası 231.2 mm, motor üstü 268.4 mm |
| govde_plaka_mm | 195.0, 194.7 | mm | https://raw.githubusercontent.com/zahirmahammad/rotorSv1/main/CrazyS/rotors_description/meshes/tarot680.stl | CAD'den ölçüldü (iki türev model aynı) |
| govde_yukseklik_m | 0.027 | m | https://raw.githubusercontent.com/zahirmahammad/rotorSv1/main/CrazyS/rotors_description/meshes/tarot680.stl | CAD'den ölçüldü: 217.85–244.6 mm |
| kol_boru | Φ16 x 262 mm (katlanır kol), Φ16 x 275 mm, Φ16 x 185 mm (iniş), Φ10 x 280 mm | mm | http://hobbywowcom.blogspot.com/2014/01/tarot-680pro-6-axis-folding-rack.html | sayfa metni (parça listesi) |
| yerden_alt_cubuklar_mm | 180 | mm | https://hobbyking.com/en_us/tarot-680pro-hexacopter-folding-frame-3k-carbon-kit.html | sayfa metni: 'Height from ground to lower rods: 180mm' |
| yerden_ust_mm | 220 | mm | https://hobbyking.com/en_us/tarot-680pro-hexacopter-folding-frame-3k-carbon-kit.html | sayfa metni: 'Height from ground to top: 220mm' |
| bos_kutle_kg | 0.81 | kg | https://rcdrone.top/products/tarot-680-pro-hexacopter-frame-kit-tl68p00 | sayfa metni: 'Net Weight: 0.81kg' (HobbyKing 780 g) |
| max_pervane_inc | 13 | inc | https://rcdrone.top/products/tarot-680-pro-hexacopter-frame-kit-tl68p00 | sayfa metni: '12-13 inch carbon fiber propeller' |
| mtow_kg | – | kg | – | bulunamadı (qwinout/hobbywow: 'total weight 2.76KG' test uçuşu, MTOW değil) |
| motor_vida_araligi_mm | – | mm | – | bulunamadı |
| otopilot_montaj | – | m | – | bulunamadı |
| batarya_montaj | – | m | – | bulunamadı |

## Kayıtta (`veri/saseler`) kalan tahmini alanlar

`batarya_montaj`, `frame_duzeni`, `govde_yaricap_m`, `kol_kutle_orani`, `motor_vida_araligi_mm`, `mtow_kg`, `otopilot_montaj`

## Erişilemeyen kaynaklar (sercan'ın makinesinden indirilecek)

- https://grabcad.com/library/tarot-680-hexacopter-frame-1: erişilemedi (403); bilgi stlfinder'dan: https://www.stlfinder.com/model/tarot-680-hexacopter-frame/8122451
- https://www.thingiverse.com/thing:2560954: erişilemedi (403)
- https://www.stlfinder.com/model/tarot-680pro-centre-mounting-plate/7745472: yalnız toplayıcı sayfası
- https://www.thingiverse.com/thing:619718: erişilemedi (403)
- https://www.thingiverse.com/thing:2008434: erişilemedi (403)
