"""
models/card.py - Credit Card Model
"""

import re
from datetime import datetime


class CreditCard:
    CARD_TYPES = {
        "4": "Visa",
        "51": "MasterCard",
        "52": "MasterCard",
        "53": "MasterCard",
        "54": "MasterCard",
        "55": "MasterCard",
        "34": "AmericanExpress",
        "37": "AmericanExpress",
        "6011": "Discover",
    }

    def __init__(
        self,
        card_number: str,
        cardholder_name: str,
        expiry_month: int,
        expiry_year: int,
        cvv: str,
        credit_limit: float,
        balance: float = 0.0,
    ):
        self.card_number = card_number.replace(" ", "")
        self.cardholder_name = cardholder_name
        self.expiry_month = expiry_month
        self.expiry_year = expiry_year
        self.cvv = cvv
        self.credit_limit = credit_limit
        self.balance = balance

    @property
    def masked_number(self) -> str:
        """Returns masked card number: **** **** **** 1234"""
        return "*" * 12 + self.card_number[-4:]

    @property
    def available_credit(self) -> float:
        return self.credit_limit - self.balance

    @property
    def card_type(self) -> str:
        for prefix, name in self.CARD_TYPES.items():
            if self.card_number.startswith(prefix):
                return name
        return "Unknown"

    def is_expired(self) -> bool:
        now = datetime.now()
        exp = datetime(self.expiry_year, self.expiry_month, 1)
        return exp < datetime(now.year, now.month, 1)

    def luhn_check(self) -> bool:
        """Validate card number using Luhn Algorithm."""
        digits = [int(d) for d in self.card_number if d.isdigit()]
        if len(digits) < 13 or len(digits) > 19:
            return False
        total = 0
        reverse = digits[::-1]
        for i, digit in enumerate(reverse):
            if i % 2 == 1:
                digit *= 2
                if digit > 9:
                    digit -= 9
            total += digit
        return total % 10 == 0

    def is_valid_cvv(self) -> bool:
        amex = self.card_type == "AmericanExpress"
        return len(self.cvv) == (4 if amex else 3) and self.cvv.isdigit()

    def validate(self) -> tuple[bool, str]:
        """Run all card validations. Returns (is_valid, reason)."""
        if not self.card_number.isdigit():
            return False, "Card number must contain only digits."
        if not self.luhn_check():
            return False, "Invalid card number (Luhn check failed)."
        if self.is_expired():
            return False, f"Card expired on {self.expiry_month}/{self.expiry_year}."
        if not self.is_valid_cvv():
            return False, "Invalid CVV."
        if self.credit_limit <= 0:
            return False, "Invalid credit limit."
        return True, "Card is valid."

    def __repr__(self):
        return (
            f"CreditCard(type={self.card_type}, number={self.masked_number}, "
            f"holder={self.cardholder_name}, limit=${self.credit_limit:.2f})"
        )