from decimal import Decimal

from rest_framework.serializers import (
    Serializer, ValidationError,
    IntegerField, DecimalField, DateTimeField)


class NewTransferSerializer(Serializer):
    sender_id = IntegerField(help_text="The ID of the sending wallet.")
    receiver_id = IntegerField(help_text="The ID of the receiving wallet.")

    amount = DecimalField(
        max_digits=20,
        decimal_places=2,
        min_value=Decimal('0.01'),
        help_text="The amount to transfer (must be positive).",
        default=Decimal('1234567.89')
    )

    def validate(self, data):
        if data['sender_id'] == data['receiver_id']:
            raise ValidationError("Sender and receiver wallets must be different.")

        return data


class ResultingTransferSerializer(Serializer):
    sender_id = IntegerField(help_text="The ID of the sending wallet.")
    receiver_id = IntegerField(help_text="The ID of the receiving wallet.")
    amount = DecimalField(
        max_digits=20,
        decimal_places=2,
        min_value=Decimal('0.01'),
        default=Decimal('1234567.89')
    )
    commission_amount = DecimalField(
        max_digits=20,
        decimal_places=2,
        min_value=Decimal('0.01'),
        default=Decimal('1234567.89')
    )
    timestamp = DateTimeField()

    def validate(self, data):
        if data['sender_id'] == data['receiver_id']:
            raise ValidationError("Sender and receiver wallets must be different.")

        return data
