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

## Depo yapısı
- `CLAUDE.md`: tüm ajanların uyduğu proje kuralları (hedef ortam, yasaklar, fizik kuralları).
- `.claude/agents/`: 7 ajan tanımı (mimar, sema, fizik, sdf-uretici, test-ucus, katsayi, mesh).
- `docs/ajanlar.md`: ajanların genel bakışı, veri akışı, fazlar ve açık teknik soru.

## Varsayılan seçimler (sercan kararı bize bıraktı)
Python 3.10+, Gazebo Harmonic (LTS), yalnızca ArduPilot SITL, SI birimleri, ENU eksenleri.

## Yapılanlar (günlük)
- 2026-12-12: Proje başlatıldı, amaç belirlendi, taslak plan hazırlandı. Henüz kod yok.
- 2026-12-12: Kodun GitHub'da tutulmasına karar verildi. Adım 1 (ajan tanımları) başladı; sercan'ın anlatımı ve referans repolar/kurallar bekleniyor.
- 2026-12-12: Mimari doküman okundu; dokümandaki fazlara göre ajan listesi taslağı çıkarıldı. sercan'ın diğer araştırma notları bekleniyor.
- 2026-12-12: Akış netleşti: ajan tasarımı -> ajanlarla planların detaylandırılması -> framework.
- 2026-12-12: Adım 1 tamamlandı: 7 ajan tanımı, proje kuralları (CLAUDE.md) ve genel bakış dokümanı yazıldı. `ajan-tasarimi` dalına gönderildi.
