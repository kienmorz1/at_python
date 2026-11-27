from django.contrib import admin

from .models import BankAccount


@admin.register(BankAccount)
class BankAccountAdmin(admin.ModelAdmin):
    list_display = ("user", "bank_name", "account_number", "account_type")
    search_fields = ("user__email", "bank_name", "account_number")
