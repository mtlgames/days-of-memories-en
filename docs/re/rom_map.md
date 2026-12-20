# ROM Map, Filesystem, Compression & Memory Layout

Addresses and sizes are for `rom/Days of Memories (Japan).nds` (16,777,216 bytes = 16 MiB, SHA-1 in `rom.sha1`).

## Prior Work

- **No complete English fan translation exists** (web survey 2026-12-20). Several historical GBAtemp attempts stalled before release due to the custom `.mes` script bytecode and relative jump offsets. No public script tools exist; this repo builds everything from scratch.
- **Compilation contents** (verified from NitroFS & OV3 script tables): 3 mobile visual novels bundled on one DS cartridge:
  1. `dom1` — *Days of Memories ~Boku to Kanojo no Atsui Natsu~* (`game_id = 0`)
  2. `dom2` — *Days of Memories 2 ~Boku no Ichiban Taisetsu na Kimi e~* (`game_id = 1`)
  3. `dom3` — *Days of Memories ~Oedo Ren'ai Emaki~* (`game_id = 2`)

## NDS Header & Binaries (verified via `ndspy` + `ndsrom.py`)

| Field | Value | Notes |
|---|---|---|
| Title / Game Code / Maker | `DAYSOFMEMORY` / `AVOJ` / `H4` (SNK Playmore) | Verified from ROM header |
| Identity repack | `ndsrom.py "rom/Days of Memories (Japan).nds"` -> `identical` | Verified (exit 0) |
| ARM9 | RAM `0x02000000`, entry `0x02000800`, len `0x28A18` | **Uncompressed** (`compressed_static_end == 0` in module params at offset `0xB68`; `sdk_version = 0x03027531`) |
| ARM9 `postData` | `2106c0de 680b0000 00000000` (12 bytes) | Module params at `0x02000B68` |
| ARM7 | RAM `0x02380000`, entry `0x02380000`, len `0x289C0` | Uncompressed; no ARM7 overlays |

### ARM9 Static, Autoloads, Overlays & Main RAM Arena (verified via module params & disassembly)

| Region | RAM Start | RAM End | Size | BSS | Purpose / Notes |
|---|---|---|---|---|---|
| ARM9 Static | `0x02000000` | `0x02028380` | `0x28380` | `0x02028380..0x021BF120` | Core engine, font renderer, LZ10 loader, options, save/load, opening |
| Autoload 0 (ITCM) | `0x01FF8000` | `0x01FF8620` | `0x620` | `0x0` | From autoload table `0x02028A00..0x02028A18` |
| Autoload 1 (DTCM) | `0x027E0000` | `0x027E0060` | `0x60` | `0x20` | From autoload table `0x02028A00..0x02028A18` |
| OV 0 (fileID 0) | `0x021BF120` | `0x021BFB20` | `0xA00` | `0x0` | Uncompressed. SNK logo / boot / `extraopen.mes` |
| OV 1 (fileID 1) | `0x021BF120` | `0x021C38E0` | `0x47C0` | `0x40` | Uncompressed. Title screen, main menu, game select, name input (`nameinput.mes`, `strindex.mes`) |
| OV 2 (fileID 2) | `0x021BF120` | `0x021C9500` | `0xA3E0` | `0x0` | Uncompressed. Event CG / TalkBG / character viewer / `orochiendroll.mes` |
| OV 3 (fileID 3) | `0x021BF120` | `0x021EE360` | `0x2F240` | `0x140` (end `0x021EE4A0`) | Uncompressed. Main gameplay, script VM, map movement, Extra/Album/Ending/Sound menus |
| **Main RAM Arena (heap)** | **`0x021EE4A0`** | **`0x023E0000`** | **`~1.94 MiB`** | — | **Free space for hooks:** `arenaLo` literal at `0x02011D30` (`0x021EE4A0`), `arenaHi` at `0x02011D38` (`0x023E0000`). Add a resident autoload block at `0x021EE4A0` and raise `0x02011D30` per `platform-nds.md`. |

## NitroFS Layout (verified via `ndspy` full tree walk)

Total file IDs: **2,286** (4 overlays `0..3` + **2,282** named files in FNT).

| Directory | Files | Total Size | Contents |
|---|---:|---:|---|
| `/` (root) | 371 | 2,225,888 B | `Font_DOM.nbfc`/`.nbfp`, 18 plain `.mes` text files, UI BGs (`*_bg_*c/s.bin`, `*_p_*.bin`), UI OAM sprite sheets (`*.nbfcn`/`.nbfpn`), 15 heroine nameplates (`*_bg_namec.bin`), `hoshi*` star animation, 2 unreferenced leftover test assets (`_CAP_B_00.*`, `00_ATHENA_0.*`) |
| `/Script` | 865 | 1,280,832 B | All scenario bytecode `.mes` files for DoM1, DoM2, DoM3 |
| `/Snd` | 1 | 4,149,376 B | `sound_data.sdat` (uncompressed SDAT) |
| `/Chr` | 249 | 888,432 B | Character portraits (`dom0/1/2char*.nbfcn/.nbfpn/.nbfs`) |
| `/TalkBG/0,1,2` | 141 | 1,137,180 B | 47 dialogue backgrounds (17 + 16 + 14 sets of `*c.bin`/`*s.bin`/`*p_*.bin`) |
| `/event/0,1,2` | 447 | 4,612,836 B | 149 event CGs (41 + 54 + 54 sets of `*c.bin`/`*s.bin`/`*p_*.bin`) |
| `/dom1`, `/dom2`, `/dom3` | 54 | 395,300 B | 27 album CG thumbnail sheets (`album_pic_00..08.nbfcn`/`.nbfpn`, 9 per game) |
| `/infodom1`, `/infodom2`, `/infodom3` | 154 | 82,612 B | Top-screen HUD bar (`map_ue_bg_map_ue*`) and 72 location name banners (`eplace_*.bin`: 33 + 22 + 17) |

## Compression (verified across all 2,282 named files)

- **2,280 / 2,282 files** use standard NDS BIOS **LZ10** (header byte `0x10`, followed by 24-bit little-endian decompressed length). Every single one decompresses cleanly with `ndspy.lz10.decompress` (0 failures).
- **2 / 2,282 files** are **uncompressed**:
  - `/Font_DOM.nbfc` (917,504 bytes = `0xE0000`, streamed directly from NitroFS by glyph offset)
  - `/Snd/sound_data.sdat` (4,149,376 bytes)
- **File loader (`0x0201AC70` in ARM9, verified by disassembly):** When called with `dst=0` (standard for `.mes` and graphics), reads the LZ10 decompressed length, allocates a buffer dynamically via `OS_Alloc` (`0x020122CC`) from the ~1.94 MiB Main RAM heap, and decompresses via BIOS LZ10. **There is no fixed buffer cap on `.mes` files.**
- **Recompression note (verified):** Original ROM files were compressed with NitroSDK's LZ10 encoder and zero-padded to 4-byte boundaries. `ndspy.lz10.compress` produces valid LZ10 that round-trips identically on decompression (`decompress(compress(x)) == x`), though compressed byte streams differ slightly from NitroSDK on 97/99 sampled files (within ~1% size). For Phase 3 Identity Build, unmodified files stay verbatim and modified files recompress with `ndspy.lz10.compress` (4-byte zero-padded).
