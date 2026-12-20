# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 6. Translate (phase 5 engine spike & marker build passed 2026-12-21: `tools/phase5_check.py` exit 0, `boxes.py` 0 problems across all 12 measured text groups with proof shots in `docs/screenshots/boxes/`, 121-glyph VWF font + ARM9/OV1/OV3 hooks + glyph torture test + Name Entry edit & filled Save/Load + 32-bit `op 0x29` jump verified in DeSmuME). Last build: `build/dom_en.nds` (SHA-1 `76be0ad95d4e527fe25304ad0d5438d7ea1e9425`, smoke ok).
- **Done:**
  - Step 0: hooks (`tools/hooks/pre-commit`, CHECK=`tools/check.py`), `rom.sha1`, DeSmuME QA fork qa-5 in `tools/desmume/`, selfcheck ok, boot route `tools/routes/boot.txt`, `doctor.py` all PASS, `docs/decisions.md` D1–D7.
  - Phase 1 (Research and recon): complete verified RE in `docs/re/` (`rom_map.md`, `font.md`, `text.md`, `graphics.md`, `README.md`).
  - Phase 2 (Debug tool): `tools/debug/warp.lua`, `tools/debug/scenes.tsv` (909 rows), `tools/debug/save.py`, `tools/debug/phase2_check.py`, `docs/re/debug.md`.
  - Phase 3 (Identity build): `tools/ndsrom.py`, `tools/lz10.py`, `build.py` identity mode, `tests/test_identity.py`.
  - Phase 4 (Extract): `tools/tbl.py`, `tools/gen_tbl.py` -> `tbl/jp.tbl`, `tools/mes.py`, `tools/extract.py` -> `script/root/` (18 files) + `script/story/` (853 files, 39,876 total entries), `tools/batches.py`, `tests/test_extract.py`.
  - Phase 5 (Engine spike and marker build): original MIT proportional VWF font (`tools/font_en.py` -> `tbl/en.tbl`, `tbl/vwf_widths.tsv`, 121 glyphs in `/Font_DOM.nbfc` rows `0xD1..0xD4`, `docs/fonts.md`); resident autoload hook at `0x021EE4A0` (`tools/arm_patch.py`, `tests/test_arm_patch.py`): VWF widths + kinsoku bypass, pixel-exact `\P`/`\P11`/`\P22` advance, 1-byte `0xFF`-terminated ASCII player names (fits `Murakami`, `Daichi`, `Amaki`, `Yu`, `Dainosuke` in existing 10-byte RAM & Save slots), OV1 Name Entry proportional display/default English tab/9-char editing, OV3 26-tile choice width + 32-bit `op 0x29` relative jumps (verified live at `+67,332` in `dom2Festival.mes`); marker build (`build.py --marker`, 0 leftover JP across all 883 `.mes` files); all 12 text groups measured in-game (`docs/boxes.tsv`, `docs/screenshots/boxes/`, `docs/re/engine_en.md`) and calibrated into `tools/batches.py`; width gate `tools/phase5_check.py` passing.
- **Next:** Phase 6 translation and parallel graphics redraws: populate `glossary.md`, split untranslated script batches (`tools/batches.py split`), translate/review/story-pass all root and story `.mes` files under the calibrated VWF pixel limits, and redraw all graphics-text assets surveyed in `docs/re/graphics.md` in English.
- **Open bugs:** none.
- **Waiting on the user:** nothing.
