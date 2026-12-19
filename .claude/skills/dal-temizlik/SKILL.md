---
name: dal-temizlik
description: >
  Birleşmiş PR'lardan kalan yerel dalları, uzak takip dallarını ve ciktilar/ altındaki üretim
  artıklarını bul, silme planını göster, onaydan sonra sil. "PR birleşti, temizle", "eski
  dalları sil" isteklerinde veya oturum başı birleşmiş dal uyarısında kullan.
---

# Dal temizliği

Kaynak fikir: ros2-agent-kit `pr-cleanup` (Apache-2.0): önce plan, sonra onaylı silme.

```bash
git fetch --prune origin
git branch --merged origin/main --format='%(refname:short)' | grep -vE '^(main|ajan-tasarimi)$'
git for-each-ref --format='%(refname:short) %(upstream:track)' refs/heads | grep '\[gone\]'
du -sh ciktilar/* 2>/dev/null | sort -h | tail
```

- Listeyi göster; geçerli dalı, `main`'i, `ajan-tasarimi`'ni ve birleşmemiş dalları **silme**.
- `[gone]` olup `--merged` listesinde olmayan dal squash-merge olmuş olabilir: PR durumunu
  `gh api repos/SeSTa54/drone-v/pulls?state=closed&head=SeSTa54:<dal>` ile doğrula; emin değilsen sorma listesine koy.
- Silme: `git branch -d <dal>` (`-D` yalnız PR'ın birleştiği doğrulandıysa).
- Uzak dal silme ve VM'deki (`~/dronev_run`, kurulu modeller) temizlik ayrı onay ister; kurulu
  modeller için `dronev kur` kuralları geçerlidir (dronev'in kurmadığı model silinmez).
