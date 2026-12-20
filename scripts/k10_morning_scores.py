"""Statistics and predeclared selection for the morning K10 experiment."""

from math import sqrt
from statistics import NormalDist

import numpy as np


def wilson(wins, n):
    if not n:
        return None, None
    z = NormalDist().inv_cdf(0.975)
    center = wins + z * z / 2
    radius = z * sqrt(wins * (n - wins) / n + z * z / 4)
    return tuple(100 * (center + sign * radius) / (n + z * z) for sign in (-1, 1))


def dd_r(times, r):
    """Treat simultaneous closes as one equity change."""
    if not len(r):
        return 0.0
    _, buckets = np.unique(times, return_inverse=True)
    curve = np.r_[0.0, np.bincount(buckets, weights=r).cumsum()]
    return float((np.maximum.accumulate(curve) - curve).max())


def pip(symbol):
    return 0.20 if symbol == "XAUUSD" else (0.01 if symbol.endswith("JPY") else 0.0001)


def stats(books, start, end, *, ranked=False, plus=False):
    pieces, returns = [], []
    for symbol, rows in books.items():
        keep = (rows[:, 0] >= start) & (rows[:, 0] < end)
        if ranked:
            keep &= rows[:, 1] < end
        part = rows[keep]
        pieces.append(part)
        r = part[:, 7]
        if plus:  # Isolate a cost increase without reselecting the trade sample.
            charge = 0.376 if symbol == "XAUUSD" else pip(symbol)
            r = r - charge / part[:, 16]
        returns.append(r)
    data = np.concatenate(pieces)
    r = np.concatenate(returns)
    n, wins = len(r), int((r > 0).sum())
    profit, loss = float(r[r > 0].sum()), -float(r[r < 0].sum())
    low, high = wilson(wins, n)
    return dict(
        n=n,
        wins=wins,
        rate=100 * wins / n if n else None,
        pf_r=profit / loss if loss else None,
        mean_r=float(r.mean()) if n else None,
        net_r=float(r.sum()),
        dd_r=dd_r(data[:, 1], r),
        active=sum(bool(len(part)) for part in returns),
        positive=sum(int(part.sum() > 0) for part in returns),
        low95=low,
        high95=high,
        flat=int((r == 0).sum()),
        avg_win=profit / wins if wins else None,
        avg_loss=loss / int((r < 0).sum()) if loss else None,
        median_rr=float(
            np.median(np.abs((data[:, 5] - data[:, 3]) / (data[:, 3] - data[:, 4])))
        )
        if n
        else None,
        time_exits=int((data[:, 15] == 1).sum()),
        stop_first=int((data[:, 15] == 5).sum()),
    )


def eligible(row):
    return row["n"] >= 50 and row["active"] >= 5


def shortlist(rules, training, controls):
    result = set(controls)
    for mode, family in sorted({(r.exit, r.family) for r in rules.values()}):
        names = [
            k
            for k, r in rules.items()
            if (r.exit, r.family) == (mode, family) and eligible(training[k])
        ]
        result.update(sorted(names, key=lambda k: (-training[k]["low95"], k))[:4])
        above = [k for k in names if training[k]["rate"] >= 60]
        result.update(sorted(above, key=lambda k: (-training[k]["mean_r"], k))[:4])
    return sorted(result)


def representatives(rules, training, validation):
    result = {}
    for mode in ("native", "rr1"):
        names = [
            k
            for k in validation
            if rules[k].exit == mode
            and eligible(training[k])
            and eligible(validation[k])
        ]
        if not names:
            continue

        def worst(name, field):
            return min(training[name][field] or 0, validation[name][field] or 0)

        def distance(name):
            return max(
                abs(stage[name]["rate"] - 70) for stage in (training, validation)
            )

        gain = [k for k in names if worst(k, "pf_r") > 1]
        near = [k for k in names if worst(k, "rate") >= 67]
        broad = [k for k in near if k in gain]
        result[mode + "_near"] = min(gain or names, key=lambda k: (distance(k), k))
        if near:
            result[mode + "_economic"] = min(
                near, key=lambda k: (-worst(k, "mean_r"), k)
            )
        if broad:
            result[mode + "_broad"] = min(broad, key=lambda k: (-worst(k, "n"), k))
    return result


def verdict(summary):
    """Separate robustness from simply achieving the desired fraction of wins."""
    table = {(r["group"], r["cost"], r["period"]): r for r in summary}
    failed = []
    for period in ("train", "validation", "final"):
        normal, stress, plus = (
            table["FX8", c, period] for c in ("normal", "stress", "plus1")
        )
        checks = {
            "trades": normal["n"] >= 50,
            "rate": (normal["rate"] or 0) >= 67,
            "PF": (normal["pf_r"] or 0) >= 1.10,
            "mean": (normal["mean_r"] or 0) > 0,
            "DD": normal["dd_r"] <= 15,
            "breadth": normal["positive"] >= 5,
            "stress_n": stress["n"] >= 20,
            "stress_PF": (stress["pf_r"] or 0) >= 1,
            "plus1_PF": (plus["pf_r"] or 0) >= 1,
        }
        failed.extend(f"{period}.{k}" for k, value in checks.items() if not value)
    if table["FX9", "normal", "all"]["net_r"] <= 0:
        failed.append("transfer")
    return failed
