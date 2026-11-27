from decimal import Decimal

from rest_framework import serializers

from wallets.models import Wallet

from .models import Transaction


class TransactionListSerializer(serializers.ModelSerializer):
    """Compact representation used by the list endpoint."""

    direction = serializers.SerializerMethodField()

    class Meta:
        model = Transaction
        fields = ["txn_id", "sender_wallet", "receiver_wallet", "amount", "status", "direction", "created_at"]
        read_only_fields = fields

    def get_direction(self, obj):
        return "sent" if obj.sender_wallet.user_id == self.context["request"].user.id else "received"


class TransactionSerializer(serializers.ModelSerializer):
    """Full representation used for a single transaction."""

    direction = serializers.SerializerMethodField()

    class Meta:
        model = Transaction
        fields = [
            "txn_id", "sender_wallet", "receiver_wallet", "amount", "status",
            "remarks", "failure_reason", "direction", "created_at", "completed_at",
        ]
        read_only_fields = fields

    def get_direction(self, obj):
        user = self.context["request"].user
        return "sent" if obj.sender_wallet.user_id == user.id else "received"


class CreateTransactionSerializer(serializers.Serializer):
    """Input for a transfer. The sender is always the logged-in user's wallet."""

    # Optional: the sender is always the logged-in user's wallet. If a client sends one anyway,
    # it must be their own - sending money from another user's wallet is rejected.
    sender_wallet = serializers.PrimaryKeyRelatedField(queryset=Wallet.objects.all(), required=False)
    receiver_wallet = serializers.PrimaryKeyRelatedField(queryset=Wallet.objects.select_related("user"))
    amount = serializers.DecimalField(max_digits=14, decimal_places=2, min_value=Decimal("0.01"))
    remarks = serializers.CharField(max_length=255, required=False, allow_null=True, allow_blank=True, default=None)
    idempotency_key = serializers.CharField(max_length=64, required=False, allow_null=True, default=None)

    def validate_sender_wallet(self, wallet):
        if wallet.user_id != self.context["request"].user.id:
            raise serializers.ValidationError("You can only send money from your own wallet.")
        return wallet

    def validate_receiver_wallet(self, wallet):
        user = self.context["request"].user
        if wallet.user_id == user.id:
            raise serializers.ValidationError("You cannot send money to your own wallet.")
        if wallet.user is None or not wallet.user.is_active:
            raise serializers.ValidationError("Receiver wallet is not available.")
        return wallet
