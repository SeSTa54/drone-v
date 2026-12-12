# Gövde araştırması: DJI Flame Wheel F450 (`dji_f450`)

Tarih: 2026-12-12 · Hardpoint kaynağı: **cad_olcum** · CAD yok: **hayır** · Görsel: parametrik (CAD var, kayıtta mesh yok)

Ham veri: [`veri/katalog/cad/dji_f450.json`](../../../veri/katalog/cad/dji_f450.json). Kayıt: [`veri/saseler/dji_f450.json`](../../../veri/saseler/dji_f450.json).

## Özet

Kullanılabilir lisanslı **tam gövde** mesh bulundu: Open-UAV/sitl_gazebo `models/f450-1/meshes/f450.dae` (depo lisansı MIT). Motor konumları bu mesh'ten ölçüldü (dingil 451.7 mm, DJI 450 mm ile %0.4); MRS parça montajı (BSD-3) 457.4 mm verdi, z iki kaynakta 0.7 mm içinde aynı. Mesh hattı yerelde denendi: hardpoint sapması 2.2 mm (ofset_m z=0.0352 ile), 175 117 → 12 976 üçgen. **Mesh kayda eklenmedi:** `dji_f450` test fikstürü (`f450_3s`); mesh eklenince `tests/test_kurulum.py::test_yalniz_ekler_mevcutlara_dokunmaz` kırıldı (pakete `dji_f450_rapor.json` eklendi) ve tüm F450 testleri 12.7 MB indirmeye bağımlı hale geliyor. Hazır `mesh` bloğu aşağıda; karar orkestratör/sercan'ın.

Görsel: kayıtta `mesh` yok → **parametrik görsel** (gövde kutusu + kollar) kullanılır.

## Bulunan kaynaklar ve lisans kararları

Lisans kararı `dronev/kesif/lisans.py` kurallarına göre: yalnız CC0/CC-BY/CC-BY-SA/MIT/BSD/Apache "kullanilabilir"; lisanssız, GrabCAD, NC, royalty-free/ücretli pazar modelleri ölçü referansı ya da uygun değil. İndirilen dosyalar yalnız /tmp'de açıldı; depoya mesh/CAD dosyası girmedi, yalnız ölçülen koordinatlar girdi. MIT/BSD depolarındaki mesh'lerin ilk kökeni çoğunlukla yazmıyor; lisans depo sahibinin beyanıdır.

| URL | Biçim | Tam gövde | Lisans (sayfada yazan) | Karar | Erişim | Not |
|---|---|---|---|---|---|---|
| https://raw.githubusercontent.com/Open-UAV/sitl_gazebo/master/models/f450-1/meshes/f450.dae | DAE (MeshLab/VCGLib; başlıkta Y_UP ama geometri Z-yukarı; m; 173 651 üçgen; motorlar dahil, pervanesiz) | evet | MIT License, Copyright (c) 2016 Jnaneshwar Das (depo LICENSE; mesh için ayrı not yok) | kullanilabilir | indirildi (yalnız /tmp), sha256 53476ff41dff2743f28f02a36225e4de29a14509047e274a7f1a9dff97b4d1c2 | Motor merkezleri (±159.7, ±159.7) mm (bbox x merkezi -4.1 mm düzeltildi); pad üstü 75.4 mm, plakalar 36.9–38.5 ve 74.4–75.9 mm, motor üstü 103.5 mm. Köken notu: MeshLab ile işlenmiş, ilk kaynağı belirtilmemiş (PX4 sitl_gazebo çatalı). |
| https://raw.githubusercontent.com/Open-UAV/sitl_gazebo/master/models/f450-1/f450-1.sdf | SDF (Gazebo Classic) | hayır (parça/belge) | MIT (depo) | kullanilabilir | indirildi (yalnız /tmp) | Pervaneler iris_prop mesh'i; rotor pozları ölçüde kullanılmadı. |
| https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/master/models/mrs_robots_description/meshes/dji/f450/dji_f450_central_top.dae | DAE (FBX, mm birimi; üst plaka 116x116 mm) | hayır (parça/belge) | BSD 3-Clause License, Copyright (c) 2023, Multi-robot Systems (MRS) group at Czech Technical University in Prague (depo LICENSE; mesh için ayrı lisans/yazar notu yok) | kullanilabilir | indirildi (yalnız /tmp) | Kol bağlantı delikleri köşegende 39.25 ve 59.07 mm; kol mesh'indeki kök delikleri -25.3 ve -6.1 mm → kol ofseti 64.9 mm (şablon 65 mm). |
| https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/master/models/mrs_robots_description/meshes/dji/f450/dji_f450_central_bottom.dae | DAE (FBX, mm; alt plaka/PDB 182x118 mm) | hayır (parça/belge) | BSD 3-Clause License, Copyright (c) 2023, Multi-robot Systems (MRS) group at Czech Technical University in Prague (depo LICENSE; mesh için ayrı lisans/yazar notu yok) | kullanilabilir | indirildi (yalnız /tmp) |  |
| https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/master/models/mrs_robots_description/meshes/dji/f550/dji_f550_arm.dae | DAE (FBX, mm; dji_f450_arm.dae bu dosyaya sembolik bağ) | hayır (parça/belge) | BSD 3-Clause License, Copyright (c) 2023, Multi-robot Systems (MRS) group at Czech Technical University in Prague (depo LICENSE; mesh için ayrı lisans/yazar notu yok) | kullanilabilir | indirildi (yalnız /tmp) | Motor deliği deseni 15.8x16.2 mm kare, merkezi kol kökünden 163.8 mm → F450 dingili 457.4 mm. |
| https://raw.githubusercontent.com/pavanandrea/QuadcopterFlightSimulator/main/cad/f450_quadcopter_lowpoly.stl | STL/OBJ/STEP/F3D (düşük poligon, 2368 üçgen, mm) | evet | MIT License, Copyright (c) 2025 Andrea Pavan | kullanilabilir | indirildi (yalnız /tmp) | Stilize; motorlar + yönünde (eksenler üzerinde, r≈225 mm), pervaneler/iniş takımı dahil (489x489x174 mm). X kaydına 45° dönüş gerekir, hat yalnız 90° adım destekliyor → seçilmedi. |
| https://raw.githubusercontent.com/MikeS96/autonomous_landing_uav/master/mavros_off_board/sdf/quad_f450_camera.sdf | SDF | hayır (parça/belge) | yok (depo lisanssız) | olcu_referansi | yalnız GitHub kod araması |  |
| https://github.com/PranavSharmaOleti/F450 | F3D (Fusion 360) + FEA raporu | evet | yok (depo lisanssız) | olcu_referansi | dosya listesi okundu (F450 Frame_GIT.f3d); F3D açılamadı | trimesh/cascadio F3D okumaz; sercan Fusion'dan STEP alabilir. |
| https://github.com/keithalexanderjr/keith_alexander_f450_quadcopter | CAD (biçim görülmedi) | bilinmiyor | yok | olcu_referansi | yalnız depo araması |  |
| https://github.com/Rocker21/F450-Quadcopter-CAD | CAD (özel tasarım) | bilinmiyor | yok | olcu_referansi | yalnız depo araması | Özgün DJI değil, "custom F450". |
| https://github.com/dbaldwin/garagepilots | STL (parça: dji_f450_long/short_extensions) | hayır (parça/belge) | yok | olcu_referansi | yalnız kod araması |  |
| https://www.printables.com/model/96984-dji-f450-bottom-plate-naze32-mount-30x30 | STL (parça: alt plaka) | hayır (parça/belge) | belirli lisans yok, "ticari değil" (veri-setleri.md) | uygun_degil | erişilemedi (403) |  |
| https://www.printables.com/model/96983-dji-f450-hobbyking-q450-top-dome-hood | STL (parça: kubbe) | hayır (parça/belge) | okunamadı | olcu_referansi | erişilemedi (403) |  |
| https://www.manualsdir.com/manuals/585910/dji-f450-v20-f450-v21.html?page=7 | Kılavuz (metin; ölçülü çizim yok) | hayır (parça/belge) | DJI telifli kılavuz | olcu_referansi | yalnız sayfa okundu (WebFetch) | Dingil 450 mm, 282 g, kalkış 800–1600 g, pervane 10x3.8 (3S) / 8x4.5 (4S); kutu içeriği: M3x8 x16 (motor), M2.5x6 x24. |
| https://www.dji.com/downloads/products/flame-wheel-arf | Kılavuz PDF | hayır (parça/belge) | DJI telifli | olcu_referansi | erişilemedi (dl.djicdn.com engelli) |  |
| https://grabcad.com/library?query=<ad> | STEP/SLDPRT/STL (kullanıcı modelleri) | bilinmiyor | GrabCAD (lisans yok; ticari kullanım tasarımcı izni ister) | olcu_referansi | erişilemedi (bu oturumda grabcad.com 403) | Arama sonuçlarında yalnız kullanıcı "likes" sayfaları çıktı; model sayfası okunamadı. |
| https://www.thingiverse.com/search?q=<ad> | STL | bilinmiyor | okunamadı | olcu_referansi | erişilemedi (403) |  |
| https://www.printables.com/search/models?q=<ad> | STL/3MF/STEP | bilinmiyor | okunamadı | olcu_referansi | erişilemedi (403; api.printables.com da 403) |  |

Ayrıca taranıp sonuç vermeyenler: Gazebo Fuel API (`fuel.gazebosim.org/1.0/models?q=`: f450, f330, f550, s900, s1000, s500, qav250, dji, flamewheel, hexa, octo, spreading → DJI/S500/QAV250 kaydı yok; yalnız PX4 x500 ailesi), GitHub depo ve kod araması (`<ad> extension:sdf|dae|stl|step|urdf`), Onshape public (arama sonucunda ilgili belge çıkmadı), AircraftVerse (tasarım-arama üretimi; ticari şase karşılığı yok, uygulanamaz), ArduPilot/PX4 belgeleri (ölçülü çizim yok).

## Hardpoint tablosu

Orijin: merkez gövdenin geometrik merkezi (yatayda plaka merkezi, düşeyde alt plakanın altı ile üst plakanın üstü arasındaki orta düzlem). Eksenler ENU (+X ileri, +Y sol, +Z yukarı). Hardpoint z = motor montaj yüzeyi (motor tabanının oturduğu yüzey; dronev/mesh/hat.py montaj_yuksekligi ile aynı anlam). Yönler ArduPilot düzenine göre (dronev/sabitler.py DUZENLER).

| Motor | x (m) | y (m) | z (m) | Yön |
|---|---|---|---|---|
| 1 | 0.1597 | -0.1597 | 0.019 | CCW |
| 2 | -0.1597 | 0.1597 | 0.019 | CCW |
| 3 | 0.1597 | 0.1597 | 0.019 | CW |
| 4 | -0.1597 | -0.1597 | 0.019 | CW |

XY yöntemi: **cad_olcum**. Montaj noktaları: otopilot [0.0, 0.0, 0.0195], batarya [0.0, 0.0, -0.0195] (ikisi de `tahmini_alanlar`'da: ölçülen değer plaka yüzeyi, bileşen merkezi değil). Hâlâ tahmini alanlar: `batarya_montaj, carpisma_kutusu_m, kol_kutle_orani, motor_vida_araligi_mm, otopilot_montaj`.

## Ölçümler ve kaynakları

| Alan | Değer | Birim | Kaynak | Yöntem |
|---|---|---|---|---|
| dingil_mm | 451.7 | mm | https://raw.githubusercontent.com/Open-UAV/sitl_gazebo/master/models/f450-1/meshes/f450.dae | CAD'den ölçüldü: 4 motorun üst bölge sınır kutusu merkezleri ±159.7 mm |
| dingil_mm_capraz_mrs | 457.4 | mm | https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/master/models/mrs_robots_description/meshes/dji/f550/dji_f550_arm.dae | CAD'den ölçüldü: plaka–kol delik eşleşmesi 64.9 mm + kol motor deseni 163.8 mm (çapraz kontrol, kullanılmadı) |
| dingil_mm_uretici | 450 | mm | https://www.manualsdir.com/manuals/585910/dji-f450-v20-f450-v21.html?page=7 | sayfa metni: "Diagonal Wheelbase 450 mm" |
| motor_xy_m | 0.1597 | m | https://raw.githubusercontent.com/Open-UAV/sitl_gazebo/master/models/f450-1/meshes/f450.dae | CAD'den ölçüldü (yarıçap 0.2258 m) |
| motor_montaj_z_m | 0.019 | m | https://raw.githubusercontent.com/Open-UAV/sitl_gazebo/master/models/f450-1/meshes/f450.dae | CAD'den ölçüldü: pad üstü 75.4 mm, plaka yığını 36.9–75.9 mm, orta düzlem 56.4 mm (MRS montajı: +19.7 mm) |
| motor_ust_z_m | 0.0471 | m | https://raw.githubusercontent.com/Open-UAV/sitl_gazebo/master/models/f450-1/meshes/f450.dae | CAD'den ölçüldü: mesh'teki motor üstü 103.5 mm (motor modeline bağlı; bilgi için) |
| motor_yonleri | M1 ön-sağ CCW, M2 arka-sol CCW, M3 ön-sol CW, M4 arka-sağ CW | - | https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/master/models/mrs_robots_description/sdf/drones/f450.sdf.jinja | ArduPilot quad_x (dronev/sabitler.py); MRS şablonu aynı |
| otopilot_montaj_z_m | 0.0195 | m | https://raw.githubusercontent.com/Open-UAV/sitl_gazebo/master/models/f450-1/meshes/f450.dae | CAD'den ölçüldü: üst plaka üst yüzeyi (FC merkezi değil → tahmini kalır) |
| batarya_montaj_z_m | -0.0195 | m | https://raw.githubusercontent.com/Open-UAV/sitl_gazebo/master/models/f450-1/meshes/f450.dae | CAD'den ölçüldü: alt plaka alt yüzeyi (pil yeri kullanıcıya bağlı → tahmini kalır) |
| govde_plaka_mm | üst 116x116; alt 182x118 (PDB); yığın 39 | mm | https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/master/models/mrs_robots_description/meshes/dji/f450/ | CAD'den ölçüldü (plaka MRS, yığın Open-UAV) |
| max_pervane_inc | 10 | inç | https://www.manualsdir.com/manuals/585910/dji-f450-v20-f450-v21.html?page=7 | sayfa metni: "10 × 3.8in (@3S); 8 × 4.5in (@4S)" (önerilen en büyük) |
| motor_vida_araligi_mm | bulunamadı | mm | https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/master/models/mrs_robots_description/meshes/dji/f550/dji_f550_arm.dae | resmî değer bulunamadı; MRS kol mesh'inde 16 mm kare (köşegen 22.6) desen; kayıtta [16,19] tahmini kaldı |
| mtow_kg | 1.6 | kg | https://www.manualsdir.com/manuals/585910/dji-f450-v20-f450-v21.html?page=7 | sayfa metni: "Takeoff Weight: 800g ~ 1600g" |
| bos_kutle_kg | 0.282 | kg | https://www.manualsdir.com/manuals/585910/dji-f450-v20-f450-v21.html?page=7 | sayfa metni: "Frame Weight: 282 g" |
| mesh_hatti_denemesi | {"hardpoint_sapma_m": 0.0022, "ucgen": "175117 -> 12976", "yaw_derece": 180, "boyut_m": [0.36, 0.36, 0.15], "onerilen_mesh": {"yol_veya_url": "https://raw.githubusercontent.com/Open-UAV/sitl_gazebo/master/models/f450-1/meshes/f450.dae", "sha256": "53476ff41dff2743f28f02a36225e4de29a14509047e274a7f1a9dff97b4d1c2", "birim": "m", "yukari_eksen": "+z", "ileri_eksen": "otomatik", "olcek_carpani": 1.0, "ofset_m": [0.0, 0.0, 0.0352], "max_ucgen": 10000, "lisans": "MIT", "kaynak": "https://github.com/Open-UAV/sitl_gazebo/tree/master/models/f450-1"}} | - | https://raw.githubusercontent.com/Open-UAV/sitl_gazebo/master/models/f450-1/meshes/f450.dae | dronev.mesh.mesh_isle yerelde çalıştırıldı. ofset_m z=0.0352: hat montaj yüzeyini mesh'teki motor üstüne (2 cm yarıçap) oturtuyor; ofsetsiz sapma 3.4 mm ama gövde 2.8 cm aşağıda kalıyor. |

## Erişilemeyen kaynaklar (sercan'ın makinesinde indirilecek)

- https://www.printables.com/model/96984-dji-f450-bottom-plate-naze32-mount-30x30 — erişilemedi (403)
- https://www.printables.com/model/96983-dji-f450-hobbyking-q450-top-dome-hood — erişilemedi (403)
- https://www.dji.com/downloads/products/flame-wheel-arf — erişilemedi (dl.djicdn.com engelli)
- https://grabcad.com/library?query=<ad> — erişilemedi (bu oturumda grabcad.com 403)
- https://www.thingiverse.com/search?q=<ad> — erişilemedi (403)
- https://www.printables.com/search/models?q=<ad> — erişilemedi (403; api.printables.com da 403)
