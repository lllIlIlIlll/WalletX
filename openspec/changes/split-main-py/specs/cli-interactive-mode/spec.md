## ADDED Requirements

### Requirement: Interactive mode

The system SHALL provide an interactive mode in `src/cli/interactive.py` that guides users through wallet generation.

#### Scenario: Interactive mode with default selections
- **WHEN** `interactive_mode()` is called and user presses Enter for all prompts
- **THEN** it SHALL return a dict with word_count=24, no passphrase, networks=["bitcoin", "ethereum"], address_count=5, split_mode=None

#### Scenario: Interactive mode with custom word count
- **WHEN** `interactive_mode()` is called and user selects word_count=12
- **THEN** the returned dict SHALL have word_count=12

#### Scenario: Interactive mode with passphrase
- **WHEN** `interactive_mode()` is called and user chooses to use a passphrase
- **THEN** the returned dict SHALL have passphrase set to the user's input

#### Scenario: Interactive mode with card split
- **WHEN** `interactive_mode()` is called and user selects card split with 3 cards
- **THEN** the returned dict SHALL have split_mode="card" and split_params={"num_cards": 3}

#### Scenario: Interactive mode with shamir split
- **WHEN** `interactive_mode()` is called and user selects shamir split with threshold=3, total=5
- **THEN** the returned dict SHALL have split_mode="shamir" and split_params={"threshold": 3, "total_shares": 5}

### Requirement: Prompt missing parameters

The system SHALL provide `prompt_missing_params()` for command-line parameter completion.

#### Scenario: Prompt when words is default and no output specified
- **WHEN** `prompt_missing_params()` is called with args that have words=24, no split, and no output
- **THEN** it SHALL prompt the user for configuration options

#### Scenario: Prompt preserves specified values
- **WHEN** `prompt_missing_params()` is called with args that have word_count=18 explicitly specified
- **THEN** the returned dict SHALL have word_count=18
