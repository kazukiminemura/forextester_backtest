"""Yosuga H4/H1 replay adapter for the local chart.

Frozen display specification uses the existing ``yosuga_htf.py`` ``with`` arm,
without the optional sweep filter. Five-bar confirmed swings, an H1 Dow turn,
a retest within 12 H1 bars and H4 direction agreement produce a next-M1-open
entry. The last 12 H1 extrema set SL one tick beyond the extreme, TP is 1R,
and risk must cover ten saved spreads. One position per symbol. This file
ports only the existing deterministic routines, avoiding research JSON imports.
The selected interval starts flat after 90 calendar days of indicator warm-up.
Open trades at the selected end are omitted. Quotes and chart times retain the
Forex Tester history basis. Spread is deducted once, with no swap/slippage.
"""

from collections import deque
from datetime import date, datetime, time, timedelta

import numpy as np

from forextester_backtest.data import OLE_EPOCH, _RecordFile

EPOCH = datetime(1970, 1, 1)


class _Swings:
    """Exact swing state from forextester_backtest.yosuga_video.Swings."""

    def __init__(self):
        self.window = deque(maxlen=5)
        self.highs = []
        self.lows = []
        self.trend = 0

    def update(self, high, low, close):
        self.window.append((high, low))
        if len(self.window) < 5:
            return
        a, b, (h, pivot_low), c, d = self.window
        neighbors = (a, b, c, d)
        peak = h > max(x[0] for x in neighbors)
        trough = pivot_low < min(x[1] for x in neighbors)
        if peak and not trough:
            self.highs.append(h)
        if trough and not peak:
            self.lows.append(pivot_low)
        if not self.trend and min(len(self.highs), len(self.lows)) >= 2:
            dh = self.highs[-1] - self.highs[-2]
            dl = self.lows[-1] - self.lows[-2]
            if dh * dl > 0:
                self.trend = 1 if dh > 0 else -1
        if self.trend == -1 and close > self.highs[-1]:
            self.trend = 1
        elif self.trend == 1 and close < self.lows[-1]:
            self.trend = -1


def _aggregate(t, x, step):
    starts = np.r_[0, np.flatnonzero(np.diff(t // step)) + 1]
    ends = np.r_[starts[1:], len(t)] - 1
    return np.column_stack((
        t[starts] // step * step,
        x[starts, 0],
        np.maximum.reduceat(x[:, 1], starts),
        np.minimum.reduceat(x[:, 2], starts),
        x[ends, 3],
    ))


def _setups(lower, higher):
    """Existing yosuga_htf.setups with fixed H1/H4 intervals."""
    ht, lt = _Swings(), _Swings()
    k, plan = 0, None
    confirmed = {}
    for i, (stamp, op, high, low, close) in enumerate(lower):
        while k < len(higher) and higher[k][0] + 14400 <= stamp + 3600:
            ht.update(*higher[k][2:])
            k += 1
        prior = lt.trend
        highs, lows = len(lt.highs), len(lt.lows)
        lt.update(high, low, close)
        # A swing is first knowable at the close of the second following bar.
        if len(lt.highs) != highs:
            confirmed[1] = stamp + 3600
        if len(lt.lows) != lows:
            confirmed[-1] = stamp + 3600
        if prior and prior != lt.trend:
            plan = None
            if i < 11 or k < 6 or not ht.trend:
                continue
            side = lt.trend
            line = lt.highs[-1] if side == 1 else lt.lows[-1]
            extreme = (
                min(r[3] for r in lower[i - 11:i + 1]) if side == 1
                else max(r[2] for r in lower[i - 11:i + 1])
            )
            plan = (i, side, line, extreme, ht.trend, confirmed[side])
        elif plan:
            origin, side, line, extreme, trend, known = plan
            wick = low if side == 1 else high
            if i - origin > 12 or side * (wick - extreme) < 0:
                plan = None
            elif (side * (wick - line) <= 0 and side * (close - line) > 0
                    and side * (close - op) > 0):
                plan = None
                if side == trend:
                    yield stamp + 3600, side, extreme - side, line, known, lower[origin][0] + 3600


def _fill(t, x, begin, side, stop, target):
    """Existing yosuga_htf.fill, omitting a still-open interval-end trade."""
    for a in range(begin, len(t), 2048):
        op, high, low, _ = x[a:a + 2048].T
        lower, upper = sorted((stop, target))
        hits = np.flatnonzero((low <= lower) | (high >= upper))
        if not len(hits):
            continue
        j = int(hits[0])
        price = int(op[j])
        if price <= lower or price >= upper:
            return int(t[a + j]), price, "gap"
        stopped = low[j] <= stop if side == 1 else high[j] >= stop
        return int(t[a + j]) + 60, stop if stopped else target, "stop" if stopped else "target"
    return None


def _text(stamp):
    return (EPOCH + timedelta(seconds=int(stamp))).isoformat(sep=" ")


def run(repo, symbol: str, start: date, end: date) -> list[dict]:
    """Replay an inclusive history-date interval with unchanged H4/H1 rules."""
    if end < start:
        raise ValueError("開始日は終了日以前にしてください")
    metadata = repo.metadata(symbol)
    scale = 10 ** metadata.decimals
    pip = 0.01 if symbol.upper().endswith("JPY") else 0.0001
    spread_ticks = int(round(metadata.spread_price * scale))
    path = repo.root / metadata.symbol / "Bars.dat"
    count = _RecordFile(path, 48).count()
    if not count:
        return []
    warmup = datetime.combine(start, time.min) - timedelta(days=90)
    finish = datetime.combine(end, time.min) + timedelta(days=1)
    raw = np.memmap(path, "<f8", mode="r", offset=4, shape=(count, 6))
    first, last = raw[:, 0].searchsorted([
        (warmup - OLE_EPOCH).total_seconds() / 86400,
        (finish - OLE_EPOCH).total_seconds() / 86400,
    ])
    chunk = raw[first:last]
    if not len(chunk):
        return []
    t = np.rint((chunk[:, 0] - 25569) * 86400).astype(np.int64)
    prices = chunk[:, [1, 3, 4, 2]] * scale
    if (np.any(np.diff(t) <= 0) or np.any(t % 60)
            or not np.all(np.isfinite(prices))
            or not np.allclose(prices, prices.round(), atol=1e-5, rtol=0)):
        raise ValueError("よすが式の入力履歴に時刻または価格の不整合があります")
    x = prices.round().astype(np.int64)
    if (np.any(x[:, 2] <= 0) or np.any(x[:, 2] > np.minimum(x[:, 0], x[:, 3]))
            or np.any(x[:, 1] < np.maximum(x[:, 0], x[:, 3]))):
        raise ValueError("よすが式の入力履歴にOHLC不整合があります")
    lower, higher = _aggregate(t, x, 3600).tolist(), _aggregate(t, x, 14400).tolist()
    begin = int((datetime.combine(start, time.min) - EPOCH).total_seconds())
    finish_stamp = int((finish - EPOCH).total_seconds())
    rows, busy = [], -1
    for at, side, stop, line, known, turn in _setups(lower, higher):
        if at < begin or at >= finish_stamp or at <= busy:
            continue
        i = int(t.searchsorted(at))
        if i >= len(t) or t[i] != at:
            continue
        entry = int(x[i, 0])
        risk = side * (entry - stop)
        if risk <= 0 or risk < spread_ticks * 10 or side * (entry - line) <= 0:
            continue
        target = entry + side * risk
        filled = _fill(t, x, i, side, stop, target)
        if filled is None:
            break
        exited, price, reason = filled
        busy = exited
        exit_bar = exited - 60 if reason in ("stop", "target") else exited
        if exit_bar >= finish_stamp:
            continue
        rows.append(dict(
            direction="long" if side == 1 else "short",
            entry_time=_text(at), exit_time=_text(exit_bar),
            entry_price=entry / scale, exit_price=price / scale,
            initial_stop=stop / scale, first_target=target / scale,
            retest_price=line / scale, retest_confirmed=_text(known),
            h1_extreme=(stop + side) / scale, turn_confirmed=_text(turn),
            reason=reason,
            net_pips=(side * (price - entry) - spread_ticks) / scale / pip,
        ))
    return rows
