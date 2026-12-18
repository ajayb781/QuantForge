import unittest

from datetime import datetime, timedelta
from types import SimpleNamespace

from src.stratergy.indicators import EMA, SMA, RSI
from src.portfolio.portfolio_manager import PortfolioManager
from src.execution.execution_engine import ExecutionEngine
from src.engine.events import FillEvent, OrderSide


class TestIndicators(unittest.TestCase):

    def test_invalid_periods(self):

        for indicator in (EMA, SMA, RSI):

            with self.assertRaises(ValueError):

                indicator(0)


    def test_ema_calculation(self):

        ema = EMA(3)

        self.assertAlmostEqual(ema.update(100), 100)

        self.assertAlmostEqual(ema.update(110), 105)

        self.assertAlmostEqual(ema.update(120), 112.5)

        self.assertAlmostEqual(ema.update(115), 113.75)


    def test_sma_warmup(self):

        sma = SMA(3)

        self.assertIsNone(sma.update(100))

        self.assertIsNone(sma.update(110))

        self.assertAlmostEqual(sma.update(120), 110)


    def test_sma_rolling_window(self):

        sma = SMA(3)

        for price in [100, 110, 120]:

            sma.update(price)

        self.assertAlmostEqual(sma.update(130), 120)


    def test_rsi_rising_prices(self):

        rsi = RSI(3)

        result = None

        for price in [100, 110, 120, 130]:

            result = rsi.update(price)

        self.assertAlmostEqual(result, 100)


    def test_rsi_falling_prices(self):

        rsi = RSI(3)

        result = None

        for price in [130, 120, 110, 100]:

            result = rsi.update(price)

        self.assertAlmostEqual(result, 0)


    def test_rsi_flat_prices(self):

        rsi = RSI(3)

        result = None

        for price in [100, 100, 100, 100]:

            result = rsi.update(price)

        self.assertAlmostEqual(result, 50)



class TestPortfolio(unittest.TestCase):

    def setUp(self):

        self.portfolio = PortfolioManager(10000)

        self.timestamp = datetime(2025, 1, 1)


    def create_fill(
        self,
        side,
        quantity,
        price,
        commission
    ):

        return FillEvent(

            symbol="SBIN.NS",

            timestamp=self.timestamp,

            side=side,

            quantity=quantity,

            fill_price=price,

            commission=commission

        )


    def test_invalid_initial_capital(self):

        with self.assertRaises(ValueError):

            PortfolioManager(0)


    def test_initial_equity(self):

        self.assertAlmostEqual(
            self.portfolio.get_equity(),
            10000
        )


    def test_buy_updates_cash_and_position(self):

        fill = self.create_fill(
            OrderSide.BUY, 10, 100, 1
        )

        self.portfolio.on_fill(fill)

        position = self.portfolio.get_position("SBIN.NS")

        self.assertEqual(position.quantity, 10)

        self.assertAlmostEqual(position.average_price, 100.1)

        self.assertAlmostEqual(self.portfolio.cash, 8999)

        self.assertEqual(
            len(self.portfolio.trade_history), 1
        )


    def test_unrealized_profit(self):

        self.portfolio.on_fill(
            self.create_fill(OrderSide.BUY, 10, 100, 1)
        )

        market_event = SimpleNamespace(
            symbol="SBIN.NS",
            close=120
        )

        self.portfolio.update_market_price(market_event)

        self.assertAlmostEqual(
            self.portfolio.get_unrealized_pnl(),
            199
        )

        self.assertAlmostEqual(
            self.portfolio.get_equity(),
            10199
        )


    def test_partial_sell(self):

        self.portfolio.on_fill(
            self.create_fill(OrderSide.BUY, 10, 100, 1)
        )

        self.portfolio.on_fill(
            self.create_fill(OrderSide.SELL, 4, 120, 0.48)
        )

        position = self.portfolio.get_position("SBIN.NS")

        self.assertEqual(position.quantity, 6)

        self.assertAlmostEqual(
            self.portfolio.realized_pnl,
            79.12
        )

        self.assertAlmostEqual(
            self.portfolio.cash,
            9478.52
        )


    def test_complete_sell(self):

        self.portfolio.on_fill(
            self.create_fill(OrderSide.BUY, 10, 100, 1)
        )

        self.portfolio.on_fill(
            self.create_fill(OrderSide.SELL, 10, 120, 1.2)
        )

        position = self.portfolio.get_position("SBIN.NS")

        self.assertEqual(position.quantity, 0)

        self.assertEqual(position.average_price, 0)

        self.assertAlmostEqual(
            self.portfolio.realized_pnl,
            197.8
        )

        self.assertAlmostEqual(
            self.portfolio.get_equity(),
            10197.8
        )

        self.assertAlmostEqual(
            self.portfolio.get_unrealized_pnl(),
            0
        )


    def test_insufficient_cash(self):

        with self.assertRaises(ValueError):

            self.portfolio.on_fill(
                self.create_fill(
                    OrderSide.BUY, 1000, 100, 100
                )
            )

        self.assertAlmostEqual(
            self.portfolio.cash,
            10000
        )


    def test_insufficient_holdings(self):

        with self.assertRaises(ValueError):

            self.portfolio.on_fill(
                self.create_fill(
                    OrderSide.SELL, 10, 100, 1
                )
            )


    def test_invalid_quantity(self):

        with self.assertRaises(ValueError):

            self.portfolio.on_fill(
                self.create_fill(
                    OrderSide.BUY, -1, 100, 1
                )
            )


    def test_invalid_commission(self):

        with self.assertRaises(ValueError):

            self.portfolio.on_fill(
                self.create_fill(
                    OrderSide.BUY, 10, 100, -1
                )
            )


    def test_accounting_identity(self):

        self.portfolio.on_fill(
            self.create_fill(OrderSide.BUY, 10, 100, 1)
        )

        self.portfolio.on_fill(
            self.create_fill(OrderSide.SELL, 4, 120, 0.48)
        )

        net_profit = (
            self.portfolio.get_equity()
            - self.portfolio.initial_capital
        )

        combined_profit = (
            self.portfolio.realized_pnl
            + self.portfolio.get_unrealized_pnl()
        )

        self.assertAlmostEqual(
            net_profit,
            combined_profit
        )



class FakeEventQueue:

    def __init__(self):

        self.events = []

    def push(self, event):

        self.events.append(event)



class TestExecutionEngine(unittest.TestCase):

    def setUp(self):

        self.portfolio = PortfolioManager(10000)

        self.queue = FakeEventQueue()

        self.risk = SimpleNamespace(

            portfolio=self.portfolio,

            max_allocation=0.20,

            cash_reserve=0.05

        )

        self.engine = ExecutionEngine(

            self.queue,

            self.risk,

            slippage=0.0005,

            commission_rate=0.001

        )

        self.timestamp = datetime(2025, 1, 1)


    def create_order(
        self,
        quantity=10,
        side=OrderSide.BUY
    ):

        return SimpleNamespace(

            symbol="SBIN.NS",

            timestamp=self.timestamp,

            side=side,

            quantity=quantity

        )


    def create_market_event(
        self,
        days=1,
        symbol="SBIN.NS"
    ):

        return SimpleNamespace(

            symbol=symbol,

            timestamp=self.timestamp + timedelta(days=days),

            open=100

        )


    def test_no_same_candle_execution(self):

        self.engine.submit_order(
            self.create_order()
        )

        self.engine.on_market_event(
            self.create_market_event(days=0)
        )

        self.assertEqual(len(self.queue.events), 0)

        self.assertEqual(
            len(self.engine.pending_orders), 1
        )


    def test_next_candle_execution(self):

        self.engine.submit_order(
            self.create_order()
        )

        self.engine.on_market_event(
            self.create_market_event()
        )

        self.assertEqual(len(self.queue.events), 1)

        self.assertEqual(
            len(self.engine.pending_orders), 0
        )


    def test_buy_slippage_and_commission(self):

        self.engine.submit_order(
            self.create_order()
        )

        self.engine.on_market_event(
            self.create_market_event()
        )

        fill = self.queue.events[0]

        self.assertAlmostEqual(fill.fill_price, 100.05)

        self.assertAlmostEqual(fill.commission, 1.0005)


    def test_different_symbol_does_not_execute(self):

        self.engine.submit_order(
            self.create_order()
        )

        self.engine.on_market_event(
            self.create_market_event(symbol="ITC.NS")
        )

        self.assertEqual(len(self.queue.events), 0)

        self.assertEqual(
            len(self.engine.pending_orders), 1
        )


    def test_allocation_limit(self):

        self.engine.submit_order(
            self.create_order(quantity=20)
        )

        self.engine.on_market_event(
            self.create_market_event()
        )

        self.assertEqual(len(self.queue.events), 0)

        self.assertEqual(
            len(self.engine.rejected_orders), 1
        )


    def test_sell_without_holdings(self):

        self.engine.submit_order(
            self.create_order(side=OrderSide.SELL)
        )

        self.engine.on_market_event(
            self.create_market_event()
        )

        self.assertEqual(len(self.queue.events), 0)

        self.assertEqual(
            len(self.engine.rejected_orders), 1
        )


if __name__ == "__main__":

    unittest.main()