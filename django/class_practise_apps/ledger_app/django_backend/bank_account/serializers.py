from rest_framework import serializers

from .models import BankAccount


class BankAccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = BankAccount
        fields = [
            "id", "account_holder_name", "bank_name", "account_number",
            "ifsc_code", "account_type", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def to_internal_value(self, data):
        # normalise before field validators run, so "hdfc0001234" is accepted
        data = data.copy()
        if isinstance(data.get("ifsc_code"), str):
            data["ifsc_code"] = data["ifsc_code"].strip().upper()
        return super().to_internal_value(data)

    def validate(self, attrs):
        # unique (user, account_number): user is not a serializer field, so check it here
        user = self.context["request"].user
        number = attrs.get("account_number", getattr(self.instance, "account_number", None))
        ifsc_code = attrs.get("ifsc_code",getattr(self.instance,"ifsc_code", None))
        qs = BankAccount.objects.filter(user=user, account_number=number, ifsc_code=ifsc_code)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError({"account_number": "You have already added this account number."})
        return attrs
