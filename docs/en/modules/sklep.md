# `sklep.py` – the `sklep_internetowy` database, ERD and SQL queries (Task 5)

**Purpose.** Implements assignment 5, *Designing a relational database and SQL queries*: five tables
of an online shop (`Klienci`, `Produkty`, `Zamowienia`, `Szczegoly_Zamowienia`, `Platnosci`), sample
data (12 customers, 16 products, 24 orders, 47 order lines, 21 payments), 13 SQL queries, an ERD
diagram and the file `sklep_internetowy.sql`. File length: 393 lines. Depends on `sqlite3`, `pandas`,
`matplotlib`, `config`.

**Key idea – one source of truth.** The database is *not* built with `pandas.to_sql`. It is built from
two **text SQL scripts** (`skrypt_struktura()` and `skrypt_dane()`). The very same text is executed in
SQLite and written to `sklep_internetowy.sql`, so the file handed to the teacher always matches the
database on which the results were computed (a test checks it).

## Schema (ERD in text form)
```
Klienci(id_klienta PK, imie, nazwisko, miasto, email UNIQUE)
      │ 1
      │ N
Zamowienia(id_zamowienia PK, id_klienta FK, data_zamowienia, status)
      │ 1                                 │ 1
      │ N                                 │ N
Szczegoly_Zamowienia(id_szczegolu PK,     Platnosci(id_platnosci PK, id_zamowienia FK,
   id_zamowienia FK, id_produktu FK,         metoda, kwota, data_platnosci)
   ilosc, cena_sprzedazy)
      │ N
      │ 1
Produkty(id_produktu PK, nazwa, kategoria, cena)
```
`Szczegoly_Zamowienia` is a *junction table*: it turns the many-to-many relation between orders and
products into two one-to-many relations. `cena_sprzedazy` stores the price **at the time of sale**, so a
later change of `Produkty.cena` does not rewrite history (two orders in the data have a discount).
The picture itself is `outputs/sklep_internetowy/erd_sklep_internetowy.png`.

## Line-by-line walkthrough

| Lines | Code | What it does |
|---|---|---|
| 1–10 | docstring | Purpose and the "one source" idea. |
| 11–20 | imports | `sqlite3`, `Path`, `matplotlib.pyplot`, `pandas`, `FancyBboxPatch` (rounded boxes of the ERD), `config`. |
| 22 | `KATALOG` | Output folder `outputs/sklep_internetowy`. |
| 25–27 | `TABELE`, `STATUSY`, `METODY` | Table names in dependency order (parents first); allowed order statuses and payment methods (used by the data generator). |
| 29–33 | `DDL` – `DROP TABLE IF EXISTS` | Removes old tables in reverse dependency order (children first), so the script can be run again and again. |
| 35–41 | `CREATE TABLE Klienci` | `INTEGER PRIMARY KEY`, `NOT NULL` texts, `email … UNIQUE` (no two customers share an e-mail). |
| 43–48 | `CREATE TABLE Produkty` | `DECIMAL(10,2)` price with `CHECK (cena >= 0)`. |
| 50–57 | `CREATE TABLE Zamowienia` | `DATE`, `status` restricted by `CHECK (status IN (…))`, `FOREIGN KEY (id_klienta) REFERENCES Klienci`. |
| 59–67 | `CREATE TABLE Szczegoly_Zamowienia` | Two foreign keys (order, product), `CHECK (ilosc > 0)`, `CHECK (cena_sprzedazy >= 0)`. |
| 69–77 | `CREATE TABLE Platnosci` | Foreign key to the order, `metoda` restricted to four values, `CHECK (kwota > 0)`. |
| 80–94 | `STRUKTURA` | The same structure as a Python dict `table → [(field, type, key/constraints)]`. It feeds the ERD, the column lists of the `INSERT` statements and the Word report. |
| 95–98 | `RELACJE` | The four 1:N relations (parent, child, foreign key, cardinality, meaning). |
| 101–114 | `KLIENCI` | 12 customers `(id, first name, surname, city, e-mail)`; customer 12 has no orders on purpose (shows the difference between `JOIN` and `LEFT JOIN`). |
| 115–132 | `PRODUKTY` | 16 products in 5 categories (Elektronika 5, Akcesoria 5, AGD 3, Książki 2, Gry 1) – this makes `HAVING COUNT(*) > 3` return two categories. |
| 133–142 | `ZAMOWIENIA` | 24 orders, September–December 2026. Statuses: 15 *Zrealizowane*, 2 *Wysłane*, 4 *Opłacone*, 3 *Nowe*. |
| 143–150 | `POZYCJE_ZAMOWIEN` | Dict `order → [(product, quantity)]`; a third number is a discounted sale price (orders 13, 15, 21). |
| 153–164 | `szczegoly()` | Expands the dict into 47 tuples `(id, order, product, quantity, price)`; when no price is given, the catalogue price from `PRODUKTY` is used (`ceny` dict, line 158). |
| 167–182 | `platnosci()` | Builds 21 payments – one for every order **except** status *Nowe*. 172–174: order value = Σ quantity × price, rounded to 2 places. 177–178: skip *Nowe*. 179: payment date = order date + (id mod 3) days. 180: method `METODY[(id*3) % 4]` spreads the four methods evenly. |
| 185–189 | `_lit` | Python value → SQL literal: text in apostrophes (a quote is doubled), floats with exactly two decimals (`1899.00`), integers as they are. |
| 192–194 | `_insert` | Builds one multi-row `INSERT INTO table (columns) VALUES (…), (…);` statement. |
| 197–199 | `skrypt_struktura` | Returns the `DDL` text. |
| 202–208 | `skrypt_dane` | `kol` (204) takes the column names from `STRUKTURA`; joins five `INSERT` statements in the order that respects foreign keys. |
| 212–244 | `ZAPYTANIA` | 13 tuples `(no., part II/III, SQL keyword, task in Polish, SQL)`: 1 `SELECT`, 2 `WHERE`, 3 `ORDER BY`, 4 `GROUP BY`, 5 `HAVING`, 6 `COUNT`, 7 `AVG`, 8 `SUM`, 9 `MIN/MAX` (two scalar sub-queries joined by `UNION ALL`), 10 `JOIN`; part III: 11 customers with > 2 orders (`JOIN` + `GROUP BY` + `HAVING`), 12 three best-selling products (`SUM` + `ORDER BY … DESC` + `LIMIT 3`), 13 value of orders per customer (3-table `JOIN` + `SUM`). `ROUND(…, 2)` keeps money at two decimals. |
| 247–250 | `skrypt_zapytania` | Writes the 13 queries as text, each preceded by a `--` comment with its number and task. |
| 253–261 | `skrypt_sql` | Whole file: header comment + `PRAGMA foreign_keys = ON;` + structure + data + queries. |
| 265–274 | `utworz_baze` | Deletes the old file (269), connects, **turns on foreign keys** (271 – SQLite ignores them by default), runs structure + data with `executescript`, commits, returns an open connection. |
| 277–279 | `liczba_wierszy` | Dict `table → COUNT(*)`. |
| 282–296 | `wykonaj_zapytania` | For each query: `pd.read_sql_query` (290), optional CSV `zapytanie_NN.csv` with BOM (291–293), a result dict with all rows (294–295). |
| 300–309 | `_zakonczenie` | Draws a relation end in *crow's foot* notation: three prongs = "many", one short bar = "one". `(px, py)` is the vector perpendicular to the line. |
| 312–341 | `rysuj_erd` (tables) | Canvas 12 × 8.2; box positions (321–322) and header colours (323–324); for each table a rounded box, coloured header, and one row per field with the `PK`/`FK` marker, the name (bold for the key) and the type on the right. |
| 343–362 | `laczenie` | Connects two boxes with a line: `"h"` = horizontal, `"v"` = vertical; end marks, relation name and the labels `1` / `N`. |
| 364–367 | | The four relations: *składa* (places), *zawiera* (contains), *jest opłacane* (is paid), *występuje w* (appears in). |
| 368–372 | | Caption, `savefig(dpi=170)`, `close` (frees memory). |
| 376–393 | `uruchom_sklep` | The whole task: create the database, count rows, run `PRAGMA foreign_key_check` (0 violations expected), execute 13 queries, **close the connection** (`finally`), write the `.sql` file, draw the ERD. Returns a dict for `results.json` (first 12 rows of each result). |

## Results (all verified by tests)
| Item | Value |
|---|---|
| Rows | Klienci 12, Produkty 16, Zamowienia 24, Szczegoly_Zamowienia 47, Platnosci 21 |
| Q2 products over 100 PLN | 11 of 16 |
| Q4 products per category | Akcesoria 5, Elektronika 5, AGD 3, Książki 2, Gry 1 |
| Q5 categories with more than 3 products | Akcesoria, Elektronika |
| Q6 / Q7 / Q8 | 24 orders; mean price 514.63 PLN; total sales 21 124.00 PLN |
| Q9 | cheapest: Kabel USB-C 2 m (29.00); most expensive: Laptop ProBook 15 (3 499.00) |
| Q11 customers with more than 2 orders | Anna Kowalska (4), Tomasz Lewandowski (3), Piotr Nowak (3), Michał Wójcik (3) |
| Q12 top 3 products | Kabel USB-C 2 m (12 pcs), Słuchawki bezprzewodowe (7), Mysz bezprzewodowa (6) |
| Q13 largest customer | Tomasz Lewandowski, 5 700.00 PLN (11 customers listed; customer 12 has no orders) |

## Things worth knowing
* **`INNER JOIN` hides customers without orders.** Query 13 shows 11 customers although 12 exist.
* **Money types.** SQLite stores `DECIMAL(10,2)` with *NUMERIC affinity*, so `1899.00` is read back as the integer `1899`. The Word report and the console script format money explicitly with two decimals.
* **Rounding.** SQLite's `ROUND` rounds halves up (514.625 → 514.63), pandas rounds halves to even. The test uses `utils.round_half_up` to compare them.
* **Portable SQL.** Type names and constraints are standard, so the script also runs in MySQL or PostgreSQL after small changes (e.g. `AUTOINCREMENT`, `PRAGMA` removed).
* **How to run:** `python main.py zadanie5`, `python -m zadania.zadanie5_sklep_internetowy`, or without Python: `sqlite3 sklep_internetowy.db < sklep_internetowy.sql` (or *Execute SQL* in DB Browser for SQLite).
