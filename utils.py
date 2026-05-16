"""
Shared utilities: Unicode normalization and character classification helpers.
"""
import unicodedata


def normalize_nfc(text: str) -> str:
    """Normalize a string to Unicode NFC form (canonical decomposition + canonical composition)."""
    return unicodedata.normalize("NFC", text)


def has_non_ascii(text: str) -> bool:
    """Return True if the string contains any non-ASCII codepoint."""
    return any(ord(c) > 127 for c in text)


def is_ascii_only(text: str) -> bool:
    return not has_non_ascii(text)


def safe_encode(text: str) -> str:
    """Return text as-is (UTF-8 safe); used for display clarity."""
    return text
