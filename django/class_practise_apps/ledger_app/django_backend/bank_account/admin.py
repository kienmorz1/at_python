from django.contrib import admin

from .models import BankAccount, BankTransaction


@admin.register(BankAccount)
class BankAccountAdmin(admin.ModelAdmin):
    list_display = ("user", "bank_name", "account_number", "account_type")
    search_fields = ("user__email", "bank_name", "account_number")


@admin.register(BankTransaction)
class BankTransactionAdmin(admin.ModelAdmin):
    list_display = ("txn_id", "bank_account", "direction", "amount", "status", "created_at")
    list_filter = ("direction", "status")
    search_fields = ("txn_id",)

    def get_readonly_fields(self, request, obj=None):
        return [f.name for f in self.model._meta.fields]  # ledger rows are not editable

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
