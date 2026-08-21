import pandas as pd
import requests


class PaperTradingBot:
    def __init__(self, initial_balance=10000):
        self.initial_balance = float(initial_balance)
        self.usdt_balance = float(initial_balance)
        self.btc_balance = 0.0
        self.in_position = False
        self.entry_price = 0.0
        self.stop_loss_price = 0.0
        self.take_profit_price = 0.0
        self.trade_history = []

    def get_market_data(self):
        """Fetch the latest 100 one-hour BTC/USDT candles from Binance public API."""
        url = "https://api.binance.com/api/v3/klines"
        params = {"symbol": "BTCUSDT", "interval": "1h", "limit": 100}

        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        df = pd.DataFrame(data, columns=[
            "timestamp", "open", "high", "low", "close", "volume",
            "close_time", "quote_asset_volume", "number_of_trades",
            "taker_buy_base_asset_volume", "taker_buy_quote_asset_volume",
            "ignore"
        ])

        df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
        df["close"] = pd.to_numeric(df["close"])
        return df[["timestamp", "close"]]

    def calculate_indicators(self, df):
        """Calculate 50-period SMA and 14-period RSI."""
        df = df.copy()
        df["SMA_50"] = df["close"].rolling(window=50).mean()

        delta = df["close"].diff()
        gain = delta.clip(lower=0).rolling(window=14).mean()
        loss = (-delta.clip(upper=0)).rolling(window=14).mean()

        rs = gain / loss.replace(0, pd.NA)
        df["RSI_14"] = 100 - (100 / (1 + rs))
        return df

    def generate_signal(self, df):
        """Generate BUY, SELL, or HOLD from SMA crossover and RSI."""
        latest = df.iloc[-1]
        previous = df.iloc[-2]

        price = float(latest["close"])
        sma = latest["SMA_50"]
        rsi = latest["RSI_14"]
        prev_sma = previous["SMA_50"]
        prev_price = float(previous["close"])

        if pd.isna(sma) or pd.isna(rsi) or pd.isna(prev_sma):
            return "HOLD", price, float(rsi) if not pd.isna(rsi) else 0.0

        if prev_price < prev_sma and price > sma and rsi < 70:
            return "BUY", price, float(rsi)

        if prev_price > prev_sma and price < sma and rsi > 30:
            return "SELL", price, float(rsi)

        return "HOLD", price, float(rsi)

    def execute_trade(self, signal, current_price):
        """Execute simulated trades with 2% stop-loss and 4% take-profit."""
        current_price = float(current_price)

        if self.in_position:
            if current_price <= self.stop_loss_price:
                self.usdt_balance = self.btc_balance * current_price
                self.trade_history.append({
                    "Type": "SELL (SL)",
                    "Price": current_price,
                    "USDT": self.usdt_balance
                })
                self.btc_balance = 0.0
                self.in_position = False
                return "Stop-Loss Triggered"

            if current_price >= self.take_profit_price:
                self.usdt_balance = self.btc_balance * current_price
                self.trade_history.append({
                    "Type": "SELL (TP)",
                    "Price": current_price,
                    "USDT": self.usdt_balance
                })
                self.btc_balance = 0.0
                self.in_position = False
                return "Take-Profit Triggered"

        if signal == "BUY" and not self.in_position:
            self.btc_balance = self.usdt_balance / current_price
            self.usdt_balance = 0.0
            self.entry_price = current_price
            self.stop_loss_price = current_price * 0.98
            self.take_profit_price = current_price * 1.04
            self.in_position = True
            self.trade_history.append({
                "Type": "BUY",
                "Price": current_price,
                "USDT": 0.0
            })
            return "Bought BTC"

        if signal == "SELL" and self.in_position:
            self.usdt_balance = self.btc_balance * current_price
            self.trade_history.append({
                "Type": "SELL",
                "Price": current_price,
                "USDT": self.usdt_balance
            })
            self.btc_balance = 0.0
            self.in_position = False
            return "Sold BTC"

        return "Holding"

    def get_total_balance(self, current_price):
        """Return current simulated portfolio value in USDT."""
        if self.in_position:
            return self.btc_balance * float(current_price)
        return self.usdt_balance
