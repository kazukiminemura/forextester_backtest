"""Compare fixed JPY time exits with TP/SL/trail-only holding on saved Bid M1."""

import hashlib
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np
from numba import njit

from compare_jpy_refactor import new_width, replay

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/quant_organization/experiments/jpy_no_time_20261219'

@njit
def no_time(times, prices, days, weekday, regular_day, gb, spread):
    """Replay useFT=false with the unchanged O-H-L-C path and integer prices."""
    highs = np.full(16, np.nan)
    lows = np.full(16, np.nan)
    closes = np.full(16, np.nan)
    ranges = np.empty(0)
    sample = last_minute = first_seen = first_open = -1
    traded_week = -1
    active = False
    entry_at = entry = target = stop = width = 0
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
        at = day * 86400 + 595 * 60 - 9 * 3600
        o, h, low, c = prices[i]
        if (565 if gb else 355) <= m < 595:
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
        if m == 595 and sample == at and last_minute == t - 60:
            dow = weekday[di]
            regular = regular_day[di]
            week = day - dow
            supplement = not regular and dow == 4 and traded_week != week
            w, ranges = new_width(gb, first_seen, at, first_open, highs, lows, closes, ranges, spread, dow, regular, supplement)
            if np.isfinite(w) and not active:
                width = int(w)
                entry = o
                target = o - 2 * width
                stop = o + ((3 * width + 1) // 2 if gb else 3 * width)
                traded_week = week
                entry_at = t
                lock_at = lock_price = -1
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
            if o >= stop:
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
    return records[:n], active, np.array([entry_at, entry, target, stop])


def metrics(rows, gb):
    if not len(rows):
        return dict(trades=0)
    pnl = rows[:, 10] / 10
    loss = -pnl[pnl < 0].sum()
    equity = np.r_[0., pnl.cumsum()]
    deadline = rows[:, 0] + (30 if gb else 35) * 60
    durations = (rows[:, 7] - rows[:, 0]) / 60
    return dict(trades=len(rows), wins=int((pnl > 0).sum()),
                win_rate=float((pnl > 0).mean()),
                pf=float(pnl[pnl > 0].sum() / loss) if loss else None,
                mean_pips=float(pnl.mean()), net_pips=float(pnl.sum()),
                max_dd_pips=float((np.maximum.accumulate(equity) - equity).max()),
                after_old_deadline=int((rows[:, 7] > deadline).sum()),
                next_day=int((((rows[:, 7]+9*3600)//86400) > ((rows[:, 0]+9*3600)//86400)).sum()),
                max_hold_minutes=float(durations.max()),
                time_exits=int((rows[:, 9] == 0).sum()))


def calendar(times):
    days = np.unique((times + 9*3600)//86400)
    dates = [datetime.fromtimestamp(int(d*86400), UTC) for d in days]
    weekdays = np.array([d.weekday() for d in dates])
    regular = np.array([d.day % 5 == 0 or (d.weekday() == 4 and any((d+timedelta(days=k)).day % 5 == 0 for k in (1, 2))) for d in dates])
    return days, weekdays, regular


def boundary_checks():
    start = int(datetime(2010, 1, 5, 20, 55, tzinfo=UTC).timestamp()) - 86400
    # JST Jan 5 05:55 through the following 12:00, with an overnight position.
    times = np.arange(start, start+30*3600+6*60, 60, dtype=np.int64)
    prices = np.tile(np.array([100000, 100001, 99999, 100001]), (len(times), 1))
    prices[-1] = [99980, 99982, 99970, 99975]
    d, w, r = calendar(times)
    rows, active, _ = no_time(times, prices, d, w, r, False, 2)
    assert len(rows) == 1 and not active and rows[0, 7] > rows[0, 0]+86400
    assert rows[0, 9] == 1 and rows[0, 0] == times[240]
    # Unfinished history retains its open position and records no fictional exit.
    rows, active, _ = no_time(times[:-1], prices[:-1], d, w, r, False, 2)
    assert active and len(rows) == 0
    return dict(overnight_tp=True, no_second_entry_while_holding=True, open_tail=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    report = dict(boundaries=boundary_checks(), symbols={},
                  specification='No time exit, all available M1, one active deal, daily pre-session samples and GBP range history continue during holding.',
                  costs='Configured constant spread only. No commission, swap, or extra slippage.',
                  decision='未検証: implementation regression and historical comparison only; no predeclared performance adoption gates or unused holdout.')
    for symbol in ('USDJPY', 'EURJPY', 'GBPJPY'):
        path = Path('C:/ForexTester6/data/History') / symbol / 'Bars.dat'
        count = int.from_bytes(path.open('rb').read(4), 'little')
        raw = np.memmap(path, mode='r', offset=4, dtype='<f8', shape=(count, 6))
        times = np.rint((raw[:, 0]-25569)*86400).astype(np.int64)
        assert np.all(np.diff(times)>0) and np.all(times%60==0)
        prices = np.floor(np.asarray(raw[:, [1, 3, 4, 2]])*1000+0.5).astype(np.int64)
        d, w, r = calendar(times)
        gb = symbol == 'GBPJPY'
        results = {}
        for cost in ('normal', 'double_spread'):
            spread = {'USDJPY':2, 'EURJPY':5, 'GBPJPY':10}[symbol] * (1 if cost == 'normal' else 2)
            before, before_active = replay(times, prices, d, w, r, gb, spread, True)
            after, after_active, position = no_time(times, prices, d, w, r, gb, spread)
            assert not np.any(after[:, 9] == 0)
            if len(after)>1:
                assert np.all(after[1:, 0] > after[:-1, 7])
            books = {}
            for name, rows, active in [('fixed_time',before,before_active),('no_time',after,after_active)]:
                filename = OUT / f'{symbol}_{cost}_{name}.csv'
                np.savetxt(filename, rows, delimiter=',', fmt='%.0f', header='entry_time,entry,target,width,final_stop,first_lock_time,first_lock_price,exit_time,exit,reason,pnl_ticks', comments='')
                periods = {}
                for year, end in [(2001,2010),(2010,2017),(2017,2020),(2020,2023),(2023,2026),(2026,2027)]:
                    a,b=[int(datetime(y,1,1,tzinfo=UTC).timestamp()) for y in [year,end]]
                    periods[f'{year}-{end-1}']=metrics(rows[(rows[:,0]>=a)&(rows[:,0]<b)],gb)
                books[name] = dict(metrics(rows,gb), open_at_end=bool(active), periods=periods,
                                   ledger_sha256=hashlib.sha256(filename.read_bytes()).hexdigest())
            books['open_position'] = position.tolist() if after_active else None
            results[cost] = books
        report['symbols'][symbol] = dict(first=datetime.fromtimestamp(int(times[0]),UTC).isoformat(),
                                        last=datetime.fromtimestamp(int(times[-1]),UTC).isoformat(),
                                        m1_rows=count, sha256=hashlib.sha256(path.read_bytes()).hexdigest(), results=results)
        (OUT/'result.json').write_text(json.dumps(report,indent=2),encoding='utf8')
        print(symbol, json.dumps(results['normal']),flush=True)
    dependency = Path(__file__).with_name('compare_jpy_refactor.py')
    report['dependency_sha256'] = {str(dependency.relative_to(ROOT)): hashlib.sha256(dependency.read_bytes()).hexdigest()}
    report['script_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    (OUT/'result.json').write_text(json.dumps(report,indent=2),encoding='utf8')


if __name__ == '__main__':
    main()
