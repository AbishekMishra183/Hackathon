"""
Simple localization scaffolding and English message catalog.
Add more languages by extending the `MESSAGES` dict.
"""
from typing import Any

MESSAGES = {
    "en": {
        # domain_validator messages
        "domain_empty": "Domain is empty.",
        "domain_dot_bounds": "Domain must not start or end with a dot.",
        "domain_consecutive_dots": "Domain contains consecutive dots, which is not allowed.",
        "domain_min_labels": "Domain must have at least two labels (e.g. example.com).",
        "domain_empty_label": "Empty label detected (consecutive or boundary dots).",
        "invalid_punycode_label": "Invalid Punycode label '{label}': {exc}",
        "label_malformed": "Label '{label}' contains invalid characters or is malformed.",
        "label_invalid_codepoint": "Label '{label}' contains an invalid codepoint: {exc}",
        "label_invalid_context": "Label '{label}' has invalid codepoint context: {exc}",
        "label_idna_failed": "Label '{label}' failed IDNA2008 encoding: {exc}",

        # email_validator messages
        "email_empty": "Input is empty.",
        "email_missing_at": "Missing '@' — not a valid email address.",
        "email_local_empty": "Local-part (before '@') is empty.",
        "email_domain_empty": "Domain (after '@') is empty.",
        "local_too_long": "Local-part exceeds 64 characters (RFC 5321 limit). Got {length}.",
        "local_start_dot": "Local-part must not start with a dot.",
        "local_end_dot": "Local-part must not end with a dot.",
        "local_consec_dots": "Local-part must not contain consecutive dots (..).",
        "local_empty": "Local-part is empty.",
        "local_invalid_chars": "Local-part contains invalid character(s): {display}. Control characters, invisible/format characters, and spaces are not permitted.",
        "local_all_digits": "Local-part must include at least one letter or symbol; purely numeric local-parts are not accepted.",
    }
}


def t(key: str, lang: str = "en", **kwargs: Any) -> str:
    """Translate a message key into the requested language (defaults to English).

    Falls back to the key itself if no message is found.
    """
    catalog = MESSAGES.get(lang, MESSAGES["en"]) if lang else MESSAGES["en"]
    template = catalog.get(key) or MESSAGES["en"].get(key) or key
    try:
        return template.format(**kwargs)
    except Exception:
        return template
