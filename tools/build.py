#!/usr/bin/env python3
"""Build the test set from the rules in uae_amounts/.

    python tools/build.py          write data/, review/ and RULES.md
    python tools/build.py --check  fail if the files on disk differ from a fresh build

Nothing here is random at run time: the "sample" rows come from a fixed seed.
"""
import csv
import io
import json
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from uae_amounts import arabic, english, format_aed  # noqa: E402
from uae_amounts.rules import RULES  # noqa: E402

SEED = 20261223


def amounts():
    """Ordered {fils: [categories]}."""
    out = {}

    def add(fils, category):
        if 0 <= fils <= arabic.MAX_FILS:
            out.setdefault(fils, [])
            if category not in out[fils]:
                out[fils].append(category)

    for d in range(0, 121):
        add(d * 100, "small")
    for f in range(1, 100):
        add(f, "fils-only")
    for h in range(1, 10):
        for rest in (0, 1, 2, 3, 5, 10, 11, 12, 13, 19, 20, 21, 22, 25, 50, 99):
            add((h * 100 + rest) * 100, "hundreds")
    counts = (1, 2, 3, 4, 5, 8, 10, 11, 12, 13, 15, 19, 20, 21, 22, 25, 30, 48, 50, 75, 85, 99, 100, 101, 102,
              103, 110, 111, 112, 120, 150, 199, 200, 201, 202, 203, 250, 300, 500, 900, 999)
    for t in counts:
        for rest in (0, 1, 2, 3, 11, 100, 200, 250, 500, 999):
            add((t * 1000 + rest) * 100, "thousands")
    for m in (1, 2, 3, 10, 11, 12, 21, 100, 101, 102, 200, 999):
        for tail in (0, 1, 2, 3, 1000, 2000, 3000, 11000, 100000, 101000, 200000, 250000, 500000, 999999):
            add((m * 1_000_000 + tail) * 100, "millions")
    for b in (1, 2, 3, 11, 100, 101, 999):
        for tail in (0, 1, 2, 1_000_000, 2_000_000, 500_000_000, 999_999_999):
            add((b * 1_000_000_000 + tail) * 100, "billions")
    for d in (1, 2, 3, 10, 11, 25, 99, 100, 101, 102, 200, 1000, 1500, 2000, 12500, 85000, 100000, 1000000):
        for f in (1, 2, 3, 5, 10, 11, 25, 50, 75, 99):
            add(d * 100 + f, "dirhams-and-fils")
    # a year's rent split into equal cheques, and the usual deposits of 5% and 10%
    rents = (38000, 45000, 52000, 55000, 60000, 65000, 72000, 78000, 85000, 90000, 95000, 110000, 120000,
             135000, 150000, 165000, 180000, 210000, 250000, 320000, 450000)
    for rent in rents:
        for n in (1, 2, 3, 4, 6, 12):
            add(rent * 100 // n, "rent-cheque")
        add(rent * 5, "deposit")
        add(rent * 10, "deposit")
    rng = random.Random(SEED)
    for _ in range(300):
        digits = rng.randint(1, 12)
        d = rng.randint(10 ** (digits - 1), 10 ** digits - 1)
        f = rng.choice((0, 0, 0, rng.randint(1, 99)))
        add(d * 100 + f, "sample")
    add(arabic.MAX_FILS, "largest")
    return out


def rule_ids(tokens):
    seen = []
    for _, rules in tokens:
        for r in rules:
            if r not in seen:
                seen.append(r)
    return sorted(seen)


def record(i, fils, categories):
    variants = arabic.variants(fils)
    tokens = variants[0][1]
    gen = arabic.amount_tokens(fils, case="gen")
    british = english.words(fils)
    american = english.words(fils, use_and=False)
    return {
        "id": "A%04d" % i,
        "amount_aed": format_aed(fils),
        "fils": fils,
        "category": " ".join(categories),
        "ar": arabic.text(tokens),
        "ar_cheque": arabic.words(fils, frame=True),
        "ar_genitive": arabic.text(gen),
        "ar_accepted": [arabic.text(t) for _, t in variants[1:]],
        "ar_rules": rule_ids(tokens),
        "ar_tokens": [[w, list(r)] for w, r in tokens],
        "ar_genitive_tokens": [[w, list(r)] for w, r in gen],
        "en": british,
        "en_cheque": english.words(fils, only=True),
        "en_accepted": [american] if american != british else [],
        "en_rules": english.rules(fils),
    }


def number_record(i, n):
    variants = arabic.number_variants(n)
    tokens = variants[0][1]
    british = english.number(n)
    american = english.number(n, use_and=False)
    return {
        "id": "N%04d" % i,
        "number": n,
        "ar": arabic.text(tokens),
        "ar_genitive": arabic.number(n, case="gen"),
        "ar_accepted": [arabic.text(t) for _, t in variants[1:]],
        "ar_rules": rule_ids(tokens),
        "en": british,
        "en_accepted": [american] if american != british else [],
    }


def review_sheet(records):
    """About 150 rows for a native reader: every rule at least six times, the open choices first."""
    by_rule = {}
    for r in records:
        for rule in r["ar_rules"]:
            by_rule.setdefault(rule, []).append(r)
    chosen, need = [], {rule: 12 for rule in by_rule}
    status = {r[0]: r[5] for r in RULES}
    order = sorted(by_rule, key=lambda rule: (status.get(rule) != "choice", len(by_rule[rule])))
    for rule in order:
        pool = sorted(by_rule[rule], key=lambda r: (len(r["ar_rules"]), len(r["ar"]), r["fils"]))
        # spread over the pool so the rows are not all the smallest amounts
        step = max(1, len(pool) // 8)
        for r in pool[::step] + pool:
            if need[rule] <= 0:
                break
            if r in chosen:
                continue
            chosen.append(r)
            for x in r["ar_rules"]:
                if x in need:
                    need[x] -= 1
    for r in records:  # the cases named in ARABIC-REVIEW.md are always on the sheet
        if r["fils"] in REVIEW_CASES and r not in chosen:
            chosen.append(r)
    chosen.sort(key=lambda r: r["fils"])
    return chosen


REVIEW_CASES = [d * 100 for d in (0, 1, 2, 101, 102, 1001, 1002, 2001, 2002, 100101, 1000001, 102000001, 101000, 102000,
                                  201000, 1101000, 101000000, 200, 2000, 2000000, 200000, 1200, 2200,
                                  2000000000, 11000, 12000, 25000, 99000, 11000000, 12500, 300, 800, 900, 1900,
                                  1000000000)] + [1, 2, 3, 10, 11, 50, 101, 202, 150005]


def csv_text(header, rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    for row in rows:
        w.writerow(row)
    return buf.getvalue()


def rules_markdown(counts):
    lines = ["# Rules", "",
             "Generated by `tools/build.py` from [`uae_amounts/rules.py`](uae_amounts/rules.py). "
             "Source keys are listed in [`SOURCES.md`](SOURCES.md). Status: **settled** (the references "
             "agree and UAE official usage matches), **usage** (a convention of cheques and official "
             "texts), **choice** (references or usage differ; one form is preferred and the others are "
             "accepted). \"Rows\" counts the test amounts whose preferred wording uses the rule.", "",
             "| Id | Rule | Example | Sources | Status | Rows |", "|---|---|---|---|---|---|"]
    for rid, name, statement, example, sources, status in RULES:
        lines.append("| %s | **%s.** %s | %s | %s | %s | %s |" % (
            rid, name, statement, example, ", ".join(sources.split()), status,
            "{:,}".format(counts.get(rid, 0))))
    return "\n".join(lines) + "\n"


def build():
    files = {}
    items = sorted(amounts().items())
    records = [record(i + 1, fils, cats) for i, (fils, cats) in enumerate(items)]
    files["data/amounts.jsonl"] = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records)
    files["data/amounts.csv"] = csv_text(
        ["id", "amount_aed", "fils", "category", "ar", "ar_cheque", "ar_genitive", "ar_accepted", "ar_rules",
         "en", "en_cheque", "en_accepted", "en_rules"],
        [[r["id"], r["amount_aed"], r["fils"], r["category"], r["ar"], r["ar_cheque"], r["ar_genitive"],
          " | ".join(r["ar_accepted"]), " ".join(r["ar_rules"]), r["en"], r["en_cheque"],
          " | ".join(r["en_accepted"]), " ".join(r["en_rules"])] for r in records])
    whole = sorted({r["fils"] // 100 for r in records if r["fils"] % 100 == 0})
    numbers = [number_record(i + 1, n) for i, n in enumerate(whole)]
    files["data/numbers.csv"] = csv_text(
        ["id", "number", "ar", "ar_genitive", "ar_accepted", "ar_rules", "en", "en_accepted"],
        [[r["id"], r["number"], r["ar"], r["ar_genitive"], " | ".join(r["ar_accepted"]),
          " ".join(r["ar_rules"]), r["en"], " | ".join(r["en_accepted"])] for r in numbers])
    counts = {}
    for r in records:
        for rule in r["ar_rules"] + r["en_rules"]:
            counts[rule] = counts.get(rule, 0) + 1
    counts["E04"] = counts["R20"] = len(records)   # every row also has its cheque form
    files["data/rules.csv"] = csv_text(
        ["id", "name", "statement", "example", "sources", "status", "rows"],
        [list(r) + [counts.get(r[0], 0)] for r in RULES])
    files["RULES.md"] = rules_markdown(counts)
    sheet = review_sheet(records)
    files["review/native-review-sheet.csv"] = csv_text(
        ["id", "amount_aed", "on_a_cheque", "in_a_sentence_after_bi_mablagh", "rules", "ok_yes_no",
         "i_would_write", "reviewer_note"],
        [[r["id"], r["amount_aed"], r["ar_cheque"], "بمبلغ " + r["ar_genitive"], " ".join(r["ar_rules"]),
          "", "", ""] for r in sheet])
    stats = {
        "amounts": len(records),
        "numbers": len(numbers),
        "rules": len(RULES),
        "review_rows": len(sheet),
        "rows_with_accepted_variants": sum(1 for r in records if r["ar_accepted"]),
        "categories": {},
        "seed": SEED,
    }
    for r in records:
        for c in r["category"].split():
            stats["categories"][c] = stats["categories"].get(c, 0) + 1
    files["data/stats.json"] = json.dumps(stats, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    return files


def main():
    check = "--check" in sys.argv
    stale = []
    for name, content in build().items():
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
    print("build ok")


if __name__ == "__main__":
    main()
