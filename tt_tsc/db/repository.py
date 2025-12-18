from decimal import Decimal
from typing import Callable

from django.db import transaction
from django.conf import settings

from core.exceptions import InsufficientFundsException, WalletNotFound
from tt_tsc.db.models import Transaction, Wallet, TransactionType, TransactionCommission
from tt_tsc.db.results import TransferResult
from util.observer import observe_method

TransferObservable = Callable[[int, int, Decimal], None]

_admin_id: int | None = None


def _get_or_create_admin_wallet_id() -> int:
    global _admin_id

    if _admin_id is not None:
        return _admin_id

    with transaction.atomic():
        try:
            admin = Wallet.objects.select_for_update().get(name='admin')
        except Wallet.DoesNotExist:
            admin = Wallet.objects.create(
                name='admin',
                balance=Decimal('0.00')
            )

    return admin.id


class TransactionsRepository:
    def __init__(self):
        self._transfer_observers = list[TransferObservable]()

    @observe_method(lambda self: self._transfer_observers)
    def transfer(self, sender_id: int, receiver_id: int, amount: Decimal) -> TransferResult:

        commission_factor = settings.COMMISSION_FACTOR
        commission_threshold = settings.COMMISSION_THRESHOLD

        commission_transaction = None

        with transaction.atomic():
            qs = Wallet.objects.select_for_update().filter(id__in=[sender_id, receiver_id])
            wallets: dict[int, Wallet] = {w.id: w for w in qs}

            if sender_id not in wallets:
                raise WalletNotFound(sender_id)
            if receiver_id not in wallets:
                raise WalletNotFound(receiver_id)

            sender = wallets[sender_id]
            receiver = wallets[receiver_id]

            commission = amount * commission_factor if amount >= commission_threshold else Decimal('0.00')
            total_amount = amount + commission

            if sender.balance < total_amount:
                raise InsufficientFundsException(sender_id, sender.balance, total_amount)

            sender.balance -= total_amount
            receiver.balance += amount

            main_transaction = Transaction.objects.create(
                sender=sender,
                receiver=receiver,
                amount=amount,
                type=TransactionType.TRANSFER
            )

            if commission > 0:
                admin_wallet = Wallet.objects.select_for_update().get(id=_get_or_create_admin_wallet_id())
                admin_wallet.balance += commission

                commission_transaction = Transaction.objects.create(
                    sender=sender,
                    receiver=admin_wallet,
                    amount=commission,
                    type=TransactionType.TRANSFER
                )

                TransactionCommission.objects.create(
                    transaction=main_transaction,
                    commission=commission_transaction
                )

                admin_wallet.save()

            sender.save()
            receiver.save()

        return TransferResult(main_transaction, commission_transaction)

    def observe_transfer(self, observer: Callable):
        self._transfer_observers.append(observer)
