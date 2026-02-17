"""Calculate business metrics and analytics."""

import pandas as pd
from .models import Transaction


def daily_transaction_metrics(transactions_df: pd.DataFrame) -> pd.DataFrame:
    """Calculate daily transaction metrics."""
    daily = transactions_df.groupby('date').agg({
        'amount_usd': ['sum', 'count', 'mean'],
        'status': lambda x: (x == 'completed').sum()
    }).round(2)

    daily.columns = ['volume_usd', 'transaction_count', 'avg_amount', 'successful']
    daily['success_rate'] = (daily['successful'] / daily['transaction_count'] * 100).round(2)
    daily['failed'] = daily['transaction_count'] - daily['successful']

    return daily


def chargeback_analysis(
    matched_df: pd.DataFrame
) -> pd.DataFrame:
    """Analyze chargebacks by payment method."""
    chargeback_by_method = matched_df.groupby('payment_type').agg({
        'is_chargebacked': lambda x: x.sum(),
        'transaction_id': 'count'
    }).round(2)

    chargeback_by_method.columns = ['chargebacks', 'transactions']
    chargeback_by_method['chargeback_rate'] = (
        chargeback_by_method['chargebacks'] / 
        chargeback_by_method['transactions'] * 100
    ).round(2)

    return chargeback_by_method


def chargeback_reason_analysis(
    matched_df: pd.DataFrame
) -> pd.DataFrame:
    """Analyze chargebacks by reason code."""
    chargeback_by_reason = matched_df[
        matched_df['is_chargebacked']
    ].groupby('reason_code').agg({
        'chargeback_amount': ['sum', 'count', 'mean']
    }).round(2)

    chargeback_by_reason.columns = ['total_amount', 'count', 'avg_amount']
    chargeback_by_reason = chargeback_by_reason.sort_values(
        'count', ascending=False
    )

    return chargeback_by_reason


def failed_transaction_analysis(
    transactions_df: pd.DataFrame
) -> pd.DataFrame:
    """Analyze failed transactions."""
    failed = transactions_df[transactions_df['status'] != 'completed']

    if len(failed) == 0:
        return pd.DataFrame()

    analysis = failed.groupby('error_code').agg({
        'transaction_id': 'count',
        'amount_usd': 'sum',
        'payment_type': lambda x: x.mode()[0] if len(x.mode()) > 0 else 'unknown'
    }).round(2)

    analysis.columns = ['count', 'total_amount_usd', 'most_common_method']
    analysis = analysis.sort_values('count', ascending=False)

    return analysis


def payment_method_performance(
    transactions_df: pd.DataFrame
) -> pd.DataFrame:
    """Analyze performance by payment method."""
    performance = transactions_df.groupby('payment_type').agg({
        'amount_usd': ['sum', 'count', 'mean'],
        'status': lambda x: (x == 'completed').sum()
    }).round(2)

    performance.columns = ['volume_usd', 'count', 'avg_amount', 'successful']
    performance['success_rate'] = (
        performance['successful'] / performance['count'] * 100
    ).round(2)

    performance['failed'] = performance['count'] - performance['successful']
    return performance


def payment_provider_performance(
    transactions_df: pd.DataFrame
) -> pd.DataFrame:
    """Analyze performance by payment provider."""
    provider_perf = transactions_df.groupby('payment_provider').agg({
        'amount_usd': ['sum', 'count'],
        'status': lambda x: (x == 'completed').sum()
    }).round(2)

    provider_perf.columns = ['volume_usd', 'count', 'successful']
    provider_perf['success_rate'] = (
        provider_perf['successful'] / provider_perf['count'] * 100
    ).round(2)

    return provider_perf


def generate_executive_summary(
    transactions_df: pd.DataFrame,
    chargebacks_df: pd.DataFrame,
    analytics_results: dict
) -> dict:
    """Generate executive summary."""
    total_txns = len(transactions_df)
    completed_txns = (transactions_df['status'] == 'completed').sum()
    total_volume = transactions_df['amount_usd'].sum()
    chargeback_count = chargebacks_df['is_chargebacked'].sum()

    success_rate = (completed_txns / total_txns * 100) if total_txns > 0 else 0
    chargeback_rate = (chargeback_count / total_txns * 100) if total_txns > 0 else 0

    # Find top payment method
    top_method = (
        transactions_df['payment_type'].value_counts().index[0]
        if len(transactions_df) > 0 else 'N/A'
    )

    summary = {
        'overview': {
            'total_transactions': int(total_txns),
            'total_volume_usd': float(total_volume),
            'report_date': pd.Timestamp.now().isoformat()
        },
        'success_metrics': {
            'completed_transactions': int(completed_txns),
            'failed_transactions': int(total_txns - completed_txns),
            'success_rate': float(success_rate)
        },
        'chargeback_metrics': {
            'chargebacks': int(chargeback_count),
            'chargeback_rate': float(chargeback_rate)
        },
        'top_payment_method': str(top_method),
        'payment_methods': list(transactions_df['payment_type'].unique())
    }

    return summary
