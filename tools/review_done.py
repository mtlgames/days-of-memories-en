"""Finish reviewed batches: check, merge into script/, file Minors in docs/polish.md, record docs/review.tsv.

    python -X utf8 tools/review_done.py b001 b002 ...

Run after work/review/bNNN.report.md exists and its Critical/Important findings were applied (docs/fixer-brief.md).
Verdict: `ok` when the report lists no Critical/Important finding, else `fixed`. A batch that fails check is skipped.
"""
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REVIEW, POLISH = ROOT / "docs/review.tsv", ROOT / "docs/polish.md"


def findings(text):
    """{section: [item lines]} for Critical / Important / Minor; 'None' lines are not findings."""
    out, cur = {"Critical": [], "Important": [], "Minor": []}, None
    for line in text.splitlines():
        if m := re.match(r"#{2,4}\s*(Critical|Important|Minor)\b", line.strip()):
            cur = m.group(1)
        elif re.match(r"#{2,4}\s", line.strip()):
            cur = None
        elif cur and line.lstrip().startswith("- ") and not re.match(r"-\s*\**none", line.strip(), re.I):
            out[cur].append(line.strip()[2:])
    return out


def run(*cmd):
    r = subprocess.run([sys.executable, "-X", "utf8", "tools/batches.py", *cmd], cwd=ROOT, capture_output=True,
                       text=True, encoding="utf-8")
    return r.returncode, (r.stdout + r.stderr).strip()


def main(batches):
    rev = {}
    if REVIEW.exists():
        rev = {ln.split("\t")[0]: ln for ln in REVIEW.read_text(encoding="utf-8").splitlines() if ln.strip()}
    polish = POLISH.read_text(encoding="utf-8") if POLISH.exists() else "# Polish pass\n\nDeferred Minor findings.\n"
    for b in batches:
        report = ROOT / f"work/review/{b}.report.md"
        if not report.exists():
            print(f"{b}: no report")
            continue
        code, out = run("merge", b)
        if code:
            print(f"{b}: merge failed: {out[-300:]}")
            continue
        f = findings(report.read_text(encoding="utf-8"))
        n = len(f["Critical"]) + len(f["Important"])
        rev[b] = f"{b}\t{'fixed' if n else 'ok'}\t{n} critical/important applied or rejected, {len(f['Minor'])} minor"
        if f"## {b}\n" not in polish:
            polish += f"\n## {b}\n" + "".join(f"- [ ] {m}\n" for m in f["Minor"])
        print(f"{b}: {rev[b].split(chr(9), 1)[1]} | {out.splitlines()[-1]}")
    REVIEW.write_text("".join(rev[k] + "\n" for k in sorted(rev)), encoding="utf-8", newline="\n")
    for _ in range(10):  # qa_gate verdict (story pass) may hold the file for a moment on Windows
        try:
            POLISH.write_text(polish, encoding="utf-8", newline="\n")
            break
        except OSError:
            time.sleep(2)
    else:
        sys.exit("docs/polish.md stayed locked: re-run to file the Minors")


if __name__ == "__main__":
    main(sys.argv[1:])
