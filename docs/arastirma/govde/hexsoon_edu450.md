# Gövde araştırması: Hexsoon EDU-450 (`hexsoon_edu450`)

Tarih: 2026-12-12 · Hardpoint kaynağı: **dingilden_turetildi** · CAD yok: **evet** · **CAD yok: parametrik**

Ham veri: [`veri/katalog/cad/hexsoon_edu450.json`](../../../veri/katalog/cad/hexsoon_edu450.json). Kayıt: [`veri/saseler/hexsoon_edu450.json`](../../../veri/saseler/hexsoon_edu450.json).

## Özet

CAD yok: parametrik. CubePilot dokümanının 3D baskı sayfasındaki EDU450 eki indirilemedi (içeriği bilinmiyor). `edu450-lights` deposu (CERN-OHL-P-2.0/MIT) gövdenin plaka yüksekliklerini veriyor (yığın 43.3 mm), ama gövde modelinin kendisi o depoda yok. Hardpoint'ler dingilden (450 mm) türetildi.

## Bulunan kaynaklar ve lisans kararları

Lisans kararı `dronev/kesif/lisans.py` kurallarına göre verildi. Lisansı olmayan, GrabCAD'den gelen ya da kökeni belirsiz dosyalar yalnız ölçü referansıdır. Bu dosyalar yalnız /tmp'de açıldı, depoya mesh/CAD dosyası girmedi.

| URL | Biçim | Tam gövde | Lisans (sayfada yazan) | Karar | Erişim | Not |
|---|---|---|---|---|---|---|
| https://docs.cubepilot.org/3d-printing/hexsoon-multirotor-frame | bilinmiyor (sayfa ekleri /files/7ECRxUyQjkrdPe5y1xlE, llms-full'da /files/TNUZBbuZ55WtsDdm9cZh; görsel adı 'EDU450 3D.jpg') | hayır (parça) | sayfada lisans yazmıyor | olcu_referansi | erişilemedi (ek bağlantısı 404, docs.cubepilot.org curl'e kapalı) | 'CubePilot Multirotor Frame' 3D baskı sayfası; büyük olasılıkla Cube montaj parçası, tam gövde olup olmadığı bilinmiyor. sercan'ın tarayıcısından indirilmeli. |
| https://raw.githubusercontent.com/johncarl81/edu450-lights/main/hardware/design.py | Python sabitleri (gövde Z ölçüleri; ayrı gövde modelinden) | hayır (parça) | hardware/: CERN-OHL-P-2.0, yazılım: MIT (LICENSE.md) | olcu_referansi | indirildi (design.py, README) | PLATE_TOP_Z=-41.7804, PLATE_UNDERSIDE_Z=-43.2804, TOP_PLATE_UNDERSIDE_Z=-1.78 (kit Z, üst plaka üstü 0). docs/BUILDING.md: 'frame meshes come from a separate airframe model that is not in this repository' → asıl gövde modeli erişilemedi. |
| https://docs.cubepilot.org/llms-full.txt/1 | poster görselleri ('CubePilot Ecosystem Edu450 Reference Design', 8 dil) | hayır (parça) | cc-by-NC-nd 4.0 | uygun_degil | yalnız metin okundu | NC+ND; yalnız görsel poster. |
| https://cults3d.com/en/3d-model/gadget/hexsoon-edu450-custom-airframe-mount-plates | STL (parça: mount plates) | hayır (parça) | okunamadı | olcu_referansi | erişilemedi (403) |  |
| https://github.com/dronsEETAC/GuiaHexsoonEDU450 | montaj kılavuzu (metin + görsel) | hayır (parça) | yok | olcu_referansi | README okundu | Motor yönü teyidi: beyaz noktalı (CCW) pervaneler 1 ve 2 numaralı motorlarda → ArduPilot quad_x. |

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
| 1 | 0.1591 | -0.1591 | 0.03 | CCW |
| 2 | -0.1591 | 0.1591 | 0.03 | CCW |
| 3 | 0.1591 | 0.1591 | 0.03 | CW |
| 4 | -0.1591 | -0.1591 | 0.03 | CW |

XY yöntemi: dingilden_turetildi. z: TAHMİNİ (kaynak bulunamadı).

## Ölçümler ve kaynakları

| Alan | Değer | Birim | Kaynak | Yöntem |
|---|---|---|---|---|
| dingil_mm | 450 | mm | https://docs.cubepilot.org/user-guides/cubepilot-ecosystem/cubepilot-partners/hexsoon/multirotor-frame/edu-450 | sayfa metni: 'Wheelbase: 450mm' |
| motor_xy_m | 0.1591 | m | https://docs.cubepilot.org/user-guides/cubepilot-ecosystem/cubepilot-partners/hexsoon/multirotor-frame/edu-450 | dingilden türetildi: quad_x 45° (altigator: 'Quadrotor (4 motors in X)') |
| boyut_mm | 360, 360, 260 | mm | https://docs.cubepilot.org/user-guides/cubepilot-ecosystem/cubepilot-partners/hexsoon/multirotor-frame/edu-450 | sayfa metni: 'Size: 360*360*260mm' |
| plaka_yigini_m | 0.0433 | m | https://raw.githubusercontent.com/johncarl81/edu450-lights/main/hardware/design.py | ölçü dosyası: üst plaka üstü 0, alt plaka altı -43.28 mm |
| stack_delik_mm | 30.5 | mm | https://raw.githubusercontent.com/johncarl81/edu450-lights/main/hardware/README.md | sayfa metni: '30.5 × 30.5 stack pattern' |
| bos_kutle_kg | 0.87 | kg | https://docs.cubepilot.org/user-guides/cubepilot-ecosystem/cubepilot-partners/hexsoon/multirotor-frame/edu-450 | sayfa metni: 'Weight: 870g (without battery)' — motor/ESC/pervane DAHİL (toplu-rapor-notlari) |
| max_faydali_yuk_kg | 0.96 | kg | https://docs.cubepilot.org/user-guides/cubepilot-ecosystem/cubepilot-partners/hexsoon/multirotor-frame/edu-450 | sayfa metni: 'Max Payload: 960g (without battery)' |
| pervane | T-MOTOR T1045II (10x4.5) | - | https://docs.cubepilot.org/user-guides/cubepilot-ecosystem/cubepilot-partners/hexsoon/multirotor-frame/edu-450 | kit pervanesi; üretici maksimumu bulunamadı |
| mtow_kg | – | kg | – | bulunamadı (sayfada yalnız boş kütle + max yük var) |
| motor_vida_araligi_mm | – | mm | – | bulunamadı (motor HS2216) |
| motor_ust_z_m | – | m | – | bulunamadı (kollar 'teardrop arms with upward tilt', https://www.onedrone.com/store/d-diy/d-frames-and-parachutes/drone-frames/proficnc-hex-hexsoon-edu-450-v2-frame-kit.html) |
| otopilot_montaj | – | m | – | bulunamadı |
| batarya_montaj | – | m | – | bulunamadı |

## Kayıtta (`veri/saseler`) kalan tahmini alanlar

`batarya_montaj`, `govde_kutu_m`, `govde_yaricap_m`, `hardpointler.z`, `kol_kutle_orani`, `max_pervane_inc`, `motor_vida_araligi_mm`, `mtow_kg`, `otopilot_montaj`

## Erişilemeyen kaynaklar (sercan'ın makinesinden indirilecek)

- https://docs.cubepilot.org/3d-printing/hexsoon-multirotor-frame: erişilemedi (ek bağlantısı 404, docs.cubepilot.org curl'e kapalı)
- https://cults3d.com/en/3d-model/gadget/hexsoon-edu450-custom-airframe-mount-plates: erişilemedi (403)
