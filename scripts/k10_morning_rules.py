"""Bounded, fill-time Patrick K10 filters. No outcome columns enter this module."""

from dataclasses import dataclass
from itertools import product

import numpy as np

from k10_morning import COL, DAY, WEEK


@dataclass(frozen=True)
class Rule:
    exit: str
    low: int
    high: int
    min_cost: int
    gate: str
    family: str

    @property
    def name(self) -> str:
        return f"{self.exit}_{self.low}_{self.high}_{self.min_cost}_{self.gate}"

    def mask(self, factors):
        ratio = factors["original_rr"]
        keep = factors[self.gate] & (factors["risk_cost"] >= self.min_cost)
        if self.low:
            keep &= ratio >= self.low / 100
        if self.high:
            keep &= ratio <= self.high / 100
        return keep


def grid(spec):
    space = spec["search_space"]
    rules = {}
    for family, gates in space["gates"].items():
        for mode, (low, high), cost, gate in product(
            space["exit"], space["rr_pct"], space["min_risk_cost"], gates
        ):
            rule = Rule(mode, low, high, cost, gate, family)
            rules[rule.name] = rule
    if (
        len(rules) != spec["candidate_budget"]
        or not set(space["fixed_controls"]) <= rules.keys()
    ):
        raise ValueError("Inconsistent search budget or fixed controls")
    return rules


def reversal(times, prices, fills, side, minutes, strict=False):
    """Three completed blocks with directed signs -++. Never use the fill bar."""
    keep = np.ones(len(fills), dtype=bool)
    width = 60 * minutes
    for block, sign in enumerate((-1, 1, 1)):
        start = fills - (3 - block) * width
        end = start + width
        left = np.searchsorted(times, start)
        right = np.searchsorted(times, end)
        # One row per minute at most, checked by the Forex Tester reader.
        complete = right - left == minutes
        if not strict:
            complete = (right - left) * 5 >= 4 * minutes
        valid = np.flatnonzero(complete)
        a, b = left[valid], right[valid] - 1
        complete[valid] &= (
            (times[a] < start[valid] + 300)
            & (times[b] >= end[valid] - 300)
            & (sign * side[valid] * (prices[b, 3] - prices[a, 0]) > 0)
        )
        keep &= complete
    return keep


def factors_at_open(events, times, prices):
    """Fills see only the current open plus earlier prices and K10 setup data."""
    col = {name: events[:, i] for name, i in COL.items()}
    valid = col["valid"] == 1
    move, cost, side = col["move"], col["filter_cost"], col["side"]
    delta = np.abs(col["entry"] - col["stop"])
    width = col["vah"] - col["val"]
    edge = np.where(side > 0, col["vah"] - col["entry"], col["entry"] - col["val"])
    fills = col["fill_time"].astype(np.int64)
    age = fills - col["setup_key"] - 20 * 3600
    week = ((fills // DAY + 3) // 7 * 7 - 3) * DAY
    tight = col["adverse"] <= move / 4
    steps = np.zeros(len(events), dtype=bool)
    # Valid K10 orders have all fifteen preceding minutes and the fill open.
    i = col["fill_index"][valid].astype(np.int64)
    opens = prices[i[:, None] + np.array([-15, -10, -5, 0]), 0]
    steps[valid] = np.all(np.diff(opens) * side[valid, None] > 0, axis=1)
    factors = {
        "original_rr": col["original_rr"],
        "risk_cost": delta / cost,
        "all": valid,
        "move2": move >= 2 * cost,
        "move3": move >= 3 * cost,
        "pull25": tight,
        "move2pull25": (move >= 2 * cost) & tight,
        "va25": edge <= width * 0.25,
        "va50": edge <= width * 0.5,
        "fresh24": age <= DAY,
        "fresh48": age <= 2 * DAY,
        "week1": col["profile_time"] == week - WEEK,
        "risk2atr": delta >= 2 * col["atr"],
        "risk3atr": delta >= 3 * col["atr"],
        "steps": steps,
    }
    for minutes in (15, 30, 45, 75):
        factors[f"rev{minutes}"] = reversal(times, prices, fills, side, minutes)
    factors["strict75"] = reversal(times, prices, fills, side, 75, strict=True)
    return factors
