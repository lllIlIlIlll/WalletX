## ADDED Requirements

### Requirement: Card split handlers

The system SHALL provide card split handling functions in `src/cli/handlers/card_split.py`.

#### Scenario: Handle card split mode
- **WHEN** `handle_card_split_mode()` is called with valid mnemonic, total_cards=3, and display_only=True
- **THEN** it SHALL print the card contents to stdout without saving files

#### Scenario: Handle card recovery from files
- **WHEN** `handle_card_recovery()` is called with valid `args.card_files` list containing 3 file paths
- **THEN** it SHALL parse each file and extract card information
- **AND** it SHALL call `CardSplitter.reconstruct_mnemonic()` with the parsed cards
- **AND** it SHALL display the recovered mnemonic

#### Scenario: Handle card recovery from direct input
- **WHEN** `handle_card_recovery()` is called with valid `args.card_words` list
- **THEN** it SHALL create Card objects from the provided words
- **AND** it SHALL perform recovery successfully

#### Scenario: Card recovery with missing cards
- **WHEN** `handle_card_recovery()` is called with insufficient card data
- **THEN** it SHALL display an error message indicating cards are missing

### Requirement: Shamir split handlers

The system SHALL provide shamir handling functions in `src/cli/handlers/shamir.py`.

#### Scenario: Handle shamir split mode
- **WHEN** `handle_shamir_split_mode()` is called with valid mnemonic and threshold=3, total=5
- **THEN** it SHALL prompt user to confirm the mnemonic
- **AND** it SHALL generate 5 shamir shares
- **AND** it SHALL display share mnemonics to the user

#### Scenario: Handle shamir recovery
- **WHEN** `handle_shamir_recovery()` is called interactively with threshold=3 and 3 share mnemonics
- **THEN** it SHALL recover the original mnemonic
- **AND** it SHALL verify the recovered mnemonic format is valid

#### Scenario: Shamir recovery with invalid shares
- **WHEN** `handle_shamir_recovery()` is called with incorrect share mnemonics
- **THEN** it SHALL display an error message about the failure
