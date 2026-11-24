from decimal import Decimal

from django.conf import settings
from django.db import models


class Wallet(models.Model):
    """Exactly one wallet per user, created automatically with the user (see signals.py)."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,  # a user with a wallet cannot be hard-deleted (use soft delete)
        related_name="wallet",
    )
    balance = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(balance__gte=0),
                name="wallet_balance_non_negative",
            ),
        ]

    def __str__(self):
        return f"{self.user.email} - {self.balance}"
