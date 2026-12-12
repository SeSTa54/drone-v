from dronev import yollar
from dronev.cli import main


def test_uret_basarili(tmp_path, capsys):
    assert main(["uret", str(yollar.VERI / "ornekler/f450_3s.json"), "--cikti", str(tmp_path)]) == 0
    assert (tmp_path / "f450_3s" / "model.sdf").exists()


def test_uret_hucre_uyumsuz_kod_3(tmp_path):
    assert main(["uret", str(yollar.VERI / "ornekler/f450_4s.json"), "--cikti", str(tmp_path)]) == 3


def test_ardupilot_mmm_kod_2(tmp_path):
    assert main(["uret", str(yollar.VERI / "ornekler/f450_3s_ardupilot.json"), "--cikti", str(tmp_path),
                 "--motor-modeli", "multicopter_motor_model"]) == 2


def test_gecersiz_build_kod_2(tmp_path):
    y = tmp_path / "b.json"
    y.write_text("{}")
    assert main(["fizik", str(y)]) == 2


def test_fizik_json(capsys):
    assert main(["fizik", str(yollar.VERI / "ornekler/f450_3s.json")]) == 0
    assert '"hover_gazi"' in capsys.readouterr().out
