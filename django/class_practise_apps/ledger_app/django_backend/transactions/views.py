from django.db.models import Q
from rest_framework import mixins, status, viewsets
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

    POST /api/transactions/            transfer money to another wallet
    GET  /api/transactions/            own sent + received (admins: all)
    GET  /api/transactions/{txn_id}/
    """

    permission_classes = [IsAuthenticated]
    lookup_field = "txn_id"

    def get_queryset(self):
        qs = Transaction.objects.select_related("sender_wallet", "receiver_wallet")
        user = self.request.user
        if not user.is_staff:
            qs = qs.filter(Q(sender_wallet__user=user) | Q(receiver_wallet__user=user))
        status_filter = self.request.query_params.get("status")
        if status_filter:
            qs = qs.filter(status=status_filter)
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

        txn, created = services.transfer(
            sender_wallet=request.user.wallet,
            receiver_wallet=data["receiver_wallet"],
            amount=data["amount"],
            remarks=data["remarks"],
            idempotency_key=data["idempotency_key"],
        )
        body = TransactionSerializer(txn, context=self.get_serializer_context()).data
        if txn.status == Transaction.Status.FAILED:
            return Response(body, status=status.HTTP_400_BAD_REQUEST)
        return Response(body, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)
