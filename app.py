import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta

# Page config
st.set_page_config(page_title="Market Analyzer Dashboard", layout="wide")

def fetch_data(ticker, period="1y", interval="1d"):
    """
    Fetches historical data for a given ticker from Yahoo Finance.
    """
    try:
        data = yf.download(ticker, period=period, interval=interval)
        if data.empty:
            return None, None

        # Handle yfinance multi-index if necessary
        if isinstance(data.columns, pd.MultiIndex):
            if 'Close' in data.columns.levels[0]:
                data_close = data['Close']
                if isinstance(data_close, pd.DataFrame):
                    data_close = data_close.iloc[:, 0]
                return data, data_close

        if 'Close' not in data.columns:
             return data, None

        return data, data['Close']
    except Exception as e:
        st.error(f"Error fetching data for {ticker}: {e}")
        return None, None

def calculate_sma(close_prices, window):
    """
    Calculates the Simple Moving Average (SMA) for a given window.
    """
    return close_prices.rolling(window=window).mean()

def generate_signals(close_prices, short_window, long_window):
    """
    Generates buy/sell signals based on SMA crossovers.
    """
    signals = pd.DataFrame(index=close_prices.index)
    signals['short_mavg'] = calculate_sma(close_prices, short_window)
    signals['long_mavg'] = calculate_sma(close_prices, long_window)

    signals['signal'] = 0.0
    # Buy signal when short mavg crosses above long mavg
    signals.loc[signals.index[long_window:], 'signal'] = (
        signals['short_mavg'][long_window:] > signals['long_mavg'][long_window:]
    ).astype(float)

    # Generate trading orders
    signals['positions'] = signals['signal'].diff()

    return signals

def backtest_strategy(close_prices, signals, initial_capital=10000.0, stop_loss=None, take_profit=None):
    """
    Backtests the SMA crossover strategy with cash constraints and SL/TP.
    """
    cash = initial_capital
    shares = 0
    portfolio_value = []
    transaction_history = []
    entry_price = 0.0

    for i in range(len(close_prices)):
        current_price = float(close_prices.iloc[i])
        current_date = close_prices.index[i]

        # Check for SL/TP if in a position
        if shares > 0:
            change_pct = (current_price - entry_price) / entry_price

            triggered_exit = False
            exit_reason = ""

            if stop_loss and change_pct <= -stop_loss / 100:
                triggered_exit = True
                exit_reason = "Stop Loss"
            elif take_profit and change_pct >= take_profit / 100:
                triggered_exit = True
                exit_reason = "Take Profit"

            if triggered_exit:
                cash += shares * current_price
                transaction_history.append({
                    "Date": current_date,
                    "Action": f"SELL ({exit_reason})",
                    "Price": round(current_price, 2),
                    "Shares": shares,
                    "Cash": round(cash, 2)
                })
                shares = 0
                entry_price = 0.0

        # Check signals
        if shares == 0:
            if signals['positions'].iloc[i] == 1.0: # Golden Cross
                num_shares = cash // current_price
                if num_shares > 0:
                    shares = num_shares
                    cash -= shares * current_price
                    entry_price = current_price
                    transaction_history.append({
                        "Date": current_date,
                        "Action": "BUY (Golden Cross)",
                        "Price": round(current_price, 2),
                        "Shares": shares,
                        "Cash": round(cash, 2)
                    })
        elif shares > 0:
            if signals['positions'].iloc[i] == -1.0: # Death Cross
                cash += shares * current_price
                transaction_history.append({
                    "Date": current_date,
                    "Action": "SELL (Death Cross)",
                    "Price": round(current_price, 2),
                    "Shares": shares,
                    "Cash": round(cash, 2)
                })
                shares = 0
                entry_price = 0.0

        portfolio_value.append(cash + shares * current_price)

    results = pd.DataFrame(index=close_prices.index)
    results['portfolio_value'] = portfolio_value

    return results, transaction_history

def main():
    st.sidebar.title("Configuration")
    ticker = st.sidebar.selectbox("Asset Ticker", ["BTC-USD", "ETH-USD", "AAPL", "NVDA", "GOOGL", "MSFT", "TSLA"], index=0)
    # Allow custom ticker
    custom_ticker = st.sidebar.text_input("Or enter custom ticker:")
    if custom_ticker:
        ticker = custom_ticker

    initial_capital = st.sidebar.number_input("Initial Capital", value=100000.0, step=10000.0)
    strategy_type = st.sidebar.selectbox("Strategy Type", ["SMA Crossover"])

    col1, col2 = st.sidebar.columns(2)
    short_window = col1.number_input("Short SMA", value=20, min_value=1)
    long_window = col2.number_input("Long SMA", value=50, min_value=1)

    period = st.sidebar.selectbox("Historical Period", ["1mo", "3mo", "6mo", "1y", "2y", "5y", "max"], index=3)
    interval = st.sidebar.selectbox("Interval", ["1h", "1d"], index=1)

    st.sidebar.subheader("Risk Management")
    stop_loss = st.sidebar.slider("Stop Loss (%)", 0.0, 20.0, 5.0)
    take_profit = st.sidebar.slider("Take Profit (%)", 0.0, 50.0, 10.0)

    st.title("📈 Market Analyzer Dashboard")

    with st.spinner(f'Fetching data for {ticker}...'):
        data, close_prices = fetch_data(ticker, period, interval)

    if close_prices is not None:
        signals = generate_signals(close_prices, short_window, long_window)
        results, history = backtest_strategy(close_prices, signals, initial_capital, stop_loss, take_profit)

        # Metrics
        final_value = results['portfolio_value'].iloc[-1]
        total_return = (final_value / initial_capital - 1) * 100

        wins = 0
        losses = 0
        for i in range(0, len(history), 2):
            if i+1 < len(history):
                buy_price = history[i]['Price']
                sell_price = history[i+1]['Price']
                if sell_price > buy_price:
                    wins += 1
                else:
                    losses += 1

        win_rate = (wins / (wins + losses) * 100) if (wins + losses) > 0 else 0

        m1, m2, m3 = st.columns(3)
        m1.metric("Final Portfolio Value", f"${final_value:,.2f}")
        m2.metric("Total Return", f"{total_return:.2f}%")
        m3.metric("Win Rate", f"{win_rate:.1f}%")

        # Plotly Charts
        st.subheader("Price & SMA Crossover")
        fig_price = go.Figure()
        fig_price.add_trace(go.Scatter(x=close_prices.index, y=close_prices, name="Close Price", line=dict(color='rgba(128, 128, 128, 0.5)')))
        fig_price.add_trace(go.Scatter(x=signals.index, y=signals['short_mavg'], name=f"SMA {short_window}", line=dict(color='blue')))
        fig_price.add_trace(go.Scatter(x=signals.index, y=signals['long_mavg'], name=f"SMA {long_window}", line=dict(color='orange')))

        # Signals markers
        buys = signals[signals['positions'] == 1.0]
        sells = signals[signals['positions'] == -1.0]

        fig_price.add_trace(go.Scatter(x=buys.index, y=close_prices.loc[buys.index], mode='markers', name='BUY', marker=dict(symbol='triangle-up', size=12, color='green')))
        fig_price.add_trace(go.Scatter(x=sells.index, y=close_prices.loc[sells.index], mode='markers', name='SELL', marker=dict(symbol='triangle-down', size=12, color='red')))

        st.plotly_chart(fig_price, use_container_width=True)

        st.subheader("Portfolio Growth")
        fig_portfolio = go.Figure()
        fig_portfolio.add_trace(go.Scatter(x=results.index, y=results['portfolio_value'], name="Portfolio Value", fill='tozeroy'))
        st.plotly_chart(fig_portfolio, use_container_width=True)

        # Signals and Transaction History
        with st.expander("Latest Signals & Transaction History"):
            st.subheader("Latest 10 Signals")
            st.write(signals.tail(10))

            st.subheader("Transaction History")
            if history:
                st.table(pd.DataFrame(history))
            else:
                st.write("No trades executed.")
    else:
        st.error("Failed to load data. Please check the ticker symbol and try again.")

if __name__ == "__main__":
    main()
