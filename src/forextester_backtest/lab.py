"""Local backtest service shared by the visual lab and Python callers.

Strategies return desired positions on completed bars. The existing engine
executes those positions at the next bar open and closes at the sample end.
These examples have no fixed risk/reward target and carry no adoption verdict.
"""

from __future__ import annotations

from collections import deque
from collections.abc import Callable
from datetime import date, datetime, time
from itertools import islice
import math
import re

from .data import HistoryRepository, parse_timeframe
from .engine import BacktestEngine
from .models import Bar, InstrumentMetadata
from .strategies import SmaCrossoverStrategy, Strategy


FX_CURRENCIES = frozenset({"USD", "EUR", "GBP", "JPY", "CHF", "AUD", "NZD", "CAD"})
TIMEFRAMES = frozenset({"5m", "15m", "1h", "4h", "1d"})
MAX_BARS = 100_000


class ChannelStrategy(Strategy):
    """Close beyond the prior slow channel to enter, prior fast channel to exit.

    Only bars preceding the current signal bar form either channel. A position
    closes before another entry can be signalled. Fast/slow are bar counts.
    """

    def __init__(self, fast_period: int = 20, slow_period: int = 50) -> None:
        if not 0 < fast_period < slow_period:
            raise ValueError("期間は 1 <= fast < slow にしてください")
        self.highs: deque[float] = deque(maxlen=slow_period)
        self.lows: deque[float] = deque(maxlen=slow_period)
        self.exit_highs: deque[float] = deque(maxlen=fast_period)
        self.exit_lows: deque[float] = deque(maxlen=fast_period)
        self.slow_period = slow_period
        self.target = 0

    def on_bar(self, bar: Bar) -> int:
        if len(self.highs) == self.slow_period:
            if self.target == 1:
                if bar.close < min(self.exit_lows):
                    self.target = 0
            elif self.target == -1:
                if bar.close > max(self.exit_highs):
                    self.target = 0
            elif bar.close > max(self.highs):
                self.target = 1
            elif bar.close < min(self.lows):
                self.target = -1
        self.highs.append(bar.high)
        self.lows.append(bar.low)
        self.exit_highs.append(bar.high)
        self.exit_lows.append(bar.low)
        return self.target


# Add a factory here to expose another reviewed Python strategy to the lab.
STRATEGIES: dict[str, Callable[[int, int], Strategy]] = {
    "sma": SmaCrossoverStrategy,
    "channel": ChannelStrategy,
}


def _is_fx(symbol: str) -> bool:
    return (
        len(symbol) == 6
        and symbol[:3] in FX_CURRENCIES
        and symbol[3:] in FX_CURRENCIES
        and symbol[:3] != symbol[3:]
    )


def catalog(repo: HistoryRepository) -> list[dict[str, object]]:
    """List available FX histories without reading their full price series."""
    result: list[dict[str, object]] = []
    for symbol in repo.symbols():
        if not _is_fx(symbol.upper()):
            continue
        summary = repo.summary(symbol)
        if not summary.bar_start or not summary.bar_end:
            continue
        meta = repo.metadata(symbol)
        result.append({
            "symbol": symbol,
            "start": summary.bar_start.date().isoformat(),
            "end": summary.bar_end.date().isoformat(),
            "currency": meta.pnl_currency,
            "decimals": meta.decimals,
            "spread": meta.spread_price,
            "commission": meta.commission_per_lot,
        })
    return result


def _date(value: str, name: str) -> datetime:
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise ValueError(f"{name} は YYYY-MM-DD で指定してください")
    try:
        return datetime.strptime(value, "%Y-%m-%d")
    except ValueError as exc:
        raise ValueError(f"{name} の日付が不正です") from exc


def _positive(value: str, name: str) -> float:
    try:
        number = float(value)
    except (ValueError, TypeError) as exc:
        raise ValueError(f"{name} は正の数にしてください") from exc
    if not math.isfinite(number) or number <= 0:
        raise ValueError(f"{name} は有限の正の数にしてください")
    return number


def _period(value: str, name: str) -> int:
    try:
        number = int(value)
    except (ValueError, TypeError) as exc:
        raise ValueError(f"{name} は整数にしてください") from exc
    if not 1 <= number <= 1000:
        raise ValueError(f"{name} は1〜1000にしてください")
    return number


def _require_finite(payload: dict[str, object]) -> None:
    """Reject overflow in results or non-finite source prices before JSON export."""
    pending: list[object] = [payload]
    while pending:
        value = pending.pop()
        if isinstance(value, dict):
            pending.extend(value.values())
        elif isinstance(value, (list, tuple)):
            pending.extend(value)
        elif isinstance(value, float) and not math.isfinite(value):
            raise ValueError(
                "計算結果または価格に非有限数があります。ロット数・資金・元データを確認してください"
            )


Replay = Callable[[HistoryRepository, str, date, date], list[dict]]


def _replay_result(trades: list[dict], bars: list[Bar], timeframe: str,
                   meta: InstrumentMetadata, lots: float, capital: float) -> dict:
    """Size already costed M1 fills at fixed lots, independent of chart resolution."""
    duration = parse_timeframe(timeframe)
    indices = {bar.time: i for i, bar in enumerate(bars)}
    pip = 0.01 if meta.pnl_currency == "JPY" else 0.0001
    balance = peak = capital
    drawdown = drawdown_pct = 0.0
    gains, losses = [], []
    for trade in trades:
        for event in ("entry", "exit"):
            stamp = datetime.fromisoformat(trade[event + "_time"])
            bucket = stamp - (stamp - datetime.min) % duration
            if bucket not in indices:
                raise ValueError(f"約定に対応する表示足がありません: {stamp}")
            trade[event + "_bar"] = indices[bucket]
        pnl = trade["net_pips"] * pip * lots * meta.lot_size
        trade.update(lots=lots, net_pnl=pnl)
        if pnl > 0:
            gains.append(pnl)
        elif pnl < 0:
            losses.append(pnl)
        balance += pnl
        peak = max(peak, balance)
        drawdown = max(drawdown, peak - balance)
        drawdown_pct = max(drawdown_pct, (peak - balance) / peak * 100)
    return dict(
        symbol=meta.symbol, pnl_currency=meta.pnl_currency, bars=len(bars),
        start=str(bars[0].time), end=str(bars[-1].time), trades=trades,
        initial_capital=capital, final_equity=balance, net_profit=balance - capital,
        return_pct=(balance - capital) / capital * 100,
        max_drawdown=drawdown, max_drawdown_pct=drawdown_pct, realized_only=True,
        trade_count=len(trades), winning_trades=len(gains), losing_trades=len(losses),
        win_rate_pct=100 * len(gains) / len(trades) if trades else 0,
        gross_profit=sum(gains), gross_loss=sum(losses),
        profit_factor=sum(gains) / abs(sum(losses)) if losses else None,
    )


def run(
    repo: HistoryRepository,
    *,
    symbol: str,
    timeframe: str,
    start: str,
    end: str,
    lots: str,
    capital: str,
    fast: str,
    slow: str,
    strategy: str,
    replay: Replay | None = None,
) -> dict[str, object]:
    """Execute one bounded run. Dates use the unchanged history time basis.

    Both selected dates are inclusive. Capital and PnL use the instrument's
    quote currency. M1 replays supply their own costed fills.
    """
    if replay is None and strategy not in STRATEGIES:
        raise ValueError("未登録の戦略です")
    if timeframe not in TIMEFRAMES:
        raise ValueError("時間足は 5m / 15m / 1h / 4h / 1d から選んでください")
    if not isinstance(symbol, str) or not _is_fx(symbol.upper()):
        raise ValueError("対応するFX通貨ペアを選んでください")
    start_time = _date(start, "開始日")
    end_time = _date(end, "終了日")
    if start_time > end_time:
        raise ValueError("終了日は開始日以降にしてください")
    # Inclusive selection of at most three calendar years, including leap days.
    if (end_time.year - start_time.year, end_time.month, end_time.day) >= (
        3, start_time.month, start_time.day
    ):
        raise ValueError("1回の実行期間は3年以内にしてください")
    lot_count = _positive(lots, "ロット数")
    initial_capital = _positive(capital, "初期資金")
    if replay is None:
        fast_period = _period(fast, "短期期間")
        slow_period = _period(slow, "長期期間")
        if fast_period >= slow_period:
            raise ValueError("短期期間は長期期間より小さくしてください")
    try:
        summary = repo.summary(symbol)
        metadata = repo.metadata(symbol)
    except (KeyError, FileNotFoundError) as exc:
        raise ValueError("選択した通貨ペアの履歴がありません") from exc
    if not summary.bar_start or not summary.bar_end:
        raise ValueError("選択した通貨ペアに価格データがありません")
    if (start_time.date() < summary.bar_start.date()
            or end_time.date() > summary.bar_end.date()):
        raise ValueError(
            f"履歴期間内を選んでください（{summary.bar_start.date()}〜"
            f"{summary.bar_end.date()}）"
        )
    end_inclusive = datetime.combine(end_time.date(), time.max)
    candles = list(islice(
        repo.bars(symbol, start_time, end_inclusive, timeframe), MAX_BARS + 1
    ))
    if not candles:
        raise ValueError("指定期間に価格データがありません")
    if len(candles) > MAX_BARS:
        raise ValueError("足数が10万本を超えます。期間を短くしてください")
    if replay is None and len(candles) < slow_period + 2:
        raise ValueError("戦略の準備期間と約定に必要な足数が不足しています")
    if not math.isfinite(lot_count * metadata.lot_size):
        raise ValueError("ロット数が大きすぎます")
    for i, bar in enumerate(candles):
        if (not all(math.isfinite(v) for v in (bar.open, bar.high, bar.low, bar.close))
                or not 0 < bar.low <= min(bar.open, bar.close)
                or max(bar.open, bar.close) > bar.high
                or (i and bar.time <= candles[i - 1].time)):
            raise ValueError(f"集約足の時刻または価格が不正です: {bar.time}")
    if replay is None:
        model = STRATEGIES[strategy](fast_period, slow_period)
        result = BacktestEngine(metadata, lot_count, initial_capital).run(candles, model)
        payload = result.as_dict(include_trades=True)
        payload.update(spread=metadata.spread_price, commission=metadata.commission_per_lot)
    else:
        trades = replay(repo, metadata.symbol, start_time.date(), end_time.date())
        payload = _replay_result(trades, candles, timeframe, metadata, lot_count, initial_capital)
    payload.update({
        "candles": [
            [bar.time.strftime("%Y-%m-%d %H:%M"),
             bar.open, bar.high, bar.low, bar.close]
            for bar in candles
        ],
        "decimals": metadata.decimals,
    })
    _require_finite(payload)
    return payload
