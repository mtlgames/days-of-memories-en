"""Translation batches (docs/translator-brief.md): split untranslated text, check translator output, merge it back.

    python -X utf8 tools/batches.py split [--size 3500]   work/tl/bNNN.tsv and build/terms_bNNN.txt for untranslated JP
    python -X utf8 tools/batches.py check [bNNN ...] [--overflow-out FILE]   a batch's output; with no batch, all
                                                          shipped English; FILE: only the lines over their box, for
                                                          a fit agent to shorten and `fix` to apply
    python -X utf8 tools/batches.py merge bNNN ... [--overwrite]   check, then write the English into script/
    python -X utf8 tools/batches.py fix FILE [--dry] [--since PAIRS]   review fixes, id<TAB>English rows from any
                                                          batches: check, then overwrite (--dry: check only); --since:
                                                          skip and list rows whose English changed after that pairs file
                                                          (default: the work/review/ one FILE is named after, as
                                                          fix_b012.tsv for b012.txt; `--since none` turns it off)
    python -X utf8 tools/batches.py lint                  whole script: check, and every JP line has English or a
                                                          script/keep_jp.txt line "id reason" (the one-command check)
    python -X utf8 tools/batches.py pairs bNNN ... --out FILE [--lang2 FIELD]   reviewer pairs file, +-2 context lines;
                                                          --lang2 also lists each entry's FIELD (the existing translation)
    python -X utf8 tools/batches.py chapters [--synopsis docs/synopsis.md] [--out work/qa/story/chapters]
                                                          one story-pass file per chapter, in story order
    python -X utf8 tools/batches.py fit "text" [--box GROUP | --id ID]   width per line against that box's limit;
                                                          --id: that entry's limit and every check, as check runs them
    python -X utf8 tools/batches.py terms                 names and term families in 2+ batches missing from glossary.md
    python -X utf8 tools/batches.py refresh-terms         rewrite build/terms_bNNN.txt from the current glossary

Copied from the skill's assets/batches.py and adapted for Days of Memories (NDS).
Batch TSV: id, speaker, form, limit, JP. Output: work/tl/bNNN.out.tsv, id<TAB>English, every id once, same order
(or bNNN.out.json, one {"id": "English"} object in the same order).
"""
import csv
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TL = ROOT / "work/tl"
SCRIPT = ROOT / "script"
GLOSSARY = ROOT / "glossary.md"
MAX_ENTRIES = 150
STUB = 6  # a multi-line entry's last line shorter than this is an orphaned word
JAPANESE = re.compile(r"[぀-ヿ一-鿿]")
JP_PUNCT = re.compile(r"[、。，．・：？！「」『』（）〜…！-～―‘’“”]")
BLANK = " 　"

# ---- ADAPTER: Days of Memories (NDS) text format ----
TOKEN = re.compile(r"\{[^\}\n]*\}|\[[0-9A-Fa-f]{2}\]")  # control codes ({n}, {H}, {P11}, {P22}, {P}, {W}, {r}) and [XX]
FREE = {"{n}"}  # layout codes the English may place freely
VARIABLE = r"\{P(?:11|22)?\}"  # player surname/given name inserted at runtime
PRINTF = re.compile(r"%[-+ 0#]*\d*(?:\.\d+)?[cdiouxXeEfgGs]")  # sprintf'd text: EN keeps JP's conversions in order
HONORIFICS = {
    "さん": "-san",
    "くん": "-kun",
    "君": "-kun",
    "ちゃん": "-chan",
    "さま": "-sama",
    "様": "-sama",
    "先輩": "-senpai",
}
NEWLINE = "{n}"  # line break inside jp/en
PADS = set()
WIDTH_UNIT = "px"  # exact VWF pixel widths from tbl/vwf_widths.tsv (measured in Phase 5)
LISTS = {"chara_profile"}
COLUMNS = {"id": "id", "jp": "jp", "en": "en", "max": "max", "speaker": "speaker", "box": "box", "dup": "dup"}
ENTRIES = "entries"

_KEY = {}


def docs():
    """(path, doc, entries) per script file (JSON list / {"entries": [...]}, or CSV/TSV with COLUMNS);
    entries hold id, jp, en, and optionally speaker, box, max, dup."""
    loaded = []
    for path in sorted(p for ext in ("json", "csv", "tsv") for p in SCRIPT.rglob(f"*.{ext}")):
        if path.suffix == ".json":
            doc = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(doc, dict) and ENTRIES not in doc:
                continue
            entries = doc[ENTRIES] if isinstance(doc, dict) else doc
        else:
            with open(path, encoding="utf-8-sig", newline="") as f:
                reader = csv.DictReader(f, **dialect(path))
                doc = {"fields": reader.fieldnames or [], "rows": list(reader)}
            if COLUMNS["id"] not in doc["fields"] or COLUMNS["jp"] not in doc["fields"]:
                continue
            entries = []
            for row in doc["rows"]:
                e = {k: row[c] for k, c in COLUMNS.items() if c in row and row[c] is not None}
                e.setdefault("en", "")
                if "max" in e:
                    e["max"] = int(e["max"]) if e["max"].strip().isdigit() else 0
                e["_row"] = row
                entries.append(e)
        loaded.append((path, doc, entries))
    files = Counter(i for _, i in {(p.stem, e["id"]) for p, _, es in loaded for e in es})
    for path, doc, entries in loaded:
        for e in entries:
            _KEY[id(e)] = (e, f"{path.stem}:{e['id']}" if files[e["id"]] > 1 else e["id"])
    yield from loaded


def dialect(path):
    """TSV is plain tabs; CSV keeps standard quoting."""
    return dict(delimiter="\t", quoting=csv.QUOTE_NONE, quotechar=None) if path.suffix == ".tsv" else dict(delimiter=",")


def write_doc(path, doc):
    if path.suffix == ".json":
        path.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        return
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, doc["fields"], lineterminator="\n", **dialect(path))
        w.writeheader()
        w.writerows(doc["rows"])


def needs_english(entry):
    """Skip system data and control-code-only / plain-ASCII lines; keep kana, kanji, and JP punctuation lines."""
    if entry.get("data"):
        return False
    plain = TOKEN.sub("", entry.get("jp") or "").strip(BLANK)
    return bool(JAPANESE.search(plain) or JP_PUNCT.search(plain)) and not entry.get("en")


def group_of(entry):
    """Entries with the same value stay in one batch."""
    return entry.get("dup") or entry["id"]


def entry_key(entry):
    """Globally unique entry id (already includes script/root stem and offset/index)."""
    known = _KEY.get(id(entry))
    return known[1] if known and known[0] is entry else entry["id"]


def box_group(entry):
    """Map an entry to its measured group in docs/boxes.tsv."""
    eid = entry["id"]
    box = entry.get("box", "")
    if box == "prompt":
        return "prompt_mapmove" if eid.startswith("mapmove@") else "prompt_dialog"
    if box == "saveload":
        return "saveload_slot" if entry.get("index", 99) < 12 else "prompt_dialog"
    return box


# Measured pixel & line budgets per group (docs/boxes.tsv, verified in-game in Phase 5).
# (max_px, max_lines_per_page, last_line_px_or_None, max_chars_or_None)
BOX_BUDGETS = {
    "dialogue": (204, 3, 186, None),
    "choice": (204, 1, None, None),
    "speaker_name": (112, 1, None, None),
    "player_name": (48, 1, None, 9),
    "chara_profile": (116, 6, None, None),
    "ending_title": (188, 1, None, 32),
    "sound_title": (200, 1, None, 32),
    "credits": (116, 9, None, None),
    "prompt_dialog": (224, 3, None, None),
    "prompt_mapmove": (196, 1, None, 32),
    "saveload_slot": (220, 2, None, None),
}

# Worst-case runtime player-name width (48 px = max 6-tile Name Entry box / "Dainosuke")
VAR_MAX_PX = 48
_VWF_WIDTHS = None


def _load_widths():
    global _VWF_WIDTHS
    if _VWF_WIDTHS is None:
        _VWF_WIDTHS = {}
        wpath = ROOT / "tbl" / "vwf_widths.tsv"
        if wpath.is_file():
            for raw in wpath.read_text(encoding="utf-8").splitlines():
                ch, _, w = raw.partition("\t")
                if w.strip():
                    _VWF_WIDTHS[ch] = int(w)
    return _VWF_WIDTHS


def limit_label(entry):
    grp = box_group(entry)
    b = BOX_BUDGETS.get(grp)
    if not b:
        return f"{entry['max']}" if entry.get("max") else ""
    px, lpp, last_px, max_ch = b
    label = f"{px}px/{lpp}L"
    if last_px:
        label += f"(L{lpp}:{last_px}px)"
    if max_ch:
        label += f",{max_ch}ch"
    return label


def lines(en):
    """The English as the box shows it, one string per line (keeps variable codes for width())."""
    s = re.sub(r"\{[HWr]\}", "\n", en.replace(NEWLINE, "\n"))
    return [TOKEN.sub(lambda m: m[0] if re.fullmatch(VARIABLE, m[0]) else "", ln) for ln in s.split("\n")]


def width(line, entry):
    """Exact VWF pixel width of one line, counting {P}/{P11}/{P22} at worst-case 48 px."""
    if WIDTH_UNIT == "bytes":
        return len(line.encode())
    widths = _load_widths()
    total = 0
    pos = 0
    for m in re.finditer(VARIABLE, line):
        for ch in line[pos : m.start()]:
            total += widths.get(ch, 8)
        total += VAR_MAX_PX
        pos = m.end()
    for ch in line[pos:]:
        total += widths.get(ch, 8)
    return total


def width_problems(entry, en):
    """Check measured VWF pixel width, line-3 quill clearance, lines per page, and OV3 char caps."""
    grp = box_group(entry)
    if grp == "name_grid":
        return []
    b = BOX_BUDGETS.get(grp)
    if not b:
        if entry.get("max") and max(width(line, entry) for line in lines(en)) > entry["max"]:
            return [f"over the {entry['max']} limit"]
        return []
    px_lim, lpp, last_px, max_ch = b
    out = []
    if grp == "player_name":
        raw = en.encode("ascii", errors="replace")
        if len(raw) > 9 or "\\" in en:
            out.append(f"player_name must be <= 9 ASCII bytes without backslash (got {len(raw)})")
    if grp == "saveload_slot" and entry.get("index", 99) in range(2, 12):
        plain = TOKEN.sub("", en)
        if len(plain) > 3:
            out.append(f"saveload time label must be <= 3 glyphs (6-byte memcpy, got {len(plain)})")
    pages = re.split(r"\{[HWr]\}", en)
    for pi, page in enumerate(pages, 1):
        if pi > 1 and not page.strip(BLANK):
            continue
        plines = lines(page)
        if len(plines) > lpp:
            out.append(f"page {pi}: {len(plines)} lines > {lpp} max ({grp})")
        for li, ln in enumerate(plines, 1):
            lim = last_px if (last_px and li == lpp) else px_lim
            w = width(ln, entry)
            if w > lim:
                out.append(f"page {pi} line {li}: {w}px > {lim}px ({grp})")
            if max_ch is not None:
                ch_len = len(TOKEN.sub("", ln))
                if ch_len > max_ch:
                    out.append(f"page {pi} line {li}: {ch_len} chars > {max_ch} cap ({grp})")
    return out


def story(synopsis):
    """[(chapter, [entries in story order])]: each `## heading` of the synopsis with a `scripts: GLOB ..` line."""
    out = []
    for line in synopsis.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            out.append((line[3:].strip(), []))
        elif out and line.lower().startswith("scripts:"):
            for g in line.split(":", 1)[1].split():
                for path in sorted(SCRIPT.glob(g)):
                    doc = json.loads(path.read_text(encoding="utf-8"))
                    out[-1][1].extend(doc[ENTRIES] if isinstance(doc, dict) else doc)
    return out


TABLES = ["tbl/en.tbl"]
_glyphs = None


def encodable(char):
    """ASCII, or a glyph in TABLES."""
    global _glyphs
    if _glyphs is None:
        _glyphs = {line.split("=", 1)[1] for t in TABLES for line in (ROOT / t).read_text(encoding="utf-8").splitlines()
                   if "=" in line and not line.startswith("#")}
    return " " <= char <= "~" or char in _glyphs
# ---- end of ADAPTER ----


def kind(char):
    if "぀" <= char <= "ゟ":
        return "hiragana"
    if "゠" <= char <= "ヿ":
        return "katakana"
    if "一" <= char <= "鿿" or char == "々":
        return "kanji"
    return "other"


def has_term(jp, term):
    """term occurs as a whole kana or kanji run: ミン isn't in タイミング, くも isn't in ぼくも."""
    jp = jp.replace(" / ", "")
    for m in re.finditer(re.escape(term), jp):
        a, b = m.start(), m.end()
        if (a == 0 or kind(jp[a - 1]) != kind(term[0])) and (b == len(jp) or kind(jp[b]) != kind(term[-1])):
            return True
    return False


def glossary():
    """[(JP forms, EN forms, avoid forms)] from glossary.md's | JP | EN | max | notes | Avoid | tables."""
    rows = []
    if not GLOSSARY.exists():
        return rows
    phrasing = places = False
    for line in GLOSSARY.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            phrasing = line.strip() == "## Phrasing (from play)"
            places = line.strip() == "## Places"
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if phrasing:
            if line.startswith("|") and cells[0] not in ("Avoid", "") and not set(cells[0]) <= set("-: "):
                rows.append(([], [cells[1]] if len(cells) > 1 and cells[1] else [],
                             [x.strip() for x in cells[0].split("/") if x.strip()]))
            continue
        if line.startswith("|") and len(cells) >= 2 and cells[0] not in ("JP", "") and not set(cells[0]) <= set("-: "):
            avoid = [x.strip() for x in re.split(r"[/,]", cells[4]) if x.strip()] if len(cells) > 4 else []
            rows.append(([x.strip() for x in cells[0].split("/")], [x.strip() for x in cells[1].split("/")], avoid))
            if places:  # places take no honorific in English (glossary ruling)
                PLACES.update(x.strip() for x in cells[0].split("/"))
    return rows


PLACES = set()


def problems(entry, en, terms):
    """Every rule, on one line of English."""
    jp = entry["jp"]
    if not en.strip():
        return ["empty English"] if TOKEN.sub("", jp).strip(BLANK) else []
    out = []
    plain = TOKEN.sub("", en)
    if JAPANESE.search(plain):
        out.append("Japanese left in the English")
    if bad := sorted({c for c in plain if not encodable(c) and c != "\n" and not JAPANESE.match(c)}):
        out.append(f"unencodable characters {bad}")
    padded = [TOKEN.sub(lambda m: " " if m[0] in PADS else m[0], t) for t in (jp, en)]
    for side, cut, (j, e) in (("leading", str.lstrip, padded), ("trailing", str.rstrip, (jp, en))):
        if cut(j, BLANK) != j and cut(e, BLANK) == e:
            out.append(f"{side} blank differs from the JP")
    if re.search(r"\\u[0-9a-fA-F]{4}", en) or "\t" in en:
        out.append("escape sequence or tab in the English")
    if re.search(r" {3,}", plain.strip(BLANK)) and not re.search(f"[{BLANK}]{{2,}}", jp):
        out.append("run of spaces inside the English (padding to force a wrap? use the line-break code)")
    want = Counter(t.lower() for t in TOKEN.findall(jp) if not free(t))
    have = Counter(t.lower() for t in TOKEN.findall(en) if not free(t))
    if want != have:
        out.append(f"control codes differ: JP {dict(want)} EN {dict(have)}")
    if (fmt := [c[-1] for c in PRINTF.findall(jp)]) and fmt != [c[-1] for c in PRINTF.findall(en)]:
        out.append(f"printf conversions differ: JP {fmt} EN {[c[-1] for c in PRINTF.findall(en)]}")
    if re.search(VARIABLE + r"(st|nd|rd|th)\b", en):
        out.append('ordinal suffix after a variable (write "No. {P22}")')
    jp_plain = TOKEN.sub("", jp)
    en_terms = " ".join(TOKEN.sub(lambda m: " " if free(m[0]) else m[0], en).replace(NEWLINE, " ").split()).lower()
    for jps, ens, avoid in terms:
        hit = any(has_term(jp_plain, j) for j in jps)
        if hit and not any(" ".join(e.split()).lower() in en_terms for e in ens):
            out.append(f"glossary: {jps[0]} -> {ens[0]}")
        if not jps:
            out += [f"phrasing Avoid: {a}" + (f" (prefer {ens[0]})" if ens else "") for a in avoid
                    if re.search(rf"(?<!\w){re.escape(a)}(?!\w)", en, re.I)]
            continue
        out += [f"glossary Avoid: {a}" for a in avoid if (hit or not any(jps)) and re.search(rf"\b{re.escape(a)}\b", en)]
    names = [j for jps, _, _ in terms for j in jps if j not in PLACES]
    for jp_form, en_form in HONORIFICS.items():
        if any(n + jp_form in jp_plain and n + jp_form not in names for n in names) and en_form.lower() not in en.lower():
            out.append(f"honorific {jp_form} needs {en_form}")
    if entry.get("box") in LISTS and len(lines(en)) != len(lines(jp)):
        out.append(f"list has {len(lines(en))} lines, JP {len(lines(jp))}")
        return out + width_problems(entry, en)
    return out + width_problems(entry, en) + stub(en, jp)


def free(token):
    return token == NEWLINE or token in FREE or token in PADS or any(f.endswith(":") and token.startswith(f) for f in FREE)


def stub(en, jp=""):
    shown = [line.strip() for line in lines(re.sub(VARIABLE, "\0", en)) if line.strip()]
    if len(shown) < 2 or len(shown[-1]) >= STUB:
        return []
    jp_shown = [line.strip(BLANK) for line in lines(jp) if line.strip(BLANK)]
    if len(jp_shown) > 1 and len(jp_shown[-1]) <= STUB:
        return []
    last, prev = shown[-1], shown[-2]
    if "\0" in last or not re.search(r"\w", last) or prev[-1] in ".!?…‼:" or not last[0].islower():
        return []
    return [f"stub last line {last!r}"]


def index():
    result = {}
    for _, _, entries in docs():
        for e in entries:
            key = entry_key(e)
            if key in result:
                raise ValueError(f"duplicate batch key {key!r}: repeated within one file: supply a unique addr or adapt entry_key")
            result[key] = e
    return result


def read_tsv(path):
    return [line.split("\t") for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def existing():
    return sorted(TL.glob("b[0-9][0-9][0-9].tsv"))


def split(size):
    """Numbers on from the last batch and leaves out ids already batched, so a repeat run can't duplicate work."""
    index()
    TL.mkdir(parents=True, exist_ok=True)
    (ROOT / "build").mkdir(exist_ok=True)
    taken = {r[0] for p in existing() for r in read_tsv(p)}
    n = max((int(p.stem[1:]) for p in existing()), default=0)
    groups = {}
    for _, _, entries in docs():
        for e in entries:
            if needs_english(e) and entry_key(e) not in taken:
                groups.setdefault(group_of(e), []).append(e)
    batches, cur, chars = [], [], 0
    for group in groups.values():
        c = sum(len(TOKEN.sub("", e["jp"])) for e in group)
        if cur and (chars + c > size or len(cur) + len(group) > MAX_ENTRIES):
            batches.append(cur)
            cur, chars = [], 0
        cur += group
        chars += c
    if cur:
        batches.append(cur)
    terms = glossary()
    for batch in batches:
        n += 1
        name = f"b{n:03d}"
        path = TL / f"{name}.tsv"
        if path.exists():
            sys.exit(f"{path} already exists")
        rows = [f"{entry_key(e)}\t{e.get('speaker', '')}\t{e.get('box', '')}\t{limit_label(e)}\t{e['jp']}" for e in batch]
        path.write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
        write_terms(name, " ".join(TOKEN.sub("", e["jp"]) for e in batch), terms)
    print(f"{len(batches)} new batches in {TL}, {len(taken)} ids already batched")


def write_terms(name, jps, terms):
    """build/terms_<name>.txt: the glossary rows whose JP occurs in the batch, plus the phrasing Avoid list."""
    # JP and EN forms listed in step (麻宮 アテナ / アテナ -> Athena Asamiya / Athena) pair up by position
    used = [(j, ens[k] if len(ens) == len(jpl) else " / ".join(ens)) for jpl, ens, _ in terms
            for k, j in enumerate(jpl) if has_term(jps, j)]
    never = [f"never write\t{a}" + (f"  (write: {ens[0]})" if ens else "") for jpl, ens, av in terms if not jpl
             for a in av]
    (ROOT / f"build/terms_{name}.txt").write_text("".join(f"{j}\t{e}\n" for j, e in used)
                                                  + "".join(f"{x}\n" for x in never)
                                                  or "(no glossary terms in this batch)\n", encoding="utf-8", newline="\n")


def refresh_terms():
    """Rewrite every batch's terms file from the current glossary (after a glossary update between waves)."""
    terms = glossary()
    (ROOT / "build").mkdir(exist_ok=True)
    for p in existing():
        write_terms(p.stem, " ".join(TOKEN.sub("", r[-1]) for r in read_tsv(p)), terms)
    print(f"{len(existing())} terms files rewritten")
    return 0


def read_out(batch):
    """[(id, English)] from bNNN.out.tsv, else bNNN.out.json ({"id": "English"}); [] when neither exists."""
    tsv, js = TL / f"{batch}.out.tsv", TL / f"{batch}.out.json"
    if tsv.exists():
        return [(r[0], "\t".join(r[1:])) for r in read_tsv(tsv)]
    if not js.exists():
        return []
    rows = list(json.loads(js.read_text(encoding="utf-8")).items())
    if bad := [k for k, v in rows if not isinstance(v, str)]:
        sys.exit(f"{js}: values must be strings: {bad[:8]}")
    return rows


def check_batch(batch, entries, terms):
    want = [r[0] for r in read_tsv(TL / f"{batch}.tsv")]
    rows = read_out(batch)
    bad = []
    if [r[0] for r in rows] != want:
        got = [r[0] for r in rows]
        dup = sorted(i for i, c in Counter(got).items() if c > 1)
        bad.append(f"ids differ: missing {sorted(set(want) - set(got))[:8]} extra {sorted(set(got) - set(want))[:8]} "
                   f"duplicate {dup[:8]} (order must match too)")
    keep = keep_jp()
    rows = [r for r in rows if r[0] not in keep]  # kept-Japanese ids are never checked or merged
    for eid, en in rows:
        if eid in entries:
            bad += [f"{eid}: {p}: {en!r}" for p in problems(entries[eid], en, terms)]
    return bad, dict(rows)


def keep_jp():
    """ids listed in script/keep_jp.txt ("id reason" lines)."""
    path = SCRIPT / "keep_jp.txt"
    lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    return {ln.split()[0] for ln in lines if ln.strip() and not ln.startswith("#")}


def merge(new, overwrite):
    """Refuses to replace different English unless told to, before anything is written."""
    if not overwrite:
        for _, _, entries in docs():
            for e in entries:
                if entry_key(e) in new and e.get("en") and e["en"] != new[entry_key(e)]:
                    sys.exit(f"{e['id']} would lose {e['en']!r}: pass --overwrite if that is meant")
    changed = 0
    for path, doc, entries in docs():
        touched = False
        for e in entries:
            if entry_key(e) in new and e.get("en") != new[entry_key(e)]:
                if "_row" in e:
                    e["_row"][COLUMNS["en"]] = new[entry_key(e)]
                else:
                    e["en"] = new[entry_key(e)]
                    if "status" in e:
                        e["status"] = "done"
                touched = True
                changed += 1
        if touched:
            write_doc(path, doc)
    print(f"merged: {changed} entries changed")


def check_all(entries, terms, strict):
    """All shipped English; strict (lint) also fails JP with no English unless script/keep_jp.txt lists it."""
    bad = [f"{i}: {p}: {e['en']!r}" for i, e in entries.items() if e.get("en") for p in problems(e, e["en"], terms)]
    if strict:
        path = SCRIPT / "keep_jp.txt"
        rows = [line.split(None, 1) for line in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []
        keep = {r[0] for r in rows if r and not r[0].startswith("#")}
        bad += [f"keep_jp.txt: {r[0]}: no reason" for r in rows if len(r) == 1 and not r[0].startswith("#")]
        bad += [f"{i}: no English (if meant, add `{i} <reason>` to script/keep_jp.txt)" for i, e in entries.items()
                if needs_english(e) and i not in keep and e["id"] not in keep]
    print(f"{len(entries)} entries, {len(bad)} problems")
    print("\n".join(bad[:200]))
    return 1 if bad else 0


def overflow(path, rows, entries):
    """id, limit, problem, JP, English for each line over its box."""
    out = [f"{i}\t{limit_label(entries[i])}\t{'; '.join(w)}\t{entries[i]['jp']}\t{en}" for i, en in rows
           if i in entries and en and (w := width_problems(entries[i], en))]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(r + "\n" for r in out), encoding="utf-8", newline="\n")
    print(f"{len(out)} lines over their box to {path}")


def digest(en):
    return hashlib.sha1(en.encode("utf-8")).hexdigest()[:10]


def stale(rows, since):
    seen = dict(r[:2] for r in read_tsv(ROOT / f"{since}.hashes"))
    now = {k: v for p in existing() for k, v in read_out(p.stem)}
    now.update((k, e["en"]) for k, e in index().items() if e.get("en"))
    old = [r for r in rows if r[0] in seen and now.get(r[0], "") != r[1] and digest(now.get(r[0], "")) != seen[r[0]]]
    return old, [r for r in rows if r not in old]


def reviewed(name):
    """The pairs file a fix file's name points to (fix_b012.tsv -> work/review/b012.txt), or None: story, polish and
    term fixes come from no pairs file and are never held back."""
    stems = [p.name[:-len(".txt.hashes")] for p in (ROOT / "work/review").glob("*.txt.hashes")]
    hits = [s for s in stems if re.search(rf"(?<![A-Za-z0-9]){re.escape(s)}(?![A-Za-z0-9-])", Path(name).stem)]
    return f"work/review/{max(hits, key=len)}.txt" if hits else None


def pairs(names, out, lang2=None):
    """Reviewer pairs file: `>> id | JP` / EN for each batch entry, neighbours within 2 lines as context."""
    want, new = set(), {}
    for b in names:
        want |= {r[0] for r in read_tsv(TL / f"{b}.tsv")}
        new.update(read_out(b))
    text, entries_by_key = [], {}
    for path, _, entries in docs():
        keys = [entry_key(e) for e in entries]
        entries_by_key.update((k, e.get("en", "")) for k, e in zip(keys, entries))
        show = sorted({j for n, k in enumerate(keys) if k in want for j in range(max(0, n - 2), min(len(keys), n + 3))})
        if show:
            text.append(f"## {path.relative_to(SCRIPT).as_posix()}")
        for j, n in enumerate(show):
            if j and n != show[j - 1] + 1:
                text.append("   ...")
            e, k = entries[n], keys[n]
            text.append(f"{'>>' if k in want else '  '} {k} | {e['jp']}")
            text.append(f"   {new.get(k, e.get('en', ''))}")
            if lang2:
                text.append(f"   [{lang2}] {e.get(lang2, '')}")
    text.append(f"## END - {len(want)} entries")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(text) + "\n", encoding="utf-8", newline="\n")
    shown = {k: new.get(k, entries_by_key.get(k, "")) for k in want}
    (out.parent / f"{out.name}.hashes").write_text("".join(f"{k}\t{digest(v)}\n" for k, v in sorted(shown.items())),
                                                   encoding="utf-8", newline="\n")
    print(f"{len(want)} entries to {out}")
    return 0


def chapters(synopsis, out):
    """One file per chapter for the story pass, `>> id | speaker | JP` / EN in story order."""
    out.mkdir(parents=True, exist_ok=True)
    placed, written = set(), set()
    for n, (name, entries) in enumerate(story(synopsis), 1):
        slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_") or "chapter"
        path = out / f"{n:02d}_{slug}.txt"
        rows = [f">> {entry_key(e)} | {e.get('speaker', '')} | {e['jp']}\n   {e.get('en', '')}\n" for e in entries if e.get("jp")]
        path.write_text("".join(rows) + f"## END - {len(rows)} entries\n", encoding="utf-8", newline="\n")
        placed |= {entry_key(e) for e in entries}
        written.add(path.name)
    lost = [k for k, e in index().items() if e.get("jp") and k not in placed]
    stray = sorted(p.name for p in out.glob("*.txt") if p.name not in written)
    print(f"{len(written)} chapters in {out}")
    if stray:
        print(f"warning: old chapter files not written this run: {stray[:8]}")
    if lost:
        print(f"{len(lost)} entries in no chapter (add `scripts:` globs to {synopsis}): {lost[:8]}")
    return 1 if lost or not written else 0


def fit(text, box=None, key=None):
    entry = index().get(key) if key else next((e for e in index().values() if e.get("box") == box), None) if box else {}
    if entry is None:
        sys.exit(f"no entry {key!r}" if key else f"no entry has box {box!r}")
    for line in lines(text):
        print(f"{width(line, entry):5}  {line}")
    bad = problems(entry, text, glossary()) if key else width_problems(entry, text) + stub(text)
    print(f"limit {entry.get('max') or 'none'}: " + ("; ".join(bad) or "OK"))
    return 1 if bad else 0


def terms():
    """Katakana runs, 『』/「」 names and 弱/中/強, 小/中/大 families in 2+ batches that glossary.md lacks."""
    known = {j for jps, _, _ in glossary() for j in jps}
    seen, tiers = {}, {}
    for p in existing():
        jp = "\n".join(r[-1] for r in read_tsv(p))
        found = {t.strip("・") for t in re.findall(r"[ァ-ヺ][ァ-ヺー・]{2,}", jp)}
        found |= {a or b for a, b in re.findall(r"『([^』\n]{1,12})』|「([^」。、！？…\n]{1,12})」", jp)}
        for t in found - known:
            seen.setdefault(t, set()).add(p.stem)
        for stem, tier in re.findall(r"([ァ-ヺー]{2,}|[一-鿿]{2,})([弱中強小大])", jp):
            tiers.setdefault(stem, {}).setdefault(tier, set()).add(p.stem)
    for stem, by in tiers.items():
        for family in ("弱中強", "小中大"):
            got = [t for t in family if t in by]
            if len(got) > 1 and not any(stem in j for j in known):
                seen[f"{stem}{'/'.join(got)}"] = set().union(*(by[t] for t in got))
    rows = sorted(((len(b), t, sorted(b)) for t, b in seen.items() if len(b) > 1), key=lambda r: (-r[0], r[1]))
    for n, t, b in rows:
        print(f"{t}\t{n} batches\t{' '.join(b[:6])}")
    print(f"{len(rows)} terms in 2+ batches missing from {GLOSSARY.name}")
    return 0


def opt(args, flag, default=None):
    if flag not in args:
        return default
    i = args.index(flag)
    value = args[i + 1]
    del args[i:i + 2]
    return value


def main(argv):
    if "-h" in argv or "--help" in argv:
        print(__doc__)
        return 0
    if not argv:
        sys.exit(__doc__)
    cmd, args = argv[0], list(argv[1:])
    if cmd == "split":
        return split(int(args[args.index("--size") + 1]) if "--size" in args else 3500)
    if cmd == "terms":
        return terms()
    if cmd == "refresh-terms":
        return refresh_terms()
    if cmd == "fit":
        box, key = opt(args, "--box"), opt(args, "--id")
        return fit(" ".join(args), box, key)
    if cmd == "chapters":
        return chapters(ROOT / opt(args, "--synopsis", "docs/synopsis.md"), ROOT / opt(args, "--out", "work/qa/story/chapters"))
    if cmd == "pairs":
        out, lang2 = opt(args, "--out"), opt(args, "--lang2")
        if not out or not args:
            sys.exit(__doc__)
        return pairs(args, ROOT / out, lang2)
    if cmd == "fix":
        dry, since = "--dry" in args, opt(args, "--since")
        names = [a for a in args if a != "--dry"]
        if len(names) != 1:
            sys.exit(__doc__)
        rows = [(r[0], "\t".join(r[1:])) for r in read_tsv(ROOT / names[0])]
        since = since or reviewed(names[0])
        if since and since != "none":
            old, rows = stale(rows, since)
            if old:
                print(f"{len(old)} rows skipped, English changed since {since} was reviewed (review them again; "
                      "--since none writes them anyway):")
                print("\n".join(f"  {i}" for i, _ in old))
        entries, terms_ = index(), glossary()
        bad = [f"{i}: {p}: {en!r}" for i, en in rows
               for p in (problems(entries[i], en, terms_) if i in entries else ["unknown id"])]
        print(f"{names[0]}: " + ("OK" if not bad else f"{len(bad)} problems"))
        for line in bad:
            print("  " + line)
        if not bad and not dry:
            merge(dict(rows), True)
        return 1 if bad else 0
    overwrite = "--overwrite" in args
    over = opt(args, "--overflow-out")
    names = [a for a in args if a != "--overwrite"]
    entries, terms_ = index(), glossary()
    if over:
        overflow(ROOT / over, [r for b in names for r in read_out(b)] if names else
                 [(i, e.get("en", "")) for i, e in entries.items()], entries)
    if cmd == "lint" or cmd == "check" and not names:
        return check_all(entries, terms_, cmd == "lint")
    if cmd not in ("check", "merge") or not names:
        sys.exit(__doc__)
    failed = 0
    for batch in names:
        bad, rows = check_batch(batch, entries, terms_)
        failed += bool(bad)
        print(f"{batch}: " + ("OK" if not bad else f"{len(bad)} problems"))
        for line in bad:
            print("  " + line)
        if cmd == "merge" and not bad:
            merge(rows, overwrite)
    return 1 if failed else 0


def _selftest():
    import tempfile
    global ROOT, TL, SCRIPT, GLOSSARY, _glyphs
    real_root = ROOT
    with tempfile.TemporaryDirectory() as d:
        ROOT = Path(d)
        TL, SCRIPT, GLOSSARY = ROOT / "work/tl", ROOT / "script", ROOT / "glossary.md"
        SCRIPT.mkdir()
        (ROOT / "tbl").mkdir()
        (ROOT / "tbl/jp.tbl").write_text((real_root / "tbl/jp.tbl").read_text(encoding="utf-8"), encoding="utf-8")
        _glyphs = None
        GLOSSARY.write_text("| JP | EN | max | notes | Avoid |\n|---|---|---|---|---|\n| ミン | Min | | | Mynn, Minn |\n", encoding="utf-8")
        script = [
            {"id": "a", "jp": "ミンが来た{n}", "en": "", "max": 20},
            {"id": "b", "jp": "タイミング", "en": ""},
            {"id": "c", "jp": "", "en": ""},
            {"id": "d", "jp": "{P22}番", "en": "", "max": 10},
        ]
        (SCRIPT / "s.json").write_text(json.dumps(script), encoding="utf-8")
        assert main(["split"]) is None
        assert [r[0] for r in read_tsv(TL / "b001.tsv")] == ["a", "b", "d"]
        assert "ミン\tMin" in (ROOT / "build/terms_b001.txt").read_text(encoding="utf-8")
        split(3500)
        assert len(existing()) == 1
        out = TL / "b001.out.tsv"
        out.write_text("a\tHe came\nb\tTiming\n", encoding="utf-8")
        assert main(["check", "b001"]) == 1
        out.write_text("a\tMin came\nb\tTiming\nd\t{P22}th\n", encoding="utf-8")
        assert main(["merge", "b001"]) == 1
        assert index()["a"]["en"] == ""
        out.write_text("a\tMinn and Min came\nb\tTiming\nd\tNo. {P22}\n", encoding="utf-8")
        assert main(["check", "b001"]) == 1
        out.write_text("a\tMin came\nb\tThe timing\nd\tNo. {P22}\n", encoding="utf-8")
        assert main(["merge", "b001"]) == 0 and index()["b"]["en"] == "The timing"
        assert main(["check"]) == 0
        assert main(["check", "--overflow-out", "work/over.tsv"]) == 0 and not (ROOT / "work/over.tsv").read_text()
        out.write_text("a\tMin came\nb\tThe timing\nd\tNumber {P22} of many\n", encoding="utf-8")
        assert main(["check", "b001", "--overflow-out", "work/over.tsv"]) == 1
        assert (ROOT / "work/over.tsv").read_text(encoding="utf-8").startswith("d\t10\tover the 10 limit\t")
        out.write_text("a\tMin arrived\nb\tThe timing\nd\tNo. {P22}\n", encoding="utf-8")
        try:
            main(["merge", "b001"])
            raise AssertionError("merge replaced English")
        except SystemExit:
            pass
        assert main(["merge", "b001", "--overwrite"]) == 0 and index()["a"]["en"] == "Min arrived"
        assert main(["pairs", "b001", "--out", "work/review/b001.txt"]) == 0
        (ROOT / "edit.tsv").write_text("b\tThe right timing\n", encoding="utf-8")
        assert main(["fix", "edit.tsv"]) == 0
        (ROOT / "review.tsv").write_text("a\tMin came back\nb\tTiming!\n", encoding="utf-8")
        assert main(["fix", "review.tsv", "--since", "work/review/b001.txt"]) == 0
        assert index()["a"]["en"] == "Min came back" and index()["b"]["en"] == "The right timing"
        GLOSSARY.write_text(GLOSSARY.read_text(encoding="utf-8") + "\n## Phrasing (from play)\n\n"
                            "| Avoid | Prefer | why | from |\n|---|---|---|---|\n"
                            "| thou art / ye | you are | plain modern speech | human QA 003 |\n", encoding="utf-8")
        t = glossary()
        assert ([], ["you are"], ["thou art", "ye"]) in t and not any("Avoid" in j for j, _, _ in t)
        assert problems({"jp": "タイミング"}, "Thou art late", t) == ["phrasing Avoid: thou art (prefer you are)"]
        assert problems({"jp": "タイミング"}, "Yes, you are late", t) == []
    print("selftest ok")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:] == ["--selftest"]:
        _selftest()
    else:
        sys.exit(main(sys.argv[1:]))
