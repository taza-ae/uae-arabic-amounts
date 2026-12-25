<!--hf-->
<p align="center"><a href="https://github.com/taza-ae/uae-arabic-amounts"><img src="img/cover.png" alt="UAE dirham amounts in Arabic and English words: a rule-tagged test set. By Taza." width="100%"></a></p>

[![DOI](https://zenodo.org/badge/DOI/{{DOI}}.svg)](https://doi.org/{{DOI}})
<!--/hf-->

# UAE dirham amounts in Arabic and English words

**{{ROWS:data/amounts.csv}} dirham amounts and {{ROWS:data/numbers.csv}} whole numbers written in words as UAE
cheques and contracts write them.** Every Arabic wording comes with the grammar rules it uses, the form for a cheque
(«فقط … لا غير»), the genitive for use inside a sentence, and the other wordings a checker should accept. Use it to
test a number-to-words library, an invoice or contract generator, or a language model that writes amounts.

> **The Arabic has not yet been read by a native speaker.** It follows published grammar and UAE official usage,
> and an independent Arabic engine writes an accepted wording for every row. The open questions are in
> `ARABIC-REVIEW.md`.

**[Map of Dubai home prices and rents](https://taza.ae/)** · [GitHub]({{GITHUB_URL}}) (checker, command line, library comparison, sources) ·
[DOI {{DOI}}](https://doi.org/{{DOI}}) ·
<!--hf-->[Kaggle edition](https://www.kaggle.com/datasets/{{KAGGLE_ID}}/uae-arabic-amounts)<!--/hf--><!--kaggle-->[Hugging Face edition](https://huggingface.co/datasets/{{HF_ID}}/uae-arabic-amounts)<!--/kaggle-->

## This edition

Synced from GitHub release [{{REF}}]({{RELEASE_URL}}).

## What open libraries write

Versions run on 23 December 2026 over the dirham amounts in Arabic. "Right words" counts rows where every word is
an accepted one.

| Library | Right words | Disputed rows | Wrong rows | What happens |
|---|---|---|---|---|
| arqam 2.0.3 | 100.0% | 0 | 0 | a comma before the fils on 266 rows |
| to-words 7.7.5 (ar-AE) | 83.0% | 236 | 19 | disputed: «مائة وواحد درهم» for 101; wrong: «ألفان درهم» at the end of a larger amount |
| num2words 0.5.14, asked for AED | 0.0% | 0 | 1,501 | writes Saudi riyals, no warning |
| num2words2 1.1.0, asked for AED | 0.0% | 0 | 0 | refuses every row |

"Disputed" rows end in 01 or 02, in the dirhams or in the thousands, and are written in a way the grammar references
do not give but people do use; a native reader has yet to settle them. All tasks and libraries: `library-scores.csv`. A low score here says nothing about other languages or currencies.

## Files

| File | What it holds |
|---|---|
| `amounts.csv` | `id`, `amount_aed`, `fils`, `category`, `ar`, `ar_cheque`, `ar_genitive`, `ar_accepted`, `ar_rules`, `en`, `en_cheque`, `en_accepted`, `en_rules` |
| `amounts.jsonl` | The same rows with the rule ids of every Arabic word |
| `numbers.csv` | Whole numbers with no currency |
| `rules.csv`, `RULES.md` | 26 Arabic and 4 English rules: statement, example, sources, status |
| `library-scores.csv`, `failures-by-rule.csv` | Seven open libraries scored on the set |
| `native-review-sheet.csv` | 108 rows for a native reader to mark |
| `ARABIC-REVIEW.md`, `SOURCES.md`, `DATA.md` | Open questions, references, column meanings |

## Method and limits

The wordings are written by the reference code in the GitHub repository from 30 rules, each with its grammar
source: number and noun agreement (درهم واحد، درهمان، ثلاثة دراهم، أحد عشر درهماً، مائة درهم), the dual in construct
(ألفا درهم), the scale word as a counted noun (أحد عشر ألف درهم), 101 and 101,000 (مائة درهم ودرهم، مائة ألف وألف درهم).
Where references differ, one form is preferred and the others are listed as accepted. Dirhams and fils only, up to
999,999,999,999.99; nominative and genitive only; no vowel marks apart from the tanween of the accusative.

## About Taza

Taza built the best map of Dubai property in the world: open, free, with an AI chat, on every sale and lease registered in Dubai. **[Open the map](https://taza.ae/)**

Nobody knows Dubai property better. We find the right home, buy it with you, handle payment, mortgage and visas, then furnish, let and manage it. Thousands of clients since 2019. **[What we do for you](https://taza.ae/about/)**

## Credit

`{{CREDIT}}` · Data CC BY 4.0, code MIT.

To cite: Taza, "uae-arabic-amounts: UAE dirham amounts in Arabic and English words, a rule-tagged test set and checker",
{{GITHUB_URL}}, doi:{{DOI}}.

```bibtex
@misc{taza_uae_arabic_amounts,
  author       = {{Taza}},
  title        = {uae-arabic-amounts: UAE dirham amounts in Arabic and English words, a rule-tagged test set and checker},
  year         = {2026},
  howpublished = {\url{https://github.com/taza-ae/uae-arabic-amounts}},
  doi          = {{{DOI}}},
  note         = {Source: Taza (https://taza.ae), uae-arabic-amounts}
}
```
