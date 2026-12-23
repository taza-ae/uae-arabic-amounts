#!/usr/bin/env python3
"""Run the Python libraries over the test set and save what they write.

    pip install -r compare/requirements.txt
    python compare/run_python.py

Writes compare/predictions/<library>.<task>.csv with the columns id, text, error.
Tasks: number_ar (data/numbers.csv), amount_ar and amount_en (data/amounts.csv).
"""
import csv
import os
import sys
from decimal import Decimal
from importlib.metadata import version

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "predictions")

# dinar words to dirham words, for the runs that ask a library for Kuwaiti dinars
# (dinar and fils, both masculine like dirham and fils) because it has no dirham.
DINAR = [("ديناران", "درهمان"), ("دينارات", "دراهم"), ("دنانير", "دراهم"), ("ديناراً", "درهماً"),
         ("دينارًا", "درهمًا"), ("دينار", "درهم")]


def rows(name):
    with open(os.path.join(ROOT, "data", name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def save(library, task, items):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "%s.%s.csv" % (library, task))
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id", "text", "error"])
        for rid, text, error in items:
            w.writerow([rid, text, error])
    errors = sum(1 for _, _, e in items if e)
    print("%-28s %-10s %5d rows, %d errors" % (library, task, len(items), errors))


def run(fn, items, key):
    out = []
    for r in items:
        try:
            out.append((r["id"], fn(r[key]), ""))
        except Exception as e:  # a library refusing an input is a result, not a crash
            out.append((r["id"], "", type(e).__name__ + ": " + str(e)[:120]))
    return out


def swap(text):
    for a, b in DINAR:
        text = text.replace(a, b)
    return text


def main():
    numbers, amounts = rows("numbers.csv"), rows("amounts.csv")

    def dec(fils):
        return Decimal(int(fils)) / Decimal(100)

    for name in ("num2words", "num2words2"):
        try:
            mod = __import__(name)
        except ImportError:
            print(name, "is not installed; skipped")
            continue
        n2w = mod.num2words
        tag = "%s-%s" % (name, version(name))
        save(tag, "number_ar", run(lambda n: n2w(int(n), lang="ar"), numbers, "number"))
        save(tag, "amount_ar", run(lambda f: n2w(dec(f), lang="ar", to="currency", currency="AED"),
                                   amounts, "fils"))
        save(tag + "-dinar-swapped", "amount_ar",
             run(lambda f: swap(n2w(dec(f), lang="ar", to="currency", currency="KWD")), amounts, "fils"))
        save(tag, "amount_en", run(lambda f: n2w(dec(f), lang="en", to="currency", currency="AED"),
                                   amounts, "fils"))
    try:
        import pyarabic
        import pyarabic.number
        ar = pyarabic.number.ArNumbers()
        save("pyarabic-" + version("PyArabic"), "number_ar",
             run(lambda n: ar.int2str(str(n)), numbers, "number"))
    except ImportError:
        print("pyarabic is not installed; skipped")


if __name__ == "__main__":
    sys.exit(main())
