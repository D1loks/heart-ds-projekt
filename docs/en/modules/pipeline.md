# `pipeline.py` – orchestration of the stages

**Purpose.** Every project stage is a separate function; `uruchom_wszystko` chains them. The module
contains no analysis logic – it only calls the other modules, logs progress and stores results in
`outputs/results.json`, the single source of numbers for the documentation. File length: 147 lines.

## Data flow
```
etap_przygotowanie ──► df ──► etap_eksploracja ──► corr ──► etap_wizualizacja
                         │
                         ├──► etap_sql
                         ├──► etap_ml
                         └──► etap_bigdata
zadanie2(), zadanie3(), zadanie5() and laboratorium6()  are independent of the Cleveland data frame
```

## Line-by-line walkthrough

| Lines | Code | What it does |
|---|---|---|
| 1–4 | docstring | Role of the module. |
| 8–14 | imports | `time`, `pandas`, all stage modules, `config`, `get_logger`, `load_json`, `save_json`, `setup_style`. |
| 16 | `log = get_logger()` | Module logger. |
| 19–23 | `_zapisz(wyniki)` | **Merges** new results into the existing `results.json` (`dict.update`) – this makes it possible to run a single stage without erasing the others. |
| 26–36 | `etap_przygotowanie` | Stages 1–2. Creates folders, loads the raw file, `przygotuj_cleveland`, saves `heart_raw.csv`/`heart_clean.csv`, adds the dataset profile, logs, stores results. Returns `(raw, df, report)`. |
| 39–45 | `etap_eksploracja(df)` | Stage 3: `eda.przeprowadz_eda`, writes the sex × age table to CSV, stores results. Returns results and the correlation matrix. |
| 48–53 | `etap_wizualizacja(df, corr, show)` | Stage 4: seven charts; stores the data of charts 3 and 4. |
| 56–64 | `etap_sql(df)` | Stage 5: builds the database, counts rows, runs the foreign-key check, runs 13 queries, **closes the connection**. |
| 67–73 | `etap_ml(df, show)` | Stage 6: classification; logs the best model. |
| 76–81 | `etap_bigdata(df, mnozniki)` | Stage 7. |
| 84–91 | `zadanie2()` | Task 2: load → clean → write CSV + report → store the report. |
| 94–103 | `zadanie3()` | Task 3: loads the 4-centre data, runs `eda_osrodki`, writes six result tables as `;`-separated CSV, stores results. |
| 106–113 | `zadanie5()` | Task 5: `sklep.uruchom_sklep()` builds the `sklep_internetowy` database, runs 13 queries, writes the `.sql` file and the ERD; the returned dict (row counts, first rows of each result) is stored under the key `zadanie5`; logs the table sizes. |
| 116–124 | `laboratorium6()` | Laboratory 6: `lab6.uruchom_lab6()` runs the six tasks (regression on the own data, Iris classification, cross-validation, GridSearchCV, predictions), the returned dictionary is stored under the key `lab6`; logs the best regressor and the tuned KNN parameters. |
| 127–144 | `uruchom_wszystko` | Starts a timer; **deletes the old `results.json`** (131) so results come from this run only; runs task 2, task 3, task 5, laboratory 6, stages 1–6 and (if the multiplier list is not empty) stage 7; logs the total time (≈ 22 s on Linux, ≈ 43 s on the author's Windows PC); returns the JSON contents. |
| 147 | `setup_style()` | Applies the chart style once, at import. |
