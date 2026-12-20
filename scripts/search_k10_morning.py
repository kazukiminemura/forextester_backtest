"""Replay the supplied Patrick K10 on Forex Tester M1 and screen a fixed rule grid.

Run from the repository root with python scripts/search_k10_morning.py.
Use --out NEW_DIRECTORY for independent repeats. No existing run is overwritten.
"""

import argparse
import csv
import json
from collections import defaultdict
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path

import k10_morning as engine
import k10_morning_rules as filters
import k10_morning_scores as scores

ROOT = Path(__file__).resolve().parents[1]
EXP = "patrick_k10_70_20261220"
DOC = ROOT / "docs/quant_organization/experiments" / EXP
OUT = ROOT / "agent_runs" / EXP / "run"
PROTOCOL = DOC / "protocol.json"
INPUTS = DOC / "input_hashes.json"
va = engine.va
base = va.base
BEGIN = base.stamp("2017-01-01")
END = base.stamp("2026-08-28")
WARM = base.stamp("2009-10-01")
SPLITS = {
    "train": (BEGIN, base.stamp("2020-01-01")),
    "validation": (base.stamp("2020-01-01"), base.stamp("2023-01-01")),
    "final": (base.stamp("2023-01-01"), base.stamp("2026-01-01")),
    "extra": (base.stamp("2026-01-01"), END),
    "all": (BEGIN, base.stamp("2026-01-01")),
    **{
        str(y): (base.stamp(f"{y}-01-01"), base.stamp(f"{y + 1}-01-01"))
        for y in range(2017, 2026)
    },
}
LEDGER = (
    "entry_utc exit_utc side entry stop target exit net_r gross_units net_units "
    "capital pnl equity profile_utc setup_utc reason risk"
).split()
FEATURES = (
    "atr val vah move adverse unit spread filter_cost decision_open fill_open original_rr"
).split()


def save_json(path, value):
    path.write_text(
        json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf8"
    )


def save_csv(path, rows):
    with path.open("w", encoding="utf8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


def source_hashes(pine):
    files = [
        Path(__file__),
        PROTOCOL,
        INPUTS,
        pine,
        ROOT / "src/forextester_backtest/data.py",
    ]
    files.extend(
        Path(module.__file__)
        for module in (filters, scores, engine, va, va.baseline, va.reference, base)
    )
    return {f.relative_to(ROOT).as_posix(): base.digest(f) for f in files}


def load_spec():
    spec = json.loads(PROTOCOL.read_text(encoding="utf8"))
    pine = ROOT / spec["code_identifier"]["source"]
    digest = sha256(pine.read_text(encoding="utf8").encode()).hexdigest()
    if (
        spec["experiment_id"] != EXP
        or spec["status"] != "SPEC_FROZEN"
        or digest != spec["code_identifier"]["pine_lf_sha256"]
    ):
        raise ValueError("Unexpected Patrick K10 source or protocol")
    for name, key in zip(
        ("train", "validation", "final", "extra"),
        ("training", "validation", "final_confirmation", "extra"),
    ):
        if tuple(map(base.stamp, spec["periods"][key].split("/"))) != SPLITS[name]:
            raise ValueError("Unexpected entry dates")
    return spec, pine


def trade_rows(writer, name, cost, symbol, ledger, events):
    for row, event in zip(ledger, events, strict=True):
        fields = row.tolist()
        for i in (0, 1, 13, 14):
            fields[i] = base.iso(fields[i])
        fields[2], fields[15] = int(row[2]), int(row[15])
        writer.writerow(
            [name, cost, symbol, *fields, *(event[engine.COL[k]] for k in FEATURES)]
        )


def simulate(repo, symbols, hashes, rules, stage, manifest, writer=None):
    """Only final evaluation reads the extra pairs and the full evaluation tail."""
    reporting = stage == "report"
    end = END if reporting else SPLITS[stage][1]
    tail = base.stamp("2026-08-31") if reporting else end + 4 * engine.DAY
    records = defaultdict(dict)
    for symbol in symbols:
        path = repo.root / symbol / "Bars.dat"
        before = path.stat()
        if base.digest(path) != hashes[symbol]:
            raise ValueError(f"{symbol} history differs from the data audit")
        times, prices, volume = base.load_minutes(repo, symbol, WARM, tail)
        features = va.reference.features(times, prices, volume)
        manifest[stage][symbol] = dict(
            rows=len(times),
            first=base.iso(times[0]),
            last=base.iso(times[-1]),
            **features[-1],
        )
        for cost in ("normal", "stress") if reporting else ("normal",):
            book = engine.build_events(
                times, prices, features, symbol, cost == "stress", BEGIN, end
            )
            events = book["events"]
            factors = filters.factors_at_open(events, times, prices)
            for name, rule in rules.items():
                rows, indexes = engine.select_events(
                    book, rule.mask(factors), rule.exit == "rr1"
                )
                records[name, cost][symbol] = rows.copy()
                if writer is not None:
                    trade_rows(writer, name, cost, symbol, rows, events[indexes])
        if path.stat().st_mtime_ns != before.st_mtime_ns:
            raise RuntimeError(f"History changed while reading {symbol}")
        print(f"{stage} {symbol}: {len(times):,} M1, {len(rules)} rules", flush=True)
        del times, prices, volume, features
    return records


def rank_stage(repo, symbols, hashes, rules, stage, manifest, out):
    records = simulate(repo, symbols, hashes, rules, stage, manifest)
    ranked = {
        name: scores.stats(book, *SPLITS[stage], ranked=True)
        for (name, _), book in records.items()
    }
    save_csv(
        out / (stage + ".csv"), [dict(candidate=k, **v) for k, v in ranked.items()]
    )
    return ranked


def summarize(records, names, attached, transfer, out):
    groups = {"FX8": attached[:-1], "FX9": transfer}
    groups.update({s: [s] for s in [*attached, *transfer]})
    summary, failed = [], {}
    for name in names:
        rows = []
        for cost in ("normal", "stress", "plus1"):
            ledgers = records[name, "normal" if cost == "plus1" else cost]
            for group, members in groups.items():
                subset = {s: ledgers[s] for s in members}
                for period, (a, b) in SPLITS.items():
                    result = scores.stats(subset, a, b, plus=cost == "plus1")
                    rows.append(
                        dict(
                            candidate=name,
                            cost=cost,
                            group=group,
                            period=period,
                            **result,
                        )
                    )
        failed[name] = scores.verdict(rows)
        summary.extend(rows)
    save_csv(out / "summary.csv", summary)
    save_json(out / "failed_checks.json", failed)
    return [k for k, v in failed.items() if not v]


def run(out):
    spec, pine = load_spec()
    rules = filters.grid(spec)
    controls = spec["search_space"]["fixed_controls"]
    hashes = json.loads(INPUTS.read_text(encoding="utf8"))
    repo = base.HistoryRepository(spec["history_directory"])
    attached, transfer = spec["symbols"], spec["transfer_fx"]
    if set(attached + transfer) != hashes.keys() or attached[-1] != "XAUUSD":
        raise ValueError("Unexpected universe")
    sources = source_hashes(pine)
    out.mkdir(parents=True, exist_ok=False)
    manifest = {stage: {} for stage in ("train", "validation", "report")}
    save_json(out / "sources.json", sources)
    training = rank_stage(repo, attached[:-1], hashes, rules, "train", manifest, out)
    short = scores.shortlist(rules, training, controls)
    save_json(out / "shortlist.json", short)
    validation = rank_stage(
        repo,
        attached[:-1],
        hashes,
        {k: rules[k] for k in short},
        "validation",
        manifest,
        out,
    )
    reps = scores.representatives(rules, training, validation)
    names = sorted(set(controls) | set(reps.values()))
    selected = dict(
        controls=controls,
        representatives=reps,
        candidates=names,
        frozen_utc=datetime.now(timezone.utc).isoformat(),
    )
    save_json(out / "selected.json", selected)
    print("FIXED_BEFORE_FINAL", json.dumps(selected), flush=True)
    with (out / "trades.csv").open("w", encoding="utf8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["candidate", "cost", "symbol", *LEDGER, *FEATURES])
        records = simulate(
            repo,
            attached + transfer,
            hashes,
            {k: rules[k] for k in names},
            "report",
            manifest,
            writer,
        )
    passed = summarize(records, names, attached, transfer, out)
    if sources != source_hashes(pine):
        raise RuntimeError("Source changed during this run")
    outputs = {p.name: base.digest(p) for p in sorted(out.iterdir()) if p.is_file()}
    result = dict(
        train=len(rules), validation=len(short), final=len(names), passed=passed
    )
    save_json(
        out / "manifest.json",
        dict(
            result=result,
            inputs=hashes,
            stages=manifest,
            sources=sources,
            outputs=outputs,
        ),
    )
    print("RESULT_JSON", json.dumps(result), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=OUT)
    run(parser.parse_args().out)
