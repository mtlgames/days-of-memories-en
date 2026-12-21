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
import json
import re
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
CHOICE_BOX = "0,192,256,168"  # bottom-screen choice menu (op 1: up to 5 options + star cursor)
GROUP = 30
CHOICE_GROUP = 16
ENGINE = ["build.py", "tools/arm_patch.py", "tools/font_en.py", "tools/mes.py", "tbl/en.tbl", "gfx/manifest.tsv",
          "tools/debug/warp.lua"]


def story_record_ops(scene):
    """Return [op, ...] (0=dialogue, 1=choice) in file order for story script `scene`, or None for menus."""
    p = ROOT / f"script/story/{scene}.json"
    if not p.is_file():
        return None
    doc = json.loads(p.read_text(encoding="utf-8"))
    ops, seen = [], set()
    for e in doc["entries"]:
        a = e["addr"]
        if a not in seen:
            seen.add(a)
            ops.append(int(e.get("op", 0)))
    return ops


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


def _shot_key(p: Path):
    m = re.match(r"v(\d+)_[0-9A-Fa-f]+(?:_p(\d+))?\.png$", p.name)
    return (int(m.group(1)), int(m.group(2) or 1)) if m else (999999, 0)


def sheets(scene, run, out):
    for old in list(out.glob(f"{scene}_[0-9][0-9]*.png")) + list(out.glob(f"{scene}_ch_[0-9][0-9]*.png")):
        old.unlink()
    shots = sorted(run.glob("v*.png"), key=_shot_key)
    if not shots:  # menu scene
        shutil.copy(run / "final.png", out / f"{scene}_00.png")
        return 0
    ops = story_record_ops(scene)
    n_real = len(ops) if ops is not None else 999999
    dlg_groups, ch_shots = {}, []
    for s in shots:
        k = int(s.name[1:5])
        if k > n_real:  # drop any warp.lua EOF-overrun garbage shots
            continue
        if ops is not None and ops[k - 1] == 1:
            ch_shots.append(s)
        else:
            dlg_groups.setdefault((k - 1) // GROUP, []).append(s)
    for g, files in dlg_groups.items():
        r = subprocess.run([sys.executable, "-X", "utf8", f"{SKILL}/scripts/sheet.py", *map(str, files), "--crop", BOX,
                            "--zoom", "2", "--cols", "2", "--max", "80", "--out", str(out / f"{scene}_{g:02d}.png")],
                           capture_output=True)
        if r.returncode:
            return r.returncode
    for g in range(0, len(ch_shots), CHOICE_GROUP):
        files = ch_shots[g:g + CHOICE_GROUP]
        r = subprocess.run([sys.executable, "-X", "utf8", f"{SKILL}/scripts/sheet.py", *map(str, files), "--crop",
                            CHOICE_BOX, "--zoom", "2", "--cols", "2", "--max", str(CHOICE_GROUP),
                            "--out", str(out / f"{scene}_ch_{g // CHOICE_GROUP:02d}.png")],
                           capture_output=True)
        if r.returncode:
            return r.returncode
    return 0


def ensure_boot_states(rom, base):
    """Create 3 fresh savestates at name_confirm_dom{1,2,3} for this ROM so story VIEW=1 runs skip ~700 boot frames."""
    states = {}
    for g in (1, 2, 3):
        st = base / f"boot_dom{g}.dst"
        if not st.exists() or st.stat().st_mtime < rom.stat().st_mtime:
            out = base / f"_boot_dom{g}"
            shutil.rmtree(out, ignore_errors=True)
            cmd = [sys.executable, "-X", "utf8", f"{SKILL}/scripts/emu.py", str(rom), "--out", str(out),
                   "--script", str(ROOT / "tools/debug/warp.lua"), "--var", f"SCENE='name_confirm_dom{g}'",
                   "--frames", "1100", "--state-out", str(st)]
            r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
            if r.returncode or not st.exists():
                raise SystemExit(f"boot state dom{g} failed: {r.stdout[-300:]}\n{r.stderr[-300:]}")
        states[g] = st
    return states


def main(argv):
    jp = "--jp" in argv
    retile = "--retile" in argv
    jobs = int(argv[argv.index("--jobs") + 1]) if "--jobs" in argv else 8
    all_scenes = scenes()
    named = [a for a in argv if a in all_scenes] or [s for s in all_scenes if "@" not in s]
    rom = ROOT / ("rom/Days of Memories (Japan).nds" if jp else "build/dom_en.nds")
    base = ROOT / ("work/qa/tour_jp" if jp else "work/qa/tour")
    (base / "sheets").mkdir(parents=True, exist_ok=True)
    if retile:
        from concurrent.futures import ThreadPoolExecutor
        def _rt(s):
            run_dir = base / "runs" / s
            return (s, sheets(s, run_dir, base / "sheets") if run_dir.is_dir() else 1)
        with ThreadPoolExecutor(jobs) as ex:
            res = dict(ex.map(_rt, named))
        bad = {s: r for s, r in res.items() if r != 0}
        print(f"retiled {len(res) - len(bad)}/{len(res)} scenes")
        return 1 if bad else 0
    if not jp and (ROOT / "build/strings.tsv").exists():
        (base / "runs").mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / "build/strings.tsv", base / "runs/strings.tsv")
    stories = {p.stem for p in (ROOT / "script/story").glob("*.json")}
    boot_states = ensure_boot_states(rom, base) if any(s in stories for s in named) else {}

    def run(scene):
        out = base / "runs" / scene
        view = scene in stories
        ops = story_record_ops(scene) if view else None

        def _invoke(use_state: bool) -> int:
            if out.exists():
                shutil.rmtree(out, ignore_errors=True)
            cmd = [sys.executable, "-X", "utf8", f"{SKILL}/scripts/emu.py", str(rom), "--out", str(out),
                   "--script", str(ROOT / "tools/debug/warp.lua"), "--var", f"SCENE='{scene}'",
                   "--frames", "200000" if view else str(all_scenes[scene] + 300)]
            if view:
                g = int(scene[3])
                if use_state:
                    cmd += ["--state-in", str(boot_states[g]), "--var", "FROM_CONFIRM=1"]
                cmd += ["--var", "VIEW=1", "--var", f"VIEW_TO={len(ops)}"]
            out.parent.mkdir(parents=True, exist_ok=True)
            code = run_cmd(cmd, str(base / "runs" / f"{scene}.log"), 3600 if view else 600)
            if code == 0 and view:
                log_txt = (out / "log.txt").read_text(encoding="utf-8", errors="replace")
                if "VIEW_DONE" not in log_txt:
                    return 3
                m = re.search(r"VIEW_START \S+ records (\d+)", log_txt)
                got = int(m.group(1)) if m else -1
                if got not in (len(ops), len(ops) + 1):
                    return 4  # warp raced overlay load and opened default script
            return code

        code = _invoke(use_state=view)
        if code == 4 and view:
            code = _invoke(use_state=False)  # cold-boot retry avoids savestate overlay race
        return code or sheets(scene, out, base / "sheets")

    res = run_pool(named, run, workers=jobs, key=lambda s: key(s, jp), marker=lambda s: base / "runs" / s / "done")
    bad = {s: r for s, r in res.items() if r not in ("ok", "skipped")}
    print(f"{len(res) - len(bad)}/{len(res)} scenes ok ({sum(r == 'skipped' for r in res.values())} unchanged)")
    for s, r in sorted(bad.items()):
        print(f"  {s}: {r}")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
