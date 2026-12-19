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


def _m(d: dict, tid: str) -> dict:
    for r in d["results"]:
        if r["id"] == tid:
            return r
    return {}


def metrics_table(datas: list[dict]) -> str:
    """Modeller arası karşılaştırma: gecikme, offboard tutma hatası, RTF, CPU, RAM, yönelim farkı."""
    head = ("| Model | ack p95 (ms) | servis p50 (ms) | A tutma xy/z maks (m) | B tutma xy/z maks (m) | akış kesme→kip (s) "
            "| iniş+disarm (s) | RTF ort/min | sistem CPU p50 (%) | RAM maks (GB) | gz_gui/gz_server/px4/agent CPU p50 (%) "
            "| T06b konum hatası (m) | T06c yer/A2 (°) | Δp baro (hPa) |")
    rows = [head, "|" + "---|" * 14]
    for d in datas:
        t02 = _m(d, "T02").get("metrics", {})
        t07 = _m(d, "T07").get("metrics", {})
        t09 = _m(d, "T09").get("metrics", {})
        t6b = _m(d, "T06b").get("metrics", {})
        t6c = _m(d, "T06c").get("metrics", {})
        ha, hb = t07.get("hold_A", {}), t07.get("hold_B", {})
        res = t09.get("resources", {})
        pc = res.get("per_component", {})
        rtf = t09.get("gz", {}).get("rtf", {})

        def cpu(k, pc=pc):
            return pc.get(k, {}).get("cpu_pct", {}).get("p50", "–")

        def f(v, n=3):
            return "–" if v is None else (round(v, n) if isinstance(v, (int, float)) else v)

        baro = _m(d, "T04c-mav").get("actual", "")
        dp = baro.split("Δp=")[1].split(" ")[0].rstrip(",") if "Δp=" in baro else "–"
        att = t6c.get("att_err_deg", {})
        rows.append(
            f"| {d['run'].get('model')} | {f(t02.get('ack_latency_ms', {}).get('p95'), 1)} "
            f"| {f(t02.get('service', {}).get('gecikme_ms', {}).get('p50'), 1)} "
            f"| {f(ha.get('xy_max'))}/{f(ha.get('z_max'))} | {f(hb.get('xy_max'))}/{f(hb.get('z_max'))} "
            f"| {f(t07.get('offboard_loss_exit_s'), 2)} | {f(t07.get('land_s'), 1)} "
            f"| {f(rtf.get('mean'), 2)}/{f(rtf.get('min'), 2)} | {f(res.get('sys_cpu_pct', {}).get('p50'), 1)} "
            f"| {f(res.get('sys_mem_used_gb', {}).get('max'), 2)} "
            f"| {cpu('gz_gui')}/{cpu('gz_server')}/{cpu('px4')}/{cpu('xrce_agent')} "
            f"| {f(t6b.get('pos_err_m'))} | {f(att.get('yer'), 1)}/{f(att.get('A2'), 1)} | {dp} |"
        )
    return "\n".join(rows) + "\n"
