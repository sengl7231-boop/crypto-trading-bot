import time
import streamlit as st
from bot_logic import PaperTradingBot

st.set_page_config(
    page_title="BTC Paper Trading Bot",
    page_icon="🤖",
    layout="wide",
)

st.title("🤖 Autonomous BTC/USDT Paper Trading Bot")
st.caption("Student project • Live public market data • Simulated money only")

if "bot" not in st.session_state:
    st.session_state.bot = PaperTradingBot(initial_balance=10000)

bot = st.session_state.bot

try:
    df = bot.get_market_data()
    df = bot.calculate_indicators(df)
    signal, price, rsi = bot.generate_signal(df)
    action = bot.execute_trade(signal, price)
    total_balance = bot.get_total_balance(price)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("BTC Price", f"${price:,.2f}")
    col2.metric("RSI (14)", f"{rsi:.2f}")
    col3.metric("Signal", signal)
    col4.metric("Portfolio", f"${total_balance:,.2f}")

    st.subheader("Price & SMA")
    chart_df = df.set_index("timestamp")[["close", "SMA_50"]]
    st.line_chart(chart_df)

    left, right = st.columns(2)

    with left:
        st.subheader("Current Position")
        st.write(f"**In position:** {'Yes' if bot.in_position else 'No'}")
        st.write(f"**BTC balance:** {bot.btc_balance:.8f}")
        st.write(f"**USDT balance:** ${bot.usdt_balance:,.2f}")
        if bot.in_position:
            st.write(f"**Entry price:** ${bot.entry_price:,.2f}")
            st.write(f"**Stop-loss:** ${bot.stop_loss_price:,.2f}")
            st.write(f"**Take-profit:** ${bot.take_profit_price:,.2f}")

    with right:
        st.subheader("Latest Trade Action")
        st.info(action)
        st.write(f"**Initial balance:** ${bot.initial_balance:,.2f}")
        st.write(f"**Current balance:** ${total_balance:,.2f}")
        profit = total_balance - bot.initial_balance
        st.write(f"**Profit / Loss:** ${profit:,.2f}")

    st.subheader("Trade History")
    if bot.trade_history:
        st.dataframe(bot.trade_history, use_container_width=True)
    else:
        st.write("No trades yet.")

    st.caption("The app refreshes every 60 seconds. No real money is used.")

except Exception as e:
    st.error(f"Could not fetch market data: {e}")
    st.info("Check your internet connection and try again.")

time.sleep(60)
st.rerun()
