## ADDED Requirements

### Requirement: CLI argument parser

The system SHALL provide a CLI argument parser in `src/cli/parser.py` that defines all command-line arguments.

#### Scenario: Default argument values
- **WHEN** `create_argument_parser()` is called
- **THEN** it SHALL return an ArgumentParser with default values:
  - words=24
  - networks=["bitcoin", "ethereum"]
  - addresses=5
  - card_num=3
  - shamir_threshold=3
  - shamir_total=5

#### Scenario: Valid word count options
- **WHEN** the parser processes `--words 12`
- **THEN** it SHALL accept values from [12, 15, 18, 21, 24] only

#### Scenario: Split mode choices
- **WHEN** the parser processes `--split card`
- **THEN** it SHALL accept values ["card", "shamir"] only

#### Scenario: Help text display
- **WHEN** the parser receives `--help`
- **THEN** it SHALL display help text including all argument options and example usage

#### Scenario: List networks flag
- **WHEN** the parser processes `--list-networks`
- **THEN** args.list_networks SHALL be True

#### Scenario: Display only flag
- **WHEN** the parser processes `--display-only`
- **THEN** args.display_only SHALL be True

#### Scenario: Shamir recover flag
- **WHEN** the parser processes `--shamir-recover`
- **THEN** args.shamir_recover SHALL be True
- **AND** args.share_files or args.share_mnemonics SHALL be captured if provided
