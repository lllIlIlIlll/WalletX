import pytest
from utils.wordlists import WordlistManager


def test_wordlist_manager_singleton():
    """Test that multiple instantiations share the same wordlist data"""
    wm1 = WordlistManager()
    wm2 = WordlistManager()

    # Both should share the same underlying wordlist
    assert wm1._english_wordlist is wm2._english_wordlist
    assert wm1._english_wordlist is WordlistManager._english_wordlist
    # Verify it's the correct wordlist
    assert len(wm1._english_wordlist) == 2048
    assert wm1._english_wordlist[0] == "abandon"