"""Command line.

    python -m uae_amounts words 1500.05
    python -m uae_amounts words 2000 --case gen --lang ar
    python -m uae_amounts check 101 "مائة وواحد درهم"
    python -m uae_amounts score my-output.csv --task amount_ar

`score` reads a CSV with the columns id,text (ids from data/amounts.csv or
data/numbers.csv) or fils,text / number,text, and prints how many rows are
exact, accepted, style, disputed or wrong, and which rules the wrong rows break.
"""
import argparse
import csv
import json
import os
import sys

from . import arabic, check_arabic, check_english, english, format_aed, to_fils
from .rules import BY_ID

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")


def _truth(task):
    name, key = ("numbers.csv", "number") if task == "number_ar" else ("amounts.csv", "fils")
    path = os.path.join(DATA, name)
    if not os.path.exists(path):
        return {}, key
    with open(path, encoding="utf-8", newline="") as f:
        return {r["id"]: int(r[key]) for r in csv.DictReader(f)}, key


def _verdict(task, value, text):
    if task == "amount_en":
        return check_english(value, text)
    if task == "number_ar":
        return check_arabic(value, text, kind="number")
    return check_arabic(value, text, case="gen" if task == "amount_ar_genitive" else "nom")


def cmd_words(args):
    fils = to_fils(args.amount)
    if args.lang in ("ar", "both"):
        print(arabic.words(fils, case=args.case, frame=args.cheque))
    if args.lang in ("en", "both"):
        print(english.words(fils, only=args.cheque))
    if args.rules:
        for word, rules in arabic.amount_tokens(fils, case=args.case, frame=args.cheque):
            print("  %s\t%s" % (word, " ".join(rules)))
    return 0


def cmd_check(args):
    fils = to_fils(args.amount)
    v = check_english(fils, args.text) if args.lang == "en" else check_arabic(fils, args.text, case=args.case)
    print(json.dumps(dict(v.as_dict(), amount=format_aed(fils)), ensure_ascii=False, indent=2))
    for r in v.rules:
        print("%s %s: %s" % (r, BY_ID[r]["name"], BY_ID[r]["statement"]))
    return 0 if v.ok else 1


def cmd_score(args):
    truth, key = _truth(args.task)
    counts = {"exact": 0, "accepted": 0, "style": 0, "disputed": 0, "wrong": 0}
    by_rule, detail = {}, []
    with open(args.file, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if row.get("id"):
                if row["id"] not in truth:
                    sys.exit("unknown id %r for task %s" % (row["id"], args.task))
                value = truth[row["id"]]
            elif row.get(key):
                value = int(row[key])
            else:
                sys.exit("each row needs an id or a %s column" % key)
            v = _verdict(args.task, value, row.get("text", ""))
            counts[v.level] += 1
            for r in v.rules if v.level == "wrong" else ():
                by_rule[r] = by_rule.get(r, 0) + 1
            detail.append([row.get("id", ""), value, row.get("text", ""), v.level, " ".join(v.rules),
                           "; ".join(v.notes), v.closest])
    n = sum(counts.values())
    if not n:
        sys.exit("no rows")
    ok = n - counts["disputed"] - counts["wrong"]
    print("%d rows: %d exact, %d accepted, %d style, %d disputed, %d wrong" % (
        n, counts["exact"], counts["accepted"], counts["style"], counts["disputed"], counts["wrong"]))
    print("right words: %.1f%%   clean: %.1f%%" % (100.0 * ok / n, 100.0 * (counts["exact"] + counts["accepted"]) / n))
    if by_rule:
        print("rules behind the wrong rows:")
    for r in sorted(by_rule, key=lambda r: -by_rule[r]):
        print("  %s %-30s %d" % (r, BY_ID[r]["name"], by_rule[r]))
    if args.out:
        with open(args.out, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["id", "value", "text", "level", "rules", "notes", "closest_accepted"])
            w.writerows(detail)
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(prog="python -m uae_amounts", description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd")
    w = sub.add_parser("words", help="write an amount in words")
    w.add_argument("amount")
    w.add_argument("--lang", choices=("ar", "en", "both"), default="both")
    w.add_argument("--case", choices=("nom", "gen"), default="nom")
    w.add_argument("--cheque", action="store_true", help="add «فقط … لا غير» and 'only'")
    w.add_argument("--rules", action="store_true", help="list the rule ids behind each Arabic word")
    w.set_defaults(fn=cmd_words)
    c = sub.add_parser("check", help="check one amount written in words")
    c.add_argument("amount")
    c.add_argument("text")
    c.add_argument("--lang", choices=("ar", "en"), default="ar")
    c.add_argument("--case", choices=("nom", "gen"), default="nom")
    c.set_defaults(fn=cmd_check)
    s = sub.add_parser("score", help="score a CSV of outputs against the test set")
    s.add_argument("file")
    s.add_argument("--task", choices=("amount_ar", "amount_ar_genitive", "amount_en", "number_ar"), default="amount_ar")
    s.add_argument("--out", help="write one line per row to this CSV")
    s.set_defaults(fn=cmd_score)
    args = p.parse_args(argv)
    if not args.cmd:
        p.print_help()
        return 2
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
