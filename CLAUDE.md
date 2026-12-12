# drone-v – Proje kuralları

Bu depo, İHA'lar için otomatik Gazebo model üretim sistemini (CAD-to-Sim) ve onu
geliştiren ajanları içerir. Tüm ajanlar ve geliştiriciler bu kurallara uyar.
Ajan tanımları: `.claude/agents/`. Genel bakış: `docs/ajanlar.md`.

## Hedef ortam (K23, sercan'ın gerçek kurulumu)
- Ana makine Apple Silicon (16 GB) + UTM içinde **Ubuntu 24.04 ARM64** VM.
- **PX4 v1.18 SITL** (birincil otopilot), **Gazebo Harmonic 8.x**, **ROS 2 Jazzy** + Micro XRCE-DDS.
- ArduPilot SITL ikincil hedef olarak desteklenir (`otopilot: ardupilot`, K13).
- Python 3.10+ ; testler `pytest` ile. VM tarafında çalışan kod **NumPy 1.26** ile uyumlu kalır (cv_bridge, numpy>=2 kurulmaz).
- Gazebo: `<render_engine>ogre</render_engine>` (VirGL'de ogre2 çöküyor); `GstCamera` ve `OpticalFlow` sistemleri eklenmez.
- Kamera gerekiyorsa RGB (mono_cam), mesafe için 2B LiDAR; ogre altında derinlik kamerası (R_FLOAT32) kullanılmaz.
- Birimler SI: metre, kilogram, saniye, rad/s, Newton. Açılar radyan.
- Eksenler: model SDF'leri **ENU** (+X ileri, +Y sol, +Z yukarı). NED dönüşümü yalnızca otopilot köprüsünde yapılır.

## Kullanılmayacaklar
- Gazebo Classic (gazebo11), `gazebo_ros` (ROS 1), ROS 1 ve RotorS eklentileri (`rotors_gazebo_plugins`): eski API, Gazebo Sim ile uyumsuz.
- `ignition-*` paket/eklenti adları: Harmonic'te `gz-sim-*-system` adları kullanılır.
- Lisansı belirsiz veya ticari kullanıma kapalı CAD/mesh dosyaları.
- Lisansı GPL olan koddan doğrudan kopya (referans alınabilir, kopyalanamaz). LGPL/Apache/MIT/BSD kodundan alıntı yapılırsa kaynak ve lisans dosyada belirtilir.
- Genel amaçlı "tüm interneti tarayan" bot (doküman Bölüm 3.1): yalnızca seçili kaynaklar için özel ayrıştırıcı.

## Değişmez fizik kuralları (her ajan için)
- Atalet köşegenleri > 1e-6 kg·m² ve üçgen eşitsizliğini sağlar (Ixx+Iyy ≥ Izz vb.).
- Batarya ve sanal aviyonik (160 g) kütleye her zaman dahil edilir.
- Hover itki oranı (hover itkisi / maksimum itki) %25–%70 dışındaysa üretim durur, hata mesajı nedenini söyler (K28).
- Karşılıklı motorların CW/CCW yönleri tork toplamı sıfır olacak şekilde atanır; motor sırası ArduPilot frame düzenine uyar.
- Pervane çapı, komşu motor mesafesi ve gövde yarıçapıyla çakışma testinden geçer.
- Üretilen SDF elle düzenlenmez; değişiklik yalnızca şablon veya veri üzerinden yapılır.

## Veri
- Parça verisi metin tabanlı (JSON/YAML), şema ile doğrulanır. Mesh dosyaları depoya girmez, talep anında önbelleğe alınır.
- Her veri kaydında `kaynak` (URL veya "elle ölçüm") alanı bulunur.

## uav-sim ile entegrasyon (çekirdek koruma)
- drone-v, sercan'ın çalışan uav-sim ortamına **yalnızca ekleme** yapar: `dronev kur` yeni model klasörü ve yeni airframe dosyası ekler.
- PX4 kaynak dosyaları, varsayılan dünyalar, x500 modelleri, uav-sim betikleri ve `copilot/` modülü değiştirilmez.
- Aynı adlı hedef varsa izinsiz üzerine yazılmaz; dronev tarafından kurulmamış bir model hiç ezilmez.
- Copilot (SafeMAV-MCP, CBF-QP, algılama) bu deponun kapsamında değildir; uav-sim içinde kalır.

## Gizlilik
Depo herkese açık: kişisel klasör yolları, kullanıcı adları, şifreler, IP adresleri ve anahtarlar depoya yazılmaz.
Örneklerde `~/src/PX4-Autopilot` gibi genel yollar kullanılır.

## Kapsam dışı (MVP)
Otonom CAD rigging, uçuş kartı donanım detayları, batarya deşarj fiziği, gimbal/kamera/LiDAR faydalı yükleri, rüzgar/türbülans.

## Çalışma düzeni
- Her iş bir dalda yapılır, `main`'e PR ile girer.
- Her önemli değişiklikten sonra `BENI_OKU.md` içindeki "Yapılanlar" bölümü güncellenir: eski kayıtlar silinmez, yenisi eklenir.
