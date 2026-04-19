"""End-to-end CLI integration tests via subprocess"""

import subprocess
import sys
import os

# Get the project root directory
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def run_cli(args: list) -> subprocess.CompletedProcess:
    """Run CLI command and return result"""
    return subprocess.run(
        [sys.executable, "-m", "src.main"] + args,
        capture_output=True,
        text=True,
        cwd=PROJECT_ROOT,
        env={**os.environ, "PYTHONPATH": "src"},
    )


def test_list_networks():
    result = run_cli(["--list-networks"])
    assert result.returncode == 0
    assert "bitcoin" in result.stdout.lower()
    assert "ethereum" in result.stdout.lower()


def test_validate_valid_mnemonic():
    mnemonic = "abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon about"
    result = run_cli(["--validate", mnemonic])
    assert result.returncode == 0


def test_generate_12_words_display_only():
    result = run_cli(["--words", "12", "--display-only"])
    assert result.returncode == 0


def test_help():
    result = run_cli(["--help"])
    assert result.returncode == 0
    assert "助记词" in result.stdout or "words" in result.stdout.lower()