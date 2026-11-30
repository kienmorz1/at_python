from django.conf import settings
from django.core.validators import RegexValidator
from django.db import models


class BankAccount(models.Model):
    """A bank account owned by a user. A user can have many."""

    class AccountType(models.TextChoices):
        SAVINGS = "savings", "Savings"
        CURRENT = "current", "Current"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="bank_accounts",
    )
    account_holder_name = models.CharField(max_length=150)
    bank_name = models.CharField(max_length=150)
    account_number = models.CharField(
        max_length=18,
        validators=[RegexValidator(r"^\d{9,18}$", "Account number must be 9 to 18 digits.")],
    )
    ifsc_code = models.CharField(
        max_length=11,
        validators=[RegexValidator(r"^[A-Z]{4}0[A-Z0-9]{6}$", "Enter a valid IFSC code, e.g. HDFC0001234.")],
    )
    account_type = models.CharField(max_length=10, choices=AccountType.choices, default=AccountType.SAVINGS)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "account_number"], name="unique_account_number_per_user"),
        ]

    def __str__(self):
        return f"{self.bank_name} - {self.account_number}"


class BankTransaction(models.Model):
    """The bank account's own record of money moving between it and a wallet.

    Every row here has a matching row in transactions.Transaction (same txn_id), created in the
    same database transaction by transactions.services.
    """

    class Direction(models.TextChoices):
        DEPOSIT = "deposit", "Deposit (bank to wallet)"
        WITHDRAWAL = "withdrawal", "Withdrawal (wallet to bank)"

    class Status(models.TextChoices):
        COMPLETED = "completed", "Completed"
        # FAILED = "failed", "Failed"

    txn_id = models.UUIDField(unique=True, editable=False)  # same value as transaction.txn_id
    transaction = models.OneToOneField(
        "transactions.Transaction", on_delete=models.PROTECT, related_name="bank_transaction"
    )
    bank_account = models.ForeignKey(BankAccount, on_delete=models.PROTECT, related_name="bank_transactions")
    direction = models.CharField(max_length=10, choices=Direction.choices)
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.COMPLETED)
    remarks = models.CharField(max_length=255, null=True, blank=True, default=None)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=models.Q(amount__gt=0), name="bank_txn_amount_positive"),
        ]

    def __str__(self):
        return f"{self.txn_id} {self.direction} {self.amount}"
