"""araclar/ajan_kapisi.py: kanıt defteri ve ajan kapıları (K72)."""

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

_YOL = Path(__file__).resolve().parents[1] / "araclar" / "ajan_kapisi.py"
_spec = importlib.util.spec_from_file_location("ajan_kapisi", _YOL)
kapi = importlib.util.module_from_spec(_spec)
sys.modules["ajan_kapisi"] = kapi
_spec.loader.exec_module(kapi)


def _git(kok, *args):
    subprocess.run(["git", *args], cwd=kok, check=True, capture_output=True)


@pytest.fixture
def depo(tmp_path, monkeypatch):
    kok = tmp_path / "depo"
    kok.mkdir()
    _git(kok, "init", "-q", "-b", "main")
    _git(kok, "config", "user.email", "t@example.com")
    _git(kok, "config", "user.name", "t")
    (kok / "dronev").mkdir()
    (kok / "dronev" / "a.py").write_text("x = 1\n")
    _git(kok, "add", "-A")
    _git(kok, "commit", "-q", "-m", "ilk")
    _git(kok, "checkout", "-q", "-b", "is")
    monkeypatch.chdir(kok)
    return kok


def _test_kaydet(kok, cikis=0, komut=None):
    komut = komut or [sys.executable, "-c", f"import sys; sys.exit({cikis})", "pytest"]
    # komut_turu 'pytest' sözcüğünü arar; sahte komutun sonuna eklendi
    return kapi.calistir(komut, kok)


def test_agac_ozeti_committen_bagimsiz(depo):
    (depo / "dronev" / "a.py").write_text("x = 2\n")
    once = kapi.calisma_agaci(depo)
    _git(depo, "commit", "-q", "-am", "degisiklik")
    assert kapi.calisma_agaci(depo) == once == kapi.head_agaci(depo)


def test_kanit_defteri_basari_ve_kapsam(depo):
    assert _test_kaydet(depo) == 0
    agac = kapi.calisma_agaci(depo)
    kayit = kapi.eslesen_kayitlar(depo, agac)[-1]
    assert kayit["tur"] == "test" and kayit["cikis"] == 0 and kayit["kapsam"] == "tam"
    assert kapi.basarili_test_var(depo, agac)
    # defter git'e girmez, ağacı değiştirmez
    assert kapi.calisma_agaci(depo) == agac
    (depo / "dronev" / "a.py").write_text("x = 3\n")
    assert not kapi.basarili_test_var(depo, kapi.calisma_agaci(depo))


def test_basarisiz_kosu_kanit_sayilmaz(depo):
    assert _test_kaydet(depo, cikis=1) == 1
    assert not kapi.basarili_test_var(depo, kapi.calisma_agaci(depo), tam=False)


@pytest.mark.parametrize("komut,kapsam", [
    (["python3", "-m", "pytest", "-q"], "tam"),
    (["pytest", "tests/"], "tam"),
    (["pytest", "-q", "-k", "fizik"], "kismi"),
    (["pytest", "tests/test_fizik.py"], "kismi"),
    (["pytest", "tests/test_cli.py::test_uret_basarili"], "kismi"),
])
def test_pytest_kapsami(komut, kapsam):
    assert kapi.pytest_kapsami(komut) == kapsam


# Desenler kaynakta parçalı yazılır; yoksa bu dosyanın commit'i DV1'e takılır.
_KISI = "/Us" + "ers/"
_OZEL_IP = "192." + "168.64.5"


def test_gizlilik_desenleri():
    diff = "\n".join([
        "+++ b/docs/x.md",
        "+yol " + _KISI + "birisi/Desktop/iha",
        "+genel ~/src/PX4-Autopilot ve /home/user/drone-v",
        "+GZ_IP=127.0.0.1 sürüm 12.9.0.99",
        "+ssh " + _OZEL_IP,
        "+anahtar ghp_" + "a" * 30,
        "-" + _KISI + "silinen/eski",
    ])
    bulgular = kapi.gizlilik_bul(diff)
    assert len(bulgular) == 3
    assert any(_KISI + "birisi/" in b for b in bulgular)
    assert any(_OZEL_IP in b for b in bulgular)
    assert all("silinen" not in b for b in bulgular)


def test_commit_kapisi(depo):
    assert kapi.komut_kapisi("git commit --no-verify -m x", depo)[0].startswith("DV1")
    (depo / "dronev" / "b.py").write_text(f"YOL = '{_KISI}birisi/x'\n")
    _git(depo, "add", "-A")
    neden, _ = kapi.komut_kapisi("git add -A && git commit -m 'yeni'", depo)
    assert neden and "kişisel klasör yolu" in neden
    (depo / "dronev" / "b.py").write_text("YOL = '~/src/x'\n")
    _git(depo, "add", "-A")
    assert kapi.komut_kapisi("git commit -m 'yeni'", depo) == (None, None)


def test_push_kapisi(depo):
    assert kapi.komut_kapisi("git push --force origin main", depo)[0].startswith("DV2")
    assert kapi.komut_kapisi("git push origin +HEAD:ajan-tasarimi", depo)[0].startswith("DV2")
    # eşitleme push'u (zorlama yok) serbest
    assert kapi.komut_kapisi("git push origin origin/main:refs/heads/ajan-tasarimi", depo) == (None, None)
    (depo / "dronev" / "a.py").write_text("x = 5\n")
    _git(depo, "commit", "-q", "-am", "kod")
    neden, uyari = kapi.komut_kapisi("git push -u origin is", depo)
    assert neden is None and uyari.startswith("DV2 (uyarı)")
    _test_kaydet(depo)
    assert kapi.komut_kapisi("git push -u origin is", depo) == (None, None)


def test_pr_acma_kanit_ister(depo):
    (depo / "dronev" / "a.py").write_text("x = 6\n")
    _git(depo, "commit", "-q", "-am", "kod")
    komut = "gh api repos/o/r/pulls -f title=t -f head=is -f base=main"
    assert kapi.komut_kapisi(komut, depo)[0].startswith("DV3")
    _test_kaydet(depo)
    assert kapi.komut_kapisi(komut, depo) == (None, None)
    # okuma çağrıları etkilenmez
    assert kapi.komut_kapisi("gh api repos/o/r/pulls/3", depo) == (None, None)


def test_sdf_kapisi(depo):
    assert kapi.sdf_kapisi(str(depo / "ciktilar" / "f450" / "model.sdf"), depo).startswith("DV4")
    assert kapi.sdf_kapisi("/x/PX4-Autopilot/Tools/simulation/gz/models/f450/model.sdf", depo)
    assert kapi.sdf_kapisi(str(depo / "sablonlar" / "model.sdf.j2"), depo) is None
    assert kapi.sdf_kapisi(str(depo / "dronev" / "a.py"), depo) is None


def test_veri_kaynak_denetimi(depo):
    (depo / "veri").mkdir()
    f = depo / "veri" / "m.json"
    f.write_text(json.dumps({"sema_surumu": "1.1", "id": "m"}))
    assert any("kaynak" in n for n in kapi.dosya_denetimi(str(f), depo))
    f.write_text(json.dumps({"sema_surumu": "1.1", "id": "m", "kaynak": "elle ölçüm"}))
    assert kapi.dosya_denetimi(str(f), depo) == []


@pytest.mark.parametrize("metin,var", [
    ("367 test geçti, PR açıldı.", True),
    ("Tüm testler geçiyor.", True),
    ("all tests pass", True),
    ("Testler geçtikten sonra PR açacağım.", False),
    ("Testleri çalıştırınca tests pass olursa birleştiririm.", False),
    ("Test düzeneği yok.", False),
])
def test_iddia_bulma(metin, var):
    assert bool(kapi.iddialari_bul(metin)) == var


def test_stop_kancasi(depo, capsys):
    payload = {"hook_event_name": "Stop", "cwd": str(depo), "last_assistant_message": "Tüm testler geçti."}
    assert kapi.kanca(payload) == 0
    cikti = json.loads(capsys.readouterr().out)
    assert cikti["decision"] == "block" and "DV6" in cikti["reason"]
    # ikinci tur (stop_hook_active) döngüye girmez
    kapi.kanca({**payload, "stop_hook_active": True})
    assert capsys.readouterr().out == ""
    _test_kaydet(depo)
    capsys.readouterr()
    kapi.kanca(payload)
    assert capsys.readouterr().out == ""


def test_kanca_gecersiz_girdi_izin_verir(monkeypatch, capsys):
    monkeypatch.setattr(sys, "stdin", type("S", (), {"read": staticmethod(lambda: "bozuk{")})())
    assert kapi.main(["kanca"]) == 0
