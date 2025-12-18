from decimal import Decimal
from typing import Callable

from django.db import transaction
from django.conf import settings

from core.exceptions import InsufficientFundsException, WalletNotFound
from tt_tsc.db.models import Transaction, Wallet, TransactionType, TransactionCommission
from tt_tsc.db.results import TransferResult
from util.observer import observe_method

TransferObservable = Callable[[TransferResult, int, int, Decimal], None]


class TransactionsRepository:
    def __init__(self):
        self._transfer_observers = list[TransferObservable]()
        self._admin_wallet_id = None

    @property
    def admin_wallet_id(self) -> int:
        if self._admin_wallet_id is None:
            admin_wallet, _ = Wallet.objects.select_for_update().get_or_create(name='admin')
            self._admin_wallet_id = admin_wallet.id

        return self._admin_wallet_id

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
                admin_wallet = Wallet.objects.select_for_update().get(id=self.admin_wallet_id)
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

    def observe_transfer(self, observer: TransferObservable):
        self._transfer_observers.append(observer)
