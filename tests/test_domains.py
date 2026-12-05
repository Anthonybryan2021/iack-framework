import pytest

from iack.domains import DISPLAY_NAMES, PILLARS, normalize_domain


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("Integrity", "integrity"),
        ("CONFIDENTIALITY", "confidentiality"),
        ("  Key Management ", "key_management"),
        ("key-management", "key_management"),
        ("key_management", "key_management"),
        ("asset_management", "asset_management"),
        ("", ""),
        (None, ""),
        (42, ""),
    ],
)
def test_normalize_domain(raw, expected):
    assert normalize_domain(raw) == expected


def test_every_pillar_has_a_display_name():
    assert set(PILLARS) == set(DISPLAY_NAMES)
    assert all(normalize_domain(name) == key for key, name in DISPLAY_NAMES.items())
