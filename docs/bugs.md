# Bugs

Playtester reports: open `- [ ]`, fixed `- [x] (fixed in <build>)`, ruled `- [~]` with reason.
Release-candidate playtests (2026-12-21, build adf56970): DoM1 intro (72 calls), DoM2 intro (109), DoM3 opening (109).
No choice menus or free-roam field were reached by the agents (menus covered by the warp tours).

- [ ] (later version; accepted for v1.1, D11) Save screen: 5 stray grey pixels on the inactive "Page 1" tab, the end of the Japanese label. `tools/gfx_config.py` clears only each tab's left sprite: also `rowfill(s, (0, 3, 1, 15), 2)` on the right ones (`get_sprite(img, 8, ta + 32, 4, 2)`, `(img, 8, tb + 32, 4, 4)`).
- [ ] (later version; accepted for v1.1, D12) Menu art, all in v1.0 too, found by the v1.1 sheet reviews; `tools/gfx_config.py`: inactive Page tab labels 2 px too far right (`put` x 38 -> 36); faint dotted row on the inactive "Page 3" tab (`rowfill` source x 5 -> 6); selected Config labels 1 px too far right (option_switchs x 80 -> 79); "Config" title 1 px low; "Log" label 1-2 px too far right (it is on every dialogue box: moving it changes nearly every tour sheet).
- [ ] (later version; accepted for v1.1, D12) Save slots, `script/root/saveload.json`: "8h" ends 3 px left of "12h"/"15h"; Yes/No prompt text starts 2 px from the box edge (the Japanese indents by 2 full-width spaces).
- [ ] (later version; accepted for v1.1, D13) Menu style, all in v1.0 too, found by the v1.1 sheet review: "Save" heading thin, without the original's white outline; "Config" title low contrast (white on pale pink); selected Config button colours swapped against the original (pink on white outline); "0" in "20h" is a slashed zero that looks filled in; right edge of the "Log" button art erased.
- [x] (fixed in v1.1, issue #1) Garbage text, then a freeze, after picking any place on the city map in a story search: 18 scripts (DoM1 Athena 7/30 and 7/31, Leona, Mai x4; DoM2 Fio x2, Hotaru, Mary, Mature, Shizuku; DoM3 Iroha, Mina, Nakoruru, Rinka, Shiki). Op `0x1F` kept its Japanese resume offset (`docs/re/text.md`).
- [~] The autosave v1.0 writes during that freeze holds a bad position: Continue stays black on any build. Use a manual save from before the search. Other v1.0 saves are fine (same script layout).
- [x] (fixed in a896b0b9) DoM1 `dom1OP_0701_1` Athena: "Weren't you told no more being late?" -> "Weren't you told not to be late anymore?"
- [x] (fixed in a896b0b9) DoM1 `dom1OP_0701_1` Daichi: "How'd we get there?" -> "Why would it come to that?"
- [x] (fixed in a896b0b9) DoM3 `dom3OP_0701` Shino: "Haohmaru-san's is street performing" -> "Haohmaru-san's act is street performing"
- [~] DoM1/DoM2 top-screen clock: "(Wed)" abuts a two-digit hour ("(Wed)12:00"). Reported by two playtesters. Original layout, legible; redrawing the HUD sprite would stale the whole 907-scene tour. Deferred to a post-1.0 patch.
- [~] DoM3 "klutziness", "Shino-san" vs "the lovely Shino-chan": intentional voice (Shino's self-reference joke; Haohmaru's dialect).
