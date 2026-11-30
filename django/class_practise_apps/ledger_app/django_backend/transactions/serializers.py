from decimal import Decimal

from rest_framework import serializers

from bank_account.models import BankAccount
from wallets.models import Wallet

from .models import Transaction


class TransactionListSerializer(serializers.ModelSerializer):
    """Compact representation used by the list endpoint."""

    bank_account = serializers.PrimaryKeyRelatedField(read_only=True)  # set only for bank transactions
    direction = serializers.SerializerMethodField()

    class Meta:
        model = Transaction
        fields = [
            "txn_id", "transaction_type", "sender_wallet", "receiver_wallet", "bank_account",
            "amount", "status", "direction", "created_at",
        ]
        read_only_fields = fields

    def get_direction(self, obj):
        # a bank-to-wallet deposit has no sender wallet
        if obj.sender_wallet is None:
            return "received"
        return "sent" if obj.sender_wallet.user_id == self.context["request"].user.id else "received"


class TransactionSerializer(serializers.ModelSerializer):
    """Full representation used for a single transaction."""

    bank_account = serializers.PrimaryKeyRelatedField(read_only=True)  # set only for bank transactions
    direction = serializers.SerializerMethodField()

    class Meta:
        model = Transaction
        fields = [
            "txn_id", "transaction_type", "sender_wallet", "receiver_wallet", "bank_account",
            "amount", "status", "remarks", "failure_reason", "direction", "created_at", "completed_at",
        ]
        read_only_fields = fields

    def get_direction(self, obj):
        # a bank-to-wallet deposit has no sender wallet
        if obj.sender_wallet is None:
            return "received"
        return "sent" if obj.sender_wallet.user_id == self.context["request"].user.id else "received"


class CreateTransactionSerializer(serializers.Serializer):
    """
    Input for a transaction. `transaction_type` decides what is required:

    wallet (default): receiver_wallet required. The sender is always your own wallet
                      (sender_wallet is optional, but if sent it must be yours). No bank_account.
    bank:             bank_account required and must be yours, plus exactly ONE of
                      sender_wallet (wallet -> bank) or receiver_wallet (bank -> wallet), and that
                      wallet must be yours. Both wallets together are rejected.
    """

    transaction_type = serializers.ChoiceField(choices=Transaction.Type.choices, default=Transaction.Type.WALLET)
    sender_wallet = serializers.PrimaryKeyRelatedField(queryset=Wallet.objects.all(), required=False, allow_null=True)
    receiver_wallet = serializers.PrimaryKeyRelatedField(
        queryset=Wallet.objects.select_related("user"), required=False, allow_null=True
    )
    bank_account = serializers.PrimaryKeyRelatedField(queryset=BankAccount.objects.all(), required=False, allow_null=True)
    amount = serializers.DecimalField(max_digits=14, decimal_places=2, min_value=Decimal("0.01"))
    remarks = serializers.CharField(max_length=255, required=False, allow_null=True, allow_blank=True, default=None)

    def validate(self, attrs):
        user = self.context["request"].user
        sender = attrs.get("sender_wallet")
        receiver = attrs.get("receiver_wallet")
        bank_account = attrs.get("bank_account")

        if attrs["transaction_type"] == Transaction.Type.BANK:
            errors = self._bank_errors(user, sender, receiver, bank_account)
        else:
            errors = self._wallet_errors(user, sender, receiver, bank_account)
        if errors:
            raise serializers.ValidationError(errors)
        return attrs

    @staticmethod
    def _wallet_errors(user, sender, receiver, bank_account):
        errors = {}
        if bank_account is not None:
            errors["bank_account"] = "Not allowed for a wallet transaction."
        if sender is not None and sender.user_id != user.id:
            errors["sender_wallet"] = "You can only send money from your own wallet."
        if receiver is None:
            errors["receiver_wallet"] = "This field is required for a wallet transaction."
        elif receiver.user_id == user.id:
            errors["receiver_wallet"] = "You cannot send money to your own wallet."
        elif receiver.user is None or not receiver.user.is_active:
            errors["receiver_wallet"] = "Receiver wallet is not available."
        return errors

    @staticmethod
    def _bank_errors(user, sender, receiver, bank_account):
        errors = {}
        if bank_account is None:
            errors["bank_account"] = "This field is required for a bank transaction."
        elif bank_account.user_id != user.id:
            errors["bank_account"] = "You can only use your own bank account."

        if sender is not None and receiver is not None:
            errors["receiver_wallet"] = (
                "Sender and receiver wallet cannot both be set for a bank transaction: "
                "the other side is the bank account."
            )
        elif sender is None and receiver is None:
            errors["sender_wallet"] = (
                "Send your wallet as sender_wallet (wallet to bank) or as receiver_wallet (bank to wallet)."
            )
        else:
            wallet, field = (sender, "sender_wallet") if sender is not None else (receiver, "receiver_wallet")
            if wallet.user_id != user.id:
                errors[field] = "You can only use your own wallet in a bank transaction."
        return errors
