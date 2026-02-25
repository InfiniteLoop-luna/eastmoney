import logging
from src.core.account import Account

logger = logging.getLogger(__name__)

class AccountManager:
    """
    Manages multiple trading accounts.
    """
    def __init__(self):
        self.accounts = {}

    def add_account(self, account_id, password, mock=True):
        """
        Adds a new account to the manager.
        """
        if account_id in self.accounts:
            logger.warning(f"Account {account_id} already exists.")
            return False
        
        account = Account(account_id, password, mock=mock)
        if account.connect():
            self.accounts[account_id] = account
            logger.info(f"Account {account_id} added and connected.")
            return True
        else:
            logger.error(f"Failed to connect account {account_id}.")
            return False

    def remove_account(self, account_id):
        if account_id in self.accounts:
            del self.accounts[account_id]
            logger.info(f"Account {account_id} removed.")
            return True
        return False

    def get_account(self, account_id):
        return self.accounts.get(account_id)

    def get_all_accounts(self):
        return list(self.accounts.values())

    def get_all_assets(self):
        """
        Collects asset information from all accounts.
        """
        assets = {}
        for account_id, account in self.accounts.items():
            assets[account_id] = account.get_info()
        return assets

    def broadcast_order(self, symbol, volume, price, side):
        """
        Places an order on ALL managed accounts.
        This is useful for signal copying.
        """
        results = {}
        for account_id, account in self.accounts.items():
            logger.info(f"Broadcasting order to account {account_id}...")
            result = account.place_order(symbol, volume, price, side)
            results[account_id] = result
        return results

    def execute_for_accounts(self, account_ids, symbol, volume, price, side):
        """
        Places an order on specific accounts.
        """
        results = {}
        for account_id in account_ids:
            if account_id in self.accounts:
                logger.info(f"Executing order for account {account_id}...")
                result = self.accounts[account_id].place_order(symbol, volume, price, side)
                results[account_id] = result
            else:
                logger.warning(f"Account {account_id} not found.")
        return results

    def print_summary(self):
        """
        Prints a summary report of all accounts.
        """
        print("\n" + "="*60)
        print(f"{'Account ID':<15} | {'Cash':<15} | {'Positions'}")
        print("-" * 60)
        
        assets = self.get_all_assets()
        for account_id, asset in assets.items():
            cash = asset.get('cash', 0.0)
            positions = asset.get('positions', [])
            pos_str = ", ".join([f"{p['code']}({p['volume']})" for p in positions]) if positions else "None"
            print(f"{account_id:<15} | {cash:<15.2f} | {pos_str}")
        print("="*60 + "\n")
