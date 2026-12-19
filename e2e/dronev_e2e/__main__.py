"""Komut satırı:

  python -m dronev_e2e run --px4 ~/src/PX4-Autopilot --model gz_x500 --airframe 4001 --out /tmp/e2e/x500
  python -m dronev_e2e run ... --static-only            # yalnız px4_msgs + dönüşüm (SITL'siz)
  python -m dronev_e2e ozet DIR [DIR...]                # defterlerden Markdown tablo
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="dronev_e2e")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="tek modelde uçtan uca entegrasyon testleri")
    r.add_argument("--px4", default="~/src/PX4-Autopilot")
    r.add_argument("--px4-msgs", default="", help="px4_msgs share klasörü (varsayılan: AMENT_PREFIX_PATH)")
    r.add_argument("--model", required=True, help="PX4_SIM_MODEL, ör. gz_x500")
    r.add_argument("--airframe", type=int, required=True, help="PX4_SYS_AUTOSTART")
    r.add_argument("--out", required=True)
    r.add_argument("--label", default="")
    r.add_argument("--backend", choices=["gz", "sih"], default="gz")
    r.add_argument("--world", default="default")
    r.add_argument("--no-gui", action="store_true")
    r.add_argument("--domain", type=int, default=0)
    r.add_argument("--port", type=int, default=8888)
    r.add_argument("--rest-s", type=float, default=10.0)
    r.add_argument("--qgc-target", default="", help="QGC'nin çalıştığı makinenin IP'si (T08)")
    r.add_argument("--static-only", action="store_true")
    r.add_argument("--px4-param", action="append", default=[], metavar="AD=DEGER",
                   help="PX4_PARAM_<AD> ile çalışma zamanı parametresi (varsayılan NAV_DLL_ACT=0, GCS'siz hazır olma)")
    o = sub.add_parser("ozet", help="results.json defterlerinden Markdown")
    o.add_argument("dirs", nargs="+")
    o.add_argument("--matris", action="store_true")
    o.add_argument("--metrik", action="store_true", help="modeller arası ölçüm tablosu")
    a = ap.parse_args(argv)
    if a.cmd == "run":
        from .runner import main_run

        return main_run(a)
    from .report import catalog_matrix, load_all, metrics_table, run_section

    datas = load_all([Path(d) for d in a.dirs])
    if a.metrik:
        sys.stdout.write(metrics_table(datas))
    elif a.matris:
        sys.stdout.write(catalog_matrix(datas))
    else:
        for d in datas:
            sys.stdout.write(run_section(d) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
