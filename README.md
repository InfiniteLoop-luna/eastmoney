# East Money Multi-Account Trading System

This project is a multi-account trading management system designed to work with the East Money (东方财富) SDK (Choice/EmQuantAPI or Trading API).

It provides a unified platform to:
1.  Manage multiple trading accounts.
2.  View aggregated asset information.
3.  Automatically delegate orders to multiple accounts (Signal Copying).

## Project Structure

```
d:\project\east
├── main.py                 # Entry point script
├── src
│   ├── core
│   │   ├── account.py      # Individual account logic
│   │   └── manager.py      # Multi-account management logic
│   └── sdk
│       └── em_wrapper.py   # Wrapper for East Money SDK (Mock & Real Interface)
└── README.md
```

## How to Run (Mock Mode)

The project comes with a **Mock Mode** enabled by default, which simulates trading without connecting to real servers.

1.  Run the main script:
    ```bash
    python main.py
    ```
2.  You will see the system:
    -   Login to 2 mock accounts.
    -   Display initial assets (1,000,000 Cash).
    -   Broadcast a "BUY" order for 600519 (Moutai).
    -   Display updated assets showing the cash deduction and new position.

## Integration with Real SDK

The real East Money SDK (EmQuantAPI) has been integrated into `src/sdk/em_wrapper.py`.

To use this with the real East Money SDK:

1.  **Environment Setup**: Ensure `src/sdk/libs` contains the platform-specific libraries (DLL/SO). (Already configured for Windows x64).
2.  **Configuration**:
    -   Set `USE_REAL_SDK=true` environment variable.
    -   Set `EM_ACCOUNT_ID` and `EM_PASSWORD` environment variables with your credentials.
    -   Alternatively, modify `main.py` to hardcode your credentials.

3.  **Run**:
    ```powershell
    # Windows PowerShell example
    $env:USE_REAL_SDK="true"
    $env:EM_ACCOUNT_ID="your_account_id"
    $env:EM_PASSWORD="your_password"
    python main.py
    ```

Note: 
-   The real SDK requires a valid Choice/EmQuant account and appropriate permissions.
-   If the real SDK fails to load or login, the system will fallback to Mock Mode or log an error.

## Features

-   **Account Abstraction**: `Account` class handles individual connection and state.
-   **Central Management**: `AccountManager` handles adding/removing accounts and aggregation.
-   **Order Broadcasting**: `broadcast_order` sends the same order to all connected accounts, useful for strategy execution or copy trading.
-   **Extensible**: You can add more strategies in `src/strategies` and call the manager's execute methods.
