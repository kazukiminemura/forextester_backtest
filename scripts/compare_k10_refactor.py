"""Verify K10 source expansion, then replay the verified common rules on saved M1.

This is source equivalence plus a Python reference replay. It does not run Pine.
"""

import argparse
import difflib
import hashlib
import subprocess
import json
import re
import textwrap
from pathlib import Path

import numpy as np

from datetime import datetime, timezone

import backtest_patrick_reverse_cost10_inside_va as va

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/quant_organization/experiments/refactor_parity_20261219"
OLD = "af51e84a98b42533b46fc3b91ba84e1b3d30a9e0"
NEW = ROOT / "scripts/tradingview/patrick_vp_jst_reverse_cost10_scanner.pine"
HELPERS = ("rollH4", "rollWeek", "exitAtOpen", "exitIntrabar", "markTouched", "accumulate")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def body(source, name):
    match = re.search(r"^(?:method )?" + name + r"\([^\n]*=>\n((?:[ \t]+[^\n]*\n|\n)*)", source, re.M)
    if not match:
        raise ValueError(f"Missing function {name}")
    return textwrap.dedent(match[1]).strip()


def canonical(source):
    return "\n".join(line.rstrip() for line in source.splitlines() if line.strip() and not line.lstrip().startswith("//"))


def verify_sources(old, new):
    process = body(new, "process")
    for name in HELPERS:
        expanded = body(new, name)
        if name == "accumulate":
            assert expanded.endswith("\ne.weekBad")
            expanded = expanded.removesuffix("\ne.weekBad")
        pattern = re.compile(r"^([ ]*)e\." + name + r"\([^\n]+\)$", re.M)
        process, count = pattern.subn(lambda m: textwrap.indent(expanded, m[1]), process)
        assert count == 1, name
    scan = body(new, "f_scan")
    terms = body(new, "f_symbolTerms")
    terms = terms.removesuffix("\n[spread, filterCost, decisionMinute]")
    scan = scan.replace("[spread, filterCost, decisionMinute] = f_symbolTerms()", terms)
    checks = {
        "process_expanded": canonical(body(old, "process")) == canonical(process),
        "scan_expanded": canonical(body(old, "f_scan")) == canonical(scan),
        "inputs_types_setup_selection": canonical(old[old.index("// K10"):old.index("method process")]) == canonical(new[new.index("// K10"):new.index("method rollH4")]),
        "table_row": canonical(body(old, "f_row")) == canonical(body(new, "f_row")),
    }
    old_requests = re.findall(r'request.security\(symbol\d, (.*)\)', old)
    new_requests = re.findall(r'request.security\(scanSymbol, (.*)\)', new)
    checks["same_requests_per_symbol"] = len(old_requests) == 9 and len(new_requests) == 1 and all(r == new_requests[0] for r in old_requests)
    checks["same_symbol_order"] = "array.from(" + ", ".join(f"symbol{i}" for i in range(1, 10)) + ")" in new
    if not all(checks.values()):
        difference = "\n".join(difflib.unified_diff(canonical(body(old, "process")).splitlines(), canonical(process).splitlines()))
        raise ValueError(f"Source checks failed {checks}\n{difference}")
    return checks


SYMBOLS = tuple(
    "EURUSD GBPUSD USDJPY EURJPY GBPJPY NZDJPY CADJPY AUDJPY XAUUSD".split()
)
base = va.base


def decision_mask(times, symbol):
    local = times + 9 * 3600
    offset = 8 * 3600 + (900 if symbol == "XAUUSD" else 0)
    return ((local // va.DAY + 3) % 7 < 5) & (local % va.DAY == offset)


def metrics(parts):
    data = np.concatenate(parts)
    r = data[:, 7]
    net = data[:, 9]

    def pf(x):
        loss = -x[x < 0].sum()
        return float(x[x > 0].sum() / loss) if loss else None

    def dd(rows):
        curve = np.r_[0, rows[:, 7].cumsum()]
        return float((np.maximum.accumulate(curve) - curve).max())

    return dict(n=len(r), wins=int((r > 0).sum()),
                rate=float(100 * (r > 0).mean()) if len(r) else None,
                pf_r=pf(r), pf_units=pf(net), mean_r=float(r.mean()) if len(r) else None,
                sum_r=float(r.sum()), worst_dd_r=max(map(dd, parts)),
                positive=sum(int(a[:, 7].sum() > 0) for a in parts))


def iso(t):
    return datetime.fromtimestamp(t, timezone.utc).isoformat()


def replay_all(symbol, repo):
    times, prices, volume = base.load_minutes(repo, symbol, base.stamp("1900-01-01"), base.stamp("2100-01-01"))
    features = va.reference.features(times, prices, volume)
    unit = .20 if symbol == "XAUUSD" else (.01 if symbol.endswith("JPY") else .0001)
    begin, end = base.stamp("2017-01-01"), base.stamp("2099-01-01")
    outputs = {}
    for cost in ("normal", "stress"):
        stress = cost == "stress"
        spread = .752 if stress else .376
        rows, stats = va.replay(times, prices, *features[:4], begin, end, unit, stress,
                               np.ones(len(times), np.bool_), reverse=True, min_risk_cost=10.,
                               inside_va=True, session_decisions=decision_mask(times, symbol),
                               fill_filter=7, spread_by_session=(spread, spread) if symbol == "XAUUSD" else None)
        np.save(OUT / f"k10_{symbol}_{cost}.npy", rows)
        outputs[cost] = dict(metrics([rows]), stats=stats.tolist(), ledger_sha256=digest(OUT / f"k10_{symbol}_{cost}.npy"))
    return dict(first=iso(times[0]), last=iso(times[-1]), m1_count=len(times),
                history_sha256=digest(repo.root / symbol / "Bars.dat"), quality=features[-1], costs=outputs)


def old_source():
    spec = OLD + ":" + NEW.relative_to(ROOT).as_posix()
    return subprocess.check_output(["git", "show", spec], cwd=ROOT).decode("utf8").replace("\r\n", "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-only", action="store_true")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    old, new = old_source(), NEW.read_text(encoding="utf8")
    checks = verify_sources(old, new)
    if args.source_only:
        print(checks)
        return
    report = dict(old_sha256=hashlib.sha256(old.encode()).hexdigest(), new_sha256=hashlib.sha256(new.encode()).hexdigest(), checks=checks,
                  method="Exact expanded Pine source equivalence and one reference Python full-history replay. Not two Pine executions.",
                  symbols={}, limitations=["TradingView feed and 32000 M1 finite-window execution not replayed here.",
                                           "Reference Python assumes UTC Bid and its validated execution convention.",
                                           "Open end-of-history positions are reported in stats, not forced closed."])
    modules = (va, va.baseline, va.reference, base)
    report["code_sha256"] = {str(Path(m.__file__).relative_to(ROOT)): digest(Path(m.__file__)) for m in modules}
    report["code_sha256"][str(Path(__file__).relative_to(ROOT))] = digest(Path(__file__))
    print("SOURCE_EQUIVALENCE", json.dumps(checks), flush=True)
    if not args.source_only:
        repo = base.HistoryRepository()
        for symbol in SYMBOLS:
            report["symbols"][symbol] = replay_all(symbol, repo)
            (OUT / "k10_result.json").write_text(json.dumps(report, indent=2), encoding="utf8")
            print(symbol, json.dumps(report["symbols"][symbol]), flush=True)
    (OUT / "k10_result.json").write_text(json.dumps(report, indent=2), encoding="utf8")


if __name__ == "__main__":
    main()
