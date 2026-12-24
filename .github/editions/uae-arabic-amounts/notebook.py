# %% [markdown]
# # Arabic dirham amounts: check a library
#
# 1,501 UAE dirham amounts written in words in Arabic and English, as on cheques and contracts, each with the
# grammar rules its wording uses and the other wordings a checker should accept. Made by [Taza](https://taza.ae/)
# to test number-to-words libraries and anything else that writes amounts.
#
# **The Arabic has not yet been read by a native speaker.** The open questions are in `ARABIC-REVIEW.md`.
#
# GitHub, with the checker and the library comparison:
# [taza-ae/uae-arabic-amounts](https://github.com/taza-ae/uae-arabic-amounts) · Rents across Dubai: [taza.ae](https://taza.ae/dubai/)

# %%
import glob

import pandas as pd

RELEASE = "https://raw.githubusercontent.com/taza-ae/uae-arabic-amounts/v1.0.2/"
CREDIT = "Source: Taza (https://taza.ae), uae-arabic-amounts"


def path(name, folder="data/"):
    """Find a file of the dataset on Kaggle; elsewhere read it from the GitHub release."""
    hits = glob.glob(f"/kaggle/input/**/{name}", recursive=True)
    return hits[0] if hits else RELEASE + folder + name


amounts = pd.read_csv(path("amounts.csv"), dtype={"amount_aed": str}, keep_default_na=False)
rules = pd.read_csv(path("rules.csv"), keep_default_na=False)
amounts[["amount_aed", "ar", "en", "ar_rules"]].head(8)

# %% [markdown]
# ## The rules, and how many amounts use each

# %%
rules[["id", "name", "example", "status", "rows"]]

# %% [markdown]
# ## One amount for each rule

# %%
by_rule = amounts.assign(rule=amounts.ar_rules.str.split()).explode("rule")
by_rule.groupby("rule").first()[["amount_aed", "ar"]]

# %% [markdown]
# ## Checking your own writer
#
# A wording passes when it equals the preferred one or any accepted variant. Below, a deliberately wrong writer
# shows what a report looks like: it leaves «مائتان» and «ألفان» unchanged before the noun, a common mistake (the
# dual drops its final nun in construct: «مائتا درهم», «ألفا درهم»). The full checker in the GitHub repository
# also names the rule each wrong word breaks and tolerates differences of spacing and tanween.

# %%
def broken(arabic):
    return arabic.replace("مائتا ", "مائتان ").replace("ألفا ", "ألفان ")


def passes(row, text):
    return text == row.ar or text in row.ar_accepted.split(" | ")


theirs = amounts.ar.map(broken)
ok = [passes(row, text) for row, text in zip(amounts.itertuples(), theirs)]
wrong = amounts.assign(theirs=theirs)[[not x for x in ok]]
print(f"{len(wrong)} of {len(amounts)} amounts are wrong")
wrong[["amount_aed", "ar", "theirs", "ar_rules"]].head(10)

# %% [markdown]
# ## What seven open libraries write

# %%
scores = pd.read_csv(path("library-scores.csv", "results/"), keep_default_na=False)
scores[["task", "library", "version", "rows", "right_words_pct", "clean_pct", "disputed", "wrong", "error"]]

# %% [markdown]
# Credit: Taza (https://taza.ae), uae-arabic-amounts. Data CC BY 4.0; code MIT, see the GitHub repository.
