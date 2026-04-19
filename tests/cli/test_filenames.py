import pytest
from cli.utils.filenames import generate_default_filename, generate_recovery_filename


def test_generate_default_filename_standard():
    result = generate_default_filename(24)
    assert "24words" in result
    assert result.endswith(".md")
    assert "standard" in result


def test_generate_default_filename_card_split():
    result = generate_default_filename(24, "card", {"num_cards": 3})
    assert "24words" in result
    assert "card3" in result


def test_generate_default_filename_shamir():
    result = generate_default_filename(24, "shamir", {"threshold": 3, "total_shares": 5})
    assert "shamir3of5" in result


def test_generate_recovery_filename():
    result = generate_recovery_filename("wallet")
    assert result.endswith("_recovered.md")