from __future__ import annotations

import re
import unicodedata


HEADER_RE = re.compile(
    r"Documento firmado electronicamente\..*?https://sede\.leganes\.org/csv",
    re.IGNORECASE | re.DOTALL,
)


def strip_accents(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value)
    return "".join(ch for ch in normalized if not unicodedata.combining(ch))


def normalize_for_match(value: str) -> str:
    value = strip_accents(value)
    value = value.replace("\u2013", "-").replace("\u2014", "-").replace("\u2212", "-")
    value = HEADER_RE.sub(" ", value)
    value = re.sub(r"\s+", " ", value)
    return value.lower().strip()


def clean_page_text(value: str) -> str:
    value = value.replace("\xa0", " ")
    value = strip_accents(value)
    value = value.replace("\u2013", "-").replace("\u2014", "-").replace("\u2212", "-")
    value = HEADER_RE.sub("", value)
    value = re.sub(r"[ \t]+\n", "\n", value)
    value = re.sub(r"\n{3,}", "\n\n", value)
    return value.strip()


def compact(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()
