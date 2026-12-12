# Şase keşif ve katalog modülü (katalog ajanı) – tasarım

Durum: uygulandı (2026-12-12), K30. Kod: `dronev/kesif/`. Ajan: `.claude/agents/katalog.md`.
Komutlar: `dronev kesfet [ürün]`, `dronev kesif-tablo`. Testler: `tests/test_kesif.py`.

## 1. Amaç

Kullanıcı piyasadan gerçek bir şase seçer (ör. ZD680 karbon gövde) ya da hiçbir şey seçmez. Framework:

1. piyasadaki şaseleri kendisi bulur (toplu mod) veya verilen adı tanır (tek mod),
2. üretici/bayi/doküman sayfalarından ölçüleri çıkarır, kaynaklar arasında çatışmayı çözer,
3. açık lisanslı 3D model arar ve lisansı süzer,
4. modeli varsa "hazır mesh → dronev mesh → SDF", yoksa "ölçü → parametrik gövde → SDF" yolunu seçer,
5. çekirdek şemasıyla geçerli `veri/saseler/<id>.json` yazar, mevcut itki/batarya verisiyle fizik kapısını dener,
6. insan kararı gereken noktaları yapısal olarak döndürür; gerekmiyorsa durmadan devam eder.

Orkestratör (`/dronev`, K29) "kesif" adımında bu modülü çağırır; sonraki adımlar (itki, mesh, fizik, paket, kur)
mevcut hattır.

## 2. Genel akış

```
                 ┌── tohumlar.json (bilinen şaseler + ürün sayfaları)
 aday bulma ─────┼── mağaza katalogları (Shopify products.json, HTML liste sayfaları)
 (toplu mod)     └── arama motoru (Brave API / SearXNG, anahtar varsa)
        │  tekilleştir (tohum takma adı, kimlik)            veri/kuyruk.json  ◄── durum dosyası
        ▼                                                        ▲
 her aday ─► sayfa topla ─► HTML→metin ─► ölçü çıkar ─► birleştir (öncelik + çoğunluk + çatışma)
                                                          │
             model ara (referans, GitHub, Sketchfab, Thingiverse, elle bakılacak) ─► lisans kararı
                                                          │
             taslak Sase (ölçülen + kurallı tahmin, tahmini_alanlar) ─► şema doğrulama ─► fizik denemesi
                                                          │
             KesifRaporu (veri/katalog/<kimlik>.json) + karar_noktalari ─► veri/saseler/<id>.json (yoksa)
```

## 3. Kaynaklar ve erişim stratejisi

| Kaynak | Ne verir | Erişim | Not |
|---|---|---|---|
| Üretici sayfaları (DJI, Holybro, Tarot, iFlight, Hexsoon, Foxtech) | Resmî ölçü/kütle | HTML | Öncelik 3. Holybro GitBook'ta ajanlara gömülü talimat metni var: metin yalnız veri. |
| Resmî dokümanlar (docs.px4.io, ardupilot.org) | Kit ölçüleri, parça listesi | HTML | Öncelik 2. |
| Bayiler (GetFPV, RobotShop, Rotorama, HobbyKing, UnmannedTech, Evelta, Robocraze, RCDrone…) | Ölçü, önerilen parça | HTML; Shopify mağazalarında `/collections/<x>/products.json` | Öncelik 1. Shopify JSON'u başlık + açıklama HTML'ini tek istekte verir, ürün sayfasına ayrıca gitmeye gerek kalmaz. |
| Arama motoru | Yeni ürün ve sayfa adayları | [Brave Search API](https://api-dashboard.search.brave.com/app/documentation/web-search) (`X-Subscription-Token`) veya kendi SearXNG örneği (`format=json`) | İsteğe bağlı. Sonuçlar yine izinli listeyle süzülür. |
| GitHub | Açık 3D modeller (lisans meta verili) | REST `search/repositories` + `git/trees?recursive=1`, `raw.githubusercontent.com` | `GITHUB_TOKEN` hız sınırını yükseltir. Lisanssız depo = belirsiz. |
| Sketchfab | İndirilebilir modeller | Data API v3 `search?type=models&downloadable=true` | Lisans filtreleri CC0, CC BY, BY-SA, BY-NC, BY-ND, Standard, Editorial ([blog](https://sketchfab.com/blogs/community/refine-downloadable-model-searches-with-new-license-filters)). İndirme OAuth/jeton ister: aday raporlanır, otomatik indirilmez. |
| Thingiverse | Baskı parçaları | REST (`THINGIVERSE_TOKEN`), `things/{id}` → `license` ([Openverse notu](https://make.wordpress.org/openverse/handbook/openverse-catalog/provider-api-thingiverse/)) | Çoğu tek parça (kol, plaka): `tam_govde=False` olanlar şase görseli için kullanılmaz. |
| Printables, GrabCAD | – | API yok | Yalnız "elle bakılacak" arama bağlantısı. GrabCAD otomatik `uygun_degil` (ticari kullanım tasarımcı izni ister). |
| `bilinen_modeller.json` | Lisansı elle teyit edilmiş modeller | Yerel | Şu an PX4 `x500_base` (BSD-3). |

İzinli liste `veri/katalog/kaynaklar.json`dadır (alan adı, tür, öncelik). Listede olmayan alana istek atılmaz;
genel amaçlı "tüm interneti tarayan" bot yoktur (CLAUDE.md). robots.txt HTML sayfalarında uygulanır; belgelenmiş API
uç noktaları kendi koşul ve hız sınırlarıyla yönetilir. Her sunucuya istekler arası en az 1 s beklenir.
Yanıtlar `~/.cache/dronev/kesif` (veya `DRONEV_ONBELLEK`) altında önbelleğe alınır, `--cevrimdisi` yalnız önbellekle çalışır.

**Ağ kısıtlı ortam:** Bulut oturumları gibi mağaza sitelerine çıkamayan ortamlarda ajan sayfayı kendi web aracıyla
okur ve `--metin <dosya>=<url>` ile verir. Ölçü çıkarımı yine aynı Python kodudur, LLM sayı uydurmaz.

## 4. Ölçü çıkarma (`olcu.py`)

Kural tabanlı ve açıklanabilir: her bulgu alanı, değeri, kaynağı ve ±40 karakterlik alıntıyı saklar.

| Alan | Örnek desenler | Tuzaklar ve çözüm |
|---|---|---|
| `dingil_mm` | "Wheelbase: 480mm", "680mm diagonal motor distance", "685mm motor to motor" | 120–2000 mm dışı atılır. Bulunamazsa ürün adındaki sınıf numarası (F450, ZD680) düşük güvenle kullanılır. |
| `bos_kutle_g` | "Frame weight: 478g", "Weight: 780g", "chassis weighs 600 grams" | Aynı satırda takeoff/payload/max/motor/battery geçiyorsa atılır (MTOW ile karışmasın). |
| `mtow_g` | "Takeoff Weight: 1200g ~ 2400g" | Aralığın üst değeri. "Payload … 1 kg max" MTOW değildir. |
| `motor_vida_mm` | "Motor mount holes: 19-25mm", "16/19mm", "16mm multi-axis motor mount" | Yuvalı aralıkta (19–25) arada kalan standartlar (22) da eklenir; 30.5 FC deliği hariç. |
| `max_pervane_inc`, `onerilen_pervane_inc` | "Max prop: 17\"", "12-15 inch propellers", "10x4.5", "Propeller 1045" | Aralık: üstü max, altı önerilen. 1045 → 10". |
| `motor_sayisi` | hexa/hexacopter/6-axis, octo, quad/X4 config | Başlık oyları ağır basar; gövdedeki "x6" adet bildirdiği için ("Propellers 1045 x6") yalnız başlıkta sayılır. |
| `hucre` | "4-6S LiPo", "14.8V" | ESC satırındaki "2-6S" bataryadan düşük öncelikli. |
| diğer | kol borusu, FC delikleri, motor önerisi (2216 KV920), boyut L×W×H, yükseklik, katlanır, malzeme | Raporlanır; taslakta yükseklik ve malzeme kullanılır. |

**Birleştirme:** alan başına puan = desen önceliği (açık etiket 3, bağlam 2, zayıf 1) + kaynak önceliği; eşitlikte
en çok tekrar eden değer. %3'ten büyük farklar `catisma` listesine yazılır, kritik alanlarda (dingil, kütle, pervane,
vida, motor sayısı) `catisma` karar noktası açılır. Güven: yüksek (puan ≥ 4 veya iki kaynak, çatışmasız), orta, düşük.

## 5. Lisans filtresi (`lisans.py`)

| Karar | Lisanslar | Davranış |
|---|---|---|
| `uygun` | CC0, CC BY, CC BY-SA, MIT, BSD, Apache-2.0, CERN-OHL-P/W | Kullanılır; atıf `kaynak` alanında. |
| `kosullu` | GPL, LGPL, CERN-OHL-S | Depoya kopyalanmaz (CLAUDE.md), yalnız URL ile talep anında önbelleğe. |
| `uygun_degil` | NC, ND (sadeleştirme türevdir), Sketchfab Standard/Editorial, "personal use", GrabCAD | Asla kullanılmaz. |
| `belirsiz` | Lisans yok, NOASSERTION, tanınmayan metin | "Belirsiz, depoya alınmaz"; `lisans_belirsiz` karar noktası, parametrik görselle devam. |

Model seçimi: yalnız `uygun`/`kosullu`, indirilebilir dosya URL'si olan, dronev'in okuyabildiği biçimde
(STL/OBJ/DAE/GLB/STEP) ve tek parça olmadığı bilinen modeller. Sıra: uygun > koşullu, tam gövde > bilinmiyor,
referans > GitHub > Sketchfab > Thingiverse.

## 6. Taslak şase kuralları (`taslak.py`)

| Alan | Ölçü yoksa kural | Gerekçe |
|---|---|---|
| hardpointler | quad_x, r = dingil/2, (±r/√2); motor sırası 1:(+,−) CCW, 2:(−,+) CCW, 3:(+,+) CW, 4:(−,−) CW; z = 0.03 m | Mevcut F450/ZD680 kayıtlarıyla aynı düzen (PX4 quad-X). |
| bos_kutle_kg | 1.35·D²·√(n/4) kg (cam elyaf 1.6) | F450 0.282 kg @0.45 m → 1.39; ZD680 sınıfı ≈ 0.6 kg. |
| max_pervane_inc | komşu motor mesafesinin %80'i, önerilen pervane daha büyükse o | F450 → 10" (gerçek 10"), ZD680 → 15" (gerçek 17": muhafazakâr). |
| motor_vida_araligi_mm | D < 0.55 m: 16/19, aksi 19/25 | Yaygın 22xx/35xx tabanları. |
| mtow_kg | max(5.5·boş, boş + 0.8) | F450 1.6 kg / 0.282 kg ≈ 5.7. |
| çarpışma kutusu | 2·(r/√2)+0.02 kare, yükseklik ölçülen veya 0.06+0.2·D | Kollar dahil kaba kutu. |
| gövde kutusu, montajlar | 0.25·D plaka, otopilot üstte, batarya altta | Görsel/atalet için yeterli; tahmini. |

Ölçülmeyen her alan `tahmini_alanlar`a yazılır; orkestratör bunları `insan_incelemesi`ne taşır.

## 7. Entegrasyon yolları

**A. Hazır mesh → dronev mesh → SDF** (ör. X500 V2, PX4 x500_base BSD-3):
mesh URL + lisans şase kaydının `mesh` alanına → `dronev mesh <id>` (indir, sha256, birim/eksen/orijin,
≤10k üçgen, `.dae`, çarpışma kutusu, atalet önerisi) → hardpoint–mesh sapması kontrolü (X500'de 2.7 cm, uyarı)
→ `dronev olustur <id>` → `dronev kur`. Risk: sim modeli gerçek kitin birebir kopyası olmayabilir (x500_base
NXP HGD gövdesidir), ölçek/eksen keyfi olabilir; sapma > %5 ise parametrik görsele dönülür.

**B. Ölçü → parametrik gövde → SDF** (ör. ZD680, S500, F450): ölçülerden taslak şase →
`dronev/mesh/parametrik.py` görsel gövde → aynı hat. Risk: kütle tahmini (tartım istenir), plaka/montaj yerleri
tahmini; uçuş dinamiğini asıl belirleyen kütle, dingil ve itki verisi olduğundan görsel tahmin kabul edilebilir.

## 8. Karar noktaları (orkestratör sözleşmesi)

`KesifRaporu.karar_noktalari[]`: `{kod, ciddiyet: engel|soru, alan, mesaj, varsayilan}`.

| Kod | Ciddiyet | Varsayılan davranış |
|---|---|---|
| `motor_duzeni` | engel | Hexa/octo: kataloğa yazılmaz, kuyrukta `atlandi` + "insan incelemesi bekliyor". |
| `dingil_yok` | engel | Geometri kurulamaz; kataloğa yazılmaz. |
| `sema_hatasi` | engel | Kataloğa yazılmaz. |
| `kutle_tahmini` | soru | Kurallı tahminle devam; tartım değeri gelince güncellenir. |
| `lisans_belirsiz` | soru | Model kullanılmaz, parametrik görsel. |
| `catisma` | soru | Puanı yüksek değer kullanılır, diğerleri raporda. |
| `sayfa_yok` | soru | Ad tahmini; ajan sayfayı `--metin` ile verebilir. |
| `mesh_olcu_karsilastir` | soru | `dronev mesh` raporuna göre. |
| `fizik_itki_yok`, `fizik_gecmedi` | soru | Şase yazılır; itki verisi orkestratörün sonraki adımı (katsayi). |

`durum`: `engellendi` (en az bir engel) > `insan_incelemesi` (kütle/lisans/çatışma/sayfa sorusu) > `hazir`.
Toplu modda hiçbir soru bloklamaz; tek modda ajan soruları sonda topluca sorar.

## 9. Bilinen sınırlar ve sonraki işler

1. **Hexa/octo:** çekirdek yalnız `quad_x` (K21: hexa_x Faz 2). Keşif bunları bulur ve ölçülerini raporlar ama
   kataloğa yazamaz. Gerekenler: `FrameDuzeni.HEXA_X/OCTO_X`, hardpoint üretimi (60°/45° adım, PX4 motor sırası),
   fizik (n motor), SDF şablonu ve PX4 airframe (CA_ROTOR_COUNT 6/8).
2. **Bu bulut oturumunun ağı** mağaza ve Sketchfab alanlarına izin vermiyor; sercan'ın makinesinde/VM'de tam ağla
   çalışır. GitHub ve raw.githubusercontent burada da çalışıyor (canlı denendi).
3. Arama motoru anahtarı yoksa yeni ürünler yalnız tohum listesi ve mağaza kataloglarından gelir.
4. Ölçü desenleri İngilizce/Türkçe; Çince sayfalar (Tarot'un kendi sitesi) için desen eklenmeli.
5. Kütle çoğu bayide yok ya da kit ile karışık ("Weight: 610 g" X500 V2'de şase mi kit mi belirsiz); tartım değeri
   için `insan_incelemesi` kalıcı bir kalem.
6. Mağaza katalogları değişir: `kaynaklar.json` periyodik gözden geçirilmeli.

## 10. Kullanım

```bash
dronev kesfet "ZD680"                         # tek ürün: rapor + (yoksa) veri/saseler/readytosky_zd680.json
dronev kesfet "X500 V2" --json                # orkestratör için JSON
dronev kesfet "S500" --metin s500.txt=https://docs.px4.io/...   # ağ yoksa ajanın okuduğu sayfa metni
dronev kesfet                                 # toplu: adayları bul, kuyruğa ekle, 20 tanesini işle
dronev kesfet --aday-bulma --en-fazla 50      # yeni arama yapmadan kuyruğu işle (kaldığı yerden)
dronev kesif-tablo                            # docs/katalog/sase-katalogu.md
```

İsteğe bağlı ortam değişkenleri: `BRAVE_API_KEY`, `SEARXNG_URL`, `GITHUB_TOKEN`, `THINGIVERSE_TOKEN`, `DRONEV_ONBELLEK`.
