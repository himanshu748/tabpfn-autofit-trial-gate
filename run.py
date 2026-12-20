"""Continuous-integration guard for Autofit Arena experiment sessions."""

import argparse, json, sys, math
from pathlib import Path


def audit(rows, metric, gain, seconds):
    if not (math.isfinite(gain) and math.isfinite(seconds) and seconds >= 0):
        raise ValueError("Use finite thresholds and a nonnegative time budget")

    def valid(r):
        return (
            r.get("status") == "ok"
            and all(
                type(r.get(k)) in (int, float) and 0 <= r[k] <= 1
                for k in (metric, "roc_auc")
            )
            and type(r.get("seconds")) in (int, float)
            and 0 <= r["seconds"] < math.inf
        )

    baselines = [r for r in rows if r.get("name") == "baseline"]
    if len(baselines) != 1 or not valid(baselines[0]):
        raise ValueError("Exactly one valid baseline required")
    base = baselines[0]
    accepted = []
    for r in rows:
        if not valid(r):
            print("INVALID", r.get("name", "unnamed"))
            continue
        if r is base:
            continue
        reasons = []
        if r[metric] - base[metric] < gain:
            reasons.append("lift")
        if r["seconds"] > seconds:
            reasons.append("runtime")
        if r["roc_auc"] < base["roc_auc"] - 0.001:
            reasons.append("ranking regression")
        if not reasons:
            accepted.append(r["name"])
        print(
            r["name"],
            round(r[metric] - base[metric], 5),
            ", ".join(reasons) or "candidate",
        )
    return accepted


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument(
        "--input", type=Path, default=Path(__file__).with_name("session.json")
    )
    p.add_argument(
        "--metric",
        choices=["balanced_accuracy", "accuracy", "roc_auc"],
        default="balanced_accuracy",
    )
    p.add_argument("--lift", type=float, default=0.06)
    p.add_argument("--seconds", type=float, default=8)
    a = p.parse_args()
    s = a.input.read_text()
    rows = (
        json.loads(s)
        if s.lstrip().startswith("[")
        else [json.loads(l) for l in s.splitlines() if l.strip()]
    )
    passed = audit(rows, a.metric, a.lift, a.seconds)
    print("RETEST" if passed else "BLOCK", passed)
    sys.exit(0 if passed else 1)
