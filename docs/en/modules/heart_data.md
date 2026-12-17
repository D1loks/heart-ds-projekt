# `heart_data.py` – loading and preparing the heart-disease data

**Purpose.** Reads the Cleveland file (303 patients, project data) and the 4-centre file (899
patients, task 3), cleans them and adds derived columns. File length: 124 lines.
Depends on `cleaning`, `config`, `numpy`, `pandas`.

## Public API
| Function | Description |
|---|---|
| `wczytaj_cleveland(sciezka=None)` | Raw Cleveland file → DataFrame (`?` → `NaN`, nullable integers). |
| `dodaj_cechy(df)` | Adds `choroba`, `grupa_wiekowa` and text labels. |
| `przygotuj_cleveland(raw)` | Full cleaning → `(DataFrame, report)`. |
| `zapisz_dane(raw, df)` | Writes `heart_raw.csv` and `heart_clean.csv` (`;`, UTF-8 BOM). |
| `wczytaj_osrodki(sciezka=None)` | 4-centre file → DataFrame with Polish names and derived columns. |
| `czysc_surowy_76(raw)` | Cleaning logic of the raw 76-attribute file (from the original `clean_data.py`). |

## Line-by-line walkthrough

| Lines | Code | What it does |
|---|---|---|
| 1–9 | docstring | Describes the two datasets. |
| 12–18 | imports | `Path`, `numpy`, `pandas`, `cleaning`, `config`. |
| 22–32 | `wczytaj_cleveland` | `read_csv(header=None, names=COLS_UCI, na_values="?")` – the file has no header and marks gaps with `?`. All columns except `oldpeak` are cast to pandas `Int64` (integer type that can hold `NaN`). |
| 35–43 | `dodaj_cechy` | Copies the frame; `choroba = (num > 0)` (0 = healthy, 1 = any disease level); `grupa_wiekowa` with `pd.cut`; `plec_opis`, `typ_bolu_opis`, `choroba_opis` via `.map()` of the label dictionaries in `config`. |
| 46–52 | `przygotuj_cleveland` docstring | Steps: inspection → fill gaps → duplicates → rename → outliers → derived columns. |
| 53 | | Report starts with row and column counts. |
| 54–56 | types table | DataFrame with dtype, number of unique values, gaps, min and max per column, stored as records. |
| 57–59 | gaps | Columns with gaps (`ca` 4, `thal` 2) and the number of affected rows (6). |
| 61–65 | imputation | For `ca` and `thal` `uzupelnij_moda` fills the mode (ca = 0, thal = 3); the used values go into the report. |
| 66–68 | | Casts back to `int64` (no gaps left), checks gaps after (0) and duplicates (0). |
| 70–72 | rename + outliers | Renames columns to Polish; computes IQR outliers for 5 numeric columns (they are **kept**); calls `dodaj_cechy`. |
| 74–79 | distributions | Final shape (303 × 19), distribution of `num`, of `choroba`, of sex, min and max age. |
| 82–86 | `zapisz_dane` | Creates the folder and writes both CSVs (separator `;` so Excel opens them correctly in Poland). |
| 90–104 | `wczytaj_osrodki` | Reads the already cleaned 4-centre file, renames columns, adds the same derived columns. Gaps are **not** filled here (they stay `NaN`). |
| 107 | `KOLUMNY_KLINICZNE_76` | The 11 columns kept from the raw 76-attribute file. |
| 110–124 | `czysc_surowy_76` | Keeps the clinical columns; replaces code `-9` with `NaN`; treats `chol == 0` and `trestbps == 0` as "not measured" (biologically impossible); adds `target = (num > 0)`. |
