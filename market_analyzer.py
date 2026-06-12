import yfinance as yf
import pandas as pd
import argparse

def fetch_data(ticker, period="1y", interval="1d"):
    """
    Fetches historical data for a given ticker from Yahoo Finance.
    """
    try:
        data = yf.download(ticker, period=period, interval=interval)
        if data.empty:
            print(f"No data found for {ticker}")
            return None

        # Ensure 'Close' is a Series even if yfinance returns a MultiIndex DataFrame
        if isinstance(data.columns, pd.MultiIndex):
            # If MultiIndex, 'Close' might be ( 'Close', 'TICKER' )
            if 'Close' in data.columns.levels[0]:
                data_close = data['Close']
                if isinstance(data_close, pd.DataFrame):
                    data_close = data_close.iloc[:, 0]
                return data, data_close

        return data, data['Close']
    except Exception as e:
        print(f"Error fetching data for {ticker}: {e}")
        return None, None

def calculate_sma(close_prices, window):
    """
    Calculates the Simple Moving Average (SMA) for a given window.
    """
    return close_prices.rolling(window=window).mean()

def generate_signals(close_prices, short_window=20, long_window=50):
    """
    Generates buy/sell signals based on SMA crossovers.
    """
    signals = pd.DataFrame(index=close_prices.index)
    signals['signal'] = 0.0

    signals['short_mavg'] = calculate_sma(close_prices, short_window)
    signals['long_mavg'] = calculate_sma(close_prices, long_window)

    # Create signals after the initial windows are filled
    signals.loc[signals.index[short_window:], 'signal'] = 0.0

    # Buy signal when short mavg crosses above long mavg
    signals.loc[signals['short_mavg'] > signals['long_mavg'], 'signal'] = 1.0

    # Sell signal when short mavg crosses below long mavg
    signals.loc[signals['short_mavg'] <= signals['long_mavg'], 'signal'] = 0.0

    # Generate trading orders
    signals['positions'] = signals['signal'].diff()

    return signals

def backtest_strategy(close_prices, signals, initial_capital=10000.0):
    """
    Backtests the SMA crossover strategy.
    """
    positions = pd.DataFrame(index=signals.index).fillna(0.0)

    # Simplification: we buy/sell 10 units at each signal
    positions['asset'] = 10 * signals['signal']

    # Initialize the portfolio with value owned
    portfolio = positions.multiply(close_prices, axis=0)

    # Store the difference in units owned
    pos_diff = positions.diff()

    # Add 'holdings' (returns the cumulative value of the portfolio)
    portfolio['holdings'] = (positions.multiply(close_prices, axis=0)).sum(axis=1)

    # Add 'cash' (returns the remaining cash after buying/selling)
    portfolio['cash'] = initial_capital - (pos_diff.multiply(close_prices, axis=0)).sum(axis=1).cumsum()

    # Add 'total' (returns the total value of the portfolio)
    portfolio['total'] = portfolio['cash'] + portfolio['holdings']

    # Add 'returns'
    portfolio['returns'] = portfolio['total'].pct_change()

    return portfolio

def main():
    parser = argparse.ArgumentParser(description="Market Analysis Tool")
    parser.add_argument("--ticker", type=str, default="BTC-USD", help="Ticker symbol (default: BTC-USD)")
    parser.add_argument("--period", type=str, default="1y", help="Data period (e.g., 1y, 6mo, 1mo, 5y)")
    parser.add_argument("--interval", type=str, default="1d", help="Data interval (e.g., 1d, 1h)")
    parser.add_argument("--initial-capital", type=float, default=10000.0, help="Initial capital for backtesting")

    args = parser.parse_args()

    print(f"Analyzing {args.ticker}...")
    data, close_prices = fetch_data(args.ticker, args.period, args.interval)

    if close_prices is not None:
        signals = generate_signals(close_prices)
        portfolio = backtest_strategy(close_prices, signals, args.initial_capital)

        print("\n--- Summary ---")
        print(f"Ticker: {args.ticker}")
        print(f"Initial Capital: {args.initial_capital}")
        print(f"Final Portfolio Value: {portfolio['total'].iloc[-1]:.2f}")
        print(f"Total Return: {(portfolio['total'].iloc[-1] / args.initial_capital - 1) * 100:.2f}%")

        print("\nLast 5 signals:")
        print(signals.tail())
    else:
        print("Failed to analyze data.")

if __name__ == "__main__":
    main()
