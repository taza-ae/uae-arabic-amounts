# Sources

Keys G1 to G16 are the ones named beside every rule in [`RULES.md`](RULES.md) and in
[`uae_amounts/rules.py`](uae_amounts/rules.py). The grammar pages were read on 17 December 2026; on 23 December 2026
the links were opened again and the two King Saud University pages re-read. Quotes are short; everything else is
our own wording. Nothing in the data files is copied from a source: every amount is written by the code in this
repository. Source: Taza (https://taza.ae), uae-arabic-amounts.

## Grammar and spelling

| Key | Source | Used for |
|---|---|---|
| G1 | King Saud University, College of Humanities and Social Sciences, «العدد وأحكامه» — http://chss.ksu.edu.sa/en/node/5243 | One and two need no counted noun and follow the noun as adjectives; the four forms of the counted noun |
| G2 | Al Jazeera Learning Arabic, «أحكام العدد والمعدود» — https://learning.aljazeera.net/ar/node/19761 | Plural after 3 to 10, accusative singular after 11 to 99, genitive singular after hundred, thousand, million, billion; اثنا / اثني عشر; tens in ـون / ـين |
| G3 | University of Anbar, «قواعد العدد والمعدود» (PDF) — https://www.uoanbar.edu.iq/eStoreImages/Bank/5253.pdf | Gender of 3 to 10 judged by the singular of the noun; 13 to 19 |
| G4 | «قواعد كتابة الأرقام بالحروف بالعربية», a guide to writing cheque amounts — https://cheques-egypt.com/blog/قواعد-كتابة-الأرقام-بالحروف-بالعربية | In a compound number the last number word decides the form of the noun |
| G5 | Marwan al-Bawwab and Hassan al-Tayyan, «كراسة قواعد العدد والمعدود», Kuwait Ministry of Awqaf, 2014 — https://www.alukah.net/library/0/103375/ | The same three cases; hundreds; order of the parts |
| G6 | Mohsen Alyafei, tafqit and its successor arqam (MIT), README and manual — https://github.com/MohsenAlyafei/tafqit, https://github.com/MohsenAlyafei/arqam, https://arqampro.com/docs/manual.html | Dual in construct before a noun (ألفا ريال); «ألفاً» only when «و» follows; «مائة ألف وألف» so the words cannot be misread; «واحد» and «اثنان» after the noun in the cheque form; nominative on cheques; مليار and بليون |
| G7 | UAE legislation portal: «(2,000) ألفا درهم» and «200 (مائتا) درهم» in federal texts — https://uaelegislation.gov.ae/ar/legislations/2243/modifications, https://uaelegislation.gov.ae/ar/legislations/4256/modifications; Decree-Law 6/2025, art. 52 — https://uaelegislation.gov.ae/ar/legislations/3284 | UAE official usage: the dual loses its ن before the noun; the spelling «مائة» |
| G8 | Muhammad Eid, «النحو المصفى» — https://shamela.ws/book/2099/704 | ثلاثمائة … ثمانمائة … تسعمائة written as one word |
| G10 | Central Bank of the UAE, pages on banknotes and coins — https://centralbank.ae/ar/our-operations/currency-and-coins/circulated-currency/, https://centralbank.ae/ar/museum/ | «10 دراهم», «50 درهماً», «10 فلوس», «50 فلساً»: the UAE plural «فلوس» and the tanween on the alif |
| G11 | Arabic Wikipedia, «تفقيط» — https://ar.wikipedia.org/wiki/تفقيط | What «فقط … لا غير» is for |
| G12 | tafqit.com, FAQ — https://tafqit.com/ | «فقط» before and «لا غير» after the whole amount, fils included |
| G13 | Lisan al-Arab, entry «فلس» — https://www.islamweb.net/ar/library/content/122/6329/فلس | «أفلس» as the plural of paucity, «فلوس» for larger counts |
| G14 | King Saud University, College of Humanities and Social Sciences, «أساسيات الكتابة العربية» — http://chss.ksu.edu.sa/en/node/4985 | The ten nouns that begin with a connecting alif, among them اثنان and اثنتان; the alif of tanween |
| G15 | Cambridge Dictionary blog, "How to say numbers" — https://dictionaryblog.cambridge.org/2016/08/31/one-thousand-one-hundred-and-ninety-three-how-to-say-numbers-1/ | British "and" after hundred and before a last part under 100 |
| G16 | Grammarly, "Hyphens in compound numbers" — https://www.grammarly.com/blog/punctuation-capitalization/hyphen-in-compound-numbers/ | twenty-one … ninety-nine |

G9 is not used: in `dubai-rent-cheques` that key is the num2words issue tracker, which is a list of defects, not a
grammar source. The Cairo Academy's preference for «مئة» and the two-word «ثلاث مئة» was seen as a search snippet
only, so it is named in the review note and not used as a source key. Arabic Wikipedia's «العدد والمعدود» was read
and left out: the article has typos.

The government pages (G7, G10) refuse automated requests; they open in a browser.

## The independent check

[arqam](https://github.com/MohsenAlyafei/arqam) 2.0.3 (MIT) is a full Arabic number-to-words engine by Mohsen
Alyafei, with its own reference set, the Golden Book. It is the library we would send a developer to. We ran it
over every row of this test set in three of its modes (plain, legal form, genitive); the result is in
[`results/library-scores.md`](results/library-scores.md) and the saved output in `compare/predictions/`. No arqam
output is copied into `data/`.

## Libraries compared

| Library | Version | Language | Licence | Where |
|---|---|---|---|---|
| num2words | 0.5.14 | Python | LGPL-2.1 | https://github.com/savoirfairelinux/num2words |
| num2words2 | 1.1.0 | Python | LGPL-2.1 | https://github.com/gladiaio/num2words2 |
| PyArabic | 0.6.15 | Python | GPL-3.0 | https://github.com/linuxscout/pyarabic |
| to-words | 7.7.5 | JavaScript | MIT | https://github.com/mastermunj/to-words |
| n2words | 6.4.0 | JavaScript | MIT | https://github.com/forzagreen/n2words |
| written-number | 0.11.1 | JavaScript | MIT | https://github.com/yamadapc/js-written-number |
| arqam | 2.0.3 | JavaScript | MIT | https://github.com/MohsenAlyafei/arqam |

Their saved outputs in `compare/predictions/` are short phrases produced by running each library on our list of
amounts; they are kept so that the scores can be reproduced without installing anything.

## Related work by Taza

- [dubai-rent-cheques](https://github.com/taza-ae/dubai-rent-cheques): the library for rent cheque schedules where
  these rules were first written; this test set and that library write the same words for every amount they share.
- [dubai-housing-docs-bench](https://github.com/taza-ae/dubai-housing-docs-bench): synthetic housing documents whose
  amounts in words follow these rules.
