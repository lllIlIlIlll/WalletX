# split-main-py Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Split the 1791-line `main.py` into modular `cli/` directory with independent handlers, fix card recovery bug, and optimize WordlistManager with singleton pattern.

**Architecture:** CLI layer (`cli/`) separated from core algorithms (`core/`), with clear one-way dependency: CLI → core. Main.py becomes a thin wrapper.

**Tech Stack:** Python 3.8+, pytest, subprocess for integration tests

---

## File Map

### New Files to Create

| File | Responsibility |
|------|----------------|
| `src/cli/__init__.py` | Package init |
| `src/cli/main.py` | CLI entry: parse_args() + routing to handlers (~20 lines) |
| `src/cli/parser.py` | `create_argument_parser()` migrated from main.py |
| `src/cli/interactive.py` | `interactive_mode()` + `prompt_missing_params()` migrated |
| `src/cli/utils/__init__.py` | Utils package init |
| `src/cli/utils/filenames.py` | `generate_default_filename()` + `generate_recovery_filename()` migrated |
| `src/cli/templates/__init__.py` | Templates package init |
| `src/cli/templates/wallet.md` | Wallet output template strings |
| `src/cli/templates/card_split.md` | Card split output template strings |
| `src/cli/templates/shamir.md` | Shamir share output template strings |
| `src/cli/handlers/__init__.py` | Handlers package init |
| `src/cli/handlers/wallet.py` | `WalletGenerator` class migrated |
| `src/cli/handlers/card_split.py` | `handle_card_split_mode()` + `handle_card_recovery()` (with bug fix) |
| `src/cli/handlers/shamir.py` | `handle_shamir_split_mode()` + `handle_shamir_recovery()` + `_smart_recovery_from_mnemonics()` |
| `tests/cli/__init__.py` | Test package init |
| `tests/cli/test_wallet_handler.py` | Unit tests for WalletGenerator |
| `tests/cli/test_card_split_handler.py` | Unit tests for card split handlers |
| `tests/cli/test_shamir_handler.py` | Unit tests for shamir handlers |
| `tests/cli/test_filenames.py` | Unit tests for filename helpers |
| `tests/cli/test_wordlist_singleton.py` | Singleton behavior test |
| `tests/integration/__init__.py` | Integration test package init |
| `tests/integration/test_cli_e2e.py` | End-to-end CLI subprocess tests |

### Files to Modify

| File | Change |
|------|--------|
| `src/core/__init__.py` | Remove `EMVCGenerator` from `__all__` |
| `src/utils/wordlists.py` | Implement singleton pattern for `WordlistManager` |
| `src/main.py` | Replace content with thin wrapper: `from cli.main import run; run()` |

---

## Task 1: Setup - Directory Structure

**Files:**
- Create: `src/cli/__init__.py`
- Create: `src/cli/utils/__init__.py`
- Create: `src/cli/templates/__init__.py`
- Create: `src/cli/handlers/__init__.py`
- Create: `tests/cli/__init__.py`
- Create: `tests/integration/__init__.py`

- [ ] **Step 1: Create all `__init__.py` files**

Create each file as an empty file (packages):

```bash
touch src/cli/__init__.py src/cli/utils/__init__.py src/cli/templates/__init__.py src/cli/handlers/__init__.py tests/cli/__init__.py tests/integration/__init__.py
```

- [ ] **Step 2: Commit**

```bash
git add src/cli/ tests/ && git commit -m "feat(cli): scaffold cli/ directory structure"
```

---

## Task 2: Update core/__init__.py - Remove EMVCGenerator Export

**Files:**
- Modify: `src/core/__init__.py`

- [ ] **Step 1: Edit src/core/__init__.py**

Remove `EMVCGenerator` from the import and `__all__` list:

```python
# Before:
from .verification import EMVCGenerator
__all__ = [
    "EntropyGenerator",
    "MnemonicGenerator",
    "SeedGenerator",
    "KeyDerivation",
    "ShamirSecretSharing",
    "CardSplitter",
    "EMVCGenerator",  # remove this
]

# After:
# Remove the EMVCGenerator import line entirely
__all__ = [
    "EntropyGenerator",
    "MnemonicGenerator",
    "SeedGenerator",
    "KeyDerivation",
    "ShamirSecretSharing",
    "CardSplitter",
]
```

- [ ] **Step 2: Commit**

```bash
git add src/core/__init__.py && git commit -m "refactor(core): remove EMVCGenerator from public exports"
```

---

## Task 3: cli/parser.py - Migrate create_argument_parser

**Files:**
- Create: `src/cli/parser.py`
- Read: `src/main.py:830-936`

- [ ] **Step 1: Create src/cli/parser.py**

Copy the entire `create_argument_parser()` function (lines 830-936 of main.py) into a new file:

```python
#!/usr/bin/env python3
"""CLI argument parser for WalletX"""

import argparse


def create_argument_parser() -> argparse.ArgumentParser:
    """创建命令行参数解析器"""
    parser = argparse.ArgumentParser(
        description="Web3钱包助记词生成器（英文版）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法:
  python main.py --words 24 --output dist/wallet.md
  python main.py --words 12 --networks bitcoin ethereum --addresses 10
  python main.py --split card --card-num 3 --output dist/secure_wallet.md
  python main.py --split shamir --shamir-threshold 3 --shamir-total 5
  python main.py --display-only  # 仅显示，不保存文件
  python main.py --mnemonic "word1 word2 ... word24" --display-only
  python main.py --shamir-recover
        """,
    )
    # ... rest of function unchanged from main.py lines 850-933
```

(Exact content should match lines 830-936 from main.py, just the function definition and its body)

- [ ] **Step 2: Verify it compiles**

```bash
python -c "from cli.parser import create_argument_parser; print('OK')"
```

- [ ] **Step 3: Commit**

```bash
git add src/cli/parser.py && git commit -m "feat(cli): migrate create_argument_parser to cli/parser.py"
```

---

## Task 4: cli/utils/filenames.py - Migrate Filename Helpers

**Files:**
- Create: `src/cli/utils/filenames.py`
- Read: `src/main.py:35-124`

- [ ] **Step 1: Create src/cli/utils/filenames.py**

Copy both functions from main.py:

```python
#!/usr/bin/env python3
"""Filename generation helpers for WalletX CLI output files"""

import os
import random
from datetime import datetime
from typing import Dict, Optional


def generate_default_filename(word_count: int, split_mode: Optional[str] = None, split_params: Optional[Dict] = None) -> str:
    """生成默认文件名：助记词数量_分片方式_时分秒+唯一4位随机数.md"""
    current_time = datetime.now()
    time_str = current_time.strftime("%H%M%S")
    random_num = random.randint(1000, 9999)
    filename_parts = [f"{word_count}words"]

    if split_mode == "card":
        num_cards = split_params.get("num_cards", 3) if split_params else 3
        filename_parts.append(f"card{num_cards}")
    elif split_mode == "shamir":
        threshold = split_params.get("threshold", 3) if split_params else 3
        total_shares = split_params.get("total_shares", 5) if split_params else 5
        filename_parts.append(f"shamir{threshold}of{total_shares}")
    else:
        filename_parts.append("standard")

    filename_parts.append(f"{time_str}{random_num}")
    filename = "_".join(filename_parts) + ".md"
    return os.path.join("dist", filename)


def generate_recovery_filename(recovery_type: str = "wallet", original_info: Optional[Dict] = None) -> str:
    """生成恢复文件名：*_recovered.md"""
    current_time = datetime.now()
    time_str = current_time.strftime("%H%M%S")
    random_num = random.randint(1000, 9999)

    if original_info:
        word_count = original_info.get("word_count", 24)
        split_mode = original_info.get("split_mode", "standard")
        split_params = original_info.get("split_params", {})
        filename_parts = [f"{word_count}words"]
        if split_mode == "card":
            num_cards = split_params.get("num_cards", 3)
            filename_parts.append(f"card{num_cards}")
        elif split_mode == "shamir":
            threshold = split_params.get("threshold", 3)
            total_shares = split_params.get("total_shares", 5)
            filename_parts.append(f"shamir{threshold}of{total_shares}")
        else:
            filename_parts.append("standard")
        filename_parts.extend([f"{time_str}{random_num}", "recovered"])
    else:
        filename_parts = [f"{recovery_type}_recovery", f"{time_str}{random_num}", "recovered"]

    filename = "_".join(filename_parts) + ".md"
    return os.path.join("dist", filename)
```

- [ ] **Step 2: Verify it compiles**

```bash
python -c "from cli.utils.filenames import generate_default_filename, generate_recovery_filename; print('OK')"
```

- [ ] **Step 3: Write a basic test**

```python
# tests/cli/test_filenames.py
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
```

- [ ] **Step 4: Run tests**

```bash
pytest tests/cli/test_filenames.py -v
```

- [ ] **Step 5: Commit**

```bash
git add src/cli/utils/filenames.py tests/cli/test_filenames.py
git commit -m "feat(cli): migrate filename helpers to cli/utils/filenames.py"
```

---

## Task 5: cli/interactive.py - Migrate interactive_mode and prompt_missing_params

**Files:**
- Create: `src/cli/interactive.py`
- Read: `src/main.py:126-289` (prompt_missing_params), `src/main.py:940-1096` (interactive_mode)

- [ ] **Step 1: Create src/cli/interactive.py**

Copy both functions from main.py. The file should contain:
- `prompt_missing_params()` (lines 126-289)
- `interactive_mode()` (lines 940-1096)

Update imports to use relative imports within cli package:
```python
from ..core.derivation import KeyDerivation  # instead of from core.derivation
```

(Exact content from main.py lines 126-289 and 940-1096)

- [ ] **Step 2: Verify it compiles**

```bash
python -c "from cli.interactive import interactive_mode, prompt_missing_params; print('OK')"
```

- [ ] **Step 3: Commit**

```bash
git add src/cli/interactive.py && git commit -m "feat(cli): migrate interactive_mode and prompt_missing_params to cli/interactive.py"
```

---

## Task 6: cli/handlers/wallet.py - Migrate WalletGenerator

**Files:**
- Create: `src/cli/handlers/wallet.py`
- Read: `src/main.py:291-828` (WalletGenerator class)

- [ ] **Step 1: Create src/cli/handlers/wallet.py**

Copy the entire `WalletGenerator` class (lines 291-828) from main.py.

Update imports to use relative imports:
```python
from ...core.derivation import KeyDerivation        # instead of from src.core.derivation
from ...core.mnemonic import MnemonicGenerator     # instead of from src.core.mnemonic
from ...core.seed import SeedGenerator             # instead of from src.core.seed
from ...utils.output import OutputFormatter        # instead of from src.utils.output
from ...utils.validation import MnemonicValidator  # instead of from src.utils.validation
from ...utils.wordlists import WordlistManager    # instead of from src.utils.wordlists
```

(Exact content from main.py lines 291-828)

- [ ] **Step 2: Verify it compiles**

```bash
python -c "from cli.handlers.wallet import WalletGenerator; print('OK')"
```

- [ ] **Step 3: Write a simple smoke test**

```python
# tests/cli/test_wallet_handler.py
import pytest
from cli.handlers.wallet import WalletGenerator


def test_wallet_generator_init():
    wg = WalletGenerator()
    assert wg.validator is not None
    assert wg.formatter is not None
    assert wg.wordlist_manager is not None
```

- [ ] **Step 4: Run test**

```bash
pytest tests/cli/test_wallet_handler.py -v
```

- [ ] **Step 5: Commit**

```bash
git add src/cli/handlers/wallet.py tests/cli/test_wallet_handler.py
git commit -m "feat(cli): migrate WalletGenerator to cli/handlers/wallet.py"
```

---

## Task 7: cli/handlers/card_split.py - Migrate card split handlers with bug fix

**Files:**
- Create: `src/cli/handlers/card_split.py`
- Read: `src/main.py:1098-1250` (handle_card_split_mode + handle_card_recovery)

- [ ] **Step 1: Create src/cli/handlers/card_split.py**

Copy `handle_card_split_mode` and `handle_card_recovery` from main.py.

**CRITICAL - Fix the bug**: In the original `handle_card_recovery`, the `cards` list is never populated because each branch returns early before appending.

Apply this fix to the `handle_card_recovery` function:

```python
def handle_card_recovery(args):
    """Handle card recovery from user input"""
    from ...core.card_split import CardSplitter, CardSplit

    print("\n=== 卡片分割恢复模式 ===")
    cards = []

    if args.card_files:
        print(f"从文件读取卡片: {len(args.card_files)} 个文件")
        for file_path in args.card_files:
            if not os.path.exists(file_path):
                print(f"错误: 文件不存在 - {file_path}")
                return
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                # Parse card from markdown content
                # Expected format: "Card N: word1 XXXX word3 ..."
                card = _parse_card_from_content(content)
                cards.append(card)
                print(f"✓ 已读取卡片文件 {file_path}")
            except Exception as e:
                print(f"错误: 无法读取卡片 {file_path} - {e}")
                return

    elif args.card_words:
        print(f"使用提供的卡片助记词: {len(args.card_words)} 张卡片")
        total_cards = len(args.card_words)
        for i, card_words in enumerate(args.card_words):
            try:
                card = _build_card_from_words(card_words, total_cards, i)
                cards.append(card)
                print(f"✓ 已处理卡片 {i+1}")
            except Exception as e:
                print(f"错误: 卡片 {i+1} 无效 - {e}")
                return

    else:
        # Interactive input
        print("交互式卡片输入模式")
        total_cards = int(input("请输入总卡片数: ") or "3")
        for i in range(total_cards):
            card_content = input(f"卡片 {i+1}: ").strip()
            if not card_content:
                print(f"错误: 卡片 {i+1} 内容为空")
                return
            try:
                card = _build_card_from_display_format(card_content, total_cards, i)
                cards.append(card)
                print(f"✓ 卡片 {i+1} 有效")
            except Exception as e:
                print(f"错误: 卡片 {i+1} 格式错误 - {e}")
                return

    # Execute recovery
    if not cards:
        print("错误: 没有有效的卡片数据")
        return

    try:
        splitter = CardSplitter()
        print(f"\n正在恢复原始助记词...")
        print(f"使用卡片数: {len(cards)}")
        recovered_mnemonic = splitter.reconstruct_mnemonic(cards)
        print("\n=== 恢复成功! ===")
        print(f"原始助记词: {recovered_mnemonic}")
        print(f"助记词长度: {len(recovered_mnemonic.split())} 词")
        return recovered_mnemonic
    except Exception as e:
        print(f"恢复失败: {e}")
        return None


def _parse_card_from_content(content: str) -> CardSplit:
    """Parse CardSplit from markdown file content"""
    from ...core.card_split import CardSplit
    import re

    # Expected format: "Card N: word1 XXXX word3 ..." in content
    match = re.search(r'Card\s+(\d+):\s+(.*?)(?:\n|$)', content, re.IGNORECASE)
    if not match:
        raise ValueError("无法解析卡片格式")

    card_id = int(match.group(1))
    card_text = match.group(2)

    words = card_text.split()
    masked_positions = [i for i, w in enumerate(words) if w == "XXXX"]

    return CardSplit(
        card_id=card_id,
        words=words,
        masked_positions=masked_positions,
        total_cards=0,  # Will be fixed from first card
        verification_code="",
        metadata={}
    )


def _build_card_from_words(words_str: str, total_cards: int, card_index: int) -> CardSplit:
    """Build CardSplit from raw words string (non-display format)"""
    from ...core.card_split import CardSplit

    words = words_str.split()
    # For recovery from words, we need to reconstruct masked positions
    # Use the staggered dispersion formula: i % total_cards == card_id - 1
    card_id = card_index + 1
    word_count = len(words)
    masked_positions = [i for i in range(word_count) if i % total_cards == card_id - 1]

    return CardSplit(
        card_id=card_id,
        words=words,
        masked_positions=masked_positions,
        total_cards=total_cards,
        verification_code="",
        metadata={}
    )


def _build_card_from_display_format(display_str: str, total_cards: int, card_index: int) -> CardSplit:
    """Build CardSplit from display format (with XXXX placeholders)"""
    from ...core.card_split import CardSplit

    words = display_str.split()
    masked_positions = [i for i, w in enumerate(words) if w == "XXXX"]
    card_id = card_index + 1

    return CardSplit(
        card_id=card_id,
        words=words,
        masked_positions=masked_positions,
        total_cards=total_cards,
        verification_code="",
        metadata={}
    )
```

Also copy `handle_card_split_mode` from main.py lines 1098-1124 unchanged (just update imports).

- [ ] **Step 2: Verify it compiles**

```bash
python -c "from cli.handlers.card_split import handle_card_split_mode, handle_card_recovery; print('OK')"
```

- [ ] **Step 3: Write a test for the bug fix**

```python
# tests/cli/test_card_split_handler.py
import pytest
from cli.handlers.card_split import (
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
```

- [ ] **Step 4: Run tests**

```bash
pytest tests/cli/test_card_split_handler.py -v
```

- [ ] **Step 5: Commit**

```bash
git add src/cli/handlers/card_split.py tests/cli/test_card_split_handler.py
git commit -m "feat(cli): migrate card split handlers and fix cards list bug"
```

---

## Task 8: cli/handlers/shamir.py - Migrate shamir handlers

**Files:**
- Create: `src/cli/handlers/shamir.py`
- Read: `src/main.py:1253-1606` (handle_shamir_split_mode, _smart_recovery_from_mnemonics, handle_shamir_recovery)

- [ ] **Step 1: Create src/cli/handlers/shamir.py**

Copy these functions from main.py with updated imports:
- `handle_shamir_split_mode` (lines 1253-1364)
- `_smart_recovery_from_mnemonics` (lines 1367-1490)
- `handle_shamir_recovery` (lines 1492-1606)

Update imports to use relative imports:
```python
from ...core.shamir import ShamirSecretSharing
from ...core.mnemonic import MnemonicGenerator
```

- [ ] **Step 2: Verify it compiles**

```bash
python -c "from cli.handlers.shamir import handle_shamir_split_mode, handle_shamir_recovery, _smart_recovery_from_mnemonics; print('OK')"
```

- [ ] **Step 3: Write a basic test**

```python
# tests/cli/test_shamir_handler.py
import pytest
from cli.handlers.shamir import _smart_recovery_from_mnemonics
# Only test _smart_recovery_from_mnemonics since it has testable pure logic
```

- [ ] **Step 4: Run tests**

```bash
pytest tests/cli/test_shamir_handler.py -v
```

- [ ] **Step 5: Commit**

```bash
git add src/cli/handlers/shamir.py tests/cli/test_shamir_handler.py
git commit -m "feat(cli): migrate shamir handlers to cli/handlers/shamir.py"
```

---

## Task 9: cli/main.py - CLI Entry Point

**Files:**
- Create: `src/cli/main.py`
- Read: `src/main.py:1609-1791` (main function to understand routing)

- [ ] **Step 1: Create src/cli/main.py**

This should be a simplified version of the `main()` function that routes to the appropriate handler:

```python
#!/usr/bin/env python3
"""WalletX CLI entry point"""

import sys
from cli.parser import create_argument_parser
from cli.interactive import interactive_mode, prompt_missing_params
from cli.handlers.wallet import WalletGenerator
from cli.handlers.card_split import handle_card_recovery
from cli.handlers.shamir import handle_shamir_recovery
from cli.utils.filenames import generate_default_filename


def run():
    """Main CLI entry point"""
    parser = create_argument_parser()
    args = parser.parse_args()

    # Handle special options
    if args.list_networks:
        from ..core.derivation import KeyDerivation
        kd = KeyDerivation(b"\x00" * 64)
        print("支持的网络:")
        for network in kd.get_supported_networks():
            print(f"  - {network}")
        return

    if args.shamir_recover:
        handle_shamir_recovery(args)
        return

    if args.card_recover:
        handle_card_recovery(args)
        return

    if args.validate:
        from ..core.mnemonic import MnemonicGenerator
        from ..utils.validation import MnemonicValidator
        validator = MnemonicValidator()
        mnemonic_gen = MnemonicGenerator()
        print(f"🔍 验证助记词：{args.validate[:50]}...")
        result = validator.comprehensive_validate(args.validate)
        print(f"基础验证结果: {'✅ 有效' if result['is_valid'] else '❌ 无效'}")
        # ... rest of validation logic from main.py lines 1640-1694
        return

    try:
        generator = WalletGenerator()

        if args.interactive:
            params = interactive_mode()
            output_file = params.pop("output_file")
            display_only = params.pop("display_only", False)
            wallet_info = generator.generate_wallet(**params)
        else:
            need_prompt = (args.words == 24 and not args.split) or (not args.output and not args.display_only)

            if need_prompt:
                params = prompt_missing_params(args)
                wallet_info = generator.generate_wallet(
                    word_count=params["word_count"],
                    passphrase=params["passphrase"],
                    networks=params["networks"],
                    address_count=params["address_count"],
                    split_mode=params["split_mode"],
                    split_params=params["split_params"],
                    mnemonic=params.get("mnemonic"),
                )
                output_file = params["output_file"]
                display_only = params["display_only"]
            else:
                display_only = args.display_only
                split_params = {}
                if args.split == "card":
                    split_params = {"num_cards": args.card_num}
                elif args.split == "shamir":
                    split_params = {"threshold": args.shamir_threshold, "total_shares": args.shamir_total}

                wallet_info = generator.generate_wallet(
                    word_count=args.words,
                    passphrase=args.passphrase,
                    networks=args.networks,
                    address_count=args.addresses,
                    split_mode=args.split,
                    split_params=split_params,
                    mnemonic=args.mnemonic,
                )
                output_file = args.output
                if not output_file:
                    output_file = generate_default_filename(args.words, args.split, split_params)
                    print(f"📁 自动生成文件名: {output_file}")

        if display_only:
            generator._display_wallet_info_only(wallet_info)
            print("\n🎉 钱包生成完成!")
        else:
            generator.save_output(wallet_info, output_file)
            print("\n🎉 钱包生成完成!")

        print("\n⚠️  安全提示:")
        print("- 请安全保存生成的助记词信息")

    except Exception as e:
        print(f"❌ 错误: {str(e)}")
        sys.exit(1)
```

(Exact content should match the routing logic from main.py lines 1609-1791, adapted to use the new handler imports)

- [ ] **Step 2: Verify it compiles**

```bash
python -c "from cli.main import run; print('OK')"
```

- [ ] **Step 3: Test basic invocation**

```bash
python -m cli.main --list-networks
```

- [ ] **Step 4: Commit**

```bash
git add src/cli/main.py && git commit -m "feat(cli): create cli/main.py as entry point"
```

---

## Task 10: src/main.py - Replace with Thin Wrapper

**Files:**
- Modify: `src/main.py`

- [ ] **Step 1: Replace src/main.py content**

```python
#!/usr/bin/env python3
"""WalletX main entry point - thin wrapper"""

from cli.main import run

if __name__ == "__main__":
    run()
```

- [ ] **Step 2: Test it still works**

```bash
python src/main.py --list-networks
python -m src.main --list-networks
```

- [ ] **Step 3: Commit**

```bash
git add src/main.py && git commit -m "refactor(main): replace with thin wrapper importing cli.main"
```

---

## Task 11: utils/wordlists.py - Implement Singleton

**Files:**
- Modify: `src/utils/wordlists.py`

- [ ] **Step 1: Edit src/utils/wordlists.py - Add singleton pattern**

Find the `WordlistManager.__init__` method and modify it:

```python
class WordlistManager:
    _instance = None
    _english_wordlist = None

    def __init__(self):
        """初始化词汇表管理器"""
        if WordlistManager._english_wordlist is None:
            WordlistManager._english_wordlist = self._load_english_wordlist()
        # Share the same wordlist with existing instance
        self._english_wordlist = WordlistManager._english_wordlist
```

Also add to class level:
```python
    # Class-level shared state
    _instance = None
    _english_wordlist = None
```

And modify `_load_english_wordlist` to be called only once:
```python
    def _load_english_wordlist(self) -> List[str]:
        """从官方BIP-39英语词表文件加载词汇表"""
        if WordlistManager._english_wordlist is not None:
            return WordlistManager._english_wordlist
        # ... rest of loading logic ...
```

- [ ] **Step 2: Write singleton test**

```python
# tests/cli/test_wordlist_singleton.py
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
```

- [ ] **Step 3: Run test**

```bash
pytest tests/cli/test_wordlist_singleton.py -v
```

- [ ] **Step 4: Commit**

```bash
git add src/utils/wordlists.py tests/cli/test_wordlist_singleton.py
git commit -m "feat(wordlists): implement singleton pattern for WordlistManager"
```

---

## Task 12: Integration Tests

**Files:**
- Create: `tests/integration/test_cli_e2e.py`

- [ ] **Step 1: Create tests/integration/test_cli_e2e.py**

```python
"""End-to-end CLI integration tests via subprocess"""

import subprocess
import sys


def run_cli(args: list) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "src.main"] + args,
        capture_output=True,
        text=True,
        cwd=str(__file__).replace("tests/integration/test_cli_e2e.py", ""),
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
```

- [ ] **Step 2: Run integration tests**

```bash
pytest tests/integration/test_cli_e2e.py -v
```

- [ ] **Step 3: Commit**

```bash
git add tests/integration/test_cli_e2e.py && git commit -m "test: add e2e CLI integration tests"
```

---

## Task 13: Final Verification

- [ ] **Step 1: Run full test suite**

```bash
make test  # or: pytest tests/ -v
```

- [ ] **Step 2: Verify all CLI commands work**

```bash
python src/main.py --help
python src/main.py --list-networks
python src/main.py --words 12 --display-only
python src/main.py --validate "abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon about"
```

- [ ] **Step 3: Verify specs coverage**

Review each spec file in `openspec/changes/split-main-py/specs/` and confirm the implementation satisfies all requirements.

---

## Dependency Order

```
1 (Setup) → 2 (core/__init__.py) → 3 (parser) → 4 (filenames) → 5 (interactive)
                                                                    ↓
5 → 6 (WalletGenerator) ← 4
        ↓
7 (card_split handlers + bug fix)
        ↓
8 (shamir handlers)
        ↓
9 (cli/main.py)
        ↓
10 (main.py wrapper)
        ↓
11 (WordlistManager singleton)
        ↓
12 (integration tests)
        ↓
13 (final verification)
```

Tasks 4 and 5 can run in parallel (both only depend on Task 1).
Tasks 7 and 8 can run in parallel (both only depend on Task 6).
