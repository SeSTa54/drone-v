# Codex v0.3 ve Claude v0.4 incelemelerinin drone-v ile eşlenmesi (2026-12-19)

**Kaynaklar:** proje dosyalarındaki CAD-to-SIM v0.3 paketi (README, FIZIK, GEOMETRI, GAZEBO_PX4, SARTNAME, TESTLER, DENEYLER, ADR)
ve `INCELEME_v0.4.md`. v0.3, drone-v'nin varlığından habersiz "0 satır kod" varsayımıyla yazılmış; ayrı bir veri katmanı ve
SDF üretiminin ekip arkadaşında olduğu varsayımını (A12) içeriyordu. drone-v K25 ile SDF/PX4 paketi üretiyor ve iki araç
PX4 SITL'de uçtu. **Karar:** ikinci bir framework yazılmaz. v0.3'ün bilimsel kuralları drone-v'ye küçük, testli adımlarla taşınır.

## v0.3 ilkeleri → drone-v durumu

| v0.3 ilkesi | drone-v durumu | Sonuç |
|---|---|---|
| Ölçülen/beyan/hesap/tahmin ayrımı | `tahmini`, `tahmini_alanlar`, `kaynak` alanları var; alan bazlı `basis` yok | Kısmen. Sonraki adım: kayıt alanlarına köken etiketi |
| Tam atalet tensörü fiziksel tutarlılık (S_C ⪰ 0) | K36 ile eklendi | Tamam |
| PX4 CA_ROTOR konumları CoG'ye göre | K36 ile düzeltildi | Tamam |
| İtki ve tork ayrı, oran ortak satırlardan | K36 ile eklendi | Tamam |
| Fit bölgesi önceden seçilir, R² yetmez, hız dilimi bazında artık | Yalnız R² ≥ 0.98 ve kapsam ≥1.4× | **Açık (öncelik 1)**: hover ω çevresinde dilim artıkları raporu |
| RPM mekanik mi elektriksel mi kanıtı | Üretici tablolarında varsayılıyor | Açık: ham kayda `rpm_basis` alanı |
| Hover kapısı %25–70 ve 160 g aviyonik "dayanaksız" | CLAUDE.md kuralı (sercan) | Korunur. Fizik sabiti değil, mühendislik sezgisi olarak etiketli |
| Gazebo itkiyi rotor CoM'una uygular | Rotor linki hardpoint'te, inertial ofset yok | Uyumlu |
| PX4 `esc_rpm` bağımsız değil, değeri rad/s komut | K8 ölçümü Gazebo joint hızından | Uyumlu; log analizinde esc_rpm kullanılmamalı |
| Normalize çıktı → ω doğrusal (SIM_GZ_EC_MIN/MAX), itki ω² | MPC_THR_HOVER ω-doğrusal hesaplanıyor; THR_MDL_FAC yazılmıyor | **Açık (öncelik 2)**: THR_MDL_FAC uydurması + SITL ile hover/adım karşılaştırması |
| Tek doğruluk kaynağı şema | Pydantic → JSON Schema dışa aktarımı | Uyumlu (tek kaynak Pydantic) |
| Paket bütünlüğü, sha256 manifest, atomik yazım | Paket yazıcı doğrudan yazar | Açık (öncelik 3): manifest + geçici dizin + rename |
| Görsel mesh'ten kütle yalnız kapalı mesh'te, homojen = tahmin | K26: şekil mesh'ten, kütle veriden, tahmini işaretli | Uyumlu |
| Collision: Gazebo convex decomposition, CoACD | Kutu varsayılan, CoACD isteğe bağlı; Gazebo özelliği "test edilemedi" | Açık: VM'de sdformat 14 `convex_decomposition` denemesi |
| Hardpoint aday ↔ teyit ayrımı | `hardpoint_kaynagi` (cad_olcum/cizim/dingilden_turetildi) | Uyumlu |
| Lisans ve yeniden dağıtım | K20, K35 lisans kararları | Uyumlu; Tyto verisi hâlâ yalnız çapraz kontrol |

## Sıradaki adımlar (önerilen sıra)

1. `dronev katsayi` raporuna hız dilimi bazında artık, işaretli yanlılık ve hover ω çevresi hata; kabul R²'ye ek olarak buna bağlanır.
2. THR_MDL_FAC: ω = ω_min + u(ω_max−ω_min) ve T ∝ ω² için PX4 itki eğrisine en küçük kareler uydurması; VM'de F450/X500 ile karşılaştırma.
3. Paket manifesti (sha256, araç sürümü, girdi kayıt özetleri) ve atomik yazım.
4. Ham itki kaydına `rpm_basis` ve alan bazlı köken etiketi.
5. VM'de Gazebo convex decomposition ve auto-inertia çapraz kontrolü (yalnız doğrulama amaçlı).
