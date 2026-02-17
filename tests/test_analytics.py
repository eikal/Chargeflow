"""Tests for analytics functions."""

import pytest
import pandas as pd
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from chargeflow.loaders import (
    load_transactions, load_chargebacks, load_orders
)
from chargeflow.transformers import (
    normalize_transactions, normalize_orders, match_chargebacks
)
from chargeflow.analytics import (
    daily_transaction_metrics,
    chargeback_analysis,
    chargeback_reason_analysis,
    failed_transaction_analysis,
    payment_method_performance,
    payment_provider_performance,
    generate_executive_summary
)


class TestDailyMetrics:
    """Test daily transaction metrics."""

    def test_daily_metrics_calculated(self, sample_data_files):
        """Test daily metrics are calculated."""
        txns, _ = load_transactions(sample_data_files['transactions'])
        df = normalize_transactions(txns)

        daily = daily_transaction_metrics(df)

        assert len(daily) > 0
        assert 'volume_usd' in daily.columns
        assert 'transaction_count' in daily.columns
        assert 'success_rate' in daily.columns

    def test_success_rate_values(self, sample_data_files):
        """Test success rates are between 0-100."""
        txns, _ = load_transactions(sample_data_files['transactions'])
        df = normalize_transactions(txns)

        daily = daily_transaction_metrics(df)

        assert (daily['success_rate'] >= 0).all()
        assert (daily['success_rate'] <= 100).all()


class TestChargebackAnalysis:
    """Test chargeback analysis."""

    def test_chargeback_by_method(self, sample_data_files):
        """Test chargebacks analyzed by payment method."""
        txns, _ = load_transactions(sample_data_files['transactions'])
        cbs, _ = load_chargebacks(sample_data_files['chargebacks'])
        txn_df = normalize_transactions(txns)
        matched = match_chargebacks(txn_df, cbs)

        analysis = chargeback_analysis(matched)

        assert len(analysis) > 0
        assert 'chargebacks' in analysis.columns
        assert 'transactions' in analysis.columns
        assert 'chargeback_rate' in analysis.columns

    def test_chargeback_rates_valid(self, sample_data_files):
        """Test chargeback rates are valid percentages."""
        txns, _ = load_transactions(sample_data_files['transactions'])
        cbs, _ = load_chargebacks(sample_data_files['chargebacks'])
        txn_df = normalize_transactions(txns)
        matched = match_chargebacks(txn_df, cbs)

        analysis = chargeback_analysis(matched)

        assert (analysis['chargeback_rate'] >= 0).all()
        assert (analysis['chargeback_rate'] <= 100).all()


class TestChargebackReasonAnalysis:
    """Test chargeback reason analysis."""

    def test_chargeback_reasons(self, sample_data_files):
        """Test chargebacks are analyzed by reason."""
        txns, _ = load_transactions(sample_data_files['transactions'])
        cbs, _ = load_chargebacks(sample_data_files['chargebacks'])
        txn_df = normalize_transactions(txns)
        matched = match_chargebacks(txn_df, cbs)

        analysis = chargeback_reason_analysis(matched)

        assert len(analysis) >= 0  # May be empty if no chargebacks
        if len(analysis) > 0:
            assert 'total_amount' in analysis.columns
            assert 'count' in analysis.columns


class TestFailedTransactionAnalysis:
    """Test failed transaction analysis."""

    def test_failed_transaction_detection(self, sample_data_files):
        """Test detection of failed transactions."""
        txns, _ = load_transactions(sample_data_files['transactions'])
        df = normalize_transactions(txns)

        analysis = failed_transaction_analysis(df)

        # May be empty if no failed transactions
        if len(analysis) > 0:
            assert 'count' in analysis.columns
            assert 'total_amount_usd' in analysis.columns

    def test_empty_failed_transactions(self):
        """Test handling of no failed transactions."""
        # Create valid transaction data with only completed status
        data = {
            'transaction_id': ['TXN001'],
            'status': ['completed'],
            'error_code': [None],
            'amount_usd': [100.0],
            'payment_type': ['credit_card']
        }
        df = pd.DataFrame(data)

        analysis = failed_transaction_analysis(df)

        # Should return empty DataFrame when no failures
        assert len(analysis) == 0


class TestPaymentMethodPerformance:
    """Test payment method performance."""

    def test_method_performance_calculated(self, sample_data_files):
        """Test payment method performance metrics."""
        txns, _ = load_transactions(sample_data_files['transactions'])
        df = normalize_transactions(txns)

        performance = payment_method_performance(df)

        assert len(performance) > 0
        assert 'volume_usd' in performance.columns
        assert 'success_rate' in performance.columns

    def test_method_success_rates_valid(self, sample_data_files):
        """Test success rates are valid percentages."""
        txns, _ = load_transactions(sample_data_files['transactions'])
        df = normalize_transactions(txns)

        performance = payment_method_performance(df)

        assert (performance['success_rate'] >= 0).all()
        assert (performance['success_rate'] <= 100).all()


class TestPaymentProviderPerformance:
    """Test payment provider performance."""

    def test_provider_performance_calculated(self, sample_data_files):
        """Test payment provider performance metrics."""
        txns, _ = load_transactions(sample_data_files['transactions'])
        df = normalize_transactions(txns)

        performance = payment_provider_performance(df)

        assert len(performance) > 0
        assert 'volume_usd' in performance.columns
        assert 'success_rate' in performance.columns


class TestExecutiveSummary:
    """Test executive summary generation."""

    def test_summary_generated(self, sample_data_files):
        """Test executive summary is generated."""
        txns, _ = load_transactions(sample_data_files['transactions'])
        cbs, _ = load_chargebacks(sample_data_files['chargebacks'])
        orders, _ = load_orders(sample_data_files['orders'])

        txn_df = normalize_transactions(txns)
        matched = match_chargebacks(txn_df, cbs)

        summary = generate_executive_summary(matched, matched, {})

        assert 'overview' in summary
        assert 'success_metrics' in summary
        assert 'chargeback_metrics' in summary
        assert summary['overview']['total_transactions'] == 5

    def test_summary_metrics_valid(self, sample_data_files):
        """Test summary metrics are valid."""
        txns, _ = load_transactions(sample_data_files['transactions'])
        cbs, _ = load_chargebacks(sample_data_files['chargebacks'])
        orders, _ = load_orders(sample_data_files['orders'])

        txn_df = normalize_transactions(txns)
        matched = match_chargebacks(txn_df, cbs)

        summary = generate_executive_summary(matched, matched, {})

        assert summary['success_metrics']['success_rate'] >= 0
        assert summary['success_metrics']['success_rate'] <= 100
        assert summary['chargeback_metrics']['chargeback_rate'] >= 0
        assert summary['chargeback_metrics']['chargeback_rate'] <= 100
