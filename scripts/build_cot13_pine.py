"""Generate a self-contained COT history block and check every frozen signal."""

from pathlib import Path

import numpy as np
import pandas as pd

# CFTC Legacy Futures Only, mean of the four currencies' noncommercial
# (long - short) / open interest. Reference signals are for verification only.
# https://www.cftc.gov/MarketReports/CommitmentsofTraders/HistoricalCompressed/index.htm
SOURCE = Path(__file__).with_name("cot13_weekly.csv")

TARGET = Path(__file__).parent / "tradingview" / "cot13.pine"
START = "// BEGIN CFTC"
END = "// END CFTC"


def build():
    weekly = pd.read_csv(SOURCE, parse_dates=["report_week_end"])
    values = weekly.set_index("report_week_end")["mean_share"]
    assert values.index.equals(pd.date_range("2000-01-07", "2026-09-04", freq="W-FRI"))
    strings = ["x" if pd.isna(v) else str(round(v * 10**10)) for v in values]
    numbers = np.array([np.nan if x == "x" else int(x) / 1e10 for x in strings])
    expected = weekly.dropna(subset=["direction"])
    assert len(expected) == 1218
    count = 0
    for r in expected.itertuples():
        k = values.index.get_loc(pd.Timestamp(r.report_week_end))
        changes = numbers[k - 52 : k] - numbers[k - 65 : k - 13]
        changes = changes[np.isfinite(changes)]
        z = np.nan
        if len(changes) >= 40 and np.std(changes) > 0:
            z = (numbers[k] - numbers[k - 13] - changes.mean()) / changes.std(ddof=1)
        assert np.isclose(z, r.z, atol=1e-7, equal_nan=True)
        blocked = any(
            a <= r.decision_utc[:10] <= b
            for a, b in (
                ("2013-10-01", "2013-11-15"),
                ("2018-12-22", "2019-03-31"),
                ("2023-01-31", "2023-03-31"),
                ("2025-09-30", "2026-01-31"),
            )
        )
        assert (-int(np.sign(z)) if abs(z) >= 1 and not blocked else 0) == r.direction
        count += int(r.direction != 0)
    assert count == 470
    chunks = [",".join(strings[i : i + 120]) for i in range(0, len(strings), 120)]
    code = (
        "var array<string> snapshot = str.split("
        + " +\n    ".join(
            '"' + x + (',"' if i < len(chunks) - 1 else '"')
            for i, x in enumerate(chunks)
        )
        + ', ",")'
    )
    src = TARGET.read_text(encoding="utf8")
    TARGET.write_text(
        src.split(START)[0] + START + "\n" + code + "\n" + END + src.split(END)[1],
        encoding="utf8",
    )
    print(TARGET, len(expected), count)


if __name__ == "__main__":
    build()
