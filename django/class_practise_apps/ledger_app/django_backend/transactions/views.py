from django.db.models import Q
from rest_framework import mixins, serializers, status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from . import services
from .models import Transaction
from .serializers import CreateTransactionSerializer, TransactionListSerializer, TransactionSerializer


class TransactionViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    """
    Transactions are an immutable ledger, so there is no update or delete.

    POST /api/transactions/            wallet transfer, or add money to / send money to a bank account
    GET  /api/transactions/            own sent + received (admins: all); ?status= ?transaction_type=
    GET  /api/transactions/{txn_id}/
    """

    permission_classes = [IsAuthenticated]
    lookup_field = "txn_id"

    def get_queryset(self):
        qs = Transaction.objects.select_related("sender_wallet", "receiver_wallet")
        user = self.request.user
        if not user.is_staff:
            qs = qs.filter(Q(sender_wallet__user=user) | Q(receiver_wallet__user=user))
        for param in ("status", "transaction_type"):
            value = self.request.query_params.get(param)
            if value:
                qs = qs.filter(**{param: value})
        return qs

    def get_serializer_class(self):
        return {
            "create": CreateTransactionSerializer,
            "list": TransactionListSerializer,
        }.get(self.action, TransactionSerializer)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        transaction_type = data["transaction_type"]
        sender_wallet = data.get("sender_wallet")
        if transaction_type == Transaction.Type.WALLET:
            sender_wallet = request.user.wallet  # a wallet transfer always sends from the logged-in user's wallet

        try:
            txn = services.transfer(
                transaction_type=transaction_type,
                sender_wallet=sender_wallet,
                receiver_wallet=data.get("receiver_wallet"),
                bank_account=data.get("bank_account"),
                amount=data["amount"],
                remarks=data["remarks"],
            )
        except services.InsufficientFunds:
            raise serializers.ValidationError({"amount": "Insufficient funds."})

        body = TransactionSerializer(txn, context=self.get_serializer_context()).data
        return Response(body, status=status.HTTP_201_CREATED)
