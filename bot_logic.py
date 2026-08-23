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
        """
        Get the latest 100 one-hour BTC/USDT candles
        from OKX public market data API.
        """

        url = "https://www.okx.com/api/v5/market/candles"

        params = {
            "instId": "BTC-USDT",
            "bar": "1H",
            "limit": "100"
        }

        response = requests.get(
            url,
            params=params,
            timeout=15
        )

        response.raise_for_status()

        result = response.json()

        if result.get("code") != "0":
            raise Exception(
                result.get("msg", "OKX API error")
            )

        data = result.get("data", [])

        if not data:
            raise Exception("No market data received from OKX.")

        df = pd.DataFrame(
            data,
            columns=[
                "timestamp",
                "open",
                "high",
                "low",
                "close",
                "volume",
                "volume_currency",
                "volume_currency_quote",
                "confirm"
            ]
        )

        df["timestamp"] = pd.to_datetime(
            pd.to_numeric(df["timestamp"]),
            unit="ms"
        )

        df["close"] = pd.to_numeric(
            df["close"],
            errors="coerce"
        )

        df = df.dropna(
            subset=["timestamp", "close"]
        )

        # OKX returns newest candles first.
        # Reverse them so the oldest candle comes first.
        df = df.sort_values(
            "timestamp"
        ).reset_index(drop=True)

        return df[
            ["timestamp", "close"]
        ]


    def calculate_indicators(self, df):
        """
        Calculate 50-period SMA and 14-period RSI.
        """

        df = df.copy()

        df["SMA_50"] = (
            df["close"]
            .rolling(window=50)
            .mean()
        )

        delta = df["close"].diff()

        gain = (
            delta
            .clip(lower=0)
            .rolling(window=14)
            .mean()
        )

        loss = (
            (-delta)
            .clip(lower=0)
            .rolling(window=14)
            .mean()
        )

        rs = gain / loss.replace(
            0,
            pd.NA
        )

        df["RSI_14"] = (
            100 - (100 / (1 + rs))
        )

        return df


    def generate_signal(self, df):
        """
        Generate BUY, SELL, or HOLD
        using SMA crossover and RSI.
        """

        latest = df.iloc[-1]
        previous = df.iloc[-2]

        price = float(
            latest["close"]
        )

        sma = latest["SMA_50"]
        rsi = latest["RSI_14"]

        prev_sma = previous["SMA_50"]
        prev_price = float(
            previous["close"]
        )

        if (
            pd.isna(sma)
            or pd.isna(rsi)
            or pd.isna(prev_sma)
        ):
            return "HOLD", price, 50.0

        # BUY when price crosses above SMA
        if (
            prev_price <= prev_sma
            and price > sma
            and rsi < 70
        ):
            return "BUY", price, float(rsi)

        # SELL when price crosses below SMA
        if (
            prev_price >= prev_sma
            and price < sma
            and rsi > 30
        ):
            return "SELL", price, float(rsi)

        return "HOLD", price, float(rsi)


    def execute_trade(self, signal, current_price):
        """
        Execute simulated paper trades only.

        Stop loss = 2% below entry.
        Take profit = 4% above entry.
        """

        current_price = float(current_price)

        # -------------------------------------------------
        # Existing position: check stop loss / take profit
        # -------------------------------------------------

        if self.in_position:

            if current_price <= self.stop_loss_price:

                self.usdt_balance = (
                    self.btc_balance * current_price
                )

                self.trade_history.append({
                    "Type": "SELL (SL)",
                    "Price": current_price,
                    "USDT": self.usdt_balance
                })

                self.btc_balance = 0.0
                self.in_position = False
                self.entry_price = 0.0

                return "Stop-Loss Triggered"

            if current_price >= self.take_profit_price:

                self.usdt_balance = (
                    self.btc_balance * current_price
                )

                self.trade_history.append({
                    "Type": "SELL (TP)",
                    "Price": current_price,
                    "USDT": self.usdt_balance
                })

                self.btc_balance = 0.0
                self.in_position = False
                self.entry_price = 0.0

                return "Take-Profit Triggered"


        # -------------------------------------------------
        # BUY
        # -------------------------------------------------

        if (
            signal == "BUY"
            and not self.in_position
            and self.usdt_balance > 0
        ):

            self.btc_balance = (
                self.usdt_balance / current_price
            )

            self.usdt_balance = 0.0

            self.entry_price = current_price

            # 2% stop loss
            self.stop_loss_price = (
                current_price * 0.98
            )

            # 4% take profit
            self.take_profit_price = (
                current_price * 1.04
            )

            self.in_position = True

            self.trade_history.append({
                "Type": "BUY",
                "Price": current_price,
                "USDT": 0.0
            })

            return "Bought BTC"


        # -------------------------------------------------
        # SELL
        # -------------------------------------------------

        if (
            signal == "SELL"
            and self.in_position
        ):

            self.usdt_balance = (
                self.btc_balance * current_price
            )

            self.trade_history.append({
                "Type": "SELL",
                "Price": current_price,
                "USDT": self.usdt_balance
            })

            self.btc_balance = 0.0
            self.in_position = False

            self.entry_price = 0.0
            self.stop_loss_price = 0.0
            self.take_profit_price = 0.0

            return "Sold BTC"


        return "Holding"


    def get_total_balance(self, current_price):
        """
        Return the current simulated portfolio value.
        """

        current_price = float(current_price)

        if self.in_position:
            return (
                self.btc_balance
                * current_price
            )

        return self.usdt_balance
