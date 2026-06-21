from rest_framework import serializers
from .models import AccountRecord


class AccountRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = AccountRecord
        fields = [
            "id",
            "record_type",
            "category",
            "amount",
            "note",
            "record_date",
            "record_time",
        ]