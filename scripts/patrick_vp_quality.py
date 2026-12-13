"""Frozen Patrick VP quality filters, evaluated at the next execution open.

Mode 0 reproduces the normal H4_7D runner. Modes 1--6 retain its selected
setup, structural target, stop and deadline. A rejected 08:15 order expires
without marking the setup used or searching for a replacement that day.
Prices are saved Bid, timestamps are assumed UTC as in the reference.
"""
from __future__ import annotations

import numpy as np
from numba import njit

from backtest_patrick_h4_7d import DAY, WEEK, close_trade


@njit(cache=True)
def eligible(mode, times, prices, i, side, actual, stop, target, cost,
             profiles, first_week, chosen_week, decision_t):
    """Use only known prices and previously completed weekly profiles."""
    if mode < 1 or mode > 6:
        raise ValueError("mode must be 0 through 6")
    risk = side * (actual - stop)
    reward = side * (target - actual)
    if risk <= 0 or reward <= 0 or cost > 0.10 * risk:
        return False
    rr = reward / risk
    if mode == 2:
        return 0.75 <= rr <= 1.5
    if not 0.5 <= rr <= 1.0:
        return False
    if mode == 3:
        j = np.searchsorted(times, decision_t)
        return (j <= i and j < len(times) and times[j] == decision_t
                and side * (prices[i, 0] - prices[j, 0]) > 0)
    if mode == 4:
        pidx = int((chosen_week - first_week) // WEEK)
        if pidx < 0 or pidx >= len(profiles):
            return False
        vah, val = profiles[pidx, 0], profiles[pidx, 1]
        return np.isfinite(vah) and np.isfinite(val) and val <= actual <= vah
    if mode == 5:
        week = ((decision_t // DAY + 3) // 7 * 7 - 3) * DAY
        previous = int((week - first_week) // WEEK) - 1
        if previous < 1 or previous >= len(profiles):
            return False
        recent = (profiles[previous, 0] + profiles[previous, 1]) * 0.5
        older = (profiles[previous - 1, 0] + profiles[previous - 1, 1]) * 0.5
        return np.isfinite(recent) and np.isfinite(older) and side * (recent - older) > 0
    if mode == 6:
        at = times[i] - DAY
        j = np.searchsorted(times, at)
        return (j <= i and j < len(times) and times[j] == at
                and side * (prices[i, 0] - prices[j, 0]) < 0)
    return True


@njit(cache=True)
def replay(times, prices, setups, profiles, first_week, ready, begin, end, pip, stress, mode):
    if mode < 0 or mode > 6:
        raise ValueError("mode must be 0 through 6")
    spread = (2.0 if stress else 1.0) * pip
    slip = (.2 if stress else .1) * pip
    carry = (1.0 if stress else .2) * pip
    touched = np.zeros(len(setups), dtype=np.bool_)
    used = np.zeros(len(setups), dtype=np.bool_)
    rows = np.zeros((len(setups), 17))  # each setup can be entered at most once
    active = 0
    oldest = 0
    pending = -1
    pending_t = 0
    pending_stop = 0.0
    pending_profile = 0
    position = False
    entered = 0
    deadline = 0
    side = 0
    entry = stop = target = denominator = capital = 0.0
    profile = key = 0.0
    equity = 100.0
    closed = entries = decisions = selections = missing_active = 0
    for i in range(len(times)):
        t = times[i]
        o, h, low = prices[i, 0], prices[i, 1], prices[i, 2]
        while active < len(setups) and setups[active, 0] <= t:
            active += 1
        while oldest < active and setups[oldest, 1] < t - WEEK:
            oldest += 1
        week = ((t // DAY + 3) // 7 * 7 - 3) * DAY
        utc_dow = (t // DAY + 3) % 7  # Monday=0
        minute_of_day = (t % DAY) // 60
        local = t + 9 * 3600
        decision = (local // DAY + 3) % 7 < 5 and local % DAY == 8 * 3600
        weekend = utc_dow == 5 or (utc_dow == 4 and minute_of_day >= 1200) or (utc_dow == 6 and minute_of_day < 1380)
        # Existing position OPEN path precedes selection and current M1 extremes.
        if position:
            quote = o + (spread if side == -1 else 0.0)
            reason = 0
            if t >= deadline:
                reason = 1
            elif (side == 1 and quote <= stop) or (side == -1 and quote >= stop):
                reason = 2
            elif (side == 1 and quote >= target) or (side == -1 and quote <= target):
                reason = 3
                quote = target
            if reason:
                equity = close_trade(rows, closed, entered, t, side, entry, stop, target,
                                     quote, denominator, capital, equity, pip, slip, carry, profile, key, reason)
                closed += 1
                position = False
        if pending >= 0:
            if t > pending_t + 900:
                missing_active += 1
            if t >= end or touched[pending] or weekend or t > pending_t + 900:
                pending = -1
        if pending >= 0 and not position and t == pending_t + 900:
            s = setups[pending]
            actual = o + (spread if s[3] == 1 else 0.0)
            permitted = mode == 0 or eligible(
                mode, times, prices, i, int(s[3]), actual, pending_stop, s[7],
                spread + 2 * slip + 3 * carry, profiles, first_week,
                pending_profile, pending_t,
            )
            if permitted and s[3] * (s[7] - actual) > 0 and s[3] * (actual - pending_stop) > 0:
                side = int(s[3])
                entered = t
                friday = t // DAY * DAY + ((4 - utc_dow + 7) % 7) * DAY + 20 * 3600
                if friday <= t:
                    friday += WEEK
                deadline = min(t + 3 * DAY, friday)
                entry, stop, target = actual, pending_stop, s[7]
                denominator = abs(entry - stop) + spread + 2 * slip + 3 * carry
                capital = equity
                position = True
                entries += 1
                used[pending] = True
                key, profile = s[1], pending_profile
                quote = o + (spread if side == -1 else 0.0)
                if (side == 1 and quote <= stop) or (side == -1 and quote >= stop):
                    equity = close_trade(rows, closed, entered, t, side, entry, stop, target,
                                         quote, denominator, capital, equity, pip, slip, carry, profile, key, 2)
                    closed += 1
                    position = False
            pending = -1
        if decision and t >= ready and begin <= t < end and not position:
            decisions += 1
            pending = -1
            for j in range(active - 1, oldest - 1, -1):
                s = setups[j]
                if s[1] < t - WEEK or s[2] > t or used[j] or touched[j]:
                    continue
                best = np.nan
                distance = np.inf
                chosen_week = 0
                for back in range(1, 3):
                    pidx = int((week - first_week) // WEEK) - back
                    if pidx < 0 or pidx >= len(profiles):
                        continue
                    level = profiles[pidx, 0 if s[3] == -1 else 1]
                    delta = abs(level - (s[6] if s[3] == -1 else s[5]))
                    if np.isfinite(level) and delta <= 4 * s[4] and delta < distance:
                        best, distance, chosen_week = level, delta, week - back * WEEK
                if not np.isfinite(best):
                    continue
                candidate_stop = max(best, s[6]) + .25 * s[4] if s[3] == -1 else min(best, s[5]) - .25 * s[4]
                quote = o + (spread if s[3] == 1 else 0.0)
                if s[3] * (s[7] - quote) > 0 and s[3] * (quote - candidate_stop) > 0 and abs(quote - best) <= 5 * s[4]:
                    pending, pending_t, pending_stop, pending_profile = j, t, candidate_stop, chosen_week
                    selections += 1
                    break
        if position:
            exit_h = h + (spread if side == -1 else 0.0)
            exit_l = low + (spread if side == -1 else 0.0)
            stop_hit = exit_l <= stop if side == 1 else exit_h >= stop
            target_hit = exit_h >= target if side == 1 else exit_l <= target
            if stop_hit or target_hit:
                reason = (5 if target_hit else 4) if stop_hit else 6
                quote = stop if stop_hit else target
                equity = close_trade(rows, closed, entered, t + 60, side, entry, stop, target,
                                     quote, denominator, capital, equity, pip, slip, carry, profile, key, reason)
                closed += 1
                position = False
        # Bid extremes can only affect future decisions; never the current open.
        for j in range(oldest, active):
            if t >= setups[j, 2] and ((setups[j, 3] == 1 and h >= setups[j, 7]) or (setups[j, 3] == -1 and low <= setups[j, 7])):
                touched[j] = True
    return rows[:closed], np.array([entries, closed, int(position), int(pending >= 0), decisions, selections, missing_active])

