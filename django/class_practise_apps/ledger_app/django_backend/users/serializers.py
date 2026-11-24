from rest_framework import serializers

from .models import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "email", "first_name", "last_name", "is_active", "date_joined", "last_login", "is_deleted", "deleted_at"]
        read_only_fields = ["id", "is_active", "date_joined", "last_login", "is_deleted", "deleted_at"]
