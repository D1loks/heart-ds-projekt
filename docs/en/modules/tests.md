# `tests/` – automated tests (pytest)

Run with `python -m pytest -q` from the project folder. **36 tests, about 1–2 seconds.**
`pytest.ini` sets `testpaths = tests` and hides deprecation warnings of third-party libraries.

## `conftest.py` – shared fixtures
A *fixture* is a function that prepares data for tests; `scope="session"` means it runs **once** for
the whole test run.

| Lines | Code | What it does |
|---|---|---|
| 2–7 | `sys.path.insert(0, …parents[1])` | Adds the project folder to the import path so `import analiza_danych` works when pytest is started from anywhere. |
| 9 | imports | `heart_data`, `sales` (`# noqa: E402` silences the "import not at top" warning). |
| 12–14 | `raw` | Raw Cleveland frame. |
| 17–19 | `przygotowane` | `(df, report)` after cleaning. |
| 22–24 | `df` | Only the cleaned frame (index 0 of the tuple). |
| 27–29 | `sprzedaz_surowa` | Raw shop-sales frame. |

## Test files
| File | Tests | What is checked |
|---|---|---|
| `test_utils_cleaning.py` | 8 | `round_half_up(2.5) == 3` (Python's `round` gives 2); `pct1`, `fmt_pl`; NaN report; median fill globally and per group; mode fill; duplicates with `subset`; text unification (`Krakow/Kraków/kraków` → `Kraków`, NaN untouched); out-of-range mask and IQR. |
| `test_sales.py` | 5 | Raw characteristics (20 × 8, one gap each in price/quantity/rating, no full duplicates); cleaning result (17 rows, 3 duplicates, 0 gaps, valid ranges, categories and cities, datetime dtype, sum of sales value); the 4 500 PLN bicycle is **kept**; the input frame is **not modified**; the original file is not overwritten. |
| `test_heart_data.py` | 5 | Cleveland shape 303 × 14 and 4 + 2 gaps; after cleaning 303 × 19, imputation `{ca: 0, thal: 3}`, 139 sick, distribution of `num` `{0:164, 1:55, 2:36, 3:35, 4:13}`, 206 men / 97 women; `choroba` is binary and equals `num > 0`; 4-centre data 899 rows, 495 sick, 4 centres, 202 missing cholesterol; `czysc_surowy_76` on a tiny hand-made sample. |
| `test_eda_sql.py` | 4 | Filters (72 men 55+ sick, 39 women 60+), χ² p < 1e-5, r(vessels, disease) ≈ 0.46, a 10×10 correlation matrix with ones on the diagonal; group tables add up to 303 / 139; Task 3 numbers (485, 86, 55.1 %, 23 outliers); **database agrees with pandas** (row count, no foreign-key errors, 13 queries, same counts, percentages and mean cholesterol). |
| `test_sklep.py` | 5 | Task 5: the five tables exist, at least 10 customers / 15 products / 20 orders, no foreign-key violations, `PRAGMA foreign_keys` is on and the foreign keys point to `Klienci`, `Zamowienia`, `Produkty`; constraints reject a bad status, a missing customer and quantity 0 (`IntegrityError`); payments equal order values and orders with status *Nowe* have none; the 13 queries agree with pandas (mean price compared via `round_half_up`, third place without a tie); the `.sql` file run in an empty in-memory database gives 12/16/24/47/21 rows. The fixture `con` builds the database in a temporary folder. |
| `test_lab6.py` | 5 | Laboratory 6: cleaning (899 → 841 rows: 4 duplicates, 54 rows without target), pipeline output has no gaps and 15 columns; split 672 / 169 and `RMSE = √MSE`, `0 < R² < 1`; the three regressors, the best one has the lowest RMSE, the tree has a negative R² and the depth curve shows train R² > 0.95 against a falling test R²; Iris – stratified split 120 / 30 (10 per class), the four accuracies, 5 folds and a 20-combination grid, CV score after ≥ before, five predicted species and five heart rates (30-year-old > 75-year-old), at least 6 chart files. The fixture `W` runs `uruchom_lab6` once in a temporary folder (about 3 s). |
| `test_modeling_bigdata.py` | 4 | Stratified split 242/61 with similar share of sick; logistic regression ROC AUC > 0.85; `metryki_grupy` on a 4-row example (all metrics 0.5); type optimisation uses < 30 % of the memory, `powiel(df, 10)` has 3 030 rows. |

## Why these tests
They freeze the numbers quoted in the documentation. If somebody changes cleaning or analysis code and
a figure changes, a test fails – so the Word documentation can never silently disagree with the code.
Temporary files go to pytest's `tmp_path`, so tests never touch `outputs/`.
