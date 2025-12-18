from decimal import Decimal
import logging

from django.db.models import (Model, IntegerChoices,
                              DecimalField, IntegerField, DateTimeField, TextField,
                              ForeignKey, CheckConstraint, Q, RESTRICT, AutoField)


logger = logging.getLogger("tt_tsc.models")


class TransactionType(IntegerChoices):
    DEPOSIT = 1, 'Deposit'
    WITHDRAWAL = 2, 'Withdrawal'
    TRANSFER = 3, 'Transfer'


class Wallet(Model):
    id = AutoField(primary_key=True)
    name = TextField()
    balance = DecimalField(max_digits=20, decimal_places=2, default=Decimal('0.00'))


class Transaction(Model):
    id = AutoField(primary_key=True)
    sender_id: int | None
    receiver_id: int | None
    sender: Wallet | None = ForeignKey(Wallet, on_delete=RESTRICT, related_name='sent_transactions', null=True)
    receiver: Wallet | None = ForeignKey(Wallet, on_delete=RESTRICT, related_name='received_transactions', null=True)

    type = IntegerField(choices=TransactionType)
    amount = DecimalField(max_digits=20, decimal_places=2)
    timestamp = DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            CheckConstraint(
                name='check_transaction_amount',
                condition=Q(amount__gte=Decimal(0.01))
            ),
            CheckConstraint(
                name='check_transaction_type_wallets_rules',
                condition=
                Q(
                    type=TransactionType.TRANSFER.value,
                    sender__isnull=False,
                    receiver__isnull=False,
                )
                |
                Q(
                    type=TransactionType.WITHDRAWAL.value,
                    sender__isnull=False,
                    receiver__isnull=True,
                )
                |
                Q(
                    type=TransactionType.DEPOSIT.value,
                    sender__isnull=True,
                    receiver__isnull=False,
                )
            )
        ]


class TransactionCommission(Model):
    id = AutoField(primary_key=True)
    transaction_id: int
    commission_id: int
    transaction: Transaction = ForeignKey(Transaction, on_delete=RESTRICT, related_name='source_transaction')
    commission: Transaction = ForeignKey(Transaction, on_delete=RESTRICT, related_name='commission_transaction')
