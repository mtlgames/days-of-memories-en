"""Phase 5 gate: export work/text.tsv, run skill boxes.py width gate, ARM/VWF unit tests, and batches.py check."""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import skill  # noqa: E402

SCRIPT_DIR = ROOT / "script"
BOXES_TSV = ROOT / "docs" / "boxes.tsv"
TEXT_TSV = ROOT / "work" / "text.tsv"

TOKEN_RE = re.compile(r"\{[^\}\n]*\}|\[[0-9A-Fa-f]{2}\]")


def box_group(entry: dict) -> str:
    """Map a script entry to its exact measured screen-layout group in docs/boxes.tsv."""
    eid = entry["id"]
    box = entry.get("box", "")
    if box == "prompt":
        return "prompt_mapmove" if eid.startswith("mapmove@") else "prompt_dialog"
    if box == "saveload":
        idx = entry.get("index", 99)
        return "saveload_slot" if idx < 12 else "prompt_dialog"
    return box


def _as_drawn(text: str) -> str:
    """Strip control codes (keeping \\n for {n}/{H}/{W}/{r}) and expand {P}/{P11}/{P22} to widest names."""
    if not text:
        return ""
    s = text.replace("{P11}", "Murakami").replace("{P22}", "Dainosuke").replace("{P}", "Murakami")
    s = s.replace("{n}", "\\n").replace("{H}", "\\n").replace("{W}", "\\n").replace("{r}", "\\n")
    return TOKEN_RE.sub("", s).replace("\t", " ")


def export_text_tsv(out_path: Path = TEXT_TSV) -> int:
    rows = []
    for sub in ("root", "story"):
        d = SCRIPT_DIR / sub
        if not d.is_dir():
            continue
        for p in sorted(d.glob("*.json")):
            doc = json.loads(p.read_text(encoding="utf-8"))
            for e in doc["entries"]:
                if e.get("data"):
                    continue
                grp = box_group(e)
                jp = _as_drawn(e.get("jp", ""))
                en = _as_drawn(e.get("en", ""))
                rows.append(f"{e['id']}\t{grp}\t{jp}\t{en}")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
    return len(rows)


def main() -> int:
    count = export_text_tsv()
    print(f"exported {count} entries to {TEXT_TSV.relative_to(ROOT)}")

    steps = [
        [sys.executable, "-X", "utf8", str(Path(skill.SKILL) / "scripts" / "boxes.py"), str(TEXT_TSV), str(BOXES_TSV), "--root", str(ROOT)],
        [sys.executable, "-X", "utf8", "-m", "pytest", "-q", "tests/test_arm_patch.py"],
        [sys.executable, "-X", "utf8", "tools/batches.py", "check"],
    ]
    for cmd in steps:
        r = subprocess.run(cmd, cwd=ROOT)
        if r.returncode != 0:
            print(f"FAILED: {' '.join(cmd)}", file=sys.stderr)
            return r.returncode
    print("phase 5 check ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
