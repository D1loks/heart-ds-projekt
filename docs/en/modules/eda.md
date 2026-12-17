# `eda.py` – exploratory data analysis (Task 3 / Stage 3)

**Purpose.** Pandas + NumPy + SciPy analysis of the patients. Two entry points:
`przeprowadz_eda(df)` for the Cleveland data (303 rows, the project's main analysis) and
`eda_osrodki(df)` for the 4-centre data (899 rows, Task 3). Every function returns a plain dict
which ends up in `outputs/results.json`. File length: 204 lines. Depends on `numpy`, `pandas`,
`scipy.stats`, `config`, `utils.pct1`, `utils.r_up`.

## Line-by-line walkthrough

| Lines | Code | What it does |
|---|---|---|
| 1–6 | docstring | Explains the two entry points. |
| 9–14 | imports | `numpy`, `pandas`, `scipy.stats`, `config`, the rounding helpers. |
| 18–30 | `agreguj(g)` | Takes a **grouped** object (`df.groupby(...)`). Named aggregation (24–26) gives `liczba` (row count), `chorzy` (sum of the 0/1 column), `odsetek_chorych` (custom function `pct1`) and the means of age, blood pressure, cholesterol and max heart rate. Lines 27–29 round every `sr_*` column half-up so the numbers equal SQLite's `ROUND(AVG())`. |
| 33–37 | `tabele_grupowe(df)` | Three aggregation tables with the same function: by sex, by age group (`observed=False` keeps empty categories), and by sex × age group. |
| 41–46 | `test_chi2(a, b)` | Pearson χ² test of independence. `pd.crosstab` builds the contingency table; `chi2_contingency(..., correction=False)` runs it without Yates' correction; Cramér's V = √(χ² / (N·(min(rows, cols) − 1))) measures effect size. Returns `chi2`, `dof`, `p`, `V_Cramera`. |
| 49–57 | `testy_mann_whitney(df, kolumny)` | For each numeric column compares sick (`x1`) and healthy (`x0`) patients with the non-parametric Mann–Whitney U test (two-sided); NaN are dropped first. Output: medians, U, p and a flag `p < 0.05`. |
| 61–77 | `operacje_numpy(df)` | NumPy demonstration. 63–66: columns to arrays; 67: Pearson r (age vs max heart rate) from the correlation matrix; 68: z-score of cholesterol (sample std, `ddof=1`); 69: `np.where` – a two-way flag "high blood pressure and cholesterol"; 70: `np.select` – three blood-pressure categories (<120, <140, otherwise); 71: `np.polyfit(w, hr, 1)` – slope and intercept of a straight line; 72–77: results dict (mean, median, std, percentiles 25/50/75/95, number of |z| > 3, category counts, line coefficients). |
| 81–86 | `przeprowadz_eda` docstring | Lists what the full analysis covers. |
| 87–88 | | `num` = the five numeric columns; `R` = result dict. |
| 90–96 | **filtering** | Four filters: men aged ≥ 55 and sick (72), cholesterol > 240 and blood pressure ≥ 140, women aged ≥ 60 via `df.query` (39), asymptomatic and sick. Only the counts are stored. |
| 98–102 | **sorting** | Top-5 cholesterol (`sort_values(descending)`) and the 5 youngest sick patients (sort by age ascending, cholesterol descending). |
| 104–108 | **aggregations** | Three tables from `tabele_grupowe`, converted to records (the categorical age group is cast to `str` for JSON). |
| 110–119 | **descriptive statistics** | 111–112: mean/median/std/min/max/sum of the numeric columns (transposed, rounded half-up); 113–114: mean/median/std split by disease status; 115–119: for six categorical columns the count and percentage of sick patients in each category. |
| 121–126 | **correlations** | 122: Pearson matrix (returned for the heatmap); 123: correlations with `choroba` sorted by absolute value; 124: the same with Spearman; 126: age vs heart rate. The strongest is the number of vessels, r = 0.46. |
| 128–138 | **NumPy and tests** | NumPy block; χ² for sex × disease (χ² = 23.22, p < 0.001, V = 0.28) and age group × disease; Mann–Whitney for 6 variables; Spearman ρ between age and disease separately for women and men (loop 133–137). |
| 139 | `return R, corr` | Results and the correlation matrix. |
| 143–145 | `eda_osrodki` | 4-centre analysis; this data set **contains NaN** (e.g. 202 missing cholesterol values), so pandas methods skip them and NumPy uses the `nan*` functions. |
| 147 | | Starts `R` with row count, column count and NaN per column. |
| 149–154 | filtering | Patients over 60; chest-pain type 4 (485 patients, 78.6 % sick); cholesterol > 240 and pressure > 140 (86, 69.8 % sick); sick women. |
| 156–157 | sorting | Eight oldest patients (NaN sort last). |
| 159–163 | aggregation | `agg(["mean","median","min","max"])` on four columns; number and percentage of sick patients (495, 55.1 %). |
| 165–172 | `groupby` | Sick share by sex, by chest-pain type (count, share, mean age, heart rate, cholesterol), by `num` level and by centre. |
| 174–180 | describe + IQR | `describe()` on 11 columns; 177–180: cholesterol outliers by the IQR rule (23 values). |
| 182–188 | correlations | Correlations with `choroba`; 186–188 – the five strongest pairs: the upper triangle is selected with `np.triu`, flattened with `stack()` and sorted by absolute value. |
| 190–204 | NumPy with NaN | 191–193: columns as `float` arrays; 194: nested `np.where` classifies cholesterol as *Brak / Wysoki / Norma*; 195: heart rate as % of the age-predicted maximum (220 − age); 198–203: `nanmean`, `nanstd`, `nanmedian`, `nanpercentile`, mean heart rate for sick/healthy via a boolean mask (`~` negates it), and the sick share among high vs normal cholesterol. |
