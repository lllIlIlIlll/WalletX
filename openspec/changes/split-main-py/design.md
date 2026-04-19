## Context

main.py 当前是一个 1791 行的 monolithic 文件，包含：
- CLI 参数解析 (`create_argument_parser`)
- 钱包生成编排 (`WalletGenerator`)
- 文件名生成 (`generate_default_filename`, `generate_recovery_filename`)
- 交互式参数补全 (`prompt_missing_params`)
- 交互式向导 (`interactive_mode`)
- 卡片分割处理 (`handle_card_split_mode`, `handle_card_recovery`)
- Shamir 处理 (`handle_shamir_split_mode`, `handle_shamir_recovery`, `_smart_recovery_from_mnemonics`)

核心算法位于 `core/` 和 `utils/`，但当前 `core/` 的 `__init__.py` 暴露了不应导出的 `EMVCGenerator`，且 `MnemonicGenerator` 和 `MnemonicValidator` 各自独立加载词表。

## Goals / Non-Goals

**Goals:**
- 将 main.py 按职责拆分为独立的 cli/ 模块
- 修复 `handle_card_recovery` 中 cards 列表未填充的 bug
- 建立单向依赖：CLI → core
- 消除条件导入等隐式依赖

**Non-Goals:**
- 不重写核心算法（entropy、mnemonic、seed、derivation、shamir、card_split）
- 不修改 core/ 的公开 API
- 不添加多语言词表支持

## Decisions

### Decision 1: CLI 目录结构

**选择**: `src/cli/` 作为独立模块，与 `core/` 平级

```
src/
├── cli/
│   ├── __init__.py
│   ├── main.py              # wrapper: parse_args() + 路由
│   ├── parser.py            # create_argument_parser()
│   ├── interactive.py        # interactive_mode() + prompt_missing_params()
│   ├── handlers/
│   │   ├── __init__.py
│   │   ├── wallet.py        # WalletGenerator
│   │   ├── card_split.py    # handle_card_split_mode + handle_card_recovery
│   │   └── shamir.py       # handle_shamir_split_mode + handle_shamir_recovery
│   └── templates/           # (可选) 输出模板
├── core/
│   └── ...
└── main.py                 # wrapper
```

**替代方案**: 将 CLI 代码保留在 `main.py` 但按区域注释拆分。问题是无法独立测试，且依赖关系不清晰。

### Decision 2: EMVCGenerator 导出问题

**选择**: 将 `EMVCGenerator` 从 `core/__init__.py` 移除，但保留在 `core/verification.py`

**理由**: EMVC 是 mnemonic 的内部实现细节，但保留文件位置避免大量 import 路径修改。

### Decision 3: WordlistManager 单例

**选择**: 使用模块级单例，延迟初始化

```python
# wordlists.py
_instance = None

class WordlistManager:
    def __init__(self):
        global _instance
        if _instance is not None:
            self._english_wordlist = _instance._english_wordlist
            self._cache = _instance._cache
        else:
            _instance = self
            self._english_wordlist = self._load_english_wordlist()
            self._cache = {}
```

**替代方案**: 依赖注入。问题是当前代码多处直接实例化，改动较大。

### Decision 4: handle_card_recovery Bug 修复

**选择**: 简化恢复逻辑，直接从用户输入构建 cards 列表

```python
# 修复后的逻辑
cards = []
if args.card_files:
    for file_path in args.card_files:
        card_data = parse_card_file(file_path)
        cards.append(card_data)
elif args.card_words:
    for i, card_words in enumerate(args.card_words):
        card = Card.from_words(card_words, total_cards, i)
        cards.append(card)
else:
    # 交互式输入...
```

**原因**: 原代码中 `cards.append()` 在各分支内但从未真正执行，需要重新实现解析逻辑。

## Risks / Trade-offs

- **迁移范围大** → 分阶段实施：先拆分 parser/interactive，再迁移 handlers
- **import 路径变更** → 使用相对导入 `from ..core import ...`，保持向后兼容
- **测试覆盖不足** → 同步新增 `tests/test_cli/` 目录
- **EMVC 暴露问题未完全解决** → 仅从 `__init__.py` 移除，不改变文件位置

## Open Questions

1. 是否需要保留 `generate_default_filename` 和 `generate_recovery_filename` 在 cli/ 还是迁移到 utils/output.py？
2. 输出模板（Markdown 格式）是否应该从 output.py 分离到 cli/templates/？
3. 是否需要为 cli/ 模块编写集成测试，还是仅单元测试？
