"""
models/transaction.py - Transaction Model
"""

import uuid
from datetime import datetime
from enum import Enum


class TransactionStatus(Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    DECLINED = "DECLINED"
    FLAGGED = "FLAGGED"
    REFUNDED = "REFUNDED"


class Transaction:
    def __init__(
        self,
        amount: float,
        merchant: str,
        currency: str = "USD",
        description: str = "",
    ):
        self.transaction_id = str(uuid.uuid4())[:8].upper()
        self.amount = round(amount, 2)
        self.merchant = merchant
        self.currency = currency
        self.description = description
        self.status = TransactionStatus.PENDING
        self.timestamp = datetime.now()
        self.failure_reason: str = ""

    def approve(self):
        self.status = TransactionStatus.APPROVED

    def decline(self, reason: str):
        self.status = TransactionStatus.DECLINED
        self.failure_reason = reason

    def flag(self, reason: str):
        self.status = TransactionStatus.FLAGGED
        self.failure_reason = reason

    def refund(self):
        if self.status == TransactionStatus.APPROVED:
            self.status = TransactionStatus.REFUNDED

    def to_dict(self) -> dict:
        return {
            "transaction_id": self.transaction_id,
            "amount": self.amount,
            "currency": self.currency,
            "merchant": self.merchant,
            "status": self.status.value,
            "timestamp": self.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            "failure_reason": self.failure_reason,
        }

    def __repr__(self):
        return (
            f"Transaction(id={self.transaction_id}, amount={self.currency} {self.amount:.2f}, "
            f"merchant={self.merchant}, status={self.status.value})"
        )