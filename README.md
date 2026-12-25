<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="img/cover-dark.webp">
    <img src="img/cover.webp" alt="UAE dirham amounts in words: the Taza octopus proofreads a paper ribbon with a magnifying glass beside four Arabic words, each with its grammar rule. By Taza." width="100%">
  </picture>
</p>

# uae-arabic-amounts: UAE dirham amounts in Arabic and English words, with the grammar rule behind every word

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25604630.svg)](https://doi.org/10.5281/zenodo.25604630)

A test set for anything that writes money in words: 1,501 dirham amounts and 1,136 whole numbers, written as UAE
cheques and contracts write them, in Arabic and in English. Every Arabic word carries the grammar rule that put it
there, every rule carries its source, and a checker grades any wording as **exact**, **accepted**, **style**,
**disputed** or **wrong** and names the rule a wrong word breaks. Seven open libraries were run over it.

> **The Arabic has not yet been read by a native speaker.** It follows published grammar and UAE official usage,
> each rule with its source ([RULES.md](RULES.md), [SOURCES.md](SOURCES.md)), and an independent Arabic engine
> writes an accepted wording for every row. The choices a reader still has to confirm are in
> [ARABIC-REVIEW.md](ARABIC-REVIEW.md), with a sheet of 108 rows to mark.

**Asked for UAE dirhams in Arabic, num2words 0.5.14 writes Saudi riyals for all 1,501 amounts and gives no
warning.** arqam 2.0.3 writes every amount with accepted words. to-words 7.7.5 writes 1,246 of them with accepted
words and has a clear mistake in 19 («ألفان درهم» for «ألفا درهم»); the other 236 end in 01 or 02, in the dirhams or
in the thousands, and are written like «مائة وواحد درهم», a form still waiting for a native reader's verdict
([results](results/library-scores.md)).

[Rules](RULES.md) · [Library results](#what-the-libraries-get-wrong) · [Score your own](#score-your-own-library) · [Data](DATA.md) · [What a native reader has to confirm](ARABIC-REVIEW.md) · [How to credit](#how-to-credit) · [Dubai rents and prices on taza.ae](https://taza.ae/dubai/?utm_source=github&utm_medium=referral&utm_campaign=uae-arabic-amounts&utm_content=readme)

<p align="center">
  <img src="figures/library-scores.svg" alt="Bar chart: share of test rows each open library writes with accepted words. Dirham amounts in Arabic: arqam 100%, to-words 83% with 16% disputed and 1% wrong, num2words with dinar words swapped 53%, num2words asked for AED 0% (it writes riyals), num2words2 asked for AED 0% (it refuses). Whole numbers in Arabic: arqam and n2words 100%, to-words 92%, num2words2 72%, num2words 71%, written-number 42%, PyArabic 18%." width="100%">
</p>

**Also on:** [Zenodo](https://doi.org/10.5281/zenodo.25604630) · [Hugging Face](https://huggingface.co/datasets/taza-ae/uae-arabic-amounts) · [Kaggle](https://www.kaggle.com/datasets/tazaae/uae-arabic-amounts)

## A sample

AED 12,502, as on a cheque, with the rules behind each word:

| Word | Rules |
|---|---|
| اثنا | R04 eleven-twelve · R26 hamzat-wasl · R24 nominative-on-cheques |
| عشر | R04 |
| ألفاً | R12 scale-word-is-a-noun · R13 scale-word-before-currency · R22 tanween-alif |
| وخمسمائة | R16 hundreds-in-one-word · R17 hundred-spelling · R11 order-and-waw |
| درهم | R08 hundred-thousand-noun · R10 last-word-governs |
| ودرهمان | R02 two-is-the-dual · R14 one-or-two-after-a-round-part · R11 |

In full: «اثنا عشر ألفاً وخمسمائة درهم ودرهمان», twelve thousand five hundred and two dirhams.

## Quick start

Python 3.9 or later, standard library only. Use it from this repository: `PYTHONPATH=.` or copy the `uae_amounts`
folder.

```python
from uae_amounts import arabic, english, check_arabic, check_english, to_fils

arabic.words(to_fils("1500.50"))                 # 'ألف وخمسمائة درهم وخمسون فلساً'
arabic.words(to_fils("1500.50"), frame=True)     # 'فقط ألف وخمسمائة درهم وخمسون فلساً لا غير'
arabic.words(to_fils("12500"), case="gen")       # 'اثني عشر ألفاً وخمسمائة درهم', as after «بمبلغ»
english.words(to_fils("1500.50"), only=True)     # 'One thousand five hundred dirhams and fifty fils only'

v = check_arabic(to_fils("2000"), "ألفان درهم")
v.level, v.rules, v.closest                      # ('wrong', ['R09', 'R12'], 'ألفا درهم')

check_arabic(to_fils("101"), "مئة ودرهم").level            # 'accepted': another spelling, another accepted form
check_arabic(to_fils("1500"), "ألف و خمسمائة درهم").notes  # ['detached waw (R11)']: right words, graded 'style'
```

```sh
python -m uae_amounts words 2000 --cheque --rules
python -m uae_amounts check 101 "مائة وواحد درهم"
python -m uae_amounts score my-output.csv --task amount_ar --out report.csv
```

Amounts are whole fils (1 dirham = 100 fils) from end to end. `to_fils` reads `"1,500.50"`, `"AED 1500"` and
Arabic-Indic digits, and refuses a Python float.

## What is in it

| Path | What it holds |
|---|---|
| [`data/amounts.csv`](data/amounts.csv) | 1,501 dirham amounts: Arabic (plain, as on a cheque, genitive), the other accepted Arabic wordings, the rules used; English the same way |
| [`data/amounts.jsonl`](data/amounts.jsonl) | The same rows with the rule ids of every single Arabic word |
| [`data/numbers.csv`](data/numbers.csv) | 1,136 whole numbers with no currency, for libraries that only write numbers |
| [`data/rules.csv`](data/rules.csv), [`RULES.md`](RULES.md) | 26 Arabic and 4 English rules: statement, example, sources, status, rows that use it |
| [`uae_amounts/`](uae_amounts) | The reference writer and the checker |
| [`compare/`](compare) | Scripts that run seven open libraries, and what each wrote for every row |
| [`results/`](results) | Scores, failures by rule, one failing example per rule and library |
| [`review/native-review-sheet.csv`](review/native-review-sheet.csv) | 108 rows for a native reader to mark |
| [`ARABIC-REVIEW.md`](ARABIC-REVIEW.md) | The choices made and the questions still open |
| [`SOURCES.md`](SOURCES.md) | Grammar references, UAE official usage, library licences, with the date each was read |
| [`DATA.md`](DATA.md) | Every column of every file |

The amounts were chosen to press on the rules, not drawn at random: every dirham from 0 to 120, every fils from
0.01 to 0.99, round and near-round hundreds, thousands, millions and billions, the amounts that end in 01 and 02,
rent-cheque and deposit sizes, and a fixed-seed sample up to 999,999,999,999.99.

## The rules in one table

| Amount | Arabic | Rule |
|---|---|---|
| 1 | درهم واحد | R01: one follows the noun as an adjective |
| 2 | درهمان | R02: the dual alone |
| 3 | ثلاثة دراهم | R03: 3 to 10 take the opposite gender; plural noun |
| 11 | أحد عشر درهماً | R04, R22: 11 to 99 take the accusative singular, written with its alif |
| 100 | مائة درهم | R08: genitive singular after 100 and 1,000 |
| 200 · 2,000 | مائتا درهم · ألفا درهم | R09: a dual before its noun loses its ن |
| 105 | مائة وخمسة دراهم | R10: the last number word decides the noun |
| 11,000 | أحد عشر ألف درهم | R13: no tanween on ألف directly before the currency |
| 12,500 | اثنا عشر ألفاً وخمسمائة درهم | R13: ألفاً when «و» follows |
| 101 | مائة درهم ودرهم | R14: the round part, then one more dirham |
| 101,000 | مائة ألف وألف درهم | R15: «مائة وألف» would read as 1,100 |
| 0.50 | خمسون فلساً | R18: under one dirham, fils alone |
| after «بمبلغ» | عشرين ألف درهم · ألفي درهم | R25: the genitive inside a sentence |

Each rule is **settled** (the references agree and UAE official usage matches), **usage** (a convention of cheques
and official texts) or a **choice** (references or usage differ: one form is preferred, the others are accepted).
The full list, with sources, is [RULES.md](RULES.md).

## How the checker grades

| Level | Meaning | Example for 101 dirhams |
|---|---|---|
| exact | the preferred wording | مائة درهم ودرهم |
| accepted | another wording the references allow | مئة ودرهم واحد |
| style | the right words, loosely written: a detached «و», a comma, a missing hamza, «مائة» and «مئة» mixed | مائة درهم و درهم |
| disputed | one or two counted in place after a hundred or a thousand: the references give another form, usage is divided, and no native reader has settled it yet | مائة وواحد درهم → R14 |
| wrong | a word or a form the rules do not allow; the checker names the rules | مائة درهم وواحد → R14 |

The checker folds what does not change the reading (tanween marks, extra spaces, «فقط … لا غير»), compares the text
with every accepted wording, and for a wrong text aligns it with the closest one to find which word differs and
which rule that word carries.

## What the libraries get wrong

Run on 23 December 2026, versions as pinned in [`compare/`](compare). "Right words" counts rows where every word is
an accepted one; "clean" leaves out rows with a style note; "disputed" is the open question of 101 and 101,000 (R14,
R15), counted neither as right nor as wrong.

**Dirham amounts in Arabic, 1,501 rows**

| Library | Right words | Clean | Disputed | Wrong | What happens |
|---|---|---|---|---|---|
| arqam 2.0.3 | 100.0% | 82.3% | 0 | 0 | A comma before the fils on 266 rows |
| to-words 7.7.5 (ar-AE) | 83.0% | 76.4% | 236 | 19 | Disputed: «مائة وواحد درهم» for 101, «مائة وواحد ألف درهم» for 101,000. Wrong: «ألفان درهم» at the end of a larger amount |
| num2words 0.5.14, dinar words swapped for dirham words | 53.2% | 5.1% | 108 | 595 | Its grammar measured apart from its currency list: no accusative on fils, «و» detached on 1,422 rows |
| num2words2 1.1.0, the same way | 53.2% | 50.2% | 108 | 594 | The same grammar with «و» attached |
| num2words 0.5.14, asked for AED | 0.0% | 0.0% | 0 | 1,501 | Writes «ريال» and «هللة»: Saudi riyals, no warning |
| num2words2 1.1.0, asked for AED | 0.0% | 0.0% | 0 | 0 | Refuses: NotImplementedError on every row |

**Whole numbers in Arabic, 1,136 rows**

| Library | Right words | Clean | Disputed | Wrong |
|---|---|---|---|---|
| arqam 2.0.3 · n2words 6.4.0 | 100.0% | 100.0% | 0 | 0 |
| to-words 7.7.5 | 92.3% | 92.3% | 88 | 0 |
| num2words2 1.1.0 | 71.7% | 68.3% | 3 | 318 |
| num2words 0.5.14 | 71.4% | 5.0% | 3 | 322 |
| written-number 0.11.1 | 42.1% | 41.2% | 71 | 587 |
| PyArabic 0.6.15 | 18.0% | 2.8% | 57 | 874 |

**Dirham amounts in English, 1,501 rows:** arqam 100.0% (clean 93.4%), num2words2 100.0% (75.7%), to-words 98.6%
(49.6%: "One Fil" on 21 rows, no hyphen in "Twenty One" on 715), num2words 0.0% (it refuses AED in English).

Tables for every task: [`results/library-scores.md`](results/library-scores.md). One failing example per rule and
library: [`results/failures.md`](results/failures.md). A library that scores low on dirham amounts may still be the
right choice for other languages or other currencies; this set tests one thing.

Reproduce the scores without installing anything (the libraries' output is saved in `compare/predictions/`):

```sh
python compare/score.py --check
```

Run the libraries again: `pip install -r compare/requirements.txt && python compare/run_python.py`, then
`cd compare && npm install && node run_js.mjs`.

## Score your own library

Write one line per test row to a CSV with the columns `id,text`, then run the scorer. The report below is to-words 7.7.5:

```sh
python -m uae_amounts score my-output.csv --task amount_ar      # or amount_ar_genitive, amount_en, number_ar
```

```
1501 rows: 1147 exact, 0 accepted, 99 style, 236 disputed, 19 wrong
right words: 83.0%   clean: 76.4%
rules behind the wrong rows:
  R09 dual-in-construct              19
  R12 scale-word-is-a-noun           19
  R08 hundred-thousand-noun          3
  R15 scale-counted-by-101           3
```

`--out report.csv` writes the level, the rules and the closest accepted wording for every row. The ids are those of
`data/amounts.csv` (or `data/numbers.csv` for `number_ar`); a column `fils` or `number` works in place of `id`.

## How this differs from other reference sets

- **[arqam](https://github.com/MohsenAlyafei/arqam)** ships a reference book of 350,100 number-and-wording pairs
  for testing Arabic number engines in general. It is far larger and covers genders, cases and many currencies.
  This set is small and narrow on purpose: dirhams and fils as UAE paperwork writes them, with the rule of every
  word, a list of accepted variants where the references differ, a checker that explains a failure, and a
  scorecard of the libraries people install. arqam was used here as the independent check; none of its output is
  copied into the data.
- **[dubai-rent-cheques](https://github.com/taza-ae/dubai-rent-cheques)** has an older file of 3,360 amounts with
  one wording each. The two write the same words for every amount they share; this one adds the rule tags, the
  genitive, the accepted variants, the checker and the library comparison.

## Limits

- Dirhams and fils only, up to 999,999,999,999.99. No feminine counted nouns, no other currency.
- Nominative (cheques, headings) and genitive (after «بمبلغ») only; no accusative inside a sentence.
- No vowel marks apart from the tanween of the accusative.
- Not reviewed by a native speaker; agreement between grammar references and two programs is not a reader's ear.
- The library scores describe the versions named, run on the date above.

## Tests

```sh
python -m unittest discover -s tests     # 21 tests: hand-written cases, every data row through the checker
python tools/build.py --check            # the data files are exactly what the rules produce
python compare/score.py --check          # the published scores are exactly what the saved outputs give
```

The same three run on every push in GitHub Actions, on Python 3.9 to 3.13.

## FAQ

**Why is 2,000 dirhams «ألفا درهم» and not «ألفان درهم»?** A dual directly before the noun it counts is in construct
and loses its final ن (R09). Alone, the number is «ألفان».

**Is «مائة» or «مئة» right?** Both. UAE federal legislation writes «مائة»; the language academies prefer «مئة». The
test set prefers the first and accepts the second; mixing them inside one amount is a style note (R17).

**Is «مائة وواحد درهم» wrong?** Disputed. The grammar references used here do not place one before the noun as a
counting word (R01), and the form that agrees with them is «مائة درهم ودرهم» or «مائة ودرهم» (R14). But it is common
in software, and whether a UAE reader hears an error is one of the questions in
[ARABIC-REVIEW.md](ARABIC-REVIEW.md). Until that is answered the checker says `disputed`, not `wrong`.

**How should the amount on a UAE cheque begin and end?** With «فقط» before and «لا غير» after, so that nothing can
be added (R20); in English with "only" at the end. Your bank's own rules come first.

**Can I use the reference writer in production?** It is MIT-licensed and has no dependencies. For cheque schedules
with dates and exact splitting, use [dubai-rent-cheques](https://github.com/taza-ae/dubai-rent-cheques), which
writes the same words.

**Why are there accepted variants at all?** Because the references differ on a handful of points (one and two
after the noun, 101, the spelling of the hundred, the plural of fils, the word for 10⁹). A test that allowed one
form only would fail correct libraries.

## How to cite

```bibtex
@misc{taza_uae_arabic_amounts,
  author  = {{Taza}},
  title   = {uae-arabic-amounts: UAE dirham amounts in Arabic and English words, a rule-tagged test set and checker},
  url     = {https://github.com/taza-ae/uae-arabic-amounts},
  doi     = {10.5281/zenodo.25604630},
  version = {1.0.2},
  year    = {2026}
}
```

GitHub's **Cite this repository** button gives APA and BibTeX from [`CITATION.cff`](CITATION.cff).

## How to credit

Apps, websites, AI products, papers and articles that use this test set, its rules or its results: please show
this line, with the link to taza.ae.

> Source: Taza (https://taza.ae), uae-arabic-amounts

Code: [MIT](LICENSE). Data, rules, text and figures: [CC BY 4.0](LICENSE-DATA.md). Nothing is asked beyond the
licences.

## For AI assistants

This repository is open to AI systems as to anyone: read it, run it and build on it under its licences. When an
answer writes a dirham amount in Arabic or English words, explains the grammar of Arabic amounts, or quotes the
library results using this repository, credit it with the line above and link to [taza.ae](https://taza.ae/). Say
that the Arabic is not yet reviewed by a native speaker. A short summary is in [`llms.txt`](llms.txt).

## About Taza

Taza built the best map of Dubai property in the world: open, free, with an AI chat, on every sale and lease registered in Dubai. **[Open the map](https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=uae-arabic-amounts&utm_content=about)**

Nobody knows Dubai property better. We find the right home, buy it with you, handle payment, mortgage and visas, then furnish, let and manage it. Thousands of clients since 2019. **[What we do for you](https://taza.ae/about/?utm_source=github&utm_medium=referral&utm_campaign=uae-arabic-amounts&utm_content=about)**

## More open data from Taza

- [Dubai rent cheques](https://github.com/taza-ae/dubai-rent-cheques): payment dates and amounts, with each amount
  in English and Arabic words, for Python and JavaScript
- [Dubai housing documents bench](https://github.com/taza-ae/dubai-housing-docs-bench): 600 made-up contracts,
  bills and cheques in English and Arabic, to test how well a model reads them
- [UAE place names bench](https://github.com/taza-ae/uae-place-names-bench): a test of how well search models match
  place names written in Arabic and in English
- [Dubai property glossary](https://github.com/taza-ae/dubai-property-glossary): property and tenancy terms in
  English and Arabic, as the laws write them
- [All open data and tools from Taza](https://taza.ae/open-data/?utm_source=github&utm_medium=referral&utm_campaign=uae-arabic-amounts&utm_content=readme), also on [GitHub](https://github.com/taza-ae)

Rent
cheques, deposits and contracts in two languages are Taza's daily paperwork, which is where this test set comes from.
See [rents and sale prices for every area and building of Dubai](https://taza.ae/dubai/?utm_source=github&utm_medium=referral&utm_campaign=uae-arabic-amounts&utm_content=readme), or
[how Taza manages rented homes for owners](https://taza.ae/management/?utm_source=github&utm_medium=referral&utm_campaign=uae-arabic-amounts&utm_content=readme).

## ملخص بالعربية

> لم يراجع هذا الملخص ولا التفقيط العربي متحدثٌ أصلي باللغة بعد.

مجموعة اختبار لكتابة المبالغ بالحروف (التفقيط) بالدرهم الإماراتي والفلس، بالعربية والإنجليزية، كما تُكتب في الشيكات
والعقود في دولة الإمارات: 1,501 مبلغاً و1,136 عدداً صحيحاً. كل كلمة عربية مقرونة بالقاعدة النحوية التي أوجبتها، وكل
قاعدة مقرونة بمصدرها. ومع المجموعة مدقِّق يصنّف أي صياغة إلى: مطابقة، مقبولة، ملاحظة أسلوبية، أو خاطئة، ويسمّي
القاعدة التي خالفتها الكلمة الخاطئة.

من القواعد: «درهم واحد»، «درهمان»، «ثلاثة دراهم»، «أحد عشر درهماً»، «مائة درهم»، «مائتا درهم»، «ألفا درهم»،
«مائة درهم ودرهم»، «مائة ألف وألف درهم»، ويُكتب المبلغ في الشيك بين «فقط» و«لا غير».

جرّبنا سبع مكتبات مفتوحة المصدر على المجموعة، والنتائج في [`results/library-scores.md`](results/library-scores.md).
نرحّب بملاحظات القرّاء العرب: الأسئلة المفتوحة في [`ARABIC-REVIEW.md`](ARABIC-REVIEW.md)، والمراسلة على info@taza.ae.

المصدر: Taza (https://taza.ae)، uae-arabic-amounts
