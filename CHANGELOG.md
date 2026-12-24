# Changelog

## 1.0.2 (2026-12-24)

No change to the data, the tables or the code: the release that is archived on Zenodo, so that this work can be cited
by DOI.

## 1.0.1 (2026-12-24)

- New level **disputed** for «مائة وواحد درهم» and «مائة وواحد ألف»: the references give another form, usage is divided
  and the question is open in ARABIC-REVIEW.md, so the checker no longer calls them wrong.
- Library scores split accordingly. to-words 7.7.5 has 19 wrong amounts of 1,501 and 236 disputed ones, where 1.0.0 said
  255 wrong; for whole numbers it has none wrong and 88 disputed. "Right words" and "clean" are unchanged.
- R15 has the status **choice**, as the open question about it requires; it was marked settled.
- Three more questions for a native reader: long amounts, the plural of fils, zero.

## 1.0.0 (2026-12-23)

- 26 Arabic and 4 English rules for writing UAE dirham and fils amounts in words, each with its sources and a
  status: settled, usage or choice.
- Test set: 1,501 dirham amounts and 1,136 whole numbers, with the preferred wording, the cheque form, the genitive,
  the accepted variants and the rule ids of every Arabic word.
- Checker with four levels (exact, accepted, style, wrong) that names the rules a wrong wording breaks; command line
  to write, check and score.
- Seven open libraries run over the set, with their saved output, scores and failures by rule.
- A sheet of 111 rows for a native reader, and the list of choices still to confirm.
