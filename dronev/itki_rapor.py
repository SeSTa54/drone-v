"""K69: CAD-to-SIM v0.3 statik itki raporu (`static_run`, rapor şeması 0.2.0, SARTNAME FR-02..FR-05).

drone-v'nin itki kaydı (`katsayi.py`) yalnız sonucu ve alan kökenini taşır. Bu modül aynı ham tablodan CAD-to-SIM'in
makinece okunur raporunu üretir: satır kimliği ve soy zinciri (input/profile sha256, line), kanal fitleri (tam F,
tam Q, ortak satırlardan çift), artıklar ve kullanım başına durum (`status_by_use`) ile bulgular (`issues`).

Fit yöntemi `origin-ols-v1`: sıfır kesişimli, eşit ağırlıklı en küçük kareler, y = k·ω² (katsayi.py ile aynı matematik;
burada ayrıca yazılması rapor şemasının satır listesi/artık/en kötü satır alanlarını üretmek içindir). Bu sürümde
hiçbir fiziksel kullanım `ready` olamaz (FR-04): fit varsa en iyi `review`, aktarım (`gazebo_mapping`) onaylı hız
sınırı olmadan `incomplete`.

İki giriş:
- `csv_raporu(csv, profil)`: CAD-to-SIM `static-si-v1` CSV + profil JSON (sentetik altın kayıt dahil).
- `ham_raporu(ham_json)`: drone-v `veri/ham/*.json` üretici tablosu; profil ham meta'dan türetilir
  (`rpm_dayanagi`=mekanik_olcum → mechanical, diğerleri → unknown; tork dayanağı belirtilmedikçe unknown).
"""

import csv
import hashlib
import io
import json
import math
import re
from pathlib import Path

SEMA_SURUMU = "0.2.0"
KULLANIMLAR = ("inspect", "thrust_fit", "torque_fit", "paired_fit", "gazebo_mapping")
_ONCELIK = {"rejected": 4, "incomplete": 3, "review": 2, "ready": 1, "not_applicable": 0}
_SAYI = re.compile(r"[+-]?[0-9]+(?:[.][0-9]+)?(?:[eE][+-]?[0-9]+)?")
GF_N = 0.00980665          # FR-02 birim sözlüğü: gf → N
RPM_RAD = math.pi / 30     # FR-03: Ω = π·rpm/30
ESIT_ATOL = 1e-12          # en kötü satır eşitliği (TESTLER N1, F için mutlak tolerans)


PROFIL_SOZLUGU = {   # profil.schema.json 0.2.0 sayımları
    "source_kind": {"experiment", "synthetic"}, "scope": {"single_rotor", "aggregate", "unknown"},
    "flow": {"static", "forward", "unknown"}, "rpm_basis": {"mechanical", "electrical", "unknown"},
    "torque_basis": {"shaft_magnitude", "unknown"}, "direction": {"cw", "ccw", "unknown"},
    "license_status": {"unknown", "local_only", "redistributable"},
}


class RaporHatasi(ValueError):
    """Dosya düzeyinde hata (FR-02): rapor üretilmez."""


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _sayi(hucre: str | None):
    """Döner: (değer | None, hata). Boş hücre eksik (None, False); sözdizimi dışı hücre (None, True)."""
    if hucre is None or hucre == "":
        return None, False
    if not _SAYI.fullmatch(hucre):
        return None, True
    v = float(hucre)
    return (v, False) if math.isfinite(v) else (None, True)


def _fit(satirlar: list[dict], kanal: str) -> dict | None:
    kullan = [s for s in satirlar if s[kanal] is not None]
    if len({s["omega_rad_s"] for s in kullan}) < 2:
        return None
    w2 = [s["omega_rad_s"] ** 2 for s in kullan]
    y = [s[kanal] for s in kullan]
    k = math.fsum(a * b for a, b in zip(w2, y)) / math.fsum(a * a for a in w2)
    e = [b - k * a for a, b in zip(w2, y)]
    mutlak = [abs(x) for x in e]
    en = max(mutlak)
    worst = next(s["row_id"] for s, m in zip(kullan, mutlak) if en - m <= ESIT_ATOL + 1e-10 * en)
    w = [s["omega_rad_s"] for s in kullan]
    return {"used": [s["row_id"] for s in kullan], "k": k, "omega_min_rad_s": min(w), "omega_max_rad_s": max(w),
            "residuals": e, "rmse": math.sqrt(math.fsum(x * x for x in e) / len(e)),
            "mae": math.fsum(mutlak) / len(e), "max_abs": en, "worst_row": worst}


def _bulgu(kod, siddet, yol, kullanimlar, beklenen, cozum, satir=None, gozlenen=None) -> dict:
    return {"code": kod, "severity": siddet, "field_path": yol, "row_id": satir, "observed": gozlenen,
            "expected": beklenen, "affected_uses": list(kullanimlar), "remedy": cozum}


def static_run_raporu(ham_satirlar: list[dict], profil: dict, *, input_sha256: str, profile_sha256: str,
                      revision: str = "r1") -> dict:
    """ham_satirlar: [{"row_id", "line", "rpm": str|None, "thrust_n": str|None, "torque_nm": str|None}] kaynak sırasıyla
    (sayılar ham metin; `thrust_n` zaten N cinsinden metin). profil: CAD-to-SIM profil alanları."""
    durum = dict.fromkeys(KULLANIMLAR, "ready")
    bulgular: list[dict] = []

    def dusur(kullanim, yeni):
        if _ONCELIK[yeni] > _ONCELIK[durum[kullanim]]:
            durum[kullanim] = yeni

    hiz_kanitli = profil.get("rpm_basis") == "mechanical" and bool(profil.get("speed_evidence"))
    kapsam_uyumsuz = profil.get("scope") == "aggregate" or profil.get("flow") == "forward"
    kapsam_bilinmiyor = profil.get("scope") == "unknown" or profil.get("flow") == "unknown"
    tork_dayanaksiz = profil.get("torque_basis") != "shaft_magnitude"

    satirlar, reddedilen_kanal = [], set()
    for h in ham_satirlar:
        nedenler = []
        rpm, rpm_hata = _sayi(h.get("rpm"))
        F, F_hata = _sayi(h.get("thrust_n"))
        Q, Q_hata = _sayi(h.get("torque_nm"))
        for ad, hata in (("rpm", rpm_hata), ("thrust_n", F_hata), ("torque_nm", Q_hata)):
            if hata:
                nedenler.append("BAD_NUMBER")
                bulgular.append(_bulgu("BAD_NUMBER", "error", f"/rows/{h['row_id']}/{ad}", ["inspect"],
                                       "sayı sözdizimi (static-si-v1)", "Kaynak hücreyi düzeltin", h["row_id"],
                                       str(h.get(ad))[:64]))
                dusur("inspect", "review")
        if rpm_hata:
            reddedilen_kanal |= {"thrust", "torque"}
        if F_hata:
            reddedilen_kanal.add("thrust")
        if Q_hata:
            reddedilen_kanal.add("torque")
        if rpm is not None and rpm < 0:          # negatif devir ters yön sayılmaz (FR-02)
            nedenler.append("BAD_NUMBER")
            reddedilen_kanal |= {"thrust", "torque"}
            bulgular.append(_bulgu("BAD_NUMBER", "error", f"/rows/{h['row_id']}/rpm", ["thrust_fit", "torque_fit",
                                   "paired_fit", "gazebo_mapping"], "rpm ≥ 0", "Yön bilgisini profilde verin",
                                   h["row_id"], h.get("rpm")))
            rpm = None
        omega = rpm * RPM_RAD if (rpm is not None and hiz_kanitli) else None
        if rpm is None:
            disp = "excluded"
        elif rpm == 0:
            disp, nedenler = "zero", nedenler + ["ZERO_SPEED"]
        else:
            disp = "positive"
            if F is None and not F_hata:
                nedenler.append("NO_F")
            if Q is None and not Q_hata:
                nedenler.append("NO_Q")
            if F is None and Q is None:
                disp = "excluded"
            for kanal, v in (("thrust", F), ("torque", Q)):
                if v is not None and v < 0:
                    nedenler.append("SIGN_CONFLICT")
                    reddedilen_kanal.add(kanal)
                    bulgular.append(_bulgu("SIGN_CONFLICT", "error", f"/rows/{h['row_id']}/{kanal}",
                                           [f"{kanal}_fit", "paired_fit", "gazebo_mapping"], "pozitif hızda ≥ 0",
                                           "İşaret semantiğini çözün", h["row_id"], str(v)))
        satirlar.append({"row_id": h["row_id"], "line": h["line"], "omega_rad_s": omega, "thrust_n": F,
                         "torque_nm": Q, "disposition": disp, "reasons": sorted(set(nedenler), key=nedenler.index)})

    pozitif = [s for s in satirlar if s["disposition"] == "positive" and s["omega_rad_s"] is not None]
    gecerli_F = [s for s in pozitif if s["thrust_n"] is not None and s["thrust_n"] >= 0]
    gecerli_Q = [s for s in pozitif if s["torque_nm"] is not None and s["torque_nm"] >= 0]

    def kanal(ad, gecerli, alan, use, yok_kodu):
        if not hiz_kanitli or kapsam_uyumsuz or ad in reddedilen_kanal:
            return None
        if ad == "torque" and tork_dayanaksiz:
            return None
        f = _fit(gecerli, alan)
        if f is None:
            kod = yok_kodu if not gecerli else "TOO_FEW_SPEEDS"
            bulgular.append(_bulgu(kod, "warning", f"/{ad}", [use, "paired_fit", "gazebo_mapping"],
                                   "≥2 farklı mekanik hızda pozitif ölçüm", "Ek hız noktası ölçün"))
            dusur(use, "incomplete")
        elif f["k"] <= 0:
            bulgular.append(_bulgu("NONPOSITIVE_K", "error", f"/{ad}/k", [use, "paired_fit", "gazebo_mapping"],
                                   "k > 0", "Ölçüm işaretini ve kapsamını denetleyin", gozlenen=f"{f['k']:.6g}"))
            dusur(use, "rejected")
            return None
        return f

    F_fit = kanal("thrust", gecerli_F, "thrust_n", "thrust_fit", "NO_F")
    Q_fit = kanal("torque", gecerli_Q, "torque_nm", "torque_fit", "NO_Q")
    cift = None
    if F_fit and Q_fit:
        ortak = [s for s in gecerli_F if s in gecerli_Q]
        pf, pq = _fit(ortak, "thrust_n"), _fit(ortak, "torque_nm")
        if pf and pq and pf["k"] > 0 and pq["k"] > 0:
            cift = {"thrust": pf, "torque": pq, "moment_ratio_m": pq["k"] / pf["k"]}
        else:
            bulgular.append(_bulgu("TOO_FEW_SPEEDS", "warning", "/paired", ["paired_fit", "gazebo_mapping"],
                                   "F ve Q'nun birlikte ölçüldüğü ≥2 farklı hız", "Ortak satır ekleyin"))
            dusur("paired_fit", "incomplete")

    # profil kaynaklı durumlar
    fit_kullanimlari = ["thrust_fit", "torque_fit", "paired_fit", "gazebo_mapping"]
    if kapsam_uyumsuz:
        bulgular.append(_bulgu("WRONG_SCOPE", "error", "/scope", fit_kullanimlari, "single_rotor ve static",
                               "Statik tek rotor koşusu kullanın", gozlenen=f"{profil.get('scope')}/{profil.get('flow')}"))
        for u in fit_kullanimlari:
            dusur(u, "rejected")
    elif kapsam_bilinmiyor:
        bulgular.append(_bulgu("MISSING_INPUT", "warning", "/scope", fit_kullanimlari, "bilinen kapsam ve akış",
                               "Profilde scope/flow belirtin", gozlenen=f"{profil.get('scope')}/{profil.get('flow')}"))
        for u in fit_kullanimlari:
            dusur(u, "incomplete")
    if not hiz_kanitli:
        bulgular.append(_bulgu("SPEED_UNKNOWN", "warning", "/rpm_basis", fit_kullanimlari,
                               "mechanical ve speed_evidence", "Mekanik hız ölçüm kanıtı ekleyin",
                               gozlenen=str(profil.get("rpm_basis"))))
        for u in fit_kullanimlari:
            dusur(u, "incomplete")
    if tork_dayanaksiz and hiz_kanitli and not kapsam_uyumsuz:
        bulgular.append(_bulgu("MISSING_INPUT", "warning", "/torque_basis", ["torque_fit", "paired_fit",
                               "gazebo_mapping"], "shaft_magnitude", "Tork ölçüm dayanağını belirtin",
                               gozlenen=str(profil.get("torque_basis"))))
        dusur("torque_fit", "incomplete")
        dusur("paired_fit", "incomplete")
    for ad in reddedilen_kanal:
        dusur(f"{ad}_fit", "rejected")
        dusur("paired_fit", "rejected")
    if cift is None:
        dusur("paired_fit", "incomplete")
    if F_fit is None:
        dusur("thrust_fit", "incomplete")
    if Q_fit is None:
        dusur("torque_fit", "incomplete")

    # aktarım: onaylı hız sınırı bu sürümde yok
    bulgular.append(_bulgu("MISSING_LIMIT", "warning", "/omega_max_rad_s", ["gazebo_mapping"], "approved limit",
                           "Provide reviewed operating range"))
    dusur("gazebo_mapping", "incomplete")
    if any(durum[u] == "rejected" for u in ("thrust_fit", "torque_fit", "paired_fit")):
        dusur("gazebo_mapping", "rejected")
    # hesap var, onay yok
    var = [u for u, f in (("thrust_fit", F_fit), ("torque_fit", Q_fit), ("paired_fit", cift)) if f is not None]
    if var:
        sentetik = profil.get("source_kind") == "synthetic"
        bulgular.append(_bulgu("SYNTHETIC" if sentetik else "UNVALIDATED", "warning", "/source_kind",
                               var + ["gazebo_mapping"], "physical evidence",
                               "Keep this record in regression fixtures" if sentetik else
                               "Bağımsız deneyle (E03/E08) doğrulayın", gozlenen=str(profil.get("source_kind"))))
        for u in var:
            dusur(u, "review")

    gozlenen = [s["omega_rad_s"] for s in satirlar if s["omega_rad_s"] is not None]
    return {
        "schema_version": SEMA_SURUMU, "kind": "static_run", "id": profil["run_id"], "revision": revision,
        "profile_sha256": profile_sha256, "input_sha256": input_sha256, "method": "origin-ols-v1",
        "rows": satirlar, "thrust": F_fit, "torque": Q_fit, "paired": cift,
        "omega_observed_max_rad_s": max(gozlenen) if gozlenen else None,
        "omega_rated_max_rad_s": None, "omega_max_rad_s": None, "uncertainty": "unknown",
        "status_by_use": durum, "issues": bulgular,
    }


def csv_raporu(csv_yolu: Path, profil_yolu: Path, revision: str = "r1") -> dict:
    """CAD-to-SIM `static-si-v1` CSV + profil → rapor. Dosya düzeyi hatalar RaporHatasi."""
    girdi, pb = Path(csv_yolu).read_bytes(), Path(profil_yolu).read_bytes()
    profil = json.loads(pb.decode("utf-8"))
    if profil.get("profile_id") != "static-si-v1":
        raise RaporHatasi(f"tanınmayan profile_id {profil.get('profile_id')!r}")
    for alan, izinli in PROFIL_SOZLUGU.items():          # T19: şema dışı yazım (ör. rpm_basis="mekanik") hata
        if profil.get(alan) not in izinli:
            raise RaporHatasi(f"profil {alan}={profil.get(alan)!r}, izinli {sorted(izinli)}")
    metin = girdi.decode("utf-8-sig")
    okuyucu = csv.reader(io.StringIO(metin, newline=""))
    baslik = next(okuyucu)
    izinli = {"run_id", "row_id", "rpm", "thrust_n", "torque_nm"}
    if len(set(baslik)) != len(baslik) or not {"run_id", "row_id", "rpm"} <= set(baslik) \
            or not set(baslik) <= izinli or not ({"thrust_n", "torque_nm"} & set(baslik)):
        raise RaporHatasi(f"başlık static-si-v1 ile uyumsuz: {baslik}")
    satirlar, gorulen = [], set()
    for no, kayit in enumerate(okuyucu, start=2):
        if not kayit or kayit == [""]:
            raise RaporHatasi(f"satır {no}: boş satır")
        if len(kayit) != len(baslik):
            raise RaporHatasi(f"satır {no}: sütun sayısı {len(kayit)} ≠ {len(baslik)}")
        d = dict(zip(baslik, kayit))
        if d["run_id"] != profil["run_id"]:
            raise RaporHatasi(f"satır {no}: run_id {d['run_id']!r}, profil {profil['run_id']!r} (tek koşu)")
        if d["row_id"] in gorulen:
            raise RaporHatasi(f"satır {no}: yinelenen row_id {d['row_id']!r}")
        gorulen.add(d["row_id"])
        satirlar.append({"row_id": d["row_id"], "line": no, "rpm": d["rpm"], "thrust_n": d.get("thrust_n"),
                         "torque_nm": d.get("torque_nm")})
    return static_run_raporu(satirlar, profil, input_sha256=_sha(girdi), profile_sha256=_sha(pb), revision=revision)


def ham_profili(ham: dict) -> dict:
    """drone-v ham tablosundan türetilen profil (CAD-to-SIM alan adlarıyla). source_kind FR-06 sözlüğünden
    `manufacturer_spec` (0.2.0 profil şeması yalnız experiment/synthetic tanır; bu profil o şemaya iddiada bulunmaz)."""
    mekanik = ham.get("rpm_dayanagi") == "mekanik_olcum"
    return {"schema_version": SEMA_SURUMU, "profile_id": "dronev-ham-v1", "run_id": ham["id"][:64],
            "source_kind": "manufacturer_spec", "source_revision": None, "motor_id": ham.get("motor_id"),
            "propeller_id": None, "esc_id": None, "stand_id": None,
            "scope": "single_rotor", "flow": "static",
            "rpm_basis": "mechanical" if mekanik else "unknown",
            "torque_basis": "shaft_magnitude" if ham.get("tork_dayanagi") == "mil_torku" else "unknown",
            "calibration_ref": None, "direction": "unknown",
            "speed_evidence": ham.get("kaynak") if mekanik else None, "license_status": "unknown"}


def ham_raporu(ham_yolu: Path, revision: str = "r1") -> dict:
    """drone-v `veri/ham/<id>.json` → rapor. Satır kimliği r<sıra>, line = satır sırası + 2 (CSV eşdeğeri);
    itki_g gram-kuvvet olarak N'a çevrilir (FR-02 sözlüğü gf → 0.00980665 N)."""
    b = Path(ham_yolu).read_bytes()
    ham = json.loads(b.decode("utf-8"))
    profil = ham_profili(ham)
    satirlar = []
    for i, s in enumerate(ham["satirlar"]):
        F = s.get("itki_g")
        Q = s.get("tork_nm")
        satirlar.append({"row_id": f"r{i + 1}", "line": i + 2, "rpm": None if s.get("rpm") is None else repr(float(
            s["rpm"])), "thrust_n": None if F is None else repr(float(F) * GF_N),
            "torque_nm": None if Q is None else repr(float(Q))})
    pb = json.dumps(profil, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return static_run_raporu(satirlar, profil, input_sha256=_sha(b), profile_sha256=_sha(pb), revision=revision)
