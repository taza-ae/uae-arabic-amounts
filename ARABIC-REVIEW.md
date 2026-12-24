# Arabic: what a native reader still has to confirm

No native speaker has reviewed this test set yet. What stands behind it today:

1. **Grammar references** for every rule ([`RULES.md`](RULES.md), [`SOURCES.md`](SOURCES.md)).
2. **An independent engine.** [arqam](https://github.com/MohsenAlyafei/arqam) 2.0.3, written by an Arabic-speaking
   author and tested against its own reference set, was run over every row. In its plain mode, its legal mode and
   its genitive mode it writes an accepted wording for all 1,501 amounts, and for all 1,136 whole numbers
   ([`results/library-scores.md`](results/library-scores.md)). Where its wording differs from our preferred one,
   its wording is in the accepted list; those differences are cases 1 to 4 below.
3. **UAE official usage** for the forms where grammar leaves a choice (the UAE legislation portal and the Central
   Bank's pages).

That is agreement between references and two pieces of software. It is not a reader's ear. The sheet
[`review/native-review-sheet.csv`](review/native-review-sheet.csv) holds 108 rows chosen so that every rule appears
at least twelve times where the data allows, each as it would stand on a cheque and inside a sentence after «بمبلغ».
A reviewer fills in three columns: `ok_yes_no`, `i_would_write`, `reviewer_note`. Send it in an issue or to
info@taza.ae; we change the code, the data and this note, and name the reviewer here with permission.

## The choices we made, to confirm or overturn

For each case the first form is the one the test set prefers; the others are accepted by the checker. In cases 3 and 5
a further form is graded **disputed**: neither accepted nor wrong until a reader answers.

| # | Question | Preferred | Also accepted | Rule |
|---|---|---|---|---|
| 1 | One dirham on a cheque | درهم واحد | درهم | R01 |
| 2 | Two dirhams on a cheque | درهمان | درهمان اثنان | R02 |
| 3 | 101 and 102 dirhams | مائة درهم ودرهم · مائة درهم ودرهمان | مائة ودرهم · مائة ودرهم واحد · مائة ودرهمان; «مائة وواحد درهم» is disputed | R14 |
| 4 | 103,000 dirhams | مائة وثلاثة آلاف درهم | مائة ألف وثلاثة آلاف درهم | R15 |
| 5 | 101,000 and 102,000 dirhams | مائة ألف وألف درهم · مائة ألف وألفا درهم | none; «مائة وواحد ألف درهم» is disputed | R15 |
| 6 | The hundred | مائة · ثلاثمائة | مئة · ثلاثمئة · ثلاث مئة | R16, R17 |
| 7 | Three to ten fils | ثلاثة فلوس | ثلاثة أفلس | R19 |
| 8 | 10⁹ | مليار | بليون | R23 |
| 9 | Tanween of the accusative | درهماً | درهمًا · درهما | R22 |
| 10 | Zero | صفر درهم | none | R21 |
| 11 | 0.50 dirham | خمسون فلساً | صفر درهم وخمسون فلساً (graded as style) | R18 |

Questions where we would most like a reader's judgement:

- **Case 3.** We write «مائة درهم ودرهم», after «ألف ليلة وليلة». arqam writes «مائة ودرهم» and, on a cheque,
  «مائة ودرهم واحد». Which would a UAE bank clerk expect? Is the form «مائة وواحد درهم», which three of the libraries
  write and the checker calls disputed, an error or everyday usage?
- **Case 5.** «مائة وواحد ألف» is graded disputed and «مائة ألف وألف» is the only accepted form. Three libraries write
  the first. Is it heard as an error or as ordinary modern usage?
- **Case 5, long amounts.** For 102,000,001 the rules give «مائة مليون ومليونا درهم ودرهم» (row A1305). Would anyone
  write that on a cheque?
- **Case 2.** If «واحد» is written after one dirham on a cheque, should «اثنان» follow two dirhams as well, for
  the same reason?
- **Case 7.** «فلوس» or «أفلس» for three to ten fils in documents?
- **Case 10.** Would a cheque or a receipt say «صفر درهم»?
- **Genitive (R25).** After «بمبلغ» we write «عشرين ألف درهم», «ألفي درهم», «اثني عشر ألفاً وخمسمائة درهم». UAE
  contracts often keep the nominative there. The checker grades a nominative in a genitive slot as wrong (R25);
  should it be a style note instead?
- **After «فقط».** The whole amount is nominative. Every tool and UAE document we found does this; we found no
  grammar text on the case after «فقط».
- **Order.** Largest part first. The grammar books call the reverse order (units first, then tens, hundreds,
  thousands) the more classical; no cheque we know is written that way.

## What is not covered

- The accusative inside a sentence («دفع ألفاً وخمسمائة درهم»): only the nominative and the genitive are in the data.
- Feminine counted nouns (ليرة، روبية) and other currencies: this is a dirham and fils set.
- Full vowelling: no diacritics are written apart from the tanween on the accusative.
- Ordinals, dates, percentages, and amounts of 10¹² dirhams or more.
- Fils written as a fraction («50/100»), which some offices use on cheques.

## Reviewed by

Nobody yet.
