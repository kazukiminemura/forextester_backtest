"""Frozen six-filter evaluation for the Patrick VP Lab strategy."""

from hashlib import file_digest
import json
from pathlib import Path

import numpy as np

import backtest_patrick_h4_7d as original
from patrick_vp_quality import replay

ROOT = Path(__file__).resolve().parents[1]
EXP = "patrick_vp_quality_20261213"
OUT = ROOT / "agent_runs" / EXP
SPEC = ROOT / "docs/quant_organization/experiments" / EXP / "protocol.json"


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def save(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2, allow_nan=False), encoding="utf8")


def metrics(rows):
    pips, r = rows[:, 9], rows[:, 7]
    curve = np.r_[0, r.cumsum()]

    def pf(x):
        losses = -x[x < 0].sum()
        return float(x[x > 0].sum() / losses) if losses else None

    return dict(n=len(pips), wins=int((pips > 0).sum()),
                rate=float(100 * (pips > 0).mean()) if len(pips) else 0,
                pf=pf(pips), pf_r=pf(r), mean=float(pips.mean()) if len(pips) else 0,
                total=float(pips.sum()), dd_r=float((np.maximum.accumulate(curve) - curve).max()))


def aggregate(books, base):
    stats = {s: metrics(rows) for s, rows in books.items()}
    pooled = metrics(np.concatenate(list(books.values())))
    del pooled["dd_r"]
    return dict(**pooled, pairs=stats,
                better=sum(v["rate"] > metrics(base[s])["rate"] for s, v in stats.items()),
                positive=sum(v["mean"] > 0 for v in stats.values()),
                worst_dd=max(v["dd_r"] for v in stats.values()))


def evaluate(repo, symbols, years, modes):
    first, last = years
    stamp = original.base.stamp
    begin, end = stamp(f"{first}-01-01"), stamp(f"{last+1}-01-01")
    books = {(cost, m): {} for cost in ("normal", "stress") for m in modes}
    for symbol in symbols:
        t, x, v = original.base.load_minutes(repo, symbol, stamp("2009-10-01"), end)
        setups, profiles, week, ready, _ = original.features(t, x, v)
        pip = .01 if symbol.endswith("JPY") else .0001
        # All active setups expire within seven days. Retain a second week
        # for pre-entry context and compare with the full original replay.
        left = t.searchsorted(begin - 2 * original.WEEK)
        for stress, cost in enumerate(("normal", "stress")):
            args = (setups, profiles, week, ready, begin, end, pip, bool(stress))
            expected, counts = original.replay(t, x, *args)
            for mode in modes:
                rows, stats = replay(t[left:], x[left:], *args, mode)
                if mode == 0:
                    np.testing.assert_array_equal(rows, expected)
                    np.testing.assert_array_equal(stats, counts)
                assert np.isfinite(rows).all()
                assert np.all((rows[:, 0] >= begin) & (rows[:, 1] <= end))
                books[cost, mode][symbol] = rows.copy()
                np.save(OUT / f"{first}_{cost}_{mode}_{symbol}.npy", rows)
        print(first, symbol, flush=True)
    results = {}
    for mode in modes:
        results[mode] = {cost: aggregate(books[cost, mode], books[cost, 0])
                         for cost in ("normal", "stress")}
        s, b = results[mode]["normal"], results[0]["normal"]
        results[mode]["rate_pass"] = bool(
            s["n"] >= 600 and s["better"] >= 10 and s["rate"] >= b["rate"] + 5)
        results[mode]["profit_pass"] = bool(
            s["pf"] >= 1.05 and s["mean"] > 0 and s["pf_r"] >= 1 and s["positive"] >= 8
            and s["worst_dd"] <= b["worst_dd"] and results[mode]["stress"]["pf"] >= 1)
    return results


def select(results):
    base = results[0]["normal"]

    def rank(mode):
        r = results[mode]["normal"]
        return (r["pf"] >= base["pf"] and r["mean"] >= base["mean"],
                r["pf"], r["mean"], r["rate"], -mode)

    return max((m for m in results if results[m]["rate_pass"]), key=rank, default=None)


def main():
    spec = json.loads(SPEC.read_text(encoding="utf8"))
    repo = original.base.HistoryRepository(spec["history_directory"])
    OUT.mkdir(parents=True, exist_ok=True)
    sources = [SPEC, Path(__file__), Path(original.__file__), Path(original.base.__file__),
               Path(__file__).with_name("patrick_vp_quality.py")]
    data = {s: repo.root / s / "Bars.dat" for s in spec["symbols"]}
    modified = {s: path.stat().st_mtime_ns for s, path in data.items()}
    manifest = {p.name: digest(p) for p in sources}
    manifest["history"] = {s: digest(p) for s, p in data.items()}
    save("manifest.json", manifest)
    modes = list(range(spec["candidate_budget"] + 1))
    for phase, years in spec["periods"].items():
        results = evaluate(repo, spec["symbols"], years, modes)
        save(phase + ".json", results)
        if phase == "training":
            choice = select(results)
            save("selection.json", dict(mode=choice, training=digest(OUT / "training.json")))
            print("LOCKED", choice, flush=True)
            if choice is None:
                break
            modes = [0, choice]
    assert all(modified[s] == p.stat().st_mtime_ns for s, p in data.items())
    assert all(manifest[p.name] == digest(p) for p in sources)
    print("RESULT_JSON", OUT)


if __name__ == "__main__":
    main()
