# WalletX 架构分析

> 本文档记录对 WalletX 项目架构的探索发现，包括模块边界问题、main.py 拆分方案及潜在改进方向。

## 模块边界问题

### 1. EMVCGenerator 定位问题

**现状**：`core/verification.py` 中的 `EMVCGenerator` 只被 `MnemonicGenerator` 内部使用，但被导出到 `core/__init__.py`，看起来像一级模块。

```
core/__init__.py
├── CardSplitter
├── KeyDerivation
├── EntropyGenerator
├── MnemonicGenerator
├── SeedGenerator
├── ShamirSecretSharing
└── EMVCGenerator  ← 实际只是 MnemonicGenerator 的内部实现
```

**问题**：EMVC 是 mnemonic 的内部细节，不应独立导出。

**建议**：将 `EMVCGenerator` 移入 `mnemonic.py` 作为私有类或内部函数。

---

### 2. WordlistManager 重复实例化

**现状**：`MnemonicGenerator` 和 `MnemonicValidator` 各自持有独立的 `WordlistManager` 实例，每次实例化都重新加载 2048 词文件。

```python
# mnemonic.py
self.wordlist_manager = WordlistManager()  # 加载一次

# validation.py
self.wordlist_manager = WordlistManager()  # 又加载一次
```

**问题**：词表被加载两次进内存，无必要。

**建议**：使用单例模式或模块级共享实例。

---

### 3. Shamir/CardSplit 对 MnemonicGenerator 的单向依赖

**现状**：
```python
# shamir.py
from core.mnemonic import MnemonicGenerator  # 只用了 _binary_to_mnemonic

# card_split.py
from core.mnemonic import MnemonicGenerator  # 只用了 wordlist
```

**问题**：Shamir 和 CardSplit 只需要 BIP-39 词表编码能力，却依赖整个 `MnemonicGenerator`。

**建议**：提取 `wordlist` 相关功能为独立模块，或让 `MnemonicGenerator` 只在 `__init__.py` 导出需要的功能。

---

### 4. seed.py 中的条件导入

```python
# seed.py
if something:
    from core.mnemonic import MnemonicGenerator
```

**问题**：条件导入使依赖关系变得模糊，难以追踪。

---

## main.py 拆分方案

### 当前结构 (1791行)

```
main.py
├── main()                           # 入口 + 路由 (~183行)
├── create_argument_parser()          # CLI 参数解析 (~108行)
├── WalletGenerator                  # 钱包生成编排 (~537行)
├── generate_default_filename()      # 文件名生成 (~41行)
├── generate_recovery_filename()     # 恢复文件名 (~45行)
├── prompt_missing_params()           # 交互式参数补全 (~162行)
├── interactive_mode()               # 完整交互式向导 (~154行)
├── handle_card_split_mode()         # 卡片分割处理 (~26行)
├── handle_card_recovery()           # 卡片恢复处理 (~124行)
├── handle_shamir_split_mode()       # Shamir分割处理 (~111行)
├── handle_shamir_recovery()         # Shamir恢复处理 (~111行)
└── _smart_recovery_from_mnemonics() # 智能恢复猜测 (~122行)
```

### 拆分提案

```
src/
├── cli/                            # 新目录：CLI 层（只负责用户交互）
│   ├── __init__.py
│   ├── main.py                    # 入口：parse_args() + 路由
│   ├── parser.py                  # create_argument_parser() 迁移
│   ├── interactive.py             # interactive_mode() + prompt_missing_params()
│   ├── handlers/
│   │   ├── __init__.py
│   │   ├── wallet.py              # WalletGenerator 迁移
│   │   ├── card_split.py          # handle_card_split_mode() + handle_card_recovery()
│   │   └── shamir.py              # handle_shamir_split/recovery() + _smart_recovery()
│   │
├── core/                          # 核心算法（无 CLI 依赖）
│   └── ...
│
└── main.py                       # 退化为简单 wrapper
```

**依赖方向**：CLI → core ✓（单向依赖，无循环）

---

## 发现的 Bug

### handle_card_recovery 中的空列表问题

```python
# main.py line 1126-1194
def handle_card_recovery(args):
    cards = []  # 初始化为空列表

    # 方式1：从文件读取卡片
    if args.card_files:
        # ... 填充逻辑 ...
        cards.append(...)  # 但实际上从未执行！

    # 方式2：直接提供卡片助记词
    elif args.card_words:
        # ... 填充逻辑 ...
        cards.append(...)  # 实际上从未执行！

    # 方式3：交互式输入
    else:
        # ... 填充逻辑 ...
        cards.append(...)  # 实际上从未执行！

    # 执行恢复
    if not cards:  # 永远为 True，因为 cards 始终为空
        print("错误: 没有有效的卡片数据")
        return
```

**问题**：`cards` 列表从未被真正填充，`reconstruct_mnemonic(cards)` 会因空列表而失败。

---

## 潜在改进方向

1. **EMVCGenerator 内聚**：移入 `mnemonic.py` 作为私有实现
2. **WordlistManager 单例**：避免重复加载词表
3. **依赖方向清理**：Shamir/CardSplit 只依赖 wordlist 功能，不应依赖整个 MnemonicGenerator
4. **CLI 层拆分**：将 main.py 按职责分离为 handlers
5. **测试覆盖**：目前仅有 `test_entropy.py`，核心模块缺少测试
6. **多语言词表预留**：词表文件已存在（中文、日文等），但代码未实现

---

## 架构图

```
                           main.py (1791行)
                                │
        ┌───────────────────────┼───────────────────────┐
        │                       │                       │
        ▼                       ▼                       ▼
┌───────────────┐    ┌─────────────────┐    ┌───────────────────┐
│  core/entropy │    │  core/mnemonic  │    │  core/shamir      │
│  EntropyGen   │    │  MnemonicGen    │    │  ShamirSS         │
│  (standalone) │◀───│  ├─ wordlist   │    │  ├─ SeedGen       │
└───────────────┘    │  ├─ EMVCGen     │    │  └─ MnemonicGen   │
        │            │  └─ EntropyGen  │    │      (lazy)       │
        │            └─────────────────┘    └───────────────────┘
        │                       ▲                       │
        │                       │                       │
        ▼                       │                       ▼
┌───────────────┐    ┌─────────────────┐    ┌───────────────────┐
│  core/seed    │    │  core/verif     │    │  core/card_split  │
│  SeedGen      │    │  EMVCGenerator  │    │  CardSplitter     │
│               │◀───│  (被 mnemonic  │    │  └─ MnemonicGen   │
└───────────────┘    │   内部使用)     │    └───────────────────┘
        │            └─────────────────┘               │
        │                                           │
        ▼                                           │
┌───────────────┐                                   │
│ core/derivatn │◀─────────────────────────────────┘
│ KeyDerivation │    (output.py 引用 card/split/shamir)
└───────────────┘
        │
        ▼
┌───────────────────────────────────────────────────────────────┐
│                          utils/                                │
│   ┌──────────────┐  ┌─────────────────┐  ┌───────────────┐   │
│   │ wordlists.py │  │  validation.py  │  │  output.py    │   │
│   │              │◀─│ MnemonicValid   │  │ OutputFormat  │   │
│   │WordlistMgr   │  └─────────────────┘  │               │   │
│   └──────────────┘          ▲            └───────────────┘   │
│          ▲                   │                      │        │
│          │                   │                      │        │
│   MnemonicGen               │                  main.py       │
└─────────────────────────────────────────────────────────────────┘
```
