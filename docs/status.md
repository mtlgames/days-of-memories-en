# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 3. Identity build (phase 2 debug tool passed 2026-12-21: `tools/debug/phase2_check.py` exit 0, 909/909 scenes from cold boots, 13 edited saves to the field, viewer). Last build: copy-through `build.py` (no edits yet).
- **Done:**
  - Step 0: hooks (`tools/hooks/pre-commit`, CHECK=`tools/check.py`), `rom.sha1`, DeSmuME QA fork qa-5 in `tools/desmume/`, selfcheck ok, boot route `tools/routes/boot.txt`, `doctor.py` all PASS, `docs/decisions.md` D1–D7.
  - Phase 1 (Research and recon): complete verified RE in `docs/re/` (`rom_map.md`, `font.md`, `text.md`, `graphics.md`, `README.md`). Proved `ndsrom.py` identity save; uncompressed ARM9 (`0x02000000..0x02028A18`) and OV0–OV3 (`0x021BF120..0x021EE4A0`); Main RAM arena free hook space `0x021EE4A0..0x023E0000` (`arenaLo` at `0x02011D30`); BIOS LZ10 on 2,280/2,282 NitroFS files (0 decompress errors); `/Font_DOM.nbfc` 8bpp tiled font (224 rows, 3,366 glyphs + 15 free rows) with native pixel-accurate blitter (`0x0201DD10`) and half-width bit (`0x80`); 100% decode across all 883 `.mes` files (38,520 records, 658,193 glyphs, 0 unknown); full OV3 script VM disassembly (opcodes `0x00..0x2C`, signed 16-bit relative jumps in `0x02/0x03/0x29`, max original jump `+29,768` in `dom2Orochi_X01.mes`); complete graphics-text survey + official heroine names added to `glossary.md`.
  - Phase 2 (Debug tool): `tools/debug/warp.lua` (cold-boot warps: 56 menu/jump scenes + 853 story scripts, `<script>@<hex>` jumps, `VIEW=1` string viewer in the game's box), `tools/debug/scenes.tsv` (909 rows, from `gen_scenes.py`), save editor `tools/debug/save.py` (CRC-16/X-25 slots, names, resume PC, Extra unlock) on the game's own new-game autosaves (made by the check, never in git), Continue routes `tools/routes/continue_dom{1,2,3}.txt`; one-command check `tools/debug/phase2_check.py`. Notes: `docs/re/debug.md`.
- **Next:** Phase 3 identity build (rebuild the ROM from extracted files byte-identical/boot-identical).
- **Open bugs:** none.
- **Waiting on the user:** nothing.
