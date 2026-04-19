## ADDED Requirements

### Requirement: CLI wallet handler module

The system SHALL provide a `WalletGenerator` class in `src/cli/handlers/wallet.py` that handles wallet generation orchestration, independent of CLI concerns.

#### Scenario: Generate wallet with default parameters
- **WHEN** `WalletGenerator.generate_wallet()` is called with default parameters
- **THEN** it SHALL generate a 24-word mnemonic and derive addresses for bitcoin and ethereum networks

#### Scenario: Generate wallet with custom parameters
- **WHEN** `WalletGenerator.generate_wallet()` is called with `word_count=12`, `passphrase="secret"`, `networks=["ethereum"]`
- **THEN** it SHALL generate a 12-word mnemonic with the specified passphrase and derive ethereum addresses only

#### Scenario: Handle card split mode
- **WHEN** `WalletGenerator._handle_card_split()` is called with a valid mnemonic and `num_cards=3`
- **THEN** it SHALL return a dict containing `cards` list with 3 Card objects

#### Scenario: Handle shamir split mode
- **WHEN** `WalletGenerator._handle_shamir_split()` is called with `threshold=3`, `total_shares=5`
- **THEN** it SHALL return a dict containing `shares` list with 5 Share objects

#### Scenario: Save output to file
- **WHEN** `WalletGenerator.save_output()` is called with valid wallet_info and output_file
- **THEN** it SHALL prompt user for triple confirmation before writing the file
- **AND** it SHALL create the dist/ directory if it does not exist
