"""Run with: python -m unittest discover -s tests -v"""
import csv
import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from uae_amounts import AmountError, arabic, check_arabic, check_english, english, to_fils  # noqa: E402
from uae_amounts.rules import RULES, RULE_IDS  # noqa: E402


def rows(name):
    with open(os.path.join(ROOT, "data", name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


class Golden(unittest.TestCase):
    """Hand-written cases, each from a cited reference or a UAE official text (see SOURCES.md)."""

    CASES = [
        (100, "درهم واحد"), (200, "درهمان"), (300, "ثلاثة دراهم"), (1000, "عشرة دراهم"),
        (1100, "أحد عشر درهماً"), (1200, "اثنا عشر درهماً"), (1300, "ثلاثة عشر درهماً"),
        (2000, "عشرون درهماً"), (2500, "خمسة وعشرون درهماً"), (9900, "تسعة وتسعون درهماً"),
        (10000, "مائة درهم"), (20000, "مائتا درهم"), (30000, "ثلاثمائة درهم"),
        (10500, "مائة وخمسة دراهم"), (11100, "مائة وأحد عشر درهماً"),
        (100000, "ألف درهم"), (200000, "ألفا درهم"), (300000, "ثلاثة آلاف درهم"),
        (1000000, "عشرة آلاف درهم"), (1100000, "أحد عشر ألف درهم"),
        (1250000, "اثنا عشر ألفاً وخمسمائة درهم"), (120000, "ألف ومائتا درهم"),
        (10000000, "مائة ألف درهم"), (20000000, "مائتا ألف درهم"),
        (10100000, "مائة ألف وألف درهم"), (10200000, "مائة ألف وألفا درهم"),
        (100000000, "مليون درهم"), (200000000, "مليونا درهم"), (100000000000, "مليار درهم"),
        (1, "فلس واحد"), (2, "فلسان"), (3, "ثلاثة فلوس"), (10, "عشرة فلوس"), (11, "أحد عشر فلساً"),
        (50, "خمسون فلساً"), (150050, "ألف وخمسمائة درهم وخمسون فلساً"),
        (101, "درهم واحد وفلس واحد"), (202, "درهمان وفلسان"), (0, "صفر درهم"),
    ]
    GENITIVE = [
        (200, "درهمين"), (2000, "عشرين درهماً"), (2500, "خمسة وعشرين درهماً"), (1200, "اثني عشر درهماً"),
        (1100, "أحد عشر درهماً"), (20000, "مائتي درهم"), (200000, "ألفي درهم"),
        (250000, "ألفين وخمسمائة درهم"), (2000000, "عشرين ألف درهم"), (200000000, "مليوني درهم"),
        (8500000, "خمسة وثمانين ألف درهم"),
    ]

    def test_nominative(self):
        for fils, want in self.CASES:
            self.assertEqual(arabic.words(fils), want, fils)

    def test_genitive(self):
        for fils, want in self.GENITIVE:
            self.assertEqual(arabic.words(fils, case="gen"), want, fils)

    def test_frame(self):
        self.assertEqual(arabic.words(150050, frame=True), "فقط ألف وخمسمائة درهم وخمسون فلساً لا غير")

    def test_numbers(self):
        for n, want in [(2000, "ألفان"), (200, "مائتان"), (11000, "أحد عشر ألفاً"), (101000, "مائة ألف وألف"),
                        (102000, "مائة ألف وألفان"), (1500, "ألف وخمسمائة"), (0, "صفر"), (21, "واحد وعشرون")]:
            self.assertEqual(arabic.number(n), want, n)

    def test_english(self):
        self.assertEqual(english.words(150050), "One thousand five hundred dirhams and fifty fils")
        self.assertEqual(english.words(100, only=True), "One dirham only")
        self.assertEqual(english.words(2100), "Twenty-one dirhams")
        self.assertEqual(english.words(150100), "One thousand five hundred and one dirhams")
        self.assertEqual(english.words(150100, use_and=False), "One thousand five hundred one dirhams")
        self.assertEqual(english.words(1), "One fils")

    def test_options(self):
        self.assertEqual(arabic.words(30000, hundred="مئة"), "ثلاثمئة درهم")
        self.assertEqual(arabic.words(10100, x01="wahid"), "مائة ودرهم واحد")
        self.assertEqual(arabic.words(10100, x01="bare"), "مائة ودرهم")
        self.assertEqual(arabic.words(200, two="ithnan"), "درهمان اثنان")
        self.assertEqual(arabic.words(100, one="bare"), "درهم")
        self.assertEqual(arabic.words(10300000, scale="split"), "مائة ألف وثلاثة آلاف درهم")
        self.assertEqual(arabic.words(100000000000, billion="بليون"), "بليون درهم")
        self.assertEqual(arabic.words(5, fils_plural="أفلس"), "خمسة أفلس")
        with self.assertRaises(AmountError):
            arabic.words(100, hundred="x")
        with self.assertRaises(AmountError):
            arabic.words(-1)
        with self.assertRaises(AmountError):
            arabic.words(1.5)

    def test_to_fils(self):
        self.assertEqual(to_fils("1,500.5"), 150050)
        self.assertEqual(to_fils("AED 120,000"), 12000000)
        self.assertEqual(to_fils("١٢٠٠"), 120000)
        self.assertEqual(to_fils(7), 700)
        for bad in ("1,50", "1.234", "abc", "", 1.5, True):
            with self.assertRaises(AmountError):
                to_fils(bad)


class Data(unittest.TestCase):
    def test_files_are_fresh(self):
        subprocess.check_call([sys.executable, os.path.join(ROOT, "tools", "build.py"), "--check"],
                              stdout=subprocess.DEVNULL)

    def test_every_row_checks_itself(self):
        amounts = rows("amounts.csv")
        self.assertGreaterEqual(len(amounts), 1500)
        self.assertEqual(len({r["fils"] for r in amounts}), len(amounts))
        for r in amounts:
            fils = int(r["fils"])
            self.assertEqual(check_arabic(fils, r["ar"]).level, "exact", r["id"])
            self.assertEqual(check_arabic(fils, r["ar_cheque"], frame=True).level, "exact", r["id"])
            self.assertEqual(check_arabic(fils, r["ar_genitive"], case="gen").level, "exact", r["id"])
            self.assertEqual(check_english(fils, r["en"]).level, "exact", r["id"])
            self.assertEqual(check_english(fils, r["en_cheque"], only=True).level, "exact", r["id"])
            for alt in filter(None, r["ar_accepted"].split(" | ")):
                self.assertEqual(check_arabic(fils, alt).level, "accepted", (r["id"], alt))
            for alt in filter(None, r["en_accepted"].split(" | ")):
                self.assertEqual(check_english(fils, alt).level, "accepted", (r["id"], alt))

    def test_numbers(self):
        for r in rows("numbers.csv"):
            self.assertEqual(check_arabic(int(r["number"]), r["ar"], kind="number").level, "exact", r["id"])

    def test_every_rule_is_used_and_sourced(self):
        used = set()
        for r in rows("amounts.csv"):
            used.update(r["ar_rules"].split())
            used.update(r["en_rules"].split())
        for r in rows("amounts.csv")[:50]:
            used.update(x for _, rules in arabic.amount_tokens(int(r["fils"]), "gen", True) for x in rules)
        used.add("E04")
        self.assertEqual(sorted(used), sorted(RULE_IDS))
        sources = open(os.path.join(ROOT, "SOURCES.md"), encoding="utf-8").read()
        for rid, _, _, _, keys, status in RULES:
            self.assertIn(status, ("settled", "usage", "choice"))
            self.assertTrue(keys, rid)
            for key in keys.split():
                self.assertIn("| %s |" % key, sources, "%s cites %s" % (rid, key))

    def test_tokens_join_to_the_text(self):
        with open(os.path.join(ROOT, "data", "amounts.jsonl"), encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                self.assertEqual(" ".join(w for w, _ in r["ar_tokens"]), r["ar"])
                self.assertTrue(all(rules for _, rules in r["ar_tokens"]))


class Checker(unittest.TestCase):
    def level(self, fils, text, **kw):
        return check_arabic(fils, text, **kw)

    def test_levels(self):
        self.assertEqual(self.level(1100, "أحد عشر درهمًا").level, "exact")
        self.assertEqual(self.level(1100, "أحد عشر درهما").level, "exact")
        self.assertEqual(self.level(10100, "مئة ودرهم واحد").level, "accepted")
        self.assertEqual(self.level(150050, "ألف و خمسمائة درهم، و خمسون فلساً").level, "style")
        self.assertEqual(self.level(2200, "إثنان وعشرون درهماً").level, "style")
        self.assertEqual(self.level(50, "صفر درهم وخمسون فلساً").level, "style")

    def test_disputed_is_not_called_wrong(self):
        """An open question for a native reader is never reported as somebody's mistake."""
        for fils, text, rules in [
            (10100, "مائة وواحد درهم", ["R14"]), (10200, "مائة و اثنان درهم", ["R14"]),
            (10100000, "مائة وواحد ألف درهم", ["R15"]), (10200200, "مائة واثنان ألف واثنان درهم", ["R14", "R15"]),
        ]:
            v = self.level(fils, text)
            self.assertEqual((v.level, v.rules, v.ok), ("disputed", rules, True), text)
        self.assertEqual(self.level(101000, "مائة وواحد ألف", kind="number").level, "disputed")
        self.assertEqual(self.level(10100, "مائة وواحد درهماً").level, "wrong")
        self.assertEqual(self.level(100200000, "مليون وألفان درهم").level, "wrong")
        review = open(os.path.join(ROOT, "ARABIC-REVIEW.md"), encoding="utf-8").read()
        status = {rid: st for rid, _, _, _, _, st in RULES}
        for rid in ("R14", "R15"):  # asked in the review, so not settled
            self.assertIn("is disputed | %s |" % rid, review)
            self.assertEqual(status[rid], "choice")

    def test_readme_scores_match_the_results(self):
        scores = {(r["task"], r["library"]): r for r in csv.DictReader(
            open(os.path.join(ROOT, "results", "library-scores.csv"), encoding="utf-8"))}
        r = scores["amount_ar", "to-words"]
        readme = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
        self.assertIn("| %s%% | %s%% | %s | %s |" % (r["right_words_pct"], r["clean_pct"], r["disputed"], r["wrong"]), readme)
        self.assertIn("mistake in %s " % r["wrong"], readme)
        self.assertIn("the other %s end in 01 or 02" % r["disputed"], readme)

    def test_review_sheet_size_is_the_same_everywhere(self):
        size = "%d rows" % len(rows("../review/native-review-sheet.csv"))
        for name in ("README.md", "ARABIC-REVIEW.md", "DATA.md", ".github/ISSUE_TEMPLATE/native-review.yml",
                     ".github/editions/uae-arabic-amounts/card.md", ".github/editions/uae-arabic-amounts/columns.json"):
            with open(os.path.join(ROOT, name), encoding="utf-8") as f:
                self.assertIn(size, f.read(), name)

    def test_every_column_of_the_editions_is_described(self):
        folder = os.path.join(ROOT, ".github", "editions", "uae-arabic-amounts")
        with open(os.path.join(folder, "edition.json"), encoding="utf-8") as f:
            files = [n for n in json.load(f)["files"] if n.endswith(".csv")]
        with open(os.path.join(folder, "columns.json"), encoding="utf-8") as f:
            described = json.load(f)
        for name in files:
            with open(os.path.join(ROOT, name), encoding="utf-8", newline="") as f:
                self.assertEqual(set(next(csv.reader(f))), set(described[os.path.basename(name)]["columns"]), name)

    def test_diagnosis(self):
        cases = [
            (1100, "أحد عشر درهم", ["R22"]),
            (100, "واحد درهم", ["R01"]),
            (200, "اثنان درهم", ["R02"]),
            (300, "ثلاث دراهم", ["R03"]),
            (20000, "مائتان درهم", ["R09"]),
            (1100000, "أحد عشر ألفاً درهم", ["R13"]),
            (2100, "واحد وعشرين درهماً", ["R24"]),
            (2000, "عشرون درهماً", None),
        ]
        for fils, text, rules in cases:
            v = self.level(fils, text)
            if rules is None:
                self.assertTrue(v.ok, text)
            else:
                self.assertEqual((v.level, v.rules), ("wrong", rules), text)
        self.assertEqual(self.level(2100, "واحد وعشرين درهماً", case="gen").level, "exact")
        v = self.level(10100000, "مائة و ألف ألف درهم")
        self.assertEqual(v.level, "wrong")
        self.assertIn("R15", v.rules)

    def test_english(self):
        self.assertEqual(check_english(150050, "ONE THOUSAND FIVE HUNDRED DIRHAMS AND FIFTY FILS ONLY").level, "exact")
        self.assertEqual(check_english(150100, "One thousand five hundred one dirhams").level, "accepted")
        self.assertEqual(check_english(2100, "Twenty one dirhams").level, "style")
        self.assertEqual(check_english(100, "One dirhams").level, "wrong")
        self.assertEqual(check_english(1, "One fil").level, "wrong")

    def test_command_line(self):
        out = subprocess.check_output([sys.executable, "-m", "uae_amounts", "words", "1500.05", "--cheque"],
                                      cwd=ROOT).decode("utf-8").splitlines()
        self.assertEqual(out, ["فقط ألف وخمسمائة درهم وخمسة فلوس لا غير",
                               "One thousand five hundred dirhams and five fils only"])
        code = subprocess.call([sys.executable, "-m", "uae_amounts", "check", "2000", "ألفان درهم"],
                               cwd=ROOT, stdout=subprocess.DEVNULL)
        self.assertEqual(code, 1)


class Comparison(unittest.TestCase):
    def test_scores_are_fresh(self):
        subprocess.check_call([sys.executable, os.path.join(ROOT, "compare", "score.py"), "--check"],
                              stdout=subprocess.DEVNULL)


if __name__ == "__main__":
    unittest.main()
