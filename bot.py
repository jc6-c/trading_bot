import discord
from discord.ext import commands
import asyncio
import os
from dotenv import load_dotenv

from engine import TradingEngine
from execution import OrderExecutor

load_dotenv()
TOKEN = os.getenv('DISCORD_TOKEN')

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

# Instantiate the executor once
executor = OrderExecutor()

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user.name}')
    print('Trading Bot is active with Automated Paper Execution enabled.')

@bot.command(name='account')
async def account(ctx):
    """Fetches Alpaca paper trading account balance."""
    summary = executor.get_account_summary()
    await ctx.send(summary)

@bot.command(name='check')
async def check(ctx, symbol: str = "QQQ"):
    """Scans market confluences without executing trades."""
    await ctx.send(f"⏳ Scanning confluences for **{symbol.upper()}**...")
    try:
        engine = TradingEngine(symbol.upper())
        df = engine.fetch_data()
        signal_result = engine.calculate_confluence(df)
        
        latest = df.iloc[-1]
        await ctx.send(
            f"📊 **Scan Result ({symbol.upper()})**\n"
            f"Price: `${latest['Close']:.2f}` | RSI: `{latest['RSI_14']:.2f}`\n"
            f"Result: {signal_result}"
        )
    except Exception as e:
        await ctx.send(f"❌ Scan error: {e}")

@bot.command(name='trade')
async def trade(ctx, symbol: str = "QQQ", qty: int = 1):
    """
    Evaluates confluences and AUTOMATICALLY executes a paper order if a signal exists.
    Usage: !trade QQQ 5
    """
    await ctx.send(f"⚙️ Evaluating trade setup for **{symbol.upper()}** (Qty: {qty})...")
    
    try:
        # 1. Fetch market state & confluence signal
        engine = TradingEngine(symbol.upper())
        df = engine.fetch_data()
        signal = engine.calculate_confluence(df)

        await ctx.send(f"Confluence Analysis Output: {signal}")

        # 2. Pass signal to Alpaca Execution Engine
        if "BUY" in signal or "SELL" in signal:
            execution_response = executor.execute_signal(symbol.upper(), signal, qty)
            await ctx.send(execution_response)
        else:
            await ctx.send("⏸️ No trade executed because confluence parameters were not satisfied.")

    except Exception as e:
        await ctx.send(f"❌ Execution pipeline error: {e}")

async def main():
    async with bot:
        await bot.start(TOKEN)

if __name__ == '__main__':
    asyncio.run(main())