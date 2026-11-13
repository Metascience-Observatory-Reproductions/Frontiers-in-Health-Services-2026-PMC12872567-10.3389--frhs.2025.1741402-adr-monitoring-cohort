"""Regenerate the supplementary dataset of PMC12872567 from np.random.seed(42).

Paper: "Active monitoring vs. spontaneous reporting of antineoplastic drug-related adverse drug
reactions: evidence from the Chinese hospital pharmacovigilance system", Frontiers in Health
Services 2026, 5:1741402. https://doi.org/10.3389/frhs.2025.1741402

The supplementary file Table2.xlsx (transcribed in table2_xlsx.csv) has 500 patients and 16
columns. This script regenerates 14 of them with one NumPy program, drawing the columns in order
from a single seeded stream:

    np.random.seed(42)
    Sex, Age, BMI, Cancer_Type, Therapy_Type, Concomitant_Drugs, Hepatic_Renal_Dysfunction,
    Duration_>=14d, ADR, ADR_Severity, ADR_Type, Monitoring_Type, (two blocks of normals for
    Detection_Time), Outcome

ID is the row counter and Age_Group is (Age >= 65), so they take no draws. The four columns
ADR_Severity, ADR_Type, Monitoring_Type and Outcome, and Detection_Time, are drawn for all 500
rows and kept only where ADR == 1 (the other rows hold the text "None", and an empty
Detection_Time).

Categorical columns are np.random.choice(options, 500, p=...). The data fix only an interval for
each cumulative probability (see thresholds.csv); P below holds one round value inside each
interval. Any other value inside the intervals gives identical output.

Run:  python replay.py      (needs only numpy; exits non-zero if any cell fails to reproduce)
Writes compare.csv and thresholds.csv.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
N = 500
SEED = 42

# --- the generating recipe ---------------------------------------------------------------
# (column, options, probabilities) in the order the blocks take draws (after Sex, Age and BMI)
P = {
    "Sex": (["Male", "Female"], [0.565, 0.435]),
    "Cancer_Type": (["Lung", "Breast", "Gastric", "Others"], [0.32, 0.23, 0.186, 0.264]),
    "Therapy_Type": (["Chemotherapy", "Targeted", "Immunotherapy", "Combination"], [0.404, 0.281, 0.197, 0.118]),
    "Concomitant_Drugs": ([1, 2, 3, 4, 5], [0.25, 0.25, 0.25, 0.15, 0.10]),
    "Hepatic_Renal_Dysfunction": ([0, 1], [0.8, 0.2]),
    "Duration_≥14d": ([0, 1], [0.6, 0.4]),
    "ADR": ([0, 1], [0.63, 0.37]),
    "ADR_Severity": (["Mild", "Moderate", "Severe"], [0.43, 0.29, 0.28]),
    "ADR_Type": (["Hematologic", "GI", "Skin", "Immune", "Hepatic_Renal", "Others"], [0.30, 0.25, 0.21, 0.12, 0.07, 0.05]),
    "Monitoring_Type": (["Active", "Spontaneous"], [0.77, 0.23]),
    "Outcome": (["Recovery", "Sequelae", "Hospitalization", "Discontinuation", "Death"], [0.60, 0.20, 0.10, 0.08, 0.02]),
}
AGE = (58.7, 9.6)             # normal(mean, sd), printed as an integer
BMI = (24.3, 3.2, 17.0)       # normal(mean, sd), floored at 17.0, printed to 1 decimal
DET_ACTIVE = (4.2, 1.6, 1.0)  # Active rows: normal(mean, sd), floored at 1.0, printed to 1 decimal
DET_SPONT = (10.7, 2.4)       # Spontaneous rows: normal(mean, sd), printed to 1 decimal
CONDITIONAL = ["ADR_Severity", "ADR_Type", "Monitoring_Type", "Outcome"]   # kept only where ADR == 1


def program(rs, manual):
    """One pass over the stream. manual=False uses np.random.choice; manual=True does the same
    lookup by hand (cumulative probabilities, then searchsorted) and keeps the uniform draws."""
    g, u = {}, {}

    def choice(name):
        options, p = P[name]
        if manual:
            u[name] = rs.random_sample(N)
            cdf = np.cumsum(p)
            cdf /= cdf[-1]
            g[name] = np.asarray(options)[cdf.searchsorted(u[name], side="right")]
        else:
            g[name] = rs.choice(options, N, p=p)

    choice("Sex")
    g["Age_raw"] = rs.normal(AGE[0], AGE[1], N)
    g["BMI_raw"] = rs.normal(BMI[0], BMI[1], N)
    for name in ["Cancer_Type", "Therapy_Type", "Concomitant_Drugs", "Hepatic_Renal_Dysfunction",
                 "Duration_≥14d", "ADR", "ADR_Severity", "ADR_Type", "Monitoring_Type"]:
        choice(name)
    g["Det_active_raw"] = rs.normal(DET_ACTIVE[0], DET_ACTIVE[1], N)
    g["Det_spont_raw"] = rs.normal(DET_SPONT[0], DET_SPONT[1], N)
    choice("Outcome")
    return g, u


gen, _ = program(np.random.RandomState(SEED), manual=False)
gen2, U = program(np.random.RandomState(SEED), manual=True)
assert all(np.array_equal(gen[k], gen2[k]) for k in gen), "np.random.choice and the manual lookup disagree"

# generated (exact, before rounding) value of every column, row by row
adr = gen["ADR"]
age_raw = gen["Age_raw"]
bmi_gen = np.maximum(BMI[2], gen["BMI_raw"])
active = gen["Monitoring_Type"] == "Active"
det_gen = np.where(active, np.maximum(DET_ACTIVE[2], gen["Det_active_raw"]), gen["Det_spont_raw"])
age_group_gen = (np.round(age_raw) >= 65).astype(int)

# --- compare with the published dataset ----------------------------------------------------
rows = list(csv.DictReader(open(HERE / "table2_xlsx.csv", encoding="utf-8")))
assert len(rows) == N and [int(r["ID"]) for r in rows] == list(range(1, N + 1))

# column -> ('num', decimals, generated array) | ('cat', generated array), in file order
SPEC = [
    ("Sex", "cat", gen["Sex"]),
    ("Age", "num0", age_raw),
    ("BMI", "num1", bmi_gen),
    ("Cancer_Type", "cat", gen["Cancer_Type"]),
    ("Therapy_Type", "cat", gen["Therapy_Type"]),
    ("Concomitant_Drugs", "int", gen["Concomitant_Drugs"]),
    ("Hepatic_Renal_Dysfunction", "int", gen["Hepatic_Renal_Dysfunction"]),
    ("Duration_≥14d", "int", gen["Duration_≥14d"]),
    ("ADR", "int", gen["ADR"]),
    ("ADR_Severity", "cat", gen["ADR_Severity"]),
    ("ADR_Type", "cat", gen["ADR_Type"]),
    ("Monitoring_Type", "cat", gen["Monitoring_Type"]),
    ("Detection_Time", "num1", det_gen),
    ("Outcome", "cat", gen["Outcome"]),
    ("Age_Group", "int", age_group_gen),
]
DERIVED = {"Age_Group"}

out = [{"ID": r["ID"]} for r in rows]
tally = {}      # column -> [reproduced, total]
masked = [0, 0]  # rows with ADR == 0: cell must be "None" (or empty Detection_Time)
at_bound = {"BMI": 0, "Detection_Time": 0}
mismatches = []
for col, kind, g in SPEC:
    t = tally.setdefault(col, [0, 0])
    for i, r in enumerate(rows):
        pub = r[col]
        if col in CONDITIONAL + ["Detection_Time"] and adr[i] == 0:
            # rows without an ADR: the recipe masks the draw
            ok = pub == ("" if col == "Detection_Time" else "None")
            masked[0] += ok
            masked[1] += 1
            out[i].update({f"{col}_published": pub, f"{col}_generated": "", f"{col}_diff": ""})
            if not ok:
                mismatches.append((i + 1, col, pub, "masked"))
            continue
        t[1] += 1
        if kind == "cat":
            gs, ds, ok = str(g[i]), "", pub == str(g[i])
        elif kind == "int":
            gv = int(g[i])
            gs, ds, ok = str(gv), ("0" if int(pub) == gv else f"{int(pub) - gv:.2e}"), int(pub) == gv
        else:
            dec = int(kind[-1])
            gv = float(g[i])
            ok = abs(round(gv, dec) - float(pub)) < 1e-9
            d = float(pub) - gv
            gs, ds = repr(gv), ("0" if d == 0 else f"{d:.2e}")
            if col == "BMI" and gv == BMI[2] and gen["BMI_raw"][i] < BMI[2]:
                at_bound["BMI"] += 1
            if col == "Detection_Time" and active[i] and gv == DET_ACTIVE[2] and gen["Det_active_raw"][i] < DET_ACTIVE[2]:
                at_bound["Detection_Time"] += 1
        t[0] += ok
        if not ok:
            mismatches.append((i + 1, col, pub, gs))
        out[i].update({f"{col}_published": pub, f"{col}_generated": gs, f"{col}_diff": ds})

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

# --- the intervals the data leave for each cumulative probability ---------------------------
thr = []
for name, u in U.items():
    options, p = P[name]
    cdf = np.cumsum(p)
    keep = (adr == 1) if name in CONDITIONAL else np.ones(N, bool)
    pub_col = np.array([r[name] for r in rows])
    for k in range(len(options) - 1):
        lower = np.isin(pub_col, [str(o) for o in options[: k + 1]]) & keep
        upper = np.isin(pub_col, [str(o) for o in options[k + 1:]]) & keep
        hi, lo = u[lower].max(), u[upper].min()
        thr.append({"column": name, "after_option": options[k], "highest_draw_at_or_below": f"{hi:.5f}",
                    "lowest_draw_above": f"{lo:.5f}", "cumulative_used_here": f"{cdf[k]:.3f}",
                    "inside_interval": hi < cdf[k] <= lo})
with open(HERE / "thresholds.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(thr[0]))
    w.writeheader()
    w.writerows(thr)

# --- where each block sits in the stream (32-bit words) ------------------------------------
def word_map():
    probe = np.random.RandomState(SEED)
    seen = {}
    for k in range(20000):
        st = probe.get_state()
        seen[(hash(st[1].tobytes()), st[2])] = k
        probe.randint(0, 2**32, dtype=np.uint32)
    return seen, hash


def words_used():
    seen, _ = word_map()
    rs = np.random.RandomState(SEED)
    pos, res = 0, []

    def mark(label):
        nonlocal pos
        st = rs.get_state()
        now = seen[(hash(st[1].tobytes()), st[2])]
        res.append((label, pos, now))
        pos = now

    rs.choice(P["Sex"][0], N, p=P["Sex"][1]); mark("Sex")
    rs.normal(*AGE, N); mark("Age")
    rs.normal(*BMI[:2], N); mark("BMI")
    for name in ["Cancer_Type", "Therapy_Type", "Concomitant_Drugs", "Hepatic_Renal_Dysfunction",
                 "Duration_≥14d", "ADR", "ADR_Severity", "ADR_Type", "Monitoring_Type"]:
        rs.choice(P[name][0], N, p=P[name][1]); mark(name)
    rs.normal(*DET_ACTIVE[:2], N); mark("Detection_Time, Active")
    rs.normal(*DET_SPONT, N); mark("Detection_Time, Spontaneous")
    rs.choice(P["Outcome"][0], N, p=P["Outcome"][1]); mark("Outcome")
    return res


print("stream layout (32-bit words consumed, from np.random.seed(42)):")
for label, a, b in words_used():
    print(f"  {label:<30} words {a:>6} - {b - 1:<6} ({b - a} words)")

print()
for col, (k_ok, k_n) in tally.items():
    tag = " (derived: Age >= 65)" if col in DERIVED else ""
    print(f"{col}: {k_ok} of {k_n} cells reproduced{tag}")
print(f"cells at the floor/bound (draw below the bound, printed as the bound): BMI {at_bound['BMI']}, "
      f"Detection_Time {at_bound['Detection_Time']}")
print(f"rows without an ADR: {masked[0]} of {masked[1]} masked cells are \"None\" / empty as the recipe says")
bad_thr = sum(not t["inside_interval"] for t in thr)
print(f"cumulative probabilities used here that fall outside their interval: {bad_thr} of {len(thr)}")

drawn = {c: v for c, v in tally.items() if c not in DERIVED}
ok = sum(v[0] for v in drawn.values())
n = sum(v[1] for v in drawn.values())
ok_d = sum(tally[c][0] for c in DERIVED)
n_d = sum(tally[c][1] for c in DERIVED)
for m in mismatches[:10]:
    print("MISMATCH", m)
print(f"\n{ok} of {n} drawn cells reproduced exactly (9 columns x 500 rows + 5 columns x 180 ADR rows); "
      f"{ok_d} of {n_d} derived Age_Group cells; {masked[0]} of {masked[1]} masked cells.")
sys.exit(0 if (ok == n and ok_d == n_d and masked[0] == masked[1] and not bad_thr and not mismatches) else 1)
