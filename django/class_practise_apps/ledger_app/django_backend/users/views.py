from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework import status
from rest_framework.response import Response

from .models import User
from .serializers import UserSerializer


class UserViewSet(viewsets.ModelViewSet):
    """
    GET/PUT/PATCH /api/users/me/        current user
    POST /api/users/{id}/restore/       restore a soft-deleted user (admin only)
    DELETE /api/users/{id}/             soft delete
    GET/POST      /api/users/           (admin only)
    GET/PUT/PATCH/DELETE /api/users/{id}/  (admin only)
    """

    queryset = User.objects.all()
    serializer_class = UserSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        if self.action == "restore":
            return qs.filter(is_deleted=True)
        return qs.filter(is_deleted=False)

    def get_permissions(self):
        if self.action == "me":
            return [IsAuthenticated()]
        return [IsAdminUser()]

    @action(detail=False, methods=["get", "put", "patch"])
    def me(self, request):
        if request.method == "GET":
            return Response(self.get_serializer(request.user).data)
        serializer = self.get_serializer(request.user, data=request.data, partial=request.method == "PATCH")
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @action(detail=True, methods=["post"])
    def restore(self, request, pk=None):
        user = self.get_object()
        user.restore()
        return Response(self.get_serializer(user).data)
