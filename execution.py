import os
from dotenv import load_dotenv
from alpaca.trading.client import TradingClient
from alpaca.trading.requests import MarketOrderRequest
from alpaca.trading.enums import OrderSide, TimeInForce

load_dotenv()

class OrderExecutor:
    def __init__(self):
        self.api_key = os.getenv('ALPACA_API_KEY')
        self.secret_key = os.getenv('ALPACA_SECRET_KEY')

        # paper=True routes all transactions safely to the paper environment
        self.client = TradingClient(self.api_key, self.secret_key, paper=True)

    def execute_signal(self, symbol: str, signal: str, qty: int = 1):
        """
        Interprets signal strings and submits market orders to Alpaca.
        """
        symbol = symbol.upper()

        if "BUY" in signal:
            side = OrderSide.BUY
        elif "SELL" in signal:
            side = OrderSide.SELL
        else:
            return "⚠️ No order placed: Signal state is neutral."

        # Define order parameters
        market_order_data = MarketOrderRequest(
            symbol=symbol,
            qty=qty,
            side=side,
            time_in_force=TimeInForce.GTC
        )

        try:
            order = self.client.submit_order(order_data=market_order_data)
            return (
                f"🚨 **ORDER EXECUTED**\n"
                f"**Side:** `{side.name}`\n"
                f"**Symbol:** `{symbol}`\n"
                f"**Quantity:** `{qty}`\n"
                f"**Order ID:** `{order.id}`\n"
                f"**Status:** `{order.status.name}`"
            )
        except Exception as e:
            return f"❌ Order Execution Failed: `{e}`"

    def get_account_summary(self):
        """Fetches live portfolio balance and buying power."""
        try:
            account = self.client.get_account()
            return (
                f"💰 **Paper Account Summary**\n"
                f"**Portfolio Value:** `${float(account.portfolio_value):,.2f}`\n"
                f"**Buying Power:** `${float(account.buying_power):,.2f}`\n"
                f"**Cash Balance:** `${float(account.cash):,.2f}`"
            )
        except Exception as e:
            return f"❌ Failed to fetch account info: `{e}`"