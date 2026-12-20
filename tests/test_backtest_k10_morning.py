"""User-facing exports use JST and keep unrounded numbers in the research ledger."""

import csv
from pathlib import Path
import sys

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import backtest_k10_morning as replay  # noqa: E402


def test_public_rule_names_exist_in_the_frozen_grid():
    spec, _ = replay.study.load_spec()
    controls = spec["search_space"]["fixed_controls"]
    assert set(replay.RULES.values()) <= set(controls)


def test_export_sorted_jst_precision_and_exclusive_create(tmp_path):
    start = replay.study.base.stamp("2025-12-29T23:15")
    row = np.zeros((1, 17))
    row[0, :8] = [start, start + 60, 1, 101.0, 100.0, 101.523475, 101.523475, 0.51]
    row[0, 15] = 6
    later = row.copy()
    later[0, :2] += 7 * 86400
    later[0, 7] = -0.5
    later[0, 15] = 1
    path = tmp_path / "jst.csv"
    replay.export(path, {"EURUSD": later, "USDJPY": row})
    with path.open(encoding="utf-8-sig", newline="") as stream:
        a, b = list(csv.DictReader(stream))
    assert a["約定JST"] == "2025-12-30 08:15"
    assert a["集計期間"] == "2017-25" and b["集計期間"] == "2026追加"
    assert (a["TP"], a["理由"], a["判定"]) == ("101.523", "TP", "勝")
    assert (b["Entry"], b["理由"], b["判定"]) == ("101.00000", "期限", "負")
    assert row[0, 5] == 101.523475
    with pytest.raises(FileExistsError):
        replay.export(path, {"EURUSD": later})


def test_no_trades_is_reported_as_zero_count_not_zero_percent(capsys):
    replay.print_summary({"EURUSD": np.empty((0, 17))})
    text = capsys.readouterr().out
    assert text.count("0/0") == 5 and "%" not in text
