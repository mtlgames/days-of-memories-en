# Debug tool: game state, warps, string viewer, saves

All **verified** on the dump in `rom.sha1` with the DeSmuME QA fork (qa-5), by the runs named below; addresses are
main RAM. Tools: `tools/debug/warp.lua` (warps + viewer), `tools/debug/scenes.tsv` (from `gen_scenes.py`),
`tools/debug/save.py` (save editor), `tools/debug/phase2_check.py` (the phase-2 check). Probes used to find them:
`tasks.lua` (live task handlers), `watchbytes.lua`, `dumpat.lua` + `ramdiff.py` / `ramview.py`, `mes_records.py`.

## Task system

Tasks live in a pool at `0x02028388`, `0x40` bytes per slot, `+0` = handler (idle slots hold `0x020014AC` /
`0x02001DC8`); `*(0x02028A74)` is the task running now (it changes every frame: not a "current script" pointer).
The slot a task gets is deterministic for one route, so a warp proves a screen by "some slot has handler H".

| Handler | Screen | Notes |
|---|---|---|
| `0x021C1D84` (slot `0x020284C8`) | OV1 sequence | state byte `0x020284E5`: 3 opening, 5 title, 9 game select, `0x0C` new-game menu, `0x10` name entry, `0x12`/`0x13` leaving |
| `0x021BFFD4` | name entry | `0x020285FD` field (0 surname, 1 given name); `0x020285DA` = 1 while "この名前でよろしいですか？" is up |
| `0x021CA0B0` (slot `0x020284C8`) | OV3 field | state byte `0x020284F0`: 2 running; poking 8 spawns map move |
| `0x021D5554` (slot `0x02028548`) | script VM | see below |
| `0x021D3928` | text window | `+0x24` = 1 once the page is fully drawn and waits for input |
| `0x021C2C34` | field HUD | gone while the backlog (`ログ`, tap `t14,180`) is open; backlog also sets `0x02028674` = 9 (5 otherwise) |
| `0x0201C3F4` / `0x02020DD0` / `0x02020FD4` / `0x0201D138` | config (START or brush icon) / save / load / message speed | ARM9 |
| `0x021D7B8C` | map move ("移動先を選んでください。") | spawned by field state 8 |
| `0x021C69F0` (slot `0x020284C8`) | Extra | `0x020284E0`: category 0 album, 1 ending, 2 sound, `0x64` main menu; `0x020284E1`: 3 game list, 1 inside |
| `0x021BFE8C` / `0x021C0C88` / `0x021C415C` / `0x021C5790` | album heroine grid (profiles) / CG grid / ending list / sound list | |
| `0x021C1C5C` (slot `0x020284C8`) | staff roll (OV2, `orochiendroll.mes`) | runs after an ending script's `op 0x28`/`0x23` |

Game id (0 DoM1, 1 DoM2, 2 DoM3): `0x02028D1B`, set by the select screen.
**Clear flags:** three words at `0x02028D40` (one per game). Any non-zero shows the `エキストラ` button on the game
select (OV1 state 8 tests their OR) and unlocks that game in Extra. The warp pokes `0xFFFFFFFF`. Sound-mode titles
stay `？？？` with these alone (per-track flags not found yet).
`0x02028CDE` is a generic UI counter, **not** the message speed (it changed with the speed menu, and also in name
entry). The real speed setting is not found yet.

## Script VM (task `0x02028548`)

- `+0x14` → sub-struct: `+0` buffer base, `+4` `/namelist1.mes`, `+8` `/orochiendroll.mes` (loaded with every
  script), `+0x0C` **instruction pointer** (base + PC). `+0x24` (`0x0202856C`) **PC** (offset), `+0x2C`
  (`0x02028574`) script id (index into the name table).
- Name table: OV3 `0x021E2288`, per game `0x554` bytes = 341 `char*` (some point at an empty name). It is plain RAM:
  pointing entries at another name makes the next load read that file.
- While a text/choice record waits, an A press adds that record's `s16` size (at `+2`, re-read from the buffer) to
  both PC and IP. Writing PC/IP alone does not redraw. **Jump:** patch the waiting record's size to `target - PC`,
  then press A: the VM lands on `target` and runs it (tested backward and forward; `work/re/pk1`).
- Default text speed draws about 4 frames per glyph; the viewer waits on the text-window flag instead of a count.

## Warps (`tools/debug/warp.lua`)

Menus are driven by state bytes, never frame counts (fixed counts drifted: the opening must be skipped by a tap in
state 3; a tap at the game select may only select the game, A enters it). Story scenes: new game in the script's game
with the default names, then once OV3 has loaded (the overlay arrives over several frames: retry until the target
name resolves) every name of that game points at the target; the first load (normally the opening, id 258 / 173 /
131) reads the target instead; the table is restored and the id set to the target. Most scripts open with story-flag
tests (op 2/3, `s16` jump at `+8` relative to the op) that a fresh game fails, chaining straight back to the field:
on the first frame the decompressed buffer exists (a frame after the load starts, PC still 0) every op 2/3 before
the first text gets jump 12 (= next op); a lead-in `0x29` that lands past the last text/choice record (an exit) gets
jump 12 too, and an op `0x20` (chain to another event, the only op of the flag-setter scripts) right after a test
becomes `29 00 0C 00`. Other lead-in `0x29`s are switch breaks (`dom3HZR`), "test passed" skips (`dom2MEZ01`) or
`dom1OP_0701_1`'s skip past its debug menu, and stay. `_2` scripts have no fade-in (op `0x0E` arg 0; arg 1 fades out): the game
enters them lit, the warp leaves the brightness shadows `0x020289C8`/`C9` (s8 per screen, -16 black, copied to
MASTER_BRIGHT each frame) at -16, so the warp sets them to 0 once the first page waits. All 853 scripts with a text or choice record are scenes (12 more are flag setters with none); the
scene flag is the id's low byte. `<script>@<offset>` jumps to any text/choice record after the warp. `credits` jumps
to the last line of `dom1Athena_ending1` and presses on into the staff roll.

**String viewer** (`VIEW=1`): walks every text (op 0) and choice (op 1) record of the warped script in file order
through the game's own box, one shot per page; `VIEW_FROM`/`VIEW_TO` pick record numbers. 38,502 records in 853
scripts (the walker in `mes_records.py` parses every file with 0 errors). About 46 frames a record.
Found with it: `dom1OP_0701_1` starts with the developers' debug menu (`ゲームスタート / 背景テスト / キャラテスト /
サウンドモード`, record 1 at `0x54`), reached only by jumping there: it is script text too, to translate.

## melonDS

`tools/debug/melonds.py` runs the melonDS DS libretro core headless with scripted input: it boots a save through
Continue and plays the city-map searches, reading memory but never writing it (command and save in its docstring).

## Saves

DeSmuME `.dsv` = 32 KB raw backup + footer. Records: `u16 CRC-16/X-25` (ARM9 `0x02019AEC`: poly `0x8408`
reflected, init and xorout `0xFFFF`) over `u16 0x49AC` + body, then the magic, then the body (save setup ARM9
`0x0201A364`).

| Block | Offset | Record | Body (RAM source) |
|---|---|---|---|
| DoM1 slots 0..9 | `0x0000` | `0x244` | `0x240` from `0x02028D78` |
| DoM2 slots 0..9 | `0x16A8` | `0x214` | `0x210` from `0x02028D78` |
| DoM3 slots 0..9 | `0x2B70` | `0x18C` | `0x188` from `0x02028D78` |
| system | `0x3AE8` | `0x3C` | `0x38` from `0x02028D40` (clear flags first) |

Slot 9 is the autosave that the new-game menu's `Continue` resumes (written at new game and periodically by task
`0x0201A03C`). Body fields: `+0x00` surname, `+0x0A` given name (10 bytes each: glyph codes, `5C6E` padding),
`+0x18` u32 (46 DoM1 / 53 DoM2-3 at the start; meaning unverified), `+0x1C` u32 resume PC (verified: an edited PC
resumes on that line; one that is no instruction hangs Continue), `+0x20` u8 1 after a city-map search has returned,
`+0x2E` u16 its op `0x1F` (the load replays the script from there), `+0x34` u32 variables 0.. (5 day, 6 time slot,
8 place, 9 heroine). With a save the new-game menu reads New Game / Continue (`t128,92`) / Load Game.
Base saves: every cold new game writes slot 9; `phase2_check.py` copies the one from each `field_domN` run into
`work/saves/dom{1,2,3}_base.dsv` and edits those (saves never go in git: the pre-commit hook refuses `.dsv`).
