# Translator brief - Days of Memories (NDS, SNK Playmore, 2007)

You translate part of the Japanese script of Days of Memories into English for a fan patch. It is a compilation of
three SNK dating sims starring SNK fighting-game heroines: DoM1 (a modern summer romance, the player is high-school
boy Daichi Murakami), DoM2 (a modern summer in a university town, player Yu Amagi, with an Orochi side plot) and DoM3
(Edo-period Oedo, player Dainosuke Murakami). Light, warm, comedic romance with fighting-game in-jokes.
Work only on the batches named in your dispatch, one at a time in the order given, each to a passing check before the
next. Do all translation yourself; do not dispatch subagents.
Read files over ~4 KB in parts (Read with offset/limit); a whole read of a big file may come back cut by the
context-mode plugin.

## Read first
1. `docs/style-reference.md` - character voices and example pairs. Match this voice.
2. `build/terms_<batch>.txt` - binding glossary rows for this batch (full table in `glossary.md` if you need more).
3. `docs/synopsis.md` - plot per game and heroine route, who is who. Don't give a reveal away early.

## Input: `work/tl/<batch>.tsv`
`id<TAB>speaker<TAB>box<TAB>limit<TAB>Japanese`. Speaker `{P22}` is the player (the protagonist); a blank speaker is
narration or a choice. Lines are in story order: use neighbours for context.

## Output: `work/tl/<batch>.out.tsv`, written with your file-write tool (not a shell heredoc)
`id<TAB>English`, every input id once, same order. Plain ASCII only: straight quotes, `...`, `--`. No tabs inside.

## Control codes (the hard part; `check` enforces them)
- `{n}` is a line break. There is NO auto-wrap: you place every `{n}` yourself. You may add or remove `{n}` freely.
- `{H}` ends a page (waits for a key press). Keep exactly as many `{H}` as the JP, in the same places between
  sentences; each page is its own box. Never add or drop one.
- Dialogue box (`204px/3L(L3:186px)`): at most 3 lines per page, each line <= 204 px, the 3rd line <= 186 px (about
  38 / 34 average characters). A page that ends a line with `{H}` needs no `{n}` before it.
- `{P22}` (player's given name), `{P11}` (surname), `{P}`: copy each one exactly; the check counts them as 48 px.
  No suffix glued on ("{P22}'s" is fine; "{P22}th" is not), no a/an before them. Honorific after the player name
  (`{P22}くん`) -> `{P22}-kun`.
- Copy every other `{...}` and `[XX]` code exactly.
- Choices (`choice`): one line <= 204 px. Speaker names (`speaker_name`): <= 112 px, one line.
- Dry-run: `python -X utf8 tools/batches.py fit "text{n}more" --id <id>` shows px per line and every check.

## Validate
Run `python -X utf8 tools/batches.py check <batch>` from the repo root and fix every reported id until it prints OK.

## Style
- Faithful: keep the information and order of ideas; adapt idiom, not meaning; add nothing, skip nothing. Adapt
  wordplay so the joke still lands (no translator notes).
- Keep the speaker audible. JP register markers carry voice and must become English devices: rough men's
  ぜ/ねぇ/テメェ ("ya", "dammit", clipped grammar), old men's じゃ/のう/わし ("eh?", "my boy"), feminine
  かしら/わよ/のね ("I wonder...", "you know"), Kula's childish speech, Jenet's pirate-boss swagger, Mature's cool
  irony, DoM3's period speech (light archaic flavour: "milord", "I shall"; never Shakespearean). A line any speaker
  could have said is a mistake.
- Thoughts in （） stay in parentheses: `(Phew, the concert's over...)`.
- Sound effects (ガチャ, カランコロン, タタッ, ドサッ): short English onomatopoeia (`*Click*`, `*Ding-a-ling*`,
  `*Tap tap tap*`, `*Thud*`) with asterisks; laughs (アハハ, フフッ) as `Ahaha!`, `Heh.`.
- Names and terms exactly as in the glossary (Western order, given name first). Never abbreviate to fit: rephrase,
  and if it still can't fit, keep the meaning and report `LONG: id`.
- Honorifics kept and hyphenated: -san, -kun, -chan, -sama, -senpai (先輩 alone as a form of address: "Senpai").
  Name order: given name first.
- Punctuation: 「」 -> "...", 『』 -> '...', …… -> `...`, ！？ -> `!?`, ～/ー stretched words -> "Sooo", "Heyyy".
- Lines that end mid-sentence and continue in the next entry: make the pieces read in sequence.

## Consistency
Never edit `glossary.md`. For a recurring name or term not in it, pick a form, use it consistently, and report it.

## Mistakes reviewers found (read; grows between waves)
- Kept in `glossary.md` under "Decisions from earlier batches" (read it there).
- Don't romanize a common noun to satisfy a name rule (社 "shrine" is not Yashiro; 命 "life" is not Mikoto).
- 心が折れる is "my spirit breaks", not heartbreak. A club name takes no "-senpai" (工作部先輩 -> Crafts Club Senior).

## Report (reply with only this)
Files written and entry count; then any lines: `NEW TERM: jp -> en`, `UNSURE: id - note`, `LONG: id - note`.
