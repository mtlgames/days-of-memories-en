"""Phase-8 extended graphics, root-text coverage, and stress-save QA runner.

    python -X utf8 tools/qa_extras.py [--jp] [--jobs 4] [--only CASE ...]

Runs tools/debug/qa_extras.lua from cold boots for:
  - All 67 eplace* location banners (banners_dom1..3, top-screen zoomed contact sheets)
  - All 23 heroine nameplates + 24 dom*chara profiles (heroines_dom1..3)
  - All unlocked Ending List pages + endtitledom1..3 (endings_dom1..3)
  - All unlocked Sound List pages + soundnamedom1..3 (sounds_dom1..3)
  - Full staff roll credits + orochiendroll + extraopen check (credits_full)
  - Name entry Kana/Kanji & A-Z tabs + Given + Confirm (name_tabs)
  - MapMove off/on tag states (mapmove_dom1..3_states)
  - Epilogue Afterward HUD label (afterward_hud)
  - Stress saves (EN only): widest 48-px ASCII names (WWWWWW), 1-letter names (A/I), full 3-page save slots across
    DoM1/DoM2/DoM3, verified via --sav cold boots through Continue -> dialogue -> Backlog/Config/Save/Load/MsgSpeed.

Writes sheets into work/qa/tour/sheets/ (or tour_jp/sheets/ for --jp) and logs (with GetMesString TEXT <hex> lines
for EN) into work/qa/tour/extras/<case>/log.txt.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from skill import SKILL  # noqa: E402
import strings  # noqa: E402

sys.path.insert(0, f"{SKILL}/scripts")
from pool import run_cmd, run_pool  # noqa: E402

PY = [sys.executable, "-X", "utf8"]


def make_stress_saves(rom_en: Path) -> list[tuple[str, int, Path]]:
    """Create fresh English base saves (cold boot field_dom1..3) and build stress_*.dsv fixtures."""
    saves = ROOT / "work/saves"
    saves.mkdir(parents=True, exist_ok=True)
    for g in (1, 2, 3):
        base = saves / f"en_dom{g}_base.dsv"
        if not base.exists() or base.stat().st_mtime < rom_en.stat().st_mtime:
            out = ROOT / f"work/qa/en_base_dom{g}"
            shutil.rmtree(out, ignore_errors=True)
            cmd = PY + [
                f"{SKILL}/scripts/emu.py", str(rom_en), "--out", str(out),
                "--script", str(ROOT / "tools/debug/warp.lua"),
                "--var", f"SCENE='field_dom{g}'", "--frames", "1600",
            ]
            r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
            dsv = out / f"{rom_en.stem}.dsv"
            if r.returncode or not dsv.exists():
                raise SystemExit(f"failed to generate EN base save for DoM{g}: {r.stdout[-300:]}\n{r.stderr[-300:]}")
            shutil.copy(dsv, base)

    specs = [
        ("stress_dom1_wide", 1, ["--ascii-surname", "WWWWWW", "--ascii-given", "WWWWWW", "--fill-slots", "--vary-times"]),
        ("stress_dom1_short", 1, ["--ascii-surname", "A", "--ascii-given", "I", "--fill-slots"]),
        ("stress_dom2_wide", 2, ["--ascii-surname", "WWWWWW", "--ascii-given", "WWWWWW", "--fill-slots"]),
        ("stress_dom3_wide", 3, ["--ascii-surname", "WWWWWW", "--ascii-given", "WWWWWW", "--fill-slots", "--vary-times"]),
    ]
    out_list = []
    for name, g, args in specs:
        dst = saves / f"{name}.dsv"
        cmd = PY + ["tools/debug/save.py", "edit", str(saves / f"en_dom{g}_base.dsv"), str(dst), "--game", str(g), *args]
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(f"save.py failed for {name}: {r.stdout} {r.stderr}")
        out_list.append((name, g, dst))
    return out_list


def make_sheet(shots: list[Path], out: Path, crop: str | None = None, zoom: int = 1, cols: int = 4, max_tiles: int = 64) -> int:
    if not shots:
        return 1
    cmd = PY + [f"{SKILL}/scripts/sheet.py", *map(str, shots), "--cols", str(cols), "--max", str(max_tiles), "--out", str(out)]
    if crop:
        cmd += ["--crop", crop]
    if zoom > 1:
        cmd += ["--zoom", str(zoom)]
    else:
        cmd += ["--div", "1"]
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True)
    return r.returncode


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--jp", action="store_true")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--only", nargs="*", default=[])
    a = ap.parse_args(argv)

    rom = ROOT / ("rom/Days of Memories (Japan).nds" if a.jp else "build/dom_en.nds")
    base = ROOT / ("work/qa/tour_jp" if a.jp else "work/qa/tour")
    exdir = base / "extras"
    sheets = base / "sheets"
    exdir.mkdir(parents=True, exist_ok=True)
    sheets.mkdir(parents=True, exist_ok=True)

    sigs_lua = exdir / "root_sigs.lua"
    if not a.jp:
        strings.write_strings(ROOT / "build/strings.tsv")
        shutil.copy(ROOT / "build/strings.tsv", exdir / "strings.tsv")
        strings.write_root_sigs_lua(sigs_lua, rom)

    # (case_name, mode, game, frames, sav_path_or_None, log_root, crop, zoom, cols, max_tiles)
    cases: list[tuple] = [
        ("ex_banners_dom1", "banners", 1, 3500, None, False, "0,0,160,32", 2, 4, 64),
        ("ex_banners_dom2", "banners", 2, 3000, None, False, "0,0,160,32", 2, 4, 64),
        ("ex_banners_dom3", "banners", 3, 2800, None, False, "0,0,160,32", 2, 4, 64),
        ("ex_heroines_dom1", "heroines", 1, 3000, None, True, None, 2, 2, 4),
        ("ex_heroines_dom2", "heroines", 2, 3000, None, True, None, 2, 2, 4),
        ("ex_heroines_dom3", "heroines", 3, 3000, None, True, None, 2, 2, 4),
        ("ex_endings_dom1", "endings", 1, 3000, None, True, None, 2, 2, 6),
        ("ex_endings_dom2", "endings", 2, 3000, None, True, None, 2, 2, 4),
        ("ex_endings_dom3", "endings", 3, 3000, None, True, None, 2, 2, 4),
        ("ex_sounds_dom1", "sounds", 1, 2800, None, True, None, 2, 2, 4),
        ("ex_sounds_dom2", "sounds", 2, 2800, None, True, None, 2, 2, 4),
        ("ex_sounds_dom3", "sounds", 3, 2800, None, True, None, 2, 2, 4),
        ("ex_name_tabs", "name_tabs", 1, 2800, None, True, None, 2, 2, 4),
        ("ex_mapmove_dom1", "mapmove_states", 1, 2800, None, True, None, 2, 2, 4),
        ("ex_mapmove_dom2", "mapmove_states", 2, 2800, None, True, None, 2, 2, 4),
        ("ex_mapmove_dom3", "mapmove_states", 3, 2800, None, True, None, 2, 2, 4),
        ("ex_afterward_hud", "afterward_hud", 1, 2400, None, False, None, 2, 1, 4),
        ("ex_credits", "credits", 1, 16000, None, True, None, 2, 2, 6),
        ("ex_credits_dom2", "credits", 2, 16000, None, True, None, 2, 2, 6),
        ("ex_credits_dom3", "credits", 3, 16000, None, True, None, 2, 2, 6),
        ("ex_credits_bad", "credits_bad", 1, 16000, None, True, None, 2, 2, 6),
        ("ex_credits_orochi", "credits_orochi", 2, 16000, None, True, None, 2, 2, 6),
        ("ex_locked_dom1", "locked_extra", 1, 3500, None, True, None, 2, 2, 4),
        ("ex_locked_dom2", "locked_extra", 2, 3500, None, True, None, 2, 2, 4),
        ("ex_locked_dom3", "locked_extra", 3, 3500, None, True, None, 2, 2, 4),
        ("ex_locked_snd1", "locked_sounds", 1, 3500, None, True, None, 2, 1, 4),
        ("ex_locked_snd2", "locked_sounds", 2, 3500, None, True, None, 2, 1, 4),
        ("ex_locked_snd3", "locked_sounds", 3, 3500, None, True, None, 2, 1, 4),
    ]

    if not a.jp:
        need_stress = not a.only or any(x.startswith("stress_") for x in a.only)
        if need_stress:
            for sname, g, spath in make_stress_saves(rom):
                cases.append((sname, "stress", g, 6000, spath, True, None, 2, 2, 6))

    if a.only:
        cases = [c for c in cases if c[0] in a.only]

    by_name = {c[0]: c for c in cases}

    def run_case(name: str) -> int:
        from PIL import Image
        _, mode, g, frames, sav, log_root, crop, zoom, cols, max_tiles = by_name[name]
        out = exdir / name
        shutil.rmtree(out, ignore_errors=True)
        for old in list(sheets.glob(f"{name}.png")) + list(sheets.glob(f"{name}_[0-9]*.png")) + list(sheets.glob(f"{name}_*_zoom*.png")):
            old.unlink()
        cmd = PY + [
            f"{SKILL}/scripts/emu.py", str(rom), "--out", str(out),
            "--script", str(ROOT / "tools/debug/qa_extras.lua"),
            "--var", f"MODE='{mode}'", "--var", f"GAME={g}",
            "--frames", str(frames),
        ]
        if sav is not None:
            cmd += ["--sav", str(sav)]
        if log_root and not a.jp:
            cmd += ["--debugger", "--var", "LOG_ROOT=1", "--var", f"SIGS_LUA=[[{(sigs_lua).as_posix()}]]"]
        code = run_cmd(cmd, str(exdir / f"{name}.log"), 900)
        if code:
            return code
        shots = sorted(p for p in out.glob("*.png") if p.name != "final.png")
        if mode.startswith("credits"):
            shots = [p for p in shots if max(max(Image.open(p).convert("RGB").getextrema()[c]) for c in range(3)) > 16]
        if not shots:
            return 2
        rc = make_sheet(shots, sheets / f"{name}.png", crop=crop, zoom=zoom, cols=cols, max_tiles=max_tiles)
        if rc:
            return rc
        # For stress saves, also create zoomed crops of the dialogue nameplates/text and save/load slots
        if mode == "stress":
            dlg = [p for p in shots if "_dlg" in p.name]
            sl = [p for p in shots if "_save_" in p.name or "_load_" in p.name]
            if dlg:
                rc = make_sheet(dlg, sheets / f"{name}_dlg_zoom.png", crop="0,312,256,72", zoom=2, cols=2)
                if rc:
                    return rc
            if sl:
                rc = make_sheet(sl, sheets / f"{name}_slots_zoom.png", crop="0,192,256,192", zoom=2, cols=2)
                if rc:
                    return rc
        return 0

    res = run_pool(list(by_name), run_case, workers=a.jobs)
    bad = {k: v for k, v in res.items() if v not in ("ok", "skipped")}
    print(f"{len(res) - len(bad)}/{len(res)} extra cases ok")
    for k, v in sorted(bad.items()):
        print(f"  {k}: {v}")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
