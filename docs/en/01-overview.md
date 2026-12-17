# 1. Overview

## Goal
Investigate which factors are associated with heart disease in the UCI *Heart Disease* data
(Cleveland subset, 303 patients) – with attention to differences between women and men in age
groups – and build an **educational** classification model.

## What the application does
1. **Task 1** – describes the data set (source, variables, research questions).
2. **Task 2** – cleans a deliberately dirty shop-sales file (gaps, repeated purchases, spelling variants,
   invalid values, an outlier) and writes a before/after report.
3. **Task 3** – explores a second data set (899 patients from four centres) with Pandas and NumPy.
4. **Task 4** – draws six charts of shop sales (Matplotlib + Seaborn).
5. **Task 5** – designs the relational database `sklep_internetowy` (5 tables, ERD, sample data), writes the file `sklep_internetowy.sql` and runs 13 SQL queries.
6. **Laboratory 6** – advanced analysis: linear regression, decision tree and random forest on the project's own data (maximum heart rate), four Iris classifiers, 5-fold cross-validation, `GridSearchCV` and prediction functions.
7. **Stages 1–2** – loads and cleans the Cleveland data, adds derived columns.
8. **Stage 3** – filters, sorts, aggregates, correlations, χ² and Mann–Whitney tests, NumPy operations.
9. **Stage 4** – seven charts.
10. **Stage 5** – a seven-table SQLite database and 13 SQL queries.
11. **Stage 6** – four classifiers compared with cross-validation, a tuned random forest, subgroup analysis.
12. **Stage 7** – memory and speed on up to 3 million (simulated) rows; Pandas vs `chunksize` vs Polars vs Dask.

## Technologies
| Area | Library |
|---|---|
| Data | `pandas`, `numpy`, `scipy` |
| Charts | `matplotlib`, `seaborn` |
| Machine learning | `scikit-learn` |
| Database | `sqlite3` (standard library) |
| Big data (optional) | `polars`, `dask` |
| Tests | `pytest` |

## Design principles
- **Logic in a package, thin front-ends around it.** All computation is in `analiza_danych/`; `main.py`
  and `zadania/*.py` only call it and print.
- **One source of numbers.** Every stage stores its results in `outputs/results.json`; the Word report
  quotes that file.
- **Reproducible.** Fixed seed (`SEED = 42`) and no hidden state; the database and results file are rebuilt on each full run.
- **Cross-platform.** Paths via `pathlib`; the memory measurement has a Windows, a Linux and a macOS branch.
- **Safe with data.** Input data is never overwritten; cleaning returns new frames and files.
- **Tested.** 36 tests lock the numbers quoted in the report.
