# split-main-py 重构设计

## 概述

将 1791 行的 `main.py` 按职责拆分为独立的 `cli/` 模块，消除 monolithic 入口文件的问题。

## 架构

```
src/
├── cli/                           # 新增：CLI 层
│   ├── __init__.py
│   ├── main.py                    # wrapper: parse_args() + 路由 (~20行)
│   ├── parser.py                  # create_argument_parser()
│   ├── interactive.py             # interactive_mode() + prompt_missing_params()
│   ├── utils/
│   │   ├── __init__.py
│   │   └── filenames.py           # generate_default_filename(), generate_recovery_filename()
│   ├── templates/
│   │   ├── __init__.py
│   │   ├── wallet.md             # 钱包输出模板
│   │   ├── card_split.md         # 卡片分割输出模板
│   │   └── shamir.md             # Shamir 分片输出模板
│   └── handlers/
│       ├── __init__.py
│       ├── wallet.py              # WalletGenerator
│       ├── card_split.py         # handle_card_split_mode + handle_card_recovery + fix bug
│       └── shamir.py             # handle_shamir_split_mode + handle_shamir_recovery + _smart_recovery
│
├── core/                          # 核心算法（不变）
│   └── __init__.py               # 移除 EMVCGenerator 导出
│
├── utils/
│   └── wordlists.py              # WordlistManager 单例优化
│
└── main.py                       # 退化到 import cli.main; cli.main.run()
```

## 依赖方向

```
cli/handlers/  ──────→  core/          (单向依赖)
cli/parser/    ──────→  core/
cli/interactive/ ─────→  core/
cli/utils/     ──────→  (无 core 依赖，只做字符串格式化)
cli/templates/ ──────→  (无依赖，纯数据)
cli/main.py    ──────→  cli/handlers/, cli/parser/, cli/interactive/, cli/utils/
main.py        ──────→  cli/main.py
utils/wordlists.py  ──→  (无外部依赖)
```

## Bug 修复

### handle_card_recovery 的 cards 列表问题

原代码中各分支都有 `cards.append()` 逻辑，但由于逻辑问题，实际上从未执行。

**修复方案**：

```python
def handle_card_recovery(args):
    cards = []

    if args.card_files:
        for file_path in args.card_files:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            card_data = parse_card_content(content)
            cards.append(card_data)

    elif args.card_words:
        total_cards = len(args.card_words)
        for i, card_words in enumerate(args.card_words):
            card = Card.from_words(card_words, total_cards, i)
            cards.append(card)

    else:
        total_cards = int(input("请输入总卡片数: ") or "3")
        for i in range(total_cards):
            card_content = input(f"卡片 {i+1}: ").strip()
            card = Card.from_display_format(card_content, total_cards, i)
            cards.append(card)

    splitter = CardSplitter()
    recovered_mnemonic = splitter.reconstruct_mnemonic(cards)
```

## 测试策略

### 单元测试 (`tests/cli/`)

- `test_wallet_handler.py` — WalletGenerator 逻辑，使用 mock 隔离 core
- `test_card_split_handler.py` — card recovery 逻辑，验证 cards 列表填充
- `test_shamir_handler.py` — shamir recovery 逻辑
- `test_filenames.py` — 文件名生成格式化

### 集成测试 (`tests/integration/`)

- `test_cli_e2e.py` — 通过 subprocess 调用 `python -m src.main`，验证完整 CLI 流程
  - 测试 `python -m src.main --words 12 --display-only`
  - 测试 `python -m src.main --validate "<valid_mnemonic>"`
  - 测试 `python -m src.main --list-networks`

### WordlistManager 单例测试

- `test_wordlist_singleton.py` — 验证多次实例化只加载一次文件

## 任务分组

### 1. Setup
- Create `src/cli/` directory structure
- Create `src/cli/handlers/` structure
- Create `src/cli/utils/` for filename helpers
- Create `src/cli/templates/` for output templates
- Update `core/__init__.py` (remove EMVCGenerator)

### 2. Core Module Migrations (can run in parallel: 2a, 2b)
- 2a: `cli/parser.py` (create_argument_parser)
- 2a: `cli/interactive.py` (interactive_mode, prompt_missing_params)
- 2b: `cli/utils/filenames.py` (generate_default_filename, generate_recovery_filename)
- 2b: `cli/templates/` for output templates

### 3. Handler Migrations (can run in parallel: 3a, 3b)
- 3a: `cli/handlers/wallet.py` (WalletGenerator) + fix save_output
- 3b: `cli/handlers/card_split.py` (handle_card_split_mode, handle_card_recovery + **fix bug**)
- 3b: `cli/handlers/shamir.py` (handle_shamir_split_mode, handle_shamir_recovery, _smart_recovery)

### 4. Main.py Wrapper
- Refactor main.py as simple wrapper
- Verify all CLI commands still work

### 5. WordlistManager Singleton
- Implement singleton in `utils/wordlists.py`
- Add tests for singleton behavior

### 6. Testing
- Add unit tests for cli/handlers
- Add integration tests (subprocess CLI tests)
- Run full test suite

## 风险

- **迁移范围大** → 分阶段实施，先拆分 parser/interactive，再迁移 handlers
- **import 路径变更** → 使用相对导入，保持向后兼容
- **测试覆盖不足** → 同步新增 `tests/cli/` 和 `tests/integration/` 目录
