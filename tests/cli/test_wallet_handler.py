import pytest
from src.cli.handlers.wallet import WalletGenerator


def test_wallet_generator_init():
    wg = WalletGenerator()
    assert wg.validator is not None
    assert wg.formatter is not None
    assert wg.wordlist_manager is not None