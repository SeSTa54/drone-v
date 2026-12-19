#!/usr/bin/env python3
"""drone-v ajan kapıları ve kanıt defteri (K71).

Claude Code proje kancaları (`.claude/settings.json`) bu betiği çağırır; elle de çalışır.
Yalnız standart kütüphane kullanır, ROS 2 gerektirmez.

Fikir kaynağı: fujitatomoya/ros2-agent-kit (Apache-2.0, https://github.com/fujitatomoya/ros2-agent-kit),
"evidence ledger", G1/G2/G7 kapıları ve hook adaptörü. Kod kopyalanmadı; drone-v kurallarına göre
yeniden yazıldı. Ayrıntı: docs/arastirma/ros2-agent-kit-degerlendirme.md.

Komutlar:
  python3 araclar/ajan_kapisi.py calistir -- python3 -m pytest -q   # çalıştır ve kanıt defterine yaz
  python3 araclar/ajan_kapisi.py kanit                              # bu çalışma ağacının kanıtları
  python3 araclar/ajan_kapisi.py durum                              # oturum başı özeti
  python3 araclar/ajan_kapisi.py kanca  < payload.json               # Claude Code kancası (stdin JSON)

Kapılar (DV = drone-v):
  DV1 commit   : --no-verify yasak; eklenen satırlarda kişisel yol, IP adresi, anahtar varsa engel.
  DV2 push     : main/ajan-tasarimi dalına zorla push engel; kanıtsız push uyarı.
  DV3 PR       : PR açma ve birleştirme, bu ağaç için başarılı tam pytest kanıtı ister.
  DV4 SDF      : üretilmiş model.sdf / ciktilar/ altı elle düzenlenmez (CLAUDE.md).
  DV5 dosya    : düzenlenen .py için ruff, veri/ JSON'u için ayrıştırma ve `kaynak` alanı (uyarı).
  DV6 iddia    : "testler geçti" iddiası kanıt defterinde karşılığı yoksa bir kez geri çevrilir.
  DV0 oturum   : dal, main'e göre durum, birleşmiş yerel dallar, kanıt durumu.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from collections.abc import Iterable
from pathlib import Path

DEFTER_KLASORU = ".dronev-kanit"
DEFTER_DOSYASI = "kanit.jsonl"
KORUNAN_DALLAR = ("main", "ajan-tasarimi")
# Kod değişikliği sayılan yollar: bunlar değiştiyse PR tam test kanıtı ister.
KOD_YOLLARI = ("dronev/", "tests/", "sema/", "sablonlar/", "veri/", "araclar/", "pyproject.toml")

IZIN, ENGEL = 0, 2


# --------------------------------------------------------------------------- git yardımcıları

def _git(args: list[str], cwd: str | Path, env: dict | None = None, check: bool = False) -> str:
    sonuc = subprocess.run(["git", *args], cwd=str(cwd), capture_output=True, text=True,
                           env=env, check=check)
    return sonuc.stdout.strip() if sonuc.returncode == 0 else ""


def depo_koku(cwd: str | Path) -> Path | None:
    kok = _git(["rev-parse", "--show-toplevel"], cwd)
    return Path(kok) if kok else None


def calisma_agaci(kok: Path) -> str:
    """Çalışma ağacının içerik özeti (git tree nesnesi).

    Commit'ten bağımsızdır: testi çalıştırıp sonra commit etmek kanıtı geçersiz kılmaz,
    çünkü `HEAD^{tree}` aynı ağaç nesnesine eşit olur. .gitignore'dakiler (defter dahil) sayılmaz.
    """
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, GIT_INDEX_FILE=os.path.join(tmp, "index"))
        if _git(["rev-parse", "--verify", "--quiet", "HEAD"], kok):
            _git(["read-tree", "HEAD"], kok, env=env)
        _git(["add", "-A"], kok, env=env)
        return _git(["write-tree"], kok, env=env)


def head_agaci(kok: Path, ref: str = "HEAD") -> str:
    return _git(["rev-parse", "--verify", "--quiet", f"{ref}^{{tree}}"], kok)


def gecerli_dal(kok: Path) -> str:
    return _git(["rev-parse", "--abbrev-ref", "HEAD"], kok)


def ana_dal(kok: Path) -> str:
    for ref in ("origin/main", "main"):
        if _git(["rev-parse", "--verify", "--quiet", ref], kok):
            return ref
    return ""


def degisen_dosyalar(kok: Path, ref: str = "HEAD") -> list[str]:
    taban_ref = ana_dal(kok)
    if not taban_ref:
        return []
    taban = _git(["merge-base", taban_ref, ref], kok)
    if not taban:
        return []
    cikti = _git(["diff", "--name-only", taban, ref], kok)
    return [s for s in cikti.splitlines() if s]


def kod_degisti(dosyalar: Iterable[str]) -> bool:
    return any(d.startswith(KOD_YOLLARI) for d in dosyalar)


# --------------------------------------------------------------------------- kanıt defteri

_PYTEST = re.compile(r"(?:^|[\s/])(?:py\.test|pytest)(?=\s|$)|\b-m\s+pytest\b")
_RUFF = re.compile(r"\bruff\s+check\b")
_SITL = re.compile(r"\bdronev\s+(?:sitl|kabul)\b|\bsitl_(?:kabul|test)\b")
# Seçici argümanlar: bunlardan biri varsa koşu "kısmi" sayılır.
_PYTEST_SECICI = ("-k", "-m", "--lf", "--last-failed", "--deselect", "--ff")


def komut_turu(komut: list[str]) -> str | None:
    metin = " ".join(komut)
    if _PYTEST.search(metin):
        return "test"
    if _RUFF.search(metin):
        return "lint"
    if _SITL.search(metin):
        return "sitl"
    return None


def pytest_kapsami(komut: list[str]) -> str:
    """'tam' (bütün testler) ya da 'kismi' (dosya, -k, -m ... ile seçilmiş)."""
    try:
        i = next(i for i, p in enumerate(komut) if p.endswith("pytest") or p == "py.test")
    except StopIteration:
        return "kismi"
    argumanlar = komut[i + 1:]
    for a in argumanlar:
        if a.split("=")[0] in _PYTEST_SECICI:
            return "kismi"
        # -p/--tb gibi seçeneklerin değerleri de konumsal görünür; yol belirtmedikçe kapsamı daraltmaz.
        yol_gibi = "/" in a or a.endswith(".py") or "::" in a
        if not a.startswith("-") and a.rstrip("/") not in ("tests", ".") and yol_gibi:
            return "kismi"
    return "tam"


def defter_yolu(kok: Path) -> Path:
    return kok / DEFTER_KLASORU / DEFTER_DOSYASI


def kayitlari_oku(kok: Path) -> list[dict]:
    yol = defter_yolu(kok)
    if not yol.exists():
        return []
    kayitlar = []
    for satir in yol.read_text(encoding="utf-8").splitlines():
        try:
            kayitlar.append(json.loads(satir))
        except json.JSONDecodeError:
            continue
    return kayitlar


def eslesen_kayitlar(kok: Path, agac: str) -> list[dict]:
    return [k for k in kayitlari_oku(kok) if k.get("agac") == agac]


def basarili_test_var(kok: Path, agac: str, tam: bool = True) -> bool:
    return any(k.get("tur") == "test" and k.get("cikis") == 0 and (not tam or k.get("kapsam") == "tam")
               for k in eslesen_kayitlar(kok, agac))


def calistir(komut: list[str], cwd: str | Path) -> int:
    kok = depo_koku(cwd)
    if kok is None:
        print("ajan_kapisi: git deposu bulunamadı", file=sys.stderr)
        return 2
    agac = calisma_agaci(kok)
    baslangic = time.time()
    try:
        cikis = subprocess.run(komut, cwd=str(cwd), check=False).returncode
    except FileNotFoundError:
        print(f"ajan_kapisi: komut bulunamadı: {komut[0]}", file=sys.stderr)
        cikis = 127
    sonra = calisma_agaci(kok)
    kayit = {
        "zaman": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "komut": shlex.join(komut),
        "cikis": cikis,
        "sure_s": round(time.time() - baslangic, 1),
        "dal": gecerli_dal(kok),
        "head": _git(["rev-parse", "--short", "HEAD"], kok),
        "agac": agac,
        "tur": komut_turu(komut),
    }
    if kayit["tur"] == "test":
        kayit["kapsam"] = pytest_kapsami(komut)
    if sonra != agac:
        # Komut izlenen dosyaları değiştirdiyse sonuç hiçbir ağaca güvenle bağlanamaz.
        kayit["uyari"] = "komut sırasında çalışma ağacı değişti; kayıt kanıt sayılmaz"
        kayit["agac"] = ""
    yol = defter_yolu(kok)
    yol.parent.mkdir(exist_ok=True)
    (yol.parent / ".gitignore").write_text("*\n", encoding="utf-8")
    with yol.open("a", encoding="utf-8") as f:
        f.write(json.dumps(kayit, ensure_ascii=False) + "\n")
    durum = "BAŞARILI" if cikis == 0 else f"BAŞARISIZ ({cikis})"
    print(f"ajan_kapisi: {durum}, kanıt defterine yazıldı (ağaç {agac[:10]})", file=sys.stderr)
    return cikis


def kanit_yaz(cwd: str | Path) -> int:
    kok = depo_koku(cwd)
    if kok is None:
        return 2
    agac = calisma_agaci(kok)
    kayitlar = eslesen_kayitlar(kok, agac)
    print(f"çalışma ağacı {agac[:10]}: {len(kayitlar)} kayıt")
    for k in kayitlar:
        ek = f" [{k['kapsam']}]" if k.get("kapsam") else ""
        print(f"  {k['zaman']}  {k.get('tur') or '-'}{ek}  çıkış={k['cikis']}  {k['komut']}")
    return 0


# --------------------------------------------------------------------------- DV1 gizlilik

_GIZLI_DESENLER = [
    ("kişisel klasör yolu", re.compile(r"/Users/(?!<|\$|USER\b|kullanici\b|you\b)[A-Za-z0-9._-]+/")),
    ("kişisel klasör yolu", re.compile(r"/home/(?!user/|<|\$|ubuntu/|runner/|kullanici/|you/)[a-z0-9._-]+/")),
    # Yalnız özel/VPN ağları (10/8, 172.16/12, 192.168/16, 100.64/10): "12.9.0.99" gibi sürüm
    # dizgileri ve 127.0.0.1 yakalanmasın.
    ("IP adresi", re.compile(r"(?<![\d.])(?:10\.\d{1,3}|192\.168|172\.(?:1[6-9]|2\d|3[01])"
                             r"|100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7]))\.\d{1,3}\.\d{1,3}(?![\d.])")),
    ("erişim anahtarı", re.compile(r"\b(?:ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-ant-[A-Za-z0-9_-]{10,}"
                                  r"|AKIA[0-9A-Z]{16}|xox[bp]-[A-Za-z0-9-]{10,})")),
    ("özel anahtar", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
]


def gizlilik_bul(diff: str) -> list[str]:
    bulgular, dosya = [], ""
    for satir in diff.splitlines():
        if satir.startswith("+++ "):
            dosya = satir[6:] if satir.startswith("+++ b/") else satir[4:]
            continue
        if not satir.startswith("+") or satir.startswith("+++"):
            continue
        for ad, desen in _GIZLI_DESENLER:
            m = desen.search(satir)
            if m:
                bulgular.append(f"{dosya}: {ad} `{m.group(0)}`")
    return bulgular


# --------------------------------------------------------------------------- komut ayrıştırma

_AYIRAC = re.compile(r"\s*(?:&&|\|\||;|\|)\s*")


def alt_komutlar(komut: str) -> list[list[str]]:
    """Bir kabuk satırını basitçe alt komutlara böler (&&, ||, ;, |)."""
    parcalar = []
    for parca in _AYIRAC.split(komut):
        try:
            sozcukler = shlex.split(parca)
        except ValueError:
            sozcukler = parca.split()
        # VAR=deger önekleri ve `cd x` atlanır
        while sozcukler and re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", sozcukler[0]):
            sozcukler = sozcukler[1:]
        if sozcukler:
            parcalar.append(sozcukler)
    return parcalar


def _git_alt(sozcukler: list[str]) -> tuple[str, list[str]]:
    """`git -C x commit ...` → ('commit', [...]); git değilse ('', [])."""
    if not sozcukler or os.path.basename(sozcukler[0]) != "git":
        return "", []
    i = 1
    while i < len(sozcukler) and sozcukler[i].startswith("-"):
        i += 2 if sozcukler[i] in ("-C", "-c") else 1
    if i >= len(sozcukler):
        return "", []
    return sozcukler[i], sozcukler[i + 1:]


def _commit_kapisi(argumanlar: list[str], kok: Path) -> str | None:
    if "--no-verify" in argumanlar or any(re.fullmatch(r"-[a-zA-Z]*n[a-zA-Z]*", a) for a in argumanlar
                                          if not a.startswith("--")):
        return "DV1: `--no-verify` ile git kancaları atlanmaz"
    hepsi = any(a == "--all" or re.fullmatch(r"-[a-zA-Z]*a[a-zA-Z]*", a) for a in argumanlar)
    diff = subprocess.run(["git", "diff", "--cached", "--no-color", "-U0"], cwd=kok,
                          capture_output=True, text=True, check=False).stdout
    if hepsi:
        diff += subprocess.run(["git", "diff", "--no-color", "-U0"], cwd=kok,
                               capture_output=True, text=True, check=False).stdout
    bulgular = gizlilik_bul(diff)
    if bulgular:
        return ("DV1: depo herkese açık, commit'e giren satırlarda gizli bilgi var (CLAUDE.md Gizlilik):\n  "
                + "\n  ".join(bulgular[:10])
                + "\nGenel yol kullan (ör. ~/src/PX4-Autopilot) ya da satırı çıkar.")
    return None


def _push_kapisi(argumanlar: list[str], kok: Path) -> tuple[str | None, str | None]:
    """(engel, uyarı)."""
    zorla = any(a in ("-f", "--force") or a.startswith(("--force-with-lease", "+"))
                for a in argumanlar)
    konumsal = [a for a in argumanlar if not a.startswith("-")]
    hedefler = []
    for refspec in konumsal[1:]:
        hedef = refspec.lstrip("+").split(":")[-1].removeprefix("refs/heads/")
        hedefler.append(hedef)
    if not konumsal[1:]:
        hedefler.append(gecerli_dal(kok))
    if zorla and any(h in KORUNAN_DALLAR for h in hedefler):
        return "DV2: main / ajan-tasarimi dalına zorla push yapılmaz", None
    # Kanıt uyarısı yalnız geçerli dal push'lanıyorsa (eşitleme push'ları gibi refspec'ler hariç)
    if konumsal[1:] and not any(r.split(":")[0] in ("HEAD", gecerli_dal(kok)) for r in konumsal[1:]):
        return None, None
    if kod_degisti(degisen_dosyalar(kok)) and not basarili_test_var(kok, head_agaci(kok), tam=False):
        return None, ("DV2 (uyarı): bu commit'in ağacı için başarılı pytest kaydı yok. Ara kayıt push'u "
                      "serbest; PR açmadan önce `python3 araclar/ajan_kapisi.py calistir -- python3 -m pytest -q` "
                      "çalıştır.")
    return None, None


_PR_ACMA = re.compile(r"repos/[^/\s]+/[^/\s]+/pulls/?(?:\s|$)")
_PR_BIRLESTIR = re.compile(r"repos/([^/\s]+)/([^/\s]+)/pulls/(\d+)/merge\b")


def _gh_api_kapisi(sozcukler: list[str], kok: Path) -> str | None:
    if len(sozcukler) < 3 or os.path.basename(sozcukler[0]) != "gh" or sozcukler[1] != "api":
        return None
    metin = " ".join(sozcukler[2:]) + " "
    yazma = any(a in ("-f", "-F", "--field", "--raw-field", "--input") for a in sozcukler) \
        or re.search(r"(?:-X|--method)\s*(?:POST|PUT|PATCH)", metin)
    if not yazma:
        return None
    m = _PR_BIRLESTIR.search(metin)
    if m:
        sahip, depo, no = m.groups()
        sha = subprocess.run(["gh", "api", f"repos/{sahip}/{depo}/pulls/{no}", "--jq", ".head.sha"],
                             cwd=kok, capture_output=True, text=True, timeout=12, check=False).stdout.strip()
        if not sha:
            return None  # PR bilgisi alınamadı: engelleme, GitHub kararı versin
        agac = head_agaci(kok, sha)
        if not agac:
            return (f"DV3: PR #{no} başı ({sha[:8]}) yerelde yok. `git fetch origin pull/{no}/head` ile al, "
                    "o ağaçta tam testi kanıt defterine yazdır, sonra birleştir.")
        dosyalar = degisen_dosyalar(kok, sha)
        if kod_degisti(dosyalar) and not basarili_test_var(kok, agac):
            return (f"DV3: PR #{no} ağacı ({agac[:10]}) için başarılı tam pytest kanıtı yok. "
                    "Dalı al ve `python3 araclar/ajan_kapisi.py calistir -- python3 -m pytest -q` çalıştır.")
        return None
    pr_acma = _PR_ACMA.search(metin) and re.search(r"(?:-X|--method)\s*POST|head=", metin)
    if pr_acma and kod_degisti(degisen_dosyalar(kok)) and not basarili_test_var(kok, head_agaci(kok)):
        return ("DV3: PR açmadan önce bu dalın ağacı için başarılı tam pytest kanıtı gerekli: "
                    "`python3 araclar/ajan_kapisi.py calistir -- python3 -m pytest -q`")
    return None


def komut_kapisi(komut: str, cwd: str | Path) -> tuple[str | None, str | None]:
    """Bash komutu için (engel nedeni, uyarı)."""
    kok = depo_koku(cwd)
    if kok is None:
        return None, None
    uyarilar = []
    for sozcukler in alt_komutlar(komut):
        alt, argumanlar = _git_alt(sozcukler)
        if alt == "commit":
            neden = _commit_kapisi(argumanlar, kok)
            if neden:
                return neden, None
        elif alt == "push":
            neden, uyari = _push_kapisi(argumanlar, kok)
            if neden:
                return neden, None
            if uyari:
                uyarilar.append(uyari)
        else:
            neden = _gh_api_kapisi(sozcukler, kok)
            if neden:
                return neden, None
    return None, ("\n".join(uyarilar) or None)


# --------------------------------------------------------------------------- DV4 / DV5 dosya

def sdf_kapisi(yol: str, kok: Path | None) -> str | None:
    p = Path(yol)
    try:
        goreli = p.resolve().relative_to(kok.resolve()).as_posix() if kok else p.as_posix()
    except ValueError:
        goreli = p.as_posix()
    if goreli.startswith("sablonlar/"):
        return None
    if goreli.startswith("ciktilar/") or (p.name in ("model.sdf", "model.config")
                                         and "/models/" in p.as_posix()):
        return ("DV4: üretilmiş SDF/model dosyası elle düzenlenmez (CLAUDE.md). Değişikliği "
                "sablonlar/ veya veri/ üzerinden yap, sonra `dronev olustur` ile yeniden üret.")
    return None


def dosya_denetimi(yol: str, kok: Path | None) -> list[str]:
    notlar: list[str] = []
    p = Path(yol)
    if not p.exists():
        return notlar
    if p.suffix == ".py":
        ruff = shutil.which("ruff")
        if ruff:
            r = subprocess.run([ruff, "check", "--quiet", "--output-format", "concise", str(p)],
                               cwd=str(kok or p.parent), capture_output=True, text=True, timeout=20, check=False)
            if r.returncode != 0 and r.stdout.strip():
                notlar.append("DV5 ruff:\n" + "\n".join(r.stdout.strip().splitlines()[:15]))
    elif p.suffix == ".json" and "veri/" in p.as_posix():
        try:
            veri = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            notlar.append(f"DV5: {p.name} geçerli JSON değil: {e}")
            return notlar
        if isinstance(veri, dict) and "sema_surumu" in veri and "kaynak" not in veri:
            notlar.append(f"DV5: {p.name} kaydında `kaynak` alanı yok (CLAUDE.md Veri: URL veya \"elle ölçüm\").")
    return notlar


# --------------------------------------------------------------------------- DV6 iddia

_IDDIALAR = [
    re.compile(r"\b(?:tüm|bütün)?\s*(?:\d+\s+)?test(?:ler)?(?:in\s+hepsi)?\s+(?:de\s+)?"
               r"(?:geçti|geçiyor|başarılı|yeşil)(?!\w)", re.IGNORECASE),
    re.compile(r"\b\d+\s+passed\b", re.IGNORECASE),
    re.compile(r"\b(?:all\s+|the\s+)?tests?\s+(?:are\s+|now\s+)?(?:pass(?:es|ed|ing)?|green)\b", re.IGNORECASE),
    re.compile(r"\bpytest\s+(?:geçti|temiz|pass(?:es|ed)?)(?!\w)", re.IGNORECASE),
]
_KOSUL = re.compile(r"(?:eğer|sonra|-?(?:ince|ınca|unca|ünce)\b|should|will|if|once|after)[^.\n]{0,30}$", re.IGNORECASE)


def iddialari_bul(metin: str) -> list[str]:
    bulunan = []
    for desen in _IDDIALAR:
        for m in desen.finditer(metin):
            once = metin[max(0, m.start() - 40):m.start()]
            if _KOSUL.search(once):
                continue
            bulunan.append(m.group(0).strip())
    return bulunan


def _son_asistan_mesaji(payload: dict) -> str:
    mesaj = payload.get("last_assistant_message")
    if isinstance(mesaj, str) and mesaj:
        return mesaj
    yol = payload.get("transcript_path")
    if not yol or not os.path.exists(yol):
        return ""
    son = ""
    try:
        with open(yol, encoding="utf-8") as f:
            for satir in f:
                try:
                    k = json.loads(satir)
                except json.JSONDecodeError:
                    continue
                if k.get("type") != "assistant":
                    continue
                icerik = (k.get("message") or {}).get("content") or []
                metin = " ".join(c.get("text", "") for c in icerik if isinstance(c, dict) and c.get("type") == "text")
                if metin:
                    son = metin
    except OSError:
        return ""
    return son


# --------------------------------------------------------------------------- DV0 oturum

def oturum_ozeti(cwd: str | Path) -> str:
    kok = depo_koku(cwd)
    if kok is None:
        return ""
    dal = gecerli_dal(kok)
    parcalar = [f"drone-v kapıları etkin (araclar/ajan_kapisi.py). Dal: {dal}."]
    taban = ana_dal(kok)
    if taban:
        sayim = _git(["rev-list", "--left-right", "--count", f"{taban}...HEAD"], kok).split()
        if len(sayim) == 2:
            parcalar.append(f"{taban} ile fark: {sayim[1]} ileri, {sayim[0]} geri.")
        birlesmis = [b.strip().lstrip("* ") for b in
                     _git(["branch", "--merged", taban, "--format=%(refname:short)"], kok).splitlines()]
        birlesmis = [b for b in birlesmis if b and b not in (*KORUNAN_DALLAR, dal)]
        if birlesmis:
            parcalar.append(f"{taban} içine birleşmiş yerel dallar ({len(birlesmis)}): "
                            + ", ".join(birlesmis[:8]) + ". Temizlik için dal-temizlik skill'i.")
    agac = calisma_agaci(kok)
    if basarili_test_var(kok, agac):
        parcalar.append("Bu çalışma ağacı için başarılı tam pytest kaydı var.")
    else:
        parcalar.append("Bu çalışma ağacı için test kanıtı yok; sonuç bildirmeden önce testleri "
                        "`python3 araclar/ajan_kapisi.py calistir -- python3 -m pytest -q` ile çalıştır.")
    parcalar.append("Kurallar: CLAUDE.md; değişiklik sonrası BENI_OKU.md 'Yapılanlar' eklenir, kararlar docs/kararlar.md.")
    return " ".join(parcalar)


# --------------------------------------------------------------------------- kanca

def kanca(payload: dict) -> int:
    olay = payload.get("hook_event_name", "")
    cwd = payload.get("cwd") or os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    arac = payload.get("tool_name", "")
    girdi = payload.get("tool_input") or {}

    if olay == "SessionStart":
        print(oturum_ozeti(cwd))
        return IZIN

    if olay == "PreToolUse":
        if arac == "Bash":
            neden, uyari = komut_kapisi(girdi.get("command") or "", cwd)
            if neden:
                print(neden, file=sys.stderr)
                return ENGEL
            if uyari:
                print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                                         "additionalContext": uyari}}, ensure_ascii=False))
            return IZIN
        if arac in ("Write", "Edit", "MultiEdit"):
            neden = sdf_kapisi(girdi.get("file_path") or "", depo_koku(cwd))
            if neden:
                print(neden, file=sys.stderr)
                return ENGEL
        return IZIN

    if olay == "PostToolUse" and arac in ("Write", "Edit", "MultiEdit"):
        notlar = dosya_denetimi(girdi.get("file_path") or "", depo_koku(cwd))
        if notlar:
            print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse",
                                                     "additionalContext": "\n".join(notlar)}},
                             ensure_ascii=False))
        return IZIN

    if olay == "Stop":
        if payload.get("stop_hook_active"):
            return IZIN
        iddialar = iddialari_bul(_son_asistan_mesaji(payload))
        if not iddialar:
            return IZIN
        kok = depo_koku(cwd)
        if kok is None or basarili_test_var(kok, calisma_agaci(kok), tam=False):
            return IZIN
        print(json.dumps({"decision": "block", "reason":
                          f"DV6: mesaj \"{iddialar[0]}\" diyor ama kanıt defterinde bu çalışma ağacı için başarılı "
                          "pytest kaydı yok. Testi `python3 araclar/ajan_kapisi.py calistir -- python3 -m pytest -q` "
                          "ile çalıştır ya da ifadeyi düzelt (ölçülen/çalıştırılan ile varsayılanı ayır)."},
                         ensure_ascii=False))
        return IZIN
    return IZIN


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    komut, geri = argv[0], argv[1:]
    if komut == "calistir":
        if geri and geri[0] == "--":
            geri = geri[1:]
        if not geri:
            print("kullanım: ajan_kapisi.py calistir -- <komut>", file=sys.stderr)
            return 2
        return calistir(geri, os.getcwd())
    if komut == "kanit":
        return kanit_yaz(os.getcwd())
    if komut == "durum":
        print(oturum_ozeti(os.getcwd()))
        return 0
    if komut == "kanca":
        ham = sys.stdin.read()
        try:
            payload = json.loads(ham) if ham.strip() else {}
        except json.JSONDecodeError:
            return IZIN
        try:
            return kanca(payload)
        except Exception as e:  # noqa: BLE001 — kapının kendi hatası oturumu asla bozmasın
            print(f"ajan_kapisi: iç hata, izin verildi: {e}", file=sys.stderr)
            return IZIN
    print(f"bilinmeyen komut: {komut}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
