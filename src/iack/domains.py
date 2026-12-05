# Copyright 2026 Félix Antonio Cepeda
# SPDX-License-Identifier: Apache-2.0

"""Shared helpers for IACK pillar (domain) names."""

PILLARS = ("integrity", "authenticity", "confidentiality", "key_management")

DISPLAY_NAMES = {
    "integrity": "Integrity",
    "authenticity": "Authenticity",
    "confidentiality": "Confidentiality",
    "key_management": "Key Management",
}


def normalize_domain(value: object) -> str:
    """Return a canonical lowercase snake_case key for a domain name.

    "Key Management", "key-management" and "key_management" all become
    "key_management". Values that are not strings become an empty string.
    """
    if not isinstance(value, str):
        return ""
    return "_".join(value.replace("-", " ").replace("_", " ").split()).lower()
