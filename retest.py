"""Stress-test an Arena decision locally on customers outside the original split."""
import sys
import json
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.metrics import balanced_accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from tabpfn import TabPFNClassifier
import run

sessions = json.loads(Path("session.json").read_text())
df = pd.read_csv(sys.argv[1])
y = (df.pop("Churn") == "Yes").astype(int)
train, valid = train_test_split(df.index, train_size=1800, test_size=600,
                                stratify=y, random_state=0)
pool = df.index.difference(train.union(valid))
idx, hold = train_test_split(pool, train_size=600, test_size=1000,
                             stratify=y.loc[pool], random_state=441)
df = df.drop(columns="customerID")
df["TotalCharges"] = pd.to_numeric(df.TotalCharges, errors="coerce")
numeric = ["MonthlyCharges", "TotalCharges", "SeniorCitizen", "tenure"]
cats = df.drop(columns=numeric)
enc = OneHotEncoder(handle_unknown="ignore", sparse_output=False).fit(cats.loc[idx])
med = df.loc[idx, numeric].median()


def features(rows):
    nums = df.loc[rows, numeric].fillna(med)
    return np.column_stack([nums, enc.transform(cats.loc[rows])])


model = TabPFNClassifier(device="cpu", N_ensemble_configurations=3, seed=441)
model.fit(features(idx), y.loc[idx].to_numpy())
scores = np.concatenate([model.predict_proba(features(batch))[:, 1]
                         for batch in np.array_split(hold, 5)])
truth = y.loc[hold].to_numpy()
print("CPU TabPFN v1 | 600 context | 1000 test | seed", 441)
accepted = run.audit(sessions, "balanced_accuracy", .06, 8)
if "balance_probs" not in accepted:
    sys.exit("Balance trial blocked by gate")
# Dividing binary scores by class frequencies shifts the cutoff to prevalence.
base, balanced = scores >= .5, scores >= y.loc[idx].mean()


def gain(rows):
    return (balanced_accuracy_score(truth[rows], balanced[rows])
            - balanced_accuracy_score(truth[rows], base[rows]))


rng = np.random.default_rng(441)
ci = np.quantile([gain(rng.integers(0, len(hold), len(hold))) for _ in range(1000)], [.025, .975])
print("Balanced accuracy lift", round(gain(slice(None)), 4), "paired 95% interval", ci)
print("CLEAR" if ci[0] >= .06 else "HOLD", "at minimum lift 0.06")
