from pathlib import Path
import json
import csv

import numpy as np

out = Path("docs/quant_organization/experiments/refactor_parity_20261219")
runs = Path("agent_runs/refactor_parity_20261219")
ref = json.loads((out / "k10_result.json").read_text())
records = []
for symbol, data in ref["symbols"].items():
    for cost in ("normal", "stress"):
        name = f"{symbol}_{cost}"
        before, after = [json.loads((runs / f"{name}_{i}.json").read_text()) for i in [0, 1]]
        assert before == after, name
        ledger = np.load(out / f"k10_{name}.npy")
        closed = len(ledger)
        entries = np.array(before["entries"])
        exits = np.array(before["exits"])
        assert len(entries) == data["costs"][cost]["stats"][0]
        assert len(exits) == closed
        np.testing.assert_array_equal(entries[:closed, 0], ledger[:, 0] * 1000)
        np.testing.assert_array_equal(entries[:closed, 1:], ledger[:, [2, 3, 5, 4]])
        # Python records intrabar stops/targets at the close of the M1 bar.
        intrabar = ledger[:, 15] >= 4
        np.testing.assert_array_equal(exits[:, 0], (ledger[:, 1] - intrabar * 60) * 1000)
        states = {1: 4, 2: 8, 3: 7, 4: 8, 5: 8, 6: 7}
        np.testing.assert_array_equal(exits[:, 1], [states[i] for i in ledger[:, 15]])
        records.append(dict(symbol=symbol, cost=cost, entries=len(entries), closed=closed,
                            open=len(entries)-closed, intrabar=sum(intrabar),
                            events=len(before["events"]), differences=0))
assert len(records) == 18
with (out / "crosscheck.csv").open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=records[0])
    writer.writeheader()
    writer.writerows(records)
print({k: sum(int(r[k]) for r in records) for k in list(records[0])[2:]})
