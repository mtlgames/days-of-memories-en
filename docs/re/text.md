# Text Format, Control Codes, Script Bytecode & Pointer Tables

All findings below are **verified** by full corpus scan across all **883 `.mes` files** (38,520 text records, 658,193 glyphs, **0 unknown codes**), bytecode walker verification across all **865 `/Script/*.mes` files** (0 parse errors, 0 bad jump targets), and ARM9/OV3 disassembly.

## Text Encoding & Control Codes

- Every text glyph is a 2-byte little-endian `(col_byte, row_byte)` coordinate into `/Font_DOM.nbfc` (see `docs/re/font.md` and `tbl/jp.tbl`).
- **Control codes** (verified from `DrawText` at ARM9 `0x0201E068..0x0201E2E0` — exhaustive list of all 5 handled codes):

| Bytes | Code | Meaning | Occurrences in `/Script` |
|---|---|---|---:|
| `5C 6E` | `\n` | Line break (single); **end-of-string** when doubled (`\n\n` = `5C 6E 5C 6E`) | 98,103 |
| `5C 48` | `\H` | Page break / wait-for-input pause (sets return state=3; if followed by `\n\n`, sets state=2 end-of-string) | 38,950 |
| `5C 50 31 31` | `\P11` | Insert player **surname** from RAM `0x02028D24` | 1,036 |
| `5C 50 32 32` | `\P22` | Insert player **given name** from RAM `0x02028D2E` | 1,740 |
| `5C 50` | `\P` | Insert player **surname** (`0x02028D24`) when not followed by `11`/`22` | 9 |
| `5C 57` | `\W` | Same handler as `\H` (`0x0201E240`) | 68 |
| `5C 72` | `\r` | Same handler as `\H` (`0x0201E240`) | 7 |

- **No Shift-JIS or custom-encoded UI text exists in ARM9 or OV0..OV3** (verified by scanning ARM9 and all 4 overlays). All game text lives in the 883 `.mes` files (plus tile-drawn graphics in `docs/re/graphics.md`).

## Plain `.mes` Files (18 files in root `/`)

All 18 root `.mes` files are LZ10-compressed flat streams of `\n\n`-delimited strings (**no pointer table**). ARM9 `GetMesString(buf, index)` (`0x0201DF30`) walks 2-byte halfwords counting `\n\n` (2+ consecutive `0x6E5C` halfwords) to locate string `#index`. Strings may grow freely as long as they remain 2-byte aligned and preserve the exact number of `\n\n` separators.

| File | Decompressed | Loaded by | Contents & Notes |
|---|---:|---|---|
| `/common.mes` | 76 B | ARM9 (`0x0201DDE8`) | **System data (do not translate arbitrarily!):** Line 0 = HW space + `0123456789`, Line 1 = FW space + `０１２３４５６７８９`, Line 2 = kinsoku chars (` 　、。！？!?）`). Used by `FormatNumber` (`0x0201E5C0`) and `IsKinsoku` (`0x0201DD98`). |
| `/extraopen.mes` | 36 B | OV0 (`0x021BFA7C`) | Extra mode unlocked notice (`エキストラが追加されました。`) |
| `/mapmove.mes` | 28 B | OV3 (`0x021EE2F0`) | Map movement prompt (`移動先を選んでください。`) |
| `/nameinput.mes` | 36 B | OV1 | Name confirmation prompt (`この名前でよろしいですか？`) |
| `/playername.mes` | 84 B | ARM9 (`0x02002144`) | Default protagonist names via `GetMesString` indices 0..5: DoM1 (`村上`/`大地`), DoM2 (`天樹`/`優`), DoM3 (`村上`/`大之介`). **Buffer limit:** RAM surname `0x02028D24` and given name `0x02028D2E` are **10 bytes apart** (5 × u16 = max 4 chars + `\n`; UI limits to 3 chars in JP). Evaluate widening in Phase 5! |
| `/saveload.mes` | 720 B | ARM9 (`0x0201ED70`) | Save/load timestamps, time-of-day labels (`8時`..`20時`, `辰の刻`..`戌の刻`), prompts, save error messages, init/title-return confirmations |
| `/dom1chara.mes` | 840 B | OV3 | DoM1 heroine profiles (birthday, age, birthplace, blood type, height, weight; already uses HW digits/units) |
| `/dom2chara.mes` | 852 B | OV3 | DoM2 heroine profiles |
| `/dom3chara.mes` | 816 B | OV3 | DoM3 heroine profiles |
| `/endtitledom1.mes` | 332 B | OV3 | DoM1 ending titles (Extra -> Ending list) |
| `/endtitledom2.mes` | 292 B | OV3 | DoM2 ending titles |
| `/endtitledom3.mes` | 296 B | OV3 | DoM3 ending titles |
| `/soundnamedom1.mes` | 240 B | OV3 | DoM1 Sound Mode track titles |
| `/soundnamedom2.mes` | 252 B | OV3 | DoM2 Sound Mode track titles |
| `/soundnamedom3.mes` | 232 B | OV3 | DoM3 Sound Mode track titles |
| `/namelist1.mes` | 1,944 B | OV3 (`0x021EC5DC`) | Shared speaker name list for all 3 games (indices 0..2 are `\P`, `\P11`, `\P22`, followed by all character & NPC speaker names) |
| `/orochiendroll.mes` | 3,644 B | OV2 & OV3 | Full staff credits (already mixes half-width English headers with Japanese staff names; translate per D3) |
| `/strindex.mes` | 6,584 B | OV1 | Name-entry character picker pages (alphanumeric page + `あ..ん` kana/kanji pages) |

## Scenario Bytecode `.mes` Files (865 files in `/Script/`)

- **Script filename pointer table (verified in OV3 `0x021CCF0C..0x021CCF44`):**
  - Base table at OV3 `0x021E2288`: 3 game sub-tables indexed by `game_id = *(u8*)(0x02028D18 + 3)` (`0` = DoM1, `1` = DoM2, `2` = DoM3), stride `0x554` bytes (`341` `const char*` pointers per game).
  - Current script ID stored at `[*(0x02028A74) + 0x2C]`; current script byte offset at `[*(0x02028A74) + 0x24]`; current script pointer at `[*(0x02028A74) + 0x14] -> [+0x0C]`.
  - Dynamically loaded via `0x0201AC70("Script/%s", 0, 0, 0, 0)` (`OS_Alloc` from ~1.94 MiB heap; no fixed script buffer cap). Largest original decompressed script: `dom2Orochi_X01.mes` (`48,612` bytes = `0xBDE4`).

### Instruction & Record Format (verified from OV3 Switch 1 `0x021CD9C4` & Switch 2 `0x021CDF2C`)

Every instruction starts with a `u16 opcode` (`0x0000..0x002C`), 4-byte aligned:

1. **`0x0000` — Dialogue Text** (37,616 records across 865 files, variable length, 4-byte aligned):
   - `+0x00` `u16`: `0x0000`
   - `+0x02` `s16`: `total_size` (advances script PC by `total_size`)
   - `+0x04` `u16`: `text_len` (byte length of text before trailing `\n\n`)
   - `+0x06` `u16`: `speaker_id` (index into `/namelist1.mes`; `0xFFFF` = narrator / no speaker)
   - `+0x08..`: `text_len` bytes of text + `\n\n` (`5C 6E 5C 6E`) + optional `00 00` 4-byte alignment padding (`total_size - 8 - text_len` is always `4` or `6`).
2. **`0x0001` — Choice Menu** (886 records across 865 files, variable length, 4-byte aligned):
   - `+0x00` `u16`: `0x0001`
   - `+0x02` `s16`: `total_size` (advances script PC by `total_size`)
   - `+0x04..+0x0F`: `6 × u16` byte lengths of choice options 0..5 (unused slots are `0`; max 5 options used in ROM)
   - `+0x10..`: concatenated option strings (no separator between options; lengths match `+0x04..+0x0F`) + `\n\n` (`5C 6E 5C 6E`) + optional `00 00` padding (`total_size - 16 - sum(lens)` is always `4` or `6`).
3. **`0x0002`, `0x0003` — Conditional Branch** (fixed 12 bytes):
   - Evaluates condition via `0x021CCBEC`.
   - If TRUE: falls through (`PC += 12`) and records a `1` bit in branch history (`[r6, #0x36]`, replayed on save-load by Switch 1 `0x021CDA9C`).
   - If FALSE: jumps by **signed 16-bit relative byte offset `s16` at `+0x08`** (`ldrsh r0, [pc, #8]`) and records a `0` bit.
4. **`0x0029` — Unconditional Relative Jump** (fixed 12 bytes):
   - Jumps by **signed 16-bit relative byte offset `s16` at `+0x02`** (`ldrsh r0, [pc, #2]`).
5. **`0x0020` — Chain / Load Next Script** (fixed 12 bytes):
   - Calls `0x021CCED0`, freeing the current script, looking up the next script ID via table `0x021DF588`, loading `Script/%s`, and resetting PC to offset `0`.
6. **`0x002B` — End of Script** (fixed 12 bytes):
   - Sets end flag and returns `1`.
7. **`0x001F` — Open the City Map** (18 records, fixed 12 bytes):
   - `+0x02` `u16`: **absolute offset** to resume at, always the next op. `0x021D01C4` stores it at `0x02028D22`; the map ends the script task, and the new one (`0x021D5600` -> `0x021CB42C`) reloads the script and starts at `base + offset`. The script is looked up again from the day, time slot, heroine and place variables (5, 6, 9, 8; `0x021CAD7C`). v1.0 left the Japanese offset here, so the VM ran text as code and froze (issue #1).
8. **`0x0023` — Ending** (52 records, fixed 12 bytes): `+0x02` ending id, `+0x04` `u16` absolute offset of the next op. `0x021D03FC` never reads that offset; it is relocated all the same.
9. **All other opcodes (`0x04..0x1E`, `0x21`, `0x22`, `0x24..0x28`, `0x2A`, `0x2C`)**:
   - Fixed **12 bytes**, always advance `PC += 12`, contain no text and no script byte offsets (no argument slot tracks the instruction addresses across the 865 scripts).

`tests/test_script_offsets.py` checks every jump and absolute offset in all 865 English scripts; give it a ROM path to check a build. `tools/debug/mapsearch.lua` plays the map searches.

### CRITICAL REBUILD WARNING: Signed 16-bit Relative Jumps

- All 2,691 `op 0x02`/`0x03` and 2,563 `op 0x29` jumps in the original ROM land on exact instruction boundaries (`0` bad jumps), with relative offsets ranging from **`-12,664` to `+29,768`** (in `dom2Orochi_X01.mes`).
- Because the VM loads offsets with `ldrsh` (**signed 16-bit**, max `+32,767`), **growing text in 2-byte encoding by even 15% in `dom2Orochi_X01.mes` will overflow `+32,767` and corrupt jumps!**
- **Required Phase 4/5 mitigation:**
  1. Recalculate EVERY `op 0x02`, `op 0x03`, and `op 0x29` relative offset from instruction-index targets when repacking any `/Script/*.mes` file, and assert `-32768 <= rel <= 32767` (or extend to 32-bit offsets / trampolines).
  2. Supporting **1-byte ASCII** in the Phase 5 VWF hook keeps English scripts equal to or smaller than Japanese in bytes, preventing `s16` overflow natively!
