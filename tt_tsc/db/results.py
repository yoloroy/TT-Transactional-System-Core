from datetime import datetime
from decimal import Decimal
from dataclasses import dataclass

from tt_tsc.db.models import Transaction


@dataclass(slots=True, frozen=True)
class TransferResult:
    main_transaction: Transaction
    related_commission: Transaction | None

    @property
    def id(self) -> int:
        return self.main_transaction.id

    @property
    def sender_id(self) -> int:
        return self.main_transaction.sender_id

    @property
    def receiver_id(self) -> int:
        return self.main_transaction.receiver_id

    @property
    def amount(self) -> Decimal:
        return self.main_transaction.amount

    @property
    def timestamp(self) -> datetime:
        return self.main_transaction.timestamp

    @property
    def commission_amount(self) -> Decimal:
        if self.related_commission is None:
            return Decimal('0.00')
        else:
            return self.related_commission.amount
