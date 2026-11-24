from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Wallet
from .serializers import WalletSerializer


class WalletViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Wallets are created automatically with the user and are read-only here
    (balance will change only through transactions).

    GET /api/wallets/        own wallet (admins: all wallets)
    GET /api/wallets/{id}/
    GET /api/wallets/me/
    """

    serializer_class = WalletSerializer

    def get_queryset(self):
        qs = Wallet.objects.select_related("user").order_by("id")
        if self.request.user.is_staff:
            return qs
        return qs.filter(user=self.request.user)

    @action(detail=False, methods=["get"])
    def me(self, request):
        return Response(self.get_serializer(request.user.wallet).data)
