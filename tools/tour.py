"""Phase-8 screen tour: every script through the string viewer, every menu scene by warp; contact sheets per group.

    python -X utf8 tools/tour.py [--jp] [SCENE ...] [--jobs 8]

EN (build/dom_en.nds) -> work/qa/tour/, JP (--jp, the original ROM) -> work/qa/tour_jp/, both as
runs/<scene>/ (emu.py output) and sheets/<scene>_<NN>.png. A script scene runs warp.lua with VIEW=1 (one shot per
page, v<record>_<addr>[_pN].png); its sheets hold the text-box crops of GROUP records each, grouped by record number
so the JP twin of a sheet shows the same records. A menu scene runs its scenes.tsv frame budget and keeps final.png.
Jobs are skipped when their inputs are unchanged (pool.py marker: the scene's script json + engine/font/gfx files).
Exit 1 if any scene failed.
"""
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from skill import SKILL  # noqa: E402

sys.path.insert(0, f"{SKILL}/scripts")
from pool import run_cmd, run_pool  # noqa: E402

BOX = "0,312,256,72"  # bottom-screen name plate + 3-line text box (docs/boxes.tsv dialogue)
GROUP = 12
ENGINE = ["build.py", "tools/arm_patch.py", "tools/font_en.py", "tools/mes.py", "tbl/en.tbl", "gfx/manifest.tsv",
          "tools/debug/warp.lua"]


def scenes():
    rows = [ln.split("\t") for ln in (ROOT / "tools/debug/scenes.tsv").read_text(encoding="utf-8").splitlines()
            if ln and not ln.startswith("#")]
    return {r[0]: int(r[2]) for r in rows}


def key(scene, jp):
    h = hashlib.sha1(b"jp" if jp else b"en")
    files = ENGINE + [f"script/story/{scene}.json", "gfx/out"] if not jp else ["tools/debug/warp.lua"]
    for f in files:
        p = ROOT / f
        for q in sorted(p.rglob("*") if p.is_dir() else [p]):
            if q.is_file():
                h.update(q.read_bytes())
    return h.hexdigest()


def sheets(scene, run, out):
    for old in out.glob(f"{scene}_*.png"):
        old.unlink()
    shots = sorted(run.glob("v*.png"))
    if not shots:  # menu scene
        shutil.copy(run / "final.png", out / f"{scene}_00.png")
        return 0
    groups = {}
    for s in shots:
        groups.setdefault((int(s.name[1:5]) - 1) // GROUP, []).append(s)
    for g, files in groups.items():
        r = subprocess.run([sys.executable, "-X", "utf8", f"{SKILL}/scripts/sheet.py", *map(str, files), "--crop", BOX,
                            "--zoom", "2", "--cols", "2", "--max", "40", "--out", str(out / f"{scene}_{g:02d}.png")],
                           capture_output=True)
        if r.returncode:
            return r.returncode
    return 0


def main(argv):
    jp = "--jp" in argv
    jobs = int(argv[argv.index("--jobs") + 1]) if "--jobs" in argv else 8
    all_scenes = scenes()
    named = [a for a in argv if a in all_scenes] or list(all_scenes)
    rom = ROOT / ("rom/Days of Memories (Japan).nds" if jp else "build/dom_en.nds")
    base = ROOT / ("work/qa/tour_jp" if jp else "work/qa/tour")
    (base / "sheets").mkdir(parents=True, exist_ok=True)
    stories = {p.stem for p in (ROOT / "script/story").glob("*.json")}

    def run(scene):
        out = base / "runs" / scene
        if out.exists():
            shutil.rmtree(out, ignore_errors=True)
        view = scene in stories
        cmd = [sys.executable, "-X", "utf8", f"{SKILL}/scripts/emu.py", str(rom), "--out", str(out),
               "--script", str(ROOT / "tools/debug/warp.lua"), "--var", f"SCENE='{scene}'",
               "--frames", "200000" if view else str(all_scenes[scene] + 300)]
        if view:
            cmd += ["--var", "VIEW=1"]
        out.parent.mkdir(parents=True, exist_ok=True)
        code = run_cmd(cmd, str(base / "runs" / f"{scene}.log"), 3600 if view else 600)
        if code == 0 and view and "VIEW_DONE" not in (out / "log.txt").read_text(encoding="utf-8", errors="replace"):
            code = 3  # the viewer stopped before the last record
        return code or sheets(scene, out, base / "sheets")

    res = run_pool(named, run, workers=jobs, key=lambda s: key(s, jp), marker=lambda s: base / "runs" / s / "done")
    bad = {s: r for s, r in res.items() if r not in ("ok", "skipped")}
    print(f"{len(res) - len(bad)}/{len(res)} scenes ok ({sum(r == 'skipped' for r in res.values())} unchanged)")
    for s, r in sorted(bad.items()):
        print(f"  {s}: {r}")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
