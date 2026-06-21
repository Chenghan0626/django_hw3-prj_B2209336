from django.contrib import admin
from .models import AccountRecord


@admin.register(AccountRecord)
class AccountRecordAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'record_type', 'category', 'amount', 'record_date', 'record_time')
    list_filter = ('user', 'record_type', 'category', 'record_date')
    search_fields = ('category', 'note', 'user__username')
    ordering = ('-record_date', '-record_time')