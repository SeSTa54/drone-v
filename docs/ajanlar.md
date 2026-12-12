# Ajanlar – Genel Bakış

Kaynak: "İnsansız Hava Araçları için Otomatik Gazebo Model Üretim Sistemi (CAD-to-Sim)" mimari dokümanı v1.0.
Kurallar: `CLAUDE.md`. Tanımlar: `.claude/agents/*.md` (Claude Code alt ajan biçimi).

## Ajanlar ve sorumluluk
| Ajan | Doküman aşaması | Ana çıktı | Faz |
|---|---|---|---|
| mimar | Tümü | Faz planları, arayüz sözleşmeleri, kararlar | Her faz |
| sema | 1, 2A–2C | Pydantic modelleri, JSON şemaları, örnek veri, uyum filtresi | 1 |
| fizik | 3 | Kütle, CoG, atalet, hover kapısı, güvenlik kontrolleri | 1 |
| sdf-uretici | 4–5 | Jinja2 şablonları, model.sdf paketi, ArduPilot köprüsü | 1 |
| test-ucus | Doğrulama | Statik testler + Gazebo/SITL kalkış-hover testi | 1 |
| katsayi | 1B, Problem 3 | kf, km, ω_max eğri uydurma | 2 |
| mesh | 1A, Problem 2 | trimesh boru hattı, .dae ve çarpışma geometrisi | 3 |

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

## Açık teknik soru (Faz 1'in ilk işi)
Doküman motorlar için `MulticopterMotorModel` (kf/km) öneriyor. ArduPilot'un resmi Gazebo örneği
(`ardupilot_gazebo/models/iris_with_ardupilot`) ise pervane başına LiftDrag + `ArduPilotPlugin` VELOCITY
kontrolü kullanıyor. `ArduPilotPlugin` COMMAND tipiyle konu (topic) üzerinden komut da gönderebiliyor.
`sdf-uretici` iki yolu F450 ile SITL'de deneyip seçecek, karar `docs/kararlar.md`'ye yazılacak.

## Bir ajanı kullanmak
Claude Code bu depoda açıldığında ajanları otomatik tanır. Örnek: "sema ajanını kullanarak F450 kaydını oluştur".
