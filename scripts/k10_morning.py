"""Precompute causal morning K10 orders and replay each filter's position state.

Only `events` contains features available by the fill open. `original` and `rr1`
contain future outcomes and must never be used to build an entry mask.
"""

import numpy as np
from numba import njit

import backtest_patrick_reverse_cost10_inside_va as va

COLUMNS = (
    "decision_time", "fill_time", "setup_id", "setup_key", "profile_time",
    "side", "entry", "stop", "target", "atr", "val", "vah", "move", "adverse",
    "unit", "spread", "filter_cost", "decision_open", "fill_open", "valid",
    "fill_index", "decision_index", "original_rr",
)
COL = {name: i for i, name in enumerate(COLUMNS)}
DAY, WEEK = va.DAY, va.WEEK


@njit(cache=True)
def _first_touches(times, prices, setups):
    touches = np.full(len(setups), np.inf)
    for j in range(len(setups)):
        s = setups[j]
        start = np.searchsorted(times, max(s[0], s[2]))
        for i in range(start, len(times)):
            if times[i] > s[1] + WEEK:
                break
            if (s[3] == 1 and prices[i, 1] >= s[7]) or (s[3] == -1 and prices[i, 2] <= s[7]):
                touches[j] = times[i]
                break
    return touches


@njit(cache=True)
def _exit(times, prices, first, side, entry, stop, target, spread, unit, slip, carry, profile, key):
    entered = times[first]
    dow = (entered // DAY + 3) % 7
    friday = entered // DAY * DAY + ((4 - dow + 7) % 7) * DAY + 20 * 3600
    if friday <= entered:
        friday += WEEK
    deadline = min(entered + 3 * DAY, friday)
    denominator = abs(entry - stop) + spread + 2 * slip + 3 * carry
    out = np.zeros((1, 17))
    for i in range(first, len(times)):
        t = times[i]
        quote = prices[i, 0] + (spread if side == -1 else 0.)
        reason = 0
        # The fill minute checks only immediate SL, matching the frozen engine.
        if i != first and t >= deadline:
            reason = 1
        elif (side == 1 and quote <= stop) or (side == -1 and quote >= stop):
            reason = 2
        elif i != first and ((side == 1 and quote >= target) or (side == -1 and quote <= target)):
            reason, quote = 3, target
        if reason:
            va.close_trade(out, 0, entered, t, side, entry, stop, target, quote,
                           denominator, 100., 100., unit, slip, carry, profile, key, reason)
            return out[0]
        high = prices[i, 1] + (spread if side == -1 else 0.)
        low = prices[i, 2] + (spread if side == -1 else 0.)
        sl = low <= stop if side == 1 else high >= stop
        tp = high >= target if side == 1 else low <= target
        if sl or tp:
            reason = (5 if tp else 4) if sl else 6
            quote = stop if sl else target
            va.close_trade(out, 0, entered, t + 60, side, entry, stop, target, quote,
                           denominator, 100., 100., unit, slip, carry, profile, key, reason)
            return out[0]
    raise ValueError("Insufficient exit tail for an eligible K10 order")


@njit(cache=True)
def _build(times, prices, setups, profiles, first_week, ready, begin, end, unit, spread, stress, offset):
    slip = (.2 if stress else .1) * unit
    carry = (1. if stress else .2) * unit
    cost = spread + 2 * slip + 3 * carry
    touches = _first_touches(times, prices, setups)
    events = []
    original = []
    rr1 = []
    for i in range(len(times)):
        t = times[i]
        local = t + 9 * 3600
        if not (begin <= t < end and t >= ready and (local // DAY + 3) % 7 < 5 and local % DAY == offset):
            continue
        week = ((t // DAY + 3) // 7 * 7 - 3) * DAY
        active = np.searchsorted(setups[:, 0], t, side='right')
        for j in range(active - 1, -1, -1):
            s = setups[j]
            if s[1] < t - WEEK:
                break
            if s[2] > t or touches[j] < t:
                continue
            best, distance, chosen, pidx = np.nan, np.inf, 0., -1
            for back in range(1, 3):
                k = int((week - first_week) // WEEK) - back
                if k < 0 or k >= len(profiles):
                    continue
                level = profiles[k, 0 if s[3] == -1 else 1]
                delta = abs(level - (s[6] if s[3] == -1 else s[5]))
                if np.isfinite(level) and delta <= 4 * s[4] and delta < distance:
                    best, distance, chosen, pidx = level, delta, week - back * WEEK, k
            if pidx < 0:
                continue
            stop = max(best, s[6]) + .25 * s[4] if s[3] == -1 else min(best, s[5]) - .25 * s[4]
            o = prices[i, 0]
            planned = o + (spread if s[3] == 1 else 0.)
            side = -s[3]
            actual = o + (spread if side == 1 else 0.)
            vah, val = profiles[pidx, 0], profiles[pidx, 1]
            if not (s[3] * (s[7] - planned) > 0 and s[3] * (planned - stop) > 0 and abs(planned - best) <= 5 * s[4]
                    and side * (stop - actual) > 0 and side * (actual - s[7]) > 0
                    and abs(actual - s[7]) / cost >= 10 and val <= actual <= vah):
                continue
            fill = np.searchsorted(times, t + 900)
            valid = fill < len(times) and times[min(fill, len(times) - 1)] == t + 900 and t + 900 < end
            move = adverse = fill_open = entry = reward = np.nan
            if valid:
                fill_open = prices[fill, 0]
                entry = fill_open + (spread if side == 1 else 0.)
                move = side * (fill_open - o)
                if fill - i == 15:
                    adverse = max(0., o - np.min(prices[i:fill, 2]) if side == 1 else np.max(prices[i:fill, 1]) - o)
                planned = fill_open + (spread if s[3] == 1 else 0.)
                valid = (touches[j] >= t + 900 and fill - i == 15 and
                         va.passes_preentry_filter(times, prices, fill, t, side, o, move, 7) and move >= cost and
                         s[3] * (s[7] - planned) > 0 and s[3] * (planned - stop) > 0 and
                         side * (stop - entry) > 0 and side * (entry - s[7]) > 0 and
                         abs(entry - s[7]) / cost >= 10 and val <= entry <= vah)
                reward = abs(stop - entry) / abs(entry - s[7]) if entry != s[7] else np.nan
            row = np.array([t, t + 900, j, s[1], chosen, side, entry, s[7], stop, s[4], val, vah,
                            move, adverse, unit, spread, cost, o, fill_open, (1. if valid else 0.), fill, i, reward])
            events.append(row)
            if valid:
                original.append(_exit(times, prices, fill, side, entry, s[7], stop, spread, unit, slip, carry, chosen, s[1]))
                rr1.append(_exit(times, prices, fill, side, entry, s[7], entry + side * abs(entry - s[7]),
                                 spread, unit, slip, carry, chosen, s[1]))
            else:
                original.append(np.full(17, np.nan))
                rr1.append(np.full(17, np.nan))
    e = np.empty((len(events), 23))
    a = np.empty((len(events), 17))
    b = np.empty((len(events), 17))
    for k in range(len(events)):
        e[k], a[k], b[k] = events[k], original[k], rr1[k]
    return e, a, b


def build_events(times, prices, features, symbol, stress, begin, end):
    """Build all selection-eligible orders, irrespective of used/position state.

    `features` is the tuple from va.reference.features. The supplied minute
    history must include an exit tail beyond `end`. Invalid fills remain as
    events, since selecting them prevents fallback to an older setup that day.
    """
    times = np.asarray(times, dtype=np.int64)
    prices = np.asarray(prices, dtype=np.float64)
    if not len(times) or len(times) != len(prices) or np.any(np.diff(times) <= 0):
        raise ValueError("Expected nonempty ordered matching minute arrays")
    setups, profiles, first_week, ready, _ = features
    gold = symbol == "XAUUSD"
    unit = .20 if gold else (.01 if symbol.endswith("JPY") else .0001)
    spread = (.752 if stress else .376) if gold else (2. if stress else 1.) * unit
    e, a, b = _build(times, prices, setups, profiles, first_week, ready, begin, end,
                      unit, spread, stress, 8 * 3600 + (900 if gold else 0))
    return dict(events=e, original=a, rr1=b, columns=COLUMNS, setup_count=len(setups))


@njit(cache=True)
def _select(events, outcomes, mask, setup_count):
    used = np.zeros(setup_count, dtype=np.bool_)
    selected = np.empty(len(events), np.int64)
    ledger = np.empty((len(events), 17))
    count, i = 0, 0
    busy_until, equity = -np.inf, 100.
    while i < len(events):
        decision = events[i, 0]
        end = i + 1
        while end < len(events) and events[end, 0] == decision:
            end += 1
        if busy_until <= decision:
            for j in range(i, end):
                sid = int(events[j, 2])
                if used[sid]:
                    continue
                # A selected but rejected order blocks fallback for this day.
                if events[j, 19] != 0 and mask[j]:
                    used[sid] = True
                    ledger[count] = outcomes[j]
                    ledger[count, 10] = equity
                    ledger[count, 11] = equity * .01 * outcomes[j, 7]
                    equity += ledger[count, 11]
                    ledger[count, 12] = equity
                    busy_until = outcomes[j, 1]
                    selected[count] = j
                    count += 1
                break
        i = end
    return ledger[:count], selected[:count]


def select_events(book, mask=None, rr1=False):
    """Replay each mask with independent position and used-setup state."""
    events = book["events"]
    if mask is None:
        mask = np.ones(len(events), dtype=np.bool_)
    mask = np.asarray(mask)
    if mask.dtype != np.bool_ or mask.shape != (len(events),):
        raise ValueError("mask must be a boolean vector matching all events")
    return _select(events, book["rr1" if rr1 else "original"], mask, book["setup_count"])
