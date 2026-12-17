# `config.py` – project configuration

**Purpose.** Single place for paths, constants, column-name dictionaries and the colour palette.
Every other module imports it as `from . import config as cfg`, so changing a path, the random
seed or a colour requires editing one file only. Importing the module has no side effects (it
creates no folders); folders are created by `ensure_dirs()`.

File length: 65 lines. Dependencies: `pathlib` only.

## Line-by-line walkthrough

| Lines | Code | What it does |
|---|---|---|
| 1–5 | module docstring | Describes the module (shown by `help(config)` and by the IDE). |
| 6 | `from __future__ import annotations` | Allows modern type-hint syntax such as `list[str] \| None`. |
| 8 | `from pathlib import Path` | Object-oriented paths that work on Windows and Linux alike (`/` joins path parts). |
| 11 | `ROOT = Path(__file__).resolve().parents[1]` | Project root. The file is `analiza_danych/config.py`, so `parents[0]` is `analiza_danych` and `parents[1]` is the project folder. Every path below is therefore independent of the current working directory. |
| 12–13 | `DATA_RAW`, `DATA_PROC` | `data/raw` (input files) and `data/processed` (cleaned CSVs written by the code). |
| 14 | `OUT = ROOT / "outputs"` | Root of all generated output. |
| 15–20 | `FIG_HEART`, `TABLES`, `DB_DIR`, `SQL_DIR`, `ZADANIE2_DIR`, `ZADANIE3_DIR` | Sub-folders of `outputs/`: charts, CSV tables, the SQLite file, the SQL script, results of tasks 2 and 3. |
| 22 | `CLEVELAND_RAW` | The raw UCI file `processed.cleveland.data` (no header, 303 rows). |
| 23 | `OSRODKI_CSV` | The cleaned 4-centre file used in Task 3 (899 rows). |
| 24 | `SPRZEDAZ_SKLEPU_CSV` | The shop-sales file used in Task 2 (20 rows, deliberately dirty). |
| 26–29 | `DB_PATH`, `SQL_SCRIPT`, `RESULTS_JSON`, `BIG_TEST_CSV` | Output files: the database, the exported SQL script, the JSON with all numbers, and the temporary big CSV of the Big Data stage (deleted after use). |
| 32–35 | `ensure_dirs()` | Creates every output directory; `mkdir(parents=True, exist_ok=True)` creates missing parents and does not fail if the folder already exists. Called at the start of each stage. |
| 39 | `SEED = 42` | Random seed for the train/test split, models and cross-validation – makes ML results reproducible. |
| 41–42 | `COLS_UCI` | The 14 original UCI column names in file order (the Cleveland file has no header row). |
| 44–48 | `NAZWY_PL` | Rename map from UCI names to Polish project names (`age → wiek`, `cp → typ_bolu` …). The last two entries (`source → osrodek`, `target → choroba`) are needed only for the 4-centre file. |
| 50–51 | `BINS_WIEKU`, `ETYKIETY_WIEKU` | Age-group edges `[0, 44, 54, 64, 120]` and labels `do 44`, `45–54`, `55–64`, `65+` (for `pd.cut`; right edge inclusive, so 44 belongs to the first group). |
| 53–55 | `OPIS_PLEC`, `OPIS_BOLU`, `OPIS_CHOROBY` | Code → label dictionaries: sex (0/1), chest-pain type (1–4), disease status (0/1). |
| 57 | `KOLUMNY_LICZBOWE` | Five numeric columns used in descriptive statistics and Mann–Whitney tests. |
| 58–59 | `KOLUMNY_KORELACJI` | The 10 columns of the correlation matrix (numeric + binary + `choroba`). |
| 61–65 | `C_BRAK`, `C_CHORY`, `C_K`, `C_M`, `TXT`, `GRID` | Colour palette: blue = no disease, orange = disease, violet = women, green = men, plus text and grid colours. |

## How to change things
- Different seed → line 39.
- New input file → add a path constant next to lines 22–24 and use it in the loader.
- Different age groups → lines 50–51 **and** the `zakresy` list in `database.utworz_baze` (it repeats the numeric ranges).
