# Uçtan uca entegrasyon testi raporu (ROS 2 + PX4 SITL + Gazebo + QGC)

Tarih: 2026-12-19. Dal: `claude/project-thread-n8htt5`. Test paketi: `e2e/dronev_e2e` (çekirdek `dronev` paketinden
ayrı; ROS 2/px4_msgs yalnızca bu pakette içe aktarılır, `dronev` ROS 2'ye bağımlı değildir).

Kurallar: Çalıştırılmayan test geçti sayılmadı (`results.py` bunu kodla engeller: `executed=False` olan bir test
`gecti` olamaz, `atlandi` ise nedeni yazılmak zorunda). Yalnız simülasyon kullanıldı, gerçek donanıma bağlanılmadı
(Mac'te USB seri aygıt olmadığı QGC açılmadan önce denetlendi). Mevcut ortam bozulmadı: VM'de ayrı klon
(`~/dronev_e2e`), PX4 kaynakları/dünyaları/`~/ros2_ws`/`~/src/drone-v` değiştirilmedi, kurulum yapılmadı, yalnızca
koşucunun başlattığı süreç grupları durduruldu. Tek kalıcı yan etki: PX4'ün `PX4_PARAM_NAV_DLL_ACT=0` değerini
`build/px4_sitl_default/rootfs/parameters.bson`'a yazması (kabul betikleri de aynı ayarı kullanıyor; airframe
değişince sıfırlanır).

## 1. Mevcut test kapsamının denetimi (çalıştırılan / yalnızca yapılandırılan)

Kaynak: VM'de salt okunur envanter (2026-12-19 16:13–16:25 UTC) ve depo taraması.

| Bileşen | Önceki durum | Kanıt |
|---|---|---|
| PX4 v1.18 SITL + Gazebo Harmonic 8.15 (GUI) | **Çalıştırılmış** | `docs/sitl-kabul.md`: 20 gövde kabul uçuşu, ULog analizi |
| MAVLink (pymavlink, UDP 14540) uçuş betikleri | **Çalıştırılmış** | `~/dronev_run/k81/kabul_ucus.py` |
| RTF örnekleme | **Çalıştırılmış** | `gz topic /world/default/stats` |
| Micro XRCE-DDS Agent v2.4.3 | Kurulu, drone-v kapsamında **hiç çalıştırılmamış** | PX4 logu: `uxrce_dds_client` başlıyor, Agent yok, `/fmu` topic'leri ROS'a hiç ulaşmamış |
| ROS 2 Jazzy (rclpy 7.1.13, Fast DDS) | Kurulu, **çalıştırılmamış** | drone-v kodunda rclpy/px4_msgs kullanımı yok |
| px4_msgs (`~/ros2_ws`, release/1.18) | Derlenmiş, **çalıştırılmamış** | — |
| QoS, topic frekansı, zaman senkronu | **Yok** | — |
| ROS 2 Offboard | **Yok** (offboard yalnız MAVLink ile) | — |
| QGroundControl 5.1 (Mac) | Kurulu, PX4'e **bağlanmamış** | PX4 GCS akışı yalnız 127.0.0.1:14550 |
| Depodaki sim testleri | `tests/sim/test_gazebo_sitl.py`: `gz sdf -k` (gazebo işaretli) + `test_sitl_kalkis_hover` **yalnız `pytest.skip` taslağı**; `sitl` işareti ArduPilot `sim_vehicle.py` arıyor, PX4 VM'de bile atlanıyor | |

Sonuç: ROS 2/DDS yolu yapılandırılmış ama hiç uçtan uca çalıştırılmamıştı. Bu raporun testleri o boşluğu kapatır.

## 2. Ortam

| | Hedef ortam (VM, asıl sonuçlar) | Bulut ön denemesi (yalnız kod hata ayıklama) |
|---|---|---|
| Donanım | Apple Silicon Mac + UTM, Ubuntu 24.04.5 ARM64, 6 vCPU, 5.8 GiB RAM, swap yok | x86_64 konteyner, 4 çekirdek |
| PX4 | v1.18.0 (935addf), `px4_sitl_default` | v1.18.0 etiketi, SIH (`sihsim_quadx`, Gazebo yok) |
| Simülatör | Gazebo Harmonic 8.15.0, ogre, GUI açık (`gz sim -g`), dünya `default` | SIH (fizik PX4 içinde) |
| ROS 2 | Jazzy, rclpy 7.1.13, rmw_fastrtps_cpp 8.4.5, ROS_DOMAIN_ID 0 | Jazzy (RoboStack), rclpy 7.1.12 |
| px4_msgs | release/1.18, 103e05c | release/1.18 başı |
| XRCE Agent | v2.4.3 (kaynaktan), UDP 8888 | v2.4.3 (kaynaktan) |
| QGC | 5.1, Mac'te (VM ağında ana makine) | yok |
| Python | 3.12.3, NumPy 1.26.4, psutil 5.9.8, pymavlink 2.4.50 | 3.12, NumPy 1.26.4 |

Bulut ön denemesi hedef ortam değildir; sonuçları yalnız Bölüm 7'de, kodun çalıştığını göstermek için verilir.
Gazebo gerektiren testler orada ATLANDI.

## 3. Yöntem

Tek komut bir SITL oturumu açar ve testleri sırayla koşar; her test `results.json` defterine komut, ortam, beklenen,
gerçek, durum ve metriklerle yazılır:

```bash
source /opt/ros/jazzy/setup.bash && source ~/ros2_ws/install/setup.bash
export PYTHONPATH=<drone-v>/e2e:$PYTHONPATH
python3 -m dronev_e2e run --px4 ~/src/PX4-Autopilot --model gz_holybro_x500_v2_lipo_3s_5000 --airframe 4947 \
    --out runs/R1 [--qgc-target <QGC makinesinin IP'si>]
python3 -m dronev_e2e ozet runs/R1            # Markdown tablo
e2e/kos_katalog.sh ~/src/PX4-Autopilot runs/katalog   # 20 gövde
DRONEV_E2E=1 python3 -m pytest -q -m ros2_sitl tests/e2e   # pytest sarmalayıcısı (varsayılan koşuda atlanır)
```

Oturum (`sitl.py`): ortam meşgulse (başka PX4/gz/aynı portta Agent) açılmaz; `MicroXRCEAgent udp4 -p 8888`,
PX4 (`HEADLESS=1`, `PX4_GZ_SIM_RENDER_ENGINE=ogre`, `ROS_DOMAIN_ID` → `UXRCE_DDS_DOM_ID`), ardından ayrı süreçte
Gazebo GUI. Hazır ölçütü PX4 logunda `Ready for takeoff`. Alıcı: rclpy `EventsExecutor`, BEST_EFFORT/VOLATILE
abonelik (gerekçe Bölüm 6, bulgu 2). Gazebo yer gerçeği `gz.transport13` ile `/world/default/pose/info`'dan,
RTF `/world/default/stats`'tan, CPU/RAM psutil ile 1 Hz, barometre MAVLink'ten pasif dinleyiciyle (hiç mesaj
göndermez) okunur.

| ID | Grup (istenen madde) | Ne ölçülür | Geçme ölçütü ve dayanağı |
|---|---|---|---|
| T00 | ortam | Oturum açılışı | Agent + PX4 + gz GUI, `Ready for takeoff` |
| T01 | 1 keşif | `get_topic_names_and_types`, `ros2 topic list --no-daemon`, düğüm ve servis listesi | `dds_topics.yaml`'daki tüm yayın ve abonelik topic'leri `_vN` sürüm ekiyle görünür, CLI de görür |
| T02 | 2 DDS | 10 × `/fmu/in/vehicle_command` (silahsızken disarm, zararsız) → `vehicle_command_ack`; `/fmu/vehicle_command` servisi | ≥ 9/10 ack, gidiş-dönüş p95 < 50 ms |
| T03a | 3 px4_msgs | `.msg` alan imzası + `MESSAGE_VERSION`, PX4 `msg/` ↔ px4_msgs | DDS'te kullanılan tiplerde fark yok (diğer tiplerdeki farklar bilgi) |
| T03b | 3 px4_msgs | Canlı topic eki `_vN` = px4_msgs sınıfının `MESSAGE_VERSION`'ı | tüm `/fmu` topic'lerinde eşit |
| T04a | 4 IMU | `sensor_combined` yerde 10 s | \|a\| = 9.81 ± 0.5, a_z(FRD) < −9, \|ω\| < 0.1 rad/s |
| T04b | 4 GPS | `vehicle_gps_position` (SensorGps) | fix ≥ 3, uydu ≥ 6, eph < 3 m |
| T04c | 4 barometre | ROS 2'de baro topic'i | PX4 v1.18 yayınlamıyor → ATLANDI (yaml'ı değiştirmek çekirdek korumaya aykırı) |
| T04c-mav | 4 barometre (ek) | MAVLink `SCALED_PRESSURE`, yer ve 2.5 m tutma ortalaması | yer 800–1100 hPa; Δp ≈ −ρgΔh (±max(0.15 hPa, %50)) |
| T04d | 4 odometri | `vehicle_odometry` | pose_frame = 1 (NED), \|q\| = 1 |
| T04e | 4 araç durumu | `vehicle_status`, `vehicle_land_detected`, `battery_status`, `vehicle_local_position` | silahsız, yerde, batarya bağlı, xy/z geçerli, ön kontroller geçti |
| T05a | 5 frekans/kayıp | 12 topic, mesaj zaman damgasıyla frekans, boşluk analizi | eşik frekans (yaml `rate_limit` ve modül hızları); periyodik topic'lerde tahmini kayıp < %1; damga geri gitmez |
| T05b | 5 QoS | yayıncı QoS profili + 3 deneme aboneliği | PX4 yayıncısı BEST_EFFORT/TRANSIENT_LOCAL; RELIABLE abone 0 mesaj + `incompatible_qos` olayı; BE abonelikler veri alır |
| T05c | 5 zaman senkronu | PX4 `synchronized` logu, `timesync_status`, alış − timestamp | senkron kurulmuş, ortak saat tabanı (\|medyan\| < 500 ms), senkron dışı damgalı mesaj yok |
| T06a | 6 dönüşüm | dönüşüm matematiği | gidiş-dönüş < 1e-6 rad; NED kuzey → ENU yaw π/2; NED doğu → ENU yaw 0 |
| T06b | 6 dönüşüm (canlı) | A→B (3 m kuzey, yaw +90° NED): `ned_to_enu(Δodom)` ↔ Δgz; Δyaw | konum farkı < 0.25 m; kuzey = gz +y; odometrinin NED +90° yaw değişimi ENU'da −90° (±5°) ve gz'deki gerçek değişimden < 5° farklı |
| T06c | 6 (bulgu) | Mutlak yönelim: EKF (ENU/FLU'ya çevrilmiş) ↔ gz | her anda < 5° (EKF kestirimini de ölçer) |
| T07 | 7 Offboard | ROS 2 offboard konum görevi, akış kesme, iniş | offboard+arm < 3 s; noktalara < 20 s; tutmada xy < 0.2 m, z < 0.15 m; akış kesilince ≤ 1.5 s içinde güvenli kip; iniş+disarm < 45 s |
| T08 | 8 QGC | `mavlink start -u 18571 -o 14550 -t <QGC ip>`; `mavlink status` | QGC örneğinde `GCS heartbeat valid` |
| T08b | 8 (ek) | VM içi pasif MAVLink dinleyici (QGC yerine geçmez) | HEARTBEAT ~1 Hz, ATTITUDE > 5 Hz |
| T09 | 9 performans | psutil (bileşen bazında CPU/RSS), RTF, T02 gecikmesi | RTF ort ≥ 0.8, boş RAM > 0.3 GB |
| T10 | 10 tekrar | temiz kapanış, PX4 ERROR satırı | artık süreç yok, ERROR yok |

Tekrarlanabilirlik (madde 10): koşu tek komut, sonuçlar makinece okunur JSON; referans model iki kez koşuldu
(Bölüm 4), katalog betikle koşuldu (Bölüm 5). Saf modüller (`frames`, `stats`, `msgcompat`, `results`, `report`)
`tests/e2e/test_e2e_saf.py` ile CI'da (ROS 2'siz) test edilir.

## 4. Sonuç özeti

Son kodla (87f3d55 / 91ee6a9; rapor kodundaki sonraki değişiklikler ölçümü etkilemez) 23 koşu: 3 referans
(X500 V2 iki kez, PX4 x500 bir kez) + katalogdaki 20 gövde, hepsi VM'de Gazebo GUI açık. Toplam 506 test sonucu:
**437 geçti, 24 kaldı, 45 atlandı.** Hiçbir koşu çökmedi (T00/T99 yok), her koşu temiz kapandı (T10).

| Madde | Test | Sonuç (23 koşu) |
|---|---|---|
| 1. Düğüm/topic keşfi | T01 | 23/23 geçti: 31 yayın + 37 abonelik topic'i ve `/fmu/vehicle_command` servisi, ~2.5 s'de |
| 2. PX4↔ROS 2 DDS | T02 | 23/23 geçti: 10/10 ack, gidiş-dönüş p95 12.4–16.8 ms; servis p50 10.8–14.5 ms |
| 3. px4_msgs uyumu | T03a, T03b | 23/23 geçti: 63 DDS tipinde fark yok; 69 canlı topic'in `_vN` eki = px4_msgs `MESSAGE_VERSION` |
| 4. IMU, GPS, odometri, durum | T04a/b/d/e | 23/23 geçti |
| 4. Barometre (ROS 2) | T04c | 23/23 **atlandı**: PX4 v1.18 ROS 2'ye barometre yayınlamıyor |
| 4. Barometre (MAVLink ek kanıt) | T04c-mav | 23/23 geçti: 2.5 m tırmanışta Δp −0.27…−0.32 hPa (beklenen −0.29) |
| 5. Frekans ve kayıp | T05a | 23/23 geçti (sensor_combined ~250 Hz, odometri ~100 Hz, konum/yönelim ~50 Hz, GPS ~10 Hz) |
| 5. QoS | T05b | 23/23 geçti |
| 5. Zaman senkronu | T05c | 22/23 geçti; hexsoon_edu450 2. turda **kaldı** (bulgu 4) |
| 6. ENU/NED, FLU/FRD | T06a, T06b | 23/23 geçti (canlı konum farkı 0.023–0.145 m, eşik 0.25 m) |
| 6. Mutlak yönelim (EKF) | T06c | 23/23 **kaldı** (bulgu 3: dönüşüm değil, EKF yaw kestirimi) |
| 7. ROS 2 Offboard | T07 | 23/23 geçti: tutma hatası xy ≤ 0.135 m, z ≤ 0.075 m; akış kesilince 0.99–1.25 s'de RTL; iniş+disarm 7.1–7.8 s |
| 8. QGroundControl | T08 | R1'de geçti (QGC 5.1, Mac); diğer 22 koşuda **atlandı** (QGC bağlanmadı, bilerek) |
| 8. MAVLink GCS akışı (ek) | T08b | 23/23 geçti |
| 9. CPU/RAM/RTF/gecikme | T09 | 23/23 geçti: RTF ort 0.94–1.02 |
| 10. Tekrarlanabilirlik | T10 + tekrar | 23/23 temiz kapanış; R1/R2 aynı modelde aynı sonuç |

Referans (X500 V2 iki kez + PX4 x500) başarılı olduktan sonra testler katalogdaki 20 gövdeye genişletildi; referansta
kalan tek test (T06c) katalogda da aynı biçimde kaldı.

### 4.1 Durum matrisi

Seçilen airframe'ler `e2e/kos_katalog.sh` kuralıyla (gövde başına en yeni kurulu airframe). hexsoon_edu450 ve
hobbyking_q680_v3'ün 1. tur satırları gz Python bağlarının aralıklı hatası yüzünden yer gerçeği alınamayan koşulardır
(bulgu 5); düzeltmeden (CLI yedeği) sonra 2. turda yeniden koşuldu. Toplamlara yalnız 2. tur girer; 1. tur kayıt için
duruyor.

| Koşu | T03a | T06a | T00 | T01 | T03b | T04a | T04b | T04c | T04d | T04e | T05a | T05c | T05b | T02 | T07 | T06b | T06c | T04c-mav | T08 | T08b | T09 | T10 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R1 gz_holybro_x500_v2_lipo_3s_5000 (4947, +QGC) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | ✓ | ✓ | ✓ | ✓ | ✓ |
| R2 gz_holybro_x500_v2_lipo_3s_5000 (4947) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | ✓ | – | ✓ | ✓ | ✓ |
| R3 gz_x500 (4001) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | ✓ | – | ✓ | ✓ | ✓ |
| dji_f330 (4935) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | ✓ | – | ✓ | ✓ | ✓ |
| dji_f450 (4907) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | ✓ | – | ✓ | ✓ | ✓ |
| dji_f550 (4936) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | ✓ | – | ✓ | ✓ | ✓ |
| dji_s1000 (4937) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | ✓ | – | ✓ | ✓ | ✓ |
| dji_s900 (4971) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | ✓ | – | ✓ | ✓ | ✓ |
| foxtech_hover1 (4996) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | ✓ | – | ✓ | ✓ | ✓ |
| hexsoon_edu450 (4929) 1. tur | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ |   | ✓ | – | ✓ | ✓ | ✓ |
| hexsoon_edu450 (4929) 2. tur | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✗ | ✓ | ✓ | ✓ | ✓ | ✗ | ✓ | – | ✓ | ✓ | ✓ |
| hexsoon_edu650 (4904) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | ✓ | – | ✓ | ✓ | ✓ |
| hobbyking_q680_v3 (4939) 1. tur | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ |   | ✓ | – | ✓ | ✓ | ✓ |
| hobbyking_q680_v3 (4939) 2. tur | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | ✓ | – | ✓ | ✓ | ✓ |
| holybro_s500_v2 (4906) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | ✓ | – | ✓ | ✓ | ✓ |
| holybro_x500_v2 (4949) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | ✓ | – | ✓ | ✓ | ✓ |
| readytosky_s500 (4959) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | ✓ | – | ✓ | ✓ | ✓ |
| readytosky_zd550 (4958) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | ✓ | – | ✓ | ✓ | ✓ |
| readytosky_zd680 (4943) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | ✓ | – | ✓ | ✓ | ✓ |
| tarot_650_sport (4915) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | ✓ | – | ✓ | ✓ | ✓ |
| tarot_680pro (4982) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | ✓ | – | ✓ | ✓ | ✓ |
| tarot_690 (4969) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | ✓ | – | ✓ | ✓ | ✓ |
| tarot_fy650_ironman (4902) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | ✓ | – | ✓ | ✓ | ✓ |
| tarot_xs690 (4938) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | ✓ | – | ✓ | ✓ | ✓ |
| zd850_hexa (4972) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | ✓ | – | ✓ | ✓ | ✓ |

✓ geçti, ✗ kaldı, – atlandı (geçti sayılmaz), boş: test kaydı oluşmadı.

## 5. Ölçümler (madde 9 dahil)

Tutma hataları PX4 `vehicle_local_position` ile ayar noktası arasındadır; T06b konum hatası Gazebo yer gerçeği ile EKF
yer değiştirmesi arasındadır. RTF min değerleri tek örnektir (açılış/kapanış geçişi; p05 değerleri 0.84–0.89).
CPU yüzdeleri tek çekirdek = %100 (VM 6 vCPU); RAM sistem geneli kullanılan.

| Model | ack p95 (ms) | servis p50 (ms) | A tutma xy/z maks (m) | B tutma xy/z maks (m) | akış kesme→kip (s) | iniş+disarm (s) | RTF ort/min | sistem CPU p50 (%) | RAM maks (GB) | gz_gui/gz_server/px4/agent CPU p50 (%) | T06b konum hatası (m) | T06c yer/A2 (°) | Δp baro (hPa) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R1 gz_holybro_x500_v2_lipo_3s_5000 (+QGC) | 13.2 | 11.9 | 0.055/0.041 | 0.075/0.014 | 1.03 | 7.4 | 0.96/0.04 | 20.2 | 1.11 | 27.8/23.35/20.9/4.0 | 0.023 | 7.0/2.0 | -0.324 |
| R2 gz_holybro_x500_v2_lipo_3s_5000 | 15.1 | 13.1 | 0.044/0.057 | 0.057/0.025 | 1.03 | 7.2 | 0.98/0.88 | 19.8 | 1.1 | 26.9/22.85/21.8/4.0 | 0.048 | 7.2/3.0 | -0.305 |
| R3 gz_x500 | 15.5 | 14.4 | 0.027/0.048 | 0.073/0.008 | 1.01 | 7.4 | 0.99/0.88 | 21.3 | 1.24 | 32.8/21.8/20.9/4.0 | 0.04 | 7.1/0.1 | -0.292 |
| gz_dji_f330_tattu_3s_5300_35c | 15.3 | 12.0 | 0.047/0.074 | 0.087/0.01 | 1.05 | 7.1 | 0.98/0.86 | 20.2 | 1.12 | 27.8/24.9/21.8/4.0 | 0.048 | 7.0/2.2 | -0.28 |
| gz_dji_f450_tattu_3s_5300_35c | 14.7 | 11.1 | 0.036/0.065 | 0.135/0.022 | 1.25 | 7.2 | 0.98/0.87 | 19.2 | 1.16 | 27.8/24.8/21.9/4.0 | 0.046 | 7.1/2.7 | -0.281 |
| gz_dji_f550_tattu_3s_5300_35c | 15.2 | 13.2 | 0.037/0.047 | 0.082/0.012 | 1.11 | 7.1 | 0.98/0.89 | 20.3 | 1.16 | 28.8/26.8/20.9/4.0 | 0.088 | 7.0/1.9 | -0.29 |
| gz_dji_s1000_tattu_4s_10000_25c | 14.6 | 10.9 | 0.046/0.058 | 0.041/0.018 | 1.03 | 7.2 | 0.98/0.65 | 19.9 | 1.14 | 29.8/25.8/21.9/4.0 | 0.093 | 7.0/0.8 | -0.302 |
| gz_dji_s900_tattu_4s_10000_25c | 15.8 | 12.8 | 0.034/0.063 | 0.04/0.009 | 1.04 | 7.1 | 0.99/0.87 | 17.2 | 1.14 | 26.9/22.8/21.8/4.0 | 0.026 | 7.1/2.0 | -0.293 |
| gz_foxtech_hover1_tattu_6s_10000_30c | 14.2 | 13.1 | 0.049/0.065 | 0.051/0.011 | 0.99 | 7.2 | 0.98/0.88 | 18.2 | 1.11 | 26.35/21.9/20.9/4.0 | 0.062 | 7.0/1.4 | -0.291 |
| gz_hexsoon_edu450_tattu_3s_5300_35c (2. tur) | 13.4 | 11.3 | 0.049/0.058 | 0.114/0.015 | 1.01 | 7.8 | 0.94/0.01 | 19.8 | 1.06 | 27.9/23.9/19.9/4.0 | 0.027 | 7.0/2.2 | -0.293 |
| gz_hexsoon_edu650_tattu_4s_3700_45c | 12.6 | 14.2 | 0.027/0.061 | 0.072/0.011 | 1.09 | 7.1 | 0.98/0.86 | 18.9 | 1.13 | 25.8/22.9/21.8/4.0 | 0.067 | 7.0/2.4 | -0.286 |
| gz_hobbyking_q680_v3_tattu_4s_10000_25c (2. tur) | 16.8 | 10.8 | 0.055/0.069 | 0.058/0.017 | 1.07 | 7.2 | 0.98/0.84 | 20.4 | 1.08 | 28.3/23.85/18.9/4.0 | 0.055 | 7.1/2.2 | -0.321 |
| gz_holybro_s500_v2_tattu_3s_5300_35c | 13.0 | 12.7 | 0.022/0.062 | 0.124/0.01 | 1.19 | 7.1 | 0.99/0.87 | 21.9 | 1.1 | 29.8/25.8/22.8/4.0 | 0.044 | 7.0/1.8 | -0.281 |
| gz_holybro_x500_v2_tattu_3s_5300_35c | 12.4 | 13.2 | 0.027/0.054 | 0.062/0.016 | 1.07 | 7.2 | 0.99/0.86 | 18.6 | 1.11 | 29.8/22.9/21.85/4.0 | 0.046 | 7.2/2.8 | -0.308 |
| gz_readytosky_s500_tattu_6s_6000_35c | 12.8 | 10.8 | 0.028/0.071 | 0.053/0.023 | 1.15 | 7.2 | 1.0/0.87 | 16.5 | 1.1 | 25.8/21.8/20.9/4.0 | 0.04 | 6.8/1.5 | -0.295 |
| gz_readytosky_zd550_tattu_4s_10000_25c | 15.7 | 11.5 | 0.028/0.058 | 0.048/0.012 | 1.07 | 7.1 | 0.99/0.86 | 19.9 | 1.09 | 26.8/22.8/20.9/4.0 | 0.057 | 7.0/1.2 | -0.266 |
| gz_readytosky_zd680_tattu_4s_10000_25c | 15.8 | 11.5 | 0.03/0.067 | 0.035/0.012 | 1.15 | 7.1 | 0.99/0.88 | 19.4 | 1.08 | 26.8/22.85/20.9/4.0 | 0.036 | 7.0/1.5 | -0.307 |
| gz_tarot_650_sport_tattu_4s_5200_35c | 14.5 | 13.2 | 0.04/0.063 | 0.035/0.014 | 1.09 | 7.2 | 0.99/0.88 | 20.1 | 1.09 | 26.8/23.9/20.9/4.0 | 0.036 | 7.0/1.4 | -0.295 |
| gz_tarot_680pro_tattu_6s_10000_30c | 13.1 | 11.5 | 0.062/0.059 | 0.053/0.015 | 1.09 | 7.2 | 0.98/0.85 | 20.6 | 1.07 | 26.85/22.8/21.8/4.0 | 0.066 | 7.1/1.5 | -0.293 |
| gz_tarot_690_tattu_6s_10000_30c | 12.4 | 13.0 | 0.035/0.07 | 0.113/0.013 | 1.05 | 7.2 | 0.98/0.88 | 18.8 | 1.11 | 26.8/21.9/21.8/4.0 | 0.069 | 7.0/2.3 | -0.311 |
| gz_tarot_fy650_ironman_tattu_4s_10000_25c | 16.4 | 10.9 | 0.044/0.075 | 0.041/0.016 | 1.11 | 7.1 | 0.99/0.86 | 17.6 | 1.11 | 28.8/22.9/18.9/4.0 | 0.067 | 7.0/1.9 | -0.269 |
| gz_tarot_xs690_tattu_4s_10000_25c | 12.8 | 12.8 | 0.047/0.056 | 0.049/0.018 | 1.03 | 7.1 | 0.98/0.86 | 22.4 | 1.12 | 29.8/24.8/19.9/5.0 | 0.04 | 7.1/1.7 | -0.296 |
| gz_zd850_hexa_tattu_6s_6000_35c | 13.4 | 14.5 | 0.024/0.056 | 0.049/0.029 | 1.07 | 7.5 | 1.02/0.51 | 19.2 | 1.12 | 30.8/24.9/18.8/5.0 | 0.145 | 7.2/1.2 | -0.285 |


Okuma: Haberleşme gecikmesi (ROS 2 → Agent → PX4 → Agent → ROS 2 gidiş-dönüşü) p95 13–17 ms, aynı makinede.
Yükün çoğu Gazebo'da (GUI + sunucu ≈ %50 çekirdek), PX4 ≈ %20, Agent ≈ %4, test alıcısı ≈ %13. Sistem CPU p50 %17–22,
RAM ~1.1 GB (5.8 GiB'ın), boş RAM en az 4.4 GB: VM bu yükte darboğaz değil.

### 5.1 Referans koşusunun tam tablosu (R1: X500 V2 + QGC)

Model `gz_holybro_x500_v2_lipo_3s_5000`, airframe 4947; ortam: backend gz, GUI açık, dünya default, ROS_DOMAIN_ID 0, XRCE portu 8888, ogre, `NAV_DLL_ACT=0`, EventsExecutor. Sonuç: 20 geçti, 1 kaldı, 1 atlandı.

| ID | Test | Komut | Beklenen | Gerçek | Durum |
|---|---|---|---|---|---|
| T03a | px4_msgs ↔ PX4 msg tanımları (statik) | `msgcompat.compare(PX4 ~/src/PX4-Autopilot/msg[/versioned], px4_msgs share/msg)` | dds_topics.yaml'daki tüm tiplerde alan imzası ve MESSAGE_VERSION aynı, eksik tip yok | 260 tip; özdeş 259, yalnız sabit farkı ['VehicleCommand'], alan/sürüm farkı yok, eksik yok; DDS tipleri 63: uyumlu | **GEÇTİ** |
| T06a | ENU/NED ve FLU/FRD dönüşüm matematiği | `dronev_e2e.frames` | gidiş-dönüş < 1e-6 rad; NED kuzey → ENU yaw π/2; NED doğu → ENU yaw 0 | gidiş-dönüş 0.0; yaw_kuzey 1.570796; yaw_dogu 0.0; NED kuzey → ENU [0,1,0]; FRD aşağı → FLU [0,0,−1] | **GEÇTİ** |
| T00 | SITL oturumu başlatma | `python -m dronev_e2e run --px4 ~/src/PX4-Autopilot --model gz_holybro_x500_v2_lipo_3s_5000 --airframe 4947 --qgc-target <ip> --out …` | Agent + PX4 + Gazebo (GUI) başlar, PX4 'Ready for takeoff' | hazır: 14.1 s; süreçler gz_gui, px4, xrce_agent | **GEÇTİ** |
| T01 | ROS 2 düğüm/topic keşfi | `rclpy get_topic_names_and_types; ros2 topic list --no-daemon --spin-time 5` | 31 yayın + 37 abonelik topic'i `_vN` ekiyle görünür; CLI aynı yayınları görür | 2.5 s'de 71 topic; eksik yok; CLI'de 31/31; servis /fmu/vehicle_command | **GEÇTİ** |
| T03b | px4_msgs sürüm sabitleri = canlı topic ekleri | `px4_msgs.msg.<Tip>.MESSAGE_VERSION` | her `_vN` eki = MESSAGE_VERSION | 69 topic; uyumsuz yok | **GEÇTİ** |
| T04a | IMU (sensor_combined) | yerde 10 s | \|a\| = 9.81±0.5, a_z(FRD) < −9, \|ω\| < 0.1 rad/s | a_ort [0.001, 0, −9.800], \|ω\|max 0.0021, n=191 | **GEÇTİ** |
| T04b | GPS (SensorGps) | yerde 10 s | fix ≥ 3, uydu ≥ 6, eph < 3 m | fix 3, uydu 10, eph 0.90, lat 47.397971, lon 8.546164 | **GEÇTİ** |
| T04c | Barometre ROS 2'de | dds_topics.yaml + topic listesi | baro topic'i görünür | PX4 v1.18 yayınlamıyor | **ATLANDI** |
| T04d | Odometri | yerde 10 s | pose_frame 1 (NED), \|q\| = 1 | pose_frame 1, velocity_frame 1, \|q\| 1.00000 | **GEÇTİ** |
| T04e | Araç durumu | yerde 10 s | silahsız, yerde, batarya bağlı, xy/z geçerli, ön kontroller geçti | arming 1, nav 4, preflight True, landed True, 16.20 V, xy/z geçerli | **GEÇTİ** |
| T05a | Frekans ve kayıp | BEST_EFFORT abonelik, 10 s | eşik frekans; periyodik topic'lerde kayıp < %1; damga geri gitmez | sensor_combined 249.6 Hz (kayıp %0.12, 1 damga sıçraması); odometri 100.1; local/attitude/global 50.0; GPS 10.0; batarya 1.0; timesync 1.0; status 2.0 Hz; diğerleri kayıp %0 | **GEÇTİ** |
| T05c | Zaman senkronu | PX4 log + timesync_status + (alış − timestamp) | senkron; \|medyan\| < 500 ms; senkron dışı damga yok | senkron; medyan 7.98 ms, p95 9.0 ms; senkron dışı damga yok | **GEÇTİ** |
| T05b | QoS | yayıncı QoS + 3 deneme aboneliği | PX4 BEST_EFFORT/TRANSIENT_LOCAL; RELIABLE 0 mesaj + olay; BE abonelikler veri alır | yayıncı BEST_EFFORT/TRANSIENT_LOCAL; RELIABLE 0 mesaj, 1 incompatible_qos (RELIABILITY); BE/VOLATILE 396, BE/TRANSIENT_LOCAL 266 mesaj | **GEÇTİ** |
| T02 | İki yönlü DDS | 10 × /fmu/in/vehicle_command → ack | ≥ 9/10 ack, p95 < 50 ms | 10/10, p50 12.2 ms, p95 13.2 ms; servis 5/5, p50 11.9 ms | **GEÇTİ** |
| T07 | ROS 2 Offboard | OCM + TrajectorySetpoint 20 Hz; A → B (3 m kuzey, yaw 90°) → A; akış kesme; NAV_LAND | engage < 3 s; tutma xy < 0.2, z < 0.15 m; akış kesilince ≤ 1.5 s güvenli kip; iniş+disarm < 45 s | engage 0.02 s; A xy 0.055 z 0.041; B xy 0.075 z 0.014; akış kesme → RTL 1.03 s; iniş+disarm 7.4 s | **GEÇTİ** |
| T06b | ENU/NED + FLU/FRD canlı | A→B: ned_to_enu(Δodom), q_ned_frd_to_enu_flu ↔ gz pose | konum farkı < 0.25 m; kuzey = gz +y; Δyaw dönüşümü −90° ±5°, gz ile < 5° | Δodom→ENU [−0.015, 3.004, 0.001], Δgz [−0.019, 3.014, −0.019], hata 0.023 m; Δyaw gz −92.13°, odom→ENU −89.96° | **GEÇTİ** |
| T06c | Mutlak yönelim EKF ↔ gz | quat_angle_between | her anda < 5° | yer 7.01°, A 5.07°, B 2.90°, A2 2.00° | **KALDI** |
| T04c-mav | Barometre MAVLink (ek) | pymavlink pasif 14550 | yer 800–1100 hPa; Δp ≈ −0.295 hPa | yer 1013.23, A 1012.91 hPa, Δp −0.324 hPa, Δh 2.50 m | **GEÇTİ** |
| T08 | QGroundControl | `mavlink start -u 18571 -o 14550 -t <qgc_ip> -r 400000`; `mavlink status` | GCS heartbeat valid | heartbeat True; rx 20.9 B/s | **GEÇTİ** |
| T08b | MAVLink GCS akışı (VM içi) | pymavlink udpin:127.0.0.1:14550 | HEARTBEAT ~1 Hz, ATTITUDE > 5 Hz | HEARTBEAT 0.97 Hz, ATTITUDE 48.5 Hz, 33 tip | **GEÇTİ** |
| T09 | CPU, RAM, RTF | psutil + /world/default/stats | RTF ort ≥ 0.8; boş RAM > 0.3 GB | RTF ort 0.965, p05 0.88; CPU p50 %20.2; RAM 1.08 GB, en az boş 4.65 GB; gz_gui %27.8 / 312 MB, gz_server %23.4 / 173 MB, px4 %20.9 / 19 MB, agent %4.0 / 26 MB, alıcı %12.9 / 116 MB | **GEÇTİ** |
| T10 | Temiz kapanış | yalnız kendi süreç grupları | artık süreç yok, ERROR yok | artık yok; ERROR 0 | **GEÇTİ** |


Diğer koşuların tam tabloları: `python3 -m dronev_e2e ozet <koşu klasörü>` (sonuçlar VM'de `~/dronev_e2e/runs3/` ve ana makinedeki proje klasöründe; her koşuda `results.json` + PX4/Agent/GUI logları).

## 6. Bulgular

1. **Barometre ROS 2'ye çıkmıyor (yapılandırma, PX4 v1.18).** `dds_topics.yaml`'da `vehicle_air_data`/`sensor_baro`
   yok; `sensor_combined` yalnız ivme ve jiroskop taşır. Barometre verisinin varlığı ve fiziği MAVLink
   `SCALED_PRESSURE` ile doğrulandı (2.5 m'de −ρgh ile tutarlı). ROS 2'de gerekirse PX4'te `dds_topics.yaml`'a
   ekleme yapılıp yeniden derlemek gerekir; bu, çekirdek koruma kuralı (PX4 kaynakları değiştirilmez) nedeniyle
   yapılmadı ve karar gerektirir.
2. **Python alıcısında yürütücü seçimi sonucu belirliyor.** rclpy `MultiThreadedExecutor` ile ~700 msj/s'lik akışta
   alıcı CPU'su %97'ye çıktı, topic'lerde %50–60 "kayıp" ve 200–400 ms komut gecikmesi ölçüldü (bulut ön denemesi);
   kayıp DDS'te değil alıcıdaydı. Jazzy `rclpy.experimental.EventsExecutor` ile alıcı %10–13 CPU, kayıp ~0, gecikme
   12–16 ms. uav-sim'deki Python ROS 2 düğümleri (copilot) yüksek hızlı `/fmu/out` topic'lerine abone oluyorsa aynı
   etki beklenir; bu depo kapsamında değil, uav-sim için not.
3. **EKF yaw kestirimi yerde Gazebo gerçeğinden ~7° sapıyor (T06c, 23/23).** Yerde 6.85–7.24°, uçuşta azalıyor
   (A2'de 0.1–3.0°). Eksen dönüşümü kaynaklı değil (T06b geçiyor, fark bütün gövdelerde, PX4'ün kendi x500'ünde de
   aynı). **Neden bulundu (bkz. 6.1):** Gazebo Harmonic manyetometresi sapmayı (declination) kendi kaba tablosundan ve
   ters işaretle üretiyor; PX4 EKF2 ise WMM'den +3.41° kullanıyor. Simülasyon yapımı bir tutarsızlık; dönüşüm ya da
   drone-v modeli hatası değil. Ölçüt gevşetilmedi, T06c "kaldı" olarak kalıyor.
4. **uXRCE zaman senkronu ofseti oturuma göre değişiyor (T05c, 1/23 kaldı).** Odometri "alış − timestamp" medyanı
   koşudan koşuya 8–573 ms (gidiş-dönüş gecikmesi hep ~13 ms). hexsoon_edu450 2. turda 573 ms ile 500 ms ölçütünü
   aştı. Bu bir iletim gecikmesi değil, lockstep simülasyonda ajan saati ile PX4 saati arasındaki senkron filtresinin
   oturduğu ofset; ROS 2 tarafında `timestamp`'i duvar saatiyle karşılaştıran (ör. veri tazeliği kontrolü yapan) kod
   bu kadar hata görebilir. İlk katalog turunda iki gövdede senkron düzeltmesi anında PX4 açılış saatiyle damgalanmış
   (senkronsuz) tek mesaj da görüldü; son turda tekrarlanmadı. Ölçüt değiştirilmedi.
5. **gz Python bağlarında aralıklı hata.** `gz.transport13` geri çağırmasında yaklaşık her 10 koşudan birinde
   "No message class registered for 'gz.msgs.Pose'"; açık import çözmedi. Yer gerçeği bu durumda `gz topic` CLI'ye
   düşüyor (q680 2. turda 4 kez kullanıldı, T06b geçti). Kök neden belirsiz (vendor paketindeki protobuf tanım havuzu).
6. **GCS'siz hazır olma.** x500 ve drone-v airframe'leri `NAV_DLL_ACT=2`: GCS yokken PX4 "No connection to the GCS"
   ile hazır olmuyor (ilk koşu bu yüzden kaldı). Koşucu `PX4_PARAM_NAV_DLL_ACT=0` verir (kabul betikleriyle aynı);
   `--px4-param` ile değiştirilebilir.
7. **QGC bağlantısı.** PX4 SITL GCS akışı varsayılan olarak yalnız 127.0.0.1:14550'ye gider; Mac'teki QGC'nin
   görmesi için çalışma zamanında `mavlink start -u 18571 -o 14550 -t <Mac IP>` gerekti (kalıcı değişiklik yok).
   QGC'nin heartbeat'i PX4'te görüldü (`GCS heartbeat valid`, rx 20.9 B/s, sysid 255). QGC ekran görüntüsü Mac'te
   ekran kaydı izni olmadığından alınamadı; kanıt PX4 tarafındaki `mavlink status`.
8. **Küçük gözlemler.** `timesync_status.round_trip_time` DDS kaynağında hep 0 (alan doldurulmuyor). px4_msgs
   (release/1.18, 103e05c) PX4 v1.18.0'dan yalnız bir sabitle önde (`VEHICLE_CMD_DO_SET_MISSION_CURRENT`), wire
   uyumlu. PX4 ROS 2'de düğüm olarak görünmez (yayıncı `_CREATED_BY_BARE_DDS_APP_`); keşif topic üzerinden yapılmalı.
   PX4 yayıncı QoS'u BEST_EFFORT/TRANSIENT_LOCAL: RELIABLE abonelik hiç veri almaz (T05b'de doğrulandı).

### 6.1 EKF yaw sapmasının nedeni (yalnız simülasyon deneyi)

Deney aracı: `python -m dronev_e2e.yaw_deney` (dal `claude/ekf-yaw-deney`). Araç yerde, gerçek yaw NED 90° (gz pozu).
HIGHRES_IMU manyetometresinden eğim düzeltmeli manyetik yön (`yaw_mag`) ve EKF yaw'ı (ATTITUDE) karşılaştırılır.
`D_sim = yaw_gerçek − yaw_mag`, simülasyonun PX4'e gösterdiği etkin sapmadır. VM: PX4 v1.18.0, gz-sim 8.15.0.

| Koşu | Model / ayar | D_sim (°) | EKF2_MAG_DECL (°) | EKF yaw hatası (°) | Beklenen = DECL − D_sim |
|---|---|---|---|---|---|
| Y1 | gz_x500 4001, varsayılan (DECL_TYPE=3) | −3.58 ±0.05 | 3.406 (WMM) | 7.01 | 6.99 |
| Y3 | X500 V2 4947, varsayılan | −3.66 ±0.06 | 3.406 | 7.09 | 7.07 |
| Y4 | gz_x500 4001, varsayılan (geri yüklemeden sonra) | −3.57 ±0.06 | 3.406 | 6.99 | 6.97 |
| Y2 | DECL_TYPE=0, MAG_DECL=−3.58 | −3.80 | −3.58 (kullanılmadı) | 3.91 | EKF sapmayı 0 aldı: 0 − (−3.80) = 3.80 |
| Y5 | DECL_TYPE=2, MAG_DECL=−3.58 | −3.61 | 3.406 (açılışta WMM ile ezildi) | 7.04 | 7.02 |
| Y6 | DECL_TYPE=2, koşu ortasında MAG_DECL=−3.6 | −4.58 ±0.98 | −3.6 | önce 7.05 → sonra 5.52 | 0.98 (yakınsamadı, aşağıya bkz.) |

Sonuç: EKF yaw hatası her koşuda `EKF2_MAG_DECL − D_sim` ile 0.03° içinde örtüşüyor. 7°'nin iki bileşeni:

1. **PX4 tarafı (+3.41°):** EKF2 sapmayı WMM'den (47.398°K, 8.546°D için 3.406°) alıyor. Bu gerçek dünyaya göre doğru.
2. **Gazebo tarafı (−3.6°):** gz-sim 8 `Magnetometer` sistemi dünyada `spherical_coordinates` varken dünya
   SDF'indeki `<magnetic_field>` değerini kullanmıyor. Alanı kendi 10° ızgaralı tablosundan hesaplıyor (aynı konum
   için sapma +2.56°, eğim 63.25°, 0.481 G). Vektörü NED olarak kuruyor (`use_earth_frame_ned` varsayılanı true),
   ama sensör bunu ENU dünya pozuyla döndürüyor. PX4 köprüsü de (`GZBridge::magnetometerCallback`, "weird left
   handed" notu) bunu `(−y, −x, z)` ile FRD'ye çeviriyor. Analitik olarak, her yaw için ölçülen yön
   `ψ_gerçek + d` çıkıyor, yani PX4 sapmayı **−d = −2.56°** görüyor (dönüş doğru, yalnız sapmanın işareti ters).
   Model SDF'indeki "TODO: fix units and coordinate system … gz-sim PR 2460" notu bu sorunu işaret ediyor. Kalan
   −1.05°'yi VM'de önceki koşularda öğrenilip kalıcı yazılmış `CAL_MAG0_XOFF = 0.004 G` açıklıyor (0.004/0.217 rad).
   EKF, sapma tutarsızlığının bir kısmını manyetometre ofseti olarak öğrenmiş. Düzeltilmiş tahmini FRD vektörü
   (−0.0137, −0.2171) G, ölçülen (−0.0136, −0.2172) G ile örtüşüyor. z bileşeni (0.380 tahmin, 0.405 ölçüm) açıklanmadı;
   yatay yönü etkilemiyor.

PX4 v1.18 parametre davranışı (kaynakta doğrulandı, `mag_control.cpp::getMagDeclination`,
`EKF2.cpp::UpdateMagCalibration`, `estimator_interface.h::get_mag_decl_deg`):

- `EKF2_MAG_DECL` yalnız `EKF2_DECL_TYPE` bit 1 (SAVE) açıkken kullanılıyor. DECL_TYPE=0 sapmayı 0 yapıyor (Y2).
  Bu, parametre açıklamasındaki "bit 0 kapalıysa hep EKF2_MAG_DECL kullanılır" ifadesiyle çelişiyor.
- Bit 1 açıkken GPS gelince WMM değeri açılışta bir kez `EKF2_MAG_DECL`'e yazılıyor (Y5). Bu yüzden açılışta sabit
  bir kullanıcı sapması verilemiyor.
- Koşu ortasında verilen değer tutuyor ve EKF yaw'ı gerçeğe doğru çekiyor (Y6: 7.05° → 5.52°). Ama aynı anda
  manyetometrenin kalibre edilmiş çıktısı kayıyor (D_sim std 0.98°). Neden doğrulanmadı; olası açıklama, EKF'nin
  çevrim içi ofset öğrenmesinin tutarsızlığı yeniden emmesi. Tam yakınsama gösterilemedi.

Geri yükleme: Y2/Y5/Y6'nın kalıcı yazdığı parametreler her seferinde 4001 için `EKF2_DECL_TYPE=3`,
`EKF2_MAG_DECL=0` ile açılışla geri alındı. `param show` sonrası değerler: DECL_TYPE 3, MAG_DECL 3.4058 (WMM, varsayılan
davranış). `CAL_MAG0_*` ofsetlerine dokunulmadı (bu deneyden önce de vardı). PX4 kaynağı, dünyalar ve x500 modelleri
değiştirilmedi.

Neden düzeltilmedi: Bu tutarsızlığı kaldırmanın üç yolu var ve hepsi çekirdek koruma kuralının (PX4 kaynakları,
varsayılan dünyalar ve x500 modelleri değiştirilmez) dışında kalıyor. Bu yollar: GZBridge eşlemesini düzeltmek,
gz-sim'in sonraki sürümündeki (PR 2460) birim/eksen düzeltmesini almak, ya da dünya konumunu/manyetometre eklentisini
değiştirmek. Gerçek araçta bu hata yok. ROS 2 tarafında mutlak yönelimi Gazebo ile karşılaştıran bir test, bu
ortamda yerde ~7° fark bekleyecek.

## 7. Bulut ön denemesi (hedef ortam değil)

Kodu VM'e götürmeden önce x86_64 konteynerde PX4 v1.18.0 SIH + ROS 2 Jazzy (RoboStack) + px4_msgs (release/1.18) +
Agent v2.4.3 kuruldu ve koşucu 6 kez çalıştırıldı. Son koşu: T00, T01, T02 (p95 16 ms), T03a/b, T04a/b/d/e,
T04c-mav, T05a/b/c, T08b, T10 geçti; T06b, T09 (Gazebo yok) atlandı; T07 kaldı (SIH aracının konum tutması
0.25–0.30 m, ölçüt 0.2 m; VM'de Gazebo'da 0.02–0.14 m). Bulgu 2 burada bulundu. Bu sonuçlar hedef ortamın yerine
geçmez.

## 8. Ölçüt değişiklikleri (veriden sonra yapılanlar, şeffaflık için)

Eşik değerleri hiç değiştirilmedi. Yöntem değişiklikleri:
- T05a kayıp tahmini: `rate_limit`'li topic'lerde boşluk eşiği 2.5× medyan periyot (kaynak periyodu sınırın katı
  değilse aralıklar 1×/2× dizilir); bir boşluk ancak alış zamanında da görülüyorsa kayıp sayılır, yalnız damgadaki
  sıçrama senkron düzeltmesi olarak ayrı sayılır; `timesync_status` periyodik değil (oturum başına yayın).
- T05c: `round_trip_time` ölçüt değil (hep 0); senkron dışı damgalı mesaj sayısı ölçüte eklendi (daha sıkı).
- T06: tek test ikiye ayrıldı. T06b eksen kuralını ölçer (konum değişimi + odometrinin yaw değişiminin ENU'ya
  çevrimi + gerçek yaw değişimiyle tutarlılık); T06c mutlak yönelimi ölçer ve EKF hatasını içerdiği için ayrı
  raporlanır. Eşik ikisinde de 5°.
- T07: akış kesilince "irtifa > 1 m korunur" yerine "güvenli kipe geçer" (PX4 RTL'ye geçip kalkış noktasına iner;
  ilk ölçüt PX4'ün doğru davranışını kaldı sayıyordu).

## 9. Açık problemler ve sonraki adımlar

1. EKF yaw sapması (bulgu 3): neden bulundu (6.1). Kalan iş: Gazebo'da sapma işaretinin düzelmesi upstream'e bağlı
   (gz-sim PR 2460 / GZBridge eşlemesi). Y6'daki manyetometre kayması ve z bileşeni farkı açıklanmadı. İstenirse
   uav-sim'e ait olmayan ayrı bir test dünyasında `spherical_coordinates` olmadan deneme yapılabilir (karar gerekir).
2. Barometrenin ROS 2'ye yayınlanması isteniyorsa PX4 `dds_topics.yaml` değişikliği (çekirdek koruma istisnası,
   karar gerekir).
3. Zaman senkronu ofseti (bulgu 4): uav-sim'de tazelik kontrolü yapan düğümler için 0.5–1 s pay veya
   `timestamp_sample` yerine alış zamanı kullanımı değerlendirilmeli.
4. QGC testi otomatik koşuda ancak QGC açıkken anlamlı; katalog koşularında bilerek atlandı.
5. CI: saf testler (`tests/e2e/test_e2e_saf.py`) GitHub Actions'ta koşar; SITL testi CI'da yok (VM gerektirir),
   `DRONEV_E2E=1` ile VM'de çalıştırılır.
6. ROS 2 tarafında uzun süreli (dakikalar) kayıp ve bant genişliği testi, çoklu araç (namespace `px4_1`), ArduPilot
   DDS yolu kapsam dışında kaldı.
