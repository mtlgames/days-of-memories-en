# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

Answers D1-D3, D5-D7 come from the owner's harness prompt (pre-set answers for every one-shot run).

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-20 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western order (given name first). |
| D2 | 2026-12-20 | Romanization source for names | official art, earlier patch, Hepburn | Official English names where they exist, else an earlier fan patch, else Hepburn without macrons. |
| D3 | 2026-12-20 | Credits | stay Japanese, translate | English. |
| D4 | 2026-12-20 | Abbreviations | engine work first (default), abbreviate | Default: engine work first; abbreviate only as a flagged last resort. |
| D5 | 2026-12-20 | Graphics text left in Japanese | none (default), list | Translate all (titles, menus, banners, cards); keep the original Japanese logo only if it has no official English version. |
| D6 | 2026-12-20 | Specs and plans | need approval, pre-approved | Pre-approved; keep going through checkpoints. |
| D7 | 2026-12-20 | Existing saves / review agent | user saves; review agent | No saves provided: build the debug tool. Review agent `antigravity:gemini-4-neon-high` (harness setting). |
| D8 | 2026-12-21 | Mini-logo subtitles (menu_b, extra_menusub, 4 px tall) | translate, keep as logo art, erase | Erase (agent default under D5; unreadable at that size in any language): plain bar (DoM1), plain glow (DoM2), one plate (DoM3). Full-size logo subtitles (title, ending/sound top screens) are translated. |
| D9 | 2026-12-21 | Staff readings in orochiendroll | reviewer's, common readings | 水野将史 = Masafumi Mizuno (MobyGames credits him as programmer on SNK vs. Capcom: Card Fighters DS, SNK 2006). 波多野裕典 Hironori Hatano and 白津孝泰 Takayasu Shiratsu kept: no English credit found (agent default). |
| D10 | 2026-12-21 | Review agent fallback | story pass | Skill's review_agent.py rejects antigravity (only claude/codex/opencode); story pass for release uses claude:claude-sonnet-5-5. |
| D11 | 2026-12-29 | 5 stray grey pixels on the inactive "Page 1" tab of the save screen, in v1.0 too | fix before v1.1, accept for v1.1 | Accepted for v1.1, fix in a later version (`docs/bugs.md`). Covers only this flaw on the 8 sheets `stress_*_slots_zoom` and `stress_*_4`; no other failed check. |
| D12 | 2026-12-29 | 7 small menu flaws, all in v1.0 too: "Log" label 1-2 px right of centre; "Config" title 1 px low; "8h" ends 3 px left of "12h"/"15h" in save slots; Yes/No prompt text 2 px from the box edge; inactive Page tab labels 2 px too far right; selected Config labels 1 px too far right; faint dotted row on the inactive "Page 3" tab | fix before v1.1, accept for v1.1 | Accepted for v1.1, fix in a later version (`docs/bugs.md`). Covers exactly these 7: a tour sheet passes only if its sole findings are among them or D11. |
| D13 | 2026-12-29 | Findings on the 12 save/config tour sheets (`stress_*_3`, `stress_*_4`, `stress_*_slots_zoom`) that v1.0 already has; the clock in the save slots makes them need a new review after every re-shoot | accept for v1.1 anything unchanged from v1.0 on these sheets, accept only the 5 new findings, fix first | Accepted for v1.1, fix in a later version (`docs/bugs.md`): the 5 style flaws ("Save" heading, "Config" title contrast, selected Config button colours, "20h" zero, "Log" right edge) and any other finding on these 12 sheets where a pixel comparison shows the area is identical to the approved v1.0 sheet. Not covered: the clock time area, any other sheet, any other failed check. |
