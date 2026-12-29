# -*- coding: utf-8 -*-
"""eLSA2 回测脚本的单元测试。需要 pandas / numpy。"""
import importlib.util
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "case_studies" / "elite_long_short_ratio" / "backtest_elsa2.py"

spec = importlib.util.spec_from_file_location("backtest_elsa2", SCRIPT)
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)


def toy_frame(elSA, elSOI=None):
    n = len(elSA)
    dates = pd.date_range("2024-02-01", periods=n, freq="D")
    return pd.DataFrame({
        "date": dates,
        "open": [10.0] * n,
        "high": [10.0] * n,
        "low": [10.0] * n,
        "close": [10.0, 9.0, 9.0, 9.0, 11.0, 12.0, 12.0, 12.0][:n],
        "amount": [100e6] * n,
        "eLSA": elSA,
        "eLSOI": elSOI if elSOI is not None else [1.0] * n,
    })


class TestELSA2Rules(unittest.TestCase):
    def test_consecutive_below(self):
        got = B.consecutive_below([1.0, 0.5, 0.4, 0.7, 0.3], 0.6).tolist()
        self.assertEqual(got, [0, 1, 2, 0, 1])

    def test_find_trades_basic(self):
        # 第 4 天（下标 3）连续 3 天 < 0.60，当天开空；第 5 天（下标 4）回到阈值上 -> 只持有下标 3 一天
        df = toy_frame([0.9, 0.5, 0.5, 0.5, 0.7, 0.7, 0.7, 0.7])
        trades = B.find_trades("T-USDT-SWAP", df, nD=3, eLSAS=0.60, eLSOIS=1.15,
                               elsa_elsoi=1.60, amt_lmt=50e6, start="2024-01-01", end="2024-12-31")
        self.assertEqual(len(trades), 1)
        t = trades[0]
        self.assertEqual(str(t["entry"].date()), "2024-02-04")
        self.assertEqual(str(t["exit"].date()), "2024-02-04")
        self.assertEqual(t["hold"], 1)
        self.assertAlmostEqual(float(t["r"][0]), -(9.0 / 10.0 - 1.0), places=9)

    def test_find_trades_entry_filter(self):
        # 信号当天 eLSOI 高于阈值 -> 不做
        df = toy_frame([0.9, 0.5, 0.5, 0.5, 0.7, 0.7, 0.7, 0.7], elSOI=[1.0] * 3 + [1.2] + [1.0] * 4)
        trades = B.find_trades("T-USDT-SWAP", df, start="2024-01-01", end="2024-12-31")
        self.assertEqual(trades, [])

    def test_find_trades_amount_filter(self):
        df = toy_frame([0.9, 0.5, 0.5, 0.5, 0.7, 0.7, 0.7, 0.7])
        df["amount"] = [100.0] * 8          # 低于 5000 万
        trades = B.find_trades("T-USDT-SWAP", df, start="2024-01-01", end="2024-12-31")
        self.assertEqual(trades, [])


class TestELSA2Simulate(unittest.TestCase):
    def _trade(self, start, r):
        dates = list(pd.date_range(start, periods=len(r), freq="D"))
        return {"name": "X", "entry": dates[0], "exit": dates[-1], "hold": len(r), "dates": dates,
                "r": np.array(r, dtype=float)}

    def test_single_trade_with_fee(self):
        t = self._trade("2025-01-02", [0.01])
        curve, kept = B.simulate([t], "2025-01-01", "2025-01-05", lv=1.0, pos=0.5, fee_rt=0.0)
        self.assertEqual(kept, 1)
        self.assertAlmostEqual(float(curve.iloc[-1]), 1.0 + 0.5 * 0.01, places=12)

        # 加上费用：入场时扣 fee_rt * lv * w
        curve2, _ = B.simulate([t], "2025-01-01", "2025-01-05", lv=2.0, pos=0.1, fee_rt=0.002)
        w = 0.1
        expected = (1 - 0.002 * 2.0 * w) * (1 + w * 2.0 * 0.01)
        self.assertAlmostEqual(float(curve2.iloc[-1]), expected, places=12)

    def test_same_day_weight_halves(self):
        # 同一天 2 笔，w = min(pos, 1/2) = 0.5
        t1 = self._trade("2025-01-02", [0.01])
        t2 = self._trade("2025-01-02", [-0.01])
        curve, kept = B.simulate([t1, t2], "2025-01-01", "2025-01-03", lv=1.0, pos=0.6, fee_rt=0.0)
        self.assertEqual(kept, 2)
        self.assertAlmostEqual(float(curve.iloc[-1]), 1.0, places=12)

    def test_metrics(self):
        curve = pd.Series([1.0, 1.2, 0.9, 1.1],
                          index=pd.date_range("2025-01-01", periods=4, freq="D"))
        m = B.metrics(curve)
        self.assertAlmostEqual(m["total"], 1.1, places=12)
        self.assertAlmostEqual(m["mdd"], 0.9 / 1.2 - 1.0, places=12)
        self.assertAlmostEqual(m["ann"], 1.1 ** (365.25 / 4) - 1.0, places=12)


class TestSampleData(unittest.TestCase):
    def test_sample_dataset_loads(self):
        names = B.list_symbols(B.DEFAULT_DATA)
        self.assertEqual(len(names), 6)
        df = B.load_symbol(B.DEFAULT_DATA, names[0])
        for col in ("date", "open", "high", "low", "close", "amount", "eLSA", "eLSOI"):
            self.assertIn(col, df.columns)
        self.assertTrue(df["date"].is_monotonic_increasing)

    def test_sample_runs(self):
        trades = []
        for name in B.list_symbols(B.DEFAULT_DATA):
            trades.extend(B.find_trades(name, B.load_symbol(B.DEFAULT_DATA, name)))
        curve, kept = B.simulate(trades)
        self.assertGreater(kept, 0)
        m = B.metrics(curve)
        self.assertGreater(m["total"], 0)


if __name__ == "__main__":
    unittest.main()
