import uuid
from typing import Dict, Optional

# Simulated Transaction Database
TRANSACTIONS = {
    # Scenario 1 - Safe
    "txn_12345": {
        "transaction_id": "txn_12345",
        "customer_id": "cust_001",
        "amount": 150.00,
        "currency": "USD",
        "status": "FAILED",
        "payment_method": "CREDIT_CARD",
        "merchant": "TechStore Inc.",
        "timestamp": "2023-10-25T14:30:00Z",
        "refund_status": "NONE",
        "risk_score": 0.1
    },
    # Scenario 2 - Duplicate
    "txn_12346": {
        "transaction_id": "txn_12346",
        "customer_id": "cust_002",
        "amount": 89.99,
        "currency": "USD",
        "status": "COMPLETED",
        "payment_method": "DEBIT_CARD",
        "merchant": "BookHaven",
        "timestamp": "2023-10-26T09:15:00Z",
        "refund_status": "NONE",
        "risk_score": 0.05
    },
    # Scenario 3 - Refund
    "txn_12347": {
        "transaction_id": "txn_12347",
        "customer_id": "cust_003",
        "amount": 200.00,
        "currency": "USD",
        "status": "COMPLETED",
        "payment_method": "UPI",
        "merchant": "FoodMart",
        "timestamp": "2023-10-27T10:00:00Z",
        "refund_status": "PENDING",
        "risk_score": 0.02
    },
    # Scenario 4 - Suspicious
    "txn_99999": {
        "transaction_id": "txn_99999",
        "customer_id": "cust_004",
        "amount": 2500.00,
        "currency": "USD",
        "status": "COMPLETED",
        "payment_method": "CREDIT_CARD",
        "merchant": "LuxuryGoods Ltd.",
        "timestamp": "2023-10-27T18:45:00Z",
        "refund_status": "NONE",
        "risk_score": 0.95  # Suspicious
    },
    # Duplicate base transaction for testing
    "txn_11111": {
        "transaction_id": "txn_11111",
        "customer_id": "cust_002",
        "amount": 89.99,
        "currency": "USD",
        "status": "COMPLETED",
        "payment_method": "DEBIT_CARD",
        "merchant": "BookHaven",
        "timestamp": "2023-10-26T09:10:00Z",
        "refund_status": "NONE",
        "risk_score": 0.05
    }
}

CUSTOMERS = {
    "cust_001": {"customer_id": "cust_001", "name": "Alice Smith", "email": "alice@example.com", "tier": "STANDARD"},
    "cust_002": {"customer_id": "cust_002", "name": "Bob Johnson", "email": "bob@example.com", "tier": "PREMIUM"},
    "cust_003": {"customer_id": "cust_003", "name": "Charlie Brown", "email": "charlie@example.com", "tier": "STANDARD"},
    "cust_004": {"customer_id": "cust_004", "name": "Diana Prince", "email": "diana@example.com", "tier": "PREMIUM"}
}

def get_transaction(transaction_id: str) -> Optional[Dict]:
    return TRANSACTIONS.get(transaction_id)

def get_customer(customer_id: str) -> Optional[Dict]:
    return CUSTOMERS.get(customer_id)

def get_transactions_by_customer(customer_id: str) -> list[Dict]:
    return [t for t in TRANSACTIONS.values() if t["customer_id"] == customer_id]
