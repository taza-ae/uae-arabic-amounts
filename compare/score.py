#!/usr/bin/env python3
"""Score the saved library outputs with the checker.

    python compare/score.py           write results/ and figures/library-scores.svg
    python compare/score.py --check   fail if those files are out of date

Reads compare/predictions/*.csv (made by run_python.py and run_js.mjs).
"""
import csv
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from uae_amounts import check_arabic, check_english  # noqa: E402
from uae_amounts.rules import BY_ID  # noqa: E402

TASKS = {
    "number_ar": ("Whole numbers in Arabic words", "numbers.csv", "number"),
    "amount_ar": ("Dirham amounts in Arabic words", "amounts.csv", "fils"),
    "amount_ar_genitive": ("Dirham amounts in Arabic words, genitive", "amounts.csv", "fils"),
    "amount_en": ("Dirham amounts in English words", "amounts.csv", "fils"),
}

NOTES = {
    "num2words": {
        "number_ar": "Python.",
        "amount_ar": "Python. Asked for AED; it has no dirham in Arabic and writes Saudi riyals without a warning.",
        "amount_en": "Python. Refuses AED in English (NotImplementedError).",
    },
    "num2words-dinar-swapped": "Asked for Kuwaiti dinars (the closest currency it has), dinar words then "
                               "swapped for dirham words: this measures its grammar, not its currency list.",
    "num2words2": {
        "number_ar": "Python, a fork of num2words.",
        "amount_ar": "Python, a fork of num2words. Refuses AED in Arabic (NotImplementedError).",
        "amount_en": "Python, a fork of num2words.",
    },
    "num2words2-dinar-swapped": "As above: Kuwaiti dinars, dinar words swapped for dirham words.",
    "pyarabic": "Python. Whole numbers only.",
    "to-words": "JavaScript, locale ar-AE / en-AE.",
    "n2words": "JavaScript. Whole numbers only in Arabic.",
    "written-number": "JavaScript. Whole numbers only.",
    "arqam": {
        "number_ar": "JavaScript.",
        "amount_ar": "JavaScript, with ignoreCountry on (by default it adds «إماراتي» after the currency).",
        "amount_en": "JavaScript.",
    },
    "arqam-legal": "arqam with legal: \"full\", its form for cheques and contracts.",
    "arqam-genitive": "arqam with ierab: \"jarr\".",
}


def note_for(label, task):
    note = NOTES.get(label, "")
    return note.get(task, "") if isinstance(note, dict) else note


def read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def split_name(filename):
    stem, task = filename[:-4].rsplit(".", 1)
    # stem is name-version or name-version-variant
    parts = stem.split("-")
    for i, part in enumerate(parts):
        if part[:1].isdigit():
            name = "-".join(parts[:i])
            version = part
            variant = "-".join(parts[i + 1:])
            return name, version, variant, task
    return stem, "", "", task


def score_file(path, task, truth):
    key = TASKS[task][2]
    rows = read(path)
    counts = {"exact": 0, "accepted": 0, "style": 0, "disputed": 0, "wrong": 0, "error": 0}
    by_rule, notes, examples = {}, {}, []
    for r in rows:
        t = truth[r["id"]]
        value = int(t[key])
        if r["error"]:
            counts["error"] += 1
            if len(examples) < 3:
                examples.append((t, "", r["error"], ""))
            continue
        if task == "amount_en":
            v = check_english(value, r["text"])
        elif task == "number_ar":
            v = check_arabic(value, r["text"], kind="number")
        elif task == "amount_ar_genitive":
            v = check_arabic(value, r["text"], case="gen")
        else:
            v = check_arabic(value, r["text"])
        counts[v.level] += 1
        for n in v.notes:
            notes[n] = notes.get(n, 0) + 1
        if v.level == "wrong":
            for rule in v.rules:
                by_rule.setdefault(rule, []).append((t, r["text"], v.closest))
    return len(rows), counts, by_rule, notes


def pct(a, n):
    return "%.1f" % (100.0 * a / n) if n else ""


def main():
    check = "--check" in sys.argv
    truth = {}
    for task, (_, filename, _) in TASKS.items():
        truth[task] = {r["id"]: r for r in read(os.path.join(ROOT, "data", filename))}
    table, rule_rows, example_lines = [], [], []
    files = sorted(os.listdir(os.path.join(HERE, "predictions")))
    for filename in files:
        if not filename.endswith(".csv"):
            continue
        name, version, variant, task = split_name(filename)
        n, counts, by_rule, notes = score_file(os.path.join(HERE, "predictions", filename), task, truth[task])
        label = name + ("-" + variant if variant else "")
        ok = counts["exact"] + counts["accepted"] + counts["style"]
        table.append({
            "task": task, "library": label, "version": version, "rows": n,
            "exact": counts["exact"], "accepted": counts["accepted"], "style": counts["style"],
            "disputed": counts["disputed"], "wrong": counts["wrong"], "error": counts["error"],
            "right_words_pct": pct(ok, n), "clean_pct": pct(counts["exact"] + counts["accepted"], n),
            "top_style_notes": "; ".join("%s ×%d" % kv for kv in sorted(notes.items(), key=lambda kv: -kv[1])[:3]),
            "note": note_for(label, task),
        })
        if by_rule:
            example_lines.append("### %s %s, %s" % (label, version, TASKS[task][0].lower()))
            example_lines.append("")
            example_lines.append("| Rule | Rows | Amount | The library wrote | Accepted wording |")
            example_lines.append("|---|---|---|---|---|")
        for rule in sorted(by_rule, key=lambda r: (-len(by_rule[r]), r)):
            items = by_rule[rule]
            rule_rows.append([task, label, version, rule, BY_ID[rule]["name"], len(items), pct(len(items), n)])
            t, got, closest = items[0]
            amount = t.get("amount_aed") or "{:,}".format(int(t["number"]))
            example_lines.append("| %s %s | %d | %s | %s | %s |" % (
                rule, BY_ID[rule]["name"], len(items), amount, got, closest))
        if by_rule:
            example_lines.append("")
    table.sort(key=lambda r: (list(TASKS).index(r["task"]), -float(r["right_words_pct"] or 0), r["library"]))
    out = {}
    header = ["task", "library", "version", "rows", "exact", "accepted", "style", "disputed", "wrong", "error",
              "right_words_pct", "clean_pct", "top_style_notes", "note"]
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    for r in table:
        w.writerow([r[h] for h in header])
    out["results/library-scores.csv"] = buf.getvalue()
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["task", "library", "version", "rule", "rule_name", "wrong_rows", "share_of_rows_pct"])
    for r in rule_rows:
        w.writerow(r)
    out["results/failures-by-rule.csv"] = buf.getvalue()
    md = ["# What each library got wrong", "",
          "Generated by `compare/score.py` from the saved outputs in `compare/predictions/`. One example "
          "per rule and library: the first failing row. \"Rows\" counts the wrong rows where the checker "
          "named that rule; a row can name more than one. Disputed rows (see [`library-scores.md`](library-scores.md)) are not counted here. The rules are in [`RULES.md`](../RULES.md).", ""]
    out["results/failures.md"] = "\n".join(md + example_lines).rstrip() + "\n"
    md = ["# Library scores", "",
          "Generated by `compare/score.py`. **Right words** counts rows where every word is an accepted "
          "one (levels exact, accepted and style); **clean** leaves out rows with a style note (detached "
          "«و», comma, hamza). **Disputed** rows write one or two after a hundred or a thousand as "
          "«مائة وواحد درهم» or «مائة وواحد ألف»: the grammar references give another form (R14, R15), "
          "usage is divided and a native reader has not settled it yet, so they count neither as right "
          "nor as wrong. An **error** is a row the library refused.", ""]
    for task, (title, _, _) in TASKS.items():
        rows = [r for r in table if r["task"] == task]
        if not rows:
            continue
        md += ["## " + title, "", "| Library | Version | Rows | Right words | Clean | Disputed | Wrong | Errors | Most common style notes |",
               "|---|---|---|---|---|---|---|---|---|"]
        for r in rows:
            md.append("| %s | %s | %s | %s%% | %s%% | %d | %d | %d | %s |" % (
                r["library"], r["version"], "{:,}".format(r["rows"]), r["right_words_pct"], r["clean_pct"],
                r["disputed"], r["wrong"], r["error"], r["top_style_notes"]))
        md.append("")
        for r in rows:
            if r["note"]:
                md.append("- **%s**: %s" % (r["library"], r["note"]))
        md.append("")
    out["results/library-scores.md"] = "\n".join(md).rstrip() + "\n"
    out["figures/library-scores.svg"] = chart(table)
    stale = []
    for name, content in out.items():
        path = os.path.join(ROOT, name)
        old = open(path, encoding="utf-8").read() if os.path.exists(path) else None
        if old == content:
            continue
        if check:
            stale.append(name)
            continue
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(content)
        print("wrote", name)
    if stale:
        print("out of date:", ", ".join(stale))
        sys.exit(1)
    print(out["results/library-scores.md"])


def chart(table):
    """Stacked bars: exact+accepted, style, wrong, error, for the two Arabic tasks."""
    colours = {"clean": "#0f766e", "style": "#7dd3c8", "disputed": "#c4b5fd", "wrong": "#f59e0b", "error": "#94a3b8"}
    rows = []
    for task in ("amount_ar", "number_ar"):
        rows.append(("title", TASKS[task][0]))
        for r in table:
            if r["task"] == task:
                rows.append(("bar", r))
    width, left, bar_w, row_h = 860, 250, 520, 26
    height = 70 + sum(34 if kind == "title" else row_h for kind, _ in rows) + 16
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" '
         'font-family="system-ui, -apple-system, Segoe UI, sans-serif" role="img" '
         'aria-label="Share of test rows each library writes with accepted words">' % (width, height, width, height),
         '<rect width="100%" height="100%" fill="#ffffff"/>',
         '<text x="20" y="28" font-size="17" font-weight="700" fill="#0f172a">'
         'How open libraries write UAE dirham amounts in Arabic</text>']
    x = 20
    for key, label in (("clean", "accepted wording"), ("style", "right words, loose writing"),
                       ("disputed", "disputed form"), ("wrong", "wrong word or form"), ("error", "refused")):
        o.append('<rect x="%d" y="40" width="12" height="12" rx="2" fill="%s"/>' % (x, colours[key]))
        o.append('<text x="%d" y="51" font-size="12" fill="#334155">%s</text>' % (x + 17, label))
        x += 30 + 7 * len(label)
    y = 70
    for kind, r in rows:
        if kind == "title":
            o.append('<text x="20" y="%d" font-size="13" font-weight="700" fill="#0f172a">%s</text>' % (y + 22, r))
            y += 34
            continue
        n = r["rows"]
        o.append('<text x="%d" y="%d" font-size="12" text-anchor="end" fill="#334155">%s %s</text>' % (
            left - 10, y + 16, r["library"], r["version"]))
        bx = left
        for key, value in (("clean", r["exact"] + r["accepted"]), ("style", r["style"]),
                           ("disputed", r["disputed"]), ("wrong", r["wrong"]), ("error", r["error"])):
            w = bar_w * value / n
            if w > 0:
                o.append('<rect x="%.1f" y="%d" width="%.1f" height="18" fill="%s"/>' % (bx, y + 3, w, colours[key]))
            bx += w
        o.append('<text x="%d" y="%d" font-size="12" fill="#0f172a">%s%%</text>' % (
            left + bar_w + 8, y + 16, r["right_words_pct"]))
        y += row_h
    o.append("</svg>")
    return "\n".join(o) + "\n"


if __name__ == "__main__":
    main()
