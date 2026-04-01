"""
services/payment_processor.py - Core Payment Processing Service
"""

from models.card import CreditCard
from models.transaction import Transaction, TransactionStatus
from services.fraud_detector import FraudDetector
from utils.logger import Logger
from utils.receipt import generate_receipt


class PaymentProcessor:
    def __init__(self, fraud_detector: FraudDetector, logger: Logger):
        self.fraud_detector = fraud_detector
        self.logger = logger
        self.transactions: list[Transaction] = []

    def process_payment(self, card: CreditCard, transaction: Transaction) -> dict:
        """
        Full payment processing pipeline:
        1. Validate card
        2. Check credit limit
        3. Fraud detection
        4. Authorize & capture
        """
        self.logger.info(
            f"Processing TXN#{transaction.transaction_id} | "
            f"Card: {card.masked_number} | Amount: ${transaction.amount:.2f}"
        )

        # Step 1: Card Validation
        is_valid, reason = card.validate()
        if not is_valid:
            transaction.decline(reason)
            self.logger.warning(f"Card validation failed: {reason}")
            self.transactions.append(transaction)
            return self._result(transaction, reason)

        # Step 2: Credit Limit Check
        if transaction.amount > card.available_credit:
            reason = (
                f"Insufficient credit. Available: ${card.available_credit:.2f}, "
                f"Required: ${transaction.amount:.2f}"
            )
            transaction.decline(reason)
            self.logger.warning(f"Credit limit exceeded: {reason}")
            self.transactions.append(transaction)
            return self._result(transaction, reason)

        # Step 3: Fraud Detection
        is_fraudulent, fraud_reason = self.fraud_detector.analyze(card, transaction)
        if is_fraudulent:
            transaction.flag(fraud_reason)
            self.logger.error(f"Fraud detected: {fraud_reason}")
            self.transactions.append(transaction)
            return self._result(transaction, fraud_reason)

        # Step 4: Authorize & Capture
        card.balance += transaction.amount
        transaction.approve()
        receipt = generate_receipt(card, transaction)
        self.logger.info(f"Transaction APPROVED. New balance: ${card.balance:.2f}")
        self.transactions.append(transaction)
        return self._result(transaction, "Payment approved successfully.", receipt)

    def refund(self, card: CreditCard, transaction: Transaction) -> dict:
        """Process a refund for an approved transaction."""
        if transaction.status != TransactionStatus.APPROVED:
            return {"status": "ERROR", "message": "Only approved transactions can be refunded."}
        card.balance = max(0, card.balance - transaction.amount)
        transaction.refund()
        self.logger.info(f"Refund processed for TXN#{transaction.transaction_id}")
        return {"status": "REFUNDED", "message": f"Refund of ${transaction.amount:.2f} processed."}

    def print_report(self):
        """Print a summary report of all transactions."""
        total = len(self.transactions)
        approved = sum(1 for t in self.transactions if t.status == TransactionStatus.APPROVED)
        declined = sum(1 for t in self.transactions if t.status == TransactionStatus.DECLINED)
        flagged = sum(1 for t in self.transactions if t.status == TransactionStatus.FLAGGED)
        total_amount = sum(
            t.amount for t in self.transactions if t.status == TransactionStatus.APPROVED
        )

        print(f"\n  Total Transactions : {total}")
        print(f"  Approved           : {approved}")
        print(f"  Declined           : {declined}")
        print(f"  Flagged (Fraud)    : {flagged}")
        print(f"  Total Processed    : ${total_amount:.2f}")
        print()
        for txn in self.transactions:
            print(f"  [{txn.status.value:10s}] TXN#{txn.transaction_id} | "
                  f"${txn.amount:.2f} @ {txn.merchant}")

    @staticmethod
    def _result(transaction: Transaction, message: str, receipt: str = "") -> dict:
        return {
            "status": transaction.status.value,
            "message": message,
            "transaction_id": transaction.transaction_id,
            "receipt": receipt,
        }