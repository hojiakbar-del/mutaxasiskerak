from dataclasses import dataclass, field
from enum import Enum
from typing import Optional
from uuid import uuid4


class PaymentProvider(str, Enum):
    CLICK = "click"
    UZUM = "uzum"


class PaymentStatus(str, Enum):
    PENDING = "pending"
    PAID = "paid"
    FAILED = "failed"
    CANCELED = "canceled"


class SubscriptionPlan(str, Enum):
    BASIC = "basic"
    PREMIUM = "premium"
    PRO = "pro"


@dataclass(slots=True)
class PaymentTransaction:
    """Temporary payment object for in-platform checkout flow."""

    user_telegram_id: int
    provider: PaymentProvider
    plan: SubscriptionPlan
    amount: int
    currency: str = "UZS"
    status: PaymentStatus = PaymentStatus.PENDING
    provider_transaction_id: Optional[str] = None
    id: str = field(default_factory=lambda: str(uuid4()))


def create_payment_transaction(
    user_telegram_id: int,
    provider: PaymentProvider,
    plan: SubscriptionPlan,
    amount: int,
    currency: str = "UZS",
) -> PaymentTransaction:
    """Create a payment record placeholder for future DB persistence."""
    return PaymentTransaction(
        user_telegram_id=user_telegram_id,
        provider=provider,
        plan=plan,
        amount=amount,
        currency=currency,
    )


def mark_paid(
    transaction: PaymentTransaction,
    provider_transaction_id: Optional[str] = None,
) -> PaymentTransaction:
    transaction.status = PaymentStatus.PAID
    transaction.provider_transaction_id = provider_transaction_id
    return transaction


def mark_failed(transaction: PaymentTransaction) -> PaymentTransaction:
    transaction.status = PaymentStatus.FAILED
    return transaction

