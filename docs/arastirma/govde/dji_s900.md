# Gövde araştırması: DJI Spreading Wings S900 (hexa) (`dji_s900`)

Tarih: 2026-12-12 · Hardpoint kaynağı: **dingilden_turetildi** · CAD yok: **evet** · **CAD yok: parametrik**

Ham veri: [`veri/katalog/cad/dji_s900.json`](../../../veri/katalog/cad/dji_s900.json). Kayıt: [`veri/saseler/dji_s900.json`](../../../veri/saseler/dji_s900.json).

## Özet

**CAD yok: parametrik.** Açık lisanslı S900 modeli bulunamadı; bulunanlar ücretli/royalty-free pazar modelleri (CGTrader, 3dcadbrowser, Blender Market) ve GrabCAD (erişilemedi). Hardpoint'ler DJI dingilinden (900 mm) türetildi; z ölçülemedi (tahmini 0.03 kaldı). Boş kütle DJI sayılarından türetildi: toplam 3.3 kg − 6×(motor 158 g + pervane 13 g) = 2.274 kg (ESC + iniş takımı dahil); önceki 1.2 kg yalnız merkez gövdeydi.

Görsel: kayıtta `mesh` yok → **parametrik görsel** (gövde kutusu + kollar) kullanılır.

## Bulunan kaynaklar ve lisans kararları

Lisans kararı `dronev/kesif/lisans.py` kurallarına göre: yalnız CC0/CC-BY/CC-BY-SA/MIT/BSD/Apache "kullanilabilir"; lisanssız, GrabCAD, NC, royalty-free/ücretli pazar modelleri ölçü referansı ya da uygun değil. İndirilen dosyalar yalnız /tmp'de açıldı; depoya mesh/CAD dosyası girmedi, yalnız ölçülen koordinatlar girdi. MIT/BSD depolarındaki mesh'lerin ilk kökeni çoğunlukla yazmıyor; lisans depo sahibinin beyanıdır.

| URL | Biçim | Tam gövde | Lisans (sayfada yazan) | Karar | Erişim | Not |
|---|---|---|---|---|---|---|
| https://www.3dcadbrowser.com/3d-model/dji-spreading-wings-s900 | STEP AP214/IGES/MAX/OBJ/FBX/C4D/BLEND | evet | Royalty-free (site lisansı; kaynak dosya yeniden dağıtımı yasak) | uygun_degil | yalnız sayfa okundu (indirme hesap ister) | Yükleyen "martins Ezuma", 2020. |
| https://www.cgtrader.com/3d-print-models/science/engineering/dji-s900-drone | 3D baskı biçimleri (liste yok) | bilinmiyor | Royalty Free License, 30 USD | uygun_degil | yalnız sayfa okundu | Ücretli. |
| https://www.cgtrader.com/3d-models/aircraft/other/dji-s900-camera-drone | görsel model | evet | okunmadı (ücretli pazar) | uygun_degil | yalnız arama sonucu |  |
| https://blendermarket.com/products/dji-s900-hexacopter-drone | BLEND | evet | ücretli pazar lisansı | uygun_degil | yalnız arama sonucu |  |
| https://www.stlfinder.com/model/dji-s900-hex-rotor-drone-gHqDrE7Z/555942 | STL (toplayıcı) | bilinmiyor | sayfa ilgisiz bir CrealityCloud modeline (CC BY-NC-SA) bağlanıyor | uygun_degil | yalnız sayfa okundu | Toplayıcı kaydı güvenilmez. |
| https://github.com/JOCIIIII/A4VAI-Unreal | Unreal varlık betiği (make_s900_pawn.py) | bilinmiyor | okunmadı | olcu_referansi | yalnız kod araması | Unreal/Fab varlığına dayanıyor olabilir. |
| https://manualmachine.com/dji/s900/1380066-user-manual | Kılavuz (metin; s.2 ölçü çizimi metni bozuk: "305mm", "433mm", "12 6mm" okunuyor) | hayır (parça/belge) | DJI telifli | olcu_referansi | yalnız sayfa okundu (WebFetch) | Ölçülü çizimin hangi ölçüye ait olduğu metinden çıkarılamadı → PDF sercan'ın makinesinde açılmalı. |
| https://www.bhphotovideo.com/lit_files/96536.pdf | Kılavuz PDF | hayır (parça/belge) | DJI telifli | olcu_referansi | erişilemedi (curl 403; WebFetch metin çıkaramadı) |  |
| https://www.colorado.edu/iriss/s900 | Spesifikasyon sayfası | hayır (parça/belge) | - | olcu_referansi | önceki keşifte okundu (veri/katalog/sayfalar/dji_s900_colorado.txt) |  |
| https://www.dji.com/spreading-wings-s900/specs | Spesifikasyon | hayır (parça/belge) | DJI | olcu_referansi | okunmadı (www.dji.com yönlendirme) |  |
| https://fuel.gazebosim.org/1.0/models?q=s900 | Gazebo Fuel araması | bilinmiyor | - | olcu_referansi | API okundu: 0 sonuç (s900, s1000, dji, hexa, octo, spreading) |  |
| https://grabcad.com/library?query=<ad> | STEP/SLDPRT/STL (kullanıcı modelleri) | bilinmiyor | GrabCAD (lisans yok; ticari kullanım tasarımcı izni ister) | olcu_referansi | erişilemedi (bu oturumda grabcad.com 403) | Arama sonuçlarında yalnız kullanıcı "likes" sayfaları çıktı; model sayfası okunamadı. |
| https://www.thingiverse.com/search?q=<ad> | STL | bilinmiyor | okunamadı | olcu_referansi | erişilemedi (403) |  |
| https://www.printables.com/search/models?q=<ad> | STL/3MF/STEP | bilinmiyor | okunamadı | olcu_referansi | erişilemedi (403; api.printables.com da 403) |  |

Ayrıca taranıp sonuç vermeyenler: Gazebo Fuel API (`fuel.gazebosim.org/1.0/models?q=`: f450, f330, f550, s900, s1000, s500, qav250, dji, flamewheel, hexa, octo, spreading → DJI/S500/QAV250 kaydı yok; yalnız PX4 x500 ailesi), GitHub depo ve kod araması (`<ad> extension:sdf|dae|stl|step|urdf`), Onshape public (arama sonucunda ilgili belge çıkmadı), AircraftVerse (tasarım-arama üretimi; ticari şase karşılığı yok, uygulanamaz), ArduPilot/PX4 belgeleri (ölçülü çizim yok).

## Hardpoint tablosu

Orijin: merkez gövdenin geometrik merkezi (yatayda plaka merkezi, düşeyde alt plakanın altı ile üst plakanın üstü arasındaki orta düzlem). Eksenler ENU (+X ileri, +Y sol, +Z yukarı). Hardpoint z = motor montaj yüzeyi (motor tabanının oturduğu yüzey; dronev/mesh/hat.py montaj_yuksekligi ile aynı anlam). Yönler ArduPilot düzenine göre (dronev/sabitler.py DUZENLER).

| Motor | x (m) | y (m) | z (m) | Yön |
|---|---|---|---|---|
| 1 | 0.0 | -0.45 | 0.03 | CW |
| 2 | 0.0 | 0.45 | 0.03 | CCW |
| 3 | 0.3897 | 0.225 | 0.03 | CW |
| 4 | -0.3897 | -0.225 | 0.03 | CCW |
| 5 | 0.3897 | -0.225 | 0.03 | CCW |
| 6 | -0.3897 | 0.225 | 0.03 | CW |

XY yöntemi: **dingilden_turetildi**. Montaj noktaları: otopilot [0.0, 0.0, 0.035], batarya [0.0, 0.0, -0.04] (ikisi de `tahmini_alanlar`'da: ölçülen değer plaka yüzeyi, bileşen merkezi değil). Hâlâ tahmini alanlar: `batarya_montaj, govde_kutu_m, hardpointler.z, motor_vida_araligi_mm, otopilot_montaj`.

## Ölçümler ve kaynakları

| Alan | Değer | Birim | Kaynak | Yöntem |
|---|---|---|---|---|
| dingil_mm | 900 | mm | https://www.colorado.edu/iriss/s900 | sayfa metni: "Diagonal Wheelbase 900mm" |
| motor_yaricap_m | 0.45 | m | https://www.colorado.edu/iriss/s900 | dingilden türetildi: hexa_x ±30/±90/±150° |
| motor_montaj_z_m | bulunamadı | m | https://manualmachine.com/dji/s900/1380066-user-manual | kayıtta 0.03 tahmini kaldı |
| kol_uzunlugu_mm | 358 | mm | https://manualmachine.com/dji/s900/1380066-user-manual | sayfa metni: "Frame Arm Length 358mm" |
| merkez_govde_cap_mm | 272 | mm | https://manualmachine.com/dji/s900/1380066-user-manual | sayfa metni: "Center Frame Diameter 272mm" → govde_yaricap_m 0.136 |
| motor_yonleri | DJI: M1,M3,M5 CCW; M2,M4,M6 CW; M1-M2 burun, M4-M5 kuyruk | - | https://manualmachine.com/dji/s900/1380066-user-manual | sayfa metni. Kayıt ArduPilot hexa_x düzenini kullanır (CLAUDE.md); DJI numaralandırmasının saat yönü mü tersi mi olduğu metinden doğrulanamadı → kollar ArduPilot düzenine göre takılmalı |
| batarya_tepsisi_mm | 80x120x200 (en büyük) | mm | https://manualmachine.com/dji/s900/1380066-user-manual | sayfa metni |
| otopilot_montaj | bulunamadı | - | https://manualmachine.com/dji/s900/1380066-user-manual | kılavuz yalnız "PMU yanındaki ayrılmış yer" diyor; konum ölçüsü yok |
| inis_takimi_mm | 460x450x360 | mm | https://manualmachine.com/dji/s900/1380066-user-manual | sayfa metni (carpisma_kutusu yüksekliği 0.36 ile uyumlu) |
| max_pervane_inc | 15 | inç | https://manualmachine.com/dji/s900/1380066-user-manual | DJI pervanesi 1552 (15x5.2); ayrı üst sınır yok |
| motor_vida_araligi_mm | bulunamadı | mm | https://manualmachine.com/dji/s900/1380066-user-manual | motor 4114 (41x14 stator); vida deseni yazmıyor; kayıtta [19,25] tahmini |
| mtow_kg | 8.2 | kg | https://manualmachine.com/dji/s900/1380066-user-manual | sayfa metni: "Takeoff Weight 4.7Kg ~ 8.2Kg" |
| bos_kutle_kg | 2.274 | kg | https://manualmachine.com/dji/s900/1380066-user-manual | türetildi: "Total Weight 3.3Kg" − 6×(motor 158 g + pervane 13 g); ESC ve iniş takımı dahil (ESC kütlesi itki kaydında da varsa küçük çift sayım) |
| kol_kutle_orani | 0.383 | - | https://manualmachine.com/dji/s900/1380066-user-manual | türetildi: 6×(316 − 171 g) / 2274 g (kol 316 g motor+ESC+pervane dahil) |

## Erişilemeyen kaynaklar (sercan'ın makinesinde indirilecek)

- https://www.bhphotovideo.com/lit_files/96536.pdf — erişilemedi (curl 403; WebFetch metin çıkaramadı)
- https://grabcad.com/library?query=<ad> — erişilemedi (bu oturumda grabcad.com 403)
- https://www.thingiverse.com/search?q=<ad> — erişilemedi (403)
- https://www.printables.com/search/models?q=<ad> — erişilemedi (403; api.printables.com da 403)
