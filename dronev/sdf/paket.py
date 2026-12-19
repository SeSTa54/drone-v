"""Gazebo paket çıktısı (doküman Aşama 5)."""

import hashlib
import json
import os
import shutil
from pathlib import Path

from .. import __version__, yollar
from ..hatalar import SdfHatasi
from ..sema import CozulmusBuild, FizikSonucu
from .dogrula import sdf_dogrula
from .sablon import baglam, ortam

ORTAK = {"model.sdf": "model.sdf.j2", "model.config": "model.config.j2"}
DOSYALAR = {
    "px4": ORTAK,  # airframe dosyası ayrıca yazılır (adı id'ye bağlı)
    "ardupilot": ORTAK | {"dunya.sdf": "dunya.sdf.j2", "ardupilot.parm": "ardupilot.parm.j2"},
}


MANIFEST = "dronev_manifest.json"


def _sha256(yol: Path) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for parca in iter(lambda: f.read(1 << 20), b""):
            h.update(parca)
    return h.hexdigest()


def _kayit_ozeti(model) -> str:
    """Girdi kaydının kanonik JSON özeti (anahtar sırası sabit, ASCII dışı korunur)."""
    metin = json.dumps(model.model_dump(mode="json"), ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(metin.encode("utf-8")).hexdigest()


def paket_revizyonu(dosyalar: list[dict]) -> str:
    """K70: içerik revizyonu: (yol, sha256) listesinin özeti, ilk 16 hane. Aynı içerik aynı revizyon (idempotent)."""
    metin = "\n".join(f"{d['yol']} {d['sha256']}" for d in sorted(dosyalar, key=lambda d: d["yol"]))
    return hashlib.sha256(metin.encode("utf-8")).hexdigest()[:16]


def itki_rapor_ozeti(itki_id: str, veri_koku: Path) -> dict | None:
    """K70: itki kaydının ham tablosu varsa CAD-to-SIM raporunun kullanım durumları ve bulgu kodları (K69).
    Araç katmanı bu sayede aktarımın (gazebo_mapping) hangi kanıtla yapıldığını pakette taşır."""
    from ..itki_rapor import ham_raporu

    ham = Path(veri_koku) / "ham" / f"{itki_id}.json"
    if not ham.is_file():
        return None
    r = ham_raporu(ham)
    return {"input_sha256": r["input_sha256"], "status_by_use": r["status_by_use"],
            "bulgular": sorted({b["code"] for b in r["issues"]})}


def manifest_olustur(dizin: Path, cb: CozulmusBuild, veri_koku: Path | None = None) -> dict:
    """K39: paket içindeki her dosyanın sha256'sı ve girdi kayıtlarının özetleri. Manifest kendisini listelemez.
    K70 (CAD-to-SIM manifest karşılığı): içerik revizyonu, politika revizyonu, yayın durumu (her zaman local_only:
    dış yayın kararı kullanıcınındır) ve itki raporu özeti."""
    dosyalar = []
    for yol in sorted(p for p in dizin.rglob("*") if p.is_file() and p.name != MANIFEST):
        dosyalar.append({"yol": yol.relative_to(dizin).as_posix(), "sha256": _sha256(yol),
                         "boyut_bayt": yol.stat().st_size})
    return {
        "manifest_surumu": "1", "dronev_surumu": __version__, "model_adi": cb.build.model_adi,
        "revizyon": paket_revizyonu(dosyalar), "politika_revizyonu": f"dronev-{__version__}",
        "yayin_durumu": "local_only",
        "itki_raporu": itki_rapor_ozeti(cb.itki.id, veri_koku or yollar.VERI),
        "airframe_id_otomatik": cb.build.airframe_id is None,  # K56: kur çakışmada boş id seçebilir
        "girdiler": {"build": _kayit_ozeti(cb.build), "sase": [cb.sase.id, _kayit_ozeti(cb.sase)],
                     "itki": [cb.itki.id, _kayit_ozeti(cb.itki)], "batarya": [cb.batarya.id, _kayit_ozeti(cb.batarya)]}
        | ({"esc": [cb.esc.id, _kayit_ozeti(cb.esc)]} if cb.esc else {}),   # K83
        "dosyalar": dosyalar,
    }


def paket_dogrula(dizin: Path) -> list[str]:
    """K39: manifestteki özetleri yeniden hesaplar. Döner: sorun listesi (boşsa paket bozulmamış / elle düzenlenmemiş)."""
    dizin = Path(dizin)
    yol = dizin / MANIFEST
    if not yol.is_file():
        return [f"{MANIFEST} yok"]
    m = json.loads(yol.read_text(encoding="utf-8"))
    sorunlar, beklenen = [], set()
    for d in m["dosyalar"]:
        beklenen.add(d["yol"])
        hedef = dizin / d["yol"]
        if not hedef.is_file():
            sorunlar.append(f"eksik: {d['yol']}")
        elif _sha256(hedef) != d["sha256"]:
            sorunlar.append(f"değişmiş (elle düzenleme?): {d['yol']}")
    if "revizyon" in m and m["revizyon"] != paket_revizyonu(m["dosyalar"]):
        sorunlar.append("manifest revizyonu dosya listesiyle uyuşmuyor (manifest elle düzenlenmiş?)")
    fazla = sorted(p.relative_to(dizin).as_posix() for p in dizin.rglob("*") if p.is_file() and p.name != MANIFEST)
    sorunlar += [f"manifestte yok: {f}" for f in fazla if f not in beklenen]
    return sorunlar


def airframe_dosya_adi(bag: dict) -> str:
    return f"{bag['m']['airframe_id']}_gz_{bag['m']['ad']}"


def sdf_uret(cb: CozulmusBuild, fs: FizikSonucu, sablon_dizini: Path, gorsel_mesh: str | None = None) -> str:
    bag = baglam(cb, fs)
    bag["m"]["gorsel_mesh"] = gorsel_mesh
    bag["m"]["pervane_mesh"] = None
    bag["m"]["gorsel_renkli"] = False
    bag["m"]["carpisma_mesh"] = []
    return ortam(sablon_dizini).get_template("model.sdf.j2").render(**bag)


def gorsel_mesh_yaz(cb: CozulmusBuild, mesh_dizini: Path, veri_koku: Path) -> tuple[str | None, list[str], bool]:
    """meshes/<sase_id>.dae üretir. Döner: (dosya adı veya None, uyarılar, renkli). trimesh yoksa kutu görsele düşer.
    K62: konveks çarpışma parçaları (varsa) aynı dizine yazılır; adları `carpisma_parcalari(mesh_dizini, sase_id)`."""
    try:
        from ..mesh import kaynak_mesh, mesh_isle, parametrik_yaz
    except ImportError:
        return None, ["mesh paketi kurulu değil (pip install -e .[mesh]); görsel basit kutu"], False
    sase = cb.sase
    if sase.mesh is None:
        return parametrik_yaz(sase, mesh_dizini).name, [], False
    kaynak = kaynak_mesh(sase.mesh, veri_koku)
    onbellek = _islenmis_mesh_dizini(kaynak, sase)
    rapor_yolu = onbellek / f"{sase.id}_rapor.json"
    if not rapor_yolu.exists():  # K46: işlenmiş mesh girdi + ayar + hat kodu özetine göre önbellekte
        gecici = onbellek.with_name(onbellek.name + f".yaziliyor-{os.getpid()}")
        shutil.rmtree(gecici, ignore_errors=True)
        gecici.mkdir(parents=True)
        rapor = mesh_isle(kaynak, sase.mesh, sase, gecici, veri_koku)
        (gecici / rapor_yolu.name).write_text(json.dumps(rapor.sozluk(), ensure_ascii=False, indent=2), encoding="utf-8")
        try:
            gecici.rename(onbellek)
        except OSError:  # başka süreç aynı anda yazdı; onunki kullanılır
            shutil.rmtree(gecici, ignore_errors=True)
    for f in onbellek.iterdir():
        shutil.copy2(f, mesh_dizini / f.name)
    r = json.loads(rapor_yolu.read_text(encoding="utf-8"))
    return r["gorsel_dosya"], r["uyarilar"], bool(r.get("renkli"))


def carpisma_parcalari(mesh_dizini: Path, sase_id: str) -> list[dict]:
    """K62: mesh hattının yazdığı çarpışma parçaları ({"tur": "mesh", "dosya"} | {"tur": "kutu", "boyut", "merkez"})."""
    yol = Path(mesh_dizini) / f"{sase_id}_carpisma.json"
    return json.loads(yol.read_text(encoding="utf-8")) if yol.is_file() else []


def pervane_mesh_yaz(cb: CozulmusBuild, mesh_dizini: Path) -> dict | None:
    """K51: pervane çapından görsel pervane mesh'leri. trimesh yoksa None (şablon yarı saydam diske düşer)."""
    try:
        from ..mesh import pervane_yaz
        from ..sabitler import INC_M
        return pervane_yaz(cb.itki.pervane_inc * INC_M, mesh_dizini)
    except ImportError:
        return None


def _islenmis_mesh_dizini(kaynak: Path, sase) -> Path:
    """İşlenmiş mesh önbellek dizini: kaynak dosya, şase kaydı (mesh ayarı, hardpoint'ler) ve mesh hattı kodunun
    sha256 özeti. Hat kodu değişince önbellek kendiliğinden geçersizleşir."""
    from ..mesh import hat
    from ..mesh.kaynak import _sha256, onbellek_dizini

    h = hashlib.sha256()
    h.update(_sha256(kaynak).encode())
    h.update(sase.model_dump_json().encode())  # mesh ayarı, hardpoint'ler, kütle: hattın okuduğu her şey
    for modul in Path(hat.__file__).parent.glob("*.py"):
        h.update(modul.read_bytes())
    return onbellek_dizini() / "islenmis" / h.hexdigest()[:20]


def paket_yaz(cb: CozulmusBuild, fs: FizikSonucu, cikti_kok: Path, sablon_dizini: Path,
              *, zip_: bool = False, veri_koku: Path | None = None) -> Path:
    """K39: paket önce aynı klasörde geçici dizine yazılır, doğrulanır, manifest eklenir; sonra tek rename ile yerine
    geçer. Yarıda kalan üretim eski paketi bozmaz. Elle düzenleme kalıcı olamaz (CLAUDE.md): eski paket silinir."""
    son = Path(cikti_kok) / cb.build.model_adi
    son.parent.mkdir(parents=True, exist_ok=True)
    hedef = son.parent / f".{son.name}.yaziliyor-{os.getpid()}"
    if hedef.exists():
        shutil.rmtree(hedef)
    (hedef / "meshes").mkdir(parents=True)
    gorsel, mesh_uyarilari, renkli = gorsel_mesh_yaz(cb, hedef / "meshes", veri_koku or yollar.VERI)
    env, bag = ortam(sablon_dizini), baglam(cb, fs)
    bag["m"]["gorsel_mesh"] = gorsel
    bag["m"]["mesh_uyarilari"] = mesh_uyarilari
    bag["m"]["gorsel_renkli"] = renkli
    bag["m"]["carpisma_mesh"] = carpisma_parcalari(hedef / "meshes", cb.sase.id) if gorsel else []
    bag["m"]["pervane_mesh"] = pervane_mesh_yaz(cb, hedef / "meshes")
    for dosya, sablon in DOSYALAR[cb.build.otopilot.value].items():
        (hedef / dosya).write_text(env.get_template(sablon).render(**bag), encoding="utf-8")
    if cb.build.otopilot.value == "px4":
        (hedef / "airframe").mkdir()
        (hedef / "airframe" / airframe_dosya_adi(bag)).write_text(
            env.get_template("px4_airframe.j2").render(**bag), encoding="utf-8")
    (hedef / "fizik_sonucu.json").write_text(
        json.dumps(fs.model_dump(mode="json"), ensure_ascii=False, indent=2), encoding="utf-8")
    try:
        sdf_dogrula(hedef / "model.sdf", fs.motor_sayisi)
        (hedef / MANIFEST).write_text(json.dumps(manifest_olustur(hedef, cb, veri_koku), ensure_ascii=False, indent=2) + "\n",
                                      encoding="utf-8")
        if sorun := paket_dogrula(hedef):
            raise SdfHatasi(f"paket manifesti tutarsız: {sorun}")
    except Exception:
        shutil.rmtree(hedef, ignore_errors=True)
        raise
    eski = son.parent / f".{son.name}.eski-{os.getpid()}"
    if son.exists():
        os.replace(son, eski)
    os.replace(hedef, son)
    shutil.rmtree(eski, ignore_errors=True)
    if zip_:
        shutil.make_archive(str(son), "zip", root_dir=son.parent, base_dir=son.name)
    return son
