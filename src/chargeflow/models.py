"""E-commerce data models with validation."""

from datetime import datetime
from typing import Optional
from enum import Enum
from pydantic import BaseModel, Field, field_validator, model_validator


class TransactionStatus(str, Enum):
    """Transaction status values."""
    COMPLETED = "completed"
    FAILED = "failed"
    PENDING = "pending"


class PaymentMethodType(str, Enum):
    """Payment method types."""
    CREDIT_CARD = "credit_card"
    DEBIT_CARD = "debit_card"
    BANK_TRANSFER = "bank_transfer"
    DIGITAL_WALLET = "digital_wallet"


class PaymentStatus(str, Enum):
    """Payment status values."""
    APPROVED = "approved"
    DECLINED = "declined"
    PENDING = "pending"


class PaymentMethod(BaseModel):
    """Payment method details."""
    type: PaymentMethodType
    provider: str = Field(min_length=1)

    @field_validator('provider')
    @classmethod
    def provider_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Provider cannot be empty")
        return v.strip()


class Transaction(BaseModel):
    """Payment transaction."""
    transaction_id: str = Field(min_length=1)
    order_id: str = Field(min_length=1)
    timestamp: str
    amount: float = Field(gt=0)
    currency: str = Field(min_length=3, max_length=3)
    status: TransactionStatus
    payment_method: PaymentMethod
    error_code: Optional[str] = None

    @field_validator('timestamp')
    @classmethod
    def validate_timestamp(cls, v: str) -> str:
        try:
            dt = datetime.fromisoformat(v.replace('Z', '+00:00'))
            if dt > datetime.now(dt.tzinfo):
                raise ValueError("Timestamp cannot be in the future")
            if dt.year < 2000:
                raise ValueError("Timestamp must be after year 2000")
            return v
        except ValueError as e:
            raise ValueError(f"Invalid timestamp format: {e}")

    @field_validator('currency')
    @classmethod
    def validate_currency(cls, v: str) -> str:
        valid_currencies = {'USD', 'EUR', 'GBP', 'JPY', 'AUD', 'CAD', 'CHF'}
        if v.upper() not in valid_currencies:
            raise ValueError(f"Invalid currency: {v}")
        return v.upper()

    @field_validator('amount')
    @classmethod
    def validate_amount(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("Amount must be positive")
        return v


class Chargeback(BaseModel):
    """Chargeback record."""
    chargeback_id: str = Field(min_length=1)
    transaction_id: str = Field(min_length=1)
    amount: float = Field(gt=0)
    reason_code: str = Field(min_length=1)
    dispute_date: str
    status: str = Field(min_length=1)

    @field_validator('dispute_date')
    @classmethod
    def validate_date(cls, v: str) -> str:
        try:
            dt = datetime.fromisoformat(v.replace('Z', '+00:00'))
            if dt > datetime.now(dt.tzinfo):
                raise ValueError("Date cannot be in the future")
            return v
        except ValueError as e:
            raise ValueError(f"Invalid date format: {e}")


class OrderItem(BaseModel):
    """Order item details."""
    product_id: str = Field(min_length=1)
    quantity: int = Field(gt=0)
    unit_price: float = Field(gt=0)
    tax_amount: float = Field(ge=0)

    @field_validator('unit_price', 'tax_amount')
    @classmethod
    def positive_prices(cls, v: float) -> float:
        if v < 0:
            raise ValueError("Price cannot be negative")
        return v


class Order(BaseModel):
    """Order with items."""
    order_id: str = Field(min_length=1)
    transaction_id: str = Field(min_length=1)
    order_date: str
    items: list[OrderItem]
    total_amount: float = Field(gt=0)
    currency: str = Field(min_length=3, max_length=3)

    @field_validator('order_date')
    @classmethod
    def validate_order_date(cls, v: str) -> str:
        try:
            dt = datetime.fromisoformat(v.replace('Z', '+00:00'))
            if dt > datetime.now(dt.tzinfo):
                raise ValueError("Order date cannot be in the future")
            return v
        except ValueError as e:
            raise ValueError(f"Invalid date format: {e}")

    @model_validator(mode='after')
    def validate_amount_matches_items(self) -> 'Order':
        """Ensure order total matches item amounts."""
        calculated_total = sum(
            item.quantity * item.unit_price + item.tax_amount 
            for item in self.items
        )
        if abs(self.total_amount - calculated_total) > 0.01:
            raise ValueError(
                f"Order total {self.total_amount} doesn't match "
                f"calculated items total {calculated_total}"
            )
        return self
