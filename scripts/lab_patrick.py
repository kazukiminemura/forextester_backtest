"""Adapt the frozen normal Patrick VP H4_7D replay to Backtest Lab.

The original model assumes saved M1 timestamps are UTC and OHLC are Bid.
Normal costs are 1 pip spread, 0.1 pip slippage per side and 0.2 pip per
calendar day of holding. Structural TP/SL, M1 exit ordering and right
censoring are inherited unchanged from backtest_patrick_h4_7d.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

import backtest_patrick_h4_7d as patrick
from patrick_vp_quality import replay as filtered_replay


def _timestamp(day: date) -> int:
    return int(datetime.combine(day, datetime.min.time(), timezone.utc).timestamp())


def _time(value: float) -> str:
    # Remove timezone annotation without moving the saved source clock.
    return datetime.fromtimestamp(int(value), timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def run(repo, symbol: str, start: date, end: date, *,
        comparison: dict | None = None) -> list[dict[str, object]]:
    """Return closed trades entered within the inclusive saved-clock date range.

    Read only through end. Positions still open at the boundary are excluded.
    The original fixed 2009-10-01 warmup is retained for ATR/VP equivalence.
    Capital, position size and display timeframe do not change these signals.
    """
    if end < start:
        raise ValueError("終了日は開始日以降にしてください")
    if symbol not in repo.symbols():
        raise ValueError("通貨ペアの履歴がありません")
    if start < date(2009, 10, 1):
        raise ValueError("Patrick VPは2009-10-01以降を指定してください")
    begin = _timestamp(start)
    terminal = _timestamp(end + timedelta(days=1))
    times, prices, volume = patrick.base.load_minutes(
        repo, symbol, _timestamp(date(2009, 10, 1)), terminal
    )
    setups, profiles, first_week, ready, _ = patrick.features(times, prices, volume)
    pip = 0.01 if symbol.endswith("JPY") else 0.0001
    args = times, prices, setups, profiles, first_week, ready, begin, terminal, pip, False
    rows, _ = patrick.replay(*args)
    if comparison is not None:
        # The selected mode is frozen. Re-run the position path from scratch
        # because skipping an order frees the next decision.
        net = rows[:, 9]
        loss = -net[net < 0].sum()
        comparison.update(
            count=len(net), rate=float((net > 0).mean() * 100) if len(net) else None,
            pf=float(net[net > 0].sum() / loss) if loss else None,
        )
        rows, _ = filtered_replay(*args, 3)
    # The frozen replay records the chosen profile week and H4 setup start.
    # Match those keys directly rather than choosing a level again at entry.
    by_start = {int(s[1]): s for s in setups}

    def levels(row):
        week = int(row[13])
        setup = by_start[int(row[14])]
        profile = profiles[(week - first_week) // patrick.WEEK]
        levels = {
            "vp_week": _time(week),
            "vp_level": "VAH" if row[2] == -1 else "VAL",
            "vp_price": float(profile[0 if row[2] == -1 else 1]),
            "vp_confirmed": _time(week + patrick.WEEK),
            "h4_lower": float(setup[5]),
            "h4_upper": float(setup[6]),
            "h4_confirmed": _time(setup[0]),
        }
        if comparison is not None:
            start_i, fill_i = times.searchsorted([row[0] - 900, row[0]])
            levels.update(
                bid_change_pips=float((prices[fill_i, 0] - prices[start_i, 0]) / pip),
                reward_risk=float(abs((row[5] - row[3]) / (row[3] - row[4]))),
                estimated_cost_pct=float(100 * 1.8 * pip / abs(row[3] - row[4])),
            )
        return levels

    return [
        {
            **levels(row),
            "direction": "long" if row[2] == 1 else "short",
            "entry_time": _time(row[0]),
            # Intraminute fills are recorded at the minute end by the frozen
            # replay. Display that source M1 candle's start on the chart.
            "exit_time": _time(row[1] - (60 if int(row[15]) >= 4 else 0)),
            "entry_price": float(row[3]),
            "exit_price": float(row[6]),
            "initial_stop": float(row[4]),
            "first_target": float(row[5]),
            "reason": patrick.REASONS[int(row[15])],
            "net_pips": float(row[9]),
            "gross_pips": float(row[8]),
        }
        for row in rows
    ]
