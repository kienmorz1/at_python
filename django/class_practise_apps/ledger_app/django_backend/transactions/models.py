import uuid

from django.db import models
from django.db.models import F, Q


class Transaction(models.Model):
    """A wallet-to-wallet transfer. Rows are an immutable ledger: created once, never edited by clients."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        SUCCESS = "success", "Success"
        FAILED = "failed", "Failed"

    txn_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    sender_wallet = models.ForeignKey("wallets.Wallet", on_delete=models.PROTECT, related_name="sent_transactions")
    receiver_wallet = models.ForeignKey("wallets.Wallet", on_delete=models.PROTECT, related_name="received_transactions")
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    remarks = models.CharField(max_length=255, null=True, blank=True, default=None)
    failure_reason = models.CharField(max_length=255, null=True, blank=True, default=None)
    # client-supplied key so a retried request never moves the money twice
    idempotency_key = models.CharField(max_length=64, null=True, blank=True, default=None)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=Q(amount__gt=0), name="txn_amount_positive"),
            models.CheckConstraint(
                condition=~Q(sender_wallet=F("receiver_wallet")), name="txn_sender_not_receiver"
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
            models.UniqueConstraint(
                fields=["sender_wallet", "idempotency_key"], name="txn_unique_idempotency_key_per_sender"
            ),
        ]

    def __str__(self):
        return f"{self.txn_id} ({self.status})"
