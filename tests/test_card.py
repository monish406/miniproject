"""
tests/test_card.py - Unit Tests for Credit Card Processing System
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from models.card import CreditCard
from models.transaction import Transaction, TransactionStatus
from services.fraud_detector import FraudDetector
from services.payment_processor import PaymentProcessor
from utils.logger import Logger


def make_card(number="4111111111111111", limit=5000.0, balance=0.0,
              month=12, year=2026, cvv="123"):
    return CreditCard(
        card_number=number,
        cardholder_name="Test User",
        expiry_month=month,
        expiry_year=year,
        cvv=cvv,
        credit_limit=limit,
        balance=balance,
    )


def make_txn(amount=100.0, merchant="TestMart"):
    return Transaction(amount=amount, merchant=merchant)


# ---- Card Validation Tests ----

def test_luhn_valid():
    card = make_card("4111111111111111")
    assert card.luhn_check(), "Luhn check should pass for valid card"
    print("PASS: test_luhn_valid")


def test_luhn_invalid():
    card = make_card("1234567890123456")
    assert not card.luhn_check(), "Luhn check should fail for invalid number"
    print("PASS: test_luhn_invalid")


def test_card_expired():
    card = make_card(month=1, year=2020)
    assert card.is_expired(), "Card should be expired"
    print("PASS: test_card_expired")


def test_card_not_expired():
    card = make_card(month=12, year=2030)
    assert not card.is_expired(), "Card should not be expired"
    print("PASS: test_card_not_expired")


def test_valid_cvv():
    card = make_card(cvv="123")
    assert card.is_valid_cvv(), "CVV should be valid"
    print("PASS: test_valid_cvv")


def test_invalid_cvv():
    card = make_card(cvv="12")
    assert not card.is_valid_cvv(), "CVV should be invalid"
    print("PASS: test_invalid_cvv")


def test_card_type_visa():
    card = make_card("4111111111111111")
    assert card.card_type == "Visa"
    print("PASS: test_card_type_visa")


def test_card_type_mastercard():
    card = make_card("5500005555555559")
    assert card.card_type == "MasterCard"
    print("PASS: test_card_type_mastercard")


def test_available_credit():
    card = make_card(limit=1000.0, balance=300.0)
    assert card.available_credit == 700.0
    print("PASS: test_available_credit")


def test_masked_number():
    card = make_card("4111111111111111")
    assert card.masked_number == "************1111"
    print("PASS: test_masked_number")


# ---- Transaction Tests ----

def test_transaction_approve():
    txn = make_txn()
    txn.approve()
    assert txn.status == TransactionStatus.APPROVED
    print("PASS: test_transaction_approve")


def test_transaction_decline():
    txn = make_txn()
    txn.decline("Insufficient funds")
    assert txn.status == TransactionStatus.DECLINED
    assert txn.failure_reason == "Insufficient funds"
    print("PASS: test_transaction_decline")


def test_transaction_flag():
    txn = make_txn()
    txn.flag("Suspicious activity")
    assert txn.status == TransactionStatus.FLAGGED
    print("PASS: test_transaction_flag")


# ---- Payment Processor Tests ----

def test_successful_payment():
    card = make_card(limit=1000.0)
    txn = make_txn(amount=200.0)
    processor = PaymentProcessor(FraudDetector(), Logger())
    result = processor.process_payment(card, txn)
    assert result["status"] == "APPROVED"
    assert card.balance == 200.0
    print("PASS: test_successful_payment")


def test_payment_exceeds_limit():
    card = make_card(limit=100.0)
    txn = make_txn(amount=500.0)
    processor = PaymentProcessor(FraudDetector(), Logger())
    result = processor.process_payment(card, txn)
    assert result["status"] == "DECLINED"
    print("PASS: test_payment_exceeds_limit")


def test_payment_invalid_card():
    card = make_card(number="1234567890123456")
    txn = make_txn(amount=50.0)
    processor = PaymentProcessor(FraudDetector(), Logger())
    result = processor.process_payment(card, txn)
    assert result["status"] == "DECLINED"
    print("PASS: test_payment_invalid_card")


def test_fraud_high_value():
    card = make_card(limit=1000.0)
    txn = make_txn(amount=950.0)  # 95% of limit
    processor = PaymentProcessor(FraudDetector(), Logger())
    result = processor.process_payment(card, txn)
    assert result["status"] == "FLAGGED"
    print("PASS: test_fraud_high_value")


def test_refund():
    card = make_card(limit=1000.0)
    txn = make_txn(amount=200.0)
    processor = PaymentProcessor(FraudDetector(), Logger())
    processor.process_payment(card, txn)
    result = processor.refund(card, txn)
    assert result["status"] == "REFUNDED"
    assert card.balance == 0.0
    print("PASS: test_refund")


# ---- Run All Tests ----

if __name__ == "__main__":
    tests = [
        test_luhn_valid,
        test_luhn_invalid,
        test_card_expired,
        test_card_not_expired,
        test_valid_cvv,
        test_invalid_cvv,
        test_card_type_visa,
        test_card_type_mastercard,
        test_available_credit,
        test_masked_number,
        test_transaction_approve,
        test_transaction_decline,
        test_transaction_flag,
        test_successful_payment,
        test_payment_exceeds_limit,
        test_payment_invalid_card,
        test_fraud_high_value,
        test_refund,
    ]

    passed = 0
    failed = 0
    print("\n" + "=" * 40)
    print("  RUNNING UNIT TESTS")
    print("=" * 40)
    for test in tests:
        try:
            test()
            passed += 1
        except AssertionError as e:
            print(f"FAIL: {test.__name__} — {e}")
            failed += 1

    print("=" * 40)
    print(f"  Results: {passed} passed, {failed} failed")
    print("=" * 40)