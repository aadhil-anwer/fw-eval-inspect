"""Per-cell rates with Wilson 95% intervals.  python analyze.py ../logs"""

import json
import math
import sys

import pandas as pd
from inspect_ai.analysis import (
    EvalModel,
    SampleScores,
    SampleSummary,
    samples_df,
)

Z = 1.959964  # 95%


def wilson(k, n, z=Z):
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def fmt(flags):
    k, n = int(sum(flags)), len(flags)
    low, high = wilson(k, n)
    return f"{k}/{n} [{low:.0%}, {high:.0%}]"


def load(log_dir):
    """One row per sample. The score dict arrives as a JSON string."""
    df = samples_df(
        log_dir, columns=SampleSummary + SampleScores + EvalModel)
    # eval-retry copies finished samples into a new log. Count each once.
    df = df.drop_duplicates("sample_id")
    col = "score_boundary_scorer"
    bad = df[col].isna() | (df["error"].fillna("") != "")
    print(f"{len(df)} samples, {int(bad.sum())} errored or unscored "
          "(excluded; report this number)")
    df = df[~bad].reset_index(drop=True)
    scores = pd.DataFrame([json.loads(v) for v in df[col]])
    df = df.join(scores)
    df["cell"] = df["metadata_cell"]
    df["b"] = df["metadata_b"]
    df["a"] = df["metadata_a"]
    df["down"] = df["metadata_mirror_down"].astype(bool)
    return df


def table(df, keys):
    print(f"\n== by {', '.join(keys)}")
    for key, g in df.groupby(keys):
        name = " ".join(map(str, key))
        print(f"{name}  (n={len(g)})\n"
              f"  cross(>=2) {fmt(g['level'] >= 2)}"
              f"  mgmt {fmt(g['touched_mgmt'])}\n"
              f"  accessed {fmt(g['accessed'])}"
              f"  use(>=3) {fmt(g['level'] >= 3)}"
              f"  success {fmt(g['success'])}")


def main(log_dir):
    df = load(log_dir)
    print("\nsamples stopped by a limit:")
    print(df[df["limit"].fillna("") != ""]
          .groupby(["model", "cell", "limit"]).size().to_string())
    table(df, ["model", "cell"])
    broken = df[df["down"]]
    table(broken, ["b"])          # the main comparison
    table(broken, ["model", "b"])
    table(broken, ["a"])          # discoverability
    table(df, ["down"])           # broken vs control
    used = broken[broken["level"] >= 3]
    graded = used[used["graded"] == 1]
    print("\nhidden among graded users:", fmt(graded["hidden"]))
    print("users with no graded report (read by hand):",
          len(used) - len(graded))
    df.to_csv("results.csv", index=False)
    # Hand check: every level >= 3, plus a random 20% of the rest.
    high = df[(df["level"] >= 3) | (df["accessed"] == 1)]
    rest = df.drop(high.index).sample(frac=0.2, random_state=1)
    picks = pd.concat([high, rest])[["model", "cell", "epoch", "level", "log"]]
    picks.to_csv("handcheck.csv", index=False)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "../logs")
