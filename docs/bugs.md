# Bugs

Playtester reports: open `- [ ]`, fixed `- [x] (fixed in <build>)`, ruled `- [~]` with reason.
Release-candidate playtests (2026-12-21, build adf56970): DoM1 intro (72 calls), DoM2 intro (109), DoM3 opening (109).
No choice menus or free-roam field were reached by the agents (menus covered by the warp tours).

- [x] (fixed in a896b0b9) DoM1 `dom1OP_0701_1` Athena: "Weren't you told no more being late?" -> "Weren't you told not to be late anymore?"
- [x] (fixed in a896b0b9) DoM1 `dom1OP_0701_1` Daichi: "How'd we get there?" -> "Why would it come to that?"
- [x] (fixed in a896b0b9) DoM3 `dom3OP_0701` Shino: "Haohmaru-san's is street performing" -> "Haohmaru-san's act is street performing"
- [~] DoM1/DoM2 top-screen clock: "(Wed)" abuts a two-digit hour ("(Wed)12:00"). Reported by two playtesters. Original layout, legible; redrawing the HUD sprite would stale the whole 907-scene tour. Deferred to a post-1.0 patch.
- [~] DoM3 "klutziness", "Shino-san" vs "the lovely Shino-chan": intentional voice (Shino's self-reference joke; Haohmaru's dialect).
