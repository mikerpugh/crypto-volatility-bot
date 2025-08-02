import ccxt
import pandas as pd
import os
from datetime import datetime
from backtester.basic_volatility import backtest_volatility

# CONFIG
SYMBOL = 'BTC/USDT'
TIMEFRAME = '1h'
LIMIT = 500  # max bars per request (for free tier)
DATA_DIR = 'data'

def fetch_data(symbol: str, timeframe: str, limit: int = 500) -> pd.DataFrame:
    print(f"Fetching {limit} candles for {symbol} ({timeframe}) from Binance US...")
    exchange = ccxt.binanceus()
    ohlcv = exchange.fetch_ohlcv(symbol, timeframe=timeframe, limit=limit)

    df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
    df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
    return df

def save_data(df: pd.DataFrame, symbol: str, timeframe: str):
    filename = f"{symbol.replace('/', '')}_{timeframe}_{datetime.now().strftime('%Y%m%d%H%M%S')}.csv"
    os.makedirs(DATA_DIR, exist_ok=True)
    filepath = os.path.join(DATA_DIR, filename)
    df.to_csv(filepath, index=False)
    print(f"Saved data to {filepath}")

def add_volatility(df: pd.DataFrame, window: int = 24) -> pd.DataFrame:
    # Calculate log returns
    df['returns'] = df['close'].pct_change()

    # Rolling standard deviation (volatility)
    df['volatility'] = df['returns'].rolling(window=window).std()

    return df

def main():
    df = fetch_data(SYMBOL, TIMEFRAME, LIMIT)
    df = add_volatility(df)

    print(df[['timestamp', 'close', 'returns', 'volatility']].tail(10))  # View last rows
    save_data(df, SYMBOL, TIMEFRAME)

    equity_df, trades = backtest_volatility(df)

    print("\nFinal Equity:", equity_df['equity'].iloc[-1])
    print("Number of Trades:", len(trades))

    # Optional: save equity curve
    equity_df.to_csv('data/equity_curve.csv', index=False)

if __name__ == '__main__':
    main()