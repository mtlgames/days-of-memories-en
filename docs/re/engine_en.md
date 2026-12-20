# Phase 5 English Engine Spike, VWF Font & Box Measurements

All findings below are **verified** by unit tests (`tests/test_arm_patch.py`), cold-boot smoke & warp tests on `build/dom_marker.nds` and `build/dom_measure.nds` in DeSmuME qa-5, and the `boxes.py` width gate (`tools/phase5_check.py`).

## VWF Font (`tools/font_en.py`, `tbl/en.tbl`, `tbl/vwf_widths.tsv`)

- **Placement:** Installed into unused rows `0xD1..0xD4` of `/Font_DOM.nbfc` (`128` half-width `8×16` slots; original rows `0x00..0xD0` untouched, file size unchanged at `917,504` bytes).
- **Encoding:**
  - Normal `.mes` text stays **2-byte aligned** (`col_byte = 0x80 | col`, `row_byte = 0xD1..0xD4`), preserving 100% compatibility with every ARM9/OV0–OV3 caller (`GetMesString`, `FormatNumber`, `DrawText` halfword return count, backlog, choices, `saveload` fixed offsets).
  - Indices `0..94` (`0xD1..0xD3 col 30`) match exact ASCII `0x20..0x7E` order (`idx = c - 0x20`). Indices `95..120` hold typographic punctuation, VN symbols (`…—–‘’“”♪☆♥×·°¥◎`), and accented Latin (`éèêáàíóúüñÉ`).
  - Every glyph enforces `max_ink_x <= advance - 2` (`>= 1 px` right side-bearing, `advance` in `2..8 px`), matching `/Font_DOM.nbfc` vertical metrics (`y = 2..11` cap height, `y = 5..11` x-height, `y = 12..13` descenders).

## Resident Autoload Hook (`tools/arm_patch.py`, `0x021EE4A0`)

- Appended as **Autoload 2** (`ram = 0x021EE4A0`, `size = 32-byte aligned`, `bss = 0`) in `arm9.bin`, updating `module_params` (`0x02000B68`) and raising Main RAM `arenaLo` (`0x02011D30`) past `0x021EE4A0 + HOOK_SIZE`.
- **ARM9 hooks:**
  - `0x0201E068` (`DrawText` fetch): decodes 1-byte ASCII (`0x20..0x7E` excl. `\`), `0xFF` 1-byte string terminator (NEVER `0x00`, because `col = 0` full-width glyphs like `６` = `00 05` start with `0x00`!), or standard 2-byte glyph/control codes.
  - `0x0201E2EC` (`DrawText` glyph width): reads `VWF_WIDTHS[idx]` (`0x021EE4E0`) for rows `0xD1..0xD4` and bypasses the 12 px Japanese kinsoku wrap margin for VWF glyphs.
  - `0x0201E1C0` (`DrawText` `\P`/`\P11`/`\P22` cursor advance): walks the exact pixel widths of the substituted name instead of stepping in 12 px increments.
  - `0x0201E714` (`MeasureLineWidth`): sums VWF pixel widths for both 1-byte `0xFF`-terminated ASCII and 2-byte VWF/JP strings.
- **OV3 hooks:**
  - `0x021CC54C`, `0x021CC5B4`, `0x021CC888`, `0x021CC8F0`: sets choice option `DrawText` box width to `0x1A` (26 tiles = `208 px`, matching `SetupTilemap`) instead of `ceil(chars * 12 / 8)`.
  - `0x021CDE64`, `0x021D0970`, `0x021D0988`: extends `op 0x29` relative jumps so `s16 == 0` at `+2` reads a signed 32-bit offset `s32` at `+4` (verified live on `dom2Festival.mes` jumping `+67,332` bytes!).
- **OV1 Name Entry hooks:**
  - `0x021BFE90`/`0x021BFEB4`/`0x021BFF18`/`0x021BFF3C`: draws surname and given name proportionally in a single `DrawText(..., max_chars=0)` call inside the existing 6-tile (`48 px`) VRAM buffer (fits all 6 full English default names including `Murakami` = 45 px and `Dainosuke` = 48 px!).
  - `0x021C04E0`: defaults Name Entry to tab `0` (English alphanumeric grid `strindex@000`).
  - `0x021C0DB0`/`0x021C0F50`/`0x021C10B4`, `0x021C0F80`/`0x021C1108`/`0x021C1168`/`0x021C1214`, `0x021C0C70`/`0x021C0CD8`, `0x021C1340`: full 1-byte `0xFF`-terminated ASCII editing up to 9 chars / 48 px inside the existing 10-byte RAM & Save slots (verified live: delete `Murakami`, type `ABC` -> `41 42 43 FF ...`).

## Measured Box Budgets (`docs/boxes.tsv`, `docs/screenshots/boxes/`)

Every box was measured in-game using 6 px/digit rulers and the full 121-glyph + double-space torture test:
- `dialogue`: `204 px` lines 1–2, `186 px` line 3 (clears bottom-right inkwell/quill icon), max 3 lines/page.
- `choice`: `204 px`, 1 line.
- `speaker_name`: `112 px`, 1 line (pink nameplate inner width `114 px`).
- `player_name`: `48 px`, 1..9 ASCII bytes (`0xFF`-terminated).
- `chara_profile`: `116 px`, 6 lines (`x = 136..255`; `120 px` wraps around to `x = 0` on the left edge!).
- `ending_title`: `188 px`, 1 line, max 32 chars (`OV3` `max_chars = 0x20`).
- `sound_title`: `200 px`, 1 line, max 32 chars (`OV3` `max_chars = 0x20`).
- `credits`: `116 px`, max 9 lines (`OV2` 15-tile column beside CG).
- `prompt_dialog`: `224 px`, max 3 lines above Yes/No buttons (`nameinput`, `extraopen`, `saveload@012..018`).
- `prompt_mapmove`: `196 px`, 1 line, max 32 chars (`OV3` `max_chars = 0x20`).
- `saveload_slot`: `220 px`, 2 lines; `saveload@002..011` max 3 glyphs (6-byte `memcpy` at `+0x40`).
