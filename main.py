"""
Credit Card Processing System - Main Entry Point
"""

from services.payment_processor import PaymentProcessor
from services.fraud_detector import FraudDetector
from models.card import CreditCard
from models.transaction import Transaction
from utils.logger import Logger


def main():
    logger = Logger()
    fraud_detector = FraudDetector()
    processor = PaymentProcessor(fraud_detector, logger)

    print("=" * 50)
    print("   CREDIT CARD PROCESSING SYSTEM")
    print("=" * 50)

    # --- Test Case 1: Valid Transaction ---
    card1 = CreditCard(
        card_number="4111111111111111",
        cardholder_name="Alice Johnson",
        expiry_month=12,
        expiry_year=2026,
        cvv="123",
        credit_limit=5000.00,
    )
    txn1 = Transaction(amount=250.00, merchant="Amazon", currency="USD")
    result1 = processor.process_payment(card1, txn1)
    print(f"\n[Transaction 1] Status: {result1['status']} | Message: {result1['message']}")

    # --- Test Case 2: Declined (Exceeds Limit) ---
    card2 = CreditCard(
        card_number="5500005555555559",
        cardholder_name="Bob Smith",
        expiry_month=6,
        expiry_year=2025,
        cvv="456",
        credit_limit=100.00,
    )
    txn2 = Transaction(amount=500.00, merchant="Apple Store", currency="USD")
    result2 = processor.process_payment(card2, txn2)
    print(f"\n[Transaction 2] Status: {result2['status']} | Message: {result2['message']}")

    # --- Test Case 3: Fraud Detection ---
    card3 = CreditCard(
        card_number="4111111111111111",
        cardholder_name="Alice Johnson",
        expiry_month=12,
        expiry_year=2026,
        cvv="123",
        credit_limit=5000.00,
    )
    txn3 = Transaction(amount=4999.99, merchant="Unknown Vendor", currency="USD")
    result3 = processor.process_payment(card3, txn3)
    print(f"\n[Transaction 3] Status: {result3['status']} | Message: {result3['message']}")

    # --- Test Case 4: Invalid Card Number ---
    card4 = CreditCard(
        card_number="1234567890123456",
        cardholder_name="Charlie Brown",
        expiry_month=1,
        expiry_year=2024,
        cvv="789",
        credit_limit=2000.00,
    )
    txn4 = Transaction(amount=100.00, merchant="eBay", currency="USD")
    result4 = processor.process_payment(card4, txn4)
    print(f"\n[Transaction 4] Status: {result4['status']} | Message: {result4['message']}")

    print("\n" + "=" * 50)
    print("   TRANSACTION REPORT")
    print("=" * 50)
    processor.print_report()


if __name__ == "__main__":
    main()