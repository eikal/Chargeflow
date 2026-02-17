"""Load data from JSON and CSV files."""

import json
import csv
from pathlib import Path
from typing import Tuple
from pydantic import ValidationError
from .models import Transaction, Chargeback, Order


def load_transactions(file_path: str) -> Tuple[list[Transaction], list[dict]]:
    """Load and validate transactions from JSON."""
    transactions = []
    errors = []

    try:
        with open(file_path, 'r') as f:
            data = json.load(f)
            if not isinstance(data, list):
                data = [data]

        for idx, record in enumerate(data):
            try:
                txn = Transaction(**record)
                transactions.append(txn)
            except ValidationError as e:
                errors.append({
                    'index': idx,
                    'record': record,
                    'error': str(e)
                })
    except FileNotFoundError:
        errors.append({'error': f'File not found: {file_path}'})
    except json.JSONDecodeError as e:
        errors.append({'error': f'Invalid JSON: {str(e)}'})

    return transactions, errors


def load_chargebacks(file_path: str) -> Tuple[list[Chargeback], list[dict]]:
    """Load and validate chargebacks from CSV."""
    chargebacks = []
    errors = []

    try:
        with open(file_path, 'r') as f:
            reader = csv.DictReader(f)
            for idx, record in enumerate(reader, 1):
                try:
                    # Convert numeric fields
                    record['amount'] = float(record.get('amount', 0))
                    cb = Chargeback(**record)
                    chargebacks.append(cb)
                except (ValidationError, ValueError) as e:
                    errors.append({
                        'row': idx,
                        'record': record,
                        'error': str(e)
                    })
    except FileNotFoundError:
        errors.append({'error': f'File not found: {file_path}'})

    return chargebacks, errors


def load_orders(file_path: str) -> Tuple[list[Order], list[dict]]:
    """Load and validate orders from JSON."""
    orders = []
    errors = []

    try:
        with open(file_path, 'r') as f:
            data = json.load(f)
            if not isinstance(data, list):
                data = [data]

        for idx, record in enumerate(data):
            try:
                order = Order(**record)
                orders.append(order)
            except ValidationError as e:
                errors.append({
                    'index': idx,
                    'record': record,
                    'error': str(e)
                })
    except FileNotFoundError:
        errors.append({'error': f'File not found: {file_path}'})
    except json.JSONDecodeError as e:
        errors.append({'error': f'Invalid JSON: {str(e)}'})

    return orders, errors


def check_data_quality(
    transactions: list[Transaction],
    chargebacks: list[Chargeback],
    orders: list[Order]
) -> dict:
    """Check data quality and return report."""
    report = {
        'total_records': len(transactions) + len(chargebacks) + len(orders),
        'total_transactions': len(transactions),
        'total_chargebacks': len(chargebacks),
        'total_orders': len(orders),
        'issues': []
    }

    # Check for duplicate transactions
    txn_ids = [t.transaction_id for t in transactions]
    duplicates = [id for id in set(txn_ids) if txn_ids.count(id) > 1]
    if duplicates:
        report['issues'].append({
            'type': 'duplicate_transactions',
            'count': len(duplicates),
            'ids': duplicates
        })

    # Check for orphaned chargebacks
    txn_id_set = set(txn_ids)
    orphaned = [
        c for c in chargebacks 
        if c.transaction_id not in txn_id_set
    ]
    if orphaned:
        report['issues'].append({
            'type': 'orphaned_chargebacks',
            'count': len(orphaned)
        })

    # Check for orphaned orders
    orphaned_orders = [
        o for o in orders 
        if o.transaction_id not in txn_id_set
    ]
    if orphaned_orders:
        report['issues'].append({
            'type': 'orphaned_orders',
            'count': len(orphaned_orders)
        })

    # Check amount mismatches
    order_by_txn = {o.transaction_id: o for o in orders}
    amount_mismatches = []
    for txn in transactions:
        if txn.transaction_id in order_by_txn:
            order = order_by_txn[txn.transaction_id]
            if abs(txn.amount - order.total_amount) > 0.01:
                amount_mismatches.append({
                    'transaction_id': txn.transaction_id,
                    'txn_amount': txn.amount,
                    'order_amount': order.total_amount
                })

    if amount_mismatches:
        report['issues'].append({
            'type': 'amount_mismatches',
            'count': len(amount_mismatches),
            'details': amount_mismatches
        })

    report['quality_score'] = 100 - (len(report['issues']) * 10)
    return report
