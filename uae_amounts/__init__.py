"""UAE dirham amounts in Arabic and English words: reference wording, rules and a checker."""

from . import arabic, english
from .arabic import AmountError, MAX_FILS
from .check import LEVELS, Verdict, check_arabic, check_english
from .rules import RULES

__version__ = "1.0.0"
__all__ = ["arabic", "english", "AmountError", "MAX_FILS", "LEVELS", "Verdict", "check_arabic",
           "check_english", "RULES", "to_fils", "format_aed"]

_DIGITS = {ord(a): str(i) for i, a in enumerate("٠١٢٣٤٥٦٧٨٩")}
_DIGITS.update({ord(a): str(i) for i, a in enumerate("۰۱۲۳۴۵۶۷۸۹")})
_DIGITS.update({ord("٫"): ".", ord("٬"): ","})


def to_fils(amount):
    """Read '1,500.50', 'AED 1500', '١٥٠٠' or an int of dirhams; return whole fils. Floats are refused."""
    if isinstance(amount, bool) or isinstance(amount, float):
        raise AmountError("pass the amount as a string such as '1500.50', or an int of dirhams")
    if isinstance(amount, int):
        fils = amount * 100
    elif isinstance(amount, str):
        text = amount.translate(_DIGITS).strip()
        for mark in ("AED", "aed", "Dhs", "dhs", "Dh", "dh", "د.إ", "درهم"):
            text = text.replace(mark, "")
        text = "".join(text.split())
        whole, dot, frac = text.partition(".")
        if "," in whole:
            groups = whole.split(",")
            if not 1 <= len(groups[0]) <= 3 or any(len(g) != 3 for g in groups[1:]):
                raise AmountError("thousands separators are misplaced: %r" % amount)
            whole = "".join(groups)
        if not (whole.isdigit() and whole.isascii()):
            raise AmountError("not an amount: %r" % amount)
        if dot and not (frac.isdigit() and frac.isascii() and len(frac) <= 2):
            raise AmountError("fils must be one or two digits: %r" % amount)
        fils = int(whole) * 100 + int((frac + "00")[:2])
    else:
        raise AmountError("amount must be a string or an int")
    if fils < 0 or fils > MAX_FILS:
        raise AmountError("amount must be between 0 and 999,999,999,999.99")
    return fils


def format_aed(fils):
    """12500050 -> '125,000.50'."""
    return "{:,}.{:02d}".format(fils // 100, fils % 100)
