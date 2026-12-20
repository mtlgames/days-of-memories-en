# Reverse-engineering notes

One file per subsystem (ROM map, font, text engine, graphics). Mark every finding with how far it is proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified before code depends on it.

Addresses are for the dump in `rom.sha1` unless a note says otherwise.

| File | Covers | State |
|---|---|---|
| [rom_map.md](rom_map.md) | Header, NitroFS layout (2,282 files), LZ10 compression, ARM9/OV0–OV3 memory map, autoloads, Main RAM arena (`0x021EE4A0..0x023E0000`) | verified |
| [font.md](font.md) | `/Font_DOM.nbfc` (8bpp 8×8 tiled, 224 rows, 3,366 glyphs + 15 free rows), `/Font_DOM.nbfp`, LRU cache, pixel blitter (`0x0201DD10`), VWF hook plan | verified |
| [text.md](text.md) | 2-byte glyph encoding (0 unknown / 658,193 glyphs), all 5 control codes, 18 plain `.mes` files, 865 `/Script/*.mes` bytecode opcodes, `s16` relative jump warning | verified |
| [debug.md](debug.md) | Task pool and screen handlers, OV1/field/Extra state bytes, script VM (PC/IP, record jump), warp method, string viewer, save layout + CRC-16/X-25 | verified |
| [graphics.md](graphics.md) | Complete graphics-text survey: titles, menus, name entry, HUD, save/load, 67 `eplace_*` banners, 6 map tag sheets, 23 heroine nameplates, Extra/Album/Ending/Sound | verified |
| [engine_en.md](engine_en.md) | Phase 5 VWF font (`0xD1..0xD4`), resident autoload hook (`0x021EE4A0`), 1-byte `0xFF`-terminated player names, OV1 Name Entry, OV3 choice width & 32-bit `op 0x29` jumps, measured box budgets | verified |
