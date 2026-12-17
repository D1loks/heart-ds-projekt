# 1. Przegląd

## Cel
Zbadanie, jakie czynniki wiążą się z chorobą serca w danych UCI *Heart Disease* (część Cleveland,
303 pacjentów) – ze szczególnym uwzględnieniem różnic między kobietami i mężczyznami w grupach
wiekowych – oraz zbudowanie **edukacyjnego** modelu klasyfikacyjnego.

## Co robi aplikacja
1. **Zadanie 1** – charakteryzuje zbiór danych (źródło, zmienne, pytania badawcze).
2. **Zadanie 2** – czyści celowo „brudny” plik sprzedaży sklepu (braki, powtórzone zakupy, warianty zapisu,
   błędne wartości, wartość odstająca) i tworzy raport przed/po.
3. **Zadanie 3** – eksploruje drugi zbiór (899 pacjentów z czterech ośrodków) w Pandas i NumPy.
4. **Zadanie 4** – rysuje sześć wykresów sprzedaży sklepu (Matplotlib + Seaborn).
5. **Zadanie 5** – projektuje relacyjną bazę `sklep_internetowy` (5 tabel, ERD, dane przykładowe), tworzy plik `sklep_internetowy.sql` i wykonuje 13 zapytań SQL.
6. **Laboratorium 6** – analiza zaawansowana: regresja liniowa, drzewo i las losowy na własnych danych (maksymalne tętno), cztery klasyfikatory Iris, 5-krotna walidacja krzyżowa, `GridSearchCV` i funkcje predykcji.
7. **Etapy 1–2** – wczytuje i czyści dane Cleveland, dodaje kolumny pochodne.
8. **Etap 3** – filtrowanie, sortowanie, agregacje, korelacje, testy χ² i Manna–Whitneya, operacje NumPy.
9. **Etap 4** – siedem wykresów.
10. **Etap 5** – baza SQLite z siedmioma tabelami i 13 zapytań SQL.
11. **Etap 6** – cztery klasyfikatory porównane walidacją krzyżową, strojony las losowy, analiza podgrup.
12. **Etap 7** – pamięć i czas dla do 3 mln (symulowanych) rekordów; Pandas vs `chunksize` vs Polars vs Dask.

## Technologie
| Obszar | Biblioteka |
|---|---|
| Dane | `pandas`, `numpy`, `scipy` |
| Wykresy | `matplotlib`, `seaborn` |
| Uczenie maszynowe | `scikit-learn` |
| Baza danych | `sqlite3` (biblioteka standardowa) |
| Big Data (opcjonalnie) | `polars`, `dask` |
| Testy | `pytest` |

## Zasady projektowe
- **Logika w pakiecie, cienkie „nakładki” wokół niego.** Całe obliczenia są w `analiza_danych/`; `main.py`
  i `zadania/*.py` tylko je wywołują i wypisują wyniki.
- **Jedno źródło liczb.** Każdy etap zapisuje wyniki w `outputs/results.json`; sprawozdanie Word cytuje ten plik.
- **Powtarzalność.** Stałe ziarno (`SEED = 42`), brak ukrytego stanu; baza i plik wyników są budowane od nowa przy pełnym uruchomieniu.
- **Wieloplatformowość.** Ścieżki przez `pathlib`; pomiar pamięci ma gałąź dla Windows, Linuksa i macOS.
- **Bezpieczeństwo danych.** Dane wejściowe nigdy nie są nadpisywane; czyszczenie zwraca nowe ramki i pliki.
- **Testy.** 36 testów pilnuje liczb cytowanych w sprawozdaniu.
