# `database.py` – baza SQLite i zapytania SQL (Etap 5)

**Cel.** Rozbija jedną dużą tabelę pacjentów na prosty schemat relacyjny (7 tabel), ładuje go do SQLite,
wykonuje 13 zapytań SQL, zapisuje każdy wynik jako CSV i eksportuje skrypt `zapytania.sql`.
Długość pliku: 118 linii. Zależy od `sqlite3` (biblioteka standardowa), `pandas`, `config`.

## Schemat (7 tabel)

```
plec(kod PK, opis)                typy_bolu(kod PK, opis)        grupy_wiekowe(id_grupy PK, nazwa, wiek_od, wiek_do)
        ▲                                 ▲                                   ▲
        │ plec_kod                        │ typ_bolu_kod                      │ id_grupy
pacjenci(id_pacjenta PK, wiek, plec_kod, id_grupy)
        ▲ 1:1                 ▲ 1:1                     ▲ 1:1
badania(cisnienie_spocz,   test_wysilkowy(tetno_max,   rozpoznanie(typ_bolu_kod, num, choroba)
        cholesterol, …)       dlawica_wysilkowa, …)
```
`id_pacjenta` jest kluczem zastępczym (numer wiersza), bo zbiór nie ma identyfikatorów pacjentów.

## Opis linia po linii

| Linie | Kod | Co robi |
|---|---|---|
| 1–6 | docstring | Opisuje strukturę (pacjenci, trzy tabele kliniczne 1:1, trzy słowniki). |
| 9–14 | importy | `sqlite3`, `Path`, `pandas`, `config`. |
| 16 | `TABELE` | Nazwy tabel w kolejności zależności (słowniki najpierw). Służą do liczenia wierszy. |
| 18–37 | `DDL` | Jeden wielopoleceniowy tekst z `CREATE TABLE`: `PRIMARY KEY`, `NOT NULL`, `REFERENCES` (klucze obce) i `CHECK (choroba IN (0, 1))`, który blokuje każdą wartość inną niż 0/1. |
| 39–53 | `SQL_LIST` | Lista 13 krotek `(tytuł, SQL)`. Tytuły nazywają użyte cechy SQL: `COUNT/MIN/MAX/AVG`, `JOIN` 2–4 tabel, `GROUP BY`, `HAVING`, `ORDER BY … LIMIT`, podzapytanie, `CASE`. `ROUND(100.0 * AVG(r.choroba), 1)` zamienia średnią zer i jedynek na procent (`100.0` wymusza arytmetykę dziesiętną). |
| 56–60 | docstring `utworz_baze` | Zwraca **otwarte** połączenie; klucze obce włączone. |
| 61–64 | | Ustala ścieżkę, tworzy folder, **usuwa stary plik**, więc baza jest zawsze budowana od zera. |
| 65–67 | | `sqlite3.connect`; `PRAGMA foreign_keys = ON` (SQLite domyślnie ignoruje klucze obce!); `executescript(DDL)` wykonuje wszystkie `CREATE TABLE`. |
| 68–69 | | Wypełnia słowniki przez `executemany` z `OPIS_PLEC` i `OPIS_BOLU` (`?` to parametry wiązane – bezpieczne i szybkie). |
| 70–73 | | Zakresy grup wieku `zakresy` (te same granice co `config.BINS_WIEKU`); `idg` mapuje etykietę na id grupy. |
| 74–75 | | `reset_index(drop=True)`; `d["id"] = d.index + 1` – id pacjentów 1…303. |
| 76–84 | | Jeden `executemany` na tabelę; każdy buduje listę krotek przez `itertuples()` z jawnym rzutowaniem `int()`/`float()`, bo liczby NumPy nie mogą być wiązane w sqlite3. Typ bólu trafia do `rozpoznanie`, nie do `pacjenci`. |
| 85–86 | | `commit()` i zwrot połączenia. |
| 89–91 | `liczba_wierszy` | Słownik `tabela → COUNT(*)`. |
| 94–96 | `sprawdz_klucze_obce` | `PRAGMA foreign_key_check` zwraca listę naruszeń; pusta lista oznacza poprawność. |
| 99–118 | `wykonaj_zapytania` | 105–108: foldery wyjściowe. 110–111: nagłówek skryptu SQL (tytuł, autor, schemat). 112–116: dla każdego zapytania – `pd.read_sql_query` je wykonuje, wynik trafia do `sql_qNN.csv`, słownik (numer, tytuł, SQL, liczba wierszy, pierwsze 12 wierszy) jest dopisywany, a zapytanie dodawane do tekstu skryptu. 117: zapis `outputs/sql/zapytania.sql`. Zwraca listę. |

## Zgodność z Pandas
`tests/test_eda_sql.py` wykonuje zapytanie 4 (płeć × grupa wiekowa) i porównuje liczności, procenty i średni
cholesterol z tabelą Pandas. Są równe dzięki `round_half_up` w `utils.py`.
