from django.db import IntegrityError, transaction
from django.db.models import Q
from django.utils import timezone
from rest_framework import mixins, status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from wallets.models import Wallet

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

        sender_wallet = request.user.wallet  # the sender is always the logged-in user
        receiver_wallet = data["receiver_wallet"]
        amount = data["amount"]
        idempotency_key = data["idempotency_key"]
        context = self.get_serializer_context()

        # Retried request with the same idempotency key: return the original, move nothing.
        if idempotency_key:
            existing = Transaction.objects.filter(sender_wallet=sender_wallet, idempotency_key=idempotency_key).first()
            if existing:
                return self.respond(existing, context, created=False)

        try:
            with transaction.atomic():
                # Lock both wallets first, in a fixed (id) order, on EVERY path (success or failure).
                # Inserting the Transaction row without these locks lets Postgres' foreign-key
                # checks take wallet locks in a different order and deadlock.
                locked = {
                    w.pk: w
                    for w in Wallet.objects.select_for_update()
                    .filter(pk__in=[sender_wallet.pk, receiver_wallet.pk])
                    .order_by("pk")
                }
                sender, receiver = locked[sender_wallet.pk], locked[receiver_wallet.pk]

                txn = Transaction(
                    sender_wallet=sender_wallet,
                    receiver_wallet=receiver_wallet,
                    amount=amount,
                    remarks=data["remarks"],
                    idempotency_key=idempotency_key,
                    completed_at=timezone.now(),
                )

                if sender.balance < amount:
                    txn.status = Transaction.Status.FAILED
                    txn.failure_reason = "Insufficient funds."
                else:
                    sender.balance -= amount
                    receiver.balance += amount
                    sender.save(update_fields=["balance", "updated_at"])
                    receiver.save(update_fields=["balance", "updated_at"])
                    txn.status = Transaction.Status.SUCCESS
                txn.save()
        except IntegrityError:
            # A parallel request with the same idempotency key won the race.
            existing = Transaction.objects.filter(sender_wallet=sender_wallet, idempotency_key=idempotency_key).first()
            if existing:
                return self.respond(existing, context, created=False)
            raise

        return self.respond(txn, context, created=True)

    @staticmethod
    def respond(txn, context, created):
        body = TransactionSerializer(txn, context=context).data
        if txn.status == Transaction.Status.FAILED:
            return Response(body, status=status.HTTP_400_BAD_REQUEST)
        return Response(body, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)
