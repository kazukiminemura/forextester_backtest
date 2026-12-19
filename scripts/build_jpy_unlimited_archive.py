"""Extend the frozen JPY archive on FT Ask ticks until its price exits occur."""

import csv
import hashlib
import json
import subprocess
from bisect import bisect_left
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
from numba import njit

from compare_jpy_refactor import BASE, DIGITS, decode, unpack

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'agent_runs/jpy_unlimited'
DOC = ROOT / 'docs/quant_organization/experiments/jpy_no_time_20261219'
DT = np.dtype([('time', '<f8'), ('bid', '<f8'), ('ask', '<f8'), ('volume', '<u4')])
SPEC = dict(source='bb95056:scripts/tradingview/jpy_three_auto_15m_1h.pine',
            scope='Fixed old archive entries and widths, remove scheduled exit only',
            ordering='Ask stop then TP then tighten. Existing position blocks later entries.',
            cost='Actual FT Ask for exit, fixed archived Bid entry. No extra fees.',
            no_tuning=True)


@njit(cache=True)
def replay(data, start, entry, width, gb, deadline):
    stop = entry + ((3 * width + 1) // 2 if gb else 3 * width)
    target = entry - 2 * width
    trigger = max(11, (width + 2) // 4) if gb else 20
    lock = 10 if gb else 15
    trail = (3 * width + 2) // 4
    lock_time = lock_price = 0
    for i in range(start, len(data)):
        t = int(np.rint((data[i]['time'] - 25569) * 86400))
        ask = int(np.rint(data[i]['ask'] * 1000))
        if deadline > 0 and t >= deadline:
            return t, ask, 0, lock_time, lock_price
        if ask >= stop:
            return t, ask, 3 if lock_time else 2, lock_time, lock_price
        if ask <= target:
            return t, target, 1, lock_time, lock_price
        if entry - ask >= trigger:
            new_stop = min(stop, entry - lock, ask + trail)
            if new_stop < stop:
                stop = new_stop
                if not lock_time:
                    lock_time = t
                lock_price = stop
    return -1, -1, -1, lock_time, lock_price


def pack(value, width):
    assert 0 <= value < 62 ** width, (value, width)
    result = ''
    for _ in range(width):
        result = DIGITS[value % 62] + result
        value //= 62
    return result


def encode(row):
    day = row['day']
    record = (f'{(day - BASE) // 86400:04d}' + pack(row['entry_time'] - day, 1)
              + pack(row['entry'], 4) + pack(row['width'], 2)
              + pack(row['lock_time'] - day + 1 if row['lock_time'] else 0, 4)
              + pack(row['lock_price'] - row['entry'] + 10000 if row['lock_time'] else 10000, 3)
              + pack(row['exit_time'] - day, 4)
              + pack(row['exit'] - row['entry'] + 10000, 3)
              + pack(row['result'], 1))
    assert len(record) == 26
    for offset, width, expected in [(4, 1, row['entry_time'] - day), (5, 4, row['entry']),
                                    (9, 2, row['width']), (18, 4, row['exit_time'] - day),
                                    (22, 3, row['exit'] - row['entry'] + 10000), (25, 1, row['result'])]:
        assert unpack(record, offset, width) == expected
    return record


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    DOC.mkdir(parents=True, exist_ok=True)
    (DOC / 'tick_protocol.json').write_text(json.dumps(SPEC, indent=2), encoding='utf8')
    source = subprocess.check_output(['git', 'show', SPEC['source']], cwd=ROOT).decode()
    reports, functions, calls = {}, [], []
    for symbol in ['USDJPY', 'EURJPY', 'GBPJPY']:
        path = Path('C:/ForexTester6/data/History') / symbol / 'ticks.dat'
        slots = (path.stat().st_size - 4) // DT.itemsize
        count = int(np.fromfile(path, dtype='<u4', count=1)[0])
        assert 0 < count <= slots
        data = np.memmap(path, dtype=DT, mode='r', offset=4, shape=(count,))
        trades, mismatches, skipped, pending = [], [], [], []
        used_ticks = hashlib.sha256()
        previous_exit = 0
        rows = decode(source, symbol)
        for row in rows:
            start = bisect_left(data['time'], 25569 + (row['entry_time'] - .00001) / 86400)
            assert start < count
            gb = symbol == 'GBPJPY'
            baseline = replay(data, start, row['entry'], row['width'], gb, row['day'] + (1800 if gb else 2100))
            expected = (row['exit_time'], row['exit'], ['TIME', 'TP', 'SL', 'TRAIL'].index(row['reason']), row['lock_time'] or 0, row['lock_price'] or 0)
            if baseline != expected:
                mismatches.append(dict(day=row['day'], expected=expected, actual=baseline))
            if row['entry_time'] <= previous_exit:
                skipped.append(row['day'])
                continue
            t, px, result, lock_t, lock_px = replay(data, start, row['entry'], row['width'], gb, 0)
            if t < 0:
                pending.append(row['day'])
                previous_exit = 2 ** 62
                continue
            previous_exit = t
            stop_index = bisect_left(data['time'], 25569 + (t + 1) / 86400)
            used_ticks.update(data[start:stop_index].tobytes())
            trades.append(dict(row, exit_time=t, exit=px, result=result,
                               lock_time=lock_t, lock_price=lock_px,
                               reason=['TIME', 'TP', 'SL', 'TRAIL'][result]))
        with (OUT / f'{symbol}.csv').open('w', newline='', encoding='utf8') as stream:
            writer = csv.DictWriter(stream, fieldnames=trades[0])
            writer.writeheader()
            writer.writerows(trades)
        for i in range(0, len(trades), 150):
            name = f'load{symbol}{i}'
            functions.append(f'{name}() =>\n    loadRows("' + ''.join(map(encode, trades[i:i + 150])) + '")')
        calls.append(f'if barstate.isfirst and useFT and pair=="{symbol}"\n' + '\n'.join(f'    load{symbol}{i}()' for i in range(0, len(trades), 150)))
        pnl = np.array([(r['entry'] - r['exit']) / 10 for r in trades])
        reports[symbol] = dict(original=len(rows), closed=len(trades), skipped=skipped,
                               pending=pending, baseline_mismatch=mismatches,
                               later_than_old=sum(r['exit_time'] > o['exit_time'] for r in trades for o in rows if r['day'] == o['day']),
                               overnight=sum(r['exit_time'] - r['day'] >= 14 * 3600 + 5 * 60 for r in trades),
                               wins=int(sum(pnl > 0)), pf=float(pnl[pnl > 0].sum() / -pnl[pnl < 0].sum()),
                               max_seconds=max(r['exit_time'] - r['day'] for r in trades),
                               tick_records=count, first_tick=float(data['time'][0]), last_tick=float(data['time'][-1]),
                               tick_size=path.stat().st_size, used_tick_segments_sha256=used_ticks.hexdigest())
        print(symbol, len(trades), 'baseline mismatches', len(mismatches), flush=True)
    (OUT / 'records.txt').write_text('// BEGIN RECORDS\n' + '\n'.join(functions + calls) + '\n// END RECORDS\n', encoding='utf8')
    report = dict(spec=SPEC, created=datetime.now(UTC).isoformat(), source_sha256=hashlib.sha256(source.encode()).hexdigest(), pairs=reports)
    (DOC / 'tick_result.json').write_text(json.dumps(report, indent=2), encoding='utf8')
    assert all(not p['baseline_mismatch'] for p in reports.values()), 'Baseline mismatch, inspect report before use'


if __name__ == '__main__':
    main()
