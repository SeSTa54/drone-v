# BENİ OKU – drone-v: İHA Ajanlar ve Framework Projesi

## Proje özeti
Amaç: Önce yapay zekâ ajanları oluşturmak, ardından bu ajanların üzerine
yeniden kullanılabilir bir framework kurmak.

Ürün: İHA'lar için otomatik Gazebo model üretim sistemi (CAD-to-Sim), PX4 v1.18 hedefli. Katalogdan
seçilen şase + motor/pervane + batarya, fizik doğrulamasından geçirilip Gazebo'da
uçurulabilir SDF paketine (model.sdf, model.config, meshes) dönüştürülür.
Kaynak: sercan'ın mimari dokümanı (Drone ve İHA Gazebo Model Üretim Sistemi, v1.0).
Depo: github.com/SeSTa54/drone-v

## Plan (sercan onayladı, 2026-12-12)
1. **Ajan tasarımı:** Her ajanın görevi, girdi/çıktısı, araçları, kuralları ve referans repoları yazılır.
2. **Planları ajanlarla detaylandırmak:** Tasarlanan ajanlar, mimari dokümandaki fazları ayrıntılı iş planlarına dönüştürür.
3. **Framework'ü yazmak:** Detaylı planlara göre framework kodlanır ve drone-v deposuna eklenir.

## Kapsam (sercan'ın seçimi, K25)
drone-v, PX4 için Gazebo modeli üreten araç ve onu geliştiren ajanlardır. Üretilen modeller sercan'ın uav-sim
ortamına (UTM Ubuntu 24.04 ARM64 + Gazebo Harmonic + PX4 v1.18 + ROS 2 Jazzy) **yalnızca yeni dosya eklenerek** kurulur.
SafeMAV-MCP copilot, CBF-QP güvenlik kalkanı ve YOLO/VLM algılama uav-sim içinde kalır.

## Otonom çalıştırma (Claude Code içinden)
Depo klasöründe Claude Code açıp `/dronev` yazın: bütün şaseleri keşfeder, kataloğa ekler ve her birini
Gazebo + PX4 modeline çevirir; insan gereken konuları `docs/toplu-rapor.md` içinde listeler.
Tek ürün için `/dronev ZD680`. Durumu görmek için: `dronev durum` (hepsi) veya `dronev durum ZD680`.
Şase keşfi tek başına: `dronev kesfet` (bütün şaseler, kuyrukla kaldığı yerden devam eder) veya `dronev kesfet "ZD680"`;
katalog tablosu `dronev kesif-tablo` → `docs/katalog/sase-katalogu.md`. Tasarım: `docs/plan/katalog.md`.

## Hızlı başlangıç (VM içinde)
```bash
pip install -e ".[dev,mesh]"          # STEP girişi için ayrıca: pip install -e ".[step]"
dronev katalog                                               # şaseleri listele (dji_f450, readytosky_zd680)
dronev olustur readytosky_zd680 --ad zd680                   # ürün adından uçtan uca: parça seç → fizik → SDF/mesh → PX4 airframe
dronev uret veri/ornekler/f450_3s.json                       # elle yazılmış build'den: model.sdf, model.config, airframe/
dronev kur --build veri/ornekler/f450_3s.json --px4 ~/src/PX4-Autopilot
# Komutun yazdırdığı satırla çalıştır, örnek:
# cd ~/src/PX4-Autopilot && PX4_GZ_SIM_RENDER_ENGINE=ogre PX4_SYS_AUTOSTART=4914 PX4_SIM_MODEL=gz_f450_3s ./build/px4_sitl_default/bin/px4
dronev fizik veri/ornekler/f450_3s.json                      # yalnızca fizik sonucu (JSON)
dronev mesh <sase_id>                                        # şasenin 3D modelini işle: rapor + atalet/çarpışma önerisi
dronev katsayi-denetim                                       # bütün itki tablolarının artık denetimi → docs/itki-fit-denetimi.md (K37)
dronev paket-dogrula ciktilar/f450_3s                        # paketi dronev_manifest.json ile karşılaştır (K39)
dronev koken-ozeti                                           # kataloğun alan kökeni dağılımı → docs/katalog/koken-ozeti.md (K42)
dronev katalog-goc                                           # 1.0 katalog kayıtlarını kökenli 1.1'e çevir (K42)
dronev motor-katalogu                                        # itki çiftlerinden veri/motorlar kayıtlarını üret (K43)
pytest                                                       # 327 test; Gazebo/SITL testleri kurulum yoksa atlanır
```
`dronev kur` yalnızca `Tools/simulation/gz/models/<ad>/` ve derleme klasöründeki airframe dosyasını ekler; PX4 kaynaklarına,
x500 modellerine ve dünyalara dokunmaz. Aynı ad varsa `--uzerine-yaz` olmadan durur. `make clean` sonrası tekrar çalıştırın.
ArduPilot ikincil hedeftir: `veri/ornekler/f450_3s_ardupilot.json`.

## Depo yapısı
- `CLAUDE.md`: tüm ajanların uyduğu proje kuralları (hedef ortam, yasaklar, fizik kuralları, çekirdek koruma, gizlilik).
- `.claude/agents/`: 7 ajan tanımı (mimar, sema, fizik, sdf-uretici, test-ucus, katsayi, mesh).
- `docs/ajanlar.md`: ajanların genel bakışı, veri akışı, fazlar, hedef ortam.
- `docs/plan/faz-1.md`, `docs/plan/faz-2.md`: mimar ajanının faz planları.
- `docs/kararlar.md`: mimari kararlar K1–K26.
- `docs/arastirma/veri-setleri.md`: Araştırma 1, açık lisanslı 3D model ve motor/pervane/batarya veri kaynakları.
- `docs/arastirma/3d-sdf-donusum.md`: Araştırma 2, 3D model (STEP/STL/OBJ/GLB) → Gazebo SDF dönüşüm yöntemleri ve önerilen boru hattı.
- `dronev/sema/`: Pydantic sözleşme modelleri (otopilot px4/ardupilot), katalog, JSON Schema dışa aktarımı.
- `dronev/fizik/`: kütle, CoG, atalet (paralel eksen), hover kapısı, güvenlik kontrolleri.
- `dronev/sdf/`: Jinja2 bağlamı, motor stratejileri (PX4: MulticopterMotorModel, ArduPilot: LiftDrag), paket yazıcı, doğrulama.
- `dronev/mesh/`: 3D model hattı (oku, onar, ölçek/birim, eksen, orijin, ileri yön, sadeleştir, .dae, atalet önerisi) ve parametrik şase mesh'i.
- `dronev/kurulum.py`: PX4 ağacına yalnız ekleme yapan kurulum.
- `dronev/cli.py`: `dronev katalog | olustur | uret | fizik | mesh | kur | sema-disa-aktar` (çıkış kodları 0/2/3/4/5/6/7).
- `sablonlar/`: model.sdf, PX4 motor + airframe, ArduPilot LiftDrag + köprü, model.config, test dünyası (ogre).
- `veri/`: şaseler (DJI F450, Readytosky ZD680), itki çiftleri (2212 920KV + 10x4.5 tahmini; T-Motor MN3508 KV380 + 15x5 tablodan), 5 batarya, örnek build'ler.
- `sema/`: üretilmiş JSON Schema dosyaları. `tests/`: pytest.

## Durum
| İş | Durum |
|---|---|
| Faz 1 çekirdeği: şema, katalog, fizik, SDF, CLI, statik testler | Tamam |
| PX4 v1.18 hedefi: MulticopterMotorModel, airframe, `dronev kur` (K23, K24) | Tamam, uçuşla teyit bekliyor |
| Aşama 1: veri seti araştırması | Tamam (`docs/arastirma/veri-setleri.md`) |
| Aşama 2: 3D model → SDF hattı (K26) | Tamam: sentetik CAD testleriyle; gerçek modelle (x500, AircraftVerse) denenecek |
| Şase keşif/katalog modülü (`dronev kesfet`, K30) | Tamam: 7 şaseyle denendi; hexa/octo çekirdek desteği bekliyor |
| İlk PX4 SITL uçuşu (F1-24..F1-27) | Tamam: F450 3S ve X500 V2 kalkış + hover (2026-12-12, K31 düzeltmesiyle) |
| v0.3/v0.4 inceleme bulgularının taşınması (K36–K40) | Kod tamam; THR_MDL_FAC SITL karşılaştırması bekliyor (`docs/arastirma/v03-v04-inceleme.md`) |
| Motor kataloğu (K43) | Tamam: 39 motor, çiftlerle tutarlılık denetimi; pervane/ESC kaydı veri gelince |
| Katalog şeması 1.1: alan bazlı köken (K42) | Tamam: 70 kayıt göç etti; %0 ölçülmüş, %35 beyan, %12 hesap, %53 tahmin |
| CI (F2-01), katsayı modülü, şema 2.0 (ayrı motor/pervane/ESC), uyum filtresi, veritabanı (Faz 2) | Planlandı (`docs/plan/faz-2.md`) |
| 3D→SDF dönüşüm yöntemi (mesh ajanı, Faz 3) | Araştırıldı (`docs/arastirma/3d-sdf-donusum.md`), K26 ile karar verildi, uygulama Faz 3 |

## Seçimler
Python 3.10+, Gazebo Harmonic, PX4 v1.18 (birincil) ve ArduPilot (ikincil), SI birimleri, model SDF'leri ENU,
PX4 airframe parametreleri FRD. Gazebo `ogre` motoru (VirGL'de ogre2 çöküyor).

## Yapılanlar (günlük)
- 2026-12-12: Proje başlatıldı, amaç belirlendi, taslak plan hazırlandı. Henüz kod yok.
- 2026-12-12: Kodun GitHub'da tutulmasına karar verildi. Adım 1 (ajan tanımları) başladı; sercan'ın anlatımı ve referans repolar/kurallar bekleniyor.
- 2026-12-12: Mimari doküman okundu; dokümandaki fazlara göre ajan listesi taslağı çıkarıldı. sercan'ın diğer araştırma notları bekleniyor.
- 2026-12-12: Akış netleşti: ajan tasarımı -> ajanlarla planların detaylandırılması -> framework.
- 2026-12-12: Adım 1 tamamlandı: 7 ajan tanımı, proje kuralları (CLAUDE.md) ve genel bakış dokümanı yazıldı. `ajan-tasarimi` dalına gönderildi.
- 2026-12-12: Adım 2 tamamlandı: mimar ajanı Faz 1 planını (28 iş kalemi) ve K1–K12 kararlarını yazdı.
- 2026-12-12: Adım 3 (Faz 1 çekirdeği) yazıldı: şema, katalog, fizik motoru, SDF üretici, CLI, F450 verisi, 44 test (hepsi geçiyor, 2 sim testi atlandı). `dronev uret` F450 paketini üretiyor (0.999 kg, hover gazı 0.543).
- 2026-12-12: K13: ArduPilotPlugin COMMAND (gz.msgs.Double) ile MulticopterMotorModel (gz.msgs.Actuators) uyumsuz olduğu kaynak koddan doğrulandı; varsayılan motor modeli lift_drag yapıldı, kanat alanı kf'ye kalibre ediliyor.
- 2026-12-12: Mimar ajanı Faz 2 planını yazdı (`docs/plan/faz-2.md`, F2-01..F2-29) ve K14–K22 kararlarını ekledi: her hücre için ayrı itki kaydı (ölçekleme yok), şema 2.0, katsayı uydurma kuralları, uyum filtresi aşamaları, hexa_x Faz 2'de (X8/octa/sabit kanat dışarıda), veri kaynağı/lisans kuralları, lift_drag sürüklemesinin km'ye kalibrasyonu. CI (F1-02) Faz 2'nin ilk işi oldu.
- 2026-12-12: sercan gerçek ortamını paylaştı (UTM Ubuntu 24.04 ARM64, Gazebo Harmonic 8.15, PX4 v1.18, ROS 2 Jazzy) ve kapsamı "model üretici + ajanlar" olarak seçti. Birincil hedef PX4 yapıldı (K23): PX4'te MulticopterMotorModel doğrudan çalıştığı için dokümandaki kf/km yaklaşımı geri geldi; airframe dosyası (CA_ROTOR FRD, SIM_GZ_EC, MPC_THR_HOVER) üretiliyor. `dronev kur` eklendi (K24): PX4 ağacına yalnız ekleme, çakışmada durur. Kurallar ogre, NumPy 1.26, çekirdek koruma ve gizlilik ile güncellendi; ajan tanımları PX4'e uyarlandı. 56 test geçiyor.
- 2026-12-12: Araştırma 1 (veri setleri) yazıldı: `docs/arastirma/veri-setleri.md`. Sonuç: Gazebo'ya hazır açık lisanslı mesh yalnız PX4-gazebo-models (BSD-3, x500) ve Crazyflie (MIT); topluluk siteleri yalnız CC0/CC-BY filtresiyle, GrabCAD ve lisanssız F450 modelleri kullanılmaz. F450 gövdesi DJI ölçüleriyle parametrik üretilecek, ilk mesh'li referans X500 önerildi. kf/km için UIUC (C_T, C_P) + üretici itki tabloları (kf, ωmax); tork ölçümlü Tyto veritabanı lisans teyidine kadar yalnız çapraz kontrol. 3D→SDF dönüşüm araştırması ayrı yürüyor.
- 2026-12-12: Araştırma 2 (3D model → SDF dönüşümü) yazıldı: `docs/arastirma/3d-sdf-donusum.md`. Sonuç: görsel mesh ile fizik ayrı tutulur (PX4 x500 de böyle: `.dae` görsel, 5 kutu çarpışma, elle atalet). Önerilen boru hattı tamamen MIT/BSD/Apache Python paketleri, hepsinin ARM64 wheel'i var: cascadio (STEP) → trimesh (onarım, mm→m, Y-up→Z-up, orijin) → fast-simplification (≤10k üçgen) → çarpışma varsayılan kutu, isteğe bağlı CoACD → atalet şekli mesh'ten, kütle veritabanından (K26 adayı) → `.dae` (ogre için) + mevcut Jinja2 şablonu. PyMeshLab GPL olduğu için gömülmez; Gazebo'nun `auto` atalet ve `convex_decomposition` özellikleri test edilemediği için kullanılmaz; onshape-to-robot, Phobos, SolidWorks/Fusion exporter'ları yalnız isteğe bağlı ön uç/referans. Sentetik X şasede deneme: 18k→2,4k üçgen, CoACD 8 parça, 0,282 kg şasede Ixx=Iyy=0,00266, Izz=0,00529 kg·m². Giriş yolları: X500 hazır mesh, F450 parametrik üretim, kullanıcı CAD'i.
- 2026-12-12: K26 kabul edildi: gövde ataletinin şekli mesh'ten (homojen yoğunluk), kütlesi veritabanından alınır, `atalet_3x3` tahmini işaretlenir; Gazebo auto atalet kullanılmaz. mesh ajanı tanımı buna göre güncellendi.
- 2026-12-12: Veri setleri raporu plan thread taslağıyla birleştirildi: AircraftVerse (CC BY 4.0, 27 714 STEP+STL+kütle tasarımı), torklu T-Motor AIR2216II tablosu (kf/km/ωmax tek kaynak), PX4 x500 motor sabitleri altın referans olarak, PX4 VTOL/Cessna mesh ölçek uyarıları.
- 2026-12-12: Aşama 2 hattı yazıldı (`dronev/mesh/`, K26): STL/OBJ/GLB/DAE (STEP: cascadio) okur, onarır, SDF ölçek çarpanını uygular, birimi dingil mesafesinden bulur (mm/cm/m/inç), yukarı eksenini +Z'ye ve burnu hardpoint'lere göre +X'e çevirir, orijini hardpoint düzlemine taşır, ≤10k üçgene sadeleştirir, `.dae` görsel üretir; su geçirmez mesh'ten kütleye ölçekli atalet önerir (`dronev mesh`). Şase kaydına `mesh` alanı eklendi (dosya depoya girmez, URL + sha256 ile önbelleğe). Mesh'i olmayan şaseler (F450) için ölçülerden parametrik görsel mesh üretiliyor; SDF görseli artık mesh. Kötü CAD testleri (mm + Y-up + kaydırılmış orijin + döndürülmüş), kutu ataleti (%1), sadeleştirme ve ölçek çarpanı testleri eklendi: 69 test geçiyor. K27 açık soru: hover kapısı PX4 x500 referansını reddediyor (hover_gazi 0.77).
- 2026-12-12: K28: hover kapısı artık itki oranına (hover itkisi / maksimum itki, %25–70) uygulanıyor; PX4 x500 referansı (0.59) geçiyor, testle sabitlendi. CLAUDE.md ve fizik ajanı güncellendi.
- 2026-12-12: Gerçek ürün örneği ZD680 eklendi ve "ürün adı → Gazebo modeli" akışı uçtan uca çalıştı. Ürün sayfalarından: 680 mm diyagonal, max 17" pervane, motor delik 19–25 mm, 20 mm kol (Rotorama), önerilen 3508 motor + 15" pervane + 4–6S (Robocraze). Şase kütlesi hiçbir sayfada yok (0.60 kg tahmini), lisanslı CAD yok (görsel parametrik). T-Motor MN3508 KV380 + 15x5CF 14.8 V tablosundan kf = 5.03e-5 (R² 0.984), ω_max 471 rad/s; km tork verisi olmadığı için tahmini. `dronev olustur readytosky_zd680` uyumlu parçaları seçiyor (MN3508 + 4S 5000 mAh), 1.97 kg, itki oranı 0.43, tüm kontroller geçiyor, PX4 airframe ve mesh üretiliyor. `dronev katalog` ve `dronev olustur` komutları eklendi. 75 test geçiyor.
- 2026-12-12: Otonom orkestratör (K29). `/dronev` (Claude Code komutu) argümansız çalışınca bütün modeller için çalışır: şase ürünlerini keşfeder, `veri/kuyruk.json` kuyruğuna ekler, her ürünü katalog → itki → fizik → SDF paketi → kurulum adımlarından kendi geçirir; hatalı ürünü atlayıp devam eder, insan gereken konuları (tahmini kütle, belirsiz lisans, uçuş testi onayı) bloklamadan `insan_incelemesi` listesine yazar. `/dronev ZD680` tek hedef modu. Adım durumunu `dronev durum [hedef] [--json]` hesaplar (kaldığı yerden devam), kuyruğu `dronev kuyruk ekle|isaretle|listele` yönetir. 81 test geçiyor.
- 2026-12-12: Şase keşif ve katalog modülü (K30, katalog ajanı). `dronev kesfet` piyasadaki şaseleri kendisi bulur (tohum listesi 22 şase, Shopify/HTML mağaza katalogları, isteğe bağlı Brave/SearXNG araması), ürün sayfalarından dingil, kütle, MTOW, motor vida aralığı, pervane, hücre, motor önerisi, kol borusu ve yüksekliği alıntısıyla çıkarır, kaynak önceliği ve çoğunlukla birleştirir, çatışmaları raporlar. 3D modeli bilinen açık modellerde (PX4 x500_base BSD-3), GitHub'da (canlı çalışıyor), Sketchfab ve Thingiverse'te arar; lisansı uygun/koşullu/uygun değil/belirsiz diye süzer (belirsiz ve NC/ND/Standard/GrabCAD kullanılmaz). Model varsa hazır mesh yolu, yoksa ölçüden parametrik gövde; ölçülmeyen alanlar kurallı tahminle `tahmini_alanlar`a yazılır, şema doğrulanır, mevcut itki/batarya ile fizik denenir. İnsan kararı gereken noktalar (hexa/octo, kütle tahmini, belirsiz lisans, çatışma) raporda yapısal döner; engel olmayanlar bloklamaz. Toplu mod `veri/kuyruk.json` ile kaldığı yerden devam eder. 7 şaseyle çalıştırıldı: X500 V2 (hazır mesh, `dronev mesh` + `olustur` ile paket üretildi), S500 V2 (yeni kayıt, paket üretildi), ZD680 ve F450 (mevcut kayıtlar korundu, keşif taslakları yanında), F550, Tarot 680PRO, Tarot 690 (hexa: ölçüler bulundu, çekirdek quad_x olduğu için insan incelemesinde). Bu bulut oturumu mağaza sitelerine erişemediği için ürün sayfası metinleri `--metin` ile verildi; sercan'ın makinesinde doğrudan çekilir. Ajan: `.claude/agents/katalog.md`, tasarım: `docs/plan/katalog.md`, 31 yeni test, toplam 112 test geçiyor.
- 2026-12-12: Katalog thread'inin `dronev kesfet` modülü (K30) orkestratöre bağlandı: `/dronev` keşif turunda önce `dronev kesfet` (toplu) çalışır, yetmezse web araştırmasına geçer. Katalogda artık 4 şase var (F450, ZD680, Holybro X500 v2, Holybro S500 v2). mesh bağımlılıklarına networkx eklendi (trimesh delik doldurma için gerekli).
- 2026-12-12: Tam otonom tarama turu (K32–K34). Hexa ve octo şaseler (X ve + düzenleri, ArduPilot motor sırası; PX4 airframe Hexarotor/Octorotor) destekleniyor. X500 mesh'i artık motor montaj yüzeyine oturuyor (kayma 2.7 cm → 0.2 cm). `dronev katsayi` üretici itki tablosundan kf/km/ω_max çıkarıyor; T-Motor AIR2216II 920KV 4S (torklu), MN4014 400KV 6S, MN2212 920KV 3S ve F90 1300KV 6S datasheet'lerden eklendi, 6S/10 Ah bataryalar eklendi. 22 şaselik başlangıç listesinin hepsi gerçek ürün sayfalarından kataloğa girdi (sayfa metinleri `veri/katalog/sayfalar/`); 19'unun PX4 paketi üretildi, 3'ü (F330, QAV250, Chimera7) küçük pervane itki verisi eksik veya fizik kapısı nedeniyle beklemede. `dronev rapor` → `docs/toplu-rapor.md`: seçilen parçalar, itki oranları ve insan incelemesi listesi. 134 test geçiyor.
- 2026-12-12: Aşama 1 araştırması dokümana göre baştan yapıldı (K35), çünkü önceki tur şaseleri yalnız satıcı ölçülerinden parametrik kutu olarak üretmişti. 1A: 22 şasenin her biri için 171 aday 3D model/çizim kaynağı lisans kararıyla kaydedildi (`veri/katalog/cad/`, notlar `docs/arastirma/govde/`); 7 şase için açık lisanslı gerçek gövde modeli bulundu, 6 şasede motor konumları gerçek CAD'den ölçüldü, 15 şase "CAD yok: parametrik" olarak işaretlendi. 1B: T-Motor, Hobbywing, SunnySky, UIUC ve APC için özel ayrıştırıcılar yazıldı (`dronev/itki_kaynak/`); 38 motor-pervane ikilisi gerçek tablolardan (15'i torklu), km oranı UIUC/APC ile doğrulanıp çapa bağlı yapıldı. Erişilemeyen kaynaklar (GrabCAD, Thingiverse, Printables, Holybro STEP, DJI PDF'leri) raporda listelendi. Ana rapor: `docs/arastirma/govde-modelleri.md`. 262 test geçiyor.
- 2026-12-12: İlk PX4 SITL uçuşu sercan'ın VM'inde yapıldı (Ubuntu 24.04 ARM64, PX4 v1.18, Gazebo Harmonic 8.15, ogre, GUI açık). `dronev kur` PX4'ü yeniden derlemeden model + airframe ekledi.
  - Bulunan hata (K31): üretilen SDF'te IMU, barometre ve manyetometre gürültüsüzdü. Durağan araçta değerler birebir sabit kaldığı için PX4 sensör doğrulayıcısı gyro/baro/mag'ı `STALE` saydı, EKF2 başlamadı, ön uçuş kontrolü geçmedi. Düzeltme `sablonlar/model.sdf.j2`'de: PX4 x500_base ile aynı Gauss gürültüsü (gyro 0.00087 rad/s, ivme 0.0064 m/s², baro 3 Pa, mag 0.0001), PX4 için IMU 250 Hz (ArduPilot 1000 Hz kalır), mag 100 Hz. Regresyon testi `test_sensor_gurultusu_px4_stale_olmaz`. 114 test geçiyor.
  - F450 3S (airframe 4914, 0.999 kg): `commander takeoff` ile 2.5 m'ye kalktı, 30 s hover'da yatay sapma < 10 cm, irtifa 2.52–2.55 m, roll/pitch < 0.3°. PX4 hover itki tahmini 0.4616, airframe'deki MPC_THR_HOVER 0.4618 (fark %0.05). İniş ve otomatik disarm sorunsuz. RTF 0.93–1.01 (GUI açıkken).
  - X500 V2 (`dronev olustur holybro_x500_v2` → 2212 920KV + 10x4.5 3S + 5000 mAh, 1.542 kg, airframe 4947): kalktı, hover'da sapma < 5 cm, hover itki tahmini 0.6165, airframe 0.6166. İrtifa 2.43 m'de oturdu (hedef 2.5). RTF ≈1.0. Not: gerçek X500 V2 2216 motor + 4S kullanır; katalogda o itki çifti yok, seçim tahmini katsayılı 2212'ye düştü. X500 mesh'i 20k üçgen (>10k uyarısı) ve hardpoint sapması 2.7 cm; görselde gövde rotorlara göre hafif kaymış görünüyor, uçuşu etkilemiyor.
  - Çalıştırma kalıbı (uav-sim `start_vm_sim.sh` ile aynı): PX4 `HEADLESS=1`, `GZ_IP=127.0.0.1`, `PX4_NET_INTERFACE=<arayüz>`, stdin `tail -f /dev/null` ile açık; GUI ayrıca `gz sim -g --render-engine ogre` ile bağlanır. QGC bağlı değilken kalkış için oturumda `NAV_DLL_ACT 0` ve `COM_RCL_EXCEPT 4` verildi (airframe'e yazılmadı).
- 2026-12-12: K33 + K34 sonrası VM kontrolü (sercan'ın makinesi). `dronev mesh holybro_x500_v2`: PX4 x500_base gövdesi (sha256 kayıtla aynı) montaj yüzeyine oturtuldu, hardpoint sapması 2.7 cm'den **2.3 mm**'ye indi (rapordaki ±0.174 m pad ölçümü ile kayıttaki ±0.1768 m arasındaki fark). Sadeleştirme 216k → 14k üçgende kaldı (hedef 10k; RTF etkilenmedi). Yeni seçimle (T-Motor AIR2213 1000KV + 9.5x4.5, 4S 10000 mAh, 1.909 kg, airframe 4909) X500 V2 yeniden uçtu: 2.5 m'ye kalktı, 2.45 m'de oturdu, yatay sapma < 6 cm, hover gazı tahmini 0.5580 / airframe 0.5582, RTF ≈1.0.
- 2026-12-12: Aşama 1 raporundaki "sercan'ın makinesinde indirilecek" kaynaklar kontrol edildi: indirilemeyen kaynakların hiçbiri lisans kararında `kullanilabilir` değil (Holybro X500/S500 STEP ve 3D baskı dosyaları, GrabCAD, Thingiverse, Printables, CubePilot: `olcu_referansi`; lisans sayfada yok ya da okunamadı). `kullanilabilir` olanların hepsi zaten indirilmiş. Bu yüzden depoya uygun yeni CAD indirilmedi; lisansı belirsiz dosyalar yalnız ölçü referansı olarak ve sercan'ın onayıyla indirilebilir.
- 2026-12-12: sercan'ın onayıyla Holybro'nun X500 V2 STEP montajı (24.6 MB, lisans belirsiz) yalnız ölçü için indirildi, depoya girmedi. Ölçümler (`veri/katalog/cad/holybro_x500_v2.json`): motor ekseni ±178.4 mm (dingil 504.6 mm; sayfada 500 mm), motor yuvası üst yüzü plaka orta düzleminden +11 mm, motor üstü +47.5 mm, plakalar 143.7 mm ve 28 mm aralık, iniş takımı 215 mm (sayfa değerleriyle aynı). `veri/saseler/holybro_x500_v2.json` hardpoint'leri ±0.1768/0.012 → ±0.1784/0.011 m yapıldı, `hardpoint_kaynagi: cad_olcum`. PX4 x500_base görsel mesh'iyle sapma 2.6 mm. 264 test geçiyor.
- 2026-12-19: Codex v0.3 paketi ve Claude'un v0.4 bağımsız incelemesi drone-v ile eşlendi (`docs/arastirma/v03-v04-inceleme.md`). v0.3 drone-v'den habersiz ayrı bir veri katmanı tarif ediyordu; ikinci framework yazılmayacak, bulgular drone-v'ye taşınacak. İlk adım K36 (`fizik-tutarlilik` dalı): atalet kontrolüne asal momentlerde üçgen eşitsizliği (S_C = tr(I)/2·E − I ⪰ 0) eklendi; PX4 `CA_ROTORn_PX/PY/PZ` artık ağırlık merkezine göre yazılıyor (PX4 v1.18 parametre tanımı); kısmi tork tablolarında km/kf oranı ortak satırlardan. Mevcut itki kayıtları değişmedi. 267 test geçiyor, 2 atlandı (Gazebo/SITL bu ortamda yok).
- 2026-12-19: v0.3 bulgularının kalanı (K37–K40, `fizik-tutarlilik` dalı). K37: `dronev katsayi` artık R²'nin yanında satır artıkları ve alt/orta/üst devir dilimi yanlılığı raporluyor; `dronev katsayi-denetim` 38 tabloyu `docs/itki-fit-denetimi.md`ye yazdı, 4'ünde düşük devirde model itkiyi %10–18 fazla tahmin ediyor (hiçbiri şu an seçili değil). K38: PX4 itki eğrisi `THR_MDL_FAC` hesaplanıyor (150/1000 eşlemesinde 0.666); airframe'e öneri yorum olarak, `drone_build.px4_itki_egrisi: true` ile parametre olarak yazılıyor ve MPC_THR_HOVER itki uzayına çevriliyor. Uçuşla doğrulanana kadar varsayılan kapalı. K39: paket geçici dizinde üretilip tek rename ile yerine geçiyor, `dronev_manifest.json` dosya ve girdi özetlerini taşıyor, `dronev paket-dogrula` elle düzenlemeyi yakalıyor, `dronev kur` manifestle uyuşmayan paketi kurmuyor. K40: ham tabloda `rpm_dayanagi` (varsayılan bilinmiyor). Mevcut itki kayıtları bayt bayt aynı. 276 test geçiyor, 2 atlandı.
- 2026-12-19: K41: itki kayıtlarına tablonun ölçülen en düşük devri (`omega_min_olculmus_rad_s`) eklendi, 38 kayıt ham tablolardan yeniden üretildi; hover devri bu değerin altındaysa fizik sonucu dışdeğerleme uyarısı veriyor. Toplu rapordaki 19 seçimin hiçbiri tablo altında hover etmiyor ve hepsi K36 atalet kontrolünden geçiyor. 277 test geçiyor, 2 atlandı.
- 2026-12-19: K38 SITL ile doğrulandı (sercan'ın VM'i, F450 3S, GUI açık). Hover'da fark yok; dinamik 8 m tırmanış/inişte THR_MDL_FAC=0.666 ile PX4'ün itki modeli doğrusal hale geldi (eğim 1.418 → 0.971), irtifa takip hatası yaklaşık yarıya indi (z RMS 7.6 → 4.1 cm, maks 38 → 18 cm). `px4_itki_egrisi` varsayılanı true yapıldı. X500 V2 dinamik uçuşunda aynı sonuç: eğim 1.511 → 0.966, z RMS 8.2 → 3.9 cm, RTF ≈0.98 (GUI açık). Ham ULog ve analizler VM'de `~/dronev_run/k38/` altında.
- 2026-12-19: Katalog aşaması başladı (K42, `katalog-koken` dalı). Şema 1.1: şase, itki çifti ve batarya kayıtlarında her fiziksel alanın kökeni `koken` alanında (olculmus / beyan / hesap / tahmin); eksik veya bilinmeyen köken reddediliyor. 1.0 kayıtlar okunurken otomatik göç ediyor, `dronev katalog-goc` dosyaları yerinde çeviriyor (22 şase, 40 itki, 8 batarya). `dronev katsayi` kökeni ham tablodan yazıyor, 38 itki kaydı yeniden üretildi. `dronev koken-ozeti` kataloğun dağılımını `docs/katalog/koken-ozeti.md`ye yazıyor: hiçbir alan ölçülmüş değil, yarısından fazlası tahmin; veri toplama önceliği buradan okunacak. Fizik sonucu batarya tahminlerini de uyarıyor. 289 test geçiyor, 2 atlandı.
- 2026-12-19: Motor kataloğu (K43, `katalog-motor` dalı). `veri/motorlar` altında 39 motor kaydı (üretici, KV, kütle, vida aralığı, alan kökeni); `dronev motor-katalogu` bunları itki çiftlerinden üretiyor ve aynı motor iki çiftte farklı değerle görünürse duruyor. Katalog yüklenirken her itki çiftinin motoru ve kütle/vida aralığı motor kaydıyla karşılaştırılıyor. Pervane ve ESC kayıtları, verileri henüz tamamen tahmin olduğu için ertelendi. 297 test geçiyor, 2 atlandı.
- 2026-12-19: 3S/4S itki verisi (K44, `katalog-4s-veri` dalı). Daha önce kaydedilmiş SunnySky ve T-Motor tablolarından 13 yeni 4S çift eklendi (3S/4S çift sayısı 10 → 23, motor 39 → 52). Otomatik seçim artık alan kökenine bakıyor: tork ölçümü olmayan çift ölçümlü çiftin gerisinde kalıyor. Şasenin üst pervane sınırına ek olarak 0.6 katı alt sınır var (10"lik gövdeye 5" FPV pervanesi seçilmesin). Beş şasenin seçimi tork ölçümlü MN2806 çiftlerine geçti. F330, QAV250 ve Chimera7 hover kapısının %25 alt sınırı yüzünden hâlâ seçimsiz; karar sercan'da. 311 test geçiyor, 2 atlandı.
- 2026-12-19: F330 sınıfı veri (K45, `katalog-f330-veri` dalı). sercan'ın kararıyla hover kapısı aynı kaldı, QAV250 ve Chimera7 yarış gövdeleri kapsam dışı. SunnySky X serisi üç sayfası kaydedildi; ayrıştırıcı artık "APC8038" gibi 4 haneli pervane kodlarını çözüyor. X2212/X2216/X2220 motorlarıyla 9 yeni 3S/4S çift eklendi (3S/4S çift 32, motor 60). F330 artık otomatik seçim alıyor; S500 V2 ve X500 V2 seçimi X2212 800KV + 9x4.5 4S'ye geçti. 326 test geçiyor, 2 atlandı.
- 2026-12-19: F450 gerçek gövde mesh'i (K46, `katalog-mesh` dalı). F450 artık açık lisanslı (MIT) gerçek 3D modeliyle görünüyor; hardpoint'ler mesh'teki motor merkezleriyle 3,4 mm içinde örtüşüyor, çarpışma kutusu mesh'ten. İşlenmiş mesh önbelleğe alınıyor (kaynak + şase kaydı + hat kodu özeti), aynı paketi ikinci üretim saniyeler sürüyor. 327 test geçiyor, 2 atlandı.
