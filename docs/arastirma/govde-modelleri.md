# Aşama 1 araştırması: gövde modelleri ve itki verisi

Tarih: 2026-12-12. Mimari dokümandaki **Aşama 1 (çevrimdışı katalog ve veri hazırlama hattı)** bu raporun konusudur:
1A ham CAD → sadeleştirme → eksen hizalama → hardpoint kaydı ("map once, use forever"),
1B üretici datasheet tablosu → eğri uydurma → kf, km, ω_max kaydı.
Önceki tur (K34) şaseleri yalnız satıcı sayfalarındaki birkaç ölçüden parametrik kutu olarak üretmişti; bu tur her şase için
gerçek 3D model ve teknik çizim kaynakları tek tek araştırıldı ve itki verisi beş kaynak için özel ayrıştırıcılarla toplandı.

Ayrıntılar şase başına `docs/arastirma/govde/<id>.md` ve `veri/katalog/cad/<id>.json`, itki kaynakları için
`docs/arastirma/itki/<kaynak>.md` dosyalarındadır. Depoya hiçbir CAD/mesh dosyası girmedi; yalnız ölçülen koordinatlar,
kaynak URL'leri ve lisans kararları girdi (CLAUDE.md).

## Özet

- **22 şasenin 22'si** araştırıldı, toplam 171 aday kaynak (üretici çizimi, GitHub/Gazebo modeli, GrabCAD, Thingiverse, Printables, Cults3D, Sketchfab, kılavuz PDF'leri) tek tek lisans kararıyla kaydedildi.
- **Açık lisanslı gerçek gövde modeli bulunan 7 şase:** DJI F330, F450, F550 (CTU-MRS BSD-3 / Open-UAV MIT), Holybro X500 V2 (PX4 BSD-3),
  Holybro S500 V2 (DroneSkeleton MIT), Tarot 650 Sport (CTU-MRS BSD-3) ve Readytosky S500 için aynı S500 modeli aday (ürün kimliği teyitsiz).
- **Motor konumu gerçek CAD'den ölçülen 6 şase:** F330 (dingil 328.4 mm), F450 (451.7 mm), F550 (547.1 mm), S500 V2 (469.7 mm),
  QAV250 (geniş X: x ±77.2, y ±98.7 mm; lisanssız STL yalnız ölçü referansı), Tarot 650 Sport (sapma 3.0 mm).
- **CAD yok, parametrik kalan 15 şase** (`cad_yok: true` işaretli): S900, S1000, Foxtech Hover 1, EDU-450, EDU-650, Q680 V3, Chimera7,
  Readytosky S500/ZD550/ZD680, ZD850, Tarot Iron Man 650, 680PRO, FY690S, XS690. Bunlarda motor konumu üreticinin dingil değerinden
  geometrik olarak türetildi ve öyle işaretlendi. 680PRO ve Iron Man için lisanssız CAD'ler ölçü referansı olarak açıldı.
- **İtki verisi:** T-Motor (HTML), Hobbywing (PDF), SunnySky (HTML), UIUC ve APC (pervane verisi) için ayrıştırıcılar yazıldı
  (`dronev/itki_kaynak/`). **38 motor-pervane ikilisi** gerçek tablolardan (5"–22" pervane, 3S/4S/6S), bunların **15'i tork ölçümlü**.
  Ham kaynak sayfaları `veri/ham/kaynak/` altında; her kayıt ağ olmadan bayt bayt yeniden üretilir (testli).
- **km doğrulaması:** UIUC ölçümleri ve APC verisi, tork tablosu olmayan kayıtlarda kullanılan C_P/C_T = 0.40 varsayımının
  12" üstü pervanelerde km'yi %25–40 fazla verdiğini gösterdi; varsayılan çapa bağlı yapıldı (K35).

## 1A: Şase başına sonuç

| Şase | Hardpoint kaynağı | Kullanılabilir / ölçü ref. / toplam aday | En iyi kullanılabilir model (lisans) |
|---|---|---|---|
| [dji_f330](govde/dji_f330.md) | cad_olcum | 4 / 7 / 11 | [f330_arm.dae](https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/master/models/mrs_robots_description/meshes/dji/f330/f330_arm.dae) (BSD 3-Clause License) |
| [dji_f450](govde/dji_f450.md) | cad_olcum | 6 / 11 / 18 | [f450.dae](https://raw.githubusercontent.com/Open-UAV/sitl_gazebo/master/models/f450-1/meshes/f450.dae) (MIT License) |
| [dji_f550](govde/dji_f550.md) | cad_olcum | 4 / 7 / 11 | [dji_f550_central_board.dae](https://raw.githubusercontent.com/ctu-mrs/mrs_uav_gazebo_simulator/master/models/mrs_robots_description/meshes/dji/f550/dji_f550_central_board.dae) (BSD 3-Clause License) |
| [dji_s1000](govde/dji_s1000.md) | dingilden_turetildi (CAD yok) | 0 / 8 / 10 | – |
| [dji_s900](govde/dji_s900.md) | dingilden_turetildi (CAD yok) | 0 / 9 / 14 | – |
| [foxtech_hover1](govde/foxtech_hover1.md) | dingilden_turetildi (CAD yok) | 0 / 1 / 2 | – |
| [hexsoon_edu450](govde/hexsoon_edu450.md) | dingilden_turetildi (CAD yok) | 0 / 4 / 5 | – |
| [hexsoon_edu650](govde/hexsoon_edu650.md) | dingilden_turetildi (CAD yok) | 0 / 2 / 2 | – |
| [hobbyking_q680_v3](govde/hobbyking_q680_v3.md) | dingilden_turetildi (CAD yok) | 0 / 2 / 2 | – |
| [holybro_qav250](govde/holybro_qav250.md) | cad_olcum | 0 / 12 / 12 | – |
| [holybro_s500_v2](govde/holybro_s500_v2.md) | cad_olcum | 4 / 7 / 11 | [arm.scad](https://raw.githubusercontent.com/colgecen/DroneSkeleton/master/arm.scad) (MIT License) |
| [holybro_x500_v2](govde/holybro_x500_v2.md) | dingilden_turetildi | 4 / 8 / 12 | [NXP-HGD-CF.dae](https://raw.githubusercontent.com/PX4/PX4-gazebo-models/main/models/x500_base/meshes/NXP-HGD-CF.dae) (BSD 3-Clause License) |
| [iflight_chimera7](govde/iflight_chimera7.md) | dingilden_turetildi (CAD yok) | 0 / 5 / 10 | – |
| [readytosky_s500](govde/readytosky_s500.md) | dingilden_turetildi (CAD yok) | 1 / 6 / 7 | [DroneSkeleton](https://github.com/colgecen/DroneSkeleton) (MIT License) |
| [readytosky_zd550](govde/readytosky_zd550.md) | dingilden_turetildi (CAD yok) | 0 / 2 / 6 | – |
| [readytosky_zd680](govde/readytosky_zd680.md) | dingilden_turetildi (CAD yok) | 0 / 4 / 4 | – |
| [tarot_650_sport](govde/tarot_650_sport.md) | cad_olcum | 1 / 9 / 10 | [t650](https://github.com/ctu-mrs/mrs_uav_gazebo_simulator/tree/ros2/models/mrs_robots_description/meshes/tarot/t650) (BSD 3-Clause License) |
| [tarot_680pro](govde/tarot_680pro.md) | dingilden_turetildi (CAD yok) | 0 / 8 / 9 | – |
| [tarot_690](govde/tarot_690.md) | dingilden_turetildi (CAD yok) | 0 / 3 / 3 | – |
| [tarot_fy650_ironman](govde/tarot_fy650_ironman.md) | dingilden_turetildi (CAD yok) | 0 / 5 / 5 | – |
| [tarot_xs690](govde/tarot_xs690.md) | dingilden_turetildi (CAD yok) | 0 / 2 / 2 | – |
| [zd850_hexa](govde/zd850_hexa.md) | dingilden_turetildi (CAD yok) | 0 / 5 / 5 | – |

Notlar:
- **Hardpoint z tanımı:** motor **montaj yüzeyi** (dronev/mesh/hat.py ile aynı), orijin gövde plaka yığınının orta düzlemi.
  Motor üst yüzü ölçülebilen yerlerde `olcumler.motor_ust_z_m` olarak ayrıca yazıldı (K35).
- **Kütleler:** S900/S1000 boş şase kütlesi DJI'nin toplam ağırlığından motor+pervane çıkarılarak türetildi (2.274 / 2.832 kg);
  EDU-450/650 sayfa kütleleri motorlar dahil olduğu için inceleme listesinde.
- **Çatışmalar** (insan incelemesi, `docs/toplu-rapor.md`): Iron Man 650 satıcı 650 mm / CAD 611 mm; 680PRO 695/685 mm;
  FY690S 690/680 mm; S500 500 (Readytosky) / 480 (HobbyKing) / 469.8 mm (CAD); Chimera7 175/355 g ve deadcat geometrisi.

## 1B: İtki verisi

| Kaynak | Sayfa yapısı | Ayrıştırıcı | Kayıt | Tork ölçümlü | Not |
|---|---|---|---|---|---|
| T-Motor | HTML tablo (uav-en.tmotor.com) | `itki_kaynak/tmotor.py` | 12 (+4 önceki) | 11 | 91 geçerli blok; 12S/8S tablolar şema hücre sınırı yüzünden dışarıda |
| Hobbywing | PDF (pdftotext) | `itki_kaynak/hobbywing.py` | 10 | 3 | XRotor + M4006 |
| SunnySky | HTML tablo (sabit itki noktaları) | `itki_kaynak/sunnysky.py` | 12 | 0 | 458 blok, 168 kurallarca reddedildi |
| UIUC | statik C_T/C_P dosyaları | `itki_kaynak/uiuc.py` | – | – | 18 pervane: km oranı doğrulaması |
| APC | performans dosyaları | `itki_kaynak/apc.py` | – | – | 20 pervane, V=0 satırları |

Ret kuralları (uydurma yok): R² < 0.98, gaz artarken rpm azalması, ω kapsamı < 1.4×, şemada olmayan hücre (5S/8S/12S),
fiziksel tutarsız tork (τ·ω > 1.02·V·I). Ayrıntı ve tam tablolar `docs/arastirma/itki/`.

## Erişilemeyen kaynaklar (sercan'ın makinesinde indirilecek)

Bu bulut oturumundan aşağıdakilere ulaşılamadı (site 403/Cloudflare, giriş gerekli veya oturum ağ politikası). Öncelik sırasıyla:
1. Holybro X500 V2 STEP (docs.holybro.com download sayfası, gitbook eki) ve S500 V2 3D CAD.
2. GrabCAD: Tarot Ironman 650, Tarot 680 Hexacopter Frame ve DJI S900/S1000, ZD550/680/850, Q680 aramaları (lisansları belirsiz: yalnız ölçü referansı olur).
3. Thingiverse ve Printables (ör. Printables 1436460 DJI F550) model sayfaları; lisans sayfada teyit edilmeli.
4. CubePilot Hexsoon EDU-450/650 3D baskı ekleri; tarotrc.com, hexsoon.com üretici siteleri.
5. DJI kılavuz PDF'leri (dl.djicdn.com) ve S900 kılavuzundaki ölçü çizimi (görsel).
6. SunnySky'nin yalnız görsel tablolu sayfaları (V3508, X3108, X4108): OCR gerekir.

Her biri şase notlarında URL'siyle listelidir. İndirildiğinde `dronev mesh` / `dronev kesfet --metin` ile aynı hattan işlenir.

## Açık kararlar ve sonraki adımlar

1. **Parçalı mesh desteği:** CTU-MRS (F330, F550, T650) ve DroneSkeleton (S500) gövdeleri parça + poz olarak geliyor; `dronev mesh` tek dosya alıyor.
   Parça listesini pozlarıyla birleştiren adım eklenirse 4 şase daha gerçek görsele geçer.
2. **F450 için MIT mesh (12.7 MB):** kayda bağlanabilir; testlerin indirmeye bağımlı olmaması için önbellek/işaret gerekir.
3. **Hücre şeması:** 5S/8S/12S eklenirse T-Motor/SunnySky/Hobbywing'in 140+ geçerli tablosu daha kullanılabilir.
4. **Parça seçimi** şu an yalnız itki oranına bakıyor; üreticinin önerdiği motor sınıfı (ör. S900 için 4114 400KV 6S) dikkate alınmalı.
5. **Küçük FPV şaseleri** (QAV250, Chimera7, F330): gerçek itki tablolarıyla itki oranı %25'in altında kalıyor; kapı kuralı (K28) bu sınıf için gözden geçirilmeli.
