# Gövde araştırması: Holybro S500 V2 (`holybro_s500_v2`)

Tarih: 2026-12-12 · Hardpoint kaynağı: **cad_olcum** · CAD yok: **hayır** · Görsel: parametrik (CAD var, kayıtta mesh yok)

Ham veri: [`veri/katalog/cad/holybro_s500_v2.json`](../../../veri/katalog/cad/holybro_s500_v2.json). Kayıt: [`veri/saseler/holybro_s500_v2.json`](../../../veri/saseler/holybro_s500_v2.json).

## Özet

Kullanılabilir lisanslı **tam montaj** bulundu: colgecen/DroneSkeleton (MIT), OpenSCAD `polyhedron` olarak dışa aktarılmış S500 parçaları (kol x4, plakalar, bacak, pil tahtası), parçalar son konumunda. `.scad` biçimini mesh hattı okumuyor → kayda `mesh` eklenmedi; sercan `openscad -o s500.stl drone.scad` ile STL üretip yerel yolla deneyebilir. Motor merkezi kol pad'indeki 3 çift delikten (16/19/25 mm) ölçüldü: yarıçap 234.9 mm (dingil 469.7 mm, Holybro 480 mm ile %-2.1). Pad üst yüzü ~6° içe eğik görünüyor (doğrulanmadı; şemada eğim alanı yok). Köken: parçaların hangi kaynaktan dışa aktarıldığı yazmıyor (Holybro STEP'i olabilir) → lisans zinciri teyit edilmeli.

Görsel: kayıtta `mesh` yok → **parametrik görsel** (gövde kutusu + kollar) kullanılır.

## Bulunan kaynaklar ve lisans kararları

Lisans kararı `dronev/kesif/lisans.py` kurallarına göre: yalnız CC0/CC-BY/CC-BY-SA/MIT/BSD/Apache "kullanilabilir"; lisanssız, GrabCAD, NC, royalty-free/ücretli pazar modelleri ölçü referansı ya da uygun değil. İndirilen dosyalar yalnız /tmp'de açıldı; depoya mesh/CAD dosyası girmedi, yalnız ölçülen koordinatlar girdi. MIT/BSD depolarındaki mesh'lerin ilk kökeni çoğunlukla yazmıyor; lisans depo sahibinin beyanıdır.

| URL | Biçim | Tam gövde | Lisans (sayfada yazan) | Karar | Erişim | Not |
|---|---|---|---|---|---|---|
| https://raw.githubusercontent.com/colgecen/DroneSkeleton/master/arm.scad | OpenSCAD polyhedron (4 kol, mm) | hayır (parça/belge) | MIT License, Copyright (c) 2026 Alperen Çölgeçen (depo LICENSE) | kullanilabilir | indirildi (git, commit 15d139b2; yalnız /tmp) | Pad delikleri: çaplar 16.0, 19.0, 24.9 mm, ortak merkez 234.87 mm; pad üstü z 36.9 mm (merkezde), normal 6° içe eğik. |
| https://raw.githubusercontent.com/colgecen/DroneSkeleton/master/drone.scad | OpenSCAD montaj dosyası (tam gövde) | evet | MIT | kullanilabilir | indirildi (yalnız /tmp) | Yorumda kol ucu pad merkezi 236.34 mm deniyor (dış kontur; delik merkezi 234.87). |
| https://raw.githubusercontent.com/colgecen/DroneSkeleton/master/top-plate.scad | OpenSCAD (üst plaka 120.2x120.2x1.5, z 20–21.5 mm) | hayır (parça/belge) | MIT | kullanilabilir | indirildi |  |
| https://raw.githubusercontent.com/colgecen/DroneSkeleton/master/bottom-plate.scad | OpenSCAD (alt plaka 195x118x1.5, z 0–1.5 mm) | hayır (parça/belge) | MIT | kullanilabilir | indirildi |  |
| https://docs.holybro.com/drone-development-kit/s500-frame-kit | GitBook ek: "S500 frame 3D CAD File" (/files/UBjpIH5EsclDXCr2DFaj, biçim yazmıyor) | evet | yok | olcu_referansi | erişilemedi (dosya yolu çözülmedi) | Üretici CAD'i; sercan indirmeli. |
| https://cdn.shopify.com/s/files/1/0604/5905/7341/files/S500_V2_Kit_AssemblyManual.pdf?v=1646987800 | Montaj kılavuzu PDF | hayır (parça/belge) | Holybro telifli | olcu_referansi | yalnız WebFetch ile okundu | Motor vidası M3x7 (16 adet), 70/140 mm karbon direkler. |
| https://github.com/autonomous-forest-drone/autonomous_drone_3dmodels | 3D parçalar (S500 için aparatlar) | hayır (parça/belge) | yok (depo lisanssız) | olcu_referansi | yalnız depo araması |  |
| https://github.com/heleidsn/sitl_gazebo-classic | SDF (models/s500, s500_frame) | bilinmiyor | kök LICENSE bulunamadı | olcu_referansi | dosya listesi okundu | Gazebo Classic; ölçüde kullanılmadı. |
| https://grabcad.com/library?query=<ad> | STEP/SLDPRT/STL (kullanıcı modelleri) | bilinmiyor | GrabCAD (lisans yok; ticari kullanım tasarımcı izni ister) | olcu_referansi | erişilemedi (bu oturumda grabcad.com 403) | Arama sonuçlarında yalnız kullanıcı "likes" sayfaları çıktı; model sayfası okunamadı. |
| https://www.thingiverse.com/search?q=<ad> | STL | bilinmiyor | okunamadı | olcu_referansi | erişilemedi (403) |  |
| https://www.printables.com/search/models?q=<ad> | STL/3MF/STEP | bilinmiyor | okunamadı | olcu_referansi | erişilemedi (403; api.printables.com da 403) |  |

Ayrıca taranıp sonuç vermeyenler: Gazebo Fuel API (`fuel.gazebosim.org/1.0/models?q=`: f450, f330, f550, s900, s1000, s500, qav250, dji, flamewheel, hexa, octo, spreading → DJI/S500/QAV250 kaydı yok; yalnız PX4 x500 ailesi), GitHub depo ve kod araması (`<ad> extension:sdf|dae|stl|step|urdf`), Onshape public (arama sonucunda ilgili belge çıkmadı), AircraftVerse (tasarım-arama üretimi; ticari şase karşılığı yok, uygulanamaz), ArduPilot/PX4 belgeleri (ölçülü çizim yok).

## Hardpoint tablosu

Orijin: merkez gövdenin geometrik merkezi (yatayda plaka merkezi, düşeyde alt plakanın altı ile üst plakanın üstü arasındaki orta düzlem). Eksenler ENU (+X ileri, +Y sol, +Z yukarı). Hardpoint z = motor montaj yüzeyi (motor tabanının oturduğu yüzey; dronev/mesh/hat.py montaj_yuksekligi ile aynı anlam). Yönler ArduPilot düzenine göre (dronev/sabitler.py DUZENLER).

| Motor | x (m) | y (m) | z (m) | Yön |
|---|---|---|---|---|
| 1 | 0.1661 | -0.1661 | 0.0262 | CCW |
| 2 | -0.1661 | 0.1661 | 0.0262 | CCW |
| 3 | 0.1661 | 0.1661 | 0.0262 | CW |
| 4 | -0.1661 | -0.1661 | 0.0262 | CW |

XY yöntemi: **cad_olcum**. Montaj noktaları: otopilot [0.0, 0.0, 0.0108], batarya [0.0, 0.0, -0.0573] (ikisi de `tahmini_alanlar`'da: ölçülen değer plaka yüzeyi, bileşen merkezi değil). Hâlâ tahmini alanlar: `batarya_montaj, bos_kutle_kg, kol_kutle_orani, mtow_kg, otopilot_montaj`.

## Ölçümler ve kaynakları

| Alan | Değer | Birim | Kaynak | Yöntem |
|---|---|---|---|---|
| dingil_mm | 469.7 | mm | https://raw.githubusercontent.com/colgecen/DroneSkeleton/master/arm.scad | CAD'den ölçüldü: pad delik çiftlerinin ortak merkezi 234.87 mm (x2) |
| dingil_mm_uretici | 480 | mm | https://holybro.com/products/s500-v2-kit | sayfa metni: "Wheelbase:480mm" (CAD ile fark %-2.1) |
| motor_xy_m | 0.1661 | m | https://raw.githubusercontent.com/colgecen/DroneSkeleton/master/arm.scad | CAD'den ölçüldü (yarıçap 0.2349 m, quad_x 45°) |
| motor_montaj_z_m | 0.0262 | m | https://raw.githubusercontent.com/colgecen/DroneSkeleton/master/arm.scad | CAD'den ölçüldü: pad üstü 36.9 mm; plakalar 0–21.5 mm, orta düzlem 10.75 mm |
| motor_pad_egimi_derece | 6.0 | derece | https://raw.githubusercontent.com/colgecen/DroneSkeleton/master/arm.scad | CAD'den ölçüldü: pad üst yüz normali eksen boyunca -0.1045 (içe); doğrulanmadı, kayda yazılmadı |
| motor_yonleri | M1 ön-sağ CCW, M2 arka-sol CCW, M3 ön-sol CW, M4 arka-sağ CW | - | - | ArduPilot quad_x (dronev/sabitler.py) |
| otopilot_montaj_z_m | 0.0108 | m | https://raw.githubusercontent.com/colgecen/DroneSkeleton/master/top-plate.scad | CAD: üst plaka üstü (Holybro kılavuzu: FC "center plate"e bantla) → tahmini kalır |
| batarya_montaj_z_m | -0.0573 | m | https://raw.githubusercontent.com/colgecen/DroneSkeleton/master/battery-plate.scad | CAD: pil tahtası alt yüzü (-46.5 mm); pilin tahtanın altında mı üstünde mi durduğu doğrulanmadı → tahmini |
| govde_plaka_mm | üst 120.2x120.2; alt 195x118; yığın 21.5 | mm | https://github.com/colgecen/DroneSkeleton | CAD'den ölçüldü |
| boyut_mm_uretici | 383x385x240 | mm | https://holybro.com/products/s500-v2-kit | sayfa metni |
| max_pervane_inc | 10 | inç | https://holybro.com/products/s500-v2-kit | sayfa metni: "Propeller 1045" |
| motor_vida_araligi_mm | [16, 19, 25] | mm | https://raw.githubusercontent.com/colgecen/DroneSkeleton/master/arm.scad | CAD'den ölçüldü: pad'de çapı 16.0, 19.0, 24.9 mm olan delik çiftleri |
| mtow_kg | bulunamadı | kg | https://holybro.com/products/s500-v2-kit | kayıtta 1.71 tahmini |
| bos_kutle_kg | bulunamadı | kg | https://holybro.com/products/s500-v2-kit | sayfada "Weight:782g" var ama S500 V2 Kit motor/ESC/pervane içeriyor; yalnız çerçeve kütlesi yok → kayıtta 0.311 tahmini |

## Erişilemeyen kaynaklar (sercan'ın makinesinde indirilecek)

- https://docs.holybro.com/drone-development-kit/s500-frame-kit — erişilemedi (dosya yolu çözülmedi)
- https://grabcad.com/library?query=<ad> — erişilemedi (bu oturumda grabcad.com 403)
- https://www.thingiverse.com/search?q=<ad> — erişilemedi (403)
- https://www.printables.com/search/models?q=<ad> — erişilemedi (403; api.printables.com da 403)
