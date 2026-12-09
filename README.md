# trading_bot

A Discord bot that scans a stock or ETF for a simple technical setup and, when the setup is there, places the trade on an **Alpaca paper-trading** account. No real money: the Alpaca client is hard-wired to `paper=True`.

## How it works

1. **Data** (`engine.py`): pulls the last 30 days of hourly candles from Yahoo Finance (`yfinance`).
2. **Signal** (`engine.py`): computes EMA 9, EMA 21 and RSI 14 with `pandas-ta`, then checks the latest closed hour:
   - **BUY**: uptrend (EMA 9 > EMA 21) and oversold (RSI < 40), i.e. buy the dip in an uptrend.
   - **SELL**: downtrend (EMA 9 < EMA 21) and overbought (RSI > 60).
   - Anything else: no signal.
3. **Execution** (`execution.py`): turns a BUY/SELL signal into a GTC market order on Alpaca paper trading and reports the order ID and status.
4. **Discord** (`bot.py`): exposes it all as commands.

## Commands

| Command | What it does |
|---|---|
| `!check [SYMBOL]` | Scan only: price, RSI and the signal. Defaults to `QQQ`. |
| `!trade [SYMBOL] [QTY]` | Scan, and if there's a signal, place a paper market order. Example: `!trade QQQ 5` |
| `!account` | Paper account portfolio value, buying power and cash. |

## Setup

```bash
pip install discord.py python-dotenv yfinance pandas pandas-ta-classic alpaca-py
```

Create a `.env` file (never commit it):

```
DISCORD_TOKEN=your-discord-bot-token
ALPACA_API_KEY=your-alpaca-paper-key
ALPACA_SECRET_KEY=your-alpaca-paper-secret
```

The Discord bot needs the **Message Content** intent turned on in the Developer Portal. Then run:

```bash
python bot.py
```

You can also run `python engine.py` on its own to print the current QQQ signal without Discord.

## Limits

- One fixed rule (EMA crossover state + RSI band) on hourly bars; it isn't backtested and there's no stop-loss, sizing or position check, so `!trade` will happily stack orders.
- Signals are only checked when someone runs a command; nothing trades on a schedule.
- Paper trading only. This is a learning project, not financial advice.
