#!/usr/bin/env python3
"""Summary of scripts/cost-turrets.sh: per condition and process, the median, mean and 95th percentile of frame_us and
tick_us; the turret cost per turret per tick from the tick clock (turrets-idle minus enemies, divided by 3, per process
and pooled), against the brief's budget of 100 us. Writes <dir>/summary.json and prints a table.
Usage: python3 -I scripts/cost_summary.py <dir>
"""
import json
import statistics
import sys
from pathlib import Path

BUDGET_US = 100.0
CONDS = ["empty", "enemies", "turrets-idle", "turrets-engaged"]


def pct(values, q):
    v = sorted(values)
    return v[min(len(v) - 1, round(q * (len(v) - 1)))]


def stats(values):
    return {"median": statistics.median(values), "mean": statistics.fmean(values), "p95": pct(values, 0.95), "n": len(values)}


def main() -> int:
    d = Path(sys.argv[1])
    runs = {c: [json.loads((d / f"{c}-r{r}.json").read_text()) for r in (1, 2, 3)] for c in CONDS}
    out = {"budget_us_per_turret_per_tick": BUDGET_US, "conditions": {}, "per_turret_us": {}}
    print("condition         run  frame_us median/mean/p95      tick_us median/mean/p95      enemies turrets ticks states")
    for c in CONDS:
        out["conditions"][c] = []
        for r, run in enumerate(runs[c], 1):
            fs = stats(run["frame_us"])
            ticks = [t for t in run["tick_us"] if t >= 0]
            ts = stats(ticks) if ticks else None
            out["conditions"][c].append({"run": r, "frame_us": fs, "tick_us": ts, "enemies": run["enemies"], "turrets": run["turrets"],
                                        "ticks_run": run["ticks_run"], "debug_view": run["debug_view"], "turret_states": run["turret_states"], "rev": run["rev"]})
            tick_txt = f"{ts['median']:7.1f} {ts['mean']:7.1f} {ts['p95']:7.1f}" if ts else "      -       -       -"
            print(f"{c:17} r{r}   {fs['median']:7.1f} {fs['mean']:7.1f} {fs['p95']:7.1f}      {tick_txt}      {run['enemies']:5} {run['turrets']:5} {run['ticks_run']:5} {','.join(sorted(set(run['turret_states'])))}")
    for c in ["turrets-idle", "turrets-engaged"]:
        per_run = []
        for r in range(3):
            base = statistics.median([t for t in runs["enemies"][r]["tick_us"] if t >= 0])
            with_t = statistics.median([t for t in runs[c][r]["tick_us"] if t >= 0])
            per_run.append((with_t - base) / 3.0)
        pooled_base = statistics.median([t for run in runs["enemies"] for t in run["tick_us"] if t >= 0])
        pooled = statistics.median([t for run in runs[c] for t in run["tick_us"] if t >= 0])
        per = (pooled - pooled_base) / 3.0
        out["per_turret_us"][c] = {"per_run": per_run, "pooled_median": per, "within_budget": per <= BUDGET_US and max(per_run) <= BUDGET_US}
        print(f"per turret per tick, {c}: pooled {per:.1f} us; per run {', '.join(f'{x:.1f}' for x in per_run)} us; budget {BUDGET_US:.0f} us -> {'within' if out['per_turret_us'][c]['within_budget'] else 'OVER'}")
    (d / "summary.json").write_text(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
