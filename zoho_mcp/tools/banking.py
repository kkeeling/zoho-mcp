"""
Banking Tools for Zoho Books MCP Integration Server.

This module provides MCP tools for managing bank accounts and transactions in Zoho Books.
"""

import logging
from typing import Any, Dict, Optional, Literal, TYPE_CHECKING

if TYPE_CHECKING:
    class MCPTool:
        """Type for an MCP tool function with metadata."""
        name: str
        description: str
        parameters: Dict[str, Any]

from zoho_mcp.models.banking import (
    BankAccountsListResponse,
    BankTransactionsListResponse,
    CategorizeExpenseResponse,
    ChartOfAccountsResponse,
    CreateAccountResponse,
)
from zoho_mcp.tools.api import zoho_api_request_async

logger = logging.getLogger(__name__)


async def list_bank_accounts(
    filter_by: Optional[Literal["Status.All", "Status.Active", "Status.Inactive"]] = "Status.All",
) -> Dict[str, Any]:
    """
    List all bank and credit card accounts in Zoho Books.

    Args:
        filter_by: Filter by account status (Status.All, Status.Active, Status.Inactive)

    Returns:
        A list of bank accounts with their details including uncategorized transaction counts
    """
    logger.info(f"Listing bank accounts with filter: {filter_by}")

    params: Dict[str, Any] = {}
    if filter_by:
        params["filter_by"] = filter_by

    try:
        response = await zoho_api_request_async("GET", "/bankaccounts", params=params)

        accounts_response = BankAccountsListResponse.model_validate(response)

        result = {
            "bankaccounts": accounts_response.bankaccounts or [],
            "message": accounts_response.message or "Bank accounts retrieved successfully",
        }

        logger.info(f"Retrieved {len(result['bankaccounts'])} bank accounts")
        return result

    except Exception as e:
        logger.error(f"Error listing bank accounts: {str(e)}")
        raise


async def list_bank_transactions(
    account_id: str,
    filter_by: Optional[Literal[
        "Status.All",
        "Status.Uncategorized",
        "Status.Categorized",
        "Status.ManuallyAdded",
        "Status.Excluded"
    ]] = "Status.Uncategorized",
    page: int = 1,
    per_page: int = 200,
    sort_column: str = "date",
    sort_order: str = "descending",
) -> Dict[str, Any]:
    """
    List transactions for a specific bank account.

    Args:
        account_id: ID of the bank account
        filter_by: Filter by transaction status (default: Status.Uncategorized)
        page: Page number for pagination
        per_page: Number of transactions per page (max 200)
        sort_column: Column to sort by (default: date)
        sort_order: Sort order (ascending or descending)

    Returns:
        A paginated list of transactions for the specified bank account
    """
    logger.info(f"Listing transactions for account {account_id} with filter: {filter_by}")

    if not account_id:
        raise ValueError("account_id is required")

    if page < 1:
        raise ValueError("page must be >= 1")

    params: Dict[str, Any] = {
        "page": page,
        "per_page": min(per_page, 200),
        "sort_column": sort_column,
    }

    # Convert sort order to API format
    if sort_order == "ascending":
        params["sort_order"] = "A"
    elif sort_order == "descending":
        params["sort_order"] = "D"
    else:
        params["sort_order"] = sort_order

    if filter_by:
        params["filter_by"] = filter_by

    try:
        response = await zoho_api_request_async(
            "GET",
            f"/bankaccounts/{account_id}/transactions",
            params=params
        )

        transactions_response = BankTransactionsListResponse.model_validate(response)

        result = {
            "page": page,
            "per_page": per_page,
            "has_more_page": response.get("page_context", {}).get("has_more_page", False),
            "banktransactions": transactions_response.banktransactions or [],
            "message": transactions_response.message or "Transactions retrieved successfully",
        }

        logger.info(f"Retrieved {len(result['banktransactions'])} transactions")
        return result

    except Exception as e:
        logger.error(f"Error listing transactions: {str(e)}")
        raise


async def get_bank_transaction(
    account_id: str,
    transaction_id: str,
) -> Dict[str, Any]:
    """
    Get details of a specific bank transaction.

    Args:
        account_id: ID of the bank account
        transaction_id: ID of the transaction

    Returns:
        Transaction details
    """
    logger.info(f"Getting transaction {transaction_id} from account {account_id}")

    if not account_id:
        raise ValueError("account_id is required")
    if not transaction_id:
        raise ValueError("transaction_id is required")

    try:
        response = await zoho_api_request_async(
            "GET",
            f"/bankaccounts/{account_id}/transactions/{transaction_id}"
        )

        return {
            "banktransaction": response.get("banktransaction"),
            "message": response.get("message", "Transaction retrieved successfully"),
        }

    except Exception as e:
        logger.error(f"Error getting transaction: {str(e)}")
        raise


async def categorize_as_expense(
    transaction_id: str,
    account_id: str,
    paid_through_account_id: str,
    date: str,
    amount: float,
    description: Optional[str] = None,
    vendor_id: Optional[str] = None,
    is_billable: bool = False,
    customer_id: Optional[str] = None,
    tax_id: Optional[str] = None,
    reference_number: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Categorize an uncategorized bank transaction as an expense.

    Args:
        transaction_id: ID of the uncategorized transaction
        account_id: ID of the expense account (from chart of accounts)
        paid_through_account_id: ID of the bank/credit card account
        date: Date of the expense (YYYY-MM-DD)
        amount: Amount of the expense
        description: Description of the expense
        vendor_id: ID of the vendor (optional)
        is_billable: Whether the expense is billable to a customer
        customer_id: ID of the customer if billable
        tax_id: ID of the tax to apply
        reference_number: Reference number for the expense

    Returns:
        The created expense details
    """
    logger.info(f"Categorizing transaction {transaction_id} as expense to account {account_id}")

    if not transaction_id:
        raise ValueError("transaction_id is required")
    if not account_id:
        raise ValueError("account_id (expense account) is required")
    if not paid_through_account_id:
        raise ValueError("paid_through_account_id is required")
    if not date:
        raise ValueError("date is required")
    if amount is None or amount <= 0:
        raise ValueError("amount must be a positive number")

    data: Dict[str, Any] = {
        "account_id": account_id,
        "paid_through_account_id": paid_through_account_id,
        "date": date,
        "amount": amount,
        "is_billable": is_billable,
    }

    if description:
        data["description"] = description
    if vendor_id:
        data["vendor_id"] = vendor_id
    if customer_id and is_billable:
        data["customer_id"] = customer_id
    if tax_id:
        data["tax_id"] = tax_id
    if reference_number:
        data["reference_number"] = reference_number

    try:
        response = await zoho_api_request_async(
            "POST",
            f"/banktransactions/uncategorized/{transaction_id}/categorize/expenses",
            json_data=data
        )

        categorize_response = CategorizeExpenseResponse.model_validate(response)

        logger.info(f"Transaction {transaction_id} categorized as expense successfully")

        return {
            "expense": categorize_response.expense,
            "message": categorize_response.message or "Transaction categorized as expense successfully",
        }

    except Exception as e:
        logger.error(f"Error categorizing transaction as expense: {str(e)}")
        raise


async def categorize_as_income(
    transaction_id: str,
    account_id: str,
    deposit_to_account_id: str,
    date: str,
    amount: float,
    description: Optional[str] = None,
    customer_id: Optional[str] = None,
    reference_number: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Categorize an uncategorized bank transaction as income/deposit.

    Args:
        transaction_id: ID of the uncategorized transaction
        account_id: ID of the income account (from chart of accounts, e.g. Sales, Service Revenue)
        deposit_to_account_id: ID of the bank account receiving the deposit
        date: Date of the deposit (YYYY-MM-DD)
        amount: Amount of the deposit
        description: Description of the income
        customer_id: ID of the customer (optional)
        reference_number: Reference number for the deposit

    Returns:
        The created deposit/income details
    """
    logger.info(f"Categorizing transaction {transaction_id} as income to account {account_id}")

    if not transaction_id:
        raise ValueError("transaction_id is required")
    if not account_id:
        raise ValueError("account_id (income account) is required")
    if not deposit_to_account_id:
        raise ValueError("deposit_to_account_id is required")
    if not date:
        raise ValueError("date is required")
    if amount is None or amount <= 0:
        raise ValueError("amount must be a positive number")

    # Use the general categorize endpoint with transaction_type: deposit
    # from_account_id = income account, to_account_id = bank account
    data: Dict[str, Any] = {
        "transaction_type": "deposit",
        "from_account_id": account_id,  # Income account (source of funds)
        "to_account_id": deposit_to_account_id,  # Bank account (destination)
        "date": date,
        "amount": amount,
    }

    if description:
        data["description"] = description
    if customer_id:
        data["customer_id"] = customer_id
    if reference_number:
        data["reference_number"] = reference_number

    try:
        response = await zoho_api_request_async(
            "POST",
            f"/banktransactions/uncategorized/{transaction_id}/categorize",
            json_data=data
        )

        logger.info(f"Transaction {transaction_id} categorized as income successfully")

        return {
            "transaction": response.get("banktransaction") or response.get("transaction"),
            "message": response.get("message", "Transaction categorized as income successfully"),
        }

    except Exception as e:
        logger.error(f"Error categorizing transaction as income: {str(e)}")
        raise


async def categorize_as_transfer(
    transaction_id: str,
    from_account_id: str,
    to_account_id: str,
    date: str,
    amount: float,
    description: Optional[str] = None,
    reference_number: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Categorize an uncategorized bank transaction as a fund transfer.

    Use this for credit card bill payments (transfer from bank to CC account).

    Args:
        transaction_id: ID of the uncategorized transaction
        from_account_id: ID of the source account (e.g., bank account)
        to_account_id: ID of the destination account (e.g., credit card)
        date: Date of the transfer (YYYY-MM-DD)
        amount: Amount of the transfer
        description: Description of the transfer
        reference_number: Reference number for the transfer

    Returns:
        The categorized transaction details
    """
    logger.info(f"Categorizing transaction {transaction_id} as transfer from {from_account_id} to {to_account_id}")

    if not transaction_id:
        raise ValueError("transaction_id is required")
    if not from_account_id:
        raise ValueError("from_account_id is required")
    if not to_account_id:
        raise ValueError("to_account_id is required")
    if not date:
        raise ValueError("date is required")
    if amount is None or amount <= 0:
        raise ValueError("amount must be a positive number")

    data: Dict[str, Any] = {
        "transaction_type": "transfer_fund",
        "from_account_id": from_account_id,
        "to_account_id": to_account_id,
        "date": date,
        "amount": amount,
    }

    if description:
        data["description"] = description
    if reference_number:
        data["reference_number"] = reference_number

    try:
        response = await zoho_api_request_async(
            "POST",
            f"/banktransactions/uncategorized/{transaction_id}/categorize",
            json_data=data
        )

        logger.info(f"Transaction {transaction_id} categorized as transfer successfully")

        return {
            "transaction": response.get("banktransaction") or response.get("transaction"),
            "message": response.get("message", "Transaction categorized as transfer successfully"),
        }

    except Exception as e:
        logger.error(f"Error categorizing transaction as transfer: {str(e)}")
        raise


async def list_chart_of_accounts(
    account_type: Optional[Literal[
        "expense", "income", "asset", "liability", "equity"
    ]] = None,
    show_balance: bool = False,
) -> Dict[str, Any]:
    """
    List chart of accounts (expense categories, income accounts, etc.).

    Args:
        account_type: Filter by account type (expense, income, asset, liability, equity)
        show_balance: Whether to include account balances

    Returns:
        A list of accounts from the chart of accounts
    """
    logger.info(f"Listing chart of accounts with type: {account_type}")

    params: Dict[str, Any] = {}

    # Map account_type to Zoho's filter_by format
    if account_type:
        type_map = {
            "expense": "AccountType.Expense",
            "income": "AccountType.Income",
            "asset": "AccountType.Asset",
            "liability": "AccountType.Liability",
            "equity": "AccountType.Equity",
        }
        params["filter_by"] = type_map.get(account_type.lower(), "AccountType.Expense")

    if show_balance:
        params["showbalance"] = "true"

    try:
        response = await zoho_api_request_async("GET", "/chartofaccounts", params=params)

        accounts_response = ChartOfAccountsResponse.model_validate(response)

        result = {
            "chartofaccounts": accounts_response.chartofaccounts or [],
            "message": accounts_response.message or "Chart of accounts retrieved successfully",
        }

        logger.info(f"Retrieved {len(result['chartofaccounts'])} accounts")
        return result

    except Exception as e:
        logger.error(f"Error listing chart of accounts: {str(e)}")
        raise


async def unmatch_transaction(
    transaction_id: str,
) -> Dict[str, Any]:
    """
    Unmatch a categorized bank transaction, returning it to uncategorized status.

    This allows you to recategorize a transaction that was previously categorized
    with the wrong expense/income account. After unmatching, use categorize_as_expense,
    categorize_as_income, or categorize_as_transfer to assign the correct category.

    Args:
        transaction_id: ID of the categorized transaction to unmatch

    Returns:
        Success message confirming the transaction was unmatched
    """
    logger.info(f"Unmatching transaction {transaction_id}")

    if not transaction_id:
        raise ValueError("transaction_id is required")

    try:
        response = await zoho_api_request_async(
            "POST",
            f"/banktransactions/unmatch/{transaction_id}"
        )

        logger.info(f"Transaction {transaction_id} unmatched successfully")

        return {
            "message": response.get("message", "Transaction unmatched and returned to uncategorized status"),
        }

    except Exception as e:
        logger.error(f"Error unmatching transaction: {str(e)}")
        raise


async def recategorize_expense(
    expense_id: str,
    account_id: str,
) -> Dict[str, Any]:
    """
    Recategorize an existing expense to a different expense account.

    Use this to change the category of an expense that was previously categorized
    with the wrong account (e.g., change from Advertising to Meals and Entertainment).

    Args:
        expense_id: ID of the expense to recategorize (required)
        account_id: ID of the new expense account from chart of accounts (required)

    Returns:
        The updated expense details
    """
    logger.info(f"Recategorizing expense {expense_id} to account {account_id}")

    if not expense_id:
        raise ValueError("expense_id is required")
    if not account_id:
        raise ValueError("account_id is required")

    data: Dict[str, Any] = {
        "account_id": account_id,
    }

    try:
        response = await zoho_api_request_async(
            "PUT",
            f"/expenses/{expense_id}",
            json_data=data
        )

        logger.info(f"Expense {expense_id} recategorized successfully")

        return {
            "expense": response.get("expense"),
            "message": response.get("message", "Expense recategorized successfully"),
        }

    except Exception as e:
        logger.error(f"Error recategorizing expense: {str(e)}")
        raise


async def create_account(
    account_name: str,
    account_type: Literal[
        "expense", "income", "asset", "liability", "equity",
        "other_expense", "other_income", "cost_of_goods_sold",
        "accounts_receivable", "accounts_payable", "bank", "cash",
        "credit_card", "fixed_asset", "other_asset", "other_liability",
        "long_term_liability", "other_current_asset", "other_current_liability"
    ],
    description: Optional[str] = None,
    account_code: Optional[str] = None,
    parent_account_id: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Create a new account in the chart of accounts.

    Args:
        account_name: Name of the account (required)
        account_type: Type of account - expense, income, asset, liability, equity, etc. (required)
        description: Description of the account
        account_code: Code for the account (optional)
        parent_account_id: ID of parent account for hierarchical structure

    Returns:
        The created account details
    """
    logger.info(f"Creating account: {account_name} (type: {account_type})")

    if not account_name:
        raise ValueError("account_name is required")
    if not account_type:
        raise ValueError("account_type is required")

    data: Dict[str, Any] = {
        "account_name": account_name,
        "account_type": account_type,
    }

    if description:
        data["description"] = description
    if account_code:
        data["account_code"] = account_code
    if parent_account_id:
        data["parent_account_id"] = parent_account_id

    try:
        response = await zoho_api_request_async("POST", "/chartofaccounts", json_data=data)

        account_response = CreateAccountResponse.model_validate(response)

        logger.info(f"Account '{account_name}' created successfully")

        return {
            "account": account_response.chart_of_account,
            "message": account_response.message or "Account created successfully",
        }

    except Exception as e:
        logger.error(f"Error creating account: {str(e)}")
        raise


# Define metadata for tools
list_bank_accounts.name = "list_bank_accounts"  # type: ignore
list_bank_accounts.description = "List all bank and credit card accounts in Zoho Books"  # type: ignore
list_bank_accounts.parameters = {  # type: ignore
    "filter_by": {
        "type": "string",
        "description": "Filter by account status",
        "enum": ["Status.All", "Status.Active", "Status.Inactive"],
        "default": "Status.All",
        "optional": True,
    },
}

list_bank_transactions.name = "list_bank_transactions"  # type: ignore
list_bank_transactions.description = "List transactions for a specific bank account with status filtering"  # type: ignore
list_bank_transactions.parameters = {  # type: ignore
    "account_id": {
        "type": "string",
        "description": "ID of the bank account (required)",
    },
    "filter_by": {
        "type": "string",
        "description": "Filter by transaction status",
        "enum": ["Status.All", "Status.Uncategorized", "Status.Categorized", "Status.ManuallyAdded", "Status.Excluded"],
        "default": "Status.Uncategorized",
        "optional": True,
    },
    "page": {
        "type": "integer",
        "description": "Page number for pagination",
        "default": 1,
        "optional": True,
    },
    "per_page": {
        "type": "integer",
        "description": "Number of transactions per page (max 200)",
        "default": 200,
        "optional": True,
    },
    "sort_column": {
        "type": "string",
        "description": "Column to sort by",
        "default": "date",
        "optional": True,
    },
    "sort_order": {
        "type": "string",
        "description": "Sort order",
        "enum": ["ascending", "descending"],
        "default": "descending",
        "optional": True,
    },
}

get_bank_transaction.name = "get_bank_transaction"  # type: ignore
get_bank_transaction.description = "Get details of a specific bank transaction"  # type: ignore
get_bank_transaction.parameters = {  # type: ignore
    "account_id": {
        "type": "string",
        "description": "ID of the bank account (required)",
    },
    "transaction_id": {
        "type": "string",
        "description": "ID of the transaction (required)",
    },
}

categorize_as_expense.name = "categorize_as_expense"  # type: ignore
categorize_as_expense.description = "Categorize an uncategorized bank transaction as an expense"  # type: ignore
categorize_as_expense.parameters = {  # type: ignore
    "transaction_id": {
        "type": "string",
        "description": "ID of the uncategorized transaction (required)",
    },
    "account_id": {
        "type": "string",
        "description": "ID of the expense account from chart of accounts (required)",
    },
    "paid_through_account_id": {
        "type": "string",
        "description": "ID of the bank/credit card account (required)",
    },
    "date": {
        "type": "string",
        "description": "Date of the expense in YYYY-MM-DD format (required)",
    },
    "amount": {
        "type": "number",
        "description": "Amount of the expense (required)",
    },
    "description": {
        "type": "string",
        "description": "Description of the expense",
        "optional": True,
    },
    "vendor_id": {
        "type": "string",
        "description": "ID of the vendor",
        "optional": True,
    },
    "is_billable": {
        "type": "boolean",
        "description": "Whether the expense is billable to a customer",
        "default": False,
        "optional": True,
    },
    "customer_id": {
        "type": "string",
        "description": "ID of the customer if billable",
        "optional": True,
    },
    "tax_id": {
        "type": "string",
        "description": "ID of the tax to apply",
        "optional": True,
    },
    "reference_number": {
        "type": "string",
        "description": "Reference number for the expense",
        "optional": True,
    },
}

list_chart_of_accounts.name = "list_chart_of_accounts"  # type: ignore
list_chart_of_accounts.description = "List chart of accounts (expense categories, income accounts, etc.)"  # type: ignore
list_chart_of_accounts.parameters = {  # type: ignore
    "account_type": {
        "type": "string",
        "description": "Filter by account type",
        "enum": ["expense", "income", "asset", "liability", "equity"],
        "optional": True,
    },
    "show_balance": {
        "type": "boolean",
        "description": "Whether to include account balances",
        "default": False,
        "optional": True,
    },
}

categorize_as_income.name = "categorize_as_income"  # type: ignore
categorize_as_income.description = "Categorize an uncategorized bank transaction as income/deposit (e.g., Stripe payouts)"  # type: ignore
categorize_as_income.parameters = {  # type: ignore
    "transaction_id": {
        "type": "string",
        "description": "ID of the uncategorized transaction (required)",
    },
    "account_id": {
        "type": "string",
        "description": "ID of the income account from chart of accounts (required)",
    },
    "deposit_to_account_id": {
        "type": "string",
        "description": "ID of the bank account receiving the deposit (required)",
    },
    "date": {
        "type": "string",
        "description": "Date of the deposit in YYYY-MM-DD format (required)",
    },
    "amount": {
        "type": "number",
        "description": "Amount of the deposit (required)",
    },
    "description": {
        "type": "string",
        "description": "Description of the income",
        "optional": True,
    },
    "customer_id": {
        "type": "string",
        "description": "ID of the customer",
        "optional": True,
    },
    "reference_number": {
        "type": "string",
        "description": "Reference number for the deposit",
        "optional": True,
    },
}

categorize_as_transfer.name = "categorize_as_transfer"  # type: ignore
categorize_as_transfer.description = "Categorize an uncategorized bank transaction as a fund transfer (e.g., credit card bill payment)"  # type: ignore
categorize_as_transfer.parameters = {  # type: ignore
    "transaction_id": {
        "type": "string",
        "description": "ID of the uncategorized transaction (required)",
    },
    "from_account_id": {
        "type": "string",
        "description": "ID of the source account, e.g., bank account (required)",
    },
    "to_account_id": {
        "type": "string",
        "description": "ID of the destination account, e.g., credit card (required)",
    },
    "date": {
        "type": "string",
        "description": "Date of the transfer in YYYY-MM-DD format (required)",
    },
    "amount": {
        "type": "number",
        "description": "Amount of the transfer (required)",
    },
    "description": {
        "type": "string",
        "description": "Description of the transfer",
        "optional": True,
    },
    "reference_number": {
        "type": "string",
        "description": "Reference number for the transfer",
        "optional": True,
    },
}

unmatch_transaction.name = "unmatch_transaction"  # type: ignore
unmatch_transaction.description = "Unmatch a categorized bank transaction, returning it to uncategorized status (to recategorize with correct account)"  # type: ignore
unmatch_transaction.parameters = {  # type: ignore
    "transaction_id": {
        "type": "string",
        "description": "ID of the categorized transaction to unmatch (required)",
    },
}

recategorize_expense.name = "recategorize_expense"  # type: ignore
recategorize_expense.description = "Recategorize an existing expense to a different expense account (change category)"  # type: ignore
recategorize_expense.parameters = {  # type: ignore
    "expense_id": {
        "type": "string",
        "description": "ID of the expense to recategorize (required)",
    },
    "account_id": {
        "type": "string",
        "description": "ID of the new expense account from chart of accounts (required)",
    },
}

create_account.name = "create_account"  # type: ignore
create_account.description = "Create a new account in the chart of accounts (expense category, income account, etc.)"  # type: ignore
create_account.parameters = {  # type: ignore
    "account_name": {
        "type": "string",
        "description": "Name of the account (required)",
    },
    "account_type": {
        "type": "string",
        "description": "Type of account (required)",
        "enum": [
            "expense", "income", "asset", "liability", "equity",
            "other_expense", "other_income", "cost_of_goods_sold",
            "accounts_receivable", "accounts_payable", "bank", "cash",
            "credit_card", "fixed_asset", "other_asset", "other_liability",
            "long_term_liability", "other_current_asset", "other_current_liability"
        ],
    },
    "description": {
        "type": "string",
        "description": "Description of the account",
        "optional": True,
    },
    "account_code": {
        "type": "string",
        "description": "Code for the account",
        "optional": True,
    },
    "parent_account_id": {
        "type": "string",
        "description": "ID of parent account for hierarchical structure",
        "optional": True,
    },
}
