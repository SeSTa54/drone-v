import math
import json

import numpy as np
import pytest

trimesh = pytest.importorskip("trimesh")

from dronev import yollar
from dronev.fizik import fizik_hesapla
from dronev.mesh import MeshHatasi, mesh_dosyasi, mesh_isle, parametrik_mesh
from dronev.mesh.hat import eksen_matrisi, olcek_bul
from dronev.sdf import paket_yaz
from dronev.sema import MeshKaynagi


def _mk(**k):
    return MeshKaynagi(**({"yol_veya_url": "x.stl", "lisans": "test", "kaynak": "sentetik"} | k))


def _cad_gibi(sase, yaw_derece=0):
    """Parametrik şaseyi 'kötü CAD' gibi boz: mm birimi, Y-up, keyfi orijin, isteğe bağlı yaw."""
    m = parametrik_mesh(sase)
    m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(yaw_derece), (0, 0, 1)))
    m.apply_transform(np.linalg.inv(eksen_matrisi("+y", "+x")))  # ENU -> Y-up
    m.apply_scale(1000.0)
    m.apply_translation((500, -120, 33))
    return m


def test_eksen_matrisi_y_up():
    T = eksen_matrisi("+y", "+x")
    assert np.allclose(T[:3, :3] @ [0, 1, 0], [0, 0, 1])
    assert np.allclose(T[:3, :3] @ [1, 0, 0], [1, 0, 0])
    with pytest.raises(MeshHatasi):
        eksen_matrisi("+x", "+x")


@pytest.mark.parametrize("aciklik,beklenen", [(450.0, 0.001), (0.45, 1.0), (45.0, 0.01), (17.7, 0.0254)])
def test_otomatik_birim(aciklik, beklenen):
    assert olcek_bul(aciklik, 0.45, "otomatik")[0] == beklenen


def test_kotu_cad_duzeltilir(f450, tmp_path):
    yol = tmp_path / "f450.stl"
    _cad_gibi(f450.sase).export(yol)
    r = mesh_isle(yol, _mk(birim="otomatik", yukari_eksen="+y", ileri_eksen="+x"), f450.sase, tmp_path / "o")
    assert r.birim_olcegi == 0.001
    bx, by, bz = r.boyut_m
    assert 0.3 <= max(bx, by) <= 0.5 and bz < min(bx, by)  # rapor §10 kabul ölçütü
    assert r.hardpoint_sapma_m < 0.01
    assert (tmp_path / "o" / "dji_f450.dae").exists()


def test_ileri_yon_otomatik_bulunur(f450, tmp_path):
    """Hardpoint'ler simetrik olmayan bir şasede 90° döndürülmüş CAD geri çevrilir."""
    hp = [h.model_copy(update={"xyz_m": (h.xyz_m[0] * 1.4, h.xyz_m[1], h.xyz_m[2])}) for h in f450.sase.hardpointler]
    sase = f450.sase.model_copy(update={"hardpointler": hp})
    yol = tmp_path / "uzun.stl"
    _cad_gibi(sase, yaw_derece=90).export(yol)
    r = mesh_isle(yol, _mk(birim="mm", yukari_eksen="+y"), sase, tmp_path / "o")
    assert r.yaw_derece in (90, 270)  # 180° simetrik şase: ikisi de geçerli, uyarı verilir
    assert any("belirsiz" in u for u in r.uyarilar)
    assert r.hardpoint_sapma_m < 0.01


def test_kutu_ataleti_analitik(f450, tmp_path):
    """Bilinen kutudan çıkan atalet analitik değerle %1 içinde (rapor §10). K53: kutu karbon yoğunluğunda beyan kütleyi
    verecek kalınlıkta (kütle ölçeği 1), aksi halde hacim ataleti önerilmez."""
    from dronev.mesh.hat import YOGUNLUK
    boyut = (0.45, 0.30, f450.sase.bos_kutle_kg / (YOGUNLUK["karbon"] * 0.45 * 0.30))
    yol = tmp_path / "kutu.stl"
    trimesh.creation.box(extents=boyut).export(yol)
    hp = [h.model_copy(update={"xyz_m": (np.sign(h.xyz_m[0]) * 0.2, np.sign(h.xyz_m[1]) * 0.13, 0.025)})
          for h in f450.sase.hardpointler]
    sase = f450.sase.model_copy(update={"hardpointler": hp})
    r = mesh_isle(yol, _mk(birim="m", ileri_eksen="+x"), sase, tmp_path / "o")
    m = sase.bos_kutle_kg
    x, y, z = boyut
    beklenen = [m * (y * y + z * z) / 12, m * (x * x + z * z) / 12, m * (x * x + y * y) / 12]
    assert np.allclose(np.diag(r.atalet_3x3), beklenen, rtol=0.01)


def test_sadelestirme(f450, tmp_path):
    yol = tmp_path / "yogun.stl"
    m = trimesh.creation.icosphere(subdivisions=6, radius=0.2)  # ~80k üçgen
    m.export(yol)
    r = mesh_isle(yol, _mk(birim="m", ileri_eksen="+x", max_ucgen=2000), f450.sase, tmp_path / "o")
    assert r.ucgen_once > 50000 and r.ucgen_sonra <= 2100


def test_sdf_olcek_carpani(f450, tmp_path):
    """PX4 standard_vtol gibi <scale>0.001</scale> kullanan kaynaklar: çarpan uygulanır, birim m kalır."""
    yol = tmp_path / "olcekli.stl"
    m = parametrik_mesh(f450.sase)
    m.apply_scale(1000)
    m.export(yol)
    r = mesh_isle(yol, _mk(birim="m", ileri_eksen="+x", olcek_carpani=0.001), f450.sase, tmp_path / "o")
    assert 0.3 <= max(r.boyut_m[:2]) <= 0.5


def test_mesh_dosyasi_hatalari(tmp_path):
    with pytest.raises(MeshHatasi, match="yok"):
        mesh_dosyasi("yok.stl", None, tmp_path)
    with pytest.raises(MeshHatasi, match="https"):
        mesh_dosyasi("http://ornek.com/a.stl", None, tmp_path)
    (tmp_path / "a.stl").write_bytes(b"x")
    with pytest.raises(MeshHatasi, match="sha256"):
        mesh_dosyasi("a.stl", "0" * 64, tmp_path)


def test_pakette_mesh_kullanilir(f450, tmp_path):
    """Şase kaydında mesh varsa paket onu işler, SDF görseli mesh'e bağlanır, rapor yazılır."""
    (tmp_path / "veri").mkdir()
    _cad_gibi(f450.sase).export(tmp_path / "veri" / "f450.stl")
    mk = _mk(yol_veya_url="f450.stl", birim="mm", yukari_eksen="+y", ileri_eksen="+x")
    cb = f450.model_copy(update={"sase": f450.sase.model_copy(update={"mesh": mk})})
    hedef = paket_yaz(cb, fizik_hesapla(cb), tmp_path / "c", yollar.SABLONLAR, veri_koku=tmp_path / "veri")
    assert "model://f450_3s/meshes/dji_f450.dae" in (hedef / "model.sdf").read_text()
    rapor = json.loads((hedef / "meshes" / "dji_f450_rapor.json").read_text())
    assert rapor["birim_olcegi"] == 0.001


def test_parametrik_gorsel_varsayilan(f450, tmp_path):
    hedef = paket_yaz(f450, fizik_hesapla(f450), tmp_path, yollar.SABLONLAR)
    assert (hedef / "meshes" / "dji_f450.dae").exists()
    assert "kol_1_gorsel" not in (hedef / "model.sdf").read_text()


def test_ust_plaka_direk_varken_montaj_yuzeyine_oturur(f450, tmp_path):
    """X500 durumu: gövde ortasında motor yüzeyinden yüksek bir direk (GPS) mesh üstünü yanıltmamalı."""
    m = parametrik_mesh(f450.sase)
    direk = trimesh.creation.box(extents=(0.03, 0.03, 0.08))
    direk.apply_translation((0, 0, m.bounds[1][2] + 0.04 - 0.005))
    yol = tmp_path / "direkli.stl"
    trimesh.util.concatenate([m, direk]).export(yol)
    r = mesh_isle(yol, _mk(birim="m", ileri_eksen="+x"), f450.sase, tmp_path / "o")
    assert r.hardpoint_sapma_m < 0.01
    assert any("montaj yüzeyine göre yapıldı" in u for u in r.uyarilar)


def test_ayrik_normalli_kose_birlestirilir():
    """K48: CAD dışa aktarımı gibi her yüzü ayrı köşeli kutu onardan sonra kapalı hacim olur."""
    from dronev.mesh.hat import onar

    m = trimesh.creation.box((0.2, 0.1, 0.05))
    m.unmerge_vertices()
    assert not m.is_watertight
    assert onar(m).is_watertight


def test_sadelestirme_ince_kollari_korur():
    """K48: ince kollu X gövde sadeleştirilince kollar kaybolmaz (eski yöntem F450/X500 kollarını yok ediyordu)."""
    from dronev.mesh.hat import SADELESTIRME_TOLERANSI, onar, sadelestir, yuzey_sapmasi

    parcalar = [trimesh.creation.box((0.12, 0.12, 0.01))]
    for aci in (45, 135):
        kol = trimesh.creation.box((0.45, 0.012, 0.012))
        kol.apply_transform(trimesh.transformations.rotation_matrix(np.radians(aci), (0, 0, 1)))
        parcalar.append(kol)
    m = trimesh.util.concatenate(parcalar)
    for _ in range(4):
        m = m.subdivide()
    m.unmerge_vertices()
    m = onar(m)
    s, sapma = sadelestir(m, 2000)
    assert sapma is not None and len(s.faces) < len(m.faces)
    assert yuzey_sapmasi(m, s) <= SADELESTIRME_TOLERANSI * np.linalg.norm(m.extents)
    assert np.allclose(s.extents, m.extents, rtol=0.02)  # kol uçları yerinde


def test_poz_matrisi_sdf_sirasi():
    """K49: SDF <pose> roll-pitch-yaw sabit eksenler, R = Rz·Ry·Rx; trimesh 'sxyz' Euler ile aynı."""
    from dronev.mesh.hat import _poz_matrisi
    xyz, rpy = (0.1, -0.2, 0.3), (0.3, -0.4, 1.1)
    beklenen = trimesh.transformations.euler_matrix(*rpy, axes="sxyz")
    beklenen[:3, 3] = xyz
    assert np.allclose(_poz_matrisi(xyz, rpy), beklenen)


def test_parcali_mesh_birlestirilir(f450, tmp_path, monkeypatch):
    """K49: parçalar ölçek + pozla yerleştirilip birleştirilir; sha256 zorunlu ve doğrulanır; sonuç önbellekte."""
    from dronev.mesh import kaynak_mesh
    from dronev.mesh.kaynak import _sha256
    from dronev.sema import MeshParcasi

    monkeypatch.setenv("DRONEV_ONBELLEK", str(tmp_path / "onbellek"))
    kol = trimesh.creation.box(extents=(300.0, 20.0, 10.0))  # mm, +X boyunca, merkez 150 mm'de
    kol.apply_translation((150.0, 0, 0))
    kol.export(tmp_path / "kol.stl")
    sha = _sha256(tmp_path / "kol.stl")
    parcalar = [MeshParcasi(yol_veya_url="kol.stl", sha256=sha, olcek=0.001, rpy_rad=(0, 0, np.radians(a)),
                            xyz_m=(0, 0, -0.05)) for a in (45, 135, -135, -45)]
    mk = _mk(yol_veya_url="https://ornek.org/montaj.sdf", birim="m", ileri_eksen="+x", parcalar=parcalar)
    yol = kaynak_mesh(mk, tmp_path)  # montaj URL'si indirilmez
    m = trimesh.load(yol)
    assert len(m.faces) == 4 * len(kol.faces)
    assert np.allclose(m.bounds, [[-0.3 * np.cos(np.pi / 4) - 0.01 * np.cos(np.pi / 4)] * 2 + [-0.055],
                                  [0.3 * np.cos(np.pi / 4) + 0.01 * np.cos(np.pi / 4)] * 2 + [-0.045]], atol=1e-6)
    assert kaynak_mesh(mk, tmp_path) == yol
    with pytest.raises(ValueError):
        MeshParcasi(yol_veya_url="kol.stl", sha256="yok")
    bozuk = mk.model_copy(update={"parcalar": [parcalar[0].model_copy(update={"sha256": "0" * 64})]})
    with pytest.raises(MeshHatasi, match="sha256"):
        kaynak_mesh(bozuk, tmp_path)


def test_kabuk_ataleti_ince_plaka():
    """K50: ince plaka kabuğu analitik plaka ataletini verir; ince halka kabuğu (boru) m·r² eksen ataleti."""
    from dronev.mesh.hat import kabuk_ataleti
    a, b, m = 0.3, 0.2, 0.5
    I, cog = kabuk_ataleti(trimesh.creation.box(extents=(a, b, 1e-5)), m)
    assert np.allclose(np.diag(I), [m * b * b / 12, m * a * a / 12, m * (a * a + b * b) / 12], rtol=1e-3)
    assert np.allclose(cog, 0, atol=1e-9)
    boru = trimesh.creation.cylinder(radius=0.01, height=0.4, sections=256)
    boru.update_faces(np.abs(boru.face_normals[:, 2]) < 0.5)  # yalnız yan yüzey: açık boru (su geçirmez değil)
    I, _ = kabuk_ataleti(boru, m)
    assert I[2, 2] == pytest.approx(m * 0.01 ** 2, rel=1e-3)
    assert I[0, 0] == pytest.approx(m * (0.01 ** 2 / 2 + 0.4 ** 2 / 12), rel=1e-3)


def test_kabuk_ve_parametrik_atalet_raporda(f450, tmp_path):
    """K50: su geçirmez olmayan mesh'te kabuk ve parametrik atalet raporlanır, kayda öneri (atalet_3x3) yazılmaz."""
    yol = tmp_path / "acik.stl"
    m = parametrik_mesh(f450.sase)
    m.update_faces(np.arange(len(m.faces) - 2))
    m.export(yol)
    r = mesh_isle(yol, _mk(birim="m", ileri_eksen="+x"), f450.sase, tmp_path / "o")
    assert r.atalet_3x3 is None and r.atalet_kabuk_3x3 and r.atalet_parametrik_3x3
    I = np.diag(r.atalet_kabuk_3x3)
    assert I[0] + I[1] >= I[2] and min(I) > 1e-6


def test_pervane_mesh_cap_ve_ayna():
    """K51: pervane çapı itki kaydındaki çap; CW pervane CCW'nin aynası, normaller dışa bakar."""
    from dronev.mesh import pervane_mesh
    ccw, cw = pervane_mesh(0.254, "CCW"), pervane_mesh(0.254, "CW")
    assert np.hypot(*ccw.vertices[:, :2].T).max() == pytest.approx(0.127, abs=0.003)
    assert np.allclose(np.sort(cw.vertices[:, 1]), np.sort(-ccw.vertices[:, 1]))
    assert cw.volume > 0 and ccw.volume > 0


def test_carpisma_kutusu_mesh_disinda_kalirsa_uyarir(f450, tmp_path):
    """K51: kutu base_link'e ortalı kalıp mesh aşağı taşarsa (iniş takımı) model zemine gömülür: rapor uyarır."""
    yol = tmp_path / "ayakli.stl"
    m = parametrik_mesh(f450.sase)
    ayak = trimesh.creation.box(extents=(0.02, 0.02, 0.2))
    ayak.apply_translation((0, 0, -0.1))
    trimesh.util.concatenate([m, ayak]).export(yol)
    r = mesh_isle(yol, _mk(birim="m", ileri_eksen="+x"), f450.sase, tmp_path / "o")
    assert any("kapsamıyor" in u for u in r.uyarilar)
    s = f450.sase.model_copy(update={"carpisma_kutusu_m": r.carpisma_kutusu_m, "carpisma_merkezi_m": r.carpisma_merkezi_m})
    assert not any("kapsamıyor" in u for u in mesh_isle(yol, _mk(birim="m", ileri_eksen="+x"), s, tmp_path / "p").uyarilar)


def test_parca_renkleri_korunur(f450, tmp_path):
    """K52: kaynak dosyadaki parça malzeme renkleri işlenmiş DAE'ye ayrı malzemeler olarak taşınır; adı karbon fiber
    olan parça (dokusu gelmeyen beyaz) koyu griye çevrilir; renksiz kaynak renksiz kalır."""
    from trimesh.exchange.dae import export_collada
    from trimesh.visual.material import PBRMaterial
    govde = parametrik_mesh(f450.sase)
    govde.visual = trimesh.visual.TextureVisuals(material=PBRMaterial(baseColorFactor=[255] * 4))
    sari = trimesh.creation.box(extents=(0.05, 0.05, 0.02))
    sari.apply_translation((0, 0, -0.03))
    sari.visual = trimesh.visual.TextureVisuals(material=PBRMaterial(name="Tutucu", baseColorFactor=[244, 244, 0, 255]))
    (tmp_path / "renkli.dae").write_bytes(export_collada([govde, sari]))
    r = mesh_isle(tmp_path / "renkli.dae", _mk(birim="m", ileri_eksen="+x"), f450.sase, tmp_path / "o")
    assert r.renkli
    renkler = {tuple(g.visual.material.main_color[:3])
               for g in trimesh.load(tmp_path / "o" / "dji_f450.dae", force="scene").geometry.values()}
    assert (244, 244, 0) in renkler and len(renkler) == 2
    from dronev.mesh.hat import KARBON_RENK, _parca_rengi
    assert tuple(_parca_rengi("CarbonFiber-mesh", govde)) == KARBON_RENK  # PX4 x500 parça adı
    govde.visual = trimesh.visual.ColorVisuals(govde)
    govde.export(tmp_path / "duz.stl")
    assert not mesh_isle(tmp_path / "duz.stl", _mk(birim="m", ileri_eksen="+x"), f450.sase, tmp_path / "p").renkli


def test_hacim_ataleti_malzeme_ve_olcek(f450, tmp_path):
    """K53: parça adından malzeme; kapalı gövdeler yoğunlukla tartılır, toplam beyan kütleye ölçeklenir; aviyonik
    (FMU) hariç; kütle tutmazsa öneri yapılmaz."""
    from trimesh.exchange.dae import export_collada  # noqa: F401  (pycollada kurulu olmalı)
    from dronev.mesh.hat import YOGUNLUK, hacim_ataleti, malzeme_sinifi
    assert [malzeme_sinifi(a) for a in ("CarbonFiber-mesh", "Metal-mesh", "LandingFoam-mesh", "FMUK66-mesh",
                                        "RailsRubber-mesh", "LandingPlastic-mesh", "top_board")] == [
        "karbon", "aluminyum", "kopuk", "haric", "kaucuk", "plastik", "karbon"]
    plaka = trimesh.creation.box(extents=(0.2, 0.2, 0.004))
    kol = trimesh.creation.box(extents=(0.02, 0.02, 0.2))
    kol.apply_translation((0, 0, -0.1))
    fmu = trimesh.creation.box(extents=(0.05, 0.05, 0.05))
    h = hacim_ataleti([(plaka, "karbon"), (kol, "aluminyum"), (fmu, "haric")], 1.0)
    m_p, m_k = YOGUNLUK["karbon"] * plaka.volume, YOGUNLUK["aluminyum"] * kol.volume
    assert h["kutle_hesap_kg"] == pytest.approx(m_p + m_k) and h["kapali_oran"] == 1.0
    assert h["olcek"] == pytest.approx(1.0 / (m_p + m_k))
    assert h["cog"][2] == pytest.approx(-0.1 * m_k / (m_p + m_k))
    I = np.diag(h["atalet"])
    assert I[0] + I[1] >= I[2] and h["atalet"].sum() == pytest.approx(np.trace(h["atalet"]), abs=1e-9)


def test_scad_polyhedron_okunur(tmp_path):
    """K55: OpenSCAD polyhedron dışa aktarımı (saat yönü yüzler, dörtgen yüz) OpenSCAD kurulmadan kapalı mesh olur."""
    from dronev.mesh.hat import yukle
    k = trimesh.creation.box(extents=(2.0, 3.0, 4.0))
    yuzler = [list(map(int, f[::-1])) for f in k.faces]  # OpenSCAD sarımı
    (tmp_path / "kutu.scad").write_text(
        f"polyhedron(\n  points = {k.vertices.tolist()},\n  faces = {yuzler},\n  convexity = 10\n);\n")
    m = yukle(tmp_path / "kutu.scad")
    assert m.is_watertight and m.volume == pytest.approx(24.0)
    (tmp_path / "iki.scad").write_text("polyhedron(points=[], faces=[]); polyhedron(points=[], faces=[]);")
    with pytest.raises(MeshHatasi, match="tek polyhedron"):
        yukle(tmp_path / "iki.scad")


def test_parametrik_inis_takimi_zemine_iner(tmp_path):
    """K57: parametrik görselde gövde havada durmasın: kızak çarpışma kutusunun tabanına iner, altına geçmez."""
    from dronev.sema.katalog import Katalog
    from dronev.mesh import inis_takimi_mesh, parametrik_yaz

    k = Katalog.yukle(yollar.VERI)
    denenen = 0
    for sase in k._sase.values():
        if sase.mesh is not None:
            continue
        cz = (sase.carpisma_merkezi_m or (0.0, 0.0, 0.0))[2]
        zemin = cz - sase.carpisma_kutusu_m[2] / 2
        ayak = inis_takimi_mesh(sase)
        if -sase.govde_kutu_m[2] / 2 - zemin < 0.01:
            assert ayak is None
            continue
        denenen += 1
        assert ayak.bounds[0][2] == pytest.approx(zemin, abs=1e-6)
        assert abs(ayak.bounds[0][0]) <= sase.carpisma_kutusu_m[0] / 2 + 1e-9
        yol = parametrik_yaz(sase, tmp_path / sase.id)
        assert yol.stat().st_size > 0
    assert denenen >= 10


def test_step_montaj_kutle_ozellikleri():
    """K60: STEP montajından parça adları, malzeme, hacim ve toplam atalet; analitik değerlerle karşılaştırma.
    Örnek montaj: araclar/step_ornek_uret.py (2 karbon plaka 140×140×2 mm, 4 içi boş Ø16/14 mm × 230 mm boru, 4 motor)."""
    pytest.importorskip("cascadio")
    import math

    from dronev.mesh.hat import YOGUNLUK, parca_kutle_ozellikleri

    r = parca_kutle_ozellikleri(yollar.DEPO_KOKU / "tests" / "veri" / "quad_step_ornek.step")
    p = {x["ad"]: x for x in r["parcalar"]}
    assert len(p) == 10 and all(x["kapali"] for x in p.values())
    assert p["top_plate_carbon"]["malzeme"] == "karbon" and p["motor_1"]["malzeme"] == "haric"
    V_boru = math.pi / 4 * (0.016 ** 2 - 0.014 ** 2) * 0.230
    assert p["arm_tube_carbon_1"]["hacim_m3"] == pytest.approx(V_boru, rel=5e-3)   # içi boş: dolu boru 4.3 kat olurdu
    assert p["top_plate_carbon"]["hacim_m3"] == pytest.approx(0.14 * 0.14 * 0.002, rel=1e-3)
    rho = YOGUNLUK["karbon"]
    m_p, m_b = rho * 0.14 * 0.14 * 0.002, rho * V_boru
    t = r["toplam"]
    assert t["kutle_hesap_kg"] == pytest.approx(2 * m_p + 4 * m_b, rel=5e-3)
    d = 0.040 + 0.115
    Izz = 2 * m_p * (2 * 0.14 ** 2) / 12 + 4 * m_b * ((0.008 ** 2 + 0.007 ** 2) / 4 + 0.23 ** 2 / 12 + d ** 2)
    assert t["atalet_3x3"][2][2] == pytest.approx(Izz, rel=5e-3)
    assert t["atalet_3x3"][0][0] == pytest.approx(t["atalet_3x3"][1][1], rel=1e-6)
    olcekli = parca_kutle_ozellikleri(yollar.DEPO_KOKU / "tests" / "veri" / "quad_step_ornek.step", 0.25)["toplam"]
    assert olcekli["atalet_3x3"][2][2] == pytest.approx(t["atalet_3x3"][2][2] * 0.25 / t["kutle_hesap_kg"], rel=1e-9)


def test_malzeme_adi_sozcuk_sinirlari():
    from dronev.mesh.hat import malzeme_sinifi
    assert malzeme_sinifi("top_plate_carbon") == "karbon"      # "plate" içindeki "pla" PLA değil
    assert malzeme_sinifi("TopPlate_CF2") == "karbon"
    assert malzeme_sinifi("pla_holder") == "plastik"
    assert malzeme_sinifi("aluminum_mount") == "aluminyum"
    assert malzeme_sinifi("FMUK66-mesh") == "haric"


def test_cli_kutle_ozellikleri(capsys):
    pytest.importorskip("cascadio")
    from dronev.cli import main
    main(["kutle-ozellikleri", str(yollar.DEPO_KOKU / "tests" / "veri" / "quad_step_ornek.step"), "--kutle", "0.25"])
    cikti = capsys.readouterr().out
    assert "arm_tube_carbon_1" in cikti and "0.25 kg'a ölçekli" in cikti


def test_standart_parca_adlari():
    """K60 ek: üretici STEP'lerindeki vida/somun kodları, motor KV kodu, konektörler ve pinyin adlar."""
    from dronev.mesh.hat import malzeme_sinifi
    beklenen = {"DJ-2216-KV880": "haric", "GB70-M3-10": "celik", "M3-8-PAN": "celik", "ZSLM-M3": "celik",
                "LM-M3-NILONG": "plastik", "JIAO-EVA": "kopuk", "HUAN-GUIJIAO": "kaucuk", "PCB-PM06": "haric",
                "X500-TAO-XT60": "haric", "BAN-DJ-DIAN-F2": "haric", "TOP-PLATE": "karbon",
                "HMX5V-GUAN-DINGWEI": "karbon", "CARBON-FIBER-TUBE-1": "karbon"}
    assert {a: malzeme_sinifi(a) for a in beklenen} == beklenen


def test_kutle_ozellikleri_eksen_cevirme():
    pytest.importorskip("cascadio")
    from dronev.mesh.hat import parca_kutle_ozellikleri
    yol = yollar.DEPO_KOKU / "tests" / "veri" / "quad_step_ornek.step"
    z = parca_kutle_ozellikleri(yol)["toplam"]["atalet_3x3"]
    y = parca_kutle_ozellikleri(yol, yukari="+y", ileri="+x")["toplam"]["atalet_3x3"]
    assert y[2][2] == pytest.approx(z[1][1], rel=1e-9) and y[1][1] == pytest.approx(z[2][2], rel=1e-9)
    assert parca_kutle_ozellikleri(yol, yukari="otomatik")["eksen"]["yukari"] == "+z"


def test_motor_noktalari_sentetik_quad():
    """K61: parametrik gövdede kol uçları ve motor yuvaları bulunur (kollar uca kadar düz: yuva kol ucunda)."""
    from dronev.mesh import parametrik_mesh
    from dronev.mesh.motor_tespit import kayitla_karsilastir, motor_noktalari
    from dronev.sema.katalog import Katalog
    k = Katalog.yukle(yollar.VERI)
    for sid in ("dji_f450", "tarot_680pro", "dji_s1000"):
        s = k.sase(sid)
        n = motor_noktalari(parametrik_mesh(s))
        assert len(n) == len(s.hardpointler), sid
        # parametrik kol hardpoint'te biter: yuva merkezi uç penceresinin ortasına düşer (≤ 3 cm içeride)
        assert max(kayitla_karsilastir(n, s.hardpointler)) < 0.035, sid


def test_mesh_raporu_motor_tespiti(tmp_path):
    """K61: mesh raporu motor yuvalarını bulur ve kayıtla karşılaştırır (sentetik STEP montajı, motor parçalı)."""
    pytest.importorskip("cascadio")
    import trimesh
    from dronev.mesh.motor_tespit import motor_noktalari
    sahne = trimesh.load(str(yollar.DEPO_KOKU / "tests" / "veri" / "quad_step_ornek.step"), force="scene")
    m = sahne.to_geometry()
    n = motor_noktalari(m)
    assert len(n) == 4
    # motor gövdesinin üst yüzü (z 28 mm) yuva olarak bulunur; merkez kol ekseninde, uca 14 mm içeride
    r = (0.040 + 0.230 - 0.014)
    for t in n:
        assert np.hypot(*t.xyz_m[:2]) == pytest.approx(r, abs=0.002)
        assert t.xyz_m[2] == pytest.approx(0.028, abs=0.001)


def test_konveks_ayristirma_l_parca():
    """K62: konkav (L biçimli) gövde birden çok konveks parçaya ayrılır; parçalar gövdeyi kapsar, hacim kutudan küçük."""
    pytest.importorskip("coacd")
    import trimesh
    from dronev.mesh.hat import konveks_ayristir
    a = trimesh.creation.box((0.30, 0.04, 0.02))
    b = trimesh.creation.box((0.04, 0.30, 0.02))
    b.apply_translation((0.13, 0.13, 0))
    m = trimesh.boolean.union([a, b]) if trimesh.boolean.engines_available else trimesh.util.concatenate([a, b])
    hulls = konveks_ayristir(m, 8)
    assert 2 <= len(hulls) <= 8 and all(h.is_convex for h in hulls)
    u = trimesh.util.concatenate(hulls)
    assert np.allclose(u.bounds, m.bounds, atol=0.01)
    assert sum(h.volume for h in hulls) < 0.5 * np.prod(m.extents)
    # tekrarlanabilir
    assert [round(h.volume, 9) for h in konveks_ayristir(m, 8)] == [round(h.volume, 9) for h in hulls]


def test_konveks_kapsama_olcusu():
    import trimesh
    from dronev.mesh.hat import konveks_kapsama
    m = trimesh.creation.box((0.2, 0.2, 0.02))
    assert konveks_kapsama(m, [m.convex_hull]) == 1.0
    yarim = trimesh.creation.box((0.1, 0.2, 0.02))
    yarim.apply_translation((-0.05, 0, 0))
    assert 0.4 < konveks_kapsama(m, [yarim]) < 0.65

def test_dolu_boru_ic_boslugu_analitik():
    """K63: dolu çizilmiş boruya et kalınlığı verilince kütle ve atalet içi boş boruyla aynı (analitik)."""
    import math

    import trimesh
    from dronev.mesh.hat import YOGUNLUK, boru_ic_boslugu, hacim_ataleti
    Ro, t, L = 0.008, 0.001, 0.23
    dolu = trimesh.creation.cylinder(radius=Ro, height=L, sections=128)
    T = trimesh.transformations.rotation_matrix(math.radians(60), (1, 1, 0))
    T[:3, 3] = (0.1, 0.05, 0.02)
    dolu.apply_transform(T)
    ic = boru_ic_boslugu(dolu, t)
    assert ic is not None
    h = hacim_ataleti([(dolu, "karbon"), (ic, "karbon", -1.0)], 1.0)
    Ri = Ro - t
    m = YOGUNLUK["karbon"] * math.pi * (Ro ** 2 - Ri ** 2) * L
    assert h["kutle_hesap_kg"] == pytest.approx(m, rel=2e-3)
    I = np.asarray(h["atalet"]) / h["olcek"]                      # ölçeksiz
    R = T[:3, :3]
    I_yerel = R.T @ I @ R                                         # silindir ekseni yerel z
    assert I_yerel[2, 2] == pytest.approx(m * (Ro ** 2 + Ri ** 2) / 2, rel=5e-3)
    assert I_yerel[0, 0] == pytest.approx(m * (3 * (Ro ** 2 + Ri ** 2) + L ** 2) / 12, rel=5e-3)
    assert h["kapali_oran"] == 1.0
    # kısa gövde (kelepçe) boru sayılmaz
    assert boru_ic_boslugu(trimesh.creation.cylinder(radius=0.01, height=0.03), 0.001) is None


def test_boru_et_kaynaksiz_reddedilir():
    from pydantic import ValidationError

    from dronev.sema.parcalar import MeshParcasi
    with pytest.raises(ValidationError, match="boru_et_kaynagi"):
        MeshParcasi(yol_veya_url="a.dae", sha256="0" * 64, boru_et_m=0.001)
    assert MeshParcasi(yol_veya_url="a.dae", sha256="0" * 64, boru_et_m=0.001, boru_et_kaynagi="elle ölçüm").boru_et_m


def test_zemine_degen_parcalar_ortak_tabanli_kutu():
    """K62 ek: zemine değen konveks parçalar ortak taban düzleminde kutu olur; diğerleri mesh kalır."""
    import trimesh
    from dronev.mesh.hat import zemin_temasini_kutula
    ayak1 = trimesh.creation.box((0.02, 0.02, 0.1)); ayak1.apply_translation((0.1, 0, -0.15))     # alt -0.200
    ayak2 = trimesh.creation.box((0.02, 0.02, 0.1)); ayak2.apply_translation((-0.1, 0, -0.147))   # alt -0.197
    govde = trimesh.creation.box((0.2, 0.2, 0.04))
    c = zemin_temasini_kutula([ayak1, ayak2, govde])
    # K66: ayakların alt 2 cm'si kutu, üstü kesilmiş konveks mesh
    assert [x["tur"] for x in c] == ["mesh", "kutu", "mesh", "kutu", "mesh"]
    for k in (c[1], c[3]):
        assert k["merkez"][2] - k["boyut"][2] / 2 == pytest.approx(-0.200)
        assert k["merkez"][2] + k["boyut"][2] / 2 == pytest.approx(-0.180)
        assert k["boyut"][:2] == pytest.approx([0.02, 0.02], abs=1e-6)
    assert c[0]["hull"].bounds[0][2] == pytest.approx(-0.180, abs=1e-6)
    assert c[0]["hull"].is_volume and c[0]["hull"].volume == pytest.approx(0.02 * 0.02 * 0.08, rel=1e-3)


def test_zemin_egri_ayak_kutusu_yalniz_alt_dilim():
    """K66: eğik ayakta kutu yalnız alt dilimin kesitini sarar (bütün parçanın sınır kutusunu değil)."""
    import trimesh
    from dronev.mesh.hat import zemin_temasini_kutula
    ayak = trimesh.creation.box((0.02, 0.02, 0.2))
    ayak.apply_transform(trimesh.transformations.rotation_matrix(np.radians(30), (0, 1, 0)))
    c = zemin_temasini_kutula([ayak])
    kutu = next(x for x in c if x["tur"] == "kutu")
    assert kutu["boyut"][0] < 0.06 < ayak.extents[0]


def test_cad_taslagi_uctan_uca(tmp_path):
    """K64: STEP montajından şase taslağı → katalog → fizik → Gazebo paketi."""
    pytest.importorskip("cascadio")
    import shutil

    from dronev.cli import main
    from dronev.mesh.cad_taslak import cad_taslagi
    step = yollar.DEPO_KOKU / "tests" / "veri" / "quad_step_ornek.step"
    s, _ = cad_taslagi(step, "ornek_quad", "Örnek quad", lisans="MIT", kaynak="test", bos_kutle_kg=0.25)
    assert s["frame_duzeni"] == "quad_x" and len(s["hardpointler"]) == 4
    assert {h["yon"] for h in s["hardpointler"]} == {"CW", "CCW"}
    assert s["koken"]["bos_kutle_kg"] == "beyan" and s["koken"]["hardpointler"] == "hesap"
    assert s["govde_kutu_m"] == pytest.approx([0.14, 0.14, 0.032], abs=1e-3)
    assert s["atalet_3x3"] is not None and s["kol_kutle_orani"] == pytest.approx(0.356, abs=0.01)
    # K64 ek: adlandırılmış motor parçaları esas; eksen r = 0.256 m; orijin plaka orta düzlemi, z = motor tepesi
    for h in s["hardpointler"]:
        assert abs(abs(h["xyz_m"][0]) - abs(h["xyz_m"][1])) < 1e-3
        assert math.hypot(h["xyz_m"][0], h["xyz_m"][1]) == pytest.approx(0.256, abs=2e-3)
        assert h["xyz_m"][2] == pytest.approx(0.028, abs=1e-3)
    veri = tmp_path / "veri"
    shutil.copytree(yollar.VERI, veri)
    main(["cad-taslak", str(step), "--id", "ornek_quad", "--ad", "Örnek quad", "--lisans", "MIT", "--kaynak", "test",
          "--kutle", "0.25", "--veri", str(veri), "--yaz"])
    main(["olustur", "ornek_quad", "--veri", str(veri), "--cikti", str(tmp_path / "c"), "--build-dizini",
          str(tmp_path / "b")])
    paket = next((tmp_path / "c").iterdir())
    assert (paket / "model.sdf").exists() and list((paket / "meshes").glob("ornek_quad_carpisma*"))


def test_cad_taslagi_govde_inis_takimi_haric(tmp_path):
    """K64 ek: gövde kutusu ve orijin yalnız gövde plakalarından; iniş takımı ve GPS direği dışarıda kalır, çarpışma
    kutusu hepsini kapsar, hardpoint z hattın montaj yüzeyi (motor tepesi) tanımıyla aynı."""
    trimesh = pytest.importorskip("trimesh")
    from dronev.mesh.cad_taslak import cad_taslagi
    s = trimesh.Scene()

    def ekle(ad, g):
        s.add_geometry(g, node_name=ad, geom_name=ad)
    for i, z in enumerate((0.0, 0.03)):
        ekle(f"carbon_plate_{i}", trimesh.creation.box((0.14, 0.14, 0.002)).apply_translation((0, 0, z)))
    for i in range(4):
        a = math.radians(45 + 90 * i)
        kol = trimesh.creation.box((0.22, 0.016, 0.016))
        kol.apply_transform(trimesh.transformations.rotation_matrix(a, (0, 0, 1)))
        kol.apply_translation((0.15 * math.cos(a), 0.15 * math.sin(a), 0.015))
        ekle(f"carbon_arm_{i}", kol)
        ekle(f"motor_{i}", trimesh.creation.cylinder(0.014, 0.02).apply_translation(
            (0.256 * math.cos(a), 0.256 * math.sin(a), 0.033)))
    for i, y in enumerate((-0.05, 0.05)):
        ekle(f"landing_leg_{i}", trimesh.creation.box((0.01, 0.01, 0.18)).apply_translation((0, y, -0.09)))
    ekle("gps_mast", trimesh.creation.cylinder(0.004, 0.08).apply_translation((0, 0, 0.07)))
    yol = tmp_path / "ig.glb"
    s.export(str(yol))
    sase, notlar = cad_taslagi(yol, "ig", "IG", lisans="MIT", kaynak="test", bos_kutle_kg=0.4)
    assert sase["govde_kutu_m"] == pytest.approx([0.14, 0.14, 0.032], abs=1e-3)
    assert sase["batarya_montaj"]["xyz_m"][2] == pytest.approx(-0.016, abs=1e-3)
    assert sase["otopilot_montaj"]["xyz_m"][2] == pytest.approx(0.016, abs=1e-3)
    # motor tepesi: 0.033 + 0.01 − plaka ortası 0.015
    assert all(h["xyz_m"][2] == pytest.approx(0.028, abs=1e-3) for h in sase["hardpointler"])
    k, m = np.asarray(sase["carpisma_kutusu_m"]), np.asarray(sase["carpisma_merkezi_m"])
    assert m[2] - k[2] / 2 == pytest.approx(-0.195, abs=1e-3)      # bacak altı (−0.18 − 0.015)
    assert any("plaka" in n for n in notlar)
    assert sase["mesh"]["motor_dahil"] is True


def test_brep_kesin_hacim_capraz_kontrol(capsys):
    """K71: B-rep hacmi analitik değere eşit (1e-9), üçgenlenmiş ağ %0.1 içinde ve hep küçük; 10 katı eşleşir."""
    pytest.importorskip("OCP")
    pytest.importorskip("cascadio")
    from dronev.cli import main
    from dronev.mesh.brep import brep_karsilastir
    step = yollar.DEPO_KOKU / "tests" / "veri" / "quad_step_ornek.step"
    analitik = 2 * 0.14 ** 2 * 0.002 + 4 * math.pi * (0.008 ** 2 - 0.007 ** 2) * 0.23 + 4 * math.pi * 0.014 ** 2 * 0.02
    r = brep_karsilastir(step)
    assert r["brep_hacim_m3"] == pytest.approx(analitik, rel=1e-9)
    assert r["eslesen"] == r["brep_kati"] == 10 and r["eslesmeyen_brep"] == 0
    assert -1e-3 < r["toplam_goreli_fark"] < 0          # kavisli yüzey üçgenlemesi hacmi küçültür
    main(["kutle-ozellikleri", str(step), "--brep"])
    assert "B-rep kontrolü" in capsys.readouterr().out


def test_cad_taslagi_tek_parca_mesh(tmp_path):
    """K75: tek geometrili mesh bağlı bileşenlerine ayrılır; plakalar bulunur, kapalı yüzey azsa kol oranı tahmin."""
    trimesh = pytest.importorskip("trimesh")
    from dronev.mesh.cad_taslak import cad_taslagi
    parcalar = [trimesh.creation.box((0.14, 0.14, 0.002)).apply_translation((0, 0, z)) for z in (0.0, 0.03)]
    for i in range(4):
        a = math.radians(45 + 90 * i)
        kol = trimesh.creation.box((0.22, 0.016, 0.016))
        kol.apply_transform(trimesh.transformations.rotation_matrix(a, (0, 0, 1)))
        kol.apply_translation((0.15 * math.cos(a), 0.15 * math.sin(a), 0.015))
        parcalar.append(kol)
    tek = trimesh.util.concatenate(parcalar)
    s = trimesh.Scene()
    s.add_geometry(tek, node_name="frame", geom_name="frame")
    s.export(str(tmp_path / "tek.glb"))
    sase, notlar = cad_taslagi(tmp_path / "tek.glb", "tek", "Tek", lisans="MIT", kaynak="test", bos_kutle_kg=0.3)
    assert sase["govde_kutu_m"] == pytest.approx([0.14, 0.14, 0.032], abs=1e-3)
    assert any("plaka" in n for n in notlar) and sase["frame_duzeni"] == "quad_x"


def test_cad_capraz_parcali_katalog(f450, tmp_path, monkeypatch):
    """K76: parçalı kayıt montaj pozlarıyla sahneye dizilir, taslak kayıtla karşılaştırılır; yarıçap kayınca düşer."""
    from dronev.mesh.cad_capraz import capraz_denetim
    from dronev.mesh.kaynak import _sha256
    from dronev.sema import MeshParcasi

    monkeypatch.setenv("DRONEV_ONBELLEK", str(tmp_path / "onbellek"))
    dosyalar = {"carbon_plate": trimesh.creation.box((0.14, 0.14, 0.002)),
                "carbon_arm": trimesh.creation.box((0.22, 0.016, 0.016)).apply_translation((0.15, 0, 0)),
                "motor": trimesh.creation.cylinder(0.014, 0.02)}
    sha = {}
    for ad, m in dosyalar.items():
        m.export(tmp_path / f"{ad}.stl")
        sha[ad] = _sha256(tmp_path / f"{ad}.stl")
    P = [MeshParcasi(yol_veya_url=f"{a}.stl", sha256=sha[a], xyz_m=(0, 0, z)) for a, z in
         (("carbon_plate", 0.0), ("carbon_plate", 0.03))]
    for i in range(4):
        a = math.radians(45 + 90 * i)
        P.append(MeshParcasi(yol_veya_url="carbon_arm.stl", sha256=sha["carbon_arm"], xyz_m=(0, 0, 0.015),
                             rpy_rad=(0, 0, a)))
        P.append(MeshParcasi(yol_veya_url="motor.stl", sha256=sha["motor"],
                             xyz_m=(0.256 * math.cos(a), 0.256 * math.sin(a), 0.033)))
    s = f450.sase
    hp = [h.model_copy(update={"xyz_m": (np.sign(h.xyz_m[0]) * 0.181, np.sign(h.xyz_m[1]) * 0.181, 0.028)})
          for h in s.hardpointler]
    s = s.model_copy(update={"mesh": _mk(birim="m", ileri_eksen="+x", parcalar=P), "hardpointler": hp})
    r = capraz_denetim(s, tmp_path)
    assert r["gecti"] and r["duzen_taslak"] == "quad_x"
    assert abs(r["r_fark_mm"]) < 1.0 and abs(r["hardpoint_z_fark_mm"]) < 1.0
    kayik = s.model_copy(update={"hardpointler": [h.model_copy(update={"xyz_m": (h.xyz_m[0] * 1.1, h.xyz_m[1] * 1.1,
                                                                                  h.xyz_m[2])}) for h in hp]})
    assert not capraz_denetim(kayik, tmp_path)["gecti"]


def test_pervane_ust_siniri_ve_beyan(tmp_path):
    """K77: beyan yokken pervane sınırı komşu mesafe − 15 mm (hexa F550 beyan 10" ile tutarlı); beyan verilirse o."""
    from dronev.cli import _veriye_gore
    from dronev.mesh.cad_taslak import cad_taslagi
    from dronev.sabitler import pervane_ust_siniri_inc
    assert pervane_ust_siniri_inc(0.2735) == 10.0           # DJI F550 kayıt: 6 motor, r = komşu mesafe
    assert pervane_ust_siniri_inc(0.3194) == 11.5           # F450: yalnız üst sınır, beyan 10"
    parcalar = [trimesh.creation.box((0.14, 0.14, 0.002)).apply_translation((0, 0, z)) for z in (0.0, 0.03)]
    for i in range(4):
        a = math.radians(45 + 90 * i)
        kol = trimesh.creation.box((0.22, 0.016, 0.016))
        kol.apply_transform(trimesh.transformations.rotation_matrix(a, (0, 0, 1)))
        kol.apply_translation((0.15 * math.cos(a), 0.15 * math.sin(a), 0.015))
        parcalar.append(kol)
    s = trimesh.Scene()
    for i, p in enumerate(parcalar):
        s.add_geometry(p, node_name=f"carbon_{i}", geom_name=f"carbon_{i}")
    s.export(str(tmp_path / "q.glb"))
    t, notlar = cad_taslagi(tmp_path / "q.glb", "q", "Q", lisans="MIT", kaynak="test", bos_kutle_kg=0.3)
    assert t["koken"]["max_pervane_inc"] == "tahmin" and any("pervane tahmini" in n for n in notlar)
    t, _ = cad_taslagi(tmp_path / "q.glb", "q", "Q", lisans="MIT", kaynak="test", bos_kutle_kg=0.3, max_pervane_inc=9)
    assert t["max_pervane_inc"] == 9 and t["koken"]["max_pervane_inc"] == "beyan"
    (tmp_path / "veri" / "cad").mkdir(parents=True)
    assert _veriye_gore(tmp_path / "veri" / "cad" / "q.glb", tmp_path / "veri") == "cad/q.glb"
    assert _veriye_gore(tmp_path / "q.glb", tmp_path / "veri") == str((tmp_path / "q.glb").resolve())


def test_hizalama_motor_yuvasi_yuzeyine(f450, tmp_path):
    """K80: hardpoint yanındaki küçük çıkıntı (vida başı) hizalamayı bozmaz; yuva yüzeyi hardpoint z'sine oturur."""
    from dronev.mesh.hat import yuva_yuksekligi
    parcalar = [trimesh.creation.box((0.14, 0.14, 0.002)).apply_translation((0, 0, z)) for z in (0.0, 0.03)]
    for i in range(4):
        a = math.radians(45 + 90 * i)
        c, s_ = math.cos(a), math.sin(a)
        kol = trimesh.creation.box((0.22, 0.016, 0.016))
        kol.apply_transform(trimesh.transformations.rotation_matrix(a, (0, 0, 1)))
        kol.apply_translation((0.15 * c, 0.15 * s_, 0.015))
        yuva = trimesh.creation.cylinder(0.02, 0.006).apply_translation((0.256 * c, 0.256 * s_, 0.026))
        vida = trimesh.creation.cylinder(0.0025, 0.006).apply_translation((0.243 * c, 0.243 * s_, 0.032))
        parcalar += [kol, yuva, vida]
    yol = tmp_path / "vidali.stl"
    trimesh.util.concatenate(parcalar).export(yol)
    hp = [h.model_copy(update={"xyz_m": (np.sign(h.xyz_m[0]) * 0.181, np.sign(h.xyz_m[1]) * 0.181, 0.028)})
          for h in f450.sase.hardpointler]
    sase = f450.sase.model_copy(update={"hardpointler": hp, "mesh": None})
    r = mesh_isle(yol, _mk(birim="m", ileri_eksen="+x"), sase, tmp_path / "o")
    cikti = trimesh.load(tmp_path / "o" / r.gorsel_dosya, force="mesh")
    assert yuva_yuksekligi(cikti, sase) == pytest.approx(0.028, abs=1e-3)
    assert cikti.bounds[1][2] == pytest.approx(0.034, abs=1e-3)      # vida başı yuvanın 6 mm üstünde kalır
