"""
Banking-related models for Zoho Books MCP Integration Server.
"""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from .base import BaseResponse


class BankAccount(BaseModel):
    """Model for a bank account."""
    account_id: str = Field(..., description="ID of the bank account")
    account_name: str = Field(..., description="Name of the bank account")
    account_type: str = Field(..., description="Type of account (bank, credit_card, cash)")
    currency_code: str = Field(..., description="Currency code (e.g., USD)")
    balance: float = Field(0.0, description="Current balance")
    bank_balance: float = Field(0.0, description="Bank balance from feeds")
    uncategorized_transactions: int = Field(0, description="Number of uncategorized transactions")
    is_active: bool = Field(True, description="Whether the account is active")


class BankTransaction(BaseModel):
    """Model for a bank transaction."""
    transaction_id: str = Field(..., description="ID of the transaction")
    date: str = Field(..., description="Transaction date")
    amount: float = Field(..., description="Transaction amount")
    payee: Optional[str] = Field(None, description="Payee name")
    description: Optional[str] = Field(None, description="Transaction description")
    status: str = Field(..., description="Transaction status")
    transaction_type: str = Field(..., description="Transaction type")
    debit_or_credit: str = Field(..., description="Whether debit or credit")
    account_id: str = Field(..., description="Bank account ID")
    account_name: str = Field(..., description="Bank account name")


class BankAccountResponse(BaseResponse):
    """Model for bank account API responses."""
    bankaccount: Optional[Dict[str, Any]] = Field(None, description="Bank account details")


class BankAccountsListResponse(BaseResponse):
    """Model for list bank accounts API response."""
    bankaccounts: Optional[List[Dict[str, Any]]] = Field(None, description="List of bank accounts")


class BankTransactionResponse(BaseResponse):
    """Model for bank transaction API responses."""
    banktransaction: Optional[Dict[str, Any]] = Field(None, description="Bank transaction details")


class BankTransactionsListResponse(BaseResponse):
    """Model for list bank transactions API response."""
    banktransactions: Optional[List[Dict[str, Any]]] = Field(None, description="List of bank transactions")


class CategorizeExpenseResponse(BaseResponse):
    """Model for categorize as expense API response."""
    expense: Optional[Dict[str, Any]] = Field(None, description="Created expense details")


class ChartOfAccountsResponse(BaseResponse):
    """Model for chart of accounts API response."""
    chartofaccounts: Optional[List[Dict[str, Any]]] = Field(None, description="List of accounts")


class CreateAccountResponse(BaseResponse):
    """Model for create account API response."""
    chart_of_account: Optional[Dict[str, Any]] = Field(None, description="Created account details")
