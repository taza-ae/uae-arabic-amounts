"""Check an amount written in words against the accepted wordings.

    verdict = check_arabic(150050, "ألف و خمسمائة درهم و خمسون فلس")
    verdict.level   -> "wrong"
    verdict.rules   -> ["R06", "R22"]

Levels, from best to worst:

  exact     the preferred wording (tanween marks and their place do not count)
  accepted  another accepted wording (مئة، ثلاث مئة، بليون، أفلس، «مائة ودرهم واحد»,
            «درهم» for one dirham, «درهمان اثنان», «مائة ألف وثلاثة آلاف»)
  style     the right words, written loosely: a detached «و», a comma, a
            hamza on «اثنان», a missing or extra «فقط … لا غير»
  disputed  one or two after a hundred or a thousand counted in place («مائة وواحد درهم»,
            «مائة وواحد ألف درهم»): the references give another form (R14, R15), usage is
            divided and no native reader has settled it yet
  wrong     a different word or word form; `rules` names the rules of the
            expected words that were not found
"""

import difflib
import re
import unicodedata

from . import arabic, english

LEVELS = ("exact", "accepted", "style", "disputed", "wrong")

_MARKS = re.compile("[\u064b-\u0652\u0670\u0640]")  # harakat, tanween, dagger alif, tatweel
_SPACES = re.compile(r"\s+")
# «ثلاث مئة», the two-word spelling the Cairo Academy prefers: accepted, not a slip
_SPLIT_HUNDRED = re.compile(r"(^|\s|و)(ثلاث|أربع|خمس|ست|سبع|ثماني|ثمان|تسع) (مائة|مئة)(?=\s|$)")
SPLIT_NOTE = "hundreds written as two words (R16, accepted)"
_EDGE = " \t\r\n.,،؛;:-–—()[]«»\"'/\\#*"


class Verdict(object):
    def __init__(self, level, rules=(), notes=(), expected="", closest=""):
        self.level = level
        self.rules = list(rules)
        self.notes = list(notes)
        self.expected = expected
        self.closest = closest

    @property
    def ok(self):
        """False only for wrong wordings; a disputed one is not called an error."""
        return self.level != "wrong"

    def as_dict(self):
        return {"level": self.level, "rules": " ".join(self.rules), "notes": "; ".join(self.notes),
                "expected": self.expected, "closest": self.closest}

    def __repr__(self):
        return "Verdict(%s%s)" % (self.level, (", " + " ".join(self.rules)) if self.rules else "")


def canon_ar(text):
    """Remove what never changes the reading: marks, tatweel, outer punctuation, extra spaces."""
    text = unicodedata.normalize("NFC", text)
    text = text.replace("\u200f", "").replace("\u200e", "").replace("\u00a0", " ")
    text = _MARKS.sub("", text)
    return _SPACES.sub(" ", text).strip(_EDGE)


def loose_ar(text):
    """canon_ar, then forgive loose writing; returns (text, notes)."""
    notes = []
    text = canon_ar(text)
    if "،" in text or "," in text:
        notes.append("comma")
        text = _SPACES.sub(" ", text.replace("،", " ").replace(",", " ")).strip()
    joined = re.sub(r"(^|\s)و\s+", r"\1و", text)
    if joined != text:
        notes.append("detached waw (R11)")
        text = joined
    whole = _SPLIT_HUNDRED.sub(lambda m: m.group(1) + m.group(2).rstrip("ي") + m.group(3), text)
    if whole != text:
        notes.append(SPLIT_NOTE)
        text = whole
    return text, notes


def _fold(text):
    """Treat أ إ آ as ا and مائة as مئة, so a spelling slip does not hide the real difference."""
    return re.sub("[أإآ]", "ا", text).replace("مائ", "مئ")


def _strip_frame(text):
    """Drop «فقط» and «لا غير» from a loose-normalised text; says which were there."""
    words = text.split(" ")
    had_open = bool(words) and words[0] == "فقط"
    if had_open:
        words = words[1:]
    had_close = len(words) >= 2 and words[-2:] == ["لا", "غير"]
    if had_close:
        words = words[:-2]
    return " ".join(words), had_open, had_close


def _diagnose(candidate_words, variant_tokens):
    """Rules of the expected words that the candidate does not have, for the closest variant."""
    best = None
    for tokens in variant_tokens:
        expected = [_fold(canon_ar(w)) for w, _ in tokens]
        ratio = difflib.SequenceMatcher(None, expected, candidate_words, autojunk=False).ratio()
        if best is None or ratio > best[0]:
            best = (ratio, tokens, expected)
    _, tokens, expected = best
    matcher = difflib.SequenceMatcher(None, expected, candidate_words, autojunk=False)
    rules = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            continue
        got = candidate_words[j1:j2]
        if i1 == i2:
            # extra words: blame the expected word they stand before (or the last one)
            k = min(i1, len(tokens) - 1)
            found = _narrow(expected[k], "", tokens[k][1])
        else:
            found = []
            for k in range(i1, i2):
                g = got[k - i1] if k - i1 < len(got) else ""
                found.extend(_narrow(expected[k], g, tokens[k][1]))
        for r in found:
            if r not in rules:
                rules.append(r)
    return sorted(rules), arabic.text(tokens)


_GENERIC = ("R11", "R17", "R22", "R23", "R24", "R25", "R26")


def _narrow(want, got, rules):
    """Keep only the rules that explain this difference, where that is clear."""
    if got:
        w, g = want.lstrip("و"), got.lstrip("و")
        if w == g and want != got:
            return ["R11"]
        case = [r for r in rules if r in ("R24", "R25")]
        if case and len(w) > 2 and len(g) > 2:
            if w[:-2] == g[:-2] and {w[-2:], g[-2:]} in ({"ون", "ين"}, {"ان", "ين"}):
                return case
            if w[:-1] == g[:-1] and {w[-1], g[-1]} == {"ا", "ي"}:
                return case
        if w.rstrip("ا") == g and "R22" in rules:
            return [r for r in rules if r in ("R22", "R13")]
        if w + "ا" == g and "R13" in rules:
            return ["R13"]
    return [r for r in rules if r not in _GENERIC] or list(rules)


def _disputed(value, body, case, kind):
    """The rules a disputed wording leaves open (R14, R15), or [] when the text is not one of them."""
    want = _fold(body)
    for options, tokens in arabic.disputed_variants(value, case, kind):
        if _fold(canon_ar(arabic.text(tokens))) == want:
            open_rules = {rule for _, rules in tokens for rule in rules}
            return [rule for key, rule in (("x01", "R14"), ("scale_x01", "R15"))
                    if options[key] == "counted" and rule in open_rules]
    return []


def check_arabic(fils, text, case="nom", frame=None, kind="amount"):
    """Check Arabic words for an amount in fils (kind="amount") or a whole number (kind="number").

    frame=None accepts the words with or without «فقط … لا غير»; True requires
    the frame, False requires its absence (a miss is a style note, not an error).
    """
    if kind == "number":
        variants = arabic.number_variants(fils, case)
    else:
        variants = arabic.variants(fils, case, frame=False)
    preferred = arabic.text(variants[0][1])
    if not text or not text.strip():
        return Verdict("wrong", ["R11"], ["empty"], preferred, preferred)
    body, notes = loose_ar(text)
    body, had_open, had_close = _strip_frame(body)
    if kind == "amount":
        if frame is True and not (had_open and had_close):
            notes.append("cheque frame missing (R20)")
        if frame is False and (had_open or had_close):
            notes.append("cheque frame not wanted (R20)")
        if had_open != had_close:
            notes.append("half a cheque frame (R20)")
    if kind == "amount" and fils and fils < 100 and body.startswith("صفر درهم و"):
        notes.append("zero dirhams written before the fils (R18)")
        body = body[len("صفر درهم و"):]
    strict = [canon_ar(arabic.text(tokens)) for _, tokens in variants]
    folded = [_fold(v) for v in strict]
    if body in strict:
        index = strict.index(body)
    elif _fold(body) in folded:
        index = folded.index(_fold(body))
        if re.search(r"(^|\s|و)إثن", body):
            notes.append("hamza on اثنان (R26)")
        elif re.sub("[أإآ]", "ا", body) != re.sub("[أإآ]", "ا", strict[index]):
            notes.append("مائة and مئة mixed in one amount (R17)")
        else:
            notes.append("hamza spelling")
    else:
        disputed = _disputed(fils, body, case, kind)
        if disputed:
            return Verdict("disputed", disputed, notes, preferred, preferred)
        rules, closest = _diagnose(_fold(body).split(" "), [tokens for _, tokens in variants])
        return Verdict("wrong", rules, notes, preferred, closest)
    if [n for n in notes if n != SPLIT_NOTE]:
        return Verdict("style", [], notes, preferred, arabic.text(variants[index][1]))
    level = "exact" if index == 0 and not notes else "accepted"
    return Verdict(level, [], notes, preferred, arabic.text(variants[index][1]))


def canon_en(text):
    text = unicodedata.normalize("NFKC", text).lower().replace("-", " ")
    text = re.sub(r"[.,;:()\[\]\"']", " ", text)
    text = re.sub(r"\b(uae|u a e|emirati|united arab emirates|aed)\b", " ", text)
    text = re.sub(r"\bdhs?\b", "dirhams", text)
    return _SPACES.sub(" ", text).strip()


def check_english(fils, text, only=None):
    """Check English words for an amount in fils.

    exact: British wording; accepted: the American wording without "and";
    style: hyphens left out, "only" missing or extra, fils written "fil";
    wrong: anything else (rules E01-E04 as far as they can be told).
    """
    preferred = english.words(fils)
    if not text or not text.strip():
        return Verdict("wrong", ["E03"], ["empty"], preferred, preferred)
    notes = []
    raw = _SPACES.sub(" ", text.strip().strip(".").strip())
    body = canon_en(raw)
    words = body.split(" ")
    had_only = bool(words) and words[-1] == "only"
    if had_only:
        words = words[:-1]
    if only is True and not had_only:
        notes.append("'only' missing (E04)")
    if only is False and had_only:
        notes.append("'only' not wanted (E04)")
    body = " ".join(words)
    if fils and fils < 100 and body.startswith("zero dirhams "):
        notes.append("zero dirhams written before the fils")
        body = body[len("zero dirhams "):]
        if body.startswith("and "):
            body = body[4:]
        words = body.split(" ")
    british = canon_en(english.words(fils))
    american = canon_en(english.words(fils, use_and=False))
    unhyphenated = raw.lower().replace("-", " ") == raw.lower() and "-" in preferred
    if unhyphenated:
        notes.append("no hyphen in a compound number (E01)")
    if body in (british, american):
        if notes:
            return Verdict("style", [], notes, preferred, preferred)
        return Verdict("exact" if body == british else "accepted", [], [], preferred, preferred)
    no_and = " ".join(w for w in words if w != "and")
    if no_and == " ".join(w for w in british.split(" ") if w != "and"):
        notes.append("'and' in an unusual place (E02)")
        return Verdict("style", [], notes, preferred, preferred)
    rules = []
    dirhams = fils // 100
    if re.search(r"\bfil\b|\bfilses\b", body):
        rules.append("E03")
    if (dirhams == 1) != bool(re.search(r"\bdirham\b", body)) and (dirhams or not fils % 100):
        rules.append("E03")
    return Verdict("wrong", sorted(set(rules)) or ["E03"], notes, preferred, preferred)
