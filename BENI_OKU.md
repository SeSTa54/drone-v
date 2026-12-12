# BENİ OKU – drone-v: İHA Ajanlar ve Framework Projesi

## Proje özeti
Amaç: Önce yapay zekâ ajanları oluşturmak, ardından bu ajanların üzerine
yeniden kullanılabilir bir framework kurmak.

Ürün: İHA'lar için otomatik Gazebo model üretim sistemi (CAD-to-Sim). Katalogdan
seçilen şase + motor/pervane + batarya, fizik doğrulamasından geçirilip Gazebo'da
uçurulabilir SDF paketine (model.sdf, model.config, meshes) dönüştürülür.
Kaynak: sercan'ın mimari dokümanı (Drone ve İHA Gazebo Model Üretim Sistemi, v1.0).
Depo: github.com/SeSTa54/drone-v

## Plan (sercan onayladı, 2026-12-12)
1. **Ajan tasarımı:** Her ajanın görevi, girdi/çıktısı, araçları, kuralları ve referans repoları yazılır.
2. **Planları ajanlarla detaylandırmak:** Tasarlanan ajanlar, mimari dokümandaki fazları ayrıntılı iş planlarına dönüştürür.
3. **Framework'ü yazmak:** Detaylı planlara göre framework kodlanır ve drone-v deposuna eklenir.

## Hızlı başlangıç
```bash
pip install -e ".[dev]"
dronev uret veri/ornekler/f450_3s.json --zip   # ciktilar/f450_3s/ paketini üretir
dronev fizik veri/ornekler/f450_3s.json        # yalnızca fizik sonucu (JSON)
pytest                                         # 44 test; Gazebo/SITL testleri kurulum yoksa atlanır
```
Gazebo'da denemek için: `export GZ_SIM_RESOURCE_PATH=$PWD/ciktilar` ve `gz sim -r ciktilar/f450_3s/dunya.sdf`,
ardından `ardupilot.parm` ile ArduCopter SITL (`--model JSON`). Gazebo'da henüz uçurulmadı (F1-24..27).

## Depo yapısı
- `CLAUDE.md`: tüm ajanların uyduğu proje kuralları (hedef ortam, yasaklar, fizik kuralları).
- `.claude/agents/`: 7 ajan tanımı (mimar, sema, fizik, sdf-uretici, test-ucus, katsayi, mesh).
- `docs/ajanlar.md`: ajanların genel bakışı, veri akışı, fazlar.
- `docs/plan/faz-1.md`: mimar ajanının Faz 1 planı (28 iş kalemi, sözleşmeler, F450 değerleri).
- `docs/kararlar.md`: mimari kararlar K1–K13.
- `dronev/sema/`: Pydantic sözleşme modelleri, katalog, JSON Schema dışa aktarımı.
- `dronev/fizik/`: kütle, CoG, atalet (paralel eksen), hover kapısı, güvenlik kontrolleri.
- `dronev/sdf/`: Jinja2 bağlamı, lift_drag motor stratejisi, paket yazıcı, SDF doğrulama.
- `dronev/cli.py`: `dronev uret | fizik | sema-disa-aktar` (çıkış kodları 0/2/3/4/5).
- `sablonlar/`: model.sdf, LiftDrag + ArduPilotPlugin, model.config, test dünyası, ArduPilot parametreleri.
- `veri/`: F450 şasesi, 2212 920KV + 10x4.5 itki çifti (tahmini), 5 batarya, 2 örnek build.
- `sema/`: üretilmiş JSON Schema dosyaları. `tests/`: pytest.

## Faz 1 durumu
| İş kalemleri | Durum |
|---|---|
| F1-01, F1-07..F1-16 (iskelet, şema, katalog, veri, fizik) | Tamam |
| F1-17..F1-19, F1-21..F1-23 (şablonlar, lift_drag, paket, CLI, statik testler) | Tamam |
| F1-04..F1-06 (motor modeli kararı) | Kaynak koddan karar verildi (K13); SITL ile teyit bekliyor |
| F1-20 (ikinci motor modeli, MMM) | Ertelendi: köprü eklentisi gerekiyor (K13) |
| F1-02 (CI), F1-03 (sim ortamı), F1-24..F1-28 (Gazebo/SITL uçuş testleri) | Yapılacak: Gazebo + ArduPilot kurulu makine gerekiyor |

## Varsayılan seçimler (sercan kararı bize bıraktı)
Python 3.10+, Gazebo Harmonic (LTS), yalnızca ArduPilot SITL, SI birimleri, ENU eksenleri.

## Yapılanlar (günlük)
- 2026-12-12: Proje başlatıldı, amaç belirlendi, taslak plan hazırlandı. Henüz kod yok.
- 2026-12-12: Kodun GitHub'da tutulmasına karar verildi. Adım 1 (ajan tanımları) başladı; sercan'ın anlatımı ve referans repolar/kurallar bekleniyor.
- 2026-12-12: Mimari doküman okundu; dokümandaki fazlara göre ajan listesi taslağı çıkarıldı. sercan'ın diğer araştırma notları bekleniyor.
- 2026-12-12: Akış netleşti: ajan tasarımı -> ajanlarla planların detaylandırılması -> framework.
- 2026-12-12: Adım 1 tamamlandı: 7 ajan tanımı, proje kuralları (CLAUDE.md) ve genel bakış dokümanı yazıldı. `ajan-tasarimi` dalına gönderildi.
- 2026-12-12: Adım 2 tamamlandı: mimar ajanı Faz 1 planını (28 iş kalemi) ve K1–K12 kararlarını yazdı.
- 2026-12-12: Adım 3 (Faz 1 çekirdeği) yazıldı: şema, katalog, fizik motoru, SDF üretici, CLI, F450 verisi, 44 test (hepsi geçiyor, 2 sim testi atlandı). `dronev uret` F450 paketini üretiyor (0.999 kg, hover gazı 0.543).
- 2026-12-12: K13: ArduPilotPlugin COMMAND (gz.msgs.Double) ile MulticopterMotorModel (gz.msgs.Actuators) uyumsuz olduğu kaynak koddan doğrulandı; varsayılan motor modeli lift_drag yapıldı, kanat alanı kf'ye kalibre ediliyor.
