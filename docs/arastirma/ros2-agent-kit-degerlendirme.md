# ros2-agent-kit değerlendirmesi ve drone-v'ye uyarlama (K71)

İncelenen: https://github.com/fujitatomoya/ros2-agent-kit (sürüm 0.4.1, Apache-2.0, 2026-12-19'da
`main` sığ klonu). Bir ROS 2 bakımcısının kişisel projesi; resmi ROS projesi değil.

## Depoda ne var

| Parça | İçerik |
|---|---|
| Politika | `policy/profiles/*.json`: `osra-ros2` (ros2/* için DCO, AI beyanı, insan onaylı PR), `generic-dco`, `app` |
| Kapı motoru | `gate/ros2_gate` (~4 000 satır Python): G1–G8 kapıları, kanıt defteri, `verify-plan` |
| Kancalar | `hooks/hooks.json` → `adapters/claude_codex_hook.py`: SessionStart, PreToolUse(Bash), PostToolUse(Write/Edit), Stop |
| Skill'ler | 31 adet: katkı (DCO, backport, ABI), C++/Python/CMake/doküman stili, ROS uygulama (düğüm, QoS, launch), iş akışı (code-review, create-pr, pr-cleanup, build-fix), bakımcı (ci.ros2.org, buildfarm, rosdistro) |
| Alt ajanlar | `contribution-auditor`, `style-reviewer` (salt okunur) |
| CI/pre-commit | `ci/action.yml`, `.pre-commit-hooks.yaml` (ros2-gate) |
| Değerlendirme | `evals/`: skill tetiklenme senaryoları |

## Karar tablosu

| Özellik | Karar | Gerekçe |
|---|---|---|
| Kanıt defteri (evidence ledger) | **Uyarlandı** → `araclar/ajan_kapisi.py calistir/kanit` | "Ölçülen/hesaplanan/varsayılan ayrımı" ilkesinin test sonuçlarına uygulanması. İyileştirme: özet git tree nesnesi (commit'ten bağımsız); orijinalde HEAD dahil olduğu için testten sonra commit kanıtı düşürüyor |
| G7 kanıtsız iddia (Stop) | **Uyarlandı** → DV6 | Türkçe ifadeler eklendi; uyarı yerine bir kez geri çevirme (`stop_hook_active` ile döngüsüz) |
| G1 commit kapısı | **Kısmen** → DV1 | DCO/ajan kimliği drone-v için geçersiz; yerine CLAUDE.md "Gizlilik" kuralı: kişisel yol, özel IP, anahtar taraması. `--no-verify` yasağı korundu |
| G2 push kapısı | **Kısmen** → DV2 | Korunan dallara zorla push engellenir. Kanıt yalnız **uyarı**: bulut oturumları geçici, ara kayıt push'u engellenmemeli |
| G3 insan onaylı PR | **Alınmadı**; yerine DV3 | sercan PR açma/birleştirme yetkisini verdi (19.12). Kapı onay değil, tam pytest kanıtı ister |
| G4 PR/issue şablonu | Alınmadı | drone-v'de PR şablonu yok; olgular `pr-hazirla` skill'inde |
| G5 oturum başı | **Uyarlandı** → DV0 | Profil/ROS_DISTRO yerine: dal, main farkı, birleşmiş yerel dallar, kanıt durumu |
| G6 düzenleme sonrası lint | **Uyarlandı** → DV5 | ament linter yerine ruff; `veri/` JSON'unda ayrıştırma + `kaynak` alanı |
| G8 EOL dağıtım | Alınmadı | ROS dağıtım dalı yok |
| Yeni: DV4 SDF kapısı | drone-v'ye özgü | "Üretilen SDF elle düzenlenmez" kuralının uygulanması |
| `code-review` | **Uyarlandı** → `kod-inceleme` | Yöntem (salt okunur, konum+senaryo, doğrulanamayan = soru) alındı; liste drone-v fizik/veri kurallarıyla yeniden yazıldı |
| `testing`, `lint-and-test`, `build-fix` | **Uyarlandı** → `dogrulama` | pytest düzeyleri, gazebo/sitl işaretleri, ilk gerçek hata, kanıtla bildirim |
| `commit`, `pr-prepare`, `create-pr` | **Uyarlandı** → `pr-hazirla` | DCO/Assisted-by/OSRF beyanı çıkarıldı; BENI_OKU, K kaydı, SITL kabul, varsayılan dal eşitleme eklendi |
| `pr-cleanup` | **Uyarlandı** → `dal-temizlik` | Plan-sonra-onaylı-silme düzeni |
| `contribution-auditor` + `style-reviewer` | **Uyarlandı** → `denetci` alt ajanı | Salt okunur PR öncesi denetim |
| `python-style` | Alınmadı | ROS ament_flake8 kuralları (99 sütun, tek tırnak) drone-v'nin ruff 120 sütun düzeniyle çelişir |
| C++/CMake/docs stili, düğüm/QoS/launch/introspection, workspace | Alınmadı | ROS 2 uygulama kodu drone-v kapsamında değil (ROS köprüsü uav-sim'de) |
| backport, api-abi, ci-trigger/status, buildfarm, rosdistro, maintainer-triage, issue-*, contribution-report, code-tour, review-respond | Alınmadı | ROS 2 ana depo katkısı/bakımcılığına özgü |
| Eklentinin kendisi (`/plugin install ros2@...`) | **Kurulmadı** | Kullanıcı düzeyi (global) ayar; ROS'a özgü 31 skill her oturuma yüklenir. Onay olmadan global ayar değiştirilmez |
| `ci/action.yml`, pre-commit | Ertelendi | drone-v'de CI yok (F2-01). Önerilen sonraki adım: pytest + ruff GitHub Actions iş akışı |
| `evals/` tetiklenme testleri | Ertelendi | Skill sayısı az; tetiklenme elle gözlenecek |

## Etkin olanlar (proje düzeyi, `.claude/` ve `araclar/`)

- `.claude/settings.json` kancaları: SessionStart (DV0), PreToolUse Bash (DV1, DV2, DV3), PreToolUse Write/Edit (DV4),
  PostToolUse Write/Edit (DV5), Stop (DV6). Hepsi `python3 araclar/ajan_kapisi.py kanca`, yalnız standart kütüphane.
  Kapının kendi hatası oturumu bozmaz (izin verir).
- Skill'ler: `.claude/skills/{dogrulama,kod-inceleme,pr-hazirla,dal-temizlik}`.
- Alt ajan: `.claude/agents/denetci.md`.
- Kanıt defteri: `.dronev-kanit/kanit.jsonl` (git dışı).

Kancalar Claude Code bu depoda açıldığında yüklenir; çalışan bir oturum yeniden başlatılmadan almaz.
Global (`~/.claude`) ayar değiştirilmedi; ROS 2 bağımlılığı eklenmedi.

## Bilinen sınırlar

- Kabuk ayrıştırma basittir (`&&`, `||`, `;`, `|` ile bölme). `bash -c "..."` veya betik içinden yapılan commit/push görülmez.
- DV3 birleştirmede PR başının ağacını yerelde arar; `git fetch origin pull/<n>/head` gerekebilir. `gh` yoksa engellemez.
- DV6 yalnız test iddiasına bakar; "SITL geçti" iddiası VM'de koşulduğu için kanıt defterine ancak
  `calistir -- ssh ...` ile girer, kapı bunu zorlamaz.
- Gizlilik deseni yalnız `/Users/<ad>/`, `/home/<ad>/` (user/ubuntu/runner hariç), özel IP aralıkları ve bilinen anahtar biçimlerini yakalar.
