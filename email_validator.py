"""
Email validation with full EAI (RFC 6530/6531/6532) and SMTPUTF8 support.

RFC reference for local-part Unicode support:
  - RFC 5321 §4.1.2  : ASCII atext character set
  - RFC 6532 §3.1    : UTF8-atext extends atext with any UTF-8 non-ASCII
                       codepoint EXCEPT those in blocked Unicode categories
  - RFC 5198         : NFC normalization required for Unicode mail

Supported scripts (non-exhaustive):
  Devanagari (Nepali/Hindi), Chinese (CJK), Greek, Arabic, Cyrillic,
  Japanese (Hiragana/Katakana/Kanji), Korean (Hangul), Thai, Hebrew,
  Bengali, Tamil, Telugu, Gujarati, and all other IDNA2008-valid scripts.

Local-part rules (applied to ALL scripts uniformly):
  ALLOW  : Letters (L*), Marks (M*), Numbers (N*), Symbols (S*)
            + ASCII specials: ! # $ % & ' * + / = ? ^ _ ` { | } ~ - .
  BLOCK  : Cc (controls), Cs (surrogates), Cn (unassigned/nonchars),
            Cf (format/invisible chars: ZWSP, BOM, directional marks),
            Z* (spaces and separators), @, bare dots at start/end,
            consecutive dots (..)
"""
from __future__ import annotations

import unicodedata
from dataclasses import dataclass, field

from domain_validator import validate_domain, DomainResult
from utils import normalize_nfc, has_non_ascii
from messages import t

# ASCII atext specials (RFC 5321 §4.1.2)
_ASCII_SPECIALS = frozenset("!#$%&'*+/=?^_`{|}~-.")

# Blocked Unicode general category prefixes (RFC 6532 §3.1)
# Cc=controls, Cs=surrogates, Cn=unassigned, Cf=format/invisible, Z*=separators
_BLOCKED_CATS = frozenset({"Cc", "Cs", "Cn", "Cf", "Zs", "Zl", "Zp"})

# Individual codepoints always blocked
_BLOCKED_CPS = frozenset({0x0040, 0xFFFE, 0xFFFF})


@dataclass
class EmailResult:
    is_valid: bool = False
    original: str = ""
    normalized: str = ""
    local_part: str = ""
    local_script: str = ""
    domain_unicode: str = ""
    domain_punycode: str = ""
    is_eai: bool = False
    smtputf8_required: bool = False
    is_idn_domain: bool = False
    is_nepal_domain: bool = False
    errors: list[str] = field(default_factory=list)
    domain_result: DomainResult | None = None


def validate_email(raw: str) -> EmailResult:
    """
    Validate an email address with full multilingual EAI support.

    Works identically for ASCII, Nepali, Chinese, Greek, Arabic,
    Japanese, Korean, and every other Unicode script.
    """
    result = EmailResult(original=raw)

    stripped = raw.strip()
    if not stripped:
        result.errors.append(t("email_empty"))
        return result

    if "@" not in stripped:
        result.errors.append(t("email_missing_at"))
        return result

    at_pos = stripped.rfind("@")
    local_raw = stripped[:at_pos]
    domain_raw = stripped[at_pos + 1:]

    if not local_raw:
        result.errors.append(t("email_local_empty"))
        return result

    if not domain_raw:
        result.errors.append(t("email_domain_empty"))
        return result

    # NFC normalization (RFC 5198)
    local_nfc = normalize_nfc(local_raw)
    domain_nfc = normalize_nfc(domain_raw)
    result.local_part = local_nfc

    # Local-part validation
    local_errors = _validate_local_part(local_nfc)
    if local_errors:
        result.errors.extend(local_errors)
        return result

    # Domain validation (IDNA2008)
    domain_result = validate_domain(domain_nfc)
    result.domain_result = domain_result
    if not domain_result.is_valid:
        result.errors.extend(domain_result.errors)
        return result

    is_eai = has_non_ascii(local_nfc)
    smtputf8_required = is_eai or domain_result.is_idn

    result.is_valid = True
    result.normalized = f"{local_nfc}@{domain_result.unicode_form}"
    result.local_script = _detect_script(local_nfc)
    result.domain_unicode = domain_result.unicode_form
    result.domain_punycode = domain_result.punycode_form
    result.is_eai = is_eai
    result.smtputf8_required = smtputf8_required
    result.is_idn_domain = domain_result.is_idn
    result.is_nepal_domain = domain_result.is_nepal_tld
    return result


def _validate_local_part(local: str) -> list[str]:
    """
    Structural + per-character validation for the local-part.
    Rules are identical for every script: ASCII, Devanagari, CJK, Arabic, etc.
    """
    errors: list[str] = []

    if not local:
        errors.append(t("local_empty"))
        return errors

    if len(local) > 64:
        errors.append(t("local_too_long", length=len(local)))

    if local.startswith("."):
        errors.append(t("local_start_dot"))

    if local.endswith("."):
        errors.append(t("local_end_dot"))

    if ".." in local:
        errors.append(t("local_consec_dots"))

    # Per-character check
    invalid: list[str] = []
    for ch in local:
        if not _is_allowed(ch):
            invalid.append(ch)

    if invalid:
        seen: dict[str, None] = {}
        for c in invalid:
            seen[c] = None
        samples = list(seen.keys())[:5]
        display = ", ".join(f"'{c}' (U+{ord(c):04X})" for c in samples)
        errors.append(t("local_invalid_chars", display=display))

    # Reject purely numeric local-parts (policy): must include at least one letter or symbol
    # This is a project-specific rule — RFCs allow numeric-only, but user requested treating
    # `12@gmail.com` as invalid.
    if local.isdigit():
        errors.append(t("local_all_digits"))

    return errors


def _is_allowed(ch: str) -> bool:
    """
    True if ch is allowed in an email local-part (RFC 5321 + RFC 6532).

    ASCII : alphanumeric or in _ASCII_SPECIALS
    Unicode: any codepoint whose general category is NOT in _BLOCKED_CATS
             and whose codepoint is NOT in _BLOCKED_CPS
    """
    cp = ord(ch)

    # ASCII range
    if cp < 128:
        return ch.isalnum() or ch in _ASCII_SPECIALS

    # Non-ASCII
    if cp in _BLOCKED_CPS:
        return False

    cat = unicodedata.category(ch)
    return cat[:2] not in _BLOCKED_CATS and cat[0] != "Z"


# Script detection (informational display only)
_SCRIPT_RANGES: list[tuple[int, int, str]] = [
    (0x0900, 0x097F, "Devanagari"),
    (0x0980, 0x09FF, "Bengali"),
    (0x0A00, 0x0A7F, "Gurmukhi"),
    (0x0A80, 0x0AFF, "Gujarati"),
    (0x0B00, 0x0B7F, "Oriya"),
    (0x0B80, 0x0BFF, "Tamil"),
    (0x0C00, 0x0C7F, "Telugu"),
    (0x0C80, 0x0CFF, "Kannada"),
    (0x0D00, 0x0D7F, "Malayalam"),
    (0x0E00, 0x0E7F, "Thai"),
    (0x0F00, 0x0FFF, "Tibetan"),
    (0x1000, 0x109F, "Myanmar"),
    (0x10A0, 0x10FF, "Georgian"),
    (0x0370, 0x03FF, "Greek"),
    (0x0400, 0x04FF, "Cyrillic"),
    (0x0590, 0x05FF, "Hebrew"),
    (0x0600, 0x06FF, "Arabic"),
    (0x3040, 0x309F, "Hiragana"),
    (0x30A0, 0x30FF, "Katakana"),
    (0x4E00, 0x9FFF, "Chinese (CJK)"),
    (0xAC00, 0xD7AF, "Korean (Hangul)"),
    (0x0080, 0x024F, "Latin Extended"),
]


def _detect_script(local: str) -> str:
    counts: dict[str, int] = {}
    for ch in local:
        if ord(ch) < 128:
            continue
        script = "Unicode"
        cp = ord(ch)
        for start, end, name in _SCRIPT_RANGES:
            if start <= cp <= end:
                script = name
                break
        counts[script] = counts.get(script, 0) + 1
    if not counts:
        return "ASCII"
    return max(counts, key=lambda k: counts[k])