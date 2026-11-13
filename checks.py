"""Consistency checks on the supplementary dataset (table2_xlsx.csv) that need no generator.

Compares the dataset with the numbers the article reports (typed in from the article's Tables 1-6
and Results text; the printed values are kept next to each comparison) and checks a few
rounding and bound patterns.   Run:  python checks.py   (needs only numpy)
"""
import csv
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "table2_xlsx.csv", encoding="utf-8")))
N = len(rows)


def col(name):
    return [r[name] for r in rows]


def num(name):
    return np.array([float(r[name]) for r in rows])


sex, age, bmi = col("Sex"), num("Age"), num("BMI")
adr = num("ADR") == 1
sev, mon, outc = np.array(col("ADR_Severity")), np.array(col("Monitoring_Type")), np.array(col("Outcome"))
det = np.array([float(r["Detection_Time"]) if r["Detection_Time"] else np.nan for r in rows])
male = np.array([s == "Male" for s in sex])


def line(label, printed, computed):
    print(f"  {label:<46} article: {printed:<22} dataset: {computed}")


print("1. Size and structure of the dataset")
print(f"  {N} rows, {len(rows[0])} columns, ID = 1..{N}: {[int(r['ID']) for r in rows] == list(range(1, N + 1))}")
print(f"  empty cells outside Detection_Time: {sum(v == '' for r in rows for k, v in r.items() if k != 'Detection_Time')}")
print(f"  rows with ADR = 1: {adr.sum()}; ADR = 0 rows hold the text 'None' in ADR_Severity, ADR_Type, "
      f"Monitoring_Type, Outcome: {all(r[c] == 'None' for r in rows if r['ADR'] == '0' for c in ('ADR_Severity', 'ADR_Type', 'Monitoring_Type', 'Outcome'))}")

print("\n2. Summaries the article reports, recomputed from the dataset (Table 1, Results)")
line("patients, male / female", "280 / 220", f"{male.sum()} / {(~male).sum()}")
line("mean age +- SD, overall", "58.73 +- 9.58", f"{age.mean():.2f} +- {age.std(ddof=1):.2f}")
line("mean age +- SD, male", "60.05 +- 9.36", f"{age[male].mean():.2f} +- {age[male].std(ddof=1):.2f}")
line("mean age +- SD, female", "56.77 +- 9.72", f"{age[~male].mean():.2f} +- {age[~male].std(ddof=1):.2f}")
for label, key, printed in [("Lung", "Lung", 158), ("Breast", "Breast", 118), ("Gastric", "Gastric", 92), ("Other tumours", "Others", 133)]:
    line(f"cancer type: {label}", str(printed), str(col("Cancer_Type").count(key)))
for label, key, printed in [("Chemotherapy", "Chemotherapy", 202), ("Targeted", "Targeted", 139), ("Immunotherapy", "Immunotherapy", 97), ("Combination", "Combination", 63)]:
    line(f"therapy: {label}", str(printed), str(col("Therapy_Type").count(key)))
line("ADRs (incidence)", "185 (37.00%)", f"{adr.sum()} ({100 * adr.mean():.2f}%)")
line("severe ADRs", "52 (28.11% of 185)", f"{(sev == 'Severe').sum()} ({100 * (sev == 'Severe').sum() / adr.sum():.2f}% of {adr.sum()})")
line("ADRs found by active monitoring / spontaneous", "160 / 50", f"{(mon == 'Active').sum()} / {(mon == 'Spontaneous').sum()}")
for lab, key, printed in [("active", "Active", "4.2 +- 1.6"), ("spontaneous", "Spontaneous", "10.7 +- 2.4")]:
    d = det[mon == key]
    line(f"time to detection, {lab} (days)", printed, f"{d.mean():.2f} +- {d.std(ddof=1):.2f}")
for lab, key, a_, s_ in [("mild", "Mild", 95, 15), ("moderate", "Moderate", 45, 20), ("severe", "Severe", 20, 15)]:
    line(f"{lab} ADRs, active / spontaneous", f"{a_} / {s_}", f"{((sev == key) & (mon == 'Active')).sum()} / {((sev == key) & (mon == 'Spontaneous')).sum()}")
severe = sev == "Severe"
line("severe ADRs: hospitalization / discontinuation / death", "18 / 12 / 5",
     f"{(severe & (outc == 'Hospitalization')).sum()} / {(severe & (outc == 'Discontinuation')).sum()} / {(severe & (outc == 'Death')).sum()}")
line("severe ADRs: recovery / sequelae", "31 / 16", f"{(severe & (outc == 'Recovery')).sum()} / {(severe & (outc == 'Sequelae')).sum()}")
print(f"  deaths among all {adr.sum()} ADR rows in the dataset: {(outc == 'Death').sum()} (article: 5 deaths among its 52 severe ADRs)")

print("\n3. Table 1 against its own counts (article text, no dataset)")
t1 = [("Male", 280, 56.42, 500), ("Female", 220, 43.65, 500), ("Lung", 158, 31.65, 500), ("Breast", 118, 23.54, 500),
      ("Gastric", 92, 18.48, 500), ("Other tumours", 133, 26.21, 500), ("Chemotherapy", 202, 40.37, 500),
      ("Targeted", 139, 28.16, 500), ("Immunotherapy", 97, 19.58, 500), ("Combination", 63, 12.43, 500)]
for name, n, pct, tot in t1:
    flag = "" if abs(100 * n / tot - pct) < 0.006 else "   <- printed percentage differs"
    print(f"  {name:<14} {n:>3}/{tot} = {100 * n / tot:5.2f}%   printed {pct:5.2f}%{flag}")
print(f"  Male + Female printed percentages: {56.42 + 43.65:.2f}")
print(f"  Lung men + women = {112 + 47} (overall 158); Breast women printed 121, overall printed 118; "
      f"Gastric {68 + 21} (92); Other {98 + 32} (133)")
print(f"  male rows 112+0+68+98 = {112 + 68 + 98} (280); female rows 47+121+21+32 = {47 + 121 + 21 + 32} (220)")
print(f"  therapy: overall {202 + 139 + 97 + 63}; male {121 + 88 + 52 + 22} (280); female {79 + 51 + 49 + 39} (220)")

print("\n4. Logistic regression of ADR on the six covariates in the supplementary R script, recomputed")
covars = {
    "Age >= 65": num("Age_Group"),
    "Female sex": (~male).astype(float),
    "Concomitant drugs >= 3": (num("Concomitant_Drugs") >= 3).astype(float),
    "Hepatic/renal dysfunction": num("Hepatic_Renal_Dysfunction"),
    "BMI >= 25": (bmi >= 25).astype(float),
    "Duration >= 14 days": num("Duration_≥14d"),
}
paper_t3 = {  # univariate OR (CI) p, multivariate OR (CI) p, as printed in Table 3
    "Age >= 65": ("1.78 (1.11-2.87) 0.018", "1.84 (1.13-2.99) 0.015"),
    "Female sex": ("1.39 (1.00-1.94) 0.049", "1.32 (0.94-1.87) 0.098"),
    "Concomitant drugs >= 3": ("2.46 (1.53-3.95) <0.001", "2.27 (1.39-3.71) 0.001"),
    "Hepatic/renal dysfunction": ("2.01 (1.17-3.45) 0.011", "1.90 (1.07-3.38) 0.028"),
    "BMI >= 25": ("1.41 (1.02-1.96) 0.039", "1.28 (0.90-1.83) 0.161"),
    "Duration >= 14 days": ("1.81 (1.11-2.95) 0.017", "1.76 (1.05-2.94) 0.031"),
}
y = adr.astype(float)


def logit(X, y):
    X = np.column_stack([np.ones(len(y)), X])
    b = np.zeros(X.shape[1])
    for _ in range(50):
        p = 1 / (1 + np.exp(-X @ b))
        W = p * (1 - p)
        H = X.T @ (X * W[:, None])
        step = np.linalg.solve(H, X.T @ (y - p))
        b += step
        if np.abs(step).max() < 1e-10:
            break
    se = np.sqrt(np.diag(np.linalg.inv(H)))
    z = b / se
    pv = np.array([math.erfc(abs(v) / math.sqrt(2)) for v in z])
    return b[1:], se[1:], pv[1:]


def fmt(b, se, pv):
    p = "<0.001" if pv < 0.001 else f"{pv:.3f}"
    return f"{math.exp(b):.2f} ({math.exp(b - 1.96 * se):.2f}-{math.exp(b + 1.96 * se):.2f}) {p}"


names = list(covars)
bm, sm, pm = logit(np.column_stack([covars[k] for k in names]), y)
for i, k in enumerate(names):
    b, s, p = logit(covars[k][:, None], y)
    print(f"  {k:<26} univariate: article {paper_t3[k][0]:<24} dataset {fmt(b[0], s[0], p[0])}")
    print(f"  {'':<26} multivariate: article {paper_t3[k][1]:<21} dataset {fmt(bm[i], sm[i], pm[i])}")

print("\n5. Rounding, bounds and derived columns (no generator)")
print(f"  Age is an integer in every row: {bool(np.all(age == np.round(age)))}; range {age.min():.0f}-{age.max():.0f}")
print(f"  BMI has one decimal in every row: {bool(np.all(np.abs(bmi * 10 - np.round(bmi * 10)) < 1e-6))}; "
      f"minimum {bmi.min():.1f}, rows at the minimum {int((bmi == bmi.min()).sum())}, next lowest value {np.sort(bmi)[int((bmi == bmi.min()).sum())]:.1f}")
da, ds = det[mon == "Active"], det[mon == "Spontaneous"]
print(f"  Detection_Time (ADR rows): minimum {np.nanmin(det):.1f}; active rows printed as 1.0: {int((da == 1.0).sum())}; "
      f"spontaneous minimum {ds.min():.1f}")
print(f"  Age_Group equals (Age >= 65) in {int((num('Age_Group') == (age >= 65)).sum())} of {N} rows")
print(f"  Concomitant_Drugs values: {sorted(set(int(v) for v in num('Concomitant_Drugs')))}; the article's reported 'concomitant use of >=3' "
      f"rows: {int((num('Concomitant_Drugs') >= 3).sum())}")
print(f"  missing BMI cells: {int(np.isnan(bmi).sum())} (supplementary Table S3 gives BMI missingness 1.3%)")

print("\n6. Cumulative shares printed in the article's Results text vs the intervals the dataset allows")
print("   (thresholds.csv, written by replay.py: the draw cut-off between two options must lie in the interval)")
thr = {(r["column"], r["after_option"]): (float(r["highest_draw_at_or_below"]), float(r["lowest_draw_above"]))
       for r in csv.DictReader(open(HERE / "thresholds.csv", encoding="utf-8"))}
# printed percentages (Results, 'Baseline characteristics' and 'Overall incidence of ADRs'), in the column's option order
printed = [
    ("Sex", "Male", [56.4]),
    ("Cancer_Type", "Lung", [31.7]),
    ("Cancer_Type", "Breast", [31.7, 23.5]),
    ("Cancer_Type", "Gastric", [31.7, 23.5, 18.5]),
    ("Therapy_Type", "Chemotherapy", [40.4]),
    ("Therapy_Type", "Targeted", [40.4, 28.2]),
    ("Therapy_Type", "Immunotherapy", [40.4, 28.2, 19.6]),
    ("ADR", "0", [100 - 37.0]),
]
inside = 0
for c, opt, parts in printed:
    cum = sum(parts) / 100
    lo, hi = thr[(c, opt)]
    ok = lo < cum <= hi
    inside += ok
    print(f"  {c:<13} cumulative share through '{opt}': {cum:.3f}   allowed ({lo:.5f}, {hi:.5f}]   inside: {ok}")
print(f"  {inside} of {len(printed)} cumulative shares printed in the article lie inside their interval")
