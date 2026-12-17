# 3. Architecture

## Folder structure
```
projekt_choroby_serca/
├── main.py                 command-line entry point
├── requirements.txt, pytest.ini, README.md
├── analiza_danych/         the package: all logic
│   ├── config.py           paths, constants, palette          (no dependencies)
│   ├── utils.py            rounding, JSON, logging, chart saving
│   ├── cleaning.py         generic cleaning functions
│   ├── sales.py            shop-sales cleaning (uses cleaning)
│   ├── heart_data.py       loading/preparing heart data (uses cleaning)
│   ├── profil.py           dataset description
│   ├── eda.py              statistics, tests, NumPy
│   ├── visualization.py    7 charts
│   ├── database.py         SQLite + SQL
│   ├── sklep.py            sklep_internetowy database + ERD + SQL (task 5)
│   ├── lab6.py             regression, classification, CV, tuning (laboratory 6)
│   ├── modeling.py         Scikit-learn
│   ├── bigdata.py          memory and scaling
│   └── pipeline.py         calls the stages in order
├── zadania/                stand-alone scripts for tasks 1–5 and Lab 6
├── tests/                  pytest
├── data/raw/               input data (never modified)
├── data/processed/         cleaned CSVs written by the code
├── docs/                   Word report + this documentation
└── outputs/                charts, tables, database, SQL script, results.json
```

## Layers
```
          main.py            zadania/*.py             tests/
              │                   │                     │
              └────────────┬──────┴─────────────────────┘
                           ▼
                      pipeline.py            ← orchestration
                           │
   ┌──────────┬────────────┼────────────┬────────────┬───────────┐
   ▼          ▼            ▼            ▼            ▼           ▼
heart_data   eda     visualization   database    modeling     bigdata     sales   sklep   lab6
  profil                                                                  (cleaning)
   └──────────┴────────────┴────────────┴────────────┴───────────┘
                           ▼
                  utils.py   config.py        ← shared foundation
```
Rule: **a lower layer never imports a higher one.** `config` imports nothing from the project;
`utils` imports only `config`; analysis modules import `config`/`utils`/`cleaning`; only `pipeline` imports the analysis modules.

## Data flow of the main pipeline
```
processed.cleveland.data ──► wczytaj_cleveland ──► przygotuj_cleveland ──► df (303 × 19)
                                                                           │
        ┌──────────────────────┬─────────────────────┬────────────────────┼───────────────┐
        ▼                      ▼                     ▼                    ▼               ▼
  przeprowadz_eda      generuj_wykresy       utworz_baze + SQL   uruchom_klasyfikacje  uruchom_bigdata
  (results + corr)     (7 PNG)               (heart.db, 13 CSV)  (3 PNG + metrics)     (tables)
        └──────────────────────┴─────────────────────┴────────────────────┴───────────────┘
                                         ▼
                              outputs/results.json

zadanie5 ──► sklep.uruchom_sklep ──► outputs/sklep_internetowy/ (.sql, .db, ERD, 13 CSV) + results.json
lab6     ──► lab6.uruchom_lab6   ──► outputs/lab6/ (6 PNG, 3 CSV) + results.json
```

## Design decisions
| Decision | Reason |
|---|---|
| Functions return dicts, `pipeline` saves them | analysis stays testable without files |
| `results.json` is merged (`dict.update`), not overwritten | one stage can be re-run alone |
| `round_half_up` instead of `round` | pandas and SQLite must give identical tables (see `utils.md`) |
| Business-key duplicate detection | repeated purchases differ in `id` and date; `duplicated()` alone finds none |
| Outliers reported, not deleted | extreme values (a 4 500 PLN bicycle, cholesterol 564) are real |
| `Pipeline` + `ColumnTransformer` | scaling learned from training data only → no leakage |
| The task 5 database is built from text SQL scripts | the same text is run in SQLite and saved as `sklep_internetowy.sql`, so the file and the results can never differ |
| Lab 6 puts imputation, encoding and scaling inside `Pipeline` | the transformers are fitted on training data only (inside every CV fold too) – no leakage |
| Model chosen by CV ROC AUC | test set has only 61 rows – too noisy for selection |
| Big Data measured in separate processes | peak RAM of one method must not include another's |
| `Agg` backend only when headless | works on servers and still shows windows on a desktop |
| Output folders created by `ensure_dirs()`, not at import | importing a module has no side effects |
