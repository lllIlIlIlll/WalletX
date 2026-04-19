## 1. Setup and Structure

- [ ] 1.1 Create `src/cli/` directory structure with `__init__.py`, `main.py`, `parser.py`, `interactive.py`
- [ ] 1.2 Create `src/cli/handlers/` directory with `__init__.py`, `wallet.py`, `card_split.py`, `shamir.py`
- [ ] 1.3 Update `src/core/__init__.py` to remove `EMVCGenerator` from exports

## 2. CLI Parser Module

- [ ] 2.1 Create `src/cli/parser.py` with `create_argument_parser()` migrated from main.py
- [ ] 2.2 Update imports in main.py to use new parser location

## 3. CLI Interactive Module

- [ ] 3.1 Create `src/cli/interactive.py` with `interactive_mode()` migrated from main.py
- [ ] 3.2 Create `src/cli/interactive.py` with `prompt_missing_params()` migrated from main.py
- [ ] 3.3 Verify interactive mode works with default selections

## 4. CLI Wallet Handler

- [ ] 4.1 Create `src/cli/handlers/wallet.py` with `WalletGenerator` class migrated from main.py
- [ ] 4.2 Update `WalletGenerator.save_output()` to fix triple confirmation flow
- [ ] 4.3 Update `WalletGenerator._save_split_files()` to fix card split file saving
- [ ] 4.4 Verify wallet generation produces correct output

## 5. CLI Card Split Handler

- [ ] 5.1 Create `src/cli/handlers/card_split.py` with `handle_card_split_mode()`
- [ ] 5.2 Create `src/cli/handlers/card_split.py` with `handle_card_recovery()` - **fix the cards list bug**
- [ ] 5.3 Verify card recovery actually populates the cards list
- [ ] 5.4 Verify card recovery from files works

## 6. CLI Shamir Handler

- [ ] 6.1 Create `src/cli/handlers/shamir.py` with `handle_shamir_split_mode()`
- [ ] 6.2 Create `src/cli/handlers/shamir.py` with `handle_shamir_recovery()`
- [ ] 6.3 Create `src/cli/handlers/shamir.py` with `_smart_recovery_from_mnemonics()`
- [ ] 6.4 Verify shamir split and recovery work correctly

## 7. Main.py Wrapper

- [ ] 7.1 Refactor `src/main.py` to be a simple wrapper that imports from `src/cli/main.py`
- [ ] 7.2 Move `generate_default_filename()` and `generate_recovery_filename()` to appropriate location
- [ ] 7.3 Verify all CLI commands still work after refactoring

## 8. WordlistManager Optimization

- [ ] 8.1 Implement singleton pattern in `src/utils/wordlists.py` for WordlistManager
- [ ] 8.2 Verify WordlistManager is only loaded once across multiple instantiations

## 9. Cleanup and Testing

- [ ] 9.1 Remove original functions from main.py after migration
- [ ] 9.2 Add unit tests for cli/handlers modules
- [ ] 9.3 Run full test suite to verify nothing is broken
- [ ] 9.4 Verify all specs in specs/**/*.md are satisfied
