# Reproducing data in "Active monitoring vs. spontaneous reporting of antineoplastic drug–related adverse drug reactions: evidence from the Chinese hospital pharmacovigilance system" with a random number generator

**Summary**
- The paper's supplementary spreadsheet `Table2.xlsx` (500 patients, 16 columns) is reproduced cell for cell by one NumPy program seeded with `np.random.seed(42)`: **5,400 drawn cells, 500 derived `Age_Group` cells and 1,600 "None"/empty cells** that the recipe masks, with no mismatch.
- The recipe draws the columns one after another from a single stream, with no gaps: `np.random.choice` for the categorical columns and `np.random.normal` for Age, BMI and the detection times.
- The paper presents the cohort as 500 real patients from one hospital, with ethics approval and written consent. It does not say any value was simulated, and a supplementary R script reads the same columns from a file called `CHPS_ADR_RawData.xlsx`.
- The paper's own summaries do not match the spreadsheet (for example 185 ADRs in the text against 180 in the data, and the odds ratios of Table 3), but its Age and detection-time summaries equal the generator's parameters (58.7 ± 9.6; 4.2 ± 1.6; 10.7 ± 2.4).

## Paper

Hao Jing, Du Jie, Wang Zhong, Ma Xiao, Zhang Qingxuan, Li Sha, Zhang Shuai, Xiao Yunyan, Lv Mingxiao, Liu Yahui (names as listed in Europe PMC). "Active monitoring vs. spontaneous reporting of antineoplastic drug–related adverse drug reactions: evidence from the Chinese hospital pharmacovigilance system." *Frontiers in Health Services* 2026; 5: 1741402. [doi:10.3389/frhs.2025.1741402](https://doi.org/10.3389/frhs.2025.1741402) · [Europe PMC](https://europepmc.org/article/PMC/PMC12872567).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

`Table2.xlsx` (one sheet, `Sheet1`) is one of three supplementary files, with `Table1.docx` (Supplementary Tables S1–S4) and `Datasheet1.pdf` (an R script). `table2_xlsx.csv` is the sheet, transcribed cell for cell (checked against the workbook): 500 rows, columns `ID, Sex, Age, BMI, Cancer_Type, Therapy_Type, Concomitant_Drugs, Hepatic_Renal_Dysfunction, Duration_≥14d, ADR, ADR_Severity, ADR_Type, Monitoring_Type, Detection_Time, Outcome, Age_Group`. The 320 patients without an ADR have "None" in four columns and an empty `Detection_Time`.

What the paper says about the data:
- Methods, *Study design and setting*: "This retrospective cohort study was conducted at Xingtai People's Hospital, a tertiary general hospital in Hebei Province, China, using routinely collected data from the CHPS." Also: "No random sampling or convenience sampling was conducted; the final sample of 500 patients reflects the entire eligible population during the study period."
- Methods, *Data sources*: "All data were obtained from the Chinese Hospital Pharmacovigilance System (CHPS), which integrates multi-dimensional information from electronic health records."
- Ethics statement: "The participants provided their written informed consent to participate in this study."
- Data availability statement: "The original contributions presented in the study are included in the article/Supplementary Material, further inquiries can be directed to the corresponding author."
- `Datasheet1.pdf` (supplementary R script) reads `CHPS_ADR_RawData.xlsx` and uses the columns `Sex`, `Cancer_Type`, `ADR`, `ADR_Severity`, `Monitoring_Type`, `Age_Group`, `Concomitant_Drugs` and `Duration_≥14d` of this sheet.
- Nothing in the article or its supplementary files says that values were simulated, generated or randomised.

## Finding

One stream, `np.random.RandomState(42)`, drawn in this order, reproduces every cell:

```python
import numpy as np
rs = np.random.RandomState(42)                      # np.random.seed(42)
sex  = rs.choice(["Male", "Female"], 500, p=[0.565, 0.435])
age  = rs.normal(58.7, 9.6, 500)                    # printed rounded to an integer
bmi  = np.maximum(17.0, rs.normal(24.3, 3.2, 500))  # printed to 1 decimal
for name in ["Cancer_Type", "Therapy_Type", "Concomitant_Drugs", "Hepatic_Renal_Dysfunction",
             "Duration_≥14d", "ADR", "ADR_Severity", "ADR_Type", "Monitoring_Type"]:
    column[name] = rs.choice(options[name], 500, p=P[name])    # all 500 rows, in this order
det_active = np.maximum(1.0, rs.normal(4.2, 1.6, 500))        # kept where Monitoring_Type == "Active"
det_spont  = rs.normal(10.7, 2.4, 500)                        # kept where "Spontaneous"
outcome = rs.choice(["Recovery", "Sequelae", "Hospitalization", "Discontinuation", "Death"], 500,
                    p=[0.60, 0.20, 0.10, 0.08, 0.02])
# ADR_Severity, ADR_Type, Monitoring_Type, Outcome and Detection_Time are kept only where ADR == 1
# ID is the row counter; Age_Group = (rounded Age >= 65)
```

- **Numeric columns.** `Age` is `normal(58.7, 9.6)` rounded to an integer. `BMI` is `normal(24.3, 3.2)` to one decimal, with a floor of 17.0 (6 draws below 17.0 are printed as 17.0). `Detection_Time` is `normal(4.2, 1.6)` for Active rows, floored at 1.0 (5 draws are printed as 1.0), and `normal(10.7, 2.4)` for Spontaneous rows, to one decimal.
- **Categorical columns.** Each is `np.random.choice(options, 500, p=...)`. The data fix only an interval for each cut-off between two options (26 cut-offs, listed in `thresholds.csv`); `replay.py` uses one round value inside each interval, and any other value inside it gives the same output.
- **Masked rows.** The four conditional columns and the two detection-time blocks are drawn for all 500 rows, so the stream has no gap, and the draws are discarded where `ADR == 0`.
- **Stream.** The blocks follow each other with no gap from word 0 to word 16,099 (see Technical notes).
- `Age_Group` takes no draws. The paper does not say these values were simulated.

Run `python replay.py` (NumPy only). It regenerates every cell, writes `compare.csv` and `thresholds.csv`, and exits non-zero on any mismatch. The last line it prints is:

    5400 of 5400 drawn cells reproduced exactly (9 columns x 500 rows + 5 columns x 180 ADR rows); 500 of 500 derived Age_Group cells; 1600 of 1600 masked cells.

Per column: 500 of 500 for the nine columns drawn for every patient, 180 of 180 for the five conditional ones.

## Published vs generated values

First five and last two patients, from `compare.csv` (generated values rounded as printed; "–" means the cell is not drawn because the patient has no ADR). `compare.csv` holds all 500 rows with the unrounded generator output and the difference.

<table>
<tr><th rowspan="2">ID</th><th colspan="2">Sex</th><th colspan="2">Age</th><th colspan="2">BMI</th><th colspan="2">Cancer_Type</th><th colspan="2">Therapy_Type</th><th colspan="2">Concomitant_Drugs</th><th colspan="2">ADR</th><th colspan="2">Monitoring_Type</th><th colspan="2">Detection_Time</th><th colspan="2">Outcome</th></tr>
<tr><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th></tr>
<tr><td>1</td><td>Male</td><td>Male</td><td>62</td><td>62</td><td>26.2</td><td>26.2</td><td>Gastric</td><td>Gastric</td><td>Combination</td><td>Combination</td><td>5</td><td>5</td><td>1</td><td>1</td><td>Active</td><td>Active</td><td>3.9</td><td>3.9</td><td>Discontinuation</td><td>Discontinuation</td></tr>
<tr><td>2</td><td>Female</td><td>Female</td><td>77</td><td>77</td><td>23.2</td><td>23.2</td><td>Gastric</td><td>Gastric</td><td>Chemotherapy</td><td>Chemotherapy</td><td>1</td><td>1</td><td>0</td><td>0</td><td>None</td><td>–</td><td>–</td><td>–</td><td>None</td><td>–</td></tr>
<tr><td>3</td><td>Female</td><td>Female</td><td>68</td><td>68</td><td>26.2</td><td>26.2</td><td>Lung</td><td>Lung</td><td>Targeted</td><td>Targeted</td><td>5</td><td>5</td><td>0</td><td>0</td><td>None</td><td>–</td><td>–</td><td>–</td><td>None</td><td>–</td></tr>
<tr><td>4</td><td>Female</td><td>Female</td><td>53</td><td>53</td><td>27.8</td><td>27.8</td><td>Breast</td><td>Breast</td><td>Chemotherapy</td><td>Chemotherapy</td><td>5</td><td>5</td><td>1</td><td>1</td><td>Active</td><td>Active</td><td>5.0</td><td>5.0</td><td>Recovery</td><td>Recovery</td></tr>
<tr><td>5</td><td>Male</td><td>Male</td><td>50</td><td>50</td><td>26.9</td><td>26.9</td><td>Lung</td><td>Lung</td><td>Targeted</td><td>Targeted</td><td>3</td><td>3</td><td>0</td><td>0</td><td>None</td><td>–</td><td>–</td><td>–</td><td>None</td><td>–</td></tr>
<tr><td>499</td><td>Female</td><td>Female</td><td>65</td><td>65</td><td>26.7</td><td>26.7</td><td>Lung</td><td>Lung</td><td>Immunotherapy</td><td>Immunotherapy</td><td>2</td><td>2</td><td>0</td><td>0</td><td>None</td><td>–</td><td>–</td><td>–</td><td>None</td><td>–</td></tr>
<tr><td>500</td><td>Female</td><td>Female</td><td>76</td><td>76</td><td>25.3</td><td>25.3</td><td>Lung</td><td>Lung</td><td>Chemotherapy</td><td>Chemotherapy</td><td>1</td><td>1</td><td>0</td><td>0</td><td>None</td><td>–</td><td>–</td><td>–</td><td>None</td><td>–</td></tr>
</table>
The rngdetect screen, run on the spreadsheet alone, flagged three columns: Age (500 values), BMI (494 of 500, six held at the 17.0 floor) and Concomitant_Drugs (456 of 500). Its replay kit reproduced 1,420 of 1,450 claimed values at the printed precision; the other 30 were within one unit. Those 30 are in `Concomitant_Drugs`: the kit models the column as a straight-line map of one uniform draw per row, while the integers come from a probability-weighted lookup (`np.random.choice` with `p`), whose steps are not equally spaced. With that lookup, all 500 `Concomitant_Drugs` cells reproduce, and so do 11 further columns the screen did not flag.

## Supporting observations (`python checks.py`)

1. **The paper's Age and detection-time summaries equal the generator's parameters, not the dataset's statistics.** Results text: mean age "58.7 ± 9.6" (Table 1: 58.73 ± 9.58); Table 5: "4.2 ± 1.6" (active) and "10.7 ± 2.4" days (spontaneous). The recipe uses the same numbers. The dataset's own values are 58.76 ± 9.71, 4.13 ± 1.67 and 10.84 ± 2.13.
2. **The paper's categorical shares fall inside the cut-off intervals.** The cumulative shares printed in the Results text (sex 56.4%; cancer type 31.7, 55.2, 73.7%; therapy 40.4, 68.6, 88.2%; no ADR 63.0%) all lie inside the intervals the data allow for the matching cut-offs (8 of 8; section 6 of the checks output).
3. **Many summaries in the article disagree with the spreadsheet.** Male/female 280/220 against 278/222; breast cancer 118 against 105; chemotherapy 202 against 213; ADRs 185 against 180; severe ADRs 52 against 55; ADRs found by active monitoring / spontaneous reporting 160/50 against 146/34; Table 2 (severe ADRs): 18 hospitalizations, 12 discontinuations and 5 deaths against 7, 6 and 1 in the data. Full list: checks, section 2.
4. **Table 3 cannot be recomputed from the spreadsheet.** A logistic regression of `ADR` on the six covariates of the supplementary R script gives, for "Age ≥65", an OR of 1.18 (95% CI 0.79–1.77, P = 0.410) against 1.78 (1.11–2.87) in Table 3. In the multivariate model no covariate has a raised odds ratio with P < 0.05; hepatic/renal dysfunction is significant in the opposite direction (OR 0.61, 0.38–0.98, P = 0.041, against 1.90, 1.07–3.38 in Table 3).
5. **Table 1 does not agree with itself.** Its percentages do not equal count / 500 (male 280 is printed as 56.42%; 280/500 is 56.00%), the therapy counts add up to 501, breast cancer is 118 overall but 121 among women, and the cancer-type counts of the male and female columns add up to 278 and 221, not 280 and 220.
6. **Rounding and bound patterns.** Age is an integer in all 500 rows; BMI has one decimal and a minimum of exactly 17.0 held by 6 rows, the next value being 17.3; Age_Group equals "Age ≥ 65" in 500 of 500 rows; the dataset has no missing BMI, against 1.3% in supplementary Table S3.

## Not explained

- **The probabilities of the categorical columns.** Only the intervals in `thresholds.csv` are determined; the authors' own values, if any, are unknown. Observation 2 shows the printed Results shares fit the intervals for 8 cut-offs.
- **The disagreement between the article's summaries and the spreadsheet** (observations 3–5). Possible explanations include a spreadsheet that is not the analysed dataset, an earlier or placeholder version, or summaries computed elsewhere. The repository cannot tell these apart.
- **Columns the article uses but the sheet lacks**, such as cardiovascular disease (Table 3), and the Table 4 (signal detection), Table 5 and Table 6 values. Europe PMC's six JATS tables were screened and had no hits (`forensic_review_rng/run_meta.json`); no further test of them was made.
- **The 1.3% BMI missingness** reported in supplementary Table S3 while no BMI is missing.

## Open checks

- No earlier version of the work (thesis, preprint, conference paper) was searched for.
- The raw patient records are not available, so nothing here can say whether the hospital data exist or differ from the spreadsheet.
- Whether other supplementary or figure data (Figures 1–5) continue the stream after word 16,099 was not tested.

## Technical notes

- Stream positions are counted in 32-bit Mersenne Twister words from `np.random.seed(42)`. `replay.py` prints them. Each `choice` of 500 draws takes 500 doubles = 1,000 words. `normal` is the legacy polar method, which rejects some pairs, so Age takes words 1,000–2,287 (1,288 words), BMI 2,288–3,571, Active detection times 12,572–13,859 and Spontaneous 13,860–15,099. All other blocks take 1,000 words: Sex 0–999, then Cancer_Type, Therapy_Type, Concomitant_Drugs, Hepatic_Renal_Dysfunction, Duration_≥14d, ADR, ADR_Severity, ADR_Type and Monitoring_Type at 3,572–12,571, and Outcome 15,100–16,099.
- The "Generator details" table below counts positions in draws of each kind (for example normal values), so its numbers differ from the word counts here; it also models each column on its own, which is why it lists 426 of 456 for Concomitant_Drugs.
- `choice(options, n, p)` is `cdf.searchsorted(random_sample(n), side="right")` with `cdf = cumsum(p)`; `replay.py` checks that this lookup and `np.random.choice` give the same output.
- `screen/` holds the `rngdetect screen` output for the three `Detection_Time` columns on their own (all, Active rows, Spontaneous rows). It finds no hit, because the detection times come from two interleaved blocks with masked rows; they are reproduced only inside the full program.

## Status

- Found with `rngdetect` version 0.1.0 (Europe PMC table screen, supplementary spreadsheet, 2026-11-11).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper
presents as data or results exactly from a standard random-number generator with a
well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
authors probably used that language), so you do not need to trust any detection tool: run
them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and
this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
cell it reports as reproduced equals the published value, and any published cell that does
not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's
output. It does not show how they got there. There can be innocent explanations, such as a
placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
anonymisation. The sections above state what the paper says about the values and what is
still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Table2.xlsx [Sheet1], column 'Age' | `np.random.seed(42)`, then `np.random.normal(58.7, 9.6, 886)` | — | 386–885 | 500 of 500 |
| F1B2 | Table2.xlsx [Sheet1], column 'BMI' | `np.random.seed(42)`, then `np.random.normal(24.3, 3.2, 1386)` | — | 886–1385 | 494 of 494 |
| F1B3 | Table2.xlsx [Sheet1], column 'Concomitant_Drugs' | `np.random.seed(42)`, then `0.38794877941491357 + 4.228956232161308 * np.random.random_sample(3286)` | `rng(42)`, then `0.38794877941491357 + 4.228956232161308 * rand(3286, 1)` | 2789–3285 | 426 of 456 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `table2_xlsx.csv` | the supplementary spreadsheet `Table2.xlsx`, transcribed |
| `replay.py` | regenerates every cell with NumPy; writes `compare.csv` and `thresholds.csv`; exits non-zero on a mismatch |
| `checks.py` | recomputes the paper's summaries from the spreadsheet and checks rounding and bound patterns |
| `compare.csv` | published, generated and difference for every cell |
| `thresholds.csv` | the interval of each cumulative probability allowed by the data |
| `screen/` | `rngdetect screen` output for the Detection_Time columns |
| `requirements.txt` | `numpy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding statement). "The author(s) declared that financial support was not received for this work and/or its publication."
