import numpy as np
import pytest

from dronev.fizik import fizik_hesapla
from dronev.fizik.atalet import cubuk_ataleti, kutu_ataleti, paralel_eksen, silindir_ataleti
from dronev.fizik.hover import hover_kapisi
from dronev.hatalar import FizikKapisiHatasi
from dronev.sabitler import G
from dronev.sema import Yon


def test_kutu_ataleti():
    I = kutu_ataleti(12.0, (1, 2, 3))
    assert np.allclose(np.diag(I), [13, 10, 5])


def test_silindir_ataleti():
    I = silindir_ataleti(2.0, 0.5, 1.0, "z")
    assert np.allclose(np.diag(I), [(3 * 0.25 + 1) / 6, (3 * 0.25 + 1) / 6, 0.25])


def test_cubuk_ataleti_x_ekseni():
    I, merkez = cubuk_ataleti(3.0, (0, 0, 0), (2, 0, 0))
    assert merkez == (1, 0, 0)
    assert np.allclose(np.diag(I), [0, 1, 1])


def test_paralel_eksen():
    I = paralel_eksen(np.zeros((3, 3)), 2.0, (1, 0, 0))
    assert np.allclose(np.diag(I), [0, 2, 2])


def test_f450_referans(f450):
    """docs/plan/faz-1.md §4 elle hesaplanan değerler (tolerans %1)."""
    s = fizik_hesapla(f450)
    assert s.toplam_kutle_kg == pytest.approx(0.282 + 4 * 0.093 + 0.185 + 0.160, rel=1e-9)
    f_hover = 0.999 * G / 4
    f_max = 1.3e-5 * 800 ** 2
    assert s.itki_orani == pytest.approx(f_hover / f_max, rel=0.01)
    assert s.hover_gazi == pytest.approx(0.543, rel=0.01)
    assert s.omega_hover_rad_s == pytest.approx(434, rel=0.01)
    assert s.itki_agirlik_orani == pytest.approx(3.4, rel=0.01)
    ixx, iyy, izz = (s.atalet_3x3[i][i] for i in range(3))
    assert 0.011 <= ixx <= 0.013 and 0.011 <= iyy <= 0.013 and 0.021 <= izz <= 0.024
    assert s.cog_m[0] == pytest.approx(0, abs=1e-12) and s.cog_m[1] == pytest.approx(0, abs=1e-12)
    assert s.gecti


def test_aviyonik_ve_batarya_her_zaman_dahil(f450):
    adlar = {b.ad for b in fizik_hesapla(f450).bilesenler}
    assert {"aviyonik", "batarya"} <= adlar


@pytest.mark.parametrize("oran,gecti", [(0.24, False), (0.25, True), (0.70, True), (0.71, False)])
def test_hover_kapisi_sinirlari(oran, gecti):
    assert hover_kapisi(oran).gecti is gecti


def test_px4_x500_referansi_kapidan_gecer(f450):
    """K28: PX4 x500 sabitleri (kf 8.54858e-06, ω_max 1000, ≈2.06 kg) kapıdan geçmeli."""
    itki = f450.itki.model_copy(update={"kf": 8.54858e-06, "omega_max_rad_s": 1000.0})
    agir = f450.batarya.model_copy(update={"kutle_kg": 1.246})  # toplam ≈ 2.06 kg (MTOW kontrolü bu testin konusu değil)
    s = fizik_hesapla(f450.model_copy(update={"itki": itki, "batarya": agir}), kati=False)
    assert s.toplam_kutle_kg == pytest.approx(2.06, abs=0.01)
    assert s.itki_orani == pytest.approx(0.59, abs=0.01)
    assert next(k for k in s.kontroller if k.ad == "hover_kapisi").gecti


def test_agir_batarya_kapida_durur(f450):
    agir = f450.batarya.model_copy(update={"kutle_kg": 1.6})
    with pytest.raises(FizikKapisiHatasi, match="hover_kapisi"):
        fizik_hesapla(f450.model_copy(update={"batarya": agir}))


def test_yanlis_motor_yonu(f450):
    hp = list(f450.sase.hardpointler)
    hp[0] = hp[0].model_copy(update={"yon": Yon.CW})
    sase = f450.sase.model_copy(update={"hardpointler": hp})
    s = fizik_hesapla(f450.model_copy(update={"sase": sase}), kati=False)
    kalan = {k.ad for k in s.kontroller if not k.gecti}
    assert {"tork_dengesi", "motor_sirasi"} <= kalan


def test_pervane_cakismasi(f450):
    itki = f450.itki.model_copy(update={"pervane_inc": 13})
    s = fizik_hesapla(f450.model_copy(update={"itki": itki}), kati=False)
    assert not next(k for k in s.kontroller if k.ad == "pervane_pervane").gecti


def test_kati_olmayan_mod_hata_atmaz(f450):
    agir = f450.batarya.model_copy(update={"kutle_kg": 1.6})
    s = fizik_hesapla(f450.model_copy(update={"batarya": agir}), kati=False)
    assert not s.gecti


def test_asal_ucgen_dondurulmus_fiziksel_olmayan_tensor():
    """K36: asal (1,1,3) fiziksel değil; x etrafında 45° döndürülünce köşegen (1,2,2) üçgeni sağlar ama yakalanmalı."""
    import numpy as np

    from dronev.fizik.kontroller import atalet_kontrol

    c = np.cos(np.pi / 4)
    R = np.array([[1, 0, 0], [0, c, -c], [0, c, c]])
    I = R @ np.diag([1.0, 1.0, 3.0]) @ R.T
    sonuc = {k.ad: k for k in atalet_kontrol(I)}
    assert sonuc["atalet_pozitif"].gecti and sonuc["atalet_ucgen"].gecti
    assert not sonuc["atalet_asal_ucgen"].gecti
    assert sonuc["atalet_asal_ucgen"].deger == pytest.approx(-0.5)


def test_asal_ucgen_kutu_ve_duzlemsel_sinir():
    from dronev.fizik.atalet import kutu_ataleti
    from dronev.fizik.kontroller import atalet_kontrol

    assert {k.ad: k.gecti for k in atalet_kontrol(kutu_ataleti(12, (1, 2, 3)))}["atalet_asal_ucgen"]
    # ince düz levha: Izz = Ixx + Iyy (eşitlik sınırı) geçer
    assert {k.ad: k.gecti for k in atalet_kontrol(kutu_ataleti(1, (1, 2, 1e-9)))}["atalet_asal_ucgen"]


def test_hover_tablo_altinda_disdegerleme_uyarisi(f450):
    """K41: hover ω ölçülen en düşük devrin altındaysa uyarı; içindeyse uyarı yok."""
    fs = fizik_hesapla(f450)
    altta = f450.model_copy(update={"itki": f450.itki.model_copy(
        update={"omega_min_olculmus_rad_s": fs.omega_hover_rad_s * 1.1})})
    icinde = f450.model_copy(update={"itki": f450.itki.model_copy(
        update={"omega_min_olculmus_rad_s": fs.omega_hover_rad_s * 0.9})})
    assert any("K37" in u and "dışdeğerleme" in u for u in fizik_hesapla(altta).uyarilar)
    assert not any("dışdeğerleme" in u for u in fizik_hesapla(icinde).uyarilar)


def test_cad_to_sim_t08_kutu_donme_tasima():
    """CAD-to-SIM T08: 12 kg kutu (1,2,3) m → diag(13,10,5); +45° Z → Ixx=Iyy=11.5, Ixy=+1.5; d=(1,2,0) taşıma
    sonucu [[59.5,−22.5,0],[−22.5,23.5,0],[0,0,65]]; geri dönüş kutuyu verir. diag(1,1,3) asal üçgeni ihlal eder."""
    import numpy as np

    from dronev.fizik.atalet import kutu_ataleti, paralel_eksen
    from dronev.fizik.kontroller import atalet_kontrol
    I = kutu_ataleti(12.0, (1, 2, 3))
    assert np.allclose(I, np.diag([13, 10, 5]), atol=1e-12)
    c = s = np.sqrt(0.5)
    R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    Ir = R @ I @ R.T
    assert np.allclose(Ir, [[11.5, 1.5, 0], [1.5, 11.5, 0], [0, 0, 5]], atol=1e-12)
    It = paralel_eksen(Ir, 12.0, (1, 2, 0))
    assert np.allclose(It, [[59.5, -22.5, 0], [-22.5, 23.5, 0], [0, 0, 65]], atol=1e-12)
    assert np.allclose(R.T @ paralel_eksen(It, -12.0, (1, 2, 0)) @ R, I, atol=1e-12)
    assert not next(k for k in atalet_kontrol(np.diag([1.0, 1.0, 3.0])) if k.ad == "atalet_asal_ucgen").gecti


def test_cad_to_sim_t25_atalet_zarfi(f450):
    """CAD-to-SIM T25: 2 kg, R = 0.1 m, I = diag(1,1,1): PSD ama tr(I)=3 > 2·m·R² = 0.04 → zarf ihlali.
    K74: katalog aracında kontrol geçer ve fizik kapısına girer."""
    import numpy as np

    from dronev.fizik.kontroller import atalet_zarf_kontrol
    k = atalet_zarf_kontrol(np.eye(3), 2.0, 0.1)
    assert not k.gecti and k.deger == pytest.approx(3.0)
    fs = fizik_hesapla(f450)
    z = next(k for k in fs.kontroller if k.ad == "atalet_zarfi")
    assert z.gecti and 0 < z.deger
