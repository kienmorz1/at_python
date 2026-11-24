from django.apps import apps
from django.contrib.auth.models import AbstractUser
from django.db import models, transaction
from django.utils import timezone


class User(AbstractUser):
    """Custom user where the email address is the username."""

    username = None  # remove the username field
    email = models.EmailField("email address", unique=True)

    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    def save(self, *args, **kwargs):
        """Create the user's wallet together with the user (one wallet per user)."""
        Wallet = apps.get_model("wallets", "Wallet")  # lookup by name, no import needed

        is_new = self._state.adding
        try:
            with transaction.atomic():  # user + wallet are saved together or not at all
                super().save(*args, **kwargs)
                if is_new:
                    Wallet.objects.create(user=self)
        except Exception:
            if is_new:  # rolled back: make the in-memory object look unsaved again
                self.pk = None
                self._state.adding = True
            raise

    def delete(self, using=None, keep_parents=False):
        """Soft delete: keep the row, deactivate the account (blocks login and JWT auth)."""
        self.is_deleted = True
        self.is_active = False
        self.deleted_at = timezone.now()
        self.save(update_fields=["is_deleted", "is_active", "deleted_at"])

    def restore(self):
        self.is_deleted = False
        self.is_active = True
        self.deleted_at = None
        self.save(update_fields=["is_deleted", "is_active", "deleted_at"])

    def hard_delete(self, using=None, keep_parents=False):
        super().delete(using=using, keep_parents=keep_parents)

    def __str__(self):
        return self.email
