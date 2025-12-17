from tt_tsc.db.results import TransferResult


class TransactionNotifications:
    def __init__(self):
        pass  # TODO notifications service there

    def on_transfer(self, result: TransferResult, **_):
        print(f'{result.sender_id=} sent to {result.receiver_id=} {result.amount=}')  # stub notification
