"""Transform and normalize data."""

import pandas as pd
from datetime import datetime
from typing import Optional
from .models import Transaction, Order, Chargeback

CURRENCY_RATES = {
    'USD': 1.0,
    'EUR': 1.10,
    'GBP': 1.27,
    'JPY': 0.0068,
    'AUD': 0.67,
    'CAD': 0.73,
    'CHF': 1.12
}


def normalize_transactions(transactions: list[Transaction]) -> pd.DataFrame:
    """Convert transactions to normalized DataFrame."""
    records = []
    for txn in transactions:
        record = {
            'transaction_id': txn.transaction_id,
            'order_id': txn.order_id,
            'timestamp': txn.timestamp,
            'amount': txn.amount,
            'currency': txn.currency,
            'amount_usd': convert_to_usd(txn.amount, txn.currency),
            'status': txn.status.value,
            'payment_type': txn.payment_method.type.value,
            'payment_provider': txn.payment_method.provider,
            'error_code': txn.error_code
        }
        records.append(record)

    df = pd.DataFrame(records)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df['date'] = df['timestamp'].dt.date
    return df


def normalize_orders(orders: list[Order]) -> pd.DataFrame:
    """Convert orders to normalized DataFrame."""
    records = []
    for order in orders:
        record = {
            'order_id': order.order_id,
            'transaction_id': order.transaction_id,
            'order_date': order.order_date,
            'total_amount': order.total_amount,
            'currency': order.currency,
            'item_count': len(order.items)
        }
        records.append(record)

    df = pd.DataFrame(records)
    df['order_date'] = pd.to_datetime(df['order_date'])
    return df


def match_chargebacks(
    transactions_df: pd.DataFrame,
    chargebacks: list[Chargeback]
) -> pd.DataFrame:
    """Match chargebacks to transactions."""
    chargeback_records = []
    for cb in chargebacks:
        chargeback_records.append({
            'transaction_id': cb.transaction_id,
            'chargeback_id': cb.chargeback_id,
            'chargeback_amount': cb.amount,
            'reason_code': cb.reason_code,
            'dispute_date': cb.dispute_date,
            'chargeback_status': cb.status
        })

    # Handle empty chargebacks case
    if not chargeback_records:
        matched = transactions_df.copy()
        matched['is_chargebacked'] = False
        return matched

    cb_df = pd.DataFrame(chargeback_records)
    matched = transactions_df.merge(
        cb_df,
        on='transaction_id',
        how='left'
    )
    matched['is_chargebacked'] = matched['chargeback_id'].notna()
    return matched


def calculate_success_rates(
    transactions_df: pd.DataFrame
) -> pd.DataFrame:
    """Calculate success rates by payment method."""
    success_by_method = transactions_df.groupby('payment_type').agg({
        'transaction_id': 'count',
        'status': lambda x: (x == 'completed').sum()
    }).rename(columns={
        'transaction_id': 'total',
        'status': 'successful'
    })

    success_by_method['success_rate'] = (
        success_by_method['successful'] / success_by_method['total'] * 100
    )
    return success_by_method


def convert_to_usd(amount: float, currency: str) -> float:
    """Convert amount to USD."""
    rate = CURRENCY_RATES.get(currency, 1.0)
    return amount * rate


def enrich_with_orders(
    transactions_df: pd.DataFrame,
    orders_df: pd.DataFrame
) -> pd.DataFrame:
    """Enrich transactions with order details."""
    enriched = transactions_df.merge(
        orders_df[['transaction_id', 'total_amount', 'item_count']],
        on='transaction_id',
        how='left',
        suffixes=('_txn', '_order')
    )

    # Validate amount matching
    amount_match = enriched.groupby('transaction_id').apply(
        lambda x: abs(x['amount'].iloc[0] - x['total_amount'].iloc[0]) < 0.01
        if not x['total_amount'].isna().all() else True
    )

    enriched['amount_verified'] = enriched['transaction_id'].map(amount_match)
    return enriched


def get_transformation_summary(
    transactions_df: pd.DataFrame,
    orders_df: pd.DataFrame,
    chargebacks: list[Chargeback]
) -> dict:
    """Generate transformation summary statistics."""
    total_amount_usd = transactions_df['amount_usd'].sum()
    completed_txns = (transactions_df['status'] == 'completed').sum()
    total_txns = len(transactions_df)

    success_rate = (completed_txns / total_txns * 100) if total_txns > 0 else 0
    chargeback_rate = (
        len(chargebacks) / total_txns * 100
    ) if total_txns > 0 else 0

    summary = {
        'total_transactions': total_txns,
        'completed_transactions': int(completed_txns),
        'total_volume_usd': float(total_amount_usd),
        'success_rate': float(success_rate),
        'chargeback_rate': float(chargeback_rate),
        'total_orders': len(orders_df),
        'unique_payment_methods': transactions_df['payment_type'].nunique(),
        'date_range': {
            'start': transactions_df['timestamp'].min().isoformat(),
            'end': transactions_df['timestamp'].max().isoformat()
        }
    }
    return summary
