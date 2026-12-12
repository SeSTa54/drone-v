# Gövde araştırması: Hexsoon EDU-650 (`hexsoon_edu650`)

Tarih: 2026-12-12 · Hardpoint kaynağı: **dingilden_turetildi** · CAD yok: **evet** · **CAD yok: parametrik**

Ham veri: [`veri/katalog/cad/hexsoon_edu650.json`](../../../veri/katalog/cad/hexsoon_edu650.json). Kayıt: [`veri/saseler/hexsoon_edu650.json`](../../../veri/saseler/hexsoon_edu650.json).

## Özet

CAD yok: parametrik. CubePilot 3D baskı sayfasındaki EDU650 eki indirilemedi. Dingil artık CubePilot dokümanında sayıyla yazıyor (650 mm); hardpoint XY tahmini değil, dingilden türetildi.

## Bulunan kaynaklar ve lisans kararları

Lisans kararı `dronev/kesif/lisans.py` kurallarına göre verildi. Lisansı olmayan, GrabCAD'den gelen ya da kökeni belirsiz dosyalar yalnız ölçü referansıdır. Bu dosyalar yalnız /tmp'de açıldı, depoya mesh/CAD dosyası girmedi.

| URL | Biçim | Tam gövde | Lisans (sayfada yazan) | Karar | Erişim | Not |
|---|---|---|---|---|---|---|
| https://docs.cubepilot.org/3d-printing/hexsoon-multirotor-frame | bilinmiyor (sayfa ekleri /files/0pTHUHKLb5k2s0DgdmUu, llms-full'da /files/vJoQoXM2Q7PBA1OxyuTa) | hayır (parça) | sayfada lisans yazmıyor | olcu_referansi | erişilemedi (ek bağlantısı 404, docs.cubepilot.org curl'e kapalı) | 'CubePilot Multirotor Frame' EDU650 bölümü; büyük olasılıkla Cube montaj parçası. sercan'ın tarayıcısından indirilmeli. |
| https://github.com/BUT-DRONE-RESEARCH-CENTER/hexsoon-edu650 | depo (7 KB, dil yok) | hayır (parça) | yok | olcu_referansi | README 404, dosya listesi 403 | Boyutu nedeniyle model içermesi olası değil. |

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
| dingil_mm | 650 | mm | https://docs.cubepilot.org/user-guides/cubepilot-ecosystem/cubepilot-partners/hexsoon/multirotor-frame/td-650 ; https://ardupilot.org/copter/docs/reference-frames-hexsoon-td650.html | sayfa metni: 'Wheelbase: 650mm' / '650mm Carbon Fiber frame' |
| motor_xy_m | 0.2298 | m | https://docs.cubepilot.org/user-guides/cubepilot-ecosystem/cubepilot-partners/hexsoon/multirotor-frame/td-650 | dingilden türetildi: quad_x 45° (altigator: 'Quadrotor (4 motors in X)') |
| boyut_mm | 500, 500, 400 | mm | https://docs.cubepilot.org/user-guides/cubepilot-ecosystem/cubepilot-partners/hexsoon/multirotor-frame/td-650 | sayfa metni (yaklaşık); altigator 500x500x330, unmannedtech V2 502x706x330 → çatışma |
| bos_kutle_kg | 1.595 | kg | https://docs.cubepilot.org/user-guides/cubepilot-ecosystem/cubepilot-partners/hexsoon/multirotor-frame/td-650 | sayfa metni: '1595 g without battery' — motor/ESC/pervane DAHİL |
| max_faydali_yuk_kg | 1.0 | kg | https://docs.cubepilot.org/user-guides/cubepilot-ecosystem/cubepilot-partners/hexsoon/multirotor-frame/td-650 | sayfa metni: 'Max payload 1000 g without battery' |
| max_pervane_inc | 15 | inc | https://docs.cubepilot.org/user-guides/cubepilot-ecosystem/cubepilot-partners/hexsoon/multirotor-frame/td-650 ; https://ardupilot.org/copter/docs/reference-frames-hexsoon-td650.html | kit pervanesi T-MOTOR MF1503 (15x5) |
| batarya | 6S 12000 mAh, 1545 g | - | https://www.unmannedtechshop.co.uk/products/hexsoon-td-650-teardrop-energy-saving-aerodynamic-drone-development-platform-v2 | sayfa metni |
| mtow_kg | – | kg | – | bulunamadı (sayfa toplamı: 1.595 + 1.0 + 1.545 = 4.14 kg hesaplanabilir, üretici MTOW'u değil) |
| motor_vida_araligi_mm | – | mm | – | bulunamadı (motor HS4012) |
| motor_ust_z_m | – | m | – | bulunamadı |
| otopilot_montaj | – | m | – | bulunamadı ('direct mounting screws on the standard carrier board', ArduPilot) |
| batarya_montaj | – | m | – | bulunamadı |

## Kayıtta (`veri/saseler`) kalan tahmini alanlar

`batarya_montaj`, `govde_kutu_m`, `govde_yaricap_m`, `hardpointler.z`, `kol_kutle_orani`, `motor_vida_araligi_mm`, `mtow_kg`, `otopilot_montaj`

## Erişilemeyen kaynaklar (sercan'ın makinesinden indirilecek)

- https://docs.cubepilot.org/3d-printing/hexsoon-multirotor-frame: erişilemedi (ek bağlantısı 404, docs.cubepilot.org curl'e kapalı)
- https://github.com/BUT-DRONE-RESEARCH-CENTER/hexsoon-edu650: README 404, dosya listesi 403
