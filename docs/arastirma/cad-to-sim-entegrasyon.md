# CAD-to-SIM v0.3 ile drone-v: tamamlayıcı mimari (2026-12-19, K68)

**Kaynaklar:** proje dosyalarındaki CAD-to-SIM v0.3 paketi (TASARIM, SARTNAME FR-01..07, FIZIK, GEOMETRI, TESTLER,
MASTER_IMPLEMENTATION_PROMPT, `manifest/profil/rapor.schema.json`, sentetik `girdi.csv`/`profil.json`/`beklenen.json`)
ve drone-v `main` 942ed4c (K1–K66, 367 test). Önceki eşleme `v03-v04-inceleme.md` (K36–K41 dönemi) korunur; bu belge
K42–K66 sonrası durumu ve dört başlığı (veri dönüşümü, fizik, mesh, JSON sözleşmeleri) ele alır.

## Durum özeti

- CAD-to-SIM v0.3 bir **şartname**: kodu yok (M0/M1 iş emri hiç başlatılmadı). Varsayım A12'ye göre kullanıcı veri
  dönüşümünü, ekip arkadaşı araç (SDF/PX4) üretimini üstlenir; sınır "ekip arkadaşının gerçek örneği gelince" netleşecekti.
- drone-v çalışan bir **uçtan uca** sistem: kaynak tablo/CAD → kayıt → fizik → SDF/airframe → kur → PX4 SITL.
  19.12'den beri bu oturumdaki bütün geliştirme (K36–K66) drone-v içinde yapıldı; ayrı bir CAD-to-SIM kodu yok.
- Sonuç: iki ayrı framework yok. CAD-to-SIM'in sağladığı değer, drone-v'nin **veri dönüşüm katmanına** şartname ve
  kabul ölçütü olarak girer; drone-v'nin araç üretim katmanı A12'deki "araç üreticisi"nin kendisidir.

## 1. Veri dönüşümü (itki tablosu → katsayı)

| CAD-to-SIM (FR-02/03, FIZIK) | drone-v karşılığı | Durum |
|---|---|---|
| Tek CSV lehçesi + `profil.json` (scope, flow, rpm_basis, torque_basis, direction, license_status) | `veri/ham/<id>.json`: meta + satırlar; `rpm_dayanagi` (K40), `kaynak`, ham metin `veri/ham/kaynak/` | Kısmen: `scope`, `flow`, `torque_basis`, `direction`, `license_status` alanı yok (kaynak metninde örtük) |
| Ω = π·rpm/30, sıfır kesişimli OLS (`origin-ols-v1`) | `_orijinden_uydur` aynı yöntem | Aynı |
| Tam F, tam Q, **ortak satırdan** oran (`paired`) | K36: km = kf·km_ortak/kf_ortak | Aynı |
| Artık, MAE/RMSE/max, en kötü satır | K37 dilim artıkları + `dronev katsayi-denetim` | Aynı amaç, farklı rapor biçimi |
| Satır kimliği (`row_id`), soy zinciri `input_sha256 + line` | Satırlar sıralı, kimliksiz; ham dosya özeti kayıtta yok | **Eksik** |
| Kullanım başına durum (FR-04: inspect/thrust_fit/torque_fit/paired_fit/gazebo_mapping → ready/review/incomplete/rejected + bulgu kodları) | Alan bazlı köken (K42: olculmus/beyan/hesap/tahmin), seçim cezası (K44), R²/kapsam uyarıları | **Eksik**: kullanım-durum matrisi ve makinece okunur bulgu kodları yok |
| Sentetik altın kayıt (300/600/900 rpm, kf = 1/(10π)²) | Testler gerçek tablolar ve kendi örnekleriyle | Eksik: CAD-to-SIM altın kaydı drone-v testine girmedi |

## 2. Fizik hesapları

| CAD-to-SIM | drone-v | Durum |
|---|---|---|
| Parça m, c, I ve paralel eksen; S_C ⪰ 0 | `dronev/fizik/kutle.py`, `atalet.py`; K36 fiziksel tutarlılık | Aynı |
| Aynı gram iki kez sayılmasın (dönen kütle, stator) | Kütle bütçesi bileşen bazlı; pervane ayrı rotor link'inde | Uyumlu |
| Görsel mesh'ten kütle yalnız kapalı gövdede, homojen = tahmin | K53 hacim ataleti kapısı (kapalı ≥ %90, oran 0.75–1.33), K60 STEP parça malzemesi, K63 boru | Uyumlu, drone-v daha ileride |
| Hover %25–70 ve 160 g aviyonik "dayanaksız" | CLAUDE.md kuralı (K28) korunur, mühendislik sezgisi etiketli | Bilinçli fark (değişmez) |
| PX4 CA_ROTOR CoG'ye göre, THR_MDL_FAC | K36, K38 (SITL ile seçildi) | Aynı |
| Kabul: E03/E08 deneyleri, onay kaydı | SITL kabulü (`docs/sitl-kabul.md`), PX4 autotune ile atalet ayrımı (K59) | Sanal doğrulama var; fiziksel deney yok (düzenek yok) |

## 3. Mesh işleme

| CAD-to-SIM (GEOMETRI, M3/M4) | drone-v | Durum |
|---|---|---|
| STEP: OCCT/XDE + BRepGProp (analitik yüzeyden kesin hacim) | cascadio (OCCT tabanlı) → üçgenlenmiş sahne; hacim/atalet üçgen ağdan | Fark: drone-v üçgenleme hatası taşır. X500'de kütle beyanla %1.4 içinde; BRepGProp çapraz kontrolü açık iş |
| Hardpoint adayı ↔ teyit | K61 motor tespiti, K64 `cad-taslak` (motor parçası + geometrik çapraz kontrol), `hardpoint_kaynagi` | drone-v ileride |
| Collision: CoACD, Gazebo convex decomposition | K62 CoACD + K66 zemin dilimi; VM'de 6 gövde kabul | drone-v ileride |
| Sadeleştirme yalnız aday, sapma raporu | K48/K51 (max 250k üçgen), mesh raporu sapmaları | Uyumlu |
| trimesh `process` dikkat (köşe değişimi) | `merge_vertices` bilinçli; kaynak sha256 ve önbellek | Uyumlu |

## 4. JSON veri sözleşmeleri

| Konu | CAD-to-SIM | drone-v | Karar |
|---|---|---|---|
| Doğruluk kaynağı | Elle yazılmış Draft 2020-12 şemaları; "ikinci Pydantic ağacı ertelendi" | Pydantic modelleri → `sema/*.schema.json` dışa aktarım (test senkron) | **Pydantic tek kaynak kalır.** CAD-to-SIM şemaları dış (alıcı) sözleşme olarak bir dışa aktarıcıyla üretilir; iki ağaç elle tutulmaz |
| Paket manifesti | `manifest.schema.json`: package_id, revision, policy_revision, tool_versions, publication_status, files | K39 `dronev_manifest.json`: dosya sha256, girdi kayıt özetleri, atomik yazım, `paket-dogrula` | Benzer. Eksik: revision, policy_revision, publication_status |
| Fit raporu | `rapor.schema.json` (status_by_use, issues, uncertainty, paired, used/residuals) | İtki kaydı yalnız sonuç + köken; denetim `docs/itki-fit-denetimi.md` | Eksik: makinece okunur rapor |
| Adlandırma | İngilizce alanlar | Türkçe alanlar (mevcut kayıtlar, testler) | Kayıt dili değişmez; dış sözleşme İngilizce, eşleme dışa aktarıcıda |

## Görev çakışmaları

1. **SDF/araç üretimi (A12):** CAD-to-SIM bunu ekip arkadaşına bırakıyordu; drone-v zaten yapıyor ve SITL'de 20+ gövdeyle
   kabul edildi. Çakışma yok sayılır: araç üretimi drone-v'de kalır, CAD-to-SIM M5 (salt okunur fark raporu) gereksiz.
2. **Şema yaklaşımı:** yukarıdaki karar (Pydantic tek kaynak).
3. **Fit yöntemi:** aynı matematik iki yerde yazılmamalı; drone-v `katsayi.py` tek uygulama, CAD-to-SIM testleri ona bağlanır.

## Yeniden kullanılacak bileşenler

- drone-v'den (olduğu gibi): fit (`katsayi.py`), kütle/atalet (`fizik/`), mesh hattı (`mesh/hat.py`, `motor_tespit.py`,
  `cad_taslak.py`), manifest/atomik yazım (`sdf/paket.py`), köken sistemi (`sema/ortak.py`), SITL kabul akışı.
- CAD-to-SIM'den (şartname ve test olarak): FR-02 profil alanları, FR-03 satır soy zinciri, FR-04 kullanım-durum ve
  bulgu kodları, FR-05 sentetik altın kayıt (T03/T16/T17), `rapor.schema.json` biçimi, BRepGProp kesin hacim kontrolü.

## Güncel mimari (öneri)

```
kaynak (PDF tablo, CSV, STEP)
  └─ veri dönüşüm katmanı  [CAD-to-SIM şartnamesi burada geçerli]
       itki: ham + profil → fit + rapor (status_by_use, issues)   ← dronev katsayi (+ eksikler)
       CAD:  montaj → kütle özellikleri, hardpoint, collision     ← dronev kutle-ozellikleri, cad-taslak, mesh
       çıktı: veri/ kayıtları (Pydantic, köken) + rapor JSON
  └─ araç üretim katmanı  [drone-v]
       katalog → seçim → fizik birleştirme → SDF/airframe → kur → SITL kabul
```

Sınır sözleşmesi: `veri/` kayıtları (şema 1.1, alan kökenli) + itki raporu. Araç katmanı yalnız `gazebo_mapping`
kullanımı ready/review olan itki kaydını tüketir (bugün tüm kayıtlar fiilen review: fiziksel deney yok).

## Sonraki adımlar (kodlama kullanıcı onayıyla)

1. İtki raporu: `dronev katsayi` her ham tablo için `rapor.schema.json` uyumlu rapor (row_id, input_sha256, used,
   residuals, status_by_use, issues) üretsin; CAD-to-SIM sentetik altın kaydı drone-v testine girsin.
   **Yapıldı (K69):** `dronev itki-rapor`; altın kayıt testte; 60/60 ham tablo SPEED_UNKNOWN → incomplete.
2. Ham meta'ya profil alanları: `scope`, `flow`, `torque_basis`, `direction`, `license_status` (eksikse incomplete).
3. Manifest'e `revision`, `policy_revision`, `publication_status`. **Yapıldı (K70)**, ek olarak itki raporu özeti.
4. STEP kütle özelliklerinde OCP BRepGProp çapraz kontrolü (üçgenleme hatası ölçümü). **Yapıldı (K71)**: `kutle-ozellikleri --brep`.
</content>
</invoke>
