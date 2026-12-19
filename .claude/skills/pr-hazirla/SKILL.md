---
name: pr-hazirla
description: >
  drone-v'de bir işi dal, commit ve PR'a hazırla: dal adı, BENI_OKU "Yapılanlar" ve kararlar
  K kaydı, gizlilik taraması, tam test kanıtı, PR gövdesindeki olgular (çalıştırılan komutlar,
  SITL sonucu, açık işler) ve birleştirme sonrası varsayılan dal eşitlemesi. "Commit et",
  "PR aç", "birleştir" isteklerinde kullan.
---

# PR hazırlama (drone-v)

Kaynak fikir: ros2-agent-kit `commit`, `pr-prepare`, `create-pr` (Apache-2.0). DCO/OSRF kuralları
drone-v için geçerli değildir ve alınmadı.

1. **Dal**: iş `main`'den açılan bir dalda yapılır (CLAUDE.md). `main` ve `ajan-tasarimi`'ne
   zorla push yapılmaz (DV2 engeller).
2. **Belgeler**:
   - `BENI_OKU.md` → "Yapılanlar (günlük)" sonuna yeni madde; eski maddeler silinmez.
   - Mimari/fizik kararı varsa `docs/kararlar.md`'ye sıradaki K numarası. Başka dal aynı anda K
     eklediyse birleştirmede numarayı kaydır, iki kaydı da koru.
3. **Gizlilik**: DV1 commit'te kişisel yol / özel IP / anahtar arar ve engeller. Genel yol kullan
   (`~/src/PX4-Autopilot`). `--no-verify` kullanılmaz.
4. **Kanıt**: `python3 araclar/ajan_kapisi.py calistir -- python3 -m pytest -q` (tam). DV3 PR
   açmayı ve birleştirmeyi bu kayıt olmadan engeller. Model/şablon değiştiyse VM'de SITL kabulü
   ve `docs/sitl-kabul.md` satırı.
5. **PR gövdesi** olguları içerir, iddia değil:
   - Ne değişti, neden (K numarası).
   - Çalıştırılan komutlar ve sonuçları (`ajan_kapisi.py kanit` çıktısından: geçen/skip sayısı).
   - Çalıştırılmayanlar (ör. SITL yapılmadı) ve açık sorunlar.
   - Ölçülmüş / beyan / hesap / tahmin veri ayrımı.
6. **Birleştirme sonrası**: `git push origin origin/main:refs/heads/ajan-tasarimi` ile varsayılan
   dalı eşitle (zorlamasız; DV2 izin verir). Sonra `dal-temizlik`.
