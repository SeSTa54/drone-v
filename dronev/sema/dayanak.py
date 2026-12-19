"""K78: köken yayılımı. `hesap` etiketli bir alanın hangi girdilerden türetildiği (`dayanak`) ve etkin kökeni.

Sorun (fiziksel varsayım denetimi): K42 kökeni tek etikettir. Tahmini yoğunluklardan (YOGUNLUK) hesaplanan kol kütle
oranı veya atalet `hesap` yazılınca belirsizliği kaybolur; özet ve uyarılar onu ölçülmüş/beyan girdili bir türetmeyle
aynı sayar. Çözüm, etiketi değiştirmeden yanına girdileri yazmaktır:

    "dayanak": {"kol_kutle_orani": ["sabit:YOGUNLUK", "sabit:MERKEZ_ORANI"],
                "atalet_3x3": ["sabit:YOGUNLUK", "alan:bos_kutle_kg"]}

Girdi belirteçleri:
- `alan:<ad>`: aynı kaydın bir alanı; onun etkin kökeni yayılır (zincir izlenir, döngü hata).
- `sabit:<AD>`: koddaki adlandırılmış sabit; kökeni SABITLER tablosunda (bilinmeyen sabit hata).
- `varsayim:<ad>`: adlandırılmış modelleme varsayımı; her zaman tahmin.

Etkin köken: kendi etiketi `hesap` ise girdilerin en zayıfıdır (olculmus < beyan < hesap < tahmin); girdilerden biri
tahminse alan "tahmin girdili" sayılır. `olculmus`, `beyan` ve `tahmin` etiketleri dayanaktan etkilenmez. Etiket
değeri dosyada değişmez (geri uyumlu); uyarı, özet ve belirsizlik analizi etkin kökeni kullanır.
"""

from .ortak import Koken

SIRA = {Koken.OLCULMUS: 0, Koken.BEYAN: 1, Koken.HESAP: 2, Koken.TAHMIN: 3}

# Koddaki adlandırılmış sabitler ve kökenleri. Yeni bir sabit dayanakta kullanılacaksa önce buraya gerekçesiyle eklenir.
SABITLER: dict[str, tuple[Koken, str]] = {
    "YOGUNLUK": (Koken.TAHMIN, "dronev/mesh/hat.py malzeme sınıfı başına tipik yoğunluk; parça malzemesi addan çıkarılır"),
    "MERKEZ_ORANI": (Koken.TAHMIN, "dronev/mesh/cad_taslak.py: kol ucu yarıçapının %35'i içi merkez gövde sayılır"),
    "KOL_KUTLE_ORANI_VARSAYILAN": (Koken.TAHMIN, "0.45 (karbon/belirsiz) veya 0.6 (plastik); deneysel dayanağı yok"),
    "AVIYONIK_KUTLE_KG": (Koken.TAHMIN, "CLAUDE.md sanal aviyonik 160 g; gerçek uçuş kartı + GPS + alıcı değil"),
    "G": (Koken.BEYAN, "standart yerçekimi 9.80665 m/s² (CGPM 1901)"),
    "HAVA_YOGUNLUGU": (Koken.BEYAN, "1.2041 kg/m³, 20 °C deniz seviyesi kuru hava"),
}


def _koken_sabit(ad: str) -> Koken:
    if ad not in SABITLER:
        raise ValueError(f"dayanak bilinmeyen sabit içeriyor: {ad!r} (dronev/sema/dayanak.py SABITLER)")
    return SABITLER[ad][0]


def belirtec_dogrula(kayit_alanlari, dayanak: dict[str, list[str]]) -> None:
    """Belirteç biçimi, alan ve sabit adları; döngü `etkin_koken` çağrısında ayrıca denetlenir."""
    for alan, girdiler in dayanak.items():
        if alan.split(".")[0] not in kayit_alanlari:
            raise ValueError(f"dayanak bilinmeyen alan için yazılmış: {alan!r}")
        for b in girdiler:
            tur, _, ad = b.partition(":")
            if not ad or tur not in ("alan", "sabit", "varsayim"):
                raise ValueError(f"dayanak belirteci {b!r}: 'alan:<ad>', 'sabit:<AD>' veya 'varsayim:<ad>' olmalı")
            if tur == "alan" and ad.split(".")[0] not in kayit_alanlari:
                raise ValueError(f"dayanak {alan!r} bilinmeyen alana dayanıyor: {ad!r}")
            if tur == "sabit":
                _koken_sabit(ad)


def etkin_koken(kayit, alan: str, _yol: tuple[str, ...] = ()) -> tuple[Koken | None, list[str]]:
    """(etkin köken, tahmin kaynakları). Tahmin kaynakları, sonucu tahmine çeken belirteçlerdir (zincir dahil)."""
    if alan in _yol:
        raise ValueError(f"dayanak döngüsü: {' → '.join((*_yol, alan))}")
    kendi = kayit.koken_of(alan)
    if kendi is None:
        return None, []
    if kendi is Koken.TAHMIN:
        return kendi, [f"alan:{alan}"] if _yol else []
    if kendi is not Koken.HESAP:
        return kendi, []
    en_kotu, kaynaklar = kendi, []
    for b in _dayanak_of(kayit, alan):
        tur, _, ad = b.partition(":")
        if tur == "alan":
            k, alt = etkin_koken(kayit, ad, (*_yol, alan))
            if k is Koken.TAHMIN:
                kaynaklar += alt or [b]
        elif tur == "sabit":
            k = _koken_sabit(ad)
            if k is Koken.TAHMIN:
                kaynaklar.append(b)
        else:
            k = Koken.TAHMIN
            kaynaklar.append(b)
        if k is not None and SIRA[k] > SIRA[en_kotu]:
            en_kotu = k
    return en_kotu, sorted(set(kaynaklar))


def _dayanak_of(kayit, alan: str) -> list[str]:
    """En özel eşleşme (koken_of ile aynı kural)."""
    d = getattr(kayit, "dayanak", None) or {}
    parcalar = alan.split(".")
    for i in range(len(parcalar), 0, -1):
        k = ".".join(parcalar[:i])
        if k in d:
            return d[k]
    return []


def tahmin_girdili_alanlar(kayit) -> dict[str, list[str]]:
    """Etiketi `hesap` olup etkin kökeni tahmin olan alanlar → tahmin kaynakları."""
    sonuc = {}
    for alan, k in kayit.koken.items():
        if k is Koken.HESAP:
            e, kaynak = etkin_koken(kayit, alan)
            if e is Koken.TAHMIN:
                sonuc[alan] = kaynak
    return dict(sorted(sonuc.items()))
