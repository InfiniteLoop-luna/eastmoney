from src.sdk.em_wrapper import EastMoneyTrader

class Account:
    """
    Represents a single trading account.
    """
    def __init__(self, account_id, password, mock=True):
        self.account_id = account_id
        self.trader = EastMoneyTrader(account_id, password, mock=mock)
        self.is_active = False

    def connect(self):
        """
        Connects the account using the underlying trader SDK.
        """
        success = self.trader.login()
        if success:
            self.is_active = True
        return success

    def get_info(self):
        """
        Returns account information (balance, positions).
        """
        if not self.is_active:
            return None
        return self.trader.get_assets()

    def place_order(self, symbol, volume, price, side):
        """
        Delegates order placement to the trader.
        """
        if not self.is_active:
            return None
        return self.trader.place_order(symbol, volume, price, side)

    def cancel_order(self, order_id):
        if not self.is_active:
            return False
        return self.trader.cancel_order(order_id)
