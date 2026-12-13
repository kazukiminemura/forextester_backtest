"""Compare next-minute break-even stops with the two Lab replays."""

import csv
from datetime import date, datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import backtest_patrick_h4_7d as patrick  # noqa: E402
import lab_patrick  # noqa: E402
import lab_yosuga as y  # noqa: E402
from forextester_backtest.data import HistoryRepository  # noqa: E402

EXP = "lab_be_20261213"
SPEC = ROOT / "docs/quant_organization/experiments" / EXP / "protocol.json"
OUT = ROOT / "agent_runs" / EXP
START, END = date(2023, 1, 1), date(2025, 12, 31)
BEGIN = lab_patrick._timestamp(START)
LIMIT = lab_patrick._timestamp(date(2026, 1, 1))


def fill(t, x, i, side, stop, target, trigger):
    """Respect the original stop and TP on the trigger minute itself."""
    original = y._fill(t, x, i, side, stop, target)
    if not trigger:
        return original
    entry = int(x[i, 0])
    end = len(t) if not original else int(t.searchsorted(
        original[0] - (0 if original[2] == "gap" else 60)
    ))
    extreme = x[i:end, 1 if side == 1 else 2]
    hits = np.flatnonzero(side * (extreme - entry) >= trigger * abs(entry - stop))
    if not len(hits):
        return original
    moved = y._fill(t, x, i + int(hits[0]) + 1, side, entry, target)
    if moved and side * (moved[1] - entry) <= 0:
        return moved[0], moved[1], "be_gap" if moved[2] == "gap" else "be"
    return moved


def yosuga(times, prices, meta, pip, triggers):
    scale = 10 ** meta.decimals
    spread = int(round(meta.spread_price * scale))
    left = times.searchsorted(BEGIN - 90 * 86400)
    t = times[left:]
    x = np.rint(prices[left:] * scale).astype(np.int64)
    setups = list(y._setups(y._aggregate(t, x, 3600).tolist(),
                            y._aggregate(t, x, 14400).tolist()))
    for trigger in triggers:
        busy = -1
        for at, side, stop, line, *_ in setups:
            if not BEGIN <= at < LIMIT or at <= busy:
                continue
            i = int(t.searchsorted(at))
            if i >= len(t) or t[i] != at:
                continue
            entry = int(x[i, 0])
            risk = side * (entry - stop)
            if risk <= 0 or risk < spread * 10 or side * (entry - line) <= 0:
                continue
            result = fill(t, x, i, side, stop, entry + side * risk, trigger)
            if result is None:
                break
            busy, quote, reason = result
            net = (side * (quote - entry) - spread) / scale / pip
            yield trigger, at, busy, side, entry / scale, quote / scale, net, reason


def run_pair(repo, symbol, triggers):
    from study_patrick_be import replay

    t, x, volume = patrick.base.load_minutes(
        repo, symbol, lab_patrick._timestamp(date(2009, 10, 1)), LIMIT
    )
    pip = .01 if symbol.endswith("JPY") else .0001
    records = []

    def add(strategy, trigger, at, exit_at, side, entry, quote, net, reason):
        records.append(dict(strategy=strategy, symbol=symbol, trigger=trigger,
                            entry=y._text(at), exit=y._text(exit_at), side=int(side),
                            price=float(entry), quote=float(quote), net=float(net), reason=reason))

    for row in yosuga(t, x, repo.metadata(symbol), pip, triggers):
        add("yosuga", *row)
    baseline = y.run(repo, symbol, START, END)
    actual = [r for r in records if not r["trigger"]]
    assert [(r["entry"], r["net"]) for r in actual] == [
        (r["entry_time"], r["net_pips"]) for r in baseline
    ]
    setups, profiles, week, ready, _ = patrick.features(t, x, volume)
    args = (t, x, setups, profiles, week, ready, BEGIN, LIMIT, pip, False)
    reasons = patrick.REASONS | {7: "be", 8: "be_gap"}
    for trigger in triggers:
        rows, stats = replay(*args, trigger)
        if trigger == 0:
            expected, counts = patrick.replay(*args)
            np.testing.assert_array_equal(rows, expected)
            np.testing.assert_array_equal(stats, counts)
        for r in rows:
            add("patrick", trigger, r[0], r[1], r[2], r[3], r[6], r[9], reasons[int(r[15])])
    return records


def metrics(rows):
    wins = [r["net"] for r in rows if r["net"] > 0]
    losses = [r["net"] for r in rows if r["net"] < 0]
    n = len(rows)
    return dict(n=n, wins=len(wins), rate=round(100 * len(wins) / n, 3) if n else None,
                pf=round(sum(wins) / -sum(losses), 4) if losses else None,
                mean=round(sum(r["net"] for r in rows) / n, 3) if n else None)


def summarize(rows, symbols, triggers):
    def key(r):
        return (r["symbol"], r["entry"], r["side"], r["price"])

    for strategy in ("yosuga", "patrick"):
        for period in ("2023-24", "2025", "all"):
            subset = [r for r in rows if r["strategy"] == strategy and
                      (period == "all" or (r["entry"][:4] == "2025") == (period == "2025"))]
            baseline = {key(r): r for r in subset if not r["trigger"]}
            assert len(baseline) == sum(not r["trigger"] for r in subset)
            for trigger in triggers:
                group = [r for r in subset if r["trigger"] == trigger]
                be = [r for r in group if r["reason"] in ("be", "be_gap")]
                assert all(r["net"] <= 0 for r in be)
                paired = [baseline[key(r)] for r in be if key(r) in baseline]
                improved = 0
                for symbol in symbols:
                    base = metrics([r for r in baseline.values() if r["symbol"] == symbol])
                    variant = metrics([r for r in group if r["symbol"] == symbol])
                    improved += variant["wins"] * base["n"] > base["wins"] * variant["n"]
                yield dict(strategy=strategy, period=period, trigger=trigger, **metrics(group),
                           better_pairs=improved, be=len(be), paired=len(paired),
                           lost_wins=sum(r["net"] > 0 for r in paired),
                           smaller_losses=sum(key(r) in baseline and
                                              baseline[key(r)]["net"] < r["net"] for r in be),
                           new_entries=sum(key(r) not in baseline for r in group))


def main():
    spec = json.loads(SPEC.read_text(encoding="utf8"))
    symbols, triggers = spec["symbols"], [0.0, *spec["search_space"]]
    repo = HistoryRepository(spec["history_directory"])
    OUT.mkdir(parents=True, exist_ok=True)
    rows, manifest = [], {}
    for name in ("study_lab_be", "study_patrick_be", "lab_yosuga", "lab_patrick",
                 "backtest_patrick_h4_7d", "backtest_patrick_vp_jst"):
        manifest[name] = sha256(Path(__file__).with_name(name + ".py").read_bytes()).hexdigest()
    for symbol in symbols:
        path = repo.root / symbol / "Bars.dat"
        stat = path.stat()
        manifest[symbol] = dict(bytes=stat.st_size, modified=stat.st_mtime_ns,
                                spread=repo.metadata(symbol).spread_price)
        rows.extend(run_pair(repo, symbol, triggers))
        assert stat.st_mtime_ns == path.stat().st_mtime_ns
        print(symbol, len(rows), flush=True)
    manifest["time"] = datetime.now(timezone.utc).isoformat()
    (OUT / "inputs.json").write_text(json.dumps(manifest, indent=2), encoding="utf8")
    with (OUT / "trades.csv").open("w", newline="", encoding="utf8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    results = list(summarize(rows, symbols, triggers))
    (OUT / "summary.json").write_text(json.dumps(results, indent=2), encoding="utf8")
    print("RESULT_JSON", OUT / "summary.json")


if __name__ == "__main__":
    main()
