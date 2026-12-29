"""Make two texts comparable. Python standard library only.

Word and phones turn straight quotes into curly ones and hyphens into long dashes. An AI often types them back the
plain way. The words are the same, so a comparison should not fail on them. Everything else still has to match.
"""
import re

QUOTES = {ord(c): "'" for c in "\u2018\u2019\u201a\u201b"} | {ord(c): '"' for c in "\u201c\u201d\u201e\u201f"}
DASHES = {ord(c): "-" for c in "\u2010\u2011\u2012\u2013\u2014\u2015\u2212"}
MARKS = QUOTES | DASHES | {0x2026: "..."}


def level(text):
    """Plain quotes, plain hyphens, plain dots, and one space for any space, no-break space, or new line."""
    return re.sub(r"\s+", " ", text.translate(MARKS)).strip()
