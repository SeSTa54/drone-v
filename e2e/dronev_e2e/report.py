"""results.json defterlerinden INTEGRATION_TEST_REPORT.md bölümleri üretir (saf Python)."""

from __future__ import annotations

from collections import Counter
from pathlib import Path

from .results import FAIL, PASS, SKIP, load

LABEL = {PASS: "GEÇTİ", FAIL: "KALDI", SKIP: "ATLANDI"}


def _esc(s) -> str:
    return str(s).replace("|", "\\|").replace("\n", " ")


def run_section(data: dict, title: str | None = None, detail: bool = True) -> str:
    run = data.get("run", {})
    env = data.get("environment", {})
    res = data.get("results", [])
    c = Counter(r["status"] for r in res)
    lines = [f"### {title or run.get('label') or run.get('model')}", ""]
    lines.append(f"Model `{run.get('model')}`, airframe {run.get('airframe')}; ortam: "
                 f"{_esc(env.get('run', {}))}. Sonuç: {c.get(PASS, 0)} geçti, {c.get(FAIL, 0)} kaldı, "
                 f"{c.get(SKIP, 0)} atlandı.")
    lines.append("")
    if detail:
        lines += ["| ID | Test | Komut | Beklenen | Gerçek | Durum |", "|---|---|---|---|---|---|"]
        for r in res:
            lines.append(f"| {r['id']} | {_esc(r['name'])} | `{_esc(r['command'])}` | {_esc(r['expected'])} | "
                         f"{_esc(r['actual'])} | **{LABEL[r['status']]}** |")
    else:
        lines += ["| ID | Test | Gerçek (özet) | Durum |", "|---|---|---|---|"]
        for r in res:
            lines.append(f"| {r['id']} | {_esc(r['name'])} | {_esc(r['actual'])[:220]} | **{LABEL[r['status']]}** |")
    lines.append("")
    return "\n".join(lines)


def catalog_matrix(datas: list[dict]) -> str:
    ids = []
    for d in datas:
        for r in d["results"]:
            if r["id"] not in ids:
                ids.append(r["id"])
    head = "| Model | " + " | ".join(ids) + " |"
    sep = "|---|" + "---|" * len(ids)
    rows = [head, sep]
    short = {PASS: "✓", FAIL: "✗", SKIP: "–"}
    for d in datas:
        st = {r["id"]: short[r["status"]] for r in d["results"]}
        rows.append(f"| {d['run'].get('model')} | " + " | ".join(st.get(i, " ") for i in ids) + " |")
    return "\n".join(rows) + "\n\n✓ geçti, ✗ kaldı, – atlandı (geçti sayılmaz).\n"


def load_all(paths: list[Path]) -> list[dict]:
    out = []
    for p in paths:
        p = Path(p)
        f = p / "results.json" if p.is_dir() else p
        if f.exists():
            out.append(load(f))
    return out
