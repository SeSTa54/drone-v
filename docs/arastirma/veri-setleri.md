# Araştırma 1: Veri setleri (3D model + parça verisi)

Tarih: 2026-12-12 · Durum: ilk tur · Kapsam: yalnızca **veri kaynakları**. 3D → SDF dönüşüm yöntemleri ayrı
bir araştırmanın konusudur.

Bu rapor üç soruya cevap verir:

1. Açık lisanslı drone/İHA ve parça 3D modelleri nereden alınır, hangileri depoda/üründe kullanılabilir?
2. Motor, pervane ve batarya için hangi veri kaynakları var, `kf`, `km`, `ωmax` türetmeye uygunlar mı?
3. F450 gibi referans şaseler için hazır CAD/mesh var mı?

Bu sürüm, ana plan thread'indeki alt ajanın taslağıyla (`/mnt/project-files/iha-ajanlar/taslak-veri-setleri.md`)
birleştirilmiştir; taslaktan alınan önemli iddialar yeniden kontrol edildi (aşağıda "teyit edildi" notları).

Lisans değerlendirmeleri hukuki görüş değildir; her dosya indirilirken kendi sayfasındaki lisans yeniden kontrol edilir
ve `kaynak`, `erisim_tarihi`, `lisans_notu` alanlarına yazılır (K20).

---

## Kısa sonuç

| Soru | Cevap |
|---|---|
| Doğrudan kullanılabilir 3D model kaynağı | **PX4-gazebo-models (BSD-3)** ve **Bitcraze crazyflie-simulation (MIT)**. İkisi de Gazebo'ya hazır mesh içerir. |
| Kullanıcı başına lisanslı (filtreyle kullanılabilir) | Printables, Thingiverse, Sketchfab, Objaverse, Gazebo Fuel: **yalnız CC0 / CC-BY / CC-BY-SA / açık donanım lisanslı** kayıtlar alınır, NC ve "Standard" lisanslar alınmaz. |
| Kullanılmamalı (depo/ürün için) | GrabCAD (ticari kullanım tasarımcı izni ister), CGTrader/Cults ücretli modeller, lisansı yazmayan modeller, `ardupilot_gz` (GPL-3, kopyalanmaz). |
| kf/km için en iyi kaynak | **UIUC Propeller Database** (C_T, C_P; km'yi doğrudan verir) + **üretici itki tabloları**. Yeni T-Motor sayfalarında tork sütunu da var (ör. AIR2216II KV920 + T1045 @16 V) → kf, km, ωmax tek kaynaktan. |
| Büyük, açık lisanslı CAD veri seti | **AircraftVerse** (Zenodo, CC BY 4.0): 27 714 elektrikli hava aracı tasarımı, her biri STEP + STL + kütle/performans JSON'u. |
| Tork (km) ölçümü olan motor+pervane verisi | **Tyto Robotics veritabanı** (itki + tork + rpm; indirme ve lisans belirsiz → yalnız çapraz kontrol), **IEEE DataPort BLDC seti** (CC-BY 4.0, üyelik gerekir). |
| F450 hazır CAD | Resmî DJI CAD yok. Topluluk modelleri var ama lisansları ya belirsiz ya ticari değil. **Öneri:** F450'yi kendi parametrik geometrimizle (DJI kılavuzundaki ölçülerle) üretmek; mesh görsel amaçlı ve isteğe bağlı kalır. |
| Yakın referans şase | **Holybro X500 (PX4 x500 modeli)**: BSD-3 mesh hazır, PX4'ün varsayılan aracı; F450 ile aynı sınıf. İlk mesh'li örnek için en düşük riskli seçenek. |

---

## 1. 3D model kaynakları

### 1.1 Simülasyon model depoları (Gazebo'ya hazır)

| Kaynak | Lisans | Format | İçerik / kalite | Kullanılabilirlik |
|---|---|---|---|---|
| [PX4-gazebo-models](https://github.com/PX4/PX4-gazebo-models) ([LICENSE](https://raw.githubusercontent.com/PX4/PX4-gazebo-models/main/LICENSE)) | **BSD-3-Clause** | SDF + `.dae` gövde/motor, `.stl` pervane | x500 ailesi (`x500_base`: `NXP-HGD-CF.dae` gövde, `5010Base.dae`/`5010Bell.dae` motor, `1345_prop_cw/ccw.stl`), rc_cessna, standard_vtol, advanced_plane, quadtailsitter, tiltrotor, rover'lar ([PX4 Gazebo belgesi](https://docs.px4.io/main/en/sim_gazebo_gz/)). Gerçek kit (NXP HoverGames / Holybro X500) geometrisi, düşük poligon, Harmonic'te çalışıyor. | **Evet** (ticari dahil, telif notu korunur). Depoya kopyalamak yerine `model://x500_base/meshes/...` ile PX4 ağacından referans vermek tercih edilir (mesh depoya girmez kuralı). |
| [Gazebo Fuel – PX4 hesabı](https://app.gazebosim.org/PX4) | Model başına; PX4 modelleri yukarıdaki depodan otomatik yüklenir ([PX4 belgesi](https://docs.px4.io/v1.18/ko/sim_gazebo_gz/gazebo_models)) | Fuel paketi (SDF + mesh) | Aynı modeller. | Evet (BSD-3). |
| [Gazebo Fuel – genel](https://app.gazebosim.org/) | Her model kendi lisansını taşır; Fuel tek tip lisans dayatmaz ([Fuel telif notu](https://gazebosim.org/docs/all/fuel_copyright/)) | Fuel paketi | Topluluk araçları; kalite değişken, eski Classic eklentili modeller çok. | Model başına kontrol; yalnız CC0/CC-BY/BSD/Apache/MIT. Not: bu oturumun ağı `fuel.gazebosim.org`'a izin vermiyor, otomatik indirme VM'den yapılır. |
| [Bitcraze crazyflie-simulation](https://www.bitcraze.io/documentation/repository/crazyflie-simulation/main/functional_areas/meshes/) | **MIT** ([LICENSE](https://raw.githubusercontent.com/bitcraze/crazyflie-simulation/main/LICENSE)) | `.blend`, `.dae` (pervaneler ayrı), `.stl` | Crazyflie 2.x nano drone, Blender'da düşük poligon. UIUC'de pervane verisi de var (bkz. 2.1). | **Evet.** Mesh + itki verisi birlikte olan tek açık örnek; küçük ölçek testi için iyi. |
| [ArduPilot/ardupilot_gazebo](https://www.github.com/ArduPilot/ardupilot_gazebo) | **LGPL-3** ([LICENSE.md](https://raw.githubusercontent.com/ArduPilot/ardupilot_gazebo/main/LICENSE.md)) | SDF + mesh (iris, zephyr vb.) | Harmonic destekli resmî eklenti deposu. | Referans; mesh/şablon alıntısında kaynak + lisans dosyada yazılır (CLAUDE.md). |
| [ArduPilot/ardupilot_gz](https://www.github.com/ArduPilot/ardupilot_gz) | **GPL-3** | ROS 2 paketleri + iris varyantları | | **Kopyalanmaz**, yalnız okunur (CLAUDE.md GPL kuralı). |
| [HF quadrotor_assets](https://huggingface.co/datasets/dwl1437/quadrotor_assets) | Lisans belirtilmemiş | USD, URDF, DAE, OBJ | Kütle/atalet listeli quad varlıkları | **Kullanılmaz** (lisans yok). |
| [ArduPilot/SITL_Models](https://github.com/ArduPilot/SITL_Models) | Depo sayfasında lisans yok | `Gazebo/models`, `Gazebo/worlds`, `Gazebo/config` | Çok sayıda topluluk aracı (uçak, VTOL, özel çerçeveler). | Lisans belirsiz → **kullanılmaz**, yalnız fikir referansı. |

### 1.2 Topluluk 3D model siteleri

| Kaynak | Lisans modeli | Format | Kalite | Değerlendirme |
|---|---|---|---|---|
| [Printables](https://www.printables.com/) ([kullanım koşulları §2.3](https://www.prusa3d.com/page/printables-com-terms-of-service_231249/)) | Yükleyen seçer: CC, GNU, BSD, Apache, CERN OHL, "Standard Digital File", ticari lisanslar | STL, 3MF, bazen STEP | Baskı odaklı; kütle/malzeme bilgisi yok, parça bazlı | Lisans filtresiyle kullanılabilir. Örnek: [DJI F450 alt plaka](https://www.printables.com/model/96984-dji-f450-bottom-plate-naze32-mount-30x30) → sayfada belirli lisans yok ve "ticari değil" yazıyor → **alınmaz**. |
| [Thingiverse](https://www.thingiverse.com/) | Yükleyen seçer (çoğunlukla CC; NC çok yaygın) | STL, bazen SCAD/STEP | Değişken | Yalnız CC0/CC-BY/CC-BY-SA kayıtlar. |
| [Sketchfab](https://sketchfab.com/) ([lisanslar](https://sketchfab.com/licenses), [Download API](https://api.sketchfab.com/developers/download-api)) | Ücretsizlerde CC lisansları ya da Sketchfab "Standard" lisansı; Standard + NoAI etiketi yapay zekâ veri toplamayı sözleşmeyle yasaklar ([blog](https://sketchfab.com/blogs/community/restricting-generative-ai-use-of-free-models)) | glTF/GLB, kaynak formatlar | Görsel kalite yüksek, mühendislik ölçüsü güvenilmez (ölçek/eksen keyfi) | Yalnız görsel mesh için, yalnız CC0/CC-BY. Download API giriş + atıf kuralı ister. |
| [GrabCAD Community](https://grabcad.com/library) ([kullanım](https://help.grabcad.com/article/246-how-can-models-be-used-and-shared)) | Belirli lisans yok; "genelde kişisel kullanım", ticari kullanım tasarımcının **açık izni** ister | STEP, IGES, SLDPRT, STL | Mühendislik CAD'i, ölçüler çoğunlukla doğru; F450/X500 benzeri çok model var | **Depoya/ürüne girmez.** Kişisel ölçü referansı olarak bakılabilir. |
| [Onshape public belgeleri](https://www.onshape.com/) | Ücretsiz planda belgeler herkese açık; açık lisans beyanı belge sahibine bağlı ([forum tartışması](https://forum.onshape.com/discussion/5863/who-owns-the-intellectual-property-of-items-designed-using-the-free-online-version-of-onshape)) | Onshape → STEP/STL/Parasolid dışa aktarım | Parametrik, ölçü doğru | Yalnız açık lisans beyanı olan belgeler. Kendi F450 parametrik modelimizi Onshape'te tutmak bir seçenek. |
| CGTrader, Cults3D, TurboSquid | Çoğu ücretli / kısıtlı | Çeşitli | Görsel | Kullanılmaz (lisans kuralı). |

### 1.3 Açık donanım şaseler (STEP dahil)

| Kaynak | Lisans | Format | Not |
|---|---|---|---|
| [goodrobots/devFrame](https://goodrobots.github.io/devFrame) ([fork](https://github.com/alexseysua/devFrame)) | **CERN OHL v1.2** | STEP + STL | 300–500 sınıfı quad (Stretch X, Hybrid X, H); F450 sınıfına en yakın açık STEP. Yarım kalmış proje. |
| [MTU Open Source Quadcopter](https://openhardware.eit.mtu.edu/?p=45) | Açık donanım projesi; lisans dosyada teyit edilecek | OpenSCAD/STL | Akademik, baskıyla üretilen gövde. |
| [Bitcraze Crazyflie](https://www.bitcraze.io/open-source-philosophy/) | MIT (simülasyon mesh'leri) | DAE/STL/BLEND | Nano ölçek. |

### 1.4 Akademik / büyük ölçekli 3D veri setleri

| Kaynak | Lisans | Uygunluk |
|---|---|---|
| [Objaverse 1.0](https://huggingface.co/datasets/allenai/objaverse) | Veri seti ODC-By; nesne başına CC-BY (~721 bin), CC-BY-SA, CC0, CC-BY-NC(-SA) | "drone/quadcopter" etiketli görsel modeller içerir (sayı sayılmadı); ölçü/kütle yok, kaynak Sketchfab olduğu için yukarıdaki etik/lisans tartışması geçerli. Yalnız görsel mesh, yalnız CC0/CC-BY. |
| [AircraftVerse](https://zenodo.org/record/6525446) ([makale](https://arxiv.org/pdf/2306.05562)) | **CC BY 4.0** (teyit edildi) | 27 714 tasarım, 12.3 GB; tasarım başına `Geom.stp`, `cadfile.stl`, `design_tree.json` (motor/pervane/batarya seçimleri), `output.json` (kütle dahil performans). Mühendislik ölçülü ve kütleli tek büyük açık set. Konfigürasyonlar tasarım-arama üretimi olduğu için gerçek ticari şaselere karşılık gelmez. **Güçlü aday:** 3D→SDF hattının toplu testi için. |
| [ShapeNetCore](https://huggingface.co/datasets/ShapeNet/ShapeNetCore) | Yalnız ticari olmayan araştırma/eğitim | Normalize ölçek, kütle yok → **kullanılmaz**. |
| [NASA 3D Resources](https://github.com/nasa/NASA-3D-Resources) | NASA medya kılavuzu (telifsiz, logo kısıtlı) | Drone/İHA modeli doğrulanmadı (Ingenuity hariç); düşük öncelik. |
| [UAV3D](https://arxiv.org/pdf/2410.11125) ve benzeri algılama setleri | Değişken | Görüntü/algılama içindir, CAD değil → kapsam dışı. |

**Sonuç (3D):** Mühendislik doğruluğunda, açık lisanslı ve Gazebo'ya hazır drone modeli sayısı çok azdır (PX4 x500 ailesi,
Crazyflie). Topluluk siteleri ancak lisans filtresiyle ve çoğunlukla görsel mesh için işe yarar. Bu yüzden ürün
yaklaşımı şu olmalı: **fizik (kütle, atalet, motor konumu) her zaman veri/parametreden gelir; mesh yalnız görsel ve
çarpışma kabuğudur**, kullanıcı kendi STL/STEP'ini verebilir ama varsayılan katalog açık lisanslı mesh'lerle sınırlıdır.

---

## 2. Motor, pervane ve batarya veri kaynakları

Gazebo `MulticopterMotorModel` için gereken: `motorConstant` = kf [N/(rad/s)²], `momentConstant` = km/kf [m],
`maxRotVelocity` = ωmax [rad/s]. Tablolarda dönüşüm: ω = 2π·rpm/60.

UIUC/APC katsayılarından (n devir/s, D metre, ρ = 1.225 kg/m³; T = C_T ρ n² D⁴, P = C_P ρ n³ D⁵):

- kf = C_T · ρ · D⁴ / (4π²)
- km = C_P · ρ · D⁵ / (8π³)  (Q = P/ω)
- momentConstant = km / kf = C_P · D / (2π · C_T)

### 2.1 Pervane verisi

| Kaynak | İçerik | Format / erişim | Lisans | kf / km / ωmax uygunluğu |
|---|---|---|---|---|
| [UIUC Propeller Data Site](https://m-selig.ae.illinois.edu/props/propDB.html) — [Cilt 1](https://m-selig.ae.illinois.edu/props/volume-1/propDB-volume-1.html), [Cilt 2](https://m-selig.ae.illinois.edu/props/volume-2/propDB-volume-2.html), [Cilt 3](https://m-selig.ae.illinois.edu/props/volume-3/propDB-volume-3.html), [Cilt 4](https://m-selig.ae.illinois.edu/props/volume-4/propDB-volume-4.html) | Rüzgâr tüneli ölçümleri: statik C_T, C_P – rpm; ileri uçuş C_T, C_P, η – J. Cilt 2: APC 4.2–9", GWS 2.5–9", **Crazyflie 1.85"** vb.; Cilt 4: APC Thin Electric 12–21". DJI/T-Motor/Gemfan pervanesi **yok**. | `.txt` dosyalar, tümü `UIUC-propDB.zip`; serbest erişim | Açık lisans yok; © UIUC, önerilen atıf biçimi var. Sayısal değerler atıfla kullanılır (K20). | **kf + km: çok iyi** (C_T ve C_P ölçülmüş). ωmax vermez. 10x4.5 multirotor pervanesi yok → en yakın APC ile yaklaşık. |
| [APC Propellers performans dosyaları](https://www.apcprop.com/technical-information/file-downloads) | APC'nin tüm pervaneleri için **hesaplanmış** (ölçüm değil) performans tabloları; rpm ve hız başına itki, tork, güç, C_T, C_P (sütunlar arşiv açılınca teyit edilecek; [MATLAB okuyucu](https://www.mathworks.com/matlabcentral/fileexchange/127833-read-apc-propellers-performance-data)) | Tek arşiv (`PERFILES_WEB-*.zipx`), metin tablolar | Lisans beyanı yok, sitenin genel koşulları | kf/km için **yedek** (hesaplanmış olduğu için UIUC ölçümüne göre ikincil). APC multirotor ("MR") serisi de var. |
| [Mendeley: 30" pervane seti](https://data.mendeley.com/datasets/69hhwc3fd3) | 5 adet 30" pervane, 1500–3500 rpm, Tyto Flight Stand 50, 100 Hz | Mendeley Data | **CC-BY 4.0** | Büyük İHA için kf/km; F450 sınıfı için değil. |

### 2.2 Motor + pervane (itki standı) verisi

| Kaynak | İçerik | Erişim | Lisans | Uygunluk |
|---|---|---|---|---|
| Üretici tabloları – örn. [T-Motor MN2212 V2](https://store.tmotor.com/product/mn2212-v2-motor-navigator-type.html) | Gaz %50–100 adımlarında voltaj, akım, güç, **itki, rpm**, verim, sıcaklık (KV920 @ 11.1 V, 9545 pervane) | Ürün sayfası / PDF | Lisans yok; olgu niteliğindeki sayılar atıfla transkript edilir (K20) | **kf + ωmax: iyi** (itki–rpm çifti, %100 rpm ≈ ωmax). **km: yok** (tork ölçülmez) → UIUC C_P ile tamamlanır. F450 kitinin orijinal motoru (DJI 2212/920KV) ile aynı sınıf. |
| [T-Motor AIR2216II KV920](https://store.tmotor.com/goods.php?id=1220) | Gaz adımlarında voltaj (16 V), itki g, **tork N·m**, akım, rpm, güç, verim, sıcaklık; pervane T1045 | Ürün sayfası | Lisans yok; değerler atıfla | **kf + km + ωmax: çok iyi** (teyit edildi: tork sütunu var). X500 V2 sınıfı. |
| [KDE Direct veri sayfaları](https://cdn.shopify.com/s/files/1/0496/8205/files/KDE4215-465kV.pdf) | Gaz %, akım, güç, itki, rpm, **tork**, verim; 4S/6S/8S blokları, test koşulları belgeli | PDF | Koşul doğrulanmadı | Ağır sınıf (≥5 kg) için kf/km/ωmax. PDF ayrıştırma orta zorlukta. |
| [SunnySky X2216 V3 880KV (bayi)](https://www.3dxr.co.uk/products/sunnysky-x2216-iii-v3-short-shaft-880kv) | Voltaj, akım, itki, güç, verim, rpm; APC 9x4.5, 10x4.7 vb. | HTML | Özgün kaynak doğrulanmadı | F450 sınıfı kf/ωmax; tork yok. Bayi kaynağı olarak işaretlenir. |
| [Hobbywing X-Rotor](https://hobbywing.com/en/products/xrotorx13) datasheet PDF'leri | Gaz–itki–akım–rpm tabloları, bazen tork | PDF | Lisans yok | T-Motor ile aynı; büyük İHA güç grupları için. |
| [Tyto Robotics (RCbenchmark) veritabanı](https://database.tytorobotics.com/) ([nasıl kullanılır](https://tytorobotics.com/blogs/articles/how-to-use-the-database-for-drone-motors-propellers-and-escs)) | Kullanıcıların itki standı testleri: **itki, tork, rpm**, voltaj, akım, verimler; T-Motor, APC, Gemfan vb. çok kombinasyon | Görüntüleme serbest; CSV indirme belgelenmemiş; birim değişimi giriş ister | Lisans belirtilmemiş, "veri statiktir, kendi testinizle doğrulayın" uyarısı | **kf + km + ωmax hepsi** var ama yeniden kullanım koşulu teyitsiz → K20'ye göre şimdilik **yalnız çapraz kontrol**. Teyit edilirse en değerli kaynak olur. |
| [IEEE DataPort: BLDC motor-pervane statik itki seti](https://ieee-dataport.org/documents/bldc-motor-propeller-static-thrust-dataset-uav-thrust-and-torque-prediction) | 5 CSV, 105 örnek; ESC sinyali, ivme, **tork, itki, rpm**, voltaj, akım; 8" ve 10" pervane | IEEE DataPort üyeliği gerekir | **CC-BY 4.0** | **kf + km: iyi**, lisans temiz; az örnek, motor modeli adı belirsiz. Test/kalibrasyon referansı olarak. |
| [miniquadtestbench.com](https://www.miniquadtestbench.com/motor-explorer.html) | FPV motorları; itki, rpm, akım, voltaj (gaz rampası + sabit noktalar) | Web arayüzü, indirme yok | Lisans yok (© Ryan Harrell) | FPV (5") sınıfı için kf/ωmax; tork yok. Yalnız çapraz kontrol. |
| [eCalc xcopterCalc](https://ecalc.ch/xcoptercalc.php) | Hesaplayıcı (ölçüm değil) | Ücretli tam sürüm | Kapalı | **Kullanılmaz** (K20: hesaplayıcı çıktısı). Yalnız sonuçların akıl kontrolü. |
| [NeuroBEM (UZH RPG)](https://rpg.ifi.uzh.ch/neuro_bem/Readme.html) | Yarış drone'u uçuş verisi + rotor modeli | Açık | Sayfada | Faz 3+ için aerodinamik model doğrulama; kf/km tabloları değil. |

### 2.3 Batarya verisi

| Kaynak | İçerik | Uygunluk |
|---|---|---|
| Üretici ürün sayfaları: [Tattu](https://www.getfpv.com/tattu-2200mah-3s-35c-lipo-battery.html), [Turnigy](https://hobbyking.com/en_us/turnigy-2200mah-3s-40c-lipo-pack.html), [Horizon/Gens Ace](https://horizonhobby.com/product/11.1v-2200mah-3s-35c-g-tech-smart-bashing-lipo-battery-xt60/GEA223S35X6GT.html) | Hücre sayısı, kapasite, C değeri, **kütle, boyutlar** | Kütle ve kutu boyutu atalet için yeterli (batarya katı kutu). Deşarj fiziği kapsam dışı. Mevcut `veri/bataryalar/*` kayıtları "tahmini"; bu sayfalardan gerçek değerlerle değiştirilmeli. |

### 2.4 Şase verisi

| Kaynak | İçerik |
|---|---|
| [DJI Flame Wheel ARF indirmeleri](https://www.dji.com/downloads/products/flame-wheel-arf) (F450 kılavuzu) | Dingil mesafesi 450 mm, şase kütlesi, önerilen pervane/motor/batarya, kalkış ağırlığı. Mevcut `veri/saseler/dji_f450.json` bu sayfaya dayanıyor. |
| [Holybro X500 V2 belgeleri](https://docs.holybro.com/drone-development-kit/px4-development-kit-x500v2) ve [PX4 X500 V2 sayfası](https://docs.px4.io/v1.18/en/frames_multicopter/holybro_x500V2_pixhawk5x) | Ölçüler, kütle, parça listesi; indirme sayfasında dosyalar var ama türü/lisansı belirtilmemiş ([indirme](https://docs.holybro.com/drone-development-kit/px4-development-kit-x500v2/download)). |

---

## 3. F450 ve referans şaseler için hazır CAD/mesh

| Şase | Bulunan | Lisans durumu | Karar |
|---|---|---|---|
| **DJI F450** | GrabCAD'de çok sayıda kullanıcı modeli (STEP/SLDPRT), Printables/Thingiverse'te parça ve remix'ler ([örnek](https://www.printables.com/model/96984-dji-f450-bottom-plate-naze32-mount-30x30)), CGTrader'da ücretli modeller | Resmî DJI CAD yok; topluluk modelleri ya lisanssız ya "ticari değil"; ayrıca DJI ticari markası | **Hazır mesh kullanılmaz.** F450 gövdesi DJI kılavuzundaki ölçülerle parametrik basit geometriden (merkez plaka + 4 kol + iniş takımı) üretilir; kütle/atalet zaten veriden geliyor. İstenirse kendi parametrik modelimizi (Onshape/CadQuery) açık lisansla yayımlarız. |
| **Holybro X500 / NXP HoverGames** | PX4-gazebo-models içinde `x500_base` mesh'leri (DAE/STL) | **BSD-3** | **İlk mesh'li referans şase olarak önerilir.** Gövde 2.0 kg, Ixx=Iyy=0.0217, Izz=0.04; motor sabitleri `motorConstant 8.54858e-06`, `momentConstant 0.016`, `maxRotVelocity 1000` rad/s, 2 cw + 2 ccw (x500/model.sdf, teyit edildi). PX4 v1.18'in varsayılanı, sercan'ın VM'inde zaten var. Bizim üreticinin çıktısını bununla karşılaştırmak iyi bir "altın referans" testi olur. Not: sim modeli gerçek X500 V2'nin birebir kopyası değil (gövde NXP HGD mesh'i, pervane 13" mesh'i küçültülmüş). Motor KV'si kaynaklar arasında çelişkili: [Holybro](https://docs.holybro.com/drone-development-kit/px4-development-kit-x500v2) 2216 **KV920**, [PX4 montaj sayfası](https://docs.px4.io/v1.18/en/frames_multicopter/holybro_x500V2_pixhawk5x) **KV880**; üretici esas alınır, ikisi de `kaynak`a yazılır. |
| **Crazyflie 2.x** | crazyflie-simulation mesh'leri + UIUC pervane verisi | **MIT** | Küçük ölçek uç durum testi için ikinci referans. |
| **300–500 sınıfı genel quad** | devFrame STEP/STL | **CERN OHL v1.2** | Kullanıcı STEP'i → mesh hattını denemek için açık lisanslı gerçek CAD örneği. |

## 3.1 Ölçek ve eksen uyarıları (veri kaynaklarından)

Dönüştürme yöntemi ayrı araştırmanın konusu; burada yalnız kaynaklarda görülen tuzaklar:

- PX4 `standard_vtol` gövde/elevon DAE'leri SDF'te `scale 0.001` (mm), `rc_cessna` DAE'leri `scale 0.1` ile kullanılıyor
  (teyit edildi). Mesh birimi asla varsayılmamalı.
- glTF/GLB (Sketchfab, Objaverse) Y-yukarı; DAE `<up_axis>`/`<unit>` taşır; STL birimsizdir. Modeller ENU'ya çevrilmeli.
- Topluluk STL'leri çoğu zaman kapalı değil ve çok yoğun; kütle/atalet mesh'ten değil veriden hesaplanır.

---

## 4. Öneriler (sonraki adımlar)

1. **Katalog önceliği:** (a) X500 (PX4 mesh'i referansla, BSD-3), (b) F450 (parametrik geometri + DJI ölçüleri),
   (c) Crazyflie (MIT mesh + UIUC verisi). Bu üçü lisans riski olmadan ilk mesh'li örnekleri verir.
2. **İtki verisi hattı (katsayi ajanı):** ωmax ve kf üretici tablosundan, km UIUC C_P'den (yoksa APC hesaplanmış
   verisinden). Her kayıt `kaynak` + `erisim_tarihi` + `lisans_notu` taşır.
3. **`veri/KAYNAKLAR.md` izinli liste (K20) başlangıç önerisi:** `github.com/PX4/PX4-gazebo-models`,
   `github.com/bitcraze/crazyflie-simulation`, `m-selig.ae.illinois.edu`, `apcprop.com`, `store.tmotor.com`,
   `uav-en.tmotor.com`, `hobbywing.com`, `dji.com`, `docs.holybro.com`, `ieee-dataport.org` (CC-BY kayıtlar),
   `data.mendeley.com` (CC-BY kayıtlar), `zenodo.org` (yalnız AircraftVerse), KDE Direct PDF'leri. Tyto veritabanı ve topluluk siteleri kayıt bazında, lisans teyidiyle.
4. **Açık konu:** Tyto Robotics'e veri yeniden kullanım koşulu sorulursa en zengin tork verisi açılır.
5. **Güvenlik notu:** Taslak, `docs.holybro.com` (GitBook) sayfalarında yapay zekâ ajanlarına yönelik gömülü talimat
   metni bulunduğunu bildirdi. Bu alan adını ayrıştıracak kod (Faz 4 adaptörleri) sayfa metnini yalnız veri olarak işlemeli.
6. **Ağ notu:** Bu bulut oturumundan `fuel.gazebosim.org` erişilemiyor; Fuel taraması sercan'ın VM'inde yapılmalı.

## Kaynaklar

Tüm bağlantılar tablolarda verilmiştir. Erişim tarihi: 2026-12-12.
