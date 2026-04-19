## Why

main.py 达到 1791 行，承担了 CLI 解析、钱包生成编排、恢复流程处理、文件 I/O、交互式输入等过多职责。这导致代码难以测试、难以维护，且 `handle_card_recovery` 中存在未被发现的 bug（cards 列表从未被填充）。

## What Changes

- 将 main.py 按职责拆分为独立的 cli/handlers 模块
- CLI 层（cli/）只负责用户交互，核心算法（core/）保持独立
- 修复 `handle_card_recovery` 中 cards 列表未填充的 bug
- 消除模块间的隐式依赖（条件导入）
- 建立清晰的依赖方向：CLI → core（单向）

## Capabilities

### New Capabilities

- `cli-wallet-handler`: 将 WalletGenerator 类及其相关方法从 main.py 迁移到独立的 cli/handlers/wallet.py
- `cli-split-handlers`: 将 handle_card_split_mode、handle_card_recovery、handle_shamir_split_mode、handle_shamir_recovery 迁移到 cli/handlers/
- `cli-interactive-mode`: 将 interactive_mode 和 prompt_missing_params 迁移到 cli/interactive.py
- `cli-parser`: 将 create_argument_parser 迁移到 cli/parser.py

### Modified Capabilities

- `architecture` (existing): 记录模块边界问题和拆分方案，作为架构改进的参考文档

## Impact

- `src/main.py`: 退化为简单 wrapper（约 20 行）
- 新增 `src/cli/` 目录，包含 handlers/、interactive.py、parser.py
- `core/__init__.py` 需更新导出（移除 EMVCGenerator）
- `utils/wordlists.py` 需实现单例模式避免重复加载
- 测试文件需新增对 cli/handlers 的单元测试
