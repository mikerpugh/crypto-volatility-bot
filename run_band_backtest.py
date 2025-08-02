# run_band_backtest.py

import ccxt
import pandas as pd
import matplotlib.pyplot as plt

from analysis.range_scanner import fetch_ohlcv, analyze_volatility_band
from strategies.band_trader import band_trading_backtest

def main():
    symbol = 'BTC/USD'
    # 'BTC/USDT', 'ETH/USDT', 'LTC/USDT', 'XRP/USDT', 'SOL/USDT'
    timeframe = '1h'
    limit = 5000

    exchange = ccxt.binanceus()
    df = fetch_ohlcv(exchange, symbol, timeframe, limit)

    # Apply volatility bands
    df = analyze_volatility_band(df)  # capture the updated DataFrame with bands  # capture the updated DataFrame with bands # adds volatility + rolling_mean + bands to df

    # Run band-trading backtest with stop-loss (3%)
    # equity_df, trades = band_trading_backtest(df, initial_cash=10000, stop_loss_pct=0.03)
    equity_df, trades = band_trading_backtest(df)


    # Output trade log
    print(f"\n--- Trade Log ({symbol}) ---")
    for t in trades:
        print(f"{t['timestamp']}: {t['type']} @ {t['price']:.2f}")

    # Final result
    final_equity = equity_df['equity'].iloc[-1]
    print(f"\nFinal Equity: ${final_equity:,.2f}")
    print(f"Total Trades: {len(trades)}")

    # Plot equity curve
    plt.figure(figsize=(12, 6))
    plt.plot(equity_df['timestamp'], equity_df['equity'], label='Equity Curve')
    plt.title(f"{symbol} Band Strategy with Stop Loss")
    plt.xlabel('Time')
    plt.ylabel('Equity ($)')
    plt.legend()
    plt.grid()
    plt.tight_layout()
    plt.show()

if __name__ == '__main__':
    main()