# Font & Text Renderer (`/Font_DOM.nbfc`, ARM9 `0x0201DB54..0x0201E744`)

All findings below are **verified** by rendering `/Font_DOM.nbfc` + `/Font_DOM.nbfp`, disassembling ARM9 `0x0201DB54..0x0201E744`, and decoding all 658,193 glyphs across all 883 `.mes` files with 0 unknown codes.

## Font Asset Format

- **File:** `/Font_DOM.nbfc` (uncompressed, `917,504` bytes = `0xE0000`) + `/Font_DOM.nbfp` (LZ10 -> `512` bytes = 16 palettes of 16 RGB555 colors).
- **Tile layout:** 8bpp 8×8 tiles (`64` bytes/tile), arranged as **224 rows** (`0x00..0xDF`) of **16 px height** (2 tile rows × 32 tiles wide = `64` tiles = `4,096` bytes per character row; `224 × 4,096 = 917,504` bytes exact).
  - Top 8×8 tile of `(col, row)` is at file offset `(row << 12) + (col << 6)`.
  - Bottom 8×8 tile of `(col, row)` is at file offset `(row << 12) + (col << 6) + 0x800`.
- **Pixel values:** Only `0x00` (transparent) and `0x01..0x0F` (currently `0x00` and `0x0F` in original glyphs). At blit time (`0x0201DD5C`), the renderer ORs `color_pal << 4` into non-zero pixels so each of the 16 palette banks in `Font_DOM.nbfp` selects a text color (bank 0 = white, bank 1 = orange-red, etc.).

## Character Code Format (2-byte little-endian `(col_byte, row_byte)`)

- **Half-width (`8×16`, 8 px advance):** `col_byte = 0x80 | col` (`col` in `0..31`), `row_byte = row` (`0..223`).
  - Bit 7 (`0x80`) of `col_byte` tells both the loader (`0x0201DBDC`) and the renderer (`0x0201E2E4`, `0x0201E728`) that this glyph is **half-width (1 tile wide, 8 px advance)**.
- **Full-width (`16×16` cell containing a `12×12` glyph, 12 px advance):** `col_byte = col` (`0..30`, even), `row_byte = row` (`0..223`).
  - Reads 4 tiles (`0x100` bytes: TL, TR, BL, BR) and advances X by **12 px** (`0x0C`).

### Original Glyph Map (`3,366` mapped glyphs)

| Rows | Mode | Contents | Notes |
|---|---|---|---|
| `0x00` (`col 0..31`) | Half-width (`80..9F`) | ` ,.·:?!_'()-<>¥#&0123456789ABCDE` | Col 0 (`80 00`) is half-width space; `91 00..9A 00` are digits `0..9` (must remain contiguous — used by `FormatNumber` `0x0201E5C0`) |
| `0x01` (`col 0..31`) | Half-width (`80..9F`) | `FGHIJKLMNOPRSTUVWXYabcdefghiklmn` | Original omitted `Q`, `Z`, `j` |
| `0x02` (`col 0..8`) | Half-width (`80..88`) | `oprstuwyz` | Original omitted `q`, `v`, `x`; col 9 empty |
| `0x02` (`col 10..30`) | Full-width (`0A..1E`) | `　、。，．・：？！々ー` | `0A 02` is full-width space |
| `0x03..0x04` | Full-width | Row 3: `―／～…‘’“”（）「」『』－×`; Row 4: `＝＜＞％＃＆＠☆◎♪０１２３４５` | `14 04` is full-width `０` (used by `FormatNumber`) |
| `0x05..0x08` | Full-width | Row 5: `６７８９ＡＢＣＤＥＦＧＨＩＪＫＬ`; Row 6: `ＭＮＯＰＱＲＳＴＵＶＷＸＹＺａｂ`; Row 7: `ｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒ`; Row 8: `ｓｔｕｖｗｘｙｚぁあぃいぅうぇえ` | |
| `0x09..0x12` (`col 18`) | Full-width | Row 9: `ぉおかがきぎくぐけげこごさざしじ`; Row 10: `すずせぜそぞただちぢっつづてでと`; Row 11: `どなにぬねのはばぱひびぴふぶぷへ`; Row 12: `べぺほぼぽまみむめもゃやゅゆょよ`; Row 13: `らりるれろわをんァアィイゥウェエ`; Row 14: `ォオカガキギクグケゲコゴサザシジ`; Row 15: `スズセゼソゾタダチヂッツヅテデト`; Row 16: `ドナニヌネノハバパヒビピフブプヘ`; Row 17: `ベペホボポマミムメモャヤュユョヨ`; Row 18 (`00..12`): `ラリルレロワヲンヴヶ` | Omits `ゎゐゑ` and `ヮヰヱヵ` |
| `0x12` (`col 20`) .. `0xCB` (`col 28`) | Full-width | **All 2,965 JIS X 0208 Level 1 kanji** in unbroken JIS order (`亜` .. `腕`, EUC-JP `ku 16..47, ten 1..94`) | Verified exact count (`6 + 184*16 + 15 = 2,965`) |
| `0xCB` (`col 30`) .. `0xD0` (`col 2`) | Full-width | **67 extra JIS Level 2 kanji** in exact order: `丼傲儂儚凛凰刹厠吼呵咎呟咫啖埒奢奸孵峙巫悸悴愕愧慄慟憔憑戌掟摯朦朧楔檻沐淹渾炒煌熾爛狆璧瓊甦瘍眩瞑祟祓穢筐絆綺罠羞翔蓆裔貶賽贅踪遽鍼騙` | Verified visually from rows 203..208 and 0-unknown corpus decode |
| **`0xD1..0xDF` (rows 209..223)** | **EMPTY** | **15 completely unused rows = 480 free half-width (8×16) slots or 240 full-width slots** | Free font space without even growing `Font_DOM.nbfc` |

## ARM9 Text Engine Functions (verified by disassembly)

| Address | Function | Behavior |
|---|---|---|
| `0x0201DDE8` | `FontInit` | Opens `/Font_DOM.nbfc` (`FSFile` handle at `0x021AE444`), initializes 240-entry (`0xF0`) LRU glyph cache (`0x021AE41C+0x74`), loads `/common.mes` into `0x021AE41C` (line 0 = HW space + `'0'`, line 1 = FW space + `'０'`, line 2 = kinsoku chars up to 16 entries) |
| `0x0201DB54` | `LoadGlyph(dst, code)` | LRU cache lookup (`0xF0` entries); on miss, seeks & reads `0x80` bytes (HW) or `0x100` bytes (FW) from `/Font_DOM.nbfc` |
| `0x0201DD10` | `BlitGlyph(src, dst_vram, x_px, color_pal, width_px)` | **Pixel-accurate 8bpp tile blitter!** Copies `width_px × 16` pixels to arbitrary pixel X coordinate `x_px`, ORing `color_pal << 4` onto non-zero pixels |
| `0x0201DD98` | `IsKinsoku(code)` | Checks `code` against the up-to-16 punctuation table loaded from `/common.mes` line 2 |
| `0x0201DF30` | `GetMesString(buf, index)` | Walks `buf` in 2-byte steps, returning the pointer to the `index`-th `\n\n`-delimited string (skips consecutive `\n`s) |
| `0x0201DFD8` | `DrawText(...)` | Main text renderer: parses `\H`, `\W`, `\r`, `\n`, `\P`/`\P11`/`\P22`, checks wrap & kinsoku (`r7 = box_width_tiles * 8`, `r8 = kinsoku_flag`), loads & blits glyphs at `(sl=x_px, sb=y_px)` |
| `0x0201E5C0` | `FormatNumber(val, dst, digits, mode)` | Writes decimal digits using `common.mes` `'0'` (`0x0091` HW or `0x0414` FW), incrementing `col` and wrapping `col >= 0x20` by `+0xE0` |
| `0x0201E714` | `MeasureLineWidth(ptr)` | Sums pixel widths (`8` if `code & 0x80` else `12`) up to `\n` (`0x6E5C`) |

## Phase 5 Engine / VWF Feasibility (verified from disassembly)

Because `BlitGlyph` (`0x0201DD10`) **already blits at arbitrary pixel X with an explicit `width_px` parameter**, the engine is extraordinarily friendly to English:
1. **Complete ASCII in `Font_DOM.nbfc`:** Add the missing half-width glyphs (`Q`, `Z`, `j`, `q`, `v`, `x`, `"`, `/`, `%`, `@`, `+`, `=`, `~`, `[`, `]`, `*`, `;`, etc.) into unused half-width slots in rows `0xD1..0xDF` (or reorganize rows `0x00..0x02` while keeping `80 00` space and `91 00..9A 00` digits `0..9` untouched for `FormatNumber`!).
2. **True VWF (recommended for Phase 5):** Hook `0x0201E2E4` (`DrawText` width lookup) and `0x0201E728` (`MeasureLineWidth`) to read per-glyph pixel width from a small VWF width table (using resident autoload RAM at `0x021EE4A0`), and update the `\P` advance loop at `0x0201E1C0..0x0201E230` (which currently advances `sl` by `0xC` per iteration instead of `r5` pixel width!).
3. **1-byte ASCII option (also evaluate in Phase 5):** Supporting 1-byte ASCII (`0x20..0x7E` excluding `0x5C` `\`) in `DrawText`/`MeasureLineWidth` keeps English scripts roughly the same byte size as Japanese scripts, completely eliminating any risk of signed 16-bit relative jump overflow in `dom2Orochi_X01.mes` (see `text.md`).
