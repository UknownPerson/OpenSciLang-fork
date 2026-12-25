"""Read explicit DOI fields from decoded bibliographies, preserving record order."""
import re


_DOI = re.compile(r"(?:doi:\s*|https?://(?:dx\.)?doi\.org/)?10\.[0-9]+(?:/|%2f)", re.I | re.ASCII)
_HEADER = re.compile(r"@([a-zA-Z][\w-]*)\s*([{(])")
_RIS = re.compile(r"(?:^|[\r\n])(TY|DO|ER)[ \t]+-([^\r\n]*)", re.I | re.ASCII)


def _single(values):
    """Keep one unambiguous token. The caller validates and normalizes it."""
    if len(values) != 1:
        return ""
    value = next(iter(values))
    prefix = _DOI.match(value)
    if prefix:
        suffix = value[prefix.end():]
        if re.fullmatch(r'[^\s,{}"<>]+', suffix) and not _DOI.search(suffix):
            return value
    return ""


def ris(text: str) -> list[str]:
    """Read only column-one DO tags in complete TY ... ER records."""
    rows = []
    values = None
    for match in _RIS.finditer(text.removeprefix("\ufeff")):
        tag = match[1].upper()
        if tag == "TY":
            values = set()
        elif tag == "DO" and values is not None:
            values.add(match[2].strip())
        elif tag == "ER" and values is not None:
            rows.append(_single(values))
            values = None
    return rows


def _literal(value):
    value = value.strip()
    if (value[:1], value[-1:]) in (("{", "}"), ('"', '"')):
        return value[1:-1].strip()
    return ""  # Macros and unsupported expressions also count as conflicts.


def _entry(text, pos, close):
    """Split only on outer commas. Never restart at an @ inside a value."""
    values = set()
    in_key = True
    braces = parens = 0
    quoted = False
    parts = []
    start = pos
    while pos < len(text):
        char = text[pos]
        pos += 1
        if char == "\\":
            pos += 1
        elif char == "%" and (not (braces or quoted) or text[pos - 2] in ' \t\n{"'):
            # Skip comment lines even inside notes. Keep percent escapes in URLs.
            parts.append(text[start:pos - 1])
            pos = text.find("\n", pos)
            if pos < 0:
                break
            start = pos
        elif char == "{":
            braces += 1
        elif char == "}" and braces:
            braces -= 1
        elif not braces and char == '"':
            quoted = not quoted
        elif braces or quoted:
            continue
        elif char == "(":
            parens += 1
        elif char == ")" and parens:
            parens -= 1
        elif not parens and char in (",", close):
            parts.append(text[start:pos - 1])
            name, _, value = " ".join(parts).partition("=")
            if not in_key and name.strip().lower() == "doi":
                values.add(_literal(value))
            if char == close:
                return pos, _single(values)
            in_key = False
            parts.clear()
            start = pos
    # An unclosed entry may contain apparent entries in a private note.
    return len(text), ""


def bibtex(text: str) -> list[str]:
    """Read literal, top-level doi fields from braced or parenthesized entries."""
    text = text.removeprefix("\ufeff").replace("\r", "\n")
    rows = []
    pos = 0
    while pos < len(text):
        if text[pos].isspace():
            pos += 1
            continue
        header = _HEADER.match(text, pos)
        if not header:
            # Ignore comment lines and free text, including any embedded @.
            pos = text.find("\n", pos)
            if pos < 0:
                break
            continue
        pos, value = _entry(text, header.end(), "}" if header[2] == "{" else ")")
        if header[1].lower() not in ("comment", "preamble", "string"):
            rows.append(value)
    return rows
