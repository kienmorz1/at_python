import uuid

from django.db import models
from django.db.models import F, Q


class Transaction(models.Model):
    """One ledger row per movement of money. Rows are immutable: created once, never edited by clients.

    - wallet: sender wallet -> receiver wallet (both set, no bank account)
    - bank:   a bank account is involved and exactly ONE wallet is set
              sender wallet set   -> wallet to bank (withdrawal)
              receiver wallet set -> bank to wallet (deposit)
              Bank transactions also get a row in bank_account.BankTransaction (same txn_id).
    """

    class Type(models.TextChoices):
        WALLET = "wallet", "Wallet transfer"
        BANK = "bank", "Bank transaction"

    class Status(models.TextChoices):
        COMPLETED = "completed", "Completed"
        # FAILED = "failed", "Failed"

    txn_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    transaction_type = models.CharField(max_length=10, choices=Type.choices, default=Type.WALLET)
    sender_wallet = models.ForeignKey(
        "wallets.Wallet", null=True, blank=True, on_delete=models.PROTECT, related_name="sent_transactions"
    )
    receiver_wallet = models.ForeignKey(
        "wallets.Wallet", null=True, blank=True, on_delete=models.PROTECT, related_name="received_transactions"
    )
    bank_account = models.ForeignKey(
        "bank_account.BankAccount", null=True, blank=True, on_delete=models.PROTECT, related_name="transactions"
    )
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.COMPLETED)
    remarks = models.CharField(max_length=255, null=True, blank=True, default=None)
    failure_reason = models.CharField(max_length=255, null=True, blank=True, default=None)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=Q(amount__gt=0), name="txn_amount_positive"),
            models.CheckConstraint(
                condition=~Q(sender_wallet=F("receiver_wallet")), name="txn_sender_not_receiver"
            ),
            # which of sender / receiver / bank account are set must match the transaction type
            models.CheckConstraint(
                condition=(
                    Q(
                        transaction_type="wallet",
                        sender_wallet__isnull=False,
                        receiver_wallet__isnull=False,
                        bank_account__isnull=True,
                    )
                    | Q(
                        transaction_type="bank",
                        bank_account__isnull=False,
                        sender_wallet__isnull=True,
                        receiver_wallet__isnull=False,
                    )
                    | Q(
                        transaction_type="bank",
                        bank_account__isnull=False,
                        sender_wallet__isnull=False,
                        receiver_wallet__isnull=True,
                    )
                ),
                name="txn_fields_match_type",
            ),
            # failure_reason is set if and only if the transaction failed
            models.CheckConstraint(
                condition=(Q(status="failed", failure_reason__isnull=False) | (~Q(status="failed") & Q(failure_reason__isnull=True))),
                name="txn_failure_reason_only_when_failed",
            ),
            # a pending transaction is not completed; success/failed ones are
            models.CheckConstraint(
                condition=(Q(status="pending", completed_at__isnull=True) | (~Q(status="pending") & Q(completed_at__isnull=False))),
                name="txn_completed_at_matches_status",
            ),
        ]

    def __str__(self):
        return f"{self.txn_id} ({self.status})"
