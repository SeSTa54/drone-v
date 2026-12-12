# Gövde araştırması: Tarot FY650 Iron Man (`tarot_fy650_ironman`)

Tarih: 2026-12-12 · Hardpoint kaynağı: **dingilden_turetildi** · CAD yok: **evet** · **CAD yok: parametrik**

Ham veri: [`veri/katalog/cad/tarot_fy650_ironman.json`](../../../veri/katalog/cad/tarot_fy650_ironman.json). Kayıt: [`veri/saseler/tarot_fy650_ironman.json`](../../../veri/saseler/tarot_fy650_ironman.json).

## Özet

CAD yok: parametrik. İki aday var, ikisi de yalnız ölçü referansı: GrabCAD 'Tarot Ironman 650' (403, indirilemedi) ve rotorSv1 deposundaki `tarot650.stl` (Autodesk dışa aktarımı, lisansı belirsiz, model kimliği teyitsiz). Bu STL'den ölçülen 611 mm köşegen, HobbyKing'in 650 mm değeriyle çatışıyor. Kayıtta satıcı değeri (650 mm) kaldı. Hardpoint'ler dingilden türetildi.

## Bulunan kaynaklar ve lisans kararları

Lisans kararı `dronev/kesif/lisans.py` kurallarına göre verildi. Lisansı olmayan, GrabCAD'den gelen ya da kökeni belirsiz dosyalar yalnız ölçü referansıdır. Bu dosyalar yalnız /tmp'de açıldı, depoya mesh/CAD dosyası girmedi.

| URL | Biçim | Tam gövde | Lisans (sayfada yazan) | Karar | Erişim | Not |
|---|---|---|---|---|---|---|
| https://raw.githubusercontent.com/zahirmahammad/rotorSv1/main/CrazyS/rotors_description/meshes/tarot650.stl | STL ikili (başlık 'STLB ATF 12.9.0.99' = Autodesk dışa aktarımı, mm, 482 640 üçgen, 95 parça) | evet | Depo alt klasörü CrazyS/LICENSE: Apache License 2.0 (ETH Zurich telif başlıkları xacro'larda); mesh dosyasının kendi yazarı/lisansı yazmıyor | olcu_referansi | indirildi (yalnız /tmp) | Adı yalnız 'tarot650'. Ölçüm: motorlar (±212.0, ±219.75) mm → köşegen 610.7 mm; plakalar 143x162 mm, aralık 212.0/235.6 mm; motor üstü plaka ortasından +38 mm. 650 Sport'un 190x200 plakasına uymuyor; Iron Man'in 650 mm dingiline de uymuyor (%6). Autodesk başlığı ve GrabCAD 'Tarot Ironman 650' (Inventor) modeliyle olası ortak köken → lisans zinciri belirsiz, kimlik teyitsiz. |
| https://grabcad.com/library/tarot-ironman-650-2 | STEP/IGES, Autodesk Inventor, AutoCAD | evet | GrabCAD (lisans yok; ticari kullanım tasarımcı izni ister) | olcu_referansi | erişilemedi (403); bilgi stlfinder sayfasından: https://www.stlfinder.com/model/tarot-ironman-650/5278670 | Yazar Galih Sukma Adjie, açıklama 'measured size'. sercan'ın makinesinden indirilip ölçülmeli. |
| https://www.printables.com/model/1208928-tarot-iron-man-650-drone-mounts | STL (parça: montajlar) | hayır (parça) | okunamadı | olcu_referansi | erişilemedi (403) |  |
| https://www.stlfinder.com/model/tarot-iron-man-650-canopy/6313908 | STL (parça: kanopi, Thingiverse) | hayır (parça) | okunamadı | olcu_referansi | yalnız toplayıcı sayfası | Üst plaka dış ölçüsü için kullanılabilir. |
| https://raw.githubusercontent.com/irreligious86/Tarot-IronMan-650/main/README.md | depo (içerik listelenemedi) | hayır (parça) | yok | olcu_referansi | README okundu (boş); dosya listesi 403 |  |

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
| 1 | 0.2298 | -0.2298 | 0.03 | CCW |
| 2 | -0.2298 | 0.2298 | 0.03 | CCW |
| 3 | 0.2298 | 0.2298 | 0.03 | CW |
| 4 | -0.2298 | -0.2298 | 0.03 | CW |

XY yöntemi: dingilden_turetildi. z: TAHMİNİ (kaynak bulunamadı).

## Ölçümler ve kaynakları

| Alan | Değer | Birim | Kaynak | Yöntem |
|---|---|---|---|---|
| dingil_mm | 650 | mm | https://hobbyking.com/en_us/tarot-fy650-iron-man-650-quad-copter-carbon-kit-tl65b01.html | sayfa metni: 'Size motor to motor: 650mm' |
| motor_xy_m | 0.2298 | m | https://hobbyking.com/en_us/tarot-fy650-iron-man-650-quad-copter-carbon-kit-tl65b01.html | dingilden türetildi: 0.325 m yarıçap, quad_x 45° |
| dingil_cad_mm | 610.7 | mm | https://raw.githubusercontent.com/zahirmahammad/rotorSv1/main/CrazyS/rotors_description/meshes/tarot650.stl | CAD'den ölçüldü ama model kimliği teyitsiz → ÇATIŞMA, kayda işlenmedi |
| yerden_alt_cubuklar_mm | 180 | mm | https://hobbyking.com/en_us/tarot-fy650-iron-man-650-quad-copter-carbon-kit-tl65b01.html | sayfa metni: 'Height from ground to lower rods: 180mm' |
| yerden_ust_mm | 220 | mm | https://hobbyking.com/en_us/tarot-fy650-iron-man-650-quad-copter-carbon-kit-tl65b01.html | sayfa metni: 'Height from ground to top: 220mm' |
| bos_kutle_kg | 0.476 | kg | https://hobbyking.com/en_us/tarot-fy650-iron-man-650-quad-copter-carbon-kit-tl65b01.html | sayfa metni: 'Weight: 476g' (robotshop 'only 476 grams') |
| max_pervane_inc | 11 | inc | https://hobbyking.com/en_us/tarot-fy650-iron-man-650-quad-copter-carbon-kit-tl65b01.html | sayfa metni: 'Propeller size: 10~11 inch' |
| mtow_kg | – | kg | – | bulunamadı |
| motor_vida_araligi_mm | – | mm | – | bulunamadı (robotshop forumu: sayı yok) |
| motor_ust_z_m | – | m | – | bulunamadı (yalnız kimliği teyitsiz CAD: +0.038) |
| otopilot_montaj | – | m | – | bulunamadı |
| batarya_montaj | – | m | – | bulunamadı |

## Kayıtta (`veri/saseler`) kalan tahmini alanlar

`batarya_montaj`, `govde_kutu_m`, `govde_yaricap_m`, `hardpointler.z`, `kol_kutle_orani`, `motor_vida_araligi_mm`, `mtow_kg`, `otopilot_montaj`

## Erişilemeyen kaynaklar (sercan'ın makinesinden indirilecek)

- https://grabcad.com/library/tarot-ironman-650-2: erişilemedi (403); bilgi stlfinder sayfasından: https://www.stlfinder.com/model/tarot-ironman-650/5278670
- https://www.printables.com/model/1208928-tarot-iron-man-650-drone-mounts: erişilemedi (403)
- https://www.stlfinder.com/model/tarot-iron-man-650-canopy/6313908: yalnız toplayıcı sayfası
- https://raw.githubusercontent.com/irreligious86/Tarot-IronMan-650/main/README.md: README okundu (boş); dosya listesi 403
