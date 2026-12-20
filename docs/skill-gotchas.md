# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- emulator-qa.md §Debug tool: scene_states.py uses the scene name as a file and folder name, so a ':' in it (`dom1:script`) fails on Windows with WinError 267; name scenes with filename-safe characters.
- emulator-qa.md §Debug tool: `emu.py --mash` presses through the warp's own menu steps too (it stalled on name entry); save a state at the warped scene with `--state-out`, then mash from it with `--state-in`.
- emulator-qa.md §Debug tool: NDS overlays arrive over several frames after their first word appears, so a warp that patches an overlay's table must retry until the expected data is there, not act on the first frame the code word matches.
- emulator-qa.md §Debug tool (string viewer): a script VM that adds the waiting record's size field on A can be steered by patching that size (`target - PC`) before the press; writing PC alone moved nothing on screen.
- pipeline.md §Identity: NitroSDK LZ10 uses greedy longest match with `min_disp=2` (`bo >= 1`), farthest-match tie-break (forward scan from window start), and 4-byte `0x00` padding — matched 2,280/2,280 NitroFS files byte-for-byte.
- platform-nds.md §Assembling hooks: keystone prints `error: out of range pc-relative fixup value` to stderr on an unencodable ARM `adr` without raising a Python exception, and `ks.asm()` encodes input as strict ASCII (non-ASCII characters inside `@` comments raise `UnicodeEncodeError`); place data tables at fixed offsets loaded via `ldr rX, lit_label` and verify all PC-relative loads with capstone.
- platform-nds.md §Text hooks: in 2-byte `(col, row)` font engines, `0x00` is a live first byte for every `col = 0` full-width glyph (e.g. `00 05` = `６`), so a 1-byte ASCII string mode must use an unused byte like `0xFF` as its terminator instead of NUL (`0x00`).
