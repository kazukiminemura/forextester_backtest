"""Guard the no-time exit policy and the fixed-width FT records used in Pine."""

import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from compare_jpy_refactor import unpack  # noqa: E402
from validate_jpy_no_time import no_time  # noqa: E402


def replay_gbp(extra_minutes, last_bar):
    # Friday supplement, flat quotes, minimum width of 50 ticks.
    day = 20000
    start = day * 86400 + 55 * 60
    offsets = np.array([-30, -1, 0, 30, *extra_minutes])
    times = start + 60 * offsets
    prices = np.full((len(times), 4), 150000, dtype=np.int64)
    prices[-1] = last_bar
    rows, active, _ = no_time(
        times, prices, np.array([day, day + 1]), np.array([4, 5]),
        np.array([False, False]), True, 10,
    )
    return start, rows, active


def test_open_position_survives_former_deadline_and_end_of_data():
    _, rows, active = replay_gbp([31], [150000] * 4)
    assert active and len(rows) == 0


def test_tp_during_next_morning_sampling():
    start, rows, active = replay_gbp([1440 - 30], [150000, 150000, 149880, 149900])
    assert not active and len(rows) == 1
    assert tuple(rows[0, 7:10]) == (start + 1410 * 60, 149900, 1)


def test_stop_gap_before_next_sampling_window():
    start, rows, active = replay_gbp([1000], [150100] * 4)
    assert not active and len(rows) == 1
    assert tuple(rows[0, 7:10]) == (start + 1000 * 60, 150110, 2)


def test_pine_has_no_expiry_and_archives_only_price_exits():
    pine = (ROOT / "scripts/tradingview/jpy_three_auto_15m_1h.pine").read_text(encoding="utf8")
    for token in ('"TIME"', "deadline", "limitTime", "holdMinutes", "決済データ欠損"):
        assert token not in pine
    assert "and na(active) and na(ftExit)" in pine
    assert "visibleThrough>=ftExit" in pine
    for pair in ("USDJPY", "EURJPY", "GBPJPY"):
        blocks = re.findall(r'load' + pair + r'\d+\(\) =>\s+loadRows\("([^"]+)"\)', pine)
        assert blocks
        previous_exit = -1
        for block in blocks:
            assert len(block) % 26 == 0
            for i in range(0, len(block), 26):
                row = block[i:i + 26]
                at = int(row[:4]) * 86400
                entry = at + unpack(row, 4, 1)
                exit_at = at + unpack(row, 18, 4)
                assert previous_exit < entry <= exit_at
                assert row[25] in "123"
                lock = unpack(row, 11, 4)
                if lock:
                    assert entry <= at + lock - 1 <= exit_at
                    assert row[25] != "2"
                else:
                    assert row[25] != "3"
                previous_exit = exit_at
