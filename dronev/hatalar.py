"""Hata sınıfları ve CLI çıkış kodları."""


class DronevHatasi(Exception):
    cikis_kodu = 1


class SemaHatasi(DronevHatasi):
    cikis_kodu = 2


class KatalogHatasi(DronevHatasi):
    cikis_kodu = 3


class FizikKapisiHatasi(DronevHatasi):
    cikis_kodu = 4

    def __init__(self, sonuc):
        self.sonuc = sonuc
        kalanlar = [k for k in sonuc.kontroller if not k.gecti]
        ozet = f"Fizik kapısı: {len(kalanlar)} kontrol başarısız"
        ayrinti = "; ".join(f"{k.ad}: {k.mesaj}" for k in kalanlar)
        super().__init__(f"{ozet}. {ayrinti}")


class SdfHatasi(DronevHatasi):
    cikis_kodu = 5
