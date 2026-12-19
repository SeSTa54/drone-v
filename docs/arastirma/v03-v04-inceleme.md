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
| Fit bölgesi önceden seçilir, R² yetmez, hız dilimi bazında artık | K37: dilim artıkları + `dronev katsayi-denetim` | Tamam (uyarı düzeyinde); hover ω'ya göre dilim seçimi açık |
| RPM mekanik mi elektriksel mi kanıtı | K40: `rpm_dayanagi`, varsayılan bilinmiyor | Tamam (alan); tabloların teyidi açık |
| Hover kapısı %25–70 ve 160 g aviyonik "dayanaksız" | CLAUDE.md kuralı (sercan) | Korunur. Fizik sabiti değil, mühendislik sezgisi olarak etiketli |
| Gazebo itkiyi rotor CoM'una uygular | Rotor linki hardpoint'te, inertial ofset yok | Uyumlu |
| PX4 `esc_rpm` bağımsız değil, değeri rad/s komut | K8 ölçümü Gazebo joint hızından | Uyumlu; log analizinde esc_rpm kullanılmamalı |
| Normalize çıktı → ω doğrusal (SIM_GZ_EC_MIN/MAX), itki ω² | K38: THR_MDL_FAC hesaplanır, `px4_itki_egrisi` ile açılır | Kod tamam; SITL karşılaştırması sercan'ın VM'inde |
| Tek doğruluk kaynağı şema | Pydantic → JSON Schema dışa aktarımı | Uyumlu (tek kaynak Pydantic) |
| Paket bütünlüğü, sha256 manifest, atomik yazım | K39: manifest, atomik yazım, `paket-dogrula`, kur denetimi | Tamam |
| Görsel mesh'ten kütle yalnız kapalı mesh'te, homojen = tahmin | K26: şekil mesh'ten, kütle veriden, tahmini işaretli | Uyumlu |
| Collision: Gazebo convex decomposition, CoACD | Kutu varsayılan, CoACD isteğe bağlı; Gazebo özelliği "test edilemedi" | Açık: VM'de sdformat 14 `convex_decomposition` denemesi |
| Hardpoint aday ↔ teyit ayrımı | `hardpoint_kaynagi` (cad_olcum/cizim/dingilden_turetildi) | Uyumlu |
| Lisans ve yeniden dağıtım | K20, K35 lisans kararları | Uyumlu; Tyto verisi hâlâ yalnız çapraz kontrol |

## Sıradaki adımlar (19.12 sonrası)

1. **SITL (sercan'ın VM'i):** K38 için F450 `px4_itki_egrisi` kapalı/açık karşılaştırması (hover tahmini, 1 m adım aşımı, salınım).
2. **SITL:** Gazebo sdformat 14 `convex_decomposition` ve `auto` atalet yalnız çapraz kontrol olarak denensin.
3. Kayıt alanlarına alan bazlı köken etiketi (`olculmus/beyan/hesap/tahmin`), şema 2.1 olarak. Alıcı (PX4 paketi) etkilenmez.
4. Hover ω'nın itki tablosu dilimlerine göre konumu fizik sonucunda uyarı olarak (ham tablo aralığı itki kaydına taşınmalı: şema değişikliği).
5. Ham tablolarda `rpm_dayanagi` teyidi (üretici test yöntemi sayfaları).
