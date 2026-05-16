from __future__ import annotations

import re
from dataclasses import dataclass, field
import idna

from utils import normalize_nfc
from messages import t


@dataclass
class DomainResult:
    is_valid: bool = False
    unicode_form: str = ""
    punycode_form: str = ""
    is_idn: bool = False
    is_nepal_tld: bool = False
    errors: list[str] = field(default_factory=list)


NEPAL_TLD_PUNYCODE = "xn--l2beyk0c"

# FIX: simpler and more correct label rule
_LABEL_RE = re.compile(r"^[A-Za-z0-9-]{1,63}$")


def validate_domain(domain: str) -> DomainResult:
    if not domain:
        return DomainResult(is_valid=False, errors=[t("domain_empty")])

    normalized = normalize_nfc(domain)

    if normalized.startswith(".") or normalized.endswith("."):
        return DomainResult(False, normalized, errors=[t("domain_dot_bounds")])

    if ".." in normalized:
        return DomainResult(False, normalized, errors=[t("domain_consecutive_dots")])

    labels = normalized.split(".")
    if len(labels) < 2:
        return DomainResult(False, normalized, errors=[t("domain_min_labels")])

    unicode_labels = []
    punycode_labels = []
    errors = []
    is_idn = False

    for label in labels:
        if not label:
            errors.append("Empty label detected")
            continue

        try:
            # If already punycode
            if label.lower().startswith("xn--"):
                decoded = idna.decode(label.encode("ascii"), uts46=True)
                unicode_labels.append(decoded)
                punycode_labels.append(label.lower())
                is_idn = True
                continue

            # ASCII label
            if is_ascii_only(label):
                if not _LABEL_RE.match(label):
                    errors.append(f"Malformed ASCII label: {label}")
                unicode_labels.append(label)
                punycode_labels.append(label.lower())
                continue

            # Unicode label → IDNA2008 encode
            encoded = idna.encode(label, uts46=True).decode("ascii")
            decoded = idna.decode(encoded.encode("ascii"), uts46=True)

            unicode_labels.append(decoded)
            punycode_labels.append(encoded)
            is_idn = True

        except idna.IDNAError as exc:
            errors.append(f"IDNA error in label '{label}': {exc}")

    # IMPORTANT FIX: only fail if structural failure OR no valid labels
    if len(unicode_labels) < 2:
        return DomainResult(
            is_valid=False,
            unicode_form=normalized,
            errors=errors or ["Invalid domain structure"],
        )

    unicode_form = ".".join(unicode_labels)
    punycode_form = ".".join(punycode_labels)

    tld_punycode = punycode_labels[-1].lower()

    return DomainResult(
        is_valid=len(errors) == 0,
        unicode_form=unicode_form,
        punycode_form=punycode_form,
        is_idn=is_idn,
        is_nepal_tld=(tld_punycode == NEPAL_TLD_PUNYCODE),
        errors=errors,
    )


def is_ascii_only(label: str) -> bool:
    return all(ord(c) < 128 for c in label)