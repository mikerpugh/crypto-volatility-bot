# analysis/range_scanner.py

import ccxt
import pandas as pd
import numpy as np

def fetch_ohlcv(exchange, symbol, timeframe, limit):
    """Fetch OHLCV data for a symbol from the exchange."""
    ohlcv = exchange.fetch_ohlcv(symbol, timeframe=timeframe, limit=limit)
    df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
    df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
    return df


def analyze_volatility_band(df, window=24, band_width=1.5):
    df = df.copy()
    df['returns'] = df['close'].pct_change()
    df['volatility'] = df['returns'].rolling(window=window).std()
    df['rolling_mean'] = df['close'].rolling(window=window).mean()
    df['upper_band'] = df['rolling_mean'] + band_width * df['volatility']
    df['lower_band'] = df['rolling_mean'] - band_width * df['volatility']
    return df  # return modified DataFrame


    # Evaluate how often price stays inside band
    df['in_band'] = (df['close'] >= df['lower_band']) & (df['close'] <= df['upper_band'])
    in_band_pct = df['in_band'].mean()

    return {
        'avg_volatility': df['volatility'].mean(),
        'volatility_stability': df['volatility'].std(),
        'in_band_pct': in_band_pct
    }

def scan_markets(symbols, timeframe='1h', limit=500, window=24, band_width=1.5):
    """
    Scan multiple markets and return a score DataFrame.

    Parameters:
        - symbols: list of market symbols (e.g., ['BTC/USDT', 'ETH/USDT'])
    """
    exchange = ccxt.binanceus()
    results = []

    for symbol in symbols:
        try:
            print(f"Analyzing {symbol}...")
            df = fetch_ohlcv(exchange, symbol, timeframe, limit)
            scores = analyze_volatility_band(df, window, band_width)
            results.append({'symbol': symbol, **scores})
        except Exception as e:
            print(f"Error analyzing {symbol}: {e}")
            continue

    return pd.DataFrame(results)

if __name__ == "__main__":
    coins = ['BTC/USDT', 'ETH/USDT', 'LTC/USDT', 'XRP/USDT', 'SOL/USDT']
    df_scores = scan_markets(coins)

    # Sort by most in-band behavior
    df_scores = df_scores.sort_values(by='in_band_pct', ascending=False)

    # Pretty print
    print("\nScoring results:")
    print(df_scores.round(4))