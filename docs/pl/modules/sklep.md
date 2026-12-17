# `sklep.py` – baza `sklep_internetowy`, diagram ERD i zapytania SQL (Zadanie 5)

**Cel.** Realizuje zadanie 5, *Projektowanie relacyjnej bazy danych i zapytania SQL*: pięć tabel sklepu
internetowego (`Klienci`, `Produkty`, `Zamowienia`, `Szczegoly_Zamowienia`, `Platnosci`), dane przykładowe
(12 klientów, 16 produktów, 24 zamówienia, 47 pozycji zamówień, 21 płatności), 13 zapytań SQL, diagram ERD
i plik `sklep_internetowy.sql`. Długość pliku: 393 linie. Zależy od `sqlite3`, `pandas`, `matplotlib`, `config`.

**Główna idea – jedno źródło prawdy.** Baza *nie* powstaje przez `pandas.to_sql`. Budują ją dwa
**tekstowe skrypty SQL** (`skrypt_struktura()` i `skrypt_dane()`). Ten sam tekst jest wykonywany w SQLite
i zapisywany do pliku `sklep_internetowy.sql`, więc plik oddany prowadzącemu zawsze odpowiada bazie,
na której policzono wyniki (sprawdza to test).

## Schemat (ERD w postaci tekstowej)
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
`Szczegoly_Zamowienia` to *tabela łącząca*: zamienia relację wiele-do-wielu między zamówieniami
a produktami na dwie relacje jeden-do-wielu. `cena_sprzedazy` przechowuje cenę **z chwili sprzedaży**, więc
późniejsza zmiana `Produkty.cena` nie przepisuje historii (dwa zamówienia w danych mają rabat).
Sam rysunek to `outputs/sklep_internetowy/erd_sklep_internetowy.png`.

## Opis linia po linii

| Linie | Kod | Co robi |
|---|---|---|
| 1–10 | docstring | Cel modułu i idea „jednego źródła”. |
| 11–20 | importy | `sqlite3`, `Path`, `matplotlib.pyplot`, `pandas`, `FancyBboxPatch` (zaokrąglone ramki ERD), `config`. |
| 22 | `KATALOG` | Folder wynikowy `outputs/sklep_internetowy`. |
| 25–27 | `TABELE`, `STATUSY`, `METODY` | Nazwy tabel w kolejności zależności (najpierw nadrzędne); dozwolone statusy zamówień i metody płatności (używa ich generator danych). |
| 29–33 | `DDL` – `DROP TABLE IF EXISTS` | Usuwa stare tabele w odwrotnej kolejności zależności (najpierw podrzędne), więc skrypt można uruchamiać wielokrotnie. |
| 35–41 | `CREATE TABLE Klienci` | `INTEGER PRIMARY KEY`, teksty `NOT NULL`, `email … UNIQUE` (dwóch klientów nie ma tego samego e-maila). |
| 43–48 | `CREATE TABLE Produkty` | Cena `DECIMAL(10,2)` z `CHECK (cena >= 0)`. |
| 50–57 | `CREATE TABLE Zamowienia` | `DATE`, `status` ograniczony przez `CHECK (status IN (…))`, `FOREIGN KEY (id_klienta) REFERENCES Klienci`. |
| 59–67 | `CREATE TABLE Szczegoly_Zamowienia` | Dwa klucze obce (zamówienie, produkt), `CHECK (ilosc > 0)`, `CHECK (cena_sprzedazy >= 0)`. |
| 69–77 | `CREATE TABLE Platnosci` | Klucz obcy do zamówienia, `metoda` ograniczona do czterech wartości, `CHECK (kwota > 0)`. |
| 80–94 | `STRUKTURA` | Ta sama struktura jako słownik Pythona `tabela → [(pole, typ, klucz/ograniczenia)]`. Zasila ERD, listy kolumn w poleceniach `INSERT` i sprawozdanie Word. |
| 95–98 | `RELACJE` | Cztery relacje 1:N (tabela nadrzędna, podrzędna, klucz obcy, liczność, znaczenie). |
| 101–114 | `KLIENCI` | 12 klientów `(id, imię, nazwisko, miasto, e-mail)`; klient 12 celowo nie ma zamówień (pokazuje różnicę między `JOIN` a `LEFT JOIN`). |
| 115–132 | `PRODUKTY` | 16 produktów w 5 kategoriach (Elektronika 5, Akcesoria 5, AGD 3, Książki 2, Gry 1) – dzięki temu `HAVING COUNT(*) > 3` zwraca dwie kategorie. |
| 133–142 | `ZAMOWIENIA` | 24 zamówienia, wrzesień–grudzień 2026. Statusy: 15 *Zrealizowane*, 2 *Wysłane*, 4 *Opłacone*, 3 *Nowe*. |
| 143–150 | `POZYCJE_ZAMOWIEN` | Słownik `zamówienie → [(produkt, ilość)]`; trzecia liczba to obniżona cena sprzedaży (zamówienia 13, 15, 21). |
| 153–164 | `szczegoly()` | Rozwija słownik do 47 krotek `(id, zamówienie, produkt, ilość, cena)`; gdy nie podano ceny, bierze cenę katalogową z `PRODUKTY` (słownik `ceny`, linia 158). |
| 167–182 | `platnosci()` | Buduje 21 płatności – po jednej dla każdego zamówienia **oprócz** statusu *Nowe*. 172–174: wartość zamówienia = Σ ilość × cena, zaokrąglona do 2 miejsc. 177–178: pomija *Nowe*. 179: data płatności = data zamówienia + (id mod 3) dni. 180: metoda `METODY[(id*3) % 4]` rozkłada cztery metody równomiernie. |
| 185–189 | `_lit` | Wartość Pythona → literał SQL: tekst w apostrofach (apostrof podwajany), liczby ułamkowe z dokładnie dwoma miejscami (`1899.00`), całkowite bez zmian. |
| 192–194 | `_insert` | Buduje jedno wielowierszowe polecenie `INSERT INTO tabela (kolumny) VALUES (…), (…);`. |
| 197–199 | `skrypt_struktura` | Zwraca tekst `DDL`. |
| 202–208 | `skrypt_dane` | `kol` (204) bierze nazwy kolumn ze `STRUKTURA`; łączy pięć poleceń `INSERT` w kolejności zgodnej z kluczami obcymi. |
| 212–244 | `ZAPYTANIA` | 13 krotek `(nr, część II/III, polecenie SQL, zadanie, SQL)`: 1 `SELECT`, 2 `WHERE`, 3 `ORDER BY`, 4 `GROUP BY`, 5 `HAVING`, 6 `COUNT`, 7 `AVG`, 8 `SUM`, 9 `MIN/MAX` (dwa podzapytania skalarne połączone `UNION ALL`), 10 `JOIN`; część III: 11 klienci z > 2 zamówieniami (`JOIN` + `GROUP BY` + `HAVING`), 12 trzy najczęściej kupowane produkty (`SUM` + `ORDER BY … DESC` + `LIMIT 3`), 13 wartość zamówień klienta (`JOIN` 3 tabel + `SUM`). `ROUND(…, 2)` utrzymuje kwoty z dwoma miejscami. |
| 247–250 | `skrypt_zapytania` | Zapisuje 13 zapytań jako tekst; każde poprzedza komentarz `--` z numerem i zadaniem. |
| 253–261 | `skrypt_sql` | Cały plik: komentarz nagłówkowy + `PRAGMA foreign_keys = ON;` + struktura + dane + zapytania. |
| 265–274 | `utworz_baze` | Usuwa stary plik (269), łączy się, **włącza klucze obce** (271 – SQLite domyślnie je ignoruje), wykonuje strukturę + dane przez `executescript`, zatwierdza, zwraca otwarte połączenie. |
| 277–279 | `liczba_wierszy` | Słownik `tabela → COUNT(*)`. |
| 282–296 | `wykonaj_zapytania` | Dla każdego zapytania: `pd.read_sql_query` (290), opcjonalny CSV `zapytanie_NN.csv` z BOM (291–293), słownik wyniku ze wszystkimi wierszami (294–295). |
| 300–309 | `_zakonczenie` | Rysuje koniec relacji w notacji „kurzej łapki”: trzy widełki = „wiele”, jedna krótka kreska = „jeden”. `(px, py)` to wektor prostopadły do linii. |
| 312–341 | `rysuj_erd` (tabele) | Płótno 12 × 8,2; położenia ramek (321–322) i kolory nagłówków (323–324); dla każdej tabeli zaokrąglona ramka, kolorowy nagłówek i wiersz na pole ze znacznikiem `PK`/`FK`, nazwą (pogrubioną dla klucza) i typem po prawej. |
| 343–362 | `laczenie` | Łączy dwie ramki linią: `"h"` = poziomo, `"v"` = pionowo; końcówki, nazwa relacji i etykiety `1` / `N`. |
| 364–367 | | Cztery relacje: *składa*, *zawiera*, *jest opłacane*, *występuje w*. |
| 368–372 | | Podpis, `savefig(dpi=170)`, `close` (zwalnia pamięć). |
| 376–393 | `uruchom_sklep` | Całe zadanie: tworzy bazę, liczy wiersze, wykonuje `PRAGMA foreign_key_check` (oczekiwane 0 naruszeń), 13 zapytań, **zamyka połączenie** (`finally`), zapisuje plik `.sql` i rysuje ERD. Zwraca słownik do `results.json` (do 12 pierwszych wierszy każdego wyniku). |

## Wyniki (wszystkie sprawdzają testy)
| Pozycja | Wartość |
|---|---|
| Wiersze | Klienci 12, Produkty 16, Zamowienia 24, Szczegoly_Zamowienia 47, Platnosci 21 |
| Z2 produkty powyżej 100 zł | 11 z 16 |
| Z4 produkty w kategoriach | Akcesoria 5, Elektronika 5, AGD 3, Książki 2, Gry 1 |
| Z5 kategorie z więcej niż 3 produktami | Akcesoria, Elektronika |
| Z6 / Z7 / Z8 | 24 zamówienia; średnia cena 514,63 zł; wartość sprzedaży 21 124,00 zł |
| Z9 | najtańszy: Kabel USB-C 2 m (29,00); najdroższy: Laptop ProBook 15 (3 499,00) |
| Z11 klienci z więcej niż 2 zamówieniami | Anna Kowalska (4), Tomasz Lewandowski (3), Piotr Nowak (3), Michał Wójcik (3) |
| Z12 trzy najlepsze produkty | Kabel USB-C 2 m (12 szt.), Słuchawki bezprzewodowe (7), Mysz bezprzewodowa (6) |
| Z13 największy klient | Tomasz Lewandowski, 5 700,00 zł (na liście 11 klientów; klient 12 nie ma zamówień) |

## Warto wiedzieć
* **`INNER JOIN` ukrywa klientów bez zamówień.** Zapytanie 13 pokazuje 11 klientów, choć istnieje 12.
* **Typy pieniężne.** SQLite zapisuje `DECIMAL(10,2)` z *powinowactwem NUMERIC*, więc `1899.00` wraca jako liczba całkowita `1899`. Sprawozdanie Word i skrypt konsolowy formatują kwoty jawnie z dwoma miejscami.
* **Zaokrąglanie.** `ROUND` w SQLite zaokrągla połówki w górę (514,625 → 514,63), pandas zaokrągla połówki do parzystej. Test porównuje je przez `utils.round_half_up`.
* **Przenośny SQL.** Nazwy typów i ograniczenia są standardowe, więc skrypt działa też w MySQL lub PostgreSQL po drobnych zmianach (np. `AUTOINCREMENT`, usunięcie `PRAGMA`).
* **Uruchomienie:** `python main.py zadanie5`, `python -m zadania.zadanie5_sklep_internetowy` albo bez Pythona: `sqlite3 sklep_internetowy.db < sklep_internetowy.sql` (lub *Execute SQL* w DB Browser for SQLite).
