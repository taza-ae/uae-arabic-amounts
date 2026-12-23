# Changelog

## 1.0.0 (2026-12-23)

- 26 Arabic and 4 English rules for writing UAE dirham and fils amounts in words, each with its sources and a
  status: settled, usage or choice.
- Test set: 1,501 dirham amounts and 1,136 whole numbers, with the preferred wording, the cheque form, the genitive,
  the accepted variants and the rule ids of every Arabic word.
- Checker with four levels (exact, accepted, style, wrong) that names the rules a wrong wording breaks; command line
  to write, check and score.
- Seven open libraries run over the set, with their saved output, scores and failures by rule.
- A sheet of 111 rows for a native reader, and the list of choices still to confirm.
