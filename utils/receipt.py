"""
utils/receipt.py - Receipt Generator
"""

from datetime import datetime
from models.card import CreditCard
from models.transaction import Transaction


def generate_receipt(card: CreditCard, transaction: Transaction) -> str:
    line = "-" * 36
    receipt = f"""
{line}
        PAYMENT RECEIPT
{line}
 Transaction ID : {transaction.transaction_id}
 Date & Time    : {transaction.timestamp.strftime("%d %b %Y  %H:%M:%S")}
 Merchant       : {transaction.merchant}
{line}
 Card Type      : {card.card_type}
 Card Number    : {card.masked_number}
 Cardholder     : {card.cardholder_name}
{line}
 Amount         : {transaction.currency} {transaction.amount:.2f}
 Status         : {transaction.status.value}
{line}
 Available Bal  : {transaction.currency} {card.available_credit:.2f}
{line}
      Thank you for your payment!
{line}
"""
    return receipt