"""Tokenisation shared by the retriever and the generator."""

import re

_TOKEN_PATTERN = re.compile(r"[a-z0-9]+")

STOPWORDS = frozenset(
    """
    a an and are as at be by can do does for from has have how i in is it its
    my of on or than that the their them there they this to was what when which
    who why will with you your
    """.split()
)


def _stem(token: str) -> str:
    """Strip a plural 's' so 'notes' matches 'note'. Deliberately minimal."""
    if len(token) > 3 and token.endswith("s") and not token.endswith("ss"):
        return token[:-1]
    return token


def tokenize(text: str) -> list[str]:
    """Lowercase, split on non-alphanumerics, drop stopwords and 1-char tokens."""
    return [
        _stem(token)
        for token in _TOKEN_PATTERN.findall(text.lower())
        if len(token) > 1 and token not in STOPWORDS
    ]


def split_sentences(text: str) -> list[str]:
    return [sentence.strip() for sentence in re.split(r"(?<=[.!?])\s+", text) if sentence.strip()]
