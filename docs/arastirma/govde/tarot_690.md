# Gövde araştırması: Tarot 690 hexacopter (`tarot_690`)

Tarih: 2026-12-12 · Hardpoint kaynağı: **dingilden_turetildi** · CAD yok: **evet** · **CAD yok: parametrik**

Ham veri: [`veri/katalog/cad/tarot_690.json`](../../../veri/katalog/cad/tarot_690.json). Kayıt: [`veri/saseler/tarot_690.json`](../../../veri/saseler/tarot_690.json).

## Özet

CAD yok: parametrik. FY690S için hiçbir açık model, çizim ya da kılavuz bulunamadı. Hardpoint'ler dingilden (690 mm) türetildi.

## Bulunan kaynaklar ve lisans kararları

Lisans kararı `dronev/kesif/lisans.py` kurallarına göre verildi. Lisansı olmayan, GrabCAD'den gelen ya da kökeni belirsiz dosyalar yalnız ölçü referansıdır. Bu dosyalar yalnız /tmp'de açıldı, depoya mesh/CAD dosyası girmedi.

| URL | Biçim | Tam gövde | Lisans (sayfada yazan) | Karar | Erişim | Not |
|---|---|---|---|---|---|---|
| https://www.thingiverse.com/thing:1614606 | STL (parça: Tarot FY 650/680/690 camera mount) | hayır (parça) | okunamadı | olcu_referansi | erişilemedi (403) |  |
| https://manuals.plus/asin/B01D0ZDHUG | kılavuz sayfası (TAROT FY690S) | hayır (parça) | - | olcu_referansi | erişilemedi (site hatası) | Ölçülü çizim içerip içermediği bilinmiyor. |
| https://www.tarotrc.com/ | üretici sitesi | hayır (parça) | - | olcu_referansi | erişilemedi (ağ politikası 403) | TL68C01 kılavuzu bulunamadı. |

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
| 1 | 0.0 | -0.345 | 0.03 | CW |
| 2 | 0.0 | 0.345 | 0.03 | CCW |
| 3 | 0.2988 | 0.1725 | 0.03 | CW |
| 4 | -0.2988 | -0.1725 | 0.03 | CCW |
| 5 | 0.2988 | -0.1725 | 0.03 | CCW |
| 6 | -0.2988 | 0.1725 | 0.03 | CW |

XY yöntemi: dingilden_turetildi. z: TAHMİNİ (kaynak bulunamadı).

## Ölçümler ve kaynakları

| Alan | Değer | Birim | Kaynak | Yöntem |
|---|---|---|---|---|
| dingil_mm | 690 | mm | https://qwinout.com/products/tarot-fy690s-tl68c01-3k-carbon-fiber-6-axle-aircraft-folding-rc-hexacopter-frame-kit-wheelbase-690mm-for-diy-fpv-drone | sayfa başlığı: 'Wheelbase 690mm' (aynı sayfa gövdesi 'Wheelbase 680MM' → çatışma) |
| motor_xy_m | 0.345 | m | https://qwinout.com/products/tarot-fy690s-tl68c01-3k-carbon-fiber-6-axle-aircraft-folding-rc-hexacopter-frame-kit-wheelbase-690mm-for-diy-fpv-drone | dingilden türetildi: hexa_x, 60° adım |
| motor_tutucu | Φ16mm new multi-axis motor mount | - | https://www.robotshop.com/en/tarot-690-folding-carbon-fiber-hexacopter-frame.html | sayfa metni |
| bos_kutle_kg | 0.6 | kg | https://qwinout.com/products/tarot-fy690s-tl68c01-3k-carbon-fiber-6-axle-aircraft-folding-rc-hexacopter-frame-kit-wheelbase-690mm-for-diy-fpv-drone ; https://rcdrone.top/products/tarot-fy690s-hexacopter-drone-tl68c01 | sayfa metni: 'the entire chassis weighs only 600 grams', 'Weight 600g' |
| max_pervane_inc | 13 | inc | https://qwinout.com/products/tarot-fy690s-tl68c01-3k-carbon-fiber-6-axle-aircraft-folding-rc-hexacopter-frame-kit-wheelbase-690mm-for-diy-fpv-drone | sayfa metni: 'Propellers: 11-13 inch carbon fiber' |
| mtow_kg | – | kg | – | bulunamadı |
| motor_vida_araligi_mm | – | mm | – | bulunamadı |
| motor_ust_z_m | – | m | – | bulunamadı |
| otopilot_montaj | – | m | – | bulunamadı |
| batarya_montaj | – | m | – | bulunamadı |

## Kayıtta (`veri/saseler`) kalan tahmini alanlar

`batarya_montaj`, `carpisma_kutusu_m`, `frame_duzeni`, `govde_kutu_m`, `govde_yaricap_m`, `hardpointler.z`, `kol_kutle_orani`, `motor_vida_araligi_mm`, `mtow_kg`, `otopilot_montaj`

## Erişilemeyen kaynaklar (sercan'ın makinesinden indirilecek)

- https://www.thingiverse.com/thing:1614606: erişilemedi (403)
- https://manuals.plus/asin/B01D0ZDHUG: erişilemedi (site hatası)
- https://www.tarotrc.com/: erişilemedi (ağ politikası 403)
