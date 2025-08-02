import pandas as pd

def backtest_volatility(df: pd.DataFrame, entry_vol_thresh=0.000, exit_vol_thresh=0.005, initial_cash=1000):
    cash = initial_cash
    position = 0
    trades = []
    equity_curve = []

    for i in range(1, len(df)):
        row = df.iloc[i]
        prev_row = df.iloc[i - 1]
        price = row['close']

        # Entry condition
        if row['volatility'] > entry_vol_thresh and position == 0:
            position = cash / price
            cash = 0
            buy_price = price  # record the buy price
            trades.append({'type': 'BUY', 'timestamp': row['timestamp'], 'price': price})

        # Exit condition: only sell if not at a loss
        elif row['volatility'] < exit_vol_thresh and position > 0 and price >= buy_price:
            cash = position * price
            position = 0
            trades.append({'type': 'SELL', 'timestamp': row['timestamp'], 'price': price})
            buy_price = None

        total_value = cash + position * price
        equity_curve.append({'timestamp': row['timestamp'], 'equity': total_value})

    return pd.DataFrame(equity_curve), trades