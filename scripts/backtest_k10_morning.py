"""Replay one Patrick K10 rule without repeating the parameter search.

python scripts/backtest_k10_morning.py --rule original
python scripts/backtest_k10_morning.py --rule 65 --csv k10_65.csv
python scripts/backtest_k10_morning.py --rule 75 --symbol USDJPY --cost stress
"""

import argparse
import csv
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import sys

import search_k10_morning as study

RULES = {
    "original": "native_0_0_10_all",
    "65": "native_0_65_10_all",
    "75": "native_0_75_10_all",
    "rr1": "rr1_0_0_10_all",
}
JST = timezone(timedelta(hours=9))
REASONS = {1: "期限", 2: "始値SL", 3: "始値TP", 4: "SL", 5: "同一分SL優先", 6: "TP"}
PERIODS = {
    "train": "2017-19",
    "validation": "2020-22",
    "final": "2023-25",
    "all": "2017-25",
    "extra": "2026追加",
}


def jst(t):
    return datetime.fromtimestamp(t, JST).strftime("%Y-%m-%d %H:%M")


def export(path, books):
    """Human-readable JST ledger. Price rounding has no effect on simulated trades."""
    ordered = sorted(
        ((symbol, row) for symbol, rows in books.items() for row in rows),
        key=lambda item: (item[1][0], item[0]),
    )
    with path.open("x", newline="", encoding="utf-8-sig") as target:
        writer = csv.writer(target)
        writer.writerow(
            "集計期間 銘柄 方向 約定JST Entry TP SL 利確幅÷損切り幅 決済JST 決済価格 理由 費用後R 判定".split()
        )
        for symbol, row in ordered:
            entry, stop, tp = row[3:6]
            digits = 3 if symbol.endswith("JPY") or symbol == "XAUUSD" else 5
            writer.writerow(
                [
                    "2017-25" if row[0] < study.SPLITS["all"][1] else "2026追加",
                    symbol,
                    "BUY" if row[2] == 1 else "SELL",
                    jst(row[0]),
                    f"{entry:.{digits}f}",
                    f"{tp:.{digits}f}",
                    f"{stop:.{digits}f}",
                    f"{abs((tp - entry) / (entry - stop)):.6f}",
                    jst(row[1]),
                    f"{row[6]:.{digits}f}",
                    REASONS[int(row[15])],
                    f"{row[7]:.8f}",
                    "勝" if row[7] > 0 else "負" if row[7] < 0 else "引分",
                ]
            )


def print_summary(books):
    print("期間       勝数/件数   勝率      PF     合計R    最大DD(R)")
    for label, period in PERIODS.items():
        result = study.scores.stats(books, *study.SPLITS[label])
        pf = result["pf_r"]
        wins = f"{result['wins']}/{result['n']}"
        pf_text = f"{pf:.3f}" if pf is not None else "-"
        rate = f"{result['rate']:.2f}%" if result["n"] else "-"
        print(
            f"{period:<9} {wins:>9} {rate:>8} {pf_text:>7} "
            f"{result['net_r']:>8.2f} {result['dd_r']:>9.2f}"
        )


def main():
    spec, _ = study.load_spec()
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--rule",
        choices=RULES,
        default="original",
        help="65/75 screen the initial target distance without moving the TP or SL.",
    )
    parser.add_argument("--cost", choices=["normal", "stress"], default="normal")
    parser.add_argument("--symbol", choices=["FX8", *spec["symbols"]], default="FX8")
    parser.add_argument(
        "--csv", type=Path, help="New UTF-8 trade ledger with model JST timestamps"
    )
    args = parser.parse_args()
    if args.csv and args.csv.exists():
        parser.error(f"Choose a new file. {args.csv} already exists.")
    symbols = spec["symbols"][:-1] if args.symbol == "FX8" else [args.symbol]
    name = RULES[args.rule]
    rules = study.filters.grid(spec)
    records = study.simulate(
        study.base.HistoryRepository(spec["history_directory"]),
        symbols,
        json.loads(study.INPUTS.read_text(encoding="utf8")),
        {name: rules[name]},
        "report",
        {"report": {}},
    )
    books = records[name, args.cost]
    print(f"K10 {args.rule} | {args.cost} | {args.symbol} | 保存時刻をUTCと仮定")
    print_summary(books)
    print("2026年追加分はUTC約定日で8月27日まで。金はFX8に含みません。")
    if args.csv:
        export(args.csv, books)
        print(args.csv)


if __name__ == "__main__":
    if not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8")
    main()
