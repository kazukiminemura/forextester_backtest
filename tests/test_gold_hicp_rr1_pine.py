"""Static checks for the research strategy, without local Forex Tester files."""

import hashlib
import re
from pathlib import Path

source = (
    Path(__file__).resolve().parents[1]
    / "scripts/tradingview/research/gold_hicp_rr1.pine"
).read_text(encoding="utf-8")


def test_calendar_matches_reviewed_release_times():
    embedded = re.search(r'const string CALENDAR = "([0-9,]+)"', source)[1]
    times = list(map(int, embedded.split(",")))
    assert times == sorted(set(times))
    assert len(times) == 156
    assert f"SCHEDULED_START = {times[144] * 1000}" in source
    assert (
        hashlib.sha256(embedded.encode()).hexdigest()
        == "a016f689d0a17932f73ed035d5d063946c1050ee2490ee62d084d89ebaf5bf73"
    )


def test_signal_and_full_exit_contract():
    assert source.startswith("//@version=6\n")
    assert source.count("strategy.entry(") == 1
    assert source.count("stop = activeStop, limit = activeTP") == 2
    for rule in (
        "2.0 * activeEntry - activeStop",
        "slot - pullbackSlot >= 3",
        "slot <= 18",
        "costRatio > 0.10",
        "jstHour >= 16 and jstHour < 20",
        "not entryCallback and not exitCallback",
        "process_orders_on_close = false",
        "na(processedBar)",
        "barstate.isconfirmed",
        "chart.is_standard",
    ):
        assert rule in source
    assert not re.search(r"request\.|lookahead_on|qty_percent|trail_offset", source)
