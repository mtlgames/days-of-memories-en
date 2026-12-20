# Graphics brief - Days of Memories (NDS)

You redraw Japanese text drawn as graphics (title subtitles, menus, buttons, banners, map tags, nameplates) in English
for a fan patch. Work only on the groups named in your dispatch, one at a time in the order given, each one finished
before the next. Do all the drawing yourself; do not dispatch subagents.
Read files over ~4 KB in parts (Read with offset/limit): a context-mode plugin cuts whole reads of big files.
Write files only with your file-write/edit tools (no shell heredocs, no sed -i). `python -X utf8` for scripts.
`$SKILL` = `C:/Users/Nathan/.claude/plugins/marketplaces/retro-translation/skills/translate-retro-game`.

## Read first
1. `work/gfx/<group>.txt` - your rows: NitroFS sources, sizes, what each says, and notes.
2. `tools/gfx.py` (`--help`): renders a BG screen (char + screen + palette) or an OBJ tile sheet to PNG, and
   `gfx.py check` re-imports every `gfx/manifest.tsv` row. `tools/letter.py` (`--help`): the lettering (the game's
   own English VWF font from `tools/font_en.py`, MIT; the only font this project draws with). `tools/gfx_pilot.py`:
   the pilot (DoM1 banner "Apartment"): erase to the paper colour, draw centred text in exact palette colours.
3. `glossary.md` - names and places exactly as written there. `docs/re/graphics.md` - the survey.
4. `$SKILL/references/graphics.md` §Edit and re-import and §Lettering.

## How
1. Render each original with `python -X utf8 tools/gfx.py render work/gfx/orig/<name>.png <char> ...` (the command in
   your group file). It prints the manifest row for it. OBJ sheets: try `--cols` values (2, 4, 8, 16) until the text
   reads, then keep that value.
2. Write `tools/gfx_<group>.py` that reads the originals in `work/gfx/orig/` and writes the English images to
   `gfx/out/<group>/<name>.png` (same size), using `letter.draw` and only colours present in the original image
   (pick them from its pixels). Keep everything that isn't Japanese text pixel-identical (frames, art, logos, icons).
   Over artwork, restore the background behind removed text (copy from a clean neighbour column/row or a selected/
   unselected twin), don't flood it with a flat colour unless the original is flat there.
3. Write `gfx/<group>.tsv`: `png<TAB>JP<TAB>English` per image, and `gfx/<group>.manifest.tsv` with one manifest row per
   image (columns `group png char screen pal w bpp palidx cols`, no header, all 9 columns filled: use 0 for unused
   w/cols). The controller merges these into `gfx/manifest.tsv`.
4. Validate: `python -X utf8 tools/gfx.py check-rows gfx/<group>.manifest.tsv` must print OK (every image imports: exact
   palette colours, sizes). Then look: `python -X utf8 $SKILL/scripts/sheet.py EN.png --compare JP.png --zoom 4 --out
   work/gfx/<group>_<n>.png` and Read it: every letter readable, no Japanese left, nothing else changed.

## Style (one class = one look)
- Location banners and similar bars: regular weight (`bold=False`), 1 px outline in the original's outline colour,
  fill in the original's fill colour, centred, as the pilot.
- Buttons, tabs and menu labels: `bold=True` if it fits, else regular; same choice for every label of one sheet.
- Large titles/subtitles: `scale=2` (pixel-doubled), bold if it fits; keep the English logo art untouched.
- Selected/unselected (on/off, normal/pressed) twins: same wording and position in both, each in its own colours.
- Full words. If a name can't fit at regular weight, try `track=-1`; then two lines if the height allows
  (12 px per line incl. outline); report anything still not fitting with the shortest wording you'd accept.
- Weekdays: Sun Mon Tue Wed Thu Fri Sat. DoM3 hours (辰の刻 etc.): "Dragon Hour" style is too long: use the clock
  times the game means (辰 8am, 午 12pm, 未 2pm, 申 4pm, 戌 8pm) unless the sprite is wide enough for the zodiac name.

## You may write only
`gfx/<group>.tsv`, `gfx/<group>.manifest.tsv`, `gfx/out/<group>/`, `work/gfx/` (scratch), `tools/gfx_<group>.py`.
Don't edit `tools/gfx.py`, `tools/letter.py`, the build, `glossary.md` or another group's files; don't run the build
or an emulator, and don't commit. If you need a change to shared code, describe it in your report.

## Report (your final message)
Per group: images done, images not done and why, new terms (`JP<TAB>EN`), shared-code changes you need.
