"""Tests for data models."""

import pytest
from datetime import datetime, timedelta
from pydantic import ValidationError
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from chargeflow.models import (
    Transaction, Chargeback, Order, OrderItem, PaymentMethod,
    TransactionStatus, PaymentMethodType
)


class TestPaymentMethod:
    """Test PaymentMethod model."""

    def test_valid_payment_method(self):
        """Test creating valid payment method."""
        pm = PaymentMethod(type='credit_card', provider='Visa')
        assert pm.type == PaymentMethodType.CREDIT_CARD
        assert pm.provider == 'Visa'

    def test_invalid_provider_empty(self):
        """Test empty provider raises error."""
        with pytest.raises(ValidationError):
            PaymentMethod(type='credit_card', provider='')

    def test_invalid_provider_whitespace(self):
        """Test whitespace-only provider raises error."""
        with pytest.raises(ValidationError):
            PaymentMethod(type='credit_card', provider='   ')


class TestTransaction:
    """Test Transaction model."""

    def test_valid_transaction(self, sample_transaction):
        """Test creating valid transaction."""
        txn = Transaction(**sample_transaction)
        assert txn.transaction_id == 'TXN001'
        assert txn.amount == 100.00
        assert txn.status == TransactionStatus.COMPLETED

    def test_negative_amount_invalid(self, sample_transaction):
        """Test negative amount raises error."""
        sample_transaction['amount'] = -50.0
        with pytest.raises(ValidationError):
            Transaction(**sample_transaction)

    def test_zero_amount_invalid(self, sample_transaction):
        """Test zero amount raises error."""
        sample_transaction['amount'] = 0.0
        with pytest.raises(ValidationError):
            Transaction(**sample_transaction)

    def test_invalid_currency(self, sample_transaction):
        """Test invalid currency code raises error."""
        sample_transaction['currency'] = 'XYZ'
        with pytest.raises(ValidationError):
            Transaction(**sample_transaction)

    def test_future_timestamp_invalid(self, sample_transaction):
        """Test future timestamp raises error."""
        future = (datetime.now() + timedelta(days=1)).isoformat()
        sample_transaction['timestamp'] = future
        with pytest.raises(ValidationError):
            Transaction(**sample_transaction)

    def test_old_timestamp_invalid(self, sample_transaction):
        """Test timestamp before 2000 raises error."""
        old_date = datetime(1999, 1, 1).isoformat()
        sample_transaction['timestamp'] = old_date
        with pytest.raises(ValidationError):
            Transaction(**sample_transaction)

    def test_valid_statuses(self, sample_transaction):
        """Test all valid transaction statuses."""
        for status in ['completed', 'failed', 'pending']:
            sample_transaction['status'] = status
            txn = Transaction(**sample_transaction)
            assert txn.status.value == status

    def test_currency_case_insensitive(self, sample_transaction):
        """Test currency code is case-insensitive."""
        sample_transaction['currency'] = 'eur'
        txn = Transaction(**sample_transaction)
        assert txn.currency == 'EUR'


class TestOrderItem:
    """Test OrderItem model."""

    def test_valid_order_item(self):
        """Test creating valid order item."""
        item = OrderItem(
            product_id='PROD001',
            quantity=2,
            unit_price=25.00,
            tax_amount=5.00
        )
        assert item.product_id == 'PROD001'
        assert item.quantity == 2

    def test_zero_quantity_invalid(self):
        """Test zero quantity raises error."""
        with pytest.raises(ValidationError):
            OrderItem(
                product_id='PROD001',
                quantity=0,
                unit_price=25.00,
                tax_amount=5.00
            )

    def test_negative_price_invalid(self):
        """Test negative price raises error."""
        with pytest.raises(ValidationError):
            OrderItem(
                product_id='PROD001',
                quantity=2,
                unit_price=-25.00,
                tax_amount=5.00
            )


class TestOrder:
    """Test Order model."""

    def test_valid_order(self, sample_order):
        """Test creating valid order."""
        order = Order(**sample_order)
        assert order.order_id == 'ORD001'
        assert len(order.items) == 2
        assert order.total_amount == 100.00

    def test_amount_mismatch_invalid(self, sample_order):
        """Test order amount mismatch raises error."""
        sample_order['items'] = [
            {
                'product_id': 'PROD001',
                'quantity': 2,
                'unit_price': 40.00,
                'tax_amount': 10.00
            }
        ]
        sample_order['total_amount'] = 150.00  # Mismatch
        with pytest.raises(ValidationError):
            Order(**sample_order)

    def test_future_order_date_invalid(self, sample_order):
        """Test future order date raises error."""
        future = (datetime.now() + timedelta(days=1)).isoformat()
        sample_order['order_date'] = future
        with pytest.raises(ValidationError):
            Order(**sample_order)

    def test_empty_items_invalid(self, sample_order):
        """Test order with no items allows but total should be 0."""
        sample_order['items'] = []
        sample_order['total_amount'] = 0.00
        with pytest.raises(ValidationError):
            Order(**sample_order)


class TestChargeback:
    """Test Chargeback model."""

    def test_valid_chargeback(self, sample_chargeback):
        """Test creating valid chargeback."""
        cb = Chargeback(**sample_chargeback)
        assert cb.chargeback_id == 'CB001'
        assert cb.amount == 100.00

    def test_negative_amount_invalid(self, sample_chargeback):
        """Test negative amount raises error."""
        sample_chargeback['amount'] = -50.0
        with pytest.raises(ValidationError):
            Chargeback(**sample_chargeback)

    def test_future_date_invalid(self, sample_chargeback):
        """Test future dispute date raises error."""
        future = (datetime.now() + timedelta(days=1)).isoformat()
        sample_chargeback['dispute_date'] = future
        with pytest.raises(ValidationError):
            Chargeback(**sample_chargeback)
