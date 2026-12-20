# Days of Memories (NDS) English translation

Skill: translate-retro-game; `python tools/skill.py` prints its folder. Read its SKILL.md before ROM, text or QA work. `"$(python tools/skill.py)"` works in bash and PowerShell; never paste a `plugins/cache/<hash>` path.

## Commands (run from repo root)
- Hooks:    `git config core.hooksPath tools/hooks` (once per clone)
- Build:    `python -X utf8 build.py`        -> build/dom_en.nds (checks the dump against `rom.sha1` first)
- Check:    `python -X utf8 tools/check.py`  (tests + lint; the pre-commit hook runs this)
- Smoke:    `python -X utf8 "$(python tools/skill.py)/scripts/emu.py" build/dom_en.nds --out work/qa/smoke --route tools/routes/boot.txt --smoke`
- Warp:     `python -X utf8 "$(python tools/skill.py)/scripts/emu.py" build/dom_en.nds --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='<name>'" --frames 1500 --sheet` (scenes: `tools/debug/scenes.tsv`: every menu, every script by name, `<script>@<hex offset>` for one string; never ask the user to play to a scene)
- Viewer:   the warp line with a script scene plus `--var VIEW=1 [--var VIEW_FROM=n --var VIEW_TO=m] --frames 200000`: every text/choice record in the game's box (`docs/re/debug.md`)
- States:   `python -X utf8 tools/debug/phase2_check.py` (all scenes into `work/states` from cold boots, edited saves via `tools/debug/save.py`, viewer check)
- Release:  `python -X utf8 tools/release.py --version X.Y` (patch + verify; never publish without the user)

## Paths
- Original ROM: `rom/Days of Memories (Japan).nds` (gitignored; SHA-1 in `rom.sha1`, checked by `tools/check_rom.py`). Emulator: this repo's own DeSmuME QA fork in `tools/desmume/` (qa-5, gitignored; version and URL in its `SOURCE.txt`). Savestates: `work/states/`.
- Text: `script/` (<format>). Tables: `tbl/`. Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: dispatch the plugin's agent types (translator, reviewer, visual-qa, playtester, graphics) as `translate-retro-game:<type>`, never general-purpose.
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`); reproduce in the emulator, fix, commit with `Fixes #N`, update `docs/status.md`.

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
