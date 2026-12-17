# `sales.py` – shop-sales cleaning (Task 2)

**Purpose.** Cleans `sprzedaz_sklepu.csv`, a file that deliberately contains problems: missing
values, repeated purchases, inconsistent spelling, invalid values (quantity −2, rating 6) and an
expensive outlier (a 4 500 PLN bicycle). The module performs all steps from the assignment, collects
a before/after report and writes the cleaned CSV plus a Markdown report.
File length: 166 lines. Depends on `cleaning`, `config`, `utils.round_half_up`, `pandas`.

## Public API
| Function | Returns | Description |
|---|---|---|
| `wczytaj_sprzedaz_sklepu(sciezka=None)` | `DataFrame` | Reads the raw CSV (`utf-8-sig` strips a BOM). |
| `charakterystyka(df)` | `dict` | Assignment command 1: shape, columns, dtypes, NaN counts and percentages, full-row duplicates. |
| `oczysc_sprzedaz(df, strategia_ceny="grupowa")` | `(DataFrame, dict)` | Cleans the data and builds the report. |
| `zapisz_wyniki(d, raport, katalog=None)` | `Path` | Writes `sprzedaz_sklepu_clean.csv` and `raport_czyszczenie.md`. |
| `raport_markdown(r)` | `str` | Builds the report (sections A–D) as Markdown. |

## Line-by-line walkthrough

| Lines | Code | What it does |
|---|---|---|
| 1–7 | docstring | Describes the file's problems and the module's role. |
| 8 | `from __future__ import annotations` | Modern type-hint syntax. |
| 10–16 | imports | `Path`, `pandas`, `cleaning`, `config`, `round_half_up`. |
| 18 | `KLUCZ_DUPLIKATU` | Columns that identify "the same purchase": `kategoria, produkt, cena, ilosc, miasto, ocena`. `id` and `data` are **left out on purpose** – repeated purchases have different ids and dates, so plain `df.duplicated()` finds nothing. |
| 21–23 | `wczytaj_sprzedaz_sklepu` | `pd.read_csv(path or default, encoding="utf-8-sig")`. |
| 26–31 | `charakterystyka` | Collects the dataset profile into a dict; all numbers are cast to plain `int`/`float` so the dict can be saved as JSON. |
| 34–47 | `oczysc_sprzedaz` signature + docstring | The docstring lists the six steps and **why the order matters**: text is unified *before* duplicate detection, otherwise `Krakow` vs `Kraków` would hide duplicates. |
| 48 | `r = {"przed": charakterystyka(df)}` | Report dict; first entry = state before cleaning. |
| 49 | `r["braki_przed"] = …` | NaN report (`cleaning.raport_brakow`) converted to a list of records. |
| 50 | `d = df.copy()` | Work on a copy; the input DataFrame is never modified (a unit test checks this). |
| 52–55 | **Step 1 – types** | `to_datetime` for `data`; `to_numeric(errors="coerce")` turns unparsable numbers into `NaN` instead of raising an error. |
| 57–62 | **Step 2 – text** | Remembers unique spellings before cleaning, unifies `kategoria` and `miasto` with `ujednolic_kategorie`, stores before/after lists (7 → 4 categories, 12 → 6 cities). |
| 64–69 | **Step 3 – duplicates** | Counts full-row duplicates (0 here); builds a mask of business duplicates (`keep="first"`) to report which rows are repeats (ids 12, 16, 20); `usun_duplikaty` removes them (20 → 17 rows). The date is converted to text so it is JSON-serialisable. |
| 71–77 | **Step 4 – invalid values** | Masks for quantity `< 1` and rating outside `1–5`; the offending rows are stored in the report (Lampa −2, Stół 6) and the values set to `NaN` – the "right" value is not guessed. |
| 79–90 | **Step 5 – fill gaps** | Counts gaps; remembers the global median price (224.99); price ← **median within its category** (or global median if `strategia_ceny != "grupowa"`); quantity and rating ← global median; rating rounded half-up to a whole number; both cast to `int`; the chosen medians are stored in the report. |
| 92–93 | **Step 6 – sales value** | `wartosc_sprzedazy = cena × ilosc`, rounded to 2 decimals. |
| 95–99 | outliers | IQR limits on price; records outside them are **reported, not removed** (a 4 500 PLN bicycle is a real price). |
| 101–108 | statistics "after" | Row/NaN/duplicate counts, mean/min/max price, total sales value, counts and sales per category and city, dtypes. |
| 109–118 | before/after comparison | Converts the original numeric columns and stores `[before, after]` pairs: rows, NaN, mean price/quantity/rating, number of unique cities and categories. |
| 119 | `return d, r` | Cleaned frame and report. |
| 122–128 | `zapisz_wyniki` | Creates the folder, writes the cleaned CSV (the original is never overwritten) and the Markdown report; returns the CSV path. |
| 131–166 | `raport_markdown` | Builds sections A–D (characteristics, problems, operations, result) with one f-string. The helper `f()` replaces `.` with `,` (Polish decimals). |

## Expected result (verified by tests)
20 rows → 17 rows, 0 missing values, 0 duplicates; categories `Dom, Elektronika, Odzież, Sport`;
six cities; total sales 24 459,66 PLN; mean price 894,70 PLN.
