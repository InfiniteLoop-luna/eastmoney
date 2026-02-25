import logging
import time
import random
import sys
import os

# Try to import EmQuantAPI
try:
    # Attempt relative import
    from .EmQuantAPI import c as EmQuantAPI
except ImportError:
    # Attempt absolute import if relative fails
    try:
        from EmQuantAPI import c as EmQuantAPI
    except ImportError:
        EmQuantAPI = None

# setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class EastMoneyTrader:
    """
    Wrapper for East Money (东方财富) SDK.
    This class abstracts the underlying SDK calls for multi-account management.
    """

    def __init__(self, account_id, password, mock=True):
        self.account_id = account_id
        self.password = password
        self.is_connected = False
        self.mock = mock
        
        # Mock initial state
        if self.mock:
            self.mock_assets = {
                "cash": 1000000.0,  # 1 million initial cash
                "positions": {}      # Key: symbol, Value: {volume, avg_price}
            }

        if not self.mock and EmQuantAPI is None:
            logger.error("EmQuantAPI not found. Switching to mock mode.")
            self.mock = True

    def login(self):
        """
        Login to the trading account.
        """
        logger.info(f"Logging in for account {self.account_id}...")
        if self.mock:
            time.sleep(1) # Simulate network delay
            self.is_connected = True
            logger.info(f"Account {self.account_id} logged in successfully (MOCK).")
            return True
        
        # Real implementation
        try:
            # EmQuantAPI.start takes options string. 
            # Format: "ForceLogin=1,UserName=xxx,Password=yyy"
            login_options = f"ForceLogin=1,UserName={self.account_id},Password={self.password}"
            data = EmQuantAPI.start(login_options)
            
            if data.ErrorCode == 0:
                self.is_connected = True
                logger.info(f"Account {self.account_id} logged in successfully (Real SDK).")
                return True
            else:
                logger.error(f"Login failed: {data.ErrorMsg} (Code: {data.ErrorCode})")
                return False
        except Exception as e:
            logger.error(f"Login failed with exception: {e}")
            return False

    def get_assets(self):
        """
        Get current assets (balance, positions).
        Returns a dict with 'cash', 'positions'.
        """
        if not self.is_connected:
            logger.warning(f"Account {self.account_id} not connected.")
            return None

        if self.mock:
            # Return simulated data
            pos_list = []
            for symbol, data in self.mock_assets["positions"].items():
                pos_list.append({
                    "code": symbol,
                    "volume": data["volume"],
                    "avg_price": round(data["avg_price"], 2),
                    "market_value": round(data["volume"] * data["avg_price"], 2) # simplified
                })
            
            return {
                "cash": round(self.mock_assets["cash"], 2),
                "positions": pos_list
            }
        
        # Real implementation
        try:
            # pquery returns portfolio data
            # We assume it returns something we can parse.
            # options="" implies query all
            data = EmQuantAPI.pquery()
            if data.ErrorCode != 0:
                logger.error(f"Failed to query assets: {data.ErrorMsg}")
                return {}
            
            # TODO: Parse 'data' to extract cash and positions.
            # The structure of data.Data depends on return type.
            # For now, we return the raw data or a simplified version if possible.
            # This requires knowing the exact return structure of pquery.
            logger.info(f"Asset query result: {data}")
            
            # Placeholder parsing - real implementation depends on SDK return format
            return {
                "raw_data": str(data),
                "cash": 0.0, 
                "positions": []
            }
        except Exception as e:
            logger.error(f"Get assets failed: {e}")
            return {}

    def get_quote(self, symbol):
        """
        Get real-time quote for a symbol.
        """
        if self.mock:
            # Simulate random price
            base_price = 10.0
            if symbol == "600519": base_price = 1850.0
            elif symbol == "000001": base_price = 15.5
            
            current_price = base_price * (1 + random.uniform(-0.02, 0.02))
            return {
                "symbol": symbol,
                "price": round(current_price, 2),
                "timestamp": time.time()
            }
        
        # Real implementation
        try:
            # csq is for subscription, cst is for snapshot?
            # csqsnapshot might be better for single quote
            data = EmQuantAPI.csqsnapshot(symbol, "Now")
            if data.ErrorCode == 0:
                # Parse data
                return {"symbol": symbol, "data": str(data.Data)}
            return {}
        except Exception as e:
            logger.error(f"Get quote failed: {e}")
            return {}

    def place_order(self, symbol, volume, price, side):
        """
        Place an order.
        side: 'buy' or 'sell'
        """
        if not self.is_connected:
            logger.error(f"Cannot place order. Account {self.account_id} not connected.")
            return None

        logger.info(f"Account {self.account_id} placing order: {side.upper()} {symbol}, vol={volume}, price={price}")
        
        if self.mock:
            time.sleep(0.5)
            
            total_cost = volume * price
            if side == 'buy':
                if self.mock_assets["cash"] >= total_cost:
                    self.mock_assets["cash"] -= total_cost
                    if symbol in self.mock_assets["positions"]:
                        # Ensure we're working with a dictionary
                        pos_data = self.mock_assets["positions"][symbol]
                        old_vol = pos_data["volume"]
                        old_avg = pos_data["avg_price"]
                        new_vol = old_vol + volume
                        new_avg = (old_vol * old_avg + total_cost) / new_vol
                        self.mock_assets["positions"][symbol]["volume"] = new_vol
                        self.mock_assets["positions"][symbol]["avg_price"] = new_avg
                    else:
                        self.mock_assets["positions"][symbol] = {"volume": volume, "avg_price": price}
                else:
                    logger.error(f"Not enough cash to buy {symbol}")
                    return None
            elif side == 'sell':
                if symbol in self.mock_assets["positions"] and self.mock_assets["positions"][symbol]["volume"] >= volume:
                    self.mock_assets["positions"][symbol]["volume"] -= volume
                    self.mock_assets["cash"] += total_cost
                    if self.mock_assets["positions"][symbol]["volume"] == 0:
                        del self.mock_assets["positions"][symbol]
                else:
                    logger.error(f"Not enough position to sell {symbol}")
                    return None

            order_id = f"ORD_{int(time.time())}_{random.randint(1000, 9999)}"
            logger.info(f"Order placed successfully. OrderID: {order_id}")
            return {
                "order_id": order_id,
                "status": "submitted",
                "symbol": symbol,
                "volume": volume,
                "price": price,
                "side": side
            }

        # Real implementation
        try:
            # porder(cls, combincode, orderdict, remark="",options="")
            # We assume 'combincode' is the account_id
            
            optype = 0
            if side == 'buy': optype = 1 # eOT_buy
            elif side == 'sell': optype = 2 # eOT_sell
            
            order_dict = {
                "code": [symbol],
                "volume": [volume],
                "price": [price],
                "optype": [optype],
                # "cost": [0],
                # "rate": [0],
                # "reserve": [0]
            }
            
            data = EmQuantAPI.porder(self.account_id, order_dict, remark="AutoOrder")
            
            if data.ErrorCode == 0:
                logger.info(f"Real order placed: {data}")
                return {
                    "status": "submitted", 
                    "raw_response": str(data)
                }
            else:
                logger.error(f"Order placement failed: {data.ErrorMsg}")
                return None
                
        except Exception as e:
            logger.error(f"Place order failed: {e}")
            return None

    def cancel_order(self, order_id):
        """
        Cancel an existing order.
        """
        logger.info(f"Account {self.account_id} canceling order: {order_id}")
        if self.mock:
            return True
            
        # Real implementation
        try:
            # pdelete(cls, combincode, ordernumber)
            data = EmQuantAPI.pdelete(self.account_id, order_id)
            if data.ErrorCode == 0:
                return True
            return False
        except Exception as e:
            logger.error(f"Cancel order failed: {e}")
            return False
