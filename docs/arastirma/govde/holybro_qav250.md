# Gövde araştırması: Holybro QAV250 (`holybro_qav250`)

Tarih: 2026-12-12 · Hardpoint kaynağı: **cad_olcum** · CAD yok: **hayır** · **Kullanılabilir lisanslı CAD yok: parametrik**

Ham veri: [`veri/katalog/cad/holybro_qav250.json`](../../../veri/katalog/cad/holybro_qav250.json). Kayıt: [`veri/saseler/holybro_qav250.json`](../../../veri/saseler/holybro_qav250.json).

## Özet

Lisanssız bir tam gövde STL (Imcab/ros2_px4 `QAV250.STL`, motorlar dahil) yalnız **ölçü referansı** olarak /tmp'de açıldı. Önemli bulgu: QAV250 simetrik X değil, **geniş X**: motorlar x=±77.2, y=±98.7 mm (ileri ekseni gövdenin uzun ekseni; köşegen 250.6 mm = Holybro 250 mm; Holybro 198x235 mm dış ölçüsüyle tutarlı). Hardpoint'ler buna göre güncellendi (motor sırası kontrolü ±7° ile geçiyor). Kullanılabilir lisanslı model yok → **görsel parametrik** kalır.

Görsel: kayıtta `mesh` yok → **parametrik görsel** (gövde kutusu + kollar) kullanılır.

## Bulunan kaynaklar ve lisans kararları

Lisans kararı `dronev/kesif/lisans.py` kurallarına göre: yalnız CC0/CC-BY/CC-BY-SA/MIT/BSD/Apache "kullanilabilir"; lisanssız, GrabCAD, NC, royalty-free/ücretli pazar modelleri ölçü referansı ya da uygun değil. İndirilen dosyalar yalnız /tmp'de açıldı; depoya mesh/CAD dosyası girmedi, yalnız ölçülen koordinatlar girdi. MIT/BSD depolarındaki mesh'lerin ilk kökeni çoğunlukla yazmıyor; lisans depo sahibinin beyanıdır.

| URL | Biçim | Tam gövde | Lisans (sayfada yazan) | Karar | Erişim | Not |
|---|---|---|---|---|---|---|
| https://raw.githubusercontent.com/Imcab/ros2_px4/main/src/environment_description/models/qav250/meshes/QAV250.STL | STL ikili (mm, 48 276 üçgen, motorlar dahil, ortalanmamış) | evet | yok (depo lisanssız) | olcu_referansi | indirildi (yalnız /tmp) | Motor merkezleri (±77.2, ±98.7) mm (merkez STL'de (-0.88, 119.58)); motor tabanı z 4.84 mm, yığın 0.25–44.85 mm; gövde şeridi 180x65 mm. |
| https://raw.githubusercontent.com/Imcab/ros2_px4/main/src/environment_description/models/qav250/model.sdf | SDF (Gazebo Harmonic, PX4) | hayır (parça/belge) | yok | olcu_referansi | indirildi (yalnız /tmp) | rotor_0..3 pozları STL ölçümüyle aynı; yorumlar ölçüm yöntemini anlatıyor. |
| https://github.com/Zenrhys/QAV250-Project | dijital ikiz projesi | bilinmiyor | yok | olcu_referansi | yalnız depo araması |  |
| https://github.com/lrvick/QAV250-Parts | parça listesi/aparatlar | bilinmiyor | yok | olcu_referansi | yalnız depo araması |  |
| https://github.com/tannewt/Kyles-QAV250 | belge/kod | hayır (parça/belge) | Apache-2.0 | olcu_referansi | dosya listesi okundu (yalnız README/LICENSE) | CAD yok. |
| https://holybro.com/products/spare-parts-qav250-kit | Ürün sayfası | hayır (parça/belge) | - | olcu_referansi | indirildi (curl) | Çerçeve kiti 148 g, dingil 250, yükseklik 37 mm, kol 3 mm. |
| https://cdn.shopifycdn.net/s/files/1/0604/5905/7341/files/QAV250_Assembly_Guide_en.pdf?v=1721028700 | Montaj kılavuzu PDF | hayır (parça/belge) | Holybro telifli | olcu_referansi | yalnız WebFetch ile okundu | Yalnız parça listesi; ölçü yok. |
| https://docs.px4.io/v1.14/en/frames_multicopter/lumenier_qav250_pixhawk_mini.html | PX4 montaj sayfası (Lumenier QAV250) | hayır (parça/belge) | CC BY 4.0 (PX4 docs) | olcu_referansi | yalnız arama sonucu |  |
| https://www.myminifactory.com/object/21898 | STL ("250 drone frame") | bilinmiyor | okunmadı | olcu_referansi | yalnız arama sonucu | QAV250 olduğu doğrulanmadı. |
| https://grabcad.com/library?query=<ad> | STEP/SLDPRT/STL (kullanıcı modelleri) | bilinmiyor | GrabCAD (lisans yok; ticari kullanım tasarımcı izni ister) | olcu_referansi | erişilemedi (bu oturumda grabcad.com 403) | Arama sonuçlarında yalnız kullanıcı "likes" sayfaları çıktı; model sayfası okunamadı. |
| https://www.thingiverse.com/search?q=<ad> | STL | bilinmiyor | okunamadı | olcu_referansi | erişilemedi (403) |  |
| https://www.printables.com/search/models?q=<ad> | STL/3MF/STEP | bilinmiyor | okunamadı | olcu_referansi | erişilemedi (403; api.printables.com da 403) |  |

Ayrıca taranıp sonuç vermeyenler: Gazebo Fuel API (`fuel.gazebosim.org/1.0/models?q=`: f450, f330, f550, s900, s1000, s500, qav250, dji, flamewheel, hexa, octo, spreading → DJI/S500/QAV250 kaydı yok; yalnız PX4 x500 ailesi), GitHub depo ve kod araması (`<ad> extension:sdf|dae|stl|step|urdf`), Onshape public (arama sonucunda ilgili belge çıkmadı), AircraftVerse (tasarım-arama üretimi; ticari şase karşılığı yok, uygulanamaz), ArduPilot/PX4 belgeleri (ölçülü çizim yok).

## Hardpoint tablosu

Orijin: merkez gövdenin geometrik merkezi (yatayda plaka merkezi, düşeyde alt plakanın altı ile üst plakanın üstü arasındaki orta düzlem). Eksenler ENU (+X ileri, +Y sol, +Z yukarı). Hardpoint z = motor montaj yüzeyi (motor tabanının oturduğu yüzey; dronev/mesh/hat.py montaj_yuksekligi ile aynı anlam). Yönler ArduPilot düzenine göre (dronev/sabitler.py DUZENLER).

| Motor | x (m) | y (m) | z (m) | Yön |
|---|---|---|---|---|
| 1 | 0.0772 | -0.0987 | -0.0177 | CCW |
| 2 | -0.0772 | 0.0987 | -0.0177 | CCW |
| 3 | 0.0772 | 0.0987 | -0.0177 | CW |
| 4 | -0.0772 | -0.0987 | -0.0177 | CW |

XY yöntemi: **cad_olcum**. Montaj noktaları: otopilot [0.0, 0.0, -0.0074], batarya [0.0, 0.0, 0.0223] (ikisi de `tahmini_alanlar`'da: ölçülen değer plaka yüzeyi, bileşen merkezi değil). Hâlâ tahmini alanlar: `batarya_montaj, govde_yaricap_m, kol_kutle_orani, motor_vida_araligi_mm, mtow_kg, otopilot_montaj`.

## Ölçümler ve kaynakları

| Alan | Değer | Birim | Kaynak | Yöntem |
|---|---|---|---|---|
| dingil_mm | 250.6 | mm | https://raw.githubusercontent.com/Imcab/ros2_px4/main/src/environment_description/models/qav250/meshes/QAV250.STL | CAD'den ölçüldü (lisanssız ölçü referansı) |
| dingil_mm_uretici | 250 | mm | https://holybro.com/products/spare-parts-qav250-kit | sayfa metni: "Wheelbase: 250mm" |
| motor_xy_m | x ±0.0772, y ±0.0987 | m | https://raw.githubusercontent.com/Imcab/ros2_px4/main/src/environment_description/models/qav250/meshes/QAV250.STL | CAD'den ölçüldü: z>30 mm motor bölgelerinin sınır kutusu merkezleri |
| motor_montaj_z_m | -0.0177 | m | https://raw.githubusercontent.com/Imcab/ros2_px4/main/src/environment_description/models/qav250/meshes/QAV250.STL | CAD'den ölçüldü: motor tabanı 4.84 mm, yığın 0.25–44.85 mm, orta düzlem 22.55 mm |
| motor_ust_z_m | 0.0141 | m | https://raw.githubusercontent.com/Imcab/ros2_px4/main/src/environment_description/models/qav250/meshes/QAV250.STL | CAD: motor üstü 36.6 mm (bilgi için) |
| motor_yonleri | M1 ön-sağ CCW, M2 arka-sol CCW, M3 ön-sol CW, M4 arka-sağ CW | - | https://raw.githubusercontent.com/Imcab/ros2_px4/main/src/environment_description/models/qav250/model.sdf | ArduPilot quad_x; SDF rotor_0..3 ile aynı |
| otopilot_montaj_z_m | -0.0074 | m | https://raw.githubusercontent.com/Imcab/ros2_px4/main/src/environment_description/models/qav250/meshes/QAV250.STL | CAD: FC yığını tabanı (15.2 mm seviyesi); FC merkezi tahmini |
| batarya_montaj_z_m | 0.0223 | m | https://raw.githubusercontent.com/Imcab/ros2_px4/main/src/environment_description/models/qav250/meshes/QAV250.STL | CAD: üst plaka üstü; pilin üstte durduğu yaygın kullanım, kaynakla doğrulanmadı → tahmini |
| govde_mm | 180x65x44.6 | mm | https://raw.githubusercontent.com/Imcab/ros2_px4/main/src/environment_description/models/qav250/meshes/QAV250.STL | CAD'den ölçüldü (merkez şerit); Holybro "Height: 37mm" ile 7.6 mm fark (STL'de FC/kamera yığını olabilir) |
| boyut_mm_uretici | 198x235x85 (tam kit) | mm | https://holybro.com/products/qav250-kit | sayfa metni |
| max_pervane_inc | 5 | inç | https://holybro.com/products/qav250-kit | sayfa metni: "5” Plastic Props" |
| motor_vida_araligi_mm | bulunamadı | mm | https://holybro.com/products/qav250-kit | motor 2207 KV1950; desen yazmıyor; kayıtta [16,19] tahmini |
| mtow_kg | bulunamadı | kg | https://holybro.com/products/qav250-kit | kayıtta 0.95 tahmini |
| bos_kutle_kg | 0.148 | kg | https://holybro.com/products/spare-parts-qav250-kit | sayfa metni: "SKU510073 QAV250 Frame Kit ... Weight:148g" |
| govde_yaricap_m | bulunamadı | m | https://raw.githubusercontent.com/Imcab/ros2_px4/main/src/environment_description/models/qav250/meshes/QAV250.STL | gövde 180x65 mm dar ve uzun; tek yarıçap modeli uymuyor (çevreleyen yarıçap ~0.095 m pervane kontrolünü yanlış düşürür) → 0.034 tahmini kaldı |

## Erişilemeyen kaynaklar (sercan'ın makinesinde indirilecek)

- https://grabcad.com/library?query=<ad> — erişilemedi (bu oturumda grabcad.com 403)
- https://www.thingiverse.com/search?q=<ad> — erişilemedi (403)
- https://www.printables.com/search/models?q=<ad> — erişilemedi (403; api.printables.com da 403)
