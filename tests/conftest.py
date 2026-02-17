"""Test fixtures and configuration."""

import pytest
import json
import csv
from datetime import datetime, timedelta
from pathlib import Path
import sys

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from chargeflow.models import (
    Transaction, Chargeback, Order, OrderItem, PaymentMethod,
    TransactionStatus, PaymentMethodType
)


@pytest.fixture
def sample_transaction():
    """Create a sample valid transaction."""
    return {
        'transaction_id': 'TXN001',
        'order_id': 'ORD001',
        'timestamp': (datetime.now() - timedelta(days=1)).isoformat(),
        'amount': 100.00,
        'currency': 'USD',
        'status': 'completed',
        'payment_method': {
            'type': 'credit_card',
            'provider': 'Visa'
        }
    }


@pytest.fixture
def sample_transactions(sample_transaction):
    """Create multiple sample transactions."""
    transactions = []
    for i in range(1, 6):
        txn = sample_transaction.copy()
        txn['transaction_id'] = f'TXN{i:03d}'
        txn['order_id'] = f'ORD{i:03d}'
        txn['amount'] = 50.00 + (i * 10)
        transactions.append(txn)
    return transactions


@pytest.fixture
def sample_chargeback():
    """Create a sample valid chargeback."""
    return {
        'chargeback_id': 'CB001',
        'transaction_id': 'TXN001',
        'amount': 100.00,
        'reason_code': 'fraudulent_transaction',
        'dispute_date': (datetime.now() - timedelta(days=5)).isoformat(),
        'status': 'open'
    }


@pytest.fixture
def sample_chargebacks(sample_chargeback):
    """Create multiple sample chargebacks."""
    chargebacks = []
    for i in range(1, 4):
        cb = sample_chargeback.copy()
        cb['chargeback_id'] = f'CB{i:03d}'
        cb['transaction_id'] = f'TXN{i:03d}'
        chargebacks.append(cb)
    return chargebacks


@pytest.fixture
def sample_order():
    """Create a sample valid order."""
    return {
        'order_id': 'ORD001',
        'transaction_id': 'TXN001',
        'order_date': (datetime.now() - timedelta(days=2)).isoformat(),
        'items': [
            {
                'product_id': 'PROD001',
                'quantity': 2,
                'unit_price': 40.00,
                'tax_amount': 10.00
            },
            {
                'product_id': 'PROD002',
                'quantity': 1,
                'unit_price': 10.00,
                'tax_amount': 0.00
            }
        ],
        'total_amount': 100.00,
        'currency': 'USD'
    }


@pytest.fixture
def sample_orders(sample_order):
    """Create multiple sample orders."""
    orders = []
    for i in range(1, 4):
        order = sample_order.copy()
        order['order_id'] = f'ORD{i:03d}'
        order['transaction_id'] = f'TXN{i:03d}'
        order['order_date'] = (datetime.now() - timedelta(days=2)).isoformat()
        order['items'] = [
            {
                'product_id': f'PROD{i:03d}',
                'quantity': 2,
                'unit_price': 35.00 + (i * 5),
                'tax_amount': 10.00 + i
            }
        ]
        order['total_amount'] = 90.00 + (i * 10)
        order['currency'] = 'USD'
        orders.append(order.copy())
    return orders


@pytest.fixture
def temp_data_dir(tmp_path):
    """Create temporary directory with sample data files."""
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    return data_dir


@pytest.fixture
def sample_data_files(temp_data_dir, sample_transactions, sample_chargebacks, sample_orders):
    """Create temporary data files."""
    # Write transactions.json
    txn_file = temp_data_dir / "transactions.json"
    with open(txn_file, 'w') as f:
        json.dump(sample_transactions, f)

    # Write chargebacks.csv
    cb_file = temp_data_dir / "chargebacks.csv"
    # Map sample chargebacks to CSV format
    csv_chargebacks = []
    for cb in sample_chargebacks:
        csv_chargebacks.append({
            'chargeback_id': cb.get('chargeback_id', ''),
            'transaction_id': cb.get('transaction_id', ''),
            'amount': cb.get('amount', 0),
            'reason_code': cb.get('reason_code', ''),
            'dispute_date': cb.get('dispute_date', ''),
            'status': cb.get('status', '')
        })
    
    with open(cb_file, 'w', newline='') as f:
        fieldnames = ['chargeback_id', 'transaction_id', 'amount', 'reason_code', 'dispute_date', 'status']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(csv_chargebacks)

    # Write orders.json
    order_file = temp_data_dir / "orders.json"
    with open(order_file, 'w') as f:
        json.dump(sample_orders, f)

    return {
        'transactions': str(txn_file),
        'chargebacks': str(cb_file),
        'orders': str(order_file)
    }
