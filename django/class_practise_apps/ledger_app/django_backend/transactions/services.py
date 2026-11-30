from django.db import transaction
from django.utils import timezone

from bank_account.models import BankTransaction

from .models import Transaction


class InsufficientFunds(Exception):
    pass


def transfer(
    *, transaction_type=Transaction.Type.WALLET, sender_wallet=None, receiver_wallet=None,
    bank_account=None, amount, remarks=None,
):
    """
    Move `amount` and record it, all in one database transaction. Returns the Transaction.
    Raises InsufficientFunds if the paying wallet cannot cover the amount.

    wallet: sender_wallet -> receiver_wallet
    bank:   exactly one wallet plus `bank_account`
            sender_wallet given   -> wallet to bank
            receiver_wallet given -> bank to wallet

    NOTE: the wallets are NOT locked while the balances are read and written, so two
    simultaneous requests on the same wallet can overwrite each other's balance update.
    """
    with transaction.atomic():
        return _apply_transfer(
            transaction_type=transaction_type,
            sender_wallet=sender_wallet,
            receiver_wallet=receiver_wallet,
            bank_account=bank_account,
            amount=amount,
            remarks=remarks,
        )


def _apply_transfer(*, transaction_type, sender_wallet, receiver_wallet, bank_account, amount, remarks):
    """The transaction logic. Wallet transfers and bank transactions are handled differently."""
    now = timezone.now()

    if transaction_type == Transaction.Type.BANK:
        # ---- bank logic: one wallet changes, the other side is the bank account ----
        if sender_wallet is not None:  # wallet -> bank
            direction = BankTransaction.Direction.WITHDRAWAL
            wallet = sender_wallet
            wallet.refresh_from_db()
            if wallet.balance < amount:
                _insufficient_funds()
            wallet.balance -= amount
        else:  # bank -> wallet
            direction = BankTransaction.Direction.DEPOSIT
            wallet = receiver_wallet
            wallet.refresh_from_db()
            wallet.balance += amount
        wallet.save(update_fields=["balance", "updated_at"])
    else:
        # ---- wallet logic: both wallets change ----
        sender_wallet.refresh_from_db()
        receiver_wallet.refresh_from_db()
        if sender_wallet.balance < amount:
            _insufficient_funds()
        sender_wallet.balance -= amount
        receiver_wallet.balance += amount
        sender_wallet.save(update_fields=["balance", "updated_at"])
        receiver_wallet.save(update_fields=["balance", "updated_at"])

    txn = Transaction.objects.create(
        transaction_type=transaction_type,
        sender_wallet=sender_wallet,
        receiver_wallet=receiver_wallet,
        bank_account=bank_account,
        amount=amount,
        remarks=remarks,
        status=Transaction.Status.COMPLETED,
        completed_at=now,
    )

    if transaction_type == Transaction.Type.BANK:
        # a bank transaction ALWAYS gets its row in the bank account table too
        BankTransaction.objects.create(
            txn_id=txn.txn_id,
            transaction=txn,
            bank_account=bank_account,
            direction=direction,
            amount=amount,
            remarks=remarks,
            status=BankTransaction.Status.COMPLETED,
            completed_at=now,
        )
    return txn


def _insufficient_funds():
    # FAILED status is switched off for now, so nothing is recorded; the caller returns an error.
    raise InsufficientFunds()
