"""Source-language detection for learner-facing generation prompts.

Every content-generation prompt in this codebase is written in English and
says nothing about which language to answer in. Small local models take that
as licence to answer in English no matter what was uploaded, which makes the
generated flashcards, quizzes and notes unusable for non-English material.

`directive_for()` turns a body of source text into one line to append to a
prompt. Vietnamese is named explicitly because weaker models comply far more
reliably with "write in Vietnamese" than with "match the source language";
anything else falls back to the language-agnostic instruction.
"""

# Codepoints that appear in Vietnamese but in essentially no other language
# written in Latin script: the extra base letters plus every toned vowel.
_VIETNAMESE_CHARS = frozenset(
    "ăằắẳẵặâầấẩẫậđêềếểễệôồốổỗộơờớởỡợưừứửữựđ"
    "ạảãàáẹẻẽèéịỉĩìíọỏõòóụủũùúỳýỷỹỵ"
)

# Function words that carry no diacritics, so they still fire on text that was
# typed without tone marks.
_VIETNAMESE_STOPWORDS = frozenset(
    {
        "cua", "của", "va", "và", "cac", "các", "duoc", "được", "trong",
        "nguoi", "người", "khong", "không", "cho", "voi", "với", "la", "là",
        "co", "có", "nhung", "những", "den", "đến", "theo", "tren", "trên",
    }
)

# Vietnamese prose runs well above this; English sits at zero.
_DIACRITIC_RATIO_THRESHOLD = 0.02
_STOPWORD_HIT_THRESHOLD = 3

_VIETNAMESE_DIRECTIVE = (
    "\n\nIMPORTANT — Language: the source material above is in Vietnamese. "
    "Write every question, answer, title and explanation in Vietnamese, with "
    "correct diacritics. Keep proper nouns, technical terms and numbers exactly "
    "as they appear in the source. Do not translate to English."
)

_MATCH_SOURCE_DIRECTIVE = (
    "\n\nIMPORTANT — Language: write every question, answer, title and "
    "explanation in the same language as the source material above. Do not "
    "translate it to another language."
)


def is_vietnamese(text: str) -> bool:
    """Return True when *text* looks like Vietnamese prose.

    Uses two independent signals so that neither well-typed nor
    diacritic-stripped Vietnamese is missed:

    1. the share of Vietnamese-specific codepoints among alphabetic characters
    2. the number of distinct Vietnamese function words present
    """
    if not text:
        return False

    lowered = text.lower()

    alpha = 0
    vietnamese = 0
    for ch in lowered:
        if ch.isalpha():
            alpha += 1
            if ch in _VIETNAMESE_CHARS:
                vietnamese += 1

    if alpha and (vietnamese / alpha) >= _DIACRITIC_RATIO_THRESHOLD:
        return True

    words = {w.strip(".,;:!?()[]\"'") for w in lowered.split()}
    return len(words & _VIETNAMESE_STOPWORDS) >= _STOPWORD_HIT_THRESHOLD


def detect_language(text: str) -> str | None:
    """Return a language tag for *text*, or None when it cannot be pinned down.

    Only Vietnamese is identified positively; the caller is expected to fall
    back to a language-agnostic instruction for everything else.
    """
    return "vi" if is_vietnamese(text) else None


def directive_for(text: str) -> str:
    """Return the language instruction to append to a generation prompt.

    Always returns a non-empty string: when the language cannot be identified
    the model is still told to match the source rather than left to guess.
    """
    if detect_language(text) == "vi":
        return _VIETNAMESE_DIRECTIVE
    return _MATCH_SOURCE_DIRECTIVE
