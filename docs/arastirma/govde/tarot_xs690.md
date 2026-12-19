# Gövde araştırması: Tarot XS690 (`tarot_xs690`)

Tarih: 2026-12-12 · Hardpoint kaynağı: **dingilden_turetildi** · CAD yok: **evet** · **CAD yok: parametrik**

Ham veri: [`veri/katalog/cad/tarot_xs690.json`](../../../veri/katalog/cad/tarot_xs690.json). Kayıt: [`veri/saseler/tarot_xs690.json`](../../../veri/saseler/tarot_xs690.json).

## Özet

CAD yok: parametrik. XS690 (TL69A01) için hiçbir model ya da çizim bulunamadı. Hardpoint'ler dingilden (690 mm) türetildi. Boş kütle Flyingtech'in birimsiz 'Weight: 675' değerinden 0.675 kg yapıldı (tahmini olarak kalıyor).

## Bulunan kaynaklar ve lisans kararları

Lisans kararı `dronev/kesif/lisans.py` kurallarına göre verildi. Lisansı olmayan, GrabCAD'den gelen ya da kökeni belirsiz dosyalar yalnız ölçü referansıdır. Bu dosyalar yalnız /tmp'de açıldı, depoya mesh/CAD dosyası girmedi.

| URL | Biçim | Tam gövde | Lisans (sayfada yazan) | Karar | Erişim | Not |
|---|---|---|---|---|---|---|
| https://www.tarotrc.com/ | üretici sitesi | hayır (parça) | - | olcu_referansi | erişilemedi (ağ politikası 403) | TL69A01 kılavuzu/çizimi bulunamadı. |
| https://robu.in/product/tarot-xs690-frame-tl69a01-multi-copter-frame/ | satıcı sayfası | hayır (parça) | - | olcu_referansi | okundu, teknik ölçü yok |  |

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
| 1 | 0.244 | -0.244 | 0.03 | CCW |
| 2 | -0.244 | 0.244 | 0.03 | CCW |
| 3 | 0.244 | 0.244 | 0.03 | CW |
| 4 | -0.244 | -0.244 | 0.03 | CW |

XY yöntemi: dingilden_turetildi. z: TAHMİNİ (kaynak bulunamadı).

## Ölçümler ve kaynakları

| Alan | Değer | Birim | Kaynak | Yöntem |
|---|---|---|---|---|
| dingil_mm | 690 | mm | https://www.flyingtech.co.uk/product/tarot-xs690-long-endurance-cf-foldable-quadcopter-frame ; https://rcdrone.top/products/tarot-xs690-tl69a01-sport-quadcopter-industrial-drone ; https://www.3dxr.co.uk/multirotor-c3/multirotor-frames-c97/tarot-xs690-carbon-fibre-foldable-quadcopter-frame-with-retractable-landing-gear-tl69a01-p3433 | sayfa metni: 'Wheelbase: 690mm' |
| motor_xy_m | 0.244 | m | https://www.flyingtech.co.uk/product/tarot-xs690-long-endurance-cf-foldable-quadcopter-frame | dingilden türetildi: quad_x 45° |
| bos_kutle_kg | 0.675 | kg | https://www.flyingtech.co.uk/product/tarot-xs690-long-endurance-cf-foldable-quadcopter-frame | sayfa metni: 'Weight: 675' (BİRİM YAZMIYOR; g varsayıldı, tartımla teyit gerekir) |
| max_pervane_inc | 17 | inc | https://www.flyingtech.co.uk/product/tarot-xs690-long-endurance-cf-foldable-quadcopter-frame | sayfa metni: 'Carbon Fiber 14-17 inch Propellers' |
| faydali_yuk_ray_mm | 10 | mm | https://www.flyingtech.co.uk/product/tarot-xs690-long-endurance-cf-foldable-quadcopter-frame | sayfa metni: 'Payload mount rail: 10mm' |
| mtow_kg | – | kg | – | bulunamadı |
| motor_vida_araligi_mm | – | mm | – | bulunamadı |
| motor_ust_z_m | – | m | – | bulunamadı |
| otopilot_montaj | – | m | – | bulunamadı |
| batarya_montaj | – | m | – | bulunamadı |

## Kayıtta (`veri/saseler`) kalan tahmini alanlar

`batarya_montaj`, `bos_kutle_kg`, `carpisma_kutusu_m`, `govde_kutu_m`, `govde_yaricap_m`, `hardpointler.z`, `kol_kutle_orani`, `motor_vida_araligi_mm`, `mtow_kg`, `otopilot_montaj`

## Erişilemeyen kaynaklar (sercan'ın makinesinden indirilecek)

- https://www.tarotrc.com/: erişilemedi (ağ politikası 403)
