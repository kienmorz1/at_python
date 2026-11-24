from rest_framework import serializers

from .models import Wallet


class WalletSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source="user.email", read_only=True)

    class Meta:
        model = Wallet
        fields = ["id", "user", "user_email", "balance", "created_at", "updated_at"]
        read_only_fields = fields
