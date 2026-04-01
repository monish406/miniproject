"""
services/fraud_detector.py - Fraud Detection Service
"""

from models.card import CreditCard
from models.transaction import Transaction


class FraudDetector:
    HIGH_RISK_MERCHANTS = {"Unknown Vendor", "Casino Online", "Offshore Shop"}
    MAX_SINGLE_TXN_RATIO = 0.90  # Flag if >90% of credit limit
    MAX_AMOUNT_THRESHOLD = 4000.00  # Flat threshold for high-value alert

    def analyze(self, card: CreditCard, transaction: Transaction) -> tuple[bool, str]:
        """
        Run fraud checks. Returns (is_fraudulent, reason).
        """
        checks = [
            self._check_high_value(card, transaction),
            self._check_high_risk_merchant(transaction),
            self._check_suspicious_amount(transaction),
        ]
        for flagged, reason in checks:
            if flagged:
                return True, reason
        return False, ""

    def _check_high_value(self, card: CreditCard, transaction: Transaction) -> tuple[bool, str]:
        ratio = transaction.amount / card.credit_limit
        if ratio >= self.MAX_SINGLE_TXN_RATIO:
            return (
                True,
                f"Transaction amount (${transaction.amount:.2f}) is "
                f"{ratio*100:.1f}% of credit limit — flagged as suspicious.",
            )
        return False, ""

    def _check_high_risk_merchant(self, transaction: Transaction) -> tuple[bool, str]:
        if transaction.merchant in self.HIGH_RISK_MERCHANTS:
            return (
                True,
                f"Merchant '{transaction.merchant}' is on the high-risk list.",
            )
        return False, ""

    def _check_suspicious_amount(self, transaction: Transaction) -> tuple[bool, str]:
        if transaction.amount > self.MAX_AMOUNT_THRESHOLD:
            return (
                True,
                f"Transaction amount ${transaction.amount:.2f} exceeds "
                f"single-transaction limit of ${self.MAX_AMOUNT_THRESHOLD:.2f}.",
            )
        return False, ""