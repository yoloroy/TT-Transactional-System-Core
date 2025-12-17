from decimal import Decimal


class InsufficientFundsException(Exception):
    def __init__(self, wallet_id: int, balance: Decimal, deduction: Decimal):
        self.wallet_id = wallet_id
        self.balance = balance
        self.deduction = deduction

        self.args = self.wallet_id, self.balance, self.deduction
        super().__init__(self.args)


class WalletNotFound(Exception):
    def __init__(self, wallet_id: int):
        self.wallet_id = wallet_id
        self.args = self.wallet_id,
        super().__init__(self.args)
