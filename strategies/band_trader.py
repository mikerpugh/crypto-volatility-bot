import pandas as pd

def band_trading_backtest(df: pd.DataFrame, initial_cash=1000, stop_loss_pct=0.15):
    cash = initial_cash
    position = 0
    buy_price = None
    trades = []
    equity_curve = []

    for i in range(1, len(df)):
        row = df.iloc[i]
        price = row['close']
        lower = row['lower_band']
        upper = row['upper_band']

        # ENTRY: Buy when price dips below lower band
        if position == 0 and price < lower:
            position = cash / price
            buy_price = price
            cash = 0
            trades.append({'type': 'BUY', 'timestamp': row['timestamp'], 'price': price})

        # EXIT: Sell at stop-loss
        elif position > 0 and price < buy_price * (1 - stop_loss_pct):
            cash = position * price
            position = 0
            trades.append({'type': 'STOP-LOSS SELL', 'timestamp': row['timestamp'], 'price': price})
            buy_price = None

        # EXIT: Sell at upper band
        elif position > 0 and price > upper:
            cash = position * price
            position = 0
            trades.append({'type': 'SELL', 'timestamp': row['timestamp'], 'price': price})
            buy_price = None

        total_value = cash + (position * price if position > 0 else 0)
        equity_curve.append({'timestamp': row['timestamp'], 'equity': total_value})

    return pd.DataFrame(equity_curve), trades