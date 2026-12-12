# Araştırma: 3D modelden Gazebo SDF'ye dönüştürme (Aşama 2)

Tarih: 2026-12-12 · Kapsam: drone-v `mesh` ajanı (Faz 3) için yöntem seçimi. Kod yazılmadı; yalnızca araçlar
incelendi, lisansları ve ARM64 paket durumu kontrol edildi, sentetik bir şasede kısa bir deneme yapıldı.
Veri setleri (açık lisanslı drone modelleri, datasheet'ler) ayrı bir araştırmada ele alınıyor.

## 1. Kısa sonuç

- **Görsel mesh ile fizik birbirinden ayrılmalı.** PX4'ün kendi x500 modeli de böyle: gövde görseli bir `.dae`
  dosyası, çarpışma 5 kutu, atalet ise elle yazılmış kutu ataleti (2 kg). Mesh sadece "nasıl göründüğünü" verir.
- **Önerilen boru hattı (Python, tamamı ARM64'te pip ile kurulabiliyor):**
  `cascadio` (STEP→GLB) → `trimesh` (okuma, onarım, birim/eksen düzeltme) → `fast-simplification` (sadeleştirme)
  → çarpışma: **ilkel şekiller (varsayılan)**, gerekirse `CoACD` ile konveks parçalar → kütle/atalet: **kütle
  veritabanından**, şekil mesh'ten (homojen yoğunluk ölçekleme) → `.dae` (ogre için) + Jinja2 SDF şablonu.
- **Gazebo'nun kendi yetenekleri kullanılabilir ama birincil yol olmamalı:** Harmonic (SDFormat 1.11) mesh
  çarpışması için `optimization="convex_decomposition"` ve `<inertial auto="true">` destekliyor. Bunlar simülasyon
  açılışında hesaplanır, çıktıyı test edemeyiz; drone-v hesaplamayı kendisi yapıp sabit sayıları SDF'ye yazmalı.
- **Hazır dönüştürücüler (onshape-to-robot, Phobos, SolidWorks/Fusion URDF exporter, FreeCAD CROSS) tam boru hattı
  olarak alınmaz**; hepsi kol-eklem robotlarına ve belirli bir CAD aracına bağlı. Fikir ve küçük parçalar
  (işlemci zinciri, CoACD kullanımı, `gz sdf -p` URDF→SDF) referans alınır.

## 2. Hedef çıktı: PX4 x500 modelinden dersler

[PX4-gazebo-models](https://github.com/PX4/PX4-gazebo-models) (BSD-3) içindeki
[`x500_base/model.sdf`](https://raw.githubusercontent.com/PX4/PX4-gazebo-models/main/models/x500_base/model.sdf)
incelendi:

| Öğe | x500'de ne var | drone-v için çıkarım |
|---|---|---|
| SDF sürümü | `sdf version='1.9'` | PX4 ile aynı kalmak için 1.9 yeterli; 1.11 özellikleri (auto inertia) şart değil. |
| Görsel | `model://x500_base/meshes/NXP-HGD-CF.dae`, ayrıca 4 adet `5010Base.dae` motor tabanı, `pose` ile yerleştirilmiş | Gövde tek mesh, motor/pervane ayrı ve tekrar kullanılabilir mesh'ler. `model://<ad>/meshes/...` URI biçimi. |
| Çarpışma | 5 kutu: gövde plakası + 2 iniş takımı bacağı + 2 kızak | Mesh çarpışması yok. İlkel şekiller hızlı ve kararlı. |
| Atalet | `mass 2.0`, köşegen kutu ataleti | Atalet mesh'ten değil, veriden. drone-v'nin fizik modülü zaten bunu yapıyor. |
| Pervaneler | Ayrı link + revolute joint, kendi mesh'i | drone-v şablonu bu yapıyı korur, yalnız mesh değişir. |

## 3. Girdi biçimleri ve okuma araçları

Sorulan araçlar lisans, ARM64 (Ubuntu 24.04, Python 3.12) paket durumu ve NumPy 1.26 uyumu açısından kontrol edildi.
Paket kontrolü `pip download --platform manylinux_*_aarch64 --python-version 3.12` ile yapıldı (2026-12-12).

| Araç | Lisans | Okuduğu | ARM64 wheel | Artı | Eksi |
|---|---|---|---|---|---|
| [trimesh](https://github.com/mikedh/trimesh) 5.2.5 | MIT | STL, OBJ, PLY, GLB/glTF, DAE (pycollada), 3MF, OFF; STEP (cascadio ile) | Saf Python | Tek API'de okuma, onarım, dönüşüm, kütle özellikleri, konveks zarf, dışa aktarma (DAE dahil). `numpy>=1.21` → 1.26 ile uyumlu. | Ağır işleri (sadeleştirme, dekompozisyon, boolean) yan paketlere devreder. |
| [cascadio](https://pypi.org/project/cascadio/) 0.1.1 | MIT | STEP/IGES → GLB (OpenCASCADE) | Var (manylinux_2_28 aarch64) | trimesh'in yazarından; `trimesh.load("x.step")` bununla çalışır. Montaj parçalarını ayrı mesh olarak verir. | Sadece üçgenleme; malzeme/kütle bilgisi STEP'ten gelmez. |
| [CadQuery](https://github.com/CadQuery/cadquery) / OCP | Apache-2.0 | STEP, parametrik CAD | OCP wheel'i büyük | STEP'ten hacim, ağırlık merkezi, atalet (B-rep üzerinden, tam doğru). | Ağır bağımlılık (~yüzlerce MB); MVP için fazla. Faz 3 sonrası "kesin CAD ataleti" seçeneği. |
| FreeCAD (headless) | LGPL-2.1+ | STEP, IGES, FCStd | apt paketi | Malzeme atanabiliyor, `Shape.Volume/CenterOfMass/MatrixOfInertia`. | Python API'si dağınık, sürüm bağımlı; otomatik boru hattında kırılgan. |
| Blender (bpy) + [Phobos](https://github.com/dfki-ric/phobos) | GPL (Blender), BSD-3 (Phobos) | Hemen her biçim | apt / resmi paket | Görsel düzenleme, decimate, DAE/OBJ dışa aktarma, Phobos ile URDF/SDF. | Blender'ı süreç olarak çalıştırmak gerekir; Phobos Blender 3.3 LTS'e bağlı. Elle iş akışı için iyi, ajan için ağır. |
| [assimp](https://github.com/assimp/assimp) | BSD-3 | 40+ biçim | apt | Gazebo'nun kendisi de glTF/FBX için kullanıyor. | Python bağlaması zayıf; trimesh zaten yeterli. |
| [PyMeshLab](https://github.com/cnr-isti-vclab/PyMeshLab) 2025.7 | **GPL-3** | Çok sayıda | Var (manylinux_2_35) | En güçlü onarım/yeniden örnekleme filtreleri. | GPL: CLAUDE.md gereği koda gömülmez; en fazla kullanıcının kendi kurduğu isteğe bağlı araç. |
| [Open3D](https://github.com/isl-org/Open3D) 0.20 | MIT | PLY, OBJ, STL, GLB | Var (manylinux_2_35) | Quadric decimation, nokta bulutu işleri. | ~400 MB; trimesh + fast-simplification aynı işi daha hafif yapıyor. |
| gz-common (Gazebo) | Apache-2.0 | STL, DAE, OBJ, glTF/GLB, FBX ([MeshManager](https://gazebosim.org/api/common/5/classgz_1_1common_1_1MeshManager.html)) | Harmonic ile gelir | Gazebo'nun neyi açabildiğinin kesin cevabı. glTF/FBX için assimp kullanır. | Dönüştürme aracı değil, son tüketici. |

**Biçim önerisi:**
- Girdi olarak STEP (CAD kaynağı varsa), yoksa STL/OBJ/GLB kabul edilir.
- Çıktı görsel mesh'i **COLLADA (.dae)**: PX4 modelleri bunu kullanıyor ve `ogre` (ogre1) motorunda en çok denenmiş
  yol bu. glTF/GLB Harmonic'te yüklenir ama PBR malzemeler ogre1'de sınırlı; VM'de denenmeden varsayılan yapılmaz.
- STL yalnızca ara biçim (renk/malzeme yok, birim bilgisi yok).

## 4. Onarım ve sadeleştirme

- **Onarım (trimesh):** çift köşe birleştirme, dejenere/tekrarlı yüzleri silme, normalleri düzeltme
  (`fix_normals`), küçük delikleri doldurma (`fill_holes`). Sonra `is_watertight` kontrolü. Watertight olmayan
  mesh hacim/atalet hesabına girmez (bkz. Bölüm 7).
- **Sadeleştirme:** [fast-simplification](https://pypi.org/project/fast-simplification/) (MIT, ARM64 wheel var),
  trimesh'te `simplify_quadric_decimation` arkasında çalışıyor. Hedef: görsel için ≤ 20.000 üçgen (mesh ajanı
  tanımındaki sınır), VirGL'li VM için gövde başına 5.000–10.000 daha güvenli.
- **Denemede:** 18.368 üçgenlik sentetik şase 0,08 s'de ~2.450 üçgene indi (x86 konteyner).
- Montajlarda parça sayısını azaltmak için aynı malzemeli parçalar tek mesh'e birleştirilir; vida, somun gibi
  küçük parçalar hacim eşiğiyle atılır.

## 5. Birim, eksen ve orijin

| Sorun | Tespit | Düzeltme |
|---|---|---|
| Birim (mm/m/inç) | STL'de birim yok. Bbox en büyük kenarı > 10 ise mm varsay; DAE `<unit meter>` ve glTF (m) okunur. Şase kaydındaki `govde_kutu_m` ile çapraz kontrol. | `apply_scale(1e-3)`; şüpheli durumda üretim durur, kullanıcıya sorulur. |
| Yukarı ekseni | glTF ve birçok DCC aracı **Y-up**, CAD/Gazebo **Z-up**. | Y-up → Z-up için X etrafında +90°. |
| İleri yönü | CAD'de "burun" belirsiz. | Kol/motor konumlarından (hardpoint'ler) çıkarılır: X düzeninde motorlar ±45°'de olmalı. Hardpoint'lerle eşleşmezse Z etrafında 90°'lik adımlarla döndürüp en iyi eşleşme seçilir. |
| Orijin | CAD orijini keyfi. | Orijin = motor düzleminin merkezi (hardpoint'lerin ortalaması), Z = motor montaj yüzeyi. Ağırlık merkezi ayrıca fizik modülünde. |
| ENU/NED | Model SDF'leri ENU (+X ileri, +Y sol, +Z yukarı). NED/FRD yalnız PX4 airframe'de. | Mesh'e NED dönüşümü uygulanmaz (CLAUDE.md kuralı). |

Hizalamadan sonra hardpoint koordinatları aynı çerçevede yeniden yazılır (mesh ajanı kuralı).

## 6. Çarpışma geometrisi

| Yöntem | Araç | Artı | Eksi | drone-v'de |
|---|---|---|---|---|
| İlkel şekiller (kutu, silindir) | trimesh OBB/AABB, elle kural | En hızlı ve kararlı temas; x500 böyle. | Şekli kaba izler. | **Varsayılan**: gövde OBB kutusu + iniş takımı varsa ayrı kutular. Mevcut `carpisma_kutusu_m` alanıyla uyumlu. |
| Tek konveks zarf | `trimesh.convex_hull` | Tek satır, kapalı ve konveks. | X şasede kollar arasını doldurur: denemede zarf hacmi gerçek hacmin **9 katı**. | Küçük, kompakt parçalar için. |
| V-HACD | [v-hacd](https://github.com/kmammou/v-hacd) (BSD-3), Python: `vhacdx` (ARM64 wheel var) | Yaygın, hızlı. | Parametre ayarı zor, ince parçalarda (karbon kol) kötü sonuç verebiliyor. | Yedek. |
| CoACD | [CoACD](https://github.com/SarahWeiii/CoACD) (MIT), `coacd` (ARM64 wheel var) | Şekli daha iyi koruyan konveks parçalar; onshape-to-robot da bunu kullanıyor. | Birkaç saniye sürer. | **İkinci seçenek**: engel çarpışması önemliyse. Denemede 8 parça, 6,9 s. |
| Gazebo içi dekompozisyon | SDF 1.11 `<mesh optimization="convex_decomposition">` + `<max_convex_hulls>` ([şema](https://github.com/gazebosim/sdformat/blob/sdf14/sdf/1.11/mesh_shape.sdf)) | Kod gerektirmez. | Her açılışta hesaplanır, sonuç dosyada değil, test edilemez; SDF 1.11 gerekir. | Kullanılmaz (deterministik çıktı ilkesi). |
| Ham mesh çarpışması | — | — | Yavaş, temas titremesi. | Kullanılmaz. |

Not: Multikopter için çarpışma esas olarak yere iniş/kalkış temasında önemli; pervane diskleri çarpışmaya
katılmaz (x500'de de yok).

## 7. Kütle, ağırlık merkezi ve atalet

**İlke (CLAUDE.md ve mesh ajanı ile uyumlu):** kütle her zaman veritabanından (datasheet ya da tartım) gelir.
Mesh yalnızca *şeklin* dağılımını verir.

| Yöntem | Nasıl | Artı | Eksi |
|---|---|---|---|
| Mevcut yöntem (Faz 1) | Gövde kutusu + noktasal motor/batarya/aviyonik, paralel eksen teoremi | Basit, test edilmiş. | Gövde ataleti kaba. |
| Homojen yoğunluk, kütleye ölçekli | `mesh.density = kutle / mesh.volume` → `center_mass`, `moment_inertia` (trimesh) | Şase şeklini yansıtır; tek parametre. Denemede 0,282 kg şase için Ixx=Iyy=0,00266, Izz=0,00529 kg·m², üçgen eşitsizliği sağlanıyor. | Mesh watertight olmalı; karbon plaka + alüminyum ara parça gibi karışık malzemede hata. |
| Parça bazlı | Montajdaki her parça için ayrı kütle (veritabanından) ve şekil, sonra paralel eksen ile toplama | En doğru; drone-v'nin fizik modülü zaten bu toplama mantığına sahip. | Parça kütleleri gerekiyor; STEP montajı gerekir. |
| CAD'den kesin değer | CadQuery/FreeCAD ile B-rep üzerinden hacim ve atalet; ya da Onshape'in kütle özellikleri (onshape-to-robot) | Tam geometri. | Ağır bağımlılık veya bulut CAD hesabı. |
| Gazebo auto inertia | `<inertial auto="true">` + `<collision><density>` ([eğitim](https://gazebosim.org/api/sim/8/auto_inertia_calculation.html)) | Kod gerekmez. | SDF 1.11; çarpışma geometrisinden hesaplar (bizde kutu); manuel değerleri ezer; test edilemez. Kullanılmaz. |

**Watertight olmayan mesh (sık durum, özellikle web'den inen STL'ler):** önce onarım; olmazsa konveks zarf
ya da voxel dolgulu hacimle yaklaşım yapılır ve sonuç `tahmini_alanlar` içinde `atalet_3x3` olarak işaretlenir.
Kabuk (yüzey) modeli hacim yerine yüzey alanıyla ağırlıklandırılmamalı; bu ince plakalarda ataleti bozar.

**Öneri:** mesh'ten gelen atalet şasenin yalnızca *boş gövde* kısmı için `Sase.atalet_3x3` alanına yazılır (şemada
bu alan zaten var). Motor, batarya, aviyonik (160 g) noktasal kütle olarak fizik modülünde eklenmeye devam eder.
Bu, "mesh kütle/atalet kaynağı değildir" kuralını "mesh kütle kaynağı değildir; atalet şekli, veritabanı kütlesine
ölçeklenerek ve tahmini işaretiyle kullanılabilir" diye yumuşatır. Bu bir karar adayıdır (K26), mimar ajanı onaylar.

## 8. Gazebo Harmonic için SDF en iyi uygulamaları

- Mesh URI'si `model://<model_adi>/meshes/<dosya>.dae`; model klasörü PX4'ün `Tools/simulation/gz/models/` altına
  `dronev kur` ile eklenir (yalnız ekleme kuralı).
- `<visual>` mesh, `<collision>` ilkel şekil; aynı link'te birden çok visual/collision serbest.
- `<inertial>` sayıları açık yazılır (`auto` kullanılmaz), köşegenler > 1e-6 ve üçgen eşitsizliği kontrol edilir.
- Görsel mesh'in kendi pozu `<visual><pose>` ile verilir; mesh içine taşımak yerine tercih edilir (x500'de gövde
  mesh'i Z ekseninde π döndürülmüş).
- ogre (ogre1) motoru: basit malzeme (diffuse renk/tek doku). PBR, normal haritası, şeffaflık beklenmez.
- `gz sdf -k model.sdf` ile doğrulama (mevcut test akışına eklenebilir), `gz sdf -p` ile ayrıştırılmış çıktıya bakma.
- Görsel ağırlık: gövde ≤ 10k, pervane ≤ 1k üçgen; dört pervane aynı mesh dosyasını paylaşır.
- Lisans: mesh dosyası depoya girmez; kaynak URL ve lisans şase kaydının `kaynak` alanında tutulur, mesh talep anında
  önbelleğe alınır (CLAUDE.md Veri kuralı).

## 9. Hazır dönüştürücüler ve yeniden kullanım

| Araç | Lisans | Ne yapar | Ne kadarı kullanılabilir |
|---|---|---|---|
| [onshape-to-robot](https://github.com/Rhoban/onshape-to-robot) | MIT | Onshape montajını API ile URDF/SDF/MuJoCo'ya çevirir; kütle Onshape'ten; işlemciler: STL birleştirme, sadeleştirme, OpenSCAD ile ilkel şekil, **CoACD** dekompozisyonu ([işlemciler](https://onshape-to-robot.readthedocs.io/en/latest/processors.html)) | İşlemci zinciri tasarımı ve CoACD parametreleri referans. Onshape hesabı gerektirdiği için boru hattına girmez; kullanıcı Onshape kullanıyorsa ön uç olabilir. |
| [Phobos](https://github.com/dfki-ric/phobos) | BSD-3 | Blender eklentisi + CLI; URDF/SDF/SMURF, DAE/OBJ/STL dışa aktarma | Elle model hazırlama aracı olarak önerilebilir. Blender 3.3 bağımlılığı yüzünden ajan boru hattına girmez. |
| [SolidWorks URDF Exporter](https://github.com/ros/solidworks_urdf_exporter) | BSD | SolidWorks'ten URDF + STL, kütle SolidWorks'ten | URDF → `gz sdf -p` → SDF. Gazebo eklentilerini taşımaz, [elle düzeltme ister](https://community.gazebosim.org/t/solidworks-urdf-exporter-is-incompatible-with-gazebo-sim/3331). Sadece içe aktarma yolu. |
| [fusion2urdf](https://github.com/syuntoku14/fusion2urdf) | MIT | Fusion 360'tan URDF + STL + kütle | Aynı: içe aktarma yolu. |
| [freecad.cross](https://github.com/galou/freecad.cross) / RobotCAD | LGPL-2.1 | FreeCAD'de URDF/xacro, çarpışma kutuları | Açık kaynak CAD tarafı; SDF yok. Referans. |
| `gz sdf -p` (sdformat) | Apache-2.0 | URDF → SDF | URDF girişi kabul etmek istersek tek adımlık çözüm. Kütlesiz link'ler sorun çıkarır. |
| [sdformat_urdf](https://docs.ros.org/en/jazzy/p/sdformat_urdf) | Apache-2.0 | SDF → URDF (ROS 2 robot_state_publisher için) | uav-sim'de RViz gösterimi gerekirse. |

Sonuç: drone tek gövdeli (pervaneler hariç eklem yok), bu araçların asıl gücü olan eklem/kinematik ağacı bize
gerekmiyor. Kendi küçük boru hattımız (trimesh tabanlı) daha az bağımlılıkla daha kontrollü sonuç verir. URDF
girişi `gz sdf -p` ile, Onshape girişi onshape-to-robot ile isteğe bağlı ön uç olarak eklenebilir.

## 10. Önerilen boru hattı (mesh ajanı için)

```
girdi (STEP | STL | OBJ | GLB | DAE)  + şase kaydı (kütle, hardpoint, kaynak, lisans)
  1. lisans/kaynak kontrolü           → belirsizse dur
  2. okuma                            → trimesh.load (STEP: cascadio)
  3. onarım                           → birleştir, dejenere sil, normal düzelt, watertight raporu
  4. birim                            → bbox sezgisi + govde_kutu_m ile çapraz kontrol
  5. eksen/orijin                     → Y-up→Z-up, burnu +X, orijin motor düzlemi merkezi, hardpoint eşleşmesi
  6. sadeleştirme                     → ≤ 10k üçgen (görsel)
  7. çarpışma                         → OBB kutu (varsayılan) | CoACD (isteğe bağlı, ≤ 8 parça)
  8. atalet şekli                     → homojen yoğunluk, kütle veritabanından; Sase.atalet_3x3 (tahmini)
  9. dışa aktarma                     → meshes/<sase_id>.dae (+ çarpışma parçaları .stl ise)
 10. SDF                              → mevcut Jinja2 şablonu: visual=mesh, collision=kutu/parçalar
 11. doğrulama                        → gz sdf -k, fizik kuralları, görsel/hardpoint hizası
```

**Veri seti araştırmasıyla bağlantı** ([veri-setleri.md](veri-setleri.md)): F450 için lisanslı hazır CAD yok,
X500 için PX4'ün BSD-3 mesh'i var. Bu yüzden boru hattının üç giriş yolu olur:

1. **Hazır Gazebo mesh'i (X500):** adım 2–9 atlanır; SDF `model://x500_base/meshes/...` ile PX4 ağacındaki mesh'e
   referans verir, yalnız çarpışma ve atalet bizden gelir.
2. **Parametrik üretim (F450):** şase kaydındaki ölçülerden (plaka, kol uzunluğu/kesiti, iniş takımı) trimesh
   ilkelleri ve `manifold3d` boolean birleşimiyle mesh üretilir (Bölüm 11'deki deneme tam olarak budur). Ölçüler
   bilindiği için birim/eksen adımları gerekmez ve mesh her zaman watertight olur.
3. **Kullanıcı CAD'i (STEP/STL/OBJ/GLB):** tam boru hattı (adım 1–11).

**Bağımlılıklar** (hepsi ARM64 Python 3.12 wheel'i olan, GPL olmayan paketler): `trimesh`, `cascadio`,
`fast-simplification`, `coacd`, `manifold3d` (boolean, isteğe bağlı), `pycollada`, `lxml`, `scipy`.
NumPy 1.26 ile uyum VM'de bir kez denenmeli (bu paketler `numpy` sürümünü sabitlemiyor, `manifold3d`
Python 3.12'de `numpy>=1.26` istiyor).

**Kabul ölçütleri (testlere dönüşecek):**
- Bilinen bir kutu/silindir mesh'inden çıkan atalet analitik değerle %1 içinde.
- mm ile gelen F450 benzeri mesh'in bbox'ı 0,3–0,5 m aralığında, Z ekseni en kısa kenar.
- Hizalamadan sonra her hardpoint'in en yakın mesh noktasına uzaklığı < 1 cm.
- Görsel üçgen sayısı ≤ hedef; `gz sdf -k` geçer; SITL'de model yüklenir ve hover testi Faz 1 sonucundan sapmaz.

## 11. Sentetik deneme (bu konteynerde, x86)

Kollu bir X şase (150 mm gövde plakası, 4 kol, 4 motor silindiri) mm biriminde ve Y-up olarak üretildi, sonra
boru hattının 2–8. adımları trimesh ile denendi:

| Adım | Sonuç |
|---|---|
| Ham | 18.368 üçgen, bbox 346 × 35 × 346 mm, watertight |
| Birim + eksen | 0,346 × 0,346 × 0,035 m (Z artık en kısa kenar) |
| Kütle 0,282 kg'a ölçekli atalet | Ixx = Iyy = 0,00266, Izz = 0,00529 kg·m²; CoG (0, 0, −0,006) m |
| Sadeleştirme | 18.368 → 2.450 üçgen, 0,08 s |
| Konveks zarf | 284 üçgen, hacim 9 kat (X şasede uygun değil) |
| CoACD | 8 konveks parça, 6,9 s |
| DAE dışa aktarma | Başarılı |

ARM64 VM'de süreler farklı olacaktır; Gazebo'da açılış testi VM'de yapılmalı.

## 12. Riskler ve açık sorular

- Web'den gelen drone modellerinin çoğu görsel amaçlı (watertight değil, iç parçalar yok); atalet için yalnız
  kaba yaklaşım verirler. Veri seti araştırması bu ayrımı (CAD/STEP mı, görsel mesh mi) kaydetmeli.
- Karbon fiber şaselerde plaka + ara parça + kol farklı yoğunlukta; homojen varsayım CoG'yi birkaç mm kaydırabilir.
- ogre1'de glTF/PBR görünümü, `cascadio`'nun büyük STEP montajlarındaki bellek kullanımı (6 GB VM) denenmeli.
- K26 karar adayı (Bölüm 7): mesh'ten gelen gövde ataleti kullanılsın mı? Önerim evet, tahmini işaretiyle.

## Kaynaklar

- PX4 x500 modeli: https://github.com/PX4/PX4-gazebo-models (BSD-3), PX4 Gazebo araçları: https://docs.px4.io/main/en/sim_gazebo_gz/vehicles.html
- SDFormat 1.11 mesh şeması: https://github.com/gazebosim/sdformat/blob/sdf14/sdf/1.11/mesh_shape.sdf ; ConvexDecomposition API: https://gazebosim.org/api/sdformat/14/classsdf_1_1SDF__VERSION__NAMESPACE_1_1ConvexDecomposition.html
- Gazebo auto inertia: https://gazebosim.org/api/sim/8/auto_inertia_calculation.html ; öneri dokümanı: https://sdformat.org/tutorials/pose_semantics_docs/auto_inertial_params_proposal/
- gz-common MeshManager (desteklenen biçimler): https://gazebosim.org/api/common/5/classgz_1_1common_1_1MeshManager.html
- Gazebo performans sunumu (ROSCon 2024): https://roscon.ros.org/2024/talks/Optimizing_Gazebo_simulation-_Challenges_in_building_complex_simulation_environments..pdf
- trimesh: https://github.com/mikedh/trimesh ; cascadio: https://pypi.org/project/cascadio/ ; fast-simplification: https://pypi.org/project/fast-simplification/
- CoACD: https://github.com/SarahWeiii/CoACD ; V-HACD: https://github.com/kmammou/v-hacd
- PyMeshLab: https://github.com/cnr-isti-vclab/PyMeshLab ; Open3D: https://github.com/isl-org/Open3D ; CadQuery: https://github.com/CadQuery/cadquery ; assimp: https://github.com/assimp/assimp
- onshape-to-robot: https://github.com/Rhoban/onshape-to-robot , https://onshape-to-robot.readthedocs.io/en/latest/
- Phobos: https://github.com/dfki-ric/phobos , JOSS makalesi: https://joss.theoj.org/papers/10.21105/joss.01326
- SolidWorks URDF exporter: https://github.com/ros/solidworks_urdf_exporter ; Gazebo uyumsuzluğu: https://community.gazebosim.org/t/solidworks-urdf-exporter-is-incompatible-with-gazebo-sim/3331
- fusion2urdf: https://github.com/syuntoku14/fusion2urdf ; freecad.cross: https://github.com/galou/freecad.cross
- sdformat_urdf: https://docs.ros.org/en/jazzy/p/sdformat_urdf ; URDF uzantıları: https://sdformat.org/tutorials/specification/sdformat_urdf_extensions/
