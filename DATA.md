# Data dictionary

All files are UTF-8, comma-separated, with a header row. They are written by `tools/build.py` from the rules in
`uae_amounts/`; `python tools/build.py --check` fails if any of them differs from what the rules produce.

## data/amounts.csv (1,501 rows)

| Column | Meaning |
|---|---|
| `id` | Row id, A0001 to A1501 |
| `amount_aed` | The amount in dirhams with two decimals |
| `fils` | The same amount in fils, a whole number (100 fils = 1 dirham) |
| `category` | Why the row is in the set: `small` (0 to 120 dirhams), `fils-only`, `hundreds`, `thousands`, `millions`, `billions`, `dirhams-and-fils`, `rent-cheque`, `deposit`, `sample` (fixed seed), `largest` |
| `ar` | The preferred Arabic wording, nominative, as in a heading or on a cheque without its frame |
| `ar_cheque` | The same between «فقط» and «لا غير» |
| `ar_genitive` | The wording inside a sentence after a preposition, as after «بمبلغ» |
| `ar_accepted` | Other nominative wordings the checker accepts, separated by ` \| ` |
| `ar_rules` | Ids of the Arabic rules the preferred wording uses, separated by spaces |
| `en` | The preferred English wording, British style with "and" |
| `en_cheque` | The same ending in "only" |
| `en_accepted` | Other English wordings the checker accepts (without "and"), separated by ` \| ` |
| `en_rules` | Ids of the English rules used |

## data/amounts.jsonl

One JSON object per amount with the same fields (lists where the CSV joins with a separator), plus `ar_tokens` and
`ar_genitive_tokens`: each word of the wording with the rule ids that produced it.

## data/numbers.csv (1,136 rows)

Whole numbers with no currency, for libraries that write numbers only: `id` (N0001…), `number`, `ar`, `ar_genitive`,
`ar_accepted`, `ar_rules`, `en`, `en_accepted`.

## data/rules.csv (30 rows)

`id` (R01 to R26 Arabic, E01 to E04 English), `name`, `statement`, `example`, `sources` (keys of
[SOURCES.md](SOURCES.md)), `status` (`settled`, `usage` or `choice`), `rows` (amounts whose preferred wording uses
the rule). The same table, formatted, is [RULES.md](RULES.md).

## data/stats.json

Row counts by category, the number of rows with accepted variants, and the seed of the sample.

## review/native-review-sheet.csv (108 rows)

`id`, `amount_aed`, `on_a_cheque`, `in_a_sentence_after_bi_mablagh`, `rules`, and three empty columns for the
reviewer: `ok_yes_no`, `i_would_write`, `reviewer_note`.

## compare/predictions/*.csv

One file per library, version and task: `id`, `text` (what the library wrote), `error` (the exception name when it
refused). Tasks: `amount_ar`, `amount_ar_genitive`, `amount_en`, `number_ar`.

## results/

| File | Meaning |
|---|---|
| `library-scores.csv` | One row per task and library: rows, counts at each level (`disputed` is the open question of 101 and 101,000, neither right nor wrong), `right_words_pct`, `clean_pct`, the most common style notes |
| `library-scores.md` | The same as tables |
| `failures-by-rule.csv` | For each task, library and rule: wrong rows where the checker named the rule |
| `failures.md` | One failing example per rule and library |
