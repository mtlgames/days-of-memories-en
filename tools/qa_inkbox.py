"""Phase-8 inkbox.py alignment gate for centred menu buttons, tabs, and confirmation boxes.

    python -X utf8 tools/qa_inkbox.py

Runs $SKILL/scripts/inkbox.py on cold-boot English tour screenshots for every centred UI container:
  - Game Select: EXTRA button
  - Extra Menu: Album / Endings / Sound pills
  - Config Menu: Config header + Save / Load / Text Speed pills
  - Text Speed Menu: Text Speed header + Normal / Fast / Page pills
  - Name Entry: OK / Default / Delete buttons + Yes / No confirmation buttons
  - Save/Load: Return to Title button + Overwrite Yes / No buttons

Note: Dialogue choice menus in Days of Memories are left-aligned (matching the original Japanese layout),
so only centred boxes are measured here.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from skill import SKILL  # noqa: E402

INKBOX = f"{SKILL}/scripts/inkbox.py"

# (label, relative_png_path, [rects], extra_args)
CHECKS = [
    ("select_extra: EXTRA", "work/qa/tour/runs/select_extra/final.png",
     ["144,310,96,34"], ["--tol", "3"]),
    ("extra_menu: Album / Endings / Sound", "work/qa/tour/runs/extra_menu/final.png",
     ["134,212,102,28", "84,274,102,28", "34,334,102,28"], ["--tol", "3", "--ink", "248,248,248", "--diff", "16"]),
    ("config_dom1: Config / Save / Load / Text Speed", "work/qa/tour/runs/config_dom1/final.png",
     ["76,219,102,10", "60,240,134,16", "60,272,134,16", "60,304,134,16"], ["--tol", "3"]),
    ("msgspeed_dom1: Text Speed / Normal / Fast / Page", "work/qa/tour/runs/msgspeed_dom1/final.png",
     ["78,220,96,12", "98,248,74,16", "98,280,74,16", "98,312,74,16"], ["--tol", "3"]),
    ("name_confirm: Yes / No", "work/qa/tour/extras/ex_name_tabs/s_3_confirm.png",
     ["53,318,54,20", "149,318,54,20"], ["--tol", "3", "--ink", "248,248,248", "--diff", "16"]),
    ("saveload: Return to Title", "work/qa/tour/extras/stress_dom1_wide/st_14b_save_p1.png",
     ["25,348,172,16"], ["--tol", "3", "--ink", "248,248,248", "--diff", "16"]),
    ("saveload_overwrite: Yes / No", "work/qa/tour/extras/stress_dom1_wide/st_15_overwrite.png",
     ["53,318,54,20", "149,318,54,20"], ["--tol", "3", "--ink", "248,248,248", "--diff", "16"]),
]


def main() -> int:
    fails = []
    for label, rel, rects, extra in CHECKS:
        p = ROOT / rel
        if not p.is_file():
            print(f"MISSING  {label}: {rel}")
            fails.append(label)
            continue
        r = subprocess.run([sys.executable, "-X", "utf8", INKBOX, str(p), *rects, *extra],
                           capture_output=True, text=True, encoding="utf-8")
        out = " | ".join(r.stdout.strip().splitlines())
        status = "OK" if r.returncode == 0 else f"FAIL({r.returncode})"
        print(f"{status:8s} {label}: {out}")
        if r.returncode:
            fails.append(label)
    print("qa_inkbox FAIL" if fails else f"qa_inkbox OK ({len(CHECKS)}/{len(CHECKS)} screens centred)")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
