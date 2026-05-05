# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Banking tools for managing bank accounts and transactions:
  - `list_bank_accounts` - List all bank and credit card accounts
  - `list_bank_transactions` - List transactions for a bank account with status filtering
  - `get_bank_transaction` - Get details of a specific transaction
  - `categorize_as_expense` - Categorize uncategorized transactions as expenses
  - `categorize_as_income` - Categorize transactions as income/deposits
  - `categorize_as_transfer` - Categorize transactions as fund transfers
  - `list_chart_of_accounts` - List expense categories and income accounts
  - `unmatch_transaction` - Unmatch categorized transactions for recategorization
  - `recategorize_expense` - Change the category of an existing expense
  - `create_account` - Create new accounts in the chart of accounts

## [0.1.0] - 2025-08-02

### Added
- Initial release of zoho-books-mcp
- Complete Model Context Protocol (MCP) server implementation for Zoho Books
- Contact management tools (create, read, update, delete, list)
- Invoice management tools (create, read, update, delete, list)
- Expense management tools (create, read, update, delete, list)  
- Item management tools (create, read, update, delete, list)
- Sales order management tools (create, read, update, delete, list)
- OAuth 2.0 authentication flow support
- Comprehensive error handling and logging
- Pydantic models for type safety and validation
- Progress tracking for long-running operations
- Bulk operations support
- Resource discovery and configuration
- Claude Desktop integration ready
- Complete test suite with 95%+ coverage

[Unreleased]: https://github.com/kkeeling/zoho-mcp/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/kkeeling/zoho-mcp/releases/tag/v0.1.0