"""Tests for data transformers."""

import pytest
import pandas as pd
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from chargeflow.loaders import (
    load_transactions, load_chargebacks, load_orders
)
from chargeflow.transformers import (
    normalize_transactions, normalize_orders, match_chargebacks,
    calculate_success_rates, convert_to_usd,
    get_transformation_summary
)


class TestNormalizeTransactions:
    """Test transaction normalization."""

    def test_normalize_transactions(self, sample_data_files):
        """Test normalizing transactions to DataFrame."""
        txns, _ = load_transactions(sample_data_files['transactions'])
        df = normalize_transactions(txns)

        assert len(df) == 5
        assert 'transaction_id' in df.columns
        assert 'amount_usd' in df.columns
        assert df['amount_usd'].sum() > 0

    def test_currency_conversion_to_usd(self, sample_data_files):
        """Test currency is converted to USD."""
        txns, _ = load_transactions(sample_data_files['transactions'])
        df = normalize_transactions(txns)

        # All should be converted
        assert (df['amount_usd'] > 0).all()
        assert df['amount_usd'].dtype == float


class TestNormalizeOrders:
    """Test order normalization."""

    def test_normalize_orders(self, sample_data_files):
        """Test normalizing orders to DataFrame."""
        orders, _ = load_orders(sample_data_files['orders'])
        if len(orders) > 0:
            df = normalize_orders(orders)
            assert len(df) > 0
            assert 'order_id' in df.columns
            assert 'total_amount' in df.columns
        else:
            # Skip if no orders loaded
            pass


class TestMatchChargebacks:
    """Test chargeback matching."""

    def test_match_chargebacks(self, sample_data_files):
        """Test matching chargebacks to transactions."""
        txns, _ = load_transactions(sample_data_files['transactions'])
        cbs, _ = load_chargebacks(sample_data_files['chargebacks'])
        txn_df = normalize_transactions(txns)

        matched = match_chargebacks(txn_df, cbs)

        assert len(matched) == 5
        assert 'is_chargebacked' in matched.columns
        chargebacked_count = matched['is_chargebacked'].sum()
        assert chargebacked_count == 3

    def test_chargebacks_with_no_matches(self, sample_data_files):
        """Test when chargebacks don't match transactions."""
        txns, _ = load_transactions(sample_data_files['transactions'])
        txn_df = normalize_transactions(txns)
        
        # Empty chargebacks
        if len(txn_df) > 0:
            matched = match_chargebacks(txn_df, [])
            assert len(matched) == len(txn_df)
            assert matched['is_chargebacked'].sum() == 0


class TestSuccessRates:
    """Test success rate calculations."""

    def test_calculate_success_rates(self, sample_data_files):
        """Test calculating success rates by payment method."""
        txns, _ = load_transactions(sample_data_files['transactions'])
        df = normalize_transactions(txns)

        rates = calculate_success_rates(df)

        assert len(rates) > 0
        assert 'success_rate' in rates.columns
        assert (rates['success_rate'] >= 0).all()
        assert (rates['success_rate'] <= 100).all()


class TestConvertToUSD:
    """Test currency conversion."""

    def test_usd_conversion(self):
        """Test USD conversion (1:1 ratio)."""
        result = convert_to_usd(100.0, 'USD')
        assert result == 100.0

    def test_eur_conversion(self):
        """Test EUR conversion."""
        result = convert_to_usd(100.0, 'EUR')
        assert abs(result - 110.0) < 0.01

    def test_gbp_conversion(self):
        """Test GBP conversion."""
        result = convert_to_usd(100.0, 'GBP')
        assert result == 127.0

    def test_unknown_currency_defaults(self):
        """Test unknown currency defaults to 1:1."""
        result = convert_to_usd(100.0, 'UNKNOWN')
        assert result == 100.0


class TestTransformationSummary:
    """Test transformation summary."""

    def test_summary_generation(self, sample_data_files):
        """Test generating transformation summary."""
        txns, _ = load_transactions(sample_data_files['transactions'])
        cbs, _ = load_chargebacks(sample_data_files['chargebacks'])
        orders, _ = load_orders(sample_data_files['orders'])

        txn_df = normalize_transactions(txns)
        if len(orders) > 0:
            order_df = normalize_orders(orders)
        else:
            order_df = pd.DataFrame(columns=['transaction_id', 'total_amount', 'item_count'])

        summary = get_transformation_summary(txn_df, order_df, cbs)

        assert summary['total_transactions'] > 0
        assert summary['total_volume_usd'] > 0
        assert 'date_range' in summary
