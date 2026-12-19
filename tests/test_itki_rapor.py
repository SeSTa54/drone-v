"""K69: CAD-to-SIM v0.3 statik itki raporu (FR-02..05, TESTLER T02–T04, T16)."""

import json
import math

import pytest

from dronev import yollar
from dronev.itki_rapor import RaporHatasi, csv_raporu, ham_raporu

V = yollar.DEPO_KOKU / "tests" / "veri" / "cad_to_sim"


def _yakin(a, b, yol="$"):
    """TESTLER N1: skalerde |a−b| ≤ atol + rtol·max; kimlik, sıra, sınıf kesin."""
    if isinstance(a, dict):
        assert set(a) == set(b), yol
        for k in a:
            _yakin(a[k], b[k], f"{yol}/{k}")
    elif isinstance(a, list):
        assert len(a) == len(b), yol
        for i, (x, y) in enumerate(zip(a, b)):
            _yakin(x, y, f"{yol}/{i}")
    elif isinstance(a, float) or isinstance(b, float):
        assert abs(a - b) <= 1e-18 + 1e-10 * max(abs(a), abs(b)) or abs(a - b) <= 1e-12, (yol, a, b)
    else:
        assert a == b, (yol, a, b)


def _sema_dogrula(rapor):
    jsonschema = pytest.importorskip("jsonschema")
    jsonschema.validate(rapor, json.loads((V / "rapor.schema.json").read_text(encoding="utf-8")))


def test_altin_kayit_t03():
    """FR-05 altın kayıt: kf = 1/(10π)², kq = 0.02/(10π)², oran 0.02, hatalar 0, beklenen rapor (N1)."""
    r = csv_raporu(V / "girdi.csv", V / "profil.json")
    _sema_dogrula(r)
    _yakin(r, json.loads((V / "beklenen.json").read_text(encoding="utf-8")))
    assert r["thrust"]["k"] == pytest.approx(1 / (10 * math.pi) ** 2, rel=1e-12)


def test_t02_sira_ve_hiz(tmp_path):
    r = csv_raporu(V / "girdi.csv", V / "profil.json")
    assert [s["row_id"] for s in r["rows"]] == ["z", "b", "a", "c", "d"]
    assert r["omega_observed_max_rad_s"] == pytest.approx(30 * math.pi)
    assert r["rows"][0]["thrust_n"] == 0.01          # sıfır ofseti F'den çıkarılmaz


def test_t04_tork_sutunu_yok(tmp_path):
    satirlar = (V / "girdi.csv").read_text(encoding="utf-8").splitlines()
    (tmp_path / "g.csv").write_text("\n".join(",".join(s.split(",")[:4]) for s in satirlar) + "\n", encoding="utf-8")
    r = csv_raporu(tmp_path / "g.csv", V / "profil.json")
    _sema_dogrula(r)
    assert r["torque"] is None and r["paired"] is None
    assert r["status_by_use"] == {"inspect": "ready", "thrust_fit": "review", "torque_fit": "incomplete",
                                  "paired_fit": "incomplete", "gazebo_mapping": "incomplete"}
    assert any(b["code"] == "NO_Q" for b in r["issues"])


def test_t16_c_satiri_18(tmp_path):
    """c satırında F=18: tam kf 1+81/114 katına çıkar, çift kf ve oran sabit, çiftte c yok."""
    metin = (V / "girdi.csv").read_text(encoding="utf-8").replace("s01,c,900,9,", "s01,c,900,18,")
    (tmp_path / "g.csv").write_text(metin, encoding="utf-8")
    r0 = csv_raporu(V / "girdi.csv", V / "profil.json")
    r = csv_raporu(tmp_path / "g.csv", V / "profil.json")
    assert r["thrust"]["k"] / r0["thrust"]["k"] == pytest.approx(1 + 81 / 114, rel=1e-12)
    assert r["paired"]["thrust"]["k"] == pytest.approx(r0["paired"]["thrust"]["k"], rel=1e-12)
    assert r["paired"]["moment_ratio_m"] == pytest.approx(0.02, rel=1e-12)
    assert "c" not in r["paired"]["thrust"]["used"]


@pytest.mark.parametrize("alan,deger,kod,beklenen", [
    ("rpm_basis", "electrical", "SPEED_UNKNOWN", "incomplete"),
    ("scope", "aggregate", "WRONG_SCOPE", "rejected"),
    ("torque_basis", "unknown", "MISSING_INPUT", None),
])
def test_profil_durumlari(tmp_path, alan, deger, kod, beklenen):
    p = json.loads((V / "profil.json").read_text(encoding="utf-8"))
    p[alan] = deger
    (tmp_path / "p.json").write_text(json.dumps(p), encoding="utf-8")
    r = csv_raporu(V / "girdi.csv", tmp_path / "p.json")
    _sema_dogrula(r)
    assert any(b["code"] == kod for b in r["issues"])
    assert r["status_by_use"]["inspect"] == "ready"
    if beklenen:
        assert r["status_by_use"]["thrust_fit"] == beklenen and r["thrust"] is None
    else:
        assert r["status_by_use"]["thrust_fit"] == "review"
        assert r["status_by_use"]["torque_fit"] == "incomplete" and r["torque"] is None


def test_hatali_hucre_ve_isaret(tmp_path):
    metin = (V / "girdi.csv").read_text(encoding="utf-8")
    (tmp_path / "a.csv").write_text(metin.replace("s01,a,300,1,0.02", "s01,a,300,1 ,0.02"), encoding="utf-8")
    r = csv_raporu(tmp_path / "a.csv", V / "profil.json")
    assert r["status_by_use"]["inspect"] == "review" and r["status_by_use"]["thrust_fit"] == "rejected"
    assert r["status_by_use"]["gazebo_mapping"] == "rejected"
    (tmp_path / "b.csv").write_text(metin.replace("s01,a,300,1,0.02", "s01,a,300,1,-0.02"), encoding="utf-8")
    r = csv_raporu(tmp_path / "b.csv", V / "profil.json")
    assert r["status_by_use"]["torque_fit"] == "rejected" and r["status_by_use"]["thrust_fit"] == "review"


@pytest.mark.parametrize("bozma", [
    lambda m: m.replace("s01,d,", "s01,b,"),                  # yinelenen row_id
    lambda m: m.replace("s01,d,", "s02,d,"),                  # ikinci koşu
    lambda m: m.replace("run_id,", "run_id,extra,", 1),       # izinsiz sütun
])
def test_dosya_duzeyi_hatalar(tmp_path, bozma):
    (tmp_path / "g.csv").write_text(bozma((V / "girdi.csv").read_text(encoding="utf-8")), encoding="utf-8")
    with pytest.raises(RaporHatasi):
        csv_raporu(tmp_path / "g.csv", V / "profil.json")


def test_dronev_ham_tablolari_rapor_uretir():
    """drone-v ham tabloları: rapor şemaya uyar; mekanik hız kanıtı olmayan tablolarda fitler incomplete
    (SPEED_UNKNOWN), kanıtlı olanlarda review (UNVALIDATED); hiçbiri ready değil."""
    hamlar = sorted((yollar.VERI / "ham").glob("*.json"))
    assert hamlar
    for h in hamlar:
        r = ham_raporu(h)
        _sema_dogrula(r)
        assert "ready" not in {r["status_by_use"][u] for u in ("thrust_fit", "torque_fit", "gazebo_mapping")}
        ham = json.loads(h.read_text(encoding="utf-8"))
        if ham.get("rpm_dayanagi") == "mekanik_olcum":
            assert r["status_by_use"]["thrust_fit"] == "review" and r["thrust"]["k"] > 0
        else:
            assert r["thrust"] is None and any(b["code"] == "SPEED_UNKNOWN" for b in r["issues"])


def test_mekanik_hizli_ham_tablo_katsayi_ile_ayni(tmp_path):
    """rpm_dayanagi=mekanik_olcum olunca itki fiti review; k, katsayi.py kf'si ile aynı (aynı origin-OLS)."""
    from dronev.katsayi import uydur
    kaynak = sorted((yollar.VERI / "ham").glob("*.json"))[0]
    ham = json.loads(kaynak.read_text(encoding="utf-8")) | {"rpm_dayanagi": "mekanik_olcum"}
    (tmp_path / "h.json").write_text(json.dumps(ham), encoding="utf-8")
    r = ham_raporu(tmp_path / "h.json")
    _sema_dogrula(r)
    kayit, _ = uydur(ham)
    assert r["thrust"]["k"] == pytest.approx(kayit["kf"], rel=1e-3)     # kayıt 4 anlamlı basamağa yuvarlı
    assert r["status_by_use"]["thrust_fit"] == "review"
    assert {b["code"] for b in r["issues"]} >= {"UNVALIDATED", "MISSING_LIMIT"}


def test_cli_itki_rapor(tmp_path, capsys):
    from dronev.cli import main
    main(["itki-rapor", str(V / "girdi.csv"), "--profil", str(V / "profil.json"), "--cikti", str(tmp_path / "r.json")])
    r = json.loads((tmp_path / "r.json").read_text(encoding="utf-8"))
    assert r["status_by_use"]["gazebo_mapping"] == "incomplete"
    main(["itki-rapor", "--hepsi", "--cikti", str(tmp_path / "d")])
    assert len(list((tmp_path / "d").glob("*.rapor.json"))) == len(list((yollar.VERI / "ham").glob("*.json")))
    assert "SPEED_UNKNOWN" in capsys.readouterr().out


def test_t18_tek_tork_hizi(tmp_path):
    """T18: b ve d torku boş → yalnız a; tek pozitif devirle tork ve çift incomplete (sıfır hız sayılmaz)."""
    metin = (V / "girdi.csv").read_text(encoding="utf-8")
    metin = metin.replace("s01,b,600,4,0.08", "s01,b,600,4,").replace("s01,d,600,4,0.08", "s01,d,600,4,")
    (tmp_path / "g.csv").write_text(metin, encoding="utf-8")
    r = csv_raporu(tmp_path / "g.csv", V / "profil.json")
    _sema_dogrula(r)
    assert r["torque"] is None and r["paired"] is None
    assert r["status_by_use"]["torque_fit"] == "incomplete" and r["status_by_use"]["paired_fit"] == "incomplete"
    assert any(b["code"] == "TOO_FEW_SPEEDS" for b in r["issues"])


@pytest.mark.parametrize("degisim,beklenen", [
    ({"speed_evidence": None}, "SPEED_UNKNOWN"),
    ({"rpm_basis": "mekanik"}, RaporHatasi),
])
def test_t19_hiz_dayanagi(tmp_path, degisim, beklenen):
    p = json.loads((V / "profil.json").read_text(encoding="utf-8")) | degisim
    (tmp_path / "p.json").write_text(json.dumps(p), encoding="utf-8")
    if beklenen is RaporHatasi:
        with pytest.raises(RaporHatasi):
            csv_raporu(V / "girdi.csv", tmp_path / "p.json")
    else:
        r = csv_raporu(V / "girdi.csv", tmp_path / "p.json")
        assert all(s["omega_rad_s"] is None for s in r["rows"]) and any(b["code"] == beklenen for b in r["issues"])
