# Review-fix brief - Days of Memories (NDS)

You apply an independent reviewer's findings to translated batches. Work only on the batches in your dispatch.
Read files over ~4 KB in parts (Read with offset/limit); whole reads of big files come back cut by context-mode.

## Inputs per batch
- `work/review/<batch>.report.md`: the reviewer's report (Critical / Important / Minor).
- `work/tl/<batch>.tsv` (input: id, speaker, box, limit, JP) and `work/tl/<batch>.out.tsv` (id<TAB>English).
- `docs/translator-brief.md` (rules, control codes), `glossary.md` (rulings and "Decisions from earlier batches"),
  `docs/style-reference.md`.

## Do
1. For every Critical and Important finding: check it against the JP yourself. The reviewer is often right but not
   always (it may misread a control code, a glossary ruling or a pun). Apply the fix when it is right, in the
   translator's form (place `{n}` yourself, keep every `{H}` and code). Edit `<batch>.out.tsv` with your file-edit
   tool, one row at a time; never a script, sed or heredoc.
2. Also bring every line of the batch in step with glossary.md "Decisions from earlier batches" (it grows between
   waves: e.g. 〜先生 -> `-sensei`, Kaido's fixed end tag), even where the reviewer did not flag it.
3. Ignore Minor findings (they go to a later polish pass).
4. `python -X utf8 tools/batches.py check <batch>` must print OK before you move on.
5. Do not edit tools/, glossary.md, script/ or the report.

## Final message
Per batch, one line: `<batch>: fixed N, rejected M` then each rejected finding as `REJECT id - why`, and any
`NEW TERM` / glossary conflicts the reviewer raised that the controller should rule on.
