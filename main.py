import time
import logging
import os
from src.core.manager import AccountManager

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger(__name__)

# To use real SDK, set USE_REAL_SDK environment variable to "true"
# And provide account credentials
USE_REAL_SDK = os.getenv("USE_REAL_SDK", "false").lower() == "true"

def main():
    logger.info("Starting East Money Multi-Account Trading System...")
    if USE_REAL_SDK:
        logger.info("Running in REAL SDK mode.")
    else:
        logger.info("Running in MOCK mode.")

    # Initialize Manager
    manager = AccountManager()

    # Add Accounts
    if USE_REAL_SDK:
        # Load from environment or use placeholders
        # Replace these with actual credentials for real testing
        acc_id = os.getenv("EM_ACCOUNT_ID", "YOUR_ACCOUNT_ID")
        acc_pass = os.getenv("EM_PASSWORD", "YOUR_PASSWORD")
        
        if acc_id == "YOUR_ACCOUNT_ID":
            logger.warning("Please set EM_ACCOUNT_ID and EM_PASSWORD environment variables for real testing.")
            return

        logger.info(f"Adding real account {acc_id}...")
        manager.add_account(acc_id, acc_pass, mock=False)
    else:
        # Add Mock Accounts
        account1_id = "880001"
        account2_id = "880002"
        
        logger.info("Adding mock accounts...")
        manager.add_account(account1_id, "password123", mock=True)
        manager.add_account(account2_id, "password456", mock=True)

    # Display Initial Assets
    logger.info("Initial Account Summary:")
    manager.print_summary()

    # Delegate Order (Buy Signal)
    symbol = "600519" # Kweichow Moutai
    volume = 100
    price = 1800.0
    side = "buy"

    logger.info(f"\n--- Broadcasting Order: {side.upper()} {symbol} @ {price} x {volume} ---")
    results = manager.broadcast_order(symbol, volume, price, side)
    
    for acc_id, res in results.items():
        if res:
            logger.info(f"Account {acc_id} Order Result: ID={res.get('order_id', 'N/A')}, Status={res.get('status', 'Unknown')}")
            if 'raw_response' in res:
                logger.info(f"Raw Response: {res['raw_response']}")
        else:
            logger.error(f"Account {acc_id} Order Failed")

    # Wait for execution
    time.sleep(1)

    # Display Updated Assets
    logger.info("Updated Account Summary:")
    manager.print_summary()

    logger.info("\nSystem demonstration complete.")

if __name__ == "__main__":
    main()
