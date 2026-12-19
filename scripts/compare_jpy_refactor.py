"""Compare the pasted and refactored JPY indicator's complete FT archive."""

import csv
import hashlib
import subprocess
import json
import re
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path

import numpy as np
from numba import njit

ROOT = Path(__file__).resolve().parents[1]
OLD = "af51e84a98b42533b46fc3b91ba84e1b3d30a9e0"
NEW = ROOT / 'scripts/tradingview/jpy_three_auto_15m_1h.pine'
OUT = ROOT / 'docs/quant_organization/experiments/refactor_parity_20261219'
DIGITS = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
BASE = 1262307300


def unpack(row, start, width):
    value = 0
    for char in row[start:start + width]:
        value = value * 62 + DIGITS.index(char)
    return value


def decode(source, symbol):
    rows = []
    for match in re.finditer(r'load' + symbol + r'\d+\(\) =>\s+loadRows\("([^"]+)"\)', source):
        block = match[1]
        assert len(block) % 22 == 0
        for offset in range(0, len(block), 22):
            row = block[offset:offset + 22]
            anchor = BASE + int(row[:4]) * 86400
            entry = unpack(row, 5, 4)
            width = unpack(row, 9, 2)
            lock = unpack(row, 11, 2)
            stop_width = (3 * width + 1) // 2 if symbol == 'GBPJPY' else 3 * width
            rows.append(dict(
                day=anchor, entry_time=anchor + unpack(row, 4, 1), entry=entry,
                width=width, target=entry - 2 * width, stop=entry + stop_width,
                lock_time=anchor + lock - 1 if lock else None,
                lock_price=entry + unpack(row, 13, 3) - 10000 if lock else None,
                exit_time=anchor + unpack(row, 16, 2),
                exit=entry + unpack(row, 18, 3) - 10000,
                reason=['TIME', 'TP', 'SL', 'TRAIL'][unpack(row, 21, 1)],
            ))
    assert len(rows) == len({r['day'] for r in rows})
    return rows


def summary(rows):
    pnl = [(r['entry'] - r['exit']) / 10 for r in rows]
    gain = sum(max(p, 0) for p in pnl)
    loss = -sum(min(p, 0) for p in pnl)
    equity = peak = dd = 0
    for value in pnl:
        equity += value
        peak = max(peak, equity)
        dd = max(dd, peak - equity)
    return dict(
        trades=len(rows), wins=sum(p > 0 for p in pnl),
        win_rate=sum(p > 0 for p in pnl) / len(rows),
        pf=gain / loss, net_pips=sum(pnl), mean_pips=sum(pnl) / len(rows),
        max_dd_pips=dd,
        first=datetime.fromtimestamp(rows[0]['entry_time'], UTC).isoformat(),
        last=datetime.fromtimestamp(rows[-1]['exit_time'], UTC).isoformat(),
    )


@njit
def old_width(gb, first_seen, at, first_open, highs, lows, closes, ranges,
              spread, dow, regular, supplement):
    eligible = False
    w = np.nan
    if 0 <= dow <= 4:
        if gb and first_seen == at - 30 * 60:
            w = max(50, np.nanmax(highs) - np.nanmin(lows))
            enough = False
            if len(ranges) >= 20:
                sorted_ranges = np.sort(ranges)
                pos = (len(sorted_ranges) - 1) * 0.25
                p = int(pos)
                enough = w >= sorted_ranges[p] + (pos - p) * (sorted_ranges[p + 1] - sorted_ranges[p])
            eligible = spread * 4 <= w and ((regular and enough) or supplement)
            ranges = np.append(ranges, w)[-60:]
        elif not gb and (regular or supplement):
            tr = 0.0
            travel = abs(first_open - closes[0])
            for j in range(1, 16):
                prev = closes[j - 1]
                travel += abs(closes[j] - prev)
                if j >= 2:
                    tr += np.maximum(highs[j], prev) - np.minimum(lows[j], prev)
            raw_width = (3 * tr + 14) / 28
            w = max(10, int(raw_width)) if np.isfinite(raw_width) else np.nan
            eligible = travel > 0 and np.isfinite(w) and spread < 3 * w
    return w if eligible else np.nan, ranges


@njit
def new_width(gb, first_seen, at, first_open, highs, lows, closes, ranges,
              spread, dow, regular, supplement):
    w = np.nan
    if 0 <= dow <= 4:
        if gb and first_seen == at - 30 * 60:
            width = max(50, np.nanmax(highs) - np.nanmin(lows))
            enough = False
            if len(ranges) >= 20:
                sorted_ranges = np.sort(ranges)
                pos = (len(sorted_ranges) - 1) * 0.25
                p = int(pos)
                enough = width >= sorted_ranges[p] + (pos - p) * (sorted_ranges[p + 1] - sorted_ranges[p])
            eligible = spread * 4 <= width and ((regular and enough) or supplement)
            ranges = np.append(ranges, width)[-60:]
            w = width if eligible else np.nan
        elif not gb and (regular or supplement):
            tr = 0.0
            travel = abs(first_open - closes[0])
            for j in range(1, 16):
                prev = closes[j - 1]
                travel += abs(closes[j] - prev)
                if j >= 2:
                    tr += np.maximum(highs[j], prev) - np.minimum(lows[j], prev)
            raw_width = (3 * tr + 14) / 28
            width = max(10, int(raw_width)) if np.isfinite(raw_width) else np.nan
            w = width if travel > 0 and np.isfinite(width) and spread < 3 * width else np.nan
    return w, ranges


@njit
def replay(times, prices, days, weekday, regular_day, gb, spread, revised):
    """Replay useFT=false with the unchanged O-H-L-C path and integer prices."""
    highs = np.full(16, np.nan)
    lows = np.full(16, np.nan)
    closes = np.full(16, np.nan)
    ranges = np.empty(0)
    sample = last_minute = first_seen = first_open = -1
    traded_week = -1
    active = False
    deadline = entry_at = entry = target = stop = width = 0
    lock_at = lock_price = -1
    records = np.empty((len(days), 11))
    n = 0
    di = 0
    for i in range(len(times)):
        t = times[i]
        day = (t + 9 * 3600) // 86400
        while days[di] < day:
            di += 1
        m = (t + 9 * 3600) % 86400 // 60
        if active and t > deadline:
            records[n] = (entry_at, entry, target, width, stop, lock_at, lock_price, deadline, entry, 4, 0)
            n += 1
            active = False
        if m < (565 if gb else 355) or (m > 595 and not active):
            continue
        at = day * 86400 + 595 * 60 - 9 * 3600
        o, h, low, c = prices[i]
        if m < 595:
            if sample != at:
                highs[:] = np.nan
                lows[:] = np.nan
                closes[:] = np.nan
                sample = at
                first_open = o
                first_seen = t
            j = int((m - 355) // 15)
            highs[j] = max(h if np.isnan(highs[j]) else highs[j], h)
            lows[j] = min(low if np.isnan(lows[j]) else lows[j], low)
            closes[j] = c
            last_minute = t
            continue
        if m == 595 and sample == at and last_minute == t - 60 and not active:
            dow = weekday[di]
            regular = regular_day[di]
            week = day - dow
            supplement = not regular and dow == 4 and traded_week != week
            if revised:
                w, ranges = new_width(gb, first_seen, at, first_open, highs, lows, closes, ranges, spread, dow, regular, supplement)
            else:
                w, ranges = old_width(gb, first_seen, at, first_open, highs, lows, closes, ranges, spread, dow, regular, supplement)
            if np.isfinite(w):
                width = int(w)
                entry = o
                target = o - 2 * width
                stop = o + ((3 * width + 1) // 2 if gb else 3 * width)
                traded_week = week
                entry_at = t
                lock_at = lock_price = -1
                deadline = at + (30 if gb else 35) * 60
                active = True
        if active:
            o += spread
            h += spread
            low += spread
            c += spread
            reason = -1
            px = o
            trigger = max(11, (width + 2) // 4) if gb else 20
            trail = (3 * width + 2) // 4
            if t >= deadline:
                reason = 0
            elif o >= stop:
                reason = 2 if lock_at == -1 else 3
            elif o <= target:
                reason = 1
                px = target
            else:
                if entry - o >= trigger:
                    new_stop = min(entry - (10 if gb else 15), o + trail)
                    if new_stop < stop:
                        stop = new_stop
                        if lock_at == -1:
                            lock_at, lock_price = t, new_stop
                if h >= stop:
                    reason = 2 if lock_at == -1 else 3
                    px = stop
                elif low <= target:
                    reason = 1
                    px = target
                else:
                    if entry - low >= trigger:
                        new_stop = min(entry - (10 if gb else 15), low + trail)
                        if new_stop < stop:
                            stop = new_stop
                            if lock_at == -1:
                                lock_at, lock_price = t, new_stop
                    if c >= stop:
                        reason = 3
                        px = stop
            if reason >= 0:
                records[n] = (entry_at, entry, target, width, stop, lock_at, lock_price, t, px, reason, entry - px)
                n += 1
                active = False
    return records[:n], active


def replay_pair(symbol):
    path = Path('C:/ForexTester6/data/History') / symbol / 'Bars.dat'
    count = int.from_bytes(path.open('rb').read(4), 'little')
    raw = np.memmap(path, mode='r', offset=4, dtype='<f8', shape=(count, 6))
    times = np.rint((raw[:, 0] - 25569) * 86400).astype(np.int64)
    assert np.all(np.diff(times) > 0) and np.all(times % 60 == 0)
    # Keep every available bar between the pre-session and final exit each day.
    minutes = (times + 9 * 3600) % 86400 // 60
    mask = (minutes >= 355) & (minutes <= 631)
    prices = np.floor(np.asarray(raw[mask][:, [1, 3, 4, 2]]) * 1000 + 0.5).astype(np.int64)
    selected = times[mask]
    days = np.unique((selected + 9 * 3600) // 86400)
    dates = [datetime.fromtimestamp(int(day * 86400), UTC) for day in days]
    weekday = np.array([d.weekday() for d in dates])
    regular = np.array([d.day % 5 == 0 or (d.weekday() == 4 and any((d + timedelta(days=k)).day % 5 == 0 for k in (1, 2))) for d in dates])
    kwargs = dict(times=selected, prices=prices, days=days, weekday=weekday,
                  regular_day=regular, gb=symbol == 'GBPJPY', spread={'USDJPY': 2, 'EURJPY': 5, 'GBPJPY': 10}[symbol])
    before, active_before = replay(**kwargs, revised=False)
    after, active_after = replay(**kwargs, revised=True)
    assert np.array_equal(before, after) and active_before == active_after
    header = 'entry_time,entry,target,width,final_stop,first_lock_time,first_lock_price,exit_time,exit,reason,pnl_ticks'
    np.savetxt(OUT / f'jpy_{symbol}_m1_before.csv', before, delimiter=',', fmt='%.0f', header=header, comments='')
    np.savetxt(OUT / f'jpy_{symbol}_m1_after.csv', after, delimiter=',', fmt='%.0f', header=header, comments='')
    pnl = before[:, -1] / 10
    return dict(source=str(path), sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                m1_rows=count, replay_rows=len(selected),
                first=datetime.fromtimestamp(int(times[0]), UTC).isoformat(),
                last=datetime.fromtimestamp(int(times[-1]), UTC).isoformat(),
                equal=True, different_trades=0, trades=len(before),
                open_at_end=active_before, wins=int(sum(pnl > 0)),
                pf=float(pnl[pnl > 0].sum() / -pnl[pnl < 0].sum()), net_pips=float(pnl.sum()))


def source_checks(old, new):
    """Reject source drift in all shared trade execution and sampling paths."""
    def section(source, first, last):
        return source[source.index(first):source.index(last)].strip()

    for first, end_old, end_new in (
        ('method tighten(', 'var highs=', 'entryDays('),
        ('var highs=', '            int dow=dayofweek(at,TZ)',
         '            [weekday, regular, supplement]'),
        ('                active:=startDeal("TV"', '// Sweeps use', '// Sweeps use'),
    ):
        assert section(old, first, end_old) == section(new, first, end_new)
    assert section(old, 'const string TZ', '// FT archives.') == section(new, 'const string TZ', '// FT archives.')
    expected = (
        '16b9e298bf4fee6189dab53f5347c18584a368ef5cadea3c17648e0193243cd3',
        '59e0f5662db9f58d89cb24ded920eafdb1efc3c14229bac86258e1ead68dc24f',
    )
    assert tuple(hashlib.sha256(text.encode()).hexdigest() for text in (old, new)) == expected
    return dict(shared_sampling_and_execution_equal=True, reviewed_source_hashes_match=True)


def old_source():
    spec = OLD + ":" + NEW.relative_to(ROOT).as_posix()
    return subprocess.check_output(["git", "show", spec], cwd=ROOT).decode("utf8").replace("\r\n", "\n")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    old, new = old_source(), NEW.read_text(encoding='utf8')
    result = dict(sources={key: hashlib.sha256(text.encode()).hexdigest() for key, text in [(OLD, old), ("new", new)]}, source_checks=source_checks(old, new), pairs={})
    for symbol in ('USDJPY', 'EURJPY', 'GBPJPY'):
        before, after = decode(old, symbol), decode(new, symbol)
        assert before and after
        equal = before == after
        pairs = []
        for start, end in ((2010, 2017), (2017, 2020), (2020, 2023), (2023, 2026), (2026, 2027), (2010, 2027)):
            rows = [r for r in before if start <= datetime.fromtimestamp(r['day'], UTC).year < end]
            pairs.append(dict(period=f'{start}-{end-1}', **summary(rows)))
        result['pairs'][symbol] = dict(equal=equal, differing_trades=sum(a != b for a, b in zip(before, after, strict=True)), periods=pairs)
        with (OUT / f'jpy_{symbol}_archive.csv').open('w', newline='', encoding='utf8') as stream:
            writer = csv.DictWriter(stream, fieldnames=list(before[0]) + ['entry_jst', 'exit_jst'])
            writer.writeheader()
            for row in before:
                writer.writerow(dict(row, entry_jst=datetime.fromtimestamp(row['entry_time'], UTC).astimezone(timezone(timedelta(hours=9))).isoformat(), exit_jst=datetime.fromtimestamp(row['exit_time'], UTC).astimezone(timezone(timedelta(hours=9))).isoformat()))
    (OUT / 'jpy_archive_result.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    print(json.dumps(result, indent=2))
    replay_result = {}
    for symbol in ('USDJPY', 'EURJPY', 'GBPJPY'):
        replay_result[symbol] = replay_pair(symbol)
        print(symbol, replay_result[symbol], flush=True)
    (OUT / 'jpy_m1_result.json').write_text(json.dumps(replay_result, indent=2), encoding='utf8')


if __name__ == '__main__':
    main()
