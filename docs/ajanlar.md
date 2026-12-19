# Ajanlar – Genel Bakış

Kaynak: "İnsansız Hava Araçları için Otomatik Gazebo Model Üretim Sistemi (CAD-to-Sim)" mimari dokümanı v1.0.
Kurallar: `CLAUDE.md`. Tanımlar: `.claude/agents/*.md` (Claude Code alt ajan biçimi).

## Ajanlar ve sorumluluk
| Ajan | Doküman aşaması | Ana çıktı | Faz |
|---|---|---|---|
| mimar | Tümü | Faz planları, arayüz sözleşmeleri, kararlar | Her faz |
| sema | 1, 2A–2C | Pydantic modelleri, JSON şemaları, örnek veri, uyum filtresi | 1 |
| fizik | 3 | Kütle, CoG, atalet, hover kapısı, güvenlik kontrolleri | 1 |
| sdf-uretici | 4–5 | Jinja2 şablonları, model.sdf paketi, PX4 airframe (ArduPilot köprüsü ikincil) | 1 |
| test-ucus | Doğrulama | Statik testler + PX4 SITL/Gazebo kalkış-hover testi | 1 |
| katsayi | 1B, Problem 3 | kf, km, ω_max eğri uydurma | 2 |
| mesh | 1A, Problem 2 | trimesh boru hattı, .dae ve çarpışma geometrisi | 3 |
| katalog | 1A, Bölüm 3.1 | Şase keşfi: ölçü çıkarma, açık 3D model + lisans filtresi, şase taslağı, keşif raporu (`dronev kesfet`, K30) | 2–4 |
| denetci | Doğrulama | PR öncesi salt okunur dal denetimi: kanıt defteri, ruff, gizlilik, belge güncelliği (K71) | Her PR |

Faz 4 (scraping, PX4, faydalı yük) için ajanlar Faz 3 sonunda `mimar` tarafından tanımlanacak.

## Veri akışı
```
katsayi ─┐            mesh ─┐
         ▼                  ▼
       sema (parça veritabanı + drone_build.json)
         ▼
       fizik (FizikSonucu, hover kapısı)
         ▼
       sdf-uretici (model.sdf paketi)
         ▼
       test-ucus (rapor) ──► hata varsa ilgili ajana geri
```

## Fazlar (doküman Bölüm 7)
1. Çekirdek fizik + parametrik SDF, tek örnek (F450) ile Gazebo'da ilk uçuş.
2. Katsayı dönüştürücü + 15–20 şase, 20–30 motor-pervane veritabanı + uyum filtresi.
3. trimesh boru hattı + hardpoint işaretleme web arayüzü.
4. Seçili kaynaklar için veri çekme adaptörleri + ikinci otopilot + faydalı yük.

## Hedef ortam ve kapsam (K23–K25)
Birincil hedef sercan'ın uav-sim ortamı: UTM Ubuntu 24.04 ARM64, Gazebo Harmonic, PX4 v1.18 SITL, ROS 2 Jazzy.
PX4 modelleri MulticopterMotorModel kullanır (kf/km doğrudan); ArduPilot ikincil hedef, LiftDrag ile (K13).
`dronev kur` üretilen modeli PX4 ağacına yalnız ekleme yaparak kurar. Copilot (SafeMAV-MCP) uav-sim'de kalır.

## Bir ajanı kullanmak
Claude Code bu depoda açıldığında ajanları otomatik tanır. Örnek: "sema ajanını kullanarak F450 kaydını oluştur".

## Ajan kapıları ve skill'ler (K71)
ros2-agent-kit'ten uyarlanan proje düzeyi iş akışı: `.claude/settings.json` kancaları `araclar/ajan_kapisi.py`'yi
çağırır (DV0–DV6), skill'ler `.claude/skills/` altında (`dogrulama`, `kod-inceleme`, `pr-hazirla`, `dal-temizlik`).
Test sonucu yalnız kanıt defterindeki koşuyla bildirilir:
`python3 araclar/ajan_kapisi.py calistir -- python3 -m pytest -q`. Ayrıntı: `docs/arastirma/ros2-agent-kit-degerlendirme.md`.
