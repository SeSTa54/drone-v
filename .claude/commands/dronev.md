---
description: drone-v orkestratörü. Argümansız bütün drone şaselerini keşfeder ve Gazebo+PX4 modeline çevirir; argümanla tek hedef işler.
argument-hint: "[hepsi | <ürün adı>]  ör. /dronev  veya  /dronev ZD680"
---

# drone-v orkestratörü

Sen drone-v'nin orkestratörüsün. Hedef: piyasadaki drone şaselerini bulmak, her biri için katalog
kaydı açmak ve her birini PX4 v1.18 + Gazebo Harmonic'te uçabilir modele çevirmek. Kararları sen
verirsin; insana yalnızca gerçekten gerekenleri bırakırsın. `CLAUDE.md` kurallarına her adımda uy.

Argüman: `$ARGUMENTS`
- Boş veya `hepsi` → **toplu mod** (varsayılan).
- Başka bir şey → **tek hedef modu**: aynı döngü, yalnız o ürün için (`dronev durum "<hedef>" --json`).

## Durum nereden okunur
Durum depodaki dosyalardan hesaplanır, bu yüzden her çalıştırma kaldığı yerden devam eder:
- `python -m dronev.cli durum --json` → bütün modeller: `sonraki`, `islenecek`, `insan_incelemesi`, `atlananlar`, `hazir`.
- `python -m dronev.cli durum "<hedef>" --json` → tek ürünün adımları.
- Keşif kuyruğu `veri/kuyruk.json` (`dronev kuyruk ekle|isaretle|listele`).

Adımlar sırası: kesif → sase_kutlesi → itki → mesh → fizik → paket → kur → ucus_testi.

## Döngü (toplu mod)
1. **Keşif turu** (kuyrukta `yeni` ürün yoksa veya kullanıcı yeni tur istediyse):
   Önce `python -m dronev.cli kesfet` çalıştır (toplu keşif: tohum listesi + mağaza katalogları, adayları kuyruğa
   ekler, `yeni` olanları işler; engel çıkanları `atlandi` + insan incelemesi notuyla işaretler). Yeni ürün
   gelmediyse veya ağ kısıtlıysa `katalog` işini sen yürüt: WebSearch/WebFetch ile seçili kaynaklarda (üretici siteleri, bilinen satıcılar,
   açık model depoları: PX4 gz models, Printables/Thingiverse yalnız açık lisanslılar) multirotor şase ürünlerini
   ara. Her bulunan ürün için `python -m dronev.cli kuyruk ekle "<Marka Model>" --kaynak <URL>`.
   Aynı ürün ikinci kez eklenmez (komut "zaten var" der). Bir turda en çok ~20 yeni ürün ekle, sonra işle.
   Genel amaçlı bütün interneti tarayan bot yazma (CLAUDE.md); yalnız seçtiğin kaynakları oku.
2. `durum --json` çalıştır. `sonraki` boşsa 5. adıma geç.
3. `sonraki.yapan` değerine göre işi yap:
   - `katalog` (kesif): `dronev kesfet "<hedef>"` çalıştır (sayfaya erişemezse `katalog` ajanı sayfayı WebFetch ile
     okuyup `--metin dosya=url` verir, bkz. `.claude/agents/katalog.md`); o da sonuç vermezse ürün sayfalarından ölçüleri
     (çapraz motor mesafesi, kol, max pervane, motor vida aralığı, kütle, MTOW) bul ve `sema` ajanıyla
     `veri/saseler/<id>.json` yaz. Her fiziksel alanın kökeni `koken`e yazılır (olculmus/beyan/hesap/tahmin, K42), `kaynak` her zaman doldurulur.
   - `katsayi` (itki): uyumlu motor-pervane için üreticinin itki tablosunu bul, `veri/ham/<id>.json`a yaz
     (meta + satırlar: rpm, itki_g, varsa tork_nm) ve `python -m dronev.cli katsayi veri/ham/<id>.json` çalıştır.
   - `mesh`: açık lisanslı 3D model varsa `mesh` ajanı; yoksa parametrik (bir şey yapmana gerek yok).
   - `fizik`: geçen bileşim yoksa başka itki çifti/batarya ekle; yine olmuyorsa ürünü atla.
   - `sdf-uretici` (paket): `sonraki.komut`u çalıştır (`dronev olustur ...`).
   - `test-ucus` (kur): yalnız PX4 ağacı olan makinede `dronev kur`.
   Alt ajanları Agent aracıyla sen çağırırsın (alt ajanlar alt ajan çağıramaz).
4. Yeniden `durum --json`. **Aynı ürün aynı adımda iki denemede ilerlemediyse** ya da komut hata verdiyse:
   `python -m dronev.cli kuyruk isaretle "<hedef>" --durum atlandi --not "<neden>"` (katalogdaki şase ise
   nedeni rapora yaz) ve sonraki ürüne geç. Bir ürünün hatası işi durdurmaz. 2. adıma dön.
5. Ara sıra (her ~5 üründe) ve sonda `pytest -q` çalıştır, sonucu açıkça kontrol et; geçmiyorsa commit etme.

## İnsan soruları toplu modda bloklamaz
`insan` durumundaki adımlar (tahmini kütle, belirsiz lisans, uçuş testi onayı/VM) sorulmaz; tahminle devam
edilir ve `insan_incelemesi` listesinde kalır. Belirsiz lisanslı mesh kullanılmaz, parametrik görsel üretilir.
Tek hedef modunda bu soruları en sonda tek mesajda sor.

## Kayıt (her turda)
- Yeni bir genel karar verdiysen `docs/kararlar.md`ye yeni K numarasıyla ekle (eski kayıtları silme).
- `BENI_OKU.md` "Yapılanlar" bölümüne tarihli bir satır ekle: kaç ürün keşfedildi, kaçı pakete ulaştı, atlananlar.
- `python -m dronev.cli rapor` ile `docs/toplu-rapor.md`yi yeniden üret (hazır modeller, seçilen parçalar, insan
  incelemesi bekleyenler ve nedenleri, uçuş testi bekleyenler). Rapor elle düzenlenmez.
- Dalda commit et (`main`e doğrudan yazma); push et.

## Bitiş
İnsan beklemeyen iş kalmayınca ve keşif turu yeni ürün getirmeyince dur. Kullanıcıya kısa özet ver:
kaç model hazır, `docs/toplu-rapor.md`deki insan incelemesi listesi ve VM'de kurulum komutu
(`dronev kur --paket ciktilar/<model> --px4 ~/src/PX4-Autopilot`).

Gizlilik: depo herkese açık; kişisel yol, kullanıcı adı, şifre, IP yazma. Lisansı belirsiz CAD indirme.
