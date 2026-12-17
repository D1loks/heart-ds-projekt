# `database.py` – SQLite database and SQL queries (Stage 5)

**Purpose.** Splits the single big patient table into a small relational schema (7 tables), loads
it into SQLite, runs 13 SQL queries, saves each result as CSV and exports a `zapytania.sql` script.
File length: 118 lines. Depends on `sqlite3` (standard library), `pandas`, `config`.

## Schema (7 tables)

```
plec(kod PK, opis)                typy_bolu(kod PK, opis)        grupy_wiekowe(id_grupy PK, nazwa, wiek_od, wiek_do)
        ▲                                 ▲                                   ▲
        │ plec_kod                        │ typ_bolu_kod                      │ id_grupy
pacjenci(id_pacjenta PK, wiek, plec_kod, id_grupy)
        ▲ 1:1                 ▲ 1:1                     ▲ 1:1
badania(cisnienie_spocz,   test_wysilkowy(tetno_max,   rozpoznanie(typ_bolu_kod, num, choroba)
        cholesterol, …)       dlawica_wysilkowa, …)
```
`id_pacjenta` is a surrogate key (the row number), because the data set has no patient identifiers.

## Line-by-line walkthrough

| Lines | Code | What it does |
|---|---|---|
| 1–6 | docstring | Describes the structure (patients, three 1:1 clinical tables, three dictionaries). |
| 9–14 | imports | `sqlite3`, `Path`, `pandas`, `config`. |
| 16 | `TABELE` | Table names in dependency order (dictionaries first). Used to count rows. |
| 18–37 | `DDL` | One multi-statement string with `CREATE TABLE`: `PRIMARY KEY`, `NOT NULL`, `REFERENCES` (foreign keys) and `CHECK (choroba IN (0, 1))` which blocks any value other than 0/1. |
| 39–53 | `SQL_LIST` | List of 13 `(title, SQL)` tuples. Titles name the SQL features used: `COUNT/MIN/MAX/AVG`, `JOIN` of 2–4 tables, `GROUP BY`, `HAVING`, `ORDER BY … LIMIT`, a sub-query, `CASE`. `ROUND(100.0 * AVG(r.choroba), 1)` turns a mean of zeros and ones into a percentage (the `100.0` forces decimal arithmetic). |
| 56–60 | `utworz_baze` docstring | Returns an **open** connection; foreign keys enabled. |
| 61–64 | | Resolves the path, creates the folder, **deletes an old file** so the database is always rebuilt from scratch. |
| 65–67 | | `sqlite3.connect`; `PRAGMA foreign_keys = ON` (SQLite ignores foreign keys by default!); `executescript(DDL)` runs all `CREATE TABLE` statements. |
| 68–69 | | Fills the dictionaries with `executemany` from `OPIS_PLEC` and `OPIS_BOLU` (`?` are bound parameters – safe and fast). |
| 70–73 | | Age-group ranges `zakresy` (the same limits as in `config.BINS_WIEKU`); `idg` maps a label to the group id. |
| 74–75 | | `reset_index(drop=True)`; `d["id"] = d.index + 1` – patient ids 1…303. |
| 76–84 | | One `executemany` per table; each builds a list of tuples with `itertuples()` and explicit `int()`/`float()` casts, because NumPy numbers cannot be bound by sqlite3. The pain type goes to `rozpoznanie`, not to `pacjenci`. |
| 85–86 | | `commit()` and return the connection. |
| 89–91 | `liczba_wierszy` | Dict `table → COUNT(*)`. |
| 94–96 | `sprawdz_klucze_obce` | `PRAGMA foreign_key_check` returns a list of violations; an empty list is correct. |
| 99–118 | `wykonaj_zapytania` | 105–108: output folders. 110–111: header of the SQL script (title, author, schema). 112–116: for each query – `pd.read_sql_query` runs it, the result goes to `sql_qNN.csv`, the dict (number, title, SQL, row count, first 12 rows) is appended, and the query is added to the script text. 117: writes `outputs/sql/zapytania.sql`. Returns the list. |

## Consistency with pandas
`tests/test_eda_sql.py` runs query 4 (sex × age group) and compares counts, percentages and mean
cholesterol with the pandas table. They are equal thanks to `round_half_up` in `utils.py`.
