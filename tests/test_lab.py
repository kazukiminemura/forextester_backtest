import json
import struct
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

from forextester_backtest.data import OLE_EPOCH, HistoryRepository
from forextester_backtest.lab import catalog, run


class BacktestLabTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        pair = Path(directory.name) / "EURUSD"
        pair.mkdir()
        (pair / "info.dat").write_text(
            "decimals=5\nspread=10\nlot=100000\nApplyCommission=1\nCommPerLot=3\n"
        )
        (pair / "ticks.dat").write_bytes(struct.pack("<I", 0))
        self.repo = HistoryRepository(directory.name)
        self.params = dict(
            symbol="EURUSD", start="2025-01-01", end="2025-01-01",
            lots="0.1", capital="10000", timeframe="1h", fast="1", slow="2",
            strategy="sma",
        )
        values = [1.1, 1.2, 1.3, 1.4, 1.2, 1.1, 1.9]
        with (pair / "Bars.dat").open("wb") as stream:
            stream.write(struct.pack("<I", len(values)))
            for i, value in enumerate(values):
                dt = datetime(2025, 1, 1, 18) + timedelta(hours=i)
                ole = (dt - OLE_EPOCH).total_seconds() / 86400
                stream.write(struct.pack("<6d", ole, value, value, value, value, 1))

    def execute(self, **kwargs):
        return run(self.repo, **(self.params | kwargs))

    def test_next_open_costs_and_inclusive_end(self):
        self.assertEqual(catalog(self.repo)[0]["end"], "2025-01-02")
        result = self.execute()
        self.assertEqual(result["bars"], 6)
        first, last = result["trades"]
        self.assertEqual(first["entry_time"], "2025-01-01 20:00:00")
        self.assertAlmostEqual(first["entry_price"], 1.3001)
        self.assertAlmostEqual(first["commission"], 0.6)
        self.assertAlmostEqual(last["exit_price"], 1.1001)
        self.assertAlmostEqual(result["net_profit"], -2003.2)
        json.dumps(result, allow_nan=False)

    def test_channel_uses_prior_high_and_low(self):
        result = self.execute(strategy="channel")
        trade, = result["trades"]
        self.assertEqual(trade["entry_time"], "2025-01-01 21:00:00")
        self.assertEqual(trade["exit_time"], "2025-01-01 23:00:00")
        self.assertAlmostEqual(trade["net_pnl"], -3001.6)

    def test_invalid_inputs(self):
        for override in [
            dict(fast="2"), dict(lots="1e308"), dict(capital="NaN"),
            dict(strategy="unknown"), dict(symbol="../EURUSD"),
            dict(start="2024-12-31"), dict(end="2025-01-03"), dict(timeframe="1m"),
        ]:
            with self.subTest(**override), self.assertRaises(ValueError):
                self.execute(**override)

    def test_minute_replay_keeps_prices_and_maps_to_display_bars(self):
        def replay(repo, symbol, start, end):
            self.assertIs(repo, self.repo)
            self.assertEqual(symbol, "EURUSD")
            self.assertEqual(start, end)
            return [dict(
                entry_time="2025-01-01 19:15:00", exit_time="2025-01-01 20:59:00",
                direction="long", entry_price=1.2, exit_price=1.201,
                initial_stop=1.199, first_target=1.201, net_pips=8.75, reason="TP",
            )]

        for timeframe, expected in [("1h", (1, 2)), ("4h", (0, 1)), ("1d", (0, 0))]:
            result = self.execute(strategy="patrick", replay=replay, timeframe=timeframe,
                                  fast="", slow="")
            trade, = result["trades"]
            self.assertEqual((trade["entry_bar"], trade["exit_bar"]), expected)
            self.assertEqual(trade["exit_time"], "2025-01-01 20:59:00")
            self.assertAlmostEqual(result["net_profit"], 8.75)
            self.assertTrue(result["realized_only"])

    def test_empty_replay(self):
        result = self.execute(strategy="yosuga", replay=lambda *_: [])
        self.assertEqual(result["trade_count"], 0)
        self.assertEqual(result["net_profit"], 0)
        self.assertIsNone(result["profit_factor"])
