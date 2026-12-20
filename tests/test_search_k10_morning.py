"""Selection, period isolation, causal price filters and cost accounting."""

from pathlib import Path
import sys

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import search_k10_morning as study  # noqa: E402
from test_k10_morning import sample  # noqa: E402

filters, scores = study.filters, study.scores


def test_frozen_grid_and_fixed_comparisons():
    spec, _ = study.load_spec()
    grid = filters.grid(spec)
    assert len(grid) == 1080
    assert sum(r.exit == "native" for r in grid.values()) == 540
    assert len(spec["search_space"]["fixed_controls"]) == 10


@pytest.mark.parametrize("side", [1, -1])
def test_direction_at_open_is_independent_of_fill_high_low_and_close(side):
    times, prices, features = sample(side)
    prices[-1, 1:3] = [300.0, 1.0]
    book = study.engine.build_events(times, prices, features, "EURUSD", False, 0, 2**62)
    before = filters.factors_at_open(book["events"], times, prices)
    prices[15:, 1:] = 999.0
    after = filters.factors_at_open(book["events"], times, prices)
    assert before["steps"][0]
    for gate in before:
        np.testing.assert_array_equal(before[gate], after[gate])


@pytest.mark.parametrize("side", [1, -1])
def test_reversal_complete_missing_and_boundary(side):
    times = np.arange(226) * 60
    prices = np.full((226, 4), 100.0)
    prices[:75, 3] -= side
    prices[75:225, 3] += side
    prices[225] = -1e6

    def signal(removed, strict):
        keep = ~np.isin(np.arange(226), removed)
        return filters.reversal(
            times[keep], prices[keep], times[-1:], np.array([side]), 75, strict
        )[0]

    assert signal([], True)
    assert not signal([1], True)
    assert signal(np.arange(20, 35), False)
    assert not signal(np.arange(20, 36), False)
    assert not signal(np.arange(5), False)
    assert not signal(np.arange(70, 75), False)
    prices[74, 3] = 100.0
    assert not signal([], True)


def test_filter_limits_are_inclusive_and_do_not_mutate_gate():
    rule = filters.Rule("native", 35, 70, 10, "all", "simple")
    features = dict(
        original_rr=np.array([0.35, 0.7, 0.7001, 0.32, 0.5]),
        risk_cost=np.array([10.0, 10.0, 22.0, 22.0, 9.0]),
        all=np.ones(5, bool),
    )
    np.testing.assert_array_equal(
        rule.mask(features), [True, True, False, False, False]
    )
    assert features["all"].all()


def test_maturity_filter_cost_increment_and_simultaneous_exits():
    rows = np.zeros((4, 17))
    rows[:, 0] = [1, 2, 2, 3]
    rows[:, 1] = [2, 3, 3, 4]
    rows[:, 3:6] = [100, 99, 101]
    rows[:, 7] = [0.0, -1, 0.7, 0.5]
    rows[:, 16] = 0.1
    initial = rows.copy()
    books = {"USDJPY": rows}
    rank = scores.stats(books, 0, 4, ranked=True)
    assert (rank["n"], rank["wins"], rank["flat"]) == (3, 1, 1)
    assert rank["dd_r"] == pytest.approx(0.3)
    pooled = scores.stats(books, 0, 4)
    assert (pooled["n"], pooled["wins"]) == (4, 2)
    more_cost = scores.stats(books, 0, 4, plus=True)
    assert more_cost["net_r"] == pytest.approx(pooled["net_r"] - 0.4)
    np.testing.assert_array_equal(initial, rows)
    empty = scores.stats(books, 10, 11)
    assert empty["rate"] is None and empty["dd_r"] == 0


def test_shortlist_and_representatives_never_select_small_samples():
    def result(n=50, rate=70, pf=1.1):
        return dict(n=n, active=5, rate=rate, pf_r=pf, mean_r=pf - 1, low95=rate - 15)

    train = {
        "too_few": result(30, 100, 3),
        "target": result(),
        "loss": result(101, 70, 0.8),
        "more": result(110, 75),
    }
    valid = dict(train, more=result(90, 74))
    rules = {k: filters.Rule("native", 0, 0, 10, "all", "simple") for k in train}
    assert scores.shortlist(rules, train, []) == ["loss", "more", "target"]
    result = scores.representatives(rules, train, valid)
    assert result["native_near"] == "target"
    assert result["native_broad"] == "more"
    assert "too_few" not in result.values()


def test_robustness_requires_every_cell_and_the_transfer():
    rows = [
        dict(
            group="FX8",
            period=p,
            cost=c,
            n=50,
            rate=67,
            pf_r=1.1,
            mean_r=0.01,
            dd_r=15,
            positive=5,
        )
        for p in ("train", "validation", "final")
        for c in ("normal", "stress", "plus1")
    ]
    rows.append(dict(group="FX9", period="all", cost="normal", net_r=1.0))
    assert scores.verdict(rows) == []
    rows[1]["n"] = 19
    rows[-1]["net_r"] = 0
    assert scores.verdict(rows) == ["train.stress_n", "transfer"]
