# Autonomous Cryptocurrency Trading Bot (Student Project)

## What this project does

This project is a **paper-trading** cryptocurrency bot for BTC/USDT.

- It reads public BTC/USDT market data from Binance.
- It calculates a 50-hour Simple Moving Average (SMA 50).
- It calculates a 14-period Relative Strength Index (RSI 14).
- It generates BUY, SELL, or HOLD signals.
- It uses simulated money only; no real trades are placed.
- It starts with a simulated balance of 10,000 USDT.
- It uses a 2% stop-loss and 4% take-profit.

## Files

1. `bot_logic.py` — trading logic and market-data processing.
2. `app.py` — Streamlit dashboard.
3. `requirements.txt` — required Python packages.
4. `README.md` — project explanation and setup instructions.

## Trading strategy

### BUY
Price crosses above the 50-hour SMA and RSI is below 70.

### SELL
Price crosses below the 50-hour SMA and RSI is above 30.

### HOLD
If neither condition is met, no new trade is made.

## How to run on a computer

Python 3.8+ is recommended.

1. Put all four files in the same folder.
2. Open Terminal / Command Prompt in that folder.
3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Start the dashboard:

```bash
streamlit run app.py
```

5. Open the local address shown by Streamlit, usually:

`http://localhost:8501`

## Important

This is a student demonstration project. It does **not** use real money and does not need Binance API keys.
