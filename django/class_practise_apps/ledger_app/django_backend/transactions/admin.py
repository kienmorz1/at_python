from django.contrib import admin

from .models import Transaction


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ("txn_id", "sender_wallet", "receiver_wallet", "amount", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("txn_id",)

    def get_readonly_fields(self, request, obj=None):
        return [f.name for f in self.model._meta.fields]  # ledger rows are not editable

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
