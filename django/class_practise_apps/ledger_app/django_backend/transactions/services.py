from django.db import IntegrityError, transaction
from django.utils import timezone

from wallets.models import Wallet

from .models import Transaction


def _existing(sender_wallet, idempotency_key):
    if not idempotency_key:
        return None
    return Transaction.objects.filter(sender_wallet=sender_wallet, idempotency_key=idempotency_key).first()


def transfer(*, sender_wallet, receiver_wallet, amount, remarks=None, idempotency_key=None):
    """
    Move `amount` from sender to receiver atomically.

    Returns (transaction, created). A repeated idempotency_key returns the original
    transaction with created=False. If the sender lacks funds, a FAILED transaction is
    recorded and returned; no balances change.
    """
    existing = _existing(sender_wallet, idempotency_key)
    if existing:
        return existing, False

    try:
        with transaction.atomic():
            # Lock both wallets first, in a fixed (id) order, on EVERY path (success or failure).
            # Inserting the Transaction row without these locks lets Postgres' foreign-key
            # checks take wallet locks in a different order and deadlock.
            locked = {w.pk: w for w in Wallet.objects.select_for_update().filter(
                pk__in=[sender_wallet.pk, receiver_wallet.pk]).order_by("pk")}
            sender, receiver = locked[sender_wallet.pk], locked[receiver_wallet.pk]

            fields = dict(
                sender_wallet=sender_wallet, receiver_wallet=receiver_wallet, amount=amount,
                remarks=remarks, idempotency_key=idempotency_key, completed_at=timezone.now(),
            )
            if sender.balance < amount:
                return Transaction.objects.create(
                    status=Transaction.Status.FAILED, failure_reason="Insufficient funds.", **fields
                ), True

            sender.balance -= amount
            receiver.balance += amount
            sender.save(update_fields=["balance", "updated_at"])
            receiver.save(update_fields=["balance", "updated_at"])
            return Transaction.objects.create(status=Transaction.Status.SUCCESS, **fields), True
    except IntegrityError:
        # a concurrent request with the same idempotency key won the race
        existing = _existing(sender_wallet, idempotency_key)
        if existing:
            return existing, False
        raise
