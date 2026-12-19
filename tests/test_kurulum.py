import pytest

from dronev import yollar
from dronev.cli import main
from dronev.fizik import fizik_hesapla
from dronev.kurulum import AIRFRAME_DIZINI, MODEL_DIZINI, KurulumHatasi, kur
from dronev.sdf import paket_yaz


@pytest.fixture
def px4(tmp_path):
    kok = tmp_path / "PX4-Autopilot"
    (kok / MODEL_DIZINI / "x500").mkdir(parents=True)
    (kok / MODEL_DIZINI / "x500" / "model.sdf").write_text("<sdf/>")
    (kok / AIRFRAME_DIZINI).mkdir(parents=True)
    (kok / AIRFRAME_DIZINI / "4001_gz_x500").write_text("x500")
    return kok


@pytest.fixture
def paket(f450, tmp_path):
    return paket_yaz(f450, fizik_hesapla(f450), tmp_path / "cikti", yollar.SABLONLAR)


def _anlik(kok):
    return {p.relative_to(kok): p.read_bytes() for p in kok.rglob("*") if p.is_file()}


def test_yalniz_ekler_mevcutlara_dokunmaz(px4, paket):
    once = _anlik(px4)
    s = kur(paket, px4)
    sonra = _anlik(px4)
    assert all(sonra[k] == v for k, v in once.items())
    yeni = set(sonra) - set(once)
    assert yeni == {
        MODEL_DIZINI / "f450_3s" / "model.sdf", MODEL_DIZINI / "f450_3s" / "model.config",
        MODEL_DIZINI / "f450_3s" / "meshes" / "dji_f450.dae",
        MODEL_DIZINI / "f450_3s" / "meshes" / "dji_f450_rapor.json",  # K46: F450 gerçek mesh, hat raporu
        MODEL_DIZINI / "f450_3s" / "meshes" / "pervane_ccw.dae",  # K51: görsel pervaneler
        MODEL_DIZINI / "f450_3s" / "meshes" / "pervane_cw.dae",
        AIRFRAME_DIZINI / s.airframe_dosyasi.name} | {  # K62: konveks çarpışma parçaları
        MODEL_DIZINI / "f450_3s" / "meshes" / p.name for p in (paket / "meshes").glob("dji_f450_carpisma_*.stl")}
    assert len(list((paket / "meshes").glob("dji_f450_carpisma_*.stl"))) >= 4
    assert "PX4_SIM_MODEL=gz_f450_3s" in s.calistir and "PX4_GZ_SIM_RENDER_ENGINE=ogre" in s.calistir


def test_ikinci_kurulum_izinsiz_durur(px4, paket):
    kur(paket, px4)
    with pytest.raises(KurulumHatasi, match="zaten var"):
        kur(paket, px4)
    kur(paket, px4, uzerine_yaz=True)


def test_dronev_disi_model_ezilmez(px4, paket):
    hedef = px4 / MODEL_DIZINI / "f450_3s"
    hedef.mkdir()
    (hedef / "model.config").write_text("<model>elle</model>")
    with pytest.raises(KurulumHatasi, match="dokunulmadı"):
        kur(paket, px4, uzerine_yaz=True)


def test_otomatik_airframe_id_cakisirsa_bos_id_secilir(px4, paket):
    """K56: otomatik id dolu bir id'ye denk gelirse kurulum durmaz, aralıktaki sonraki boş id kullanılır."""
    (af,) = (paket / "airframe").iterdir()
    no = int(af.name.split("_")[0])
    (px4 / AIRFRAME_DIZINI / f"{no}_gz_baska").write_text("x")
    (px4 / AIRFRAME_DIZINI / f"{no + 1 if no < 4999 else 4900}_gz_baska2").write_text("x")
    once = _anlik(px4)
    s = kur(paket, px4)
    beklenen = no + 2 if no < 4998 else (4900 + (no + 2 - 5000))
    assert s.airframe_id == beklenen and s.notlar
    assert s.airframe_dosyasi.name == f"{beklenen}_gz_{paket.name}"
    assert s.airframe_dosyasi.read_bytes() == af.read_bytes()
    assert f"PX4_SYS_AUTOSTART={beklenen}" in s.calistir
    assert all(_anlik(px4)[k] == v for k, v in once.items())
    # yeniden kurulum aynı id'yi korur
    s2 = kur(paket, px4, uzerine_yaz=True)
    assert s2.airframe_id == beklenen
    assert len(list((px4 / AIRFRAME_DIZINI).glob(f"*_gz_{paket.name}"))) == 1


def test_elle_verilen_airframe_id_cakisirsa_durur(px4, f450, tmp_path):
    cb = f450.model_copy(update={"build": f450.build.model_copy(update={"airframe_id": 4001})})
    paket = paket_yaz(cb, fizik_hesapla(cb), tmp_path / "elle", yollar.SABLONLAR)
    with pytest.raises(KurulumHatasi, match="zaten kullanılıyor"):
        kur(paket, px4)


def test_bos_otomatik_id_kalmazsa_durur(px4, paket):
    for i in range(4900, 5000):
        (px4 / AIRFRAME_DIZINI / f"{i}_gz_dolu{i}").write_text("x")
    with pytest.raises(KurulumHatasi, match="boş airframe id kalmadı"):
        kur(paket, px4)


def test_katalog_otomatik_idleri_kurulumda_cakismaz(px4, tmp_path):
    """Katalogdaki iki farklı model aynı otomatik id'ye düşse bile ikisi de kurulur."""
    from dronev.kurulum import airframe_id_sec
    d = px4 / AIRFRAME_DIZINI
    a, _ = airframe_id_sec(d, "model_a", 4957, True)
    (d / f"{a}_gz_model_a").write_text("a")
    b, notlar = airframe_id_sec(d, "model_b", 4957, True)
    assert (a, b) == (4957, 4958) and notlar


def test_derlenmemis_px4(tmp_path, paket):
    (tmp_path / "px4" / MODEL_DIZINI).mkdir(parents=True)
    with pytest.raises(KurulumHatasi, match="derleyin"):
        kur(paket, tmp_path / "px4")


def test_cli_kur(px4, tmp_path, capsys):
    kod = main(["kur", "--build", str(yollar.VERI / "ornekler/f450_3s.json"), "--px4", str(px4),
                "--cikti", str(tmp_path / "c")])
    assert kod == 0 and "bin/px4" in capsys.readouterr().out
    assert main(["kur", "--build", str(yollar.VERI / "ornekler/f450_3s.json"), "--px4", str(px4),
                 "--cikti", str(tmp_path / "c")]) == 7


def test_elle_duzenlenmis_paket_kurulmaz(px4, paket):
    """K39: manifestle uyuşmayan paket PX4 ağacına kopyalanmaz."""
    sdf = paket / "model.sdf"
    sdf.write_text(sdf.read_text() + "<!-- elle -->")
    once = _anlik(px4)
    with pytest.raises(KurulumHatasi, match="manifest"):
        kur(paket, px4)
    assert _anlik(px4) == once
