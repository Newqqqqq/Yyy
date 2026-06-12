import pytest
import pandas as pd
import numpy as np
from market_analyzer import calculate_sma, generate_signals

def test_calculate_sma():
    data = pd.Series([10, 20, 30, 40, 50])
    sma = calculate_sma(data, window=2)
    assert pd.isna(sma[0])
    assert sma[1] == 15
    assert sma[2] == 25
    assert sma[3] == 35
    assert sma[4] == 45

def test_generate_signals():
    # Create mock data with a crossover
    # Short window 2, Long window 4
    close_prices = pd.Series([10, 11, 12, 13, 14, 15, 14, 13, 12, 11])

    signals = generate_signals(close_prices, short_window=2, long_window=4)

    assert 'signal' in signals.columns
    assert 'short_mavg' in signals.columns
    assert 'long_mavg' in signals.columns

    # Check if signals are generated (either 0.0 or 1.0)
    assert signals['signal'].isin([0.0, 1.0]).all()
