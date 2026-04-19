import pytest
from src.cli.handlers.card_split import (
    _build_card_from_words,
    _build_card_from_display_format,
)


def test_build_card_from_words_creates_correct_masked_positions():
    """Test that _build_card_from_words correctly applies staggered dispersion formula"""
    # 6 words, 3 cards → card 1 (index 0) masks positions where i % 3 == 0
    card = _build_card_from_words("w1 w2 w3 w4 w5 w6", 3, 0)
    assert card.card_id == 1
    assert card.total_cards == 3
    assert card.masked_positions == [0, 3]  # i % 3 == 0


def test_build_card_from_display_format_detects_xxxx():
    """Test that XXXX placeholders are correctly detected"""
    card = _build_card_from_display_format("w1 XXXX w3 XXXX w5", 3, 0)
    assert card.words == ["w1", "XXXX", "w3", "XXXX", "w5"]
    assert card.masked_positions == [1, 3]
