# `zadania/` – scripts for assignments 1–5 and Laboratory 6

Each script is a **thin front-end**: it calls functions from `analiza_danych` and prints the answers in
the format of the assignment. Run from the project folder as modules:
`python -m zadania.zadanie1_charakterystyka` (and so on). `__init__.py` is empty and only makes the
folder a package.

## `zadanie1_charakterystyka.py` (30 lines)
| Lines | What it does |
|---|---|
| 5–11 | imports; `pd.set_option` widens the console output (width 160, 20 columns, 70 characters per cell). |
| 13–15 | loads Cleveland, cleans it, builds the profile dict (`profil_datasetu`). |
| 17–23 | prints goal, source, number of rows/columns, column names, distribution of `num`, sex and age. |
| 24–27 | prints the variable description table and the sex × age group structure. |
| 28–30 | prints the five research questions. |

## `zadanie2_czyszczenie_danych.py` (40 lines)
| Lines | What it does |
|---|---|
| 13–22 | loads the raw sales CSV and **inspects** it: `head`, `shape`, `info`, NaN counts and %, gap report, duplicates, quantity < 0, rating outside 1–5. |
| 24–25 | runs `sales.oczysc_sprzedaz` and writes the cleaned CSV + report. |
| 27–35 | shows the cleaned data: products, unique cities, dtypes, mean/max/min price, total sales, counts and sales per category and city. |
| 36–38 | prints the before/after comparison. |
| 39–40 | prints the path and the generated Markdown report. |

## `zadanie3_eksploracja.py` (34 lines)
Loads the 4-centre data (`wczytaj_osrodki`), runs `eda.eda_osrodki` and prints the seven required parts:
(1) filtering, (2) sorting, (3) aggregation, (4) `groupby`, (5) descriptive statistics + IQR outliers,
(6) correlations, (7) NumPy results (`json.dumps(..., ensure_ascii=False)` keeps Polish letters).

## `zadanie4_wizualizacja.py` (109 lines) – **self-contained**
This is the only task script that does not use the package. It is written in the plain style of the course.

| Lines | Code | What it does |
|---|---|---|
| 6–10 | imports | `Path`, `matplotlib.pyplot`, `pandas`, `seaborn`. |
| 13–15 | paths + `read_csv` | Paths are computed from the script's own location (`Path(__file__)`), so the script works from any folder; reads `data/raw/sprzedaz.csv` (`utf-8-sig` removes the BOM). |
| 17–27 | inspection | `head(10)`, `shape`, `dtypes`, `isnull().sum()`. |
| 29 | `pd.to_datetime` | Text → date, needed for monthly grouping. |
| 30 | `wartosc_sprzedazy` | Price × quantity per order. |
| 32–33 | style + folder | Seaborn `whitegrid`; creates `outputs/wykresy_sprzedaz`. |
| 35–47 | **Chart 1 – bar** | `groupby("kategoria")` summed sales → `plot(kind="bar")`; title, axis labels, rotated tick labels, `tight_layout`, `savefig`, `show`, `close`. |
| 49–63 | **Chart 2 – line** | `dt.to_period("M")` → month; monthly sum; line with markers (best month: May, 61 165.28 PLN). |
| 65–75 | **Chart 3 – pie** | `value_counts()` of payment methods, `autopct="%1.1f%%"`, `startangle=90`, `axis("equal")` keeps the pie round. |
| 77–86 | **Chart 4 – histogram** | `plt.hist(price, bins=12, edgecolor="black")`. |
| 88–97 | **Chart 5 – scatter** | price vs quantity, `alpha=0.7` shows overlapping points (r = 0.07: no relation). |
| 99–109 | **Chart 6 – box plot** | `sns.boxplot` of sales value per category. |

Every chart ends with the same four lines: `savefig` (file), `show` (window), `close` (frees memory).
`plt.show()` blocks the script until the window is closed.

## `zadanie5_sklep_internetowy.py` (31 lines)
A thin front-end for `analiza_danych.sklep` (see [sklep](sklep.md)).

| Lines | What it does |
|---|---|
| 1–5 | docstring: how to run (`python -m zadania.zadanie5_sklep_internetowy`) and which files appear in `outputs/sklep_internetowy/`. |
| 6–12 | imports; `pd.set_option` widens the console (width 170, 20 columns, 40 characters per cell). |
| 14–19 | **Part I**: `sklep.utworz_baze()` builds the database; prints the number of rows per table, the result of `PRAGMA foreign_key_check` (an empty list = no violations) and the table-creation script. |
| 21–26 | **Parts II and III**: for each of the 13 queries prints its number, SQL keyword, task, the SQL text and the result as a `DataFrame` without the index; then `con.close()`. |
| 28–31 | writes `sklep_internetowy.sql` and draws the ERD; prints both paths. |

## `lab6_analiza_zaawansowana.py` (75 lines)
A thin front-end for `analiza_danych.lab6` (see [lab6](lab6.md)); prints all six tasks of Laboratory 6.

| Lines | What it does |
|---|---|
| 1–12 | docstring, imports (`numpy`, `pandas`, `lab6`), console width. |
| 14–26 | **Task 1**: first 10 rows, shape, dtypes, missing values; cleaning (duplicates, rows without target); correlations with the target; draws the heat map. |
| 27–37 | **Task 2**: 80/20 split, linear regression metrics (MAE, MSE, RMSE, R²), five example predictions, scatter chart. |
| 38–45 | **Task 3**: table of the three regressors, the lowest RMSE, bar chart and the overfitting curve of the tree (every third depth). |
| 46–59 | **Task 4**: Iris – head, shape, class counts, `describe`, histograms; fits four classifiers, prints accuracy / precision / recall / F1 and draws the confusion matrices. |
| 60–68 | **Task 5**: five CV accuracies, mean before, best hyper-parameters, mean after, test metrics of KNN before and after tuning. |
| 69–75 | **Task 6**: five Iris flowers and five patients passed to `przewidz_gatunek` and `przewidz_tetno`. |
