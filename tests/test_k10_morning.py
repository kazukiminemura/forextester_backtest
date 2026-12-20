"""Morning event replay preserves selection order and causal fill boundaries."""

from pathlib import Path
import sys

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import k10_morning as engine  # noqa: E402
import backtest_patrick_reverse_cost10_inside_va as va  # noqa: E402


def sample(side=1, symbol="EURUSD"):
    decision = va.base.stamp("2024-01-02T23:00")
    if symbol == "XAUUSD":
        decision += 900
    times = decision + np.arange(17, dtype=np.int64) * 60
    opens = 100. + side * np.minimum(np.arange(17), 15) * 2 / 15
    prices = np.column_stack((opens, opens + .1, opens - .1, opens))
    prices[16, 1 if side == 1 else 2] = 108. if side == 1 else 92.
    setups = np.array([[decision - 60, decision - 86400, decision - 60,
                        -side, 4., 96., 104., 90. if side == 1 else 110.]])
    week = ((decision // 86400 + 3) // 7 * 7 - 3) * 86400
    profiles = np.array([[105., 95.]] * 3)
    if symbol == "XAUUSD":
        prices *= 2
        setups[:, 4:] *= 2
        profiles *= 2
    features = (setups, profiles, week - 2 * 604800, 0, {})
    return times, prices, features


def decision_mask(times, symbol):
    local = times + 9 * 3600
    offset = 8 * 3600 + (900 if symbol == "XAUUSD" else 0)
    return ((local // va.DAY + 3) % 7 < 5) & (local % va.DAY == offset)


def reference_replay(times, prices, features, symbol, stress, begin, end):
    gold = symbol == "XAUUSD"
    unit = 0.20 if gold else (0.01 if symbol.endswith("JPY") else 0.0001)
    spread = 0.752 if stress else 0.376
    setups, profiles, week, ready, _ = features
    rows, stats = va.replay(
        times,
        prices,
        setups,
        profiles,
        week,
        ready,
        begin,
        end,
        unit,
        stress,
        np.ones(len(times), np.bool_),
        reverse=True,
        min_risk_cost=10.0,
        inside_va=True,
        session_decisions=decision_mask(times, symbol),
        fill_filter=7,
        spread_by_session=(spread, spread) if gold else None,
    )
    if stats[0] != stats[1] or stats[2] or not np.isfinite(rows).all():
        raise ValueError(f"{symbol}: incomplete replay {stats}")
    return rows


def build(times, prices, features, symbol="EURUSD", stress=False):
    return engine.build_events(times, prices, features, symbol, stress, 0, 2**62)


@pytest.mark.parametrize("symbol", ["EURUSD", "USDJPY", "XAUUSD"])
@pytest.mark.parametrize("side", [1, -1])
@pytest.mark.parametrize("stress", [False, True])
def test_original_all_17_columns_match_minute_reference(symbol, side, stress):
    times, prices, features = sample(side, symbol)
    prices[-1, 1:3] = [300., 1.]
    book = build(times, prices, features, symbol, stress)
    rows, indices = engine.select_events(book)
    expected = reference_replay(times, prices, features, symbol, stress, 0, 2**62)
    np.testing.assert_array_equal(rows, expected)
    assert len(indices) == 1
    rr, _ = engine.select_events(book, rr1=True)
    assert rr[0, 5] == rr[0, 3] + side * abs(rr[0, 3] - rr[0, 4])
    assert rows[0, 5] != rr[0, 5]


@pytest.mark.parametrize("alteration", ["missing", "touch", "adverse", "opposed"])
def test_invalid_pending_orders_stay_in_event_table(alteration):
    times, prices, features = sample()
    prices[-1, 1:3] = [300., 1.]
    if alteration == "missing":
        keep = np.arange(len(times)) != 7
        times, prices = times[keep], prices[keep]
    elif alteration == "touch":
        prices[7, 2] = 89.
    elif alteration == "adverse":
        prices[7, 2] = 98.
    else:
        prices[15] = [99., 100., 98., 99.]
    book = build(times, prices, features)
    assert len(book["events"]) == 1
    assert book["events"][0, engine.COL["valid"]] == 0
    assert engine.select_events(book)[0].shape == (0, 17)
    np.testing.assert_array_equal(engine.select_events(book)[0], reference_replay(times, prices, features, "EURUSD", False, 0, 2**62))


def synthetic_book():
    # Day 1 has two candidates. A rejected first candidate cannot fall back.
    e = np.zeros((5, len(engine.COLUMNS)))
    e[:, 0] = [100., 100., 200., 200., 300.]
    e[:, 1] = e[:, 0] + 15
    e[:, 2] = [1, 0, 1, 0, 0]
    e[:, 19] = 1
    rows = np.zeros((5, 17))
    rows[:, 0] = e[:, 1]
    rows[:, 1] = [250, 130, 230, 250, 330]
    rows[:, 7] = [.5, 1., -.5, -1., 1.]
    rows[:, 10] = 100.
    rows[:, 11] = rows[:, 7]
    rows[:, 12] = 100. + rows[:, 7]
    return dict(events=e, original=rows, rr1=rows.copy(), columns=engine.COLUMNS, setup_count=2)


def test_mask_rejection_blocks_fallback_and_used_state_changes_later_selection():
    book = synthetic_book()
    _, original = engine.select_events(book)
    np.testing.assert_array_equal(original, [0, 4])
    mask = np.ones(5, dtype=bool)
    mask[0] = False
    rows, indices = engine.select_events(book, mask)
    np.testing.assert_array_equal(indices, [2, 4])
    assert rows[1, 10] == 99.5
    assert rows[1, 11] == .995
    assert rows[1, 12] == 100.495


def test_invalid_fill_blocks_fallback_but_does_not_consume_setup():
    book = synthetic_book()
    book["events"][0, 19] = 0
    np.testing.assert_array_equal(engine.select_events(book)[1], [2, 4])


def test_rr1_replays_its_own_holding_state():
    book = synthetic_book()
    book["rr1"][0, 1] = 150
    np.testing.assert_array_equal(engine.select_events(book, rr1=True)[1], [0, 3])


def test_exit_at_decision_open_releases_position():
    book = synthetic_book()
    book["original"][0, 1] = 200
    np.testing.assert_array_equal(engine.select_events(book)[1], [0, 3])
    book["original"][0, 1] = 201
    np.testing.assert_array_equal(engine.select_events(book)[1], [0, 4])


def test_fill_open_precedes_fill_minute_extremes():
    times, prices, features = sample()
    prices[15, 1:3] = [300., 1.]
    book = build(times, prices, features)
    rows, _ = engine.select_events(book)
    assert len(rows) == 1
    assert rows[0, 15] == 5
    assert rows[0, 1] == times[15] + 60
    np.testing.assert_array_equal(rows, reference_replay(times, prices, features, "EURUSD", False, 0, 2**62))


def test_insufficient_tail_is_explicit_error():
    times, prices, features = sample()
    with pytest.raises(ValueError, match="Insufficient exit tail"):
        build(times[:16], prices[:16], features)


def test_mask_shape_and_dtype_are_checked():
    book = synthetic_book()
    for mask in (np.ones(5), np.ones(4, dtype=bool)):
        with pytest.raises(ValueError, match="boolean vector"):
            engine.select_events(book, mask)
