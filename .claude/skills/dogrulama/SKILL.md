---
name: dogrulama
description: >
  drone-v'de test çalıştırma, kanıt defterine kaydetme ve sonucu dürüst bildirme. pytest
  düzeyleri (birim, gazebo, sitl işaretleri), tek test seçme, ruff, SITL kabul kanıtı ve
  hata ayıklamada ilk gerçek hatayı bulma. Test eklerken, düzeltirken, "testler geçti" demeden
  önce, PR açmadan veya birleştirmeden önce kullan.
---

# Doğrulama ve kanıt defteri

Kaynak fikir: ros2-agent-kit `testing`, `lint-and-test`, `build-fix` skill'leri ve "evidence ledger"
(Apache-2.0). drone-v'ye göre yeniden yazıldı; ROS 2 / colcon gerekmez.

## Kural

Yalnız **bu çalışma ağacında çalıştırdığın** sonucu bildir. Kanıt defteri
`.dronev-kanit/kanit.jsonl` (git dışı) komutu, çıkış kodunu, dalı ve çalışma ağacının git
tree özetini tutar. Ağaç özeti commit'ten bağımsızdır: testten sonra commit etmek kanıtı bozmaz,
dosya değiştirmek bozar.

```bash
python3 araclar/ajan_kapisi.py calistir -- python3 -m pytest -q          # tam koşu (PR için gerekli)
python3 araclar/ajan_kapisi.py calistir -- python3 -m pytest -q tests/test_fizik.py   # kısmi
python3 araclar/ajan_kapisi.py calistir -- ruff check dronev araclar tests
python3 araclar/ajan_kapisi.py kanit                                       # bu ağacın kayıtları
```

Kapılar: PR açma ve birleştirme (DV3) bu ağaç için başarılı **tam** pytest kaydı ister; kanıtsız
"testler geçti" iddiası (DV6) oturum sonunda bir kez geri çevrilir.

## Düzeyler

| Düzey | Ne | Nerede | Nasıl |
|---|---|---|---|
| Birim | fizik, şema, katsayı, şablon üretimi | her ortam | `pytest -q` |
| Mesh/CAD | trimesh, cascadio, coacd yolları | `.[mesh,step]` kurulu ortam | eksikse testler `skip` olur, skip sayısını rapora yaz |
| Gazebo | `@pytest.mark.gazebo` | VM | `pytest -m gazebo` |
| SITL | `@pytest.mark.sitl`, GUI açık kabul uçuşu | VM (uav-sim) | `docs/sitl-kabul.md` tablosu; VM'deki komutu da `calistir --` ile kaydet |

- Hata düzeltmede: önce başarısız testi tek başına çalıştır (`pytest tests/x.py::test_y -x`),
  ilk gerçek hatayı oku, en küçük düzeltmeyi yap; sonra yalnız başarısız olanları yeniden koş,
  en sonda bir kez tam koşu.
- Yeni davranışın, değişiklik olmadan başarısız olan bir testi olsun.
- Fizik sabitlerini testte kopyalama; kaynaktaki değeri veya bağımsız el hesabını kullan
  (ör. silindir ataleti formülü), hangisi olduğunu test adında/yorumda belirt.
- `--lf`/tekrar-geçene-kadar koşu PR kanıtı değildir.

## Bildirim

Raporda ayır: **çalıştırılan** (komut + sonuç sayısı + skip), **çalıştırılmayan** (ör. VM'de
SITL yapılmadı) ve **varsayılan**. Ölçülmüş / beyan / hesap / tahmin köken ayrımı (K42) veri
sonuçlarında da korunur.
