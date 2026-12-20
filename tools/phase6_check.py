"""Phase 6 (Translate) done-when, one command (docs/status.json):

1. `batches.py lint`: every JP line has checked English (or a script/keep_jp.txt reason).
2. Every batch work/tl/bNNN.tsv has a reviewer verdict in docs/review.tsv (`bNNN<TAB>ok|fixed<TAB>note`):
   no Critical/Important left open.
3. Story pass: `qa_gate.py check work/qa/story/manifest.tsv work/qa/story/verdicts` (every chapter ok/fixed).
4. Graphics: `gfx.py check` imports every gfx/manifest.tsv row, and every surveyed char file in gfx/required.txt is
   in the manifest or in gfx/keep_jp.txt with a reason.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from skill import SKILL  # noqa: E402


def run(cmd):
    r = subprocess.run([sys.executable, "-X", "utf8", *cmd], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    tail = (r.stdout + r.stderr).strip().splitlines()[-3:]
    return r.returncode, " | ".join(tail)


def main():
    fails = []
    code, out = run(["tools/batches.py", "lint"])
    print(f"lint: {out}")
    if code:
        fails.append("batches.py lint")

    batches = sorted(p.stem for p in (ROOT / "work/tl").glob("b[0-9][0-9][0-9].tsv"))
    rev = {}
    if (ROOT / "docs/review.tsv").exists():
        for line in (ROOT / "docs/review.tsv").read_text(encoding="utf-8").splitlines():
            cells = line.split("\t")
            if len(cells) >= 2:
                rev[cells[0]] = cells[1]
    missing = [b for b in batches if rev.get(b) not in ("ok", "fixed")]
    print(f"review: {len(batches) - len(missing)}/{len(batches)} batches ok/fixed")
    if missing or not batches:
        fails.append(f"review missing for {missing[:10]}")

    code, out = run([f"{SKILL}/scripts/qa_gate.py", "check", "work/qa/story/manifest.tsv", "work/qa/story/verdicts"])
    print(f"story: {out}")
    if code or not (ROOT / "work/qa/story/manifest.tsv").exists():
        fails.append("story pass")

    code, out = run(["tools/gfx.py", "check"])
    print(f"gfx: {out}")
    if code:
        fails.append("gfx check")
    import gfx
    have = {r["char"] for r in gfx.rows()}
    keep = {line.split("\t")[0] for line in (ROOT / "gfx/keep_jp.txt").read_text(encoding="utf-8").splitlines()
            if line.strip()} if (ROOT / "gfx/keep_jp.txt").exists() else set()
    req = [line.strip() for line in (ROOT / "gfx/required.txt").read_text(encoding="utf-8").splitlines()
           if line.strip() and not line.startswith("#")] if (ROOT / "gfx/required.txt").exists() else []
    left = [c for c in req if c not in have and c not in keep]
    print(f"graphics: {len(req) - len(left)}/{len(req)} surveyed images redrawn or kept")
    if left or not req:
        fails.append(f"graphics not redrawn: {left[:10]}")

    print("FAIL: " + "; ".join(fails) if fails else "phase 6 OK")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
