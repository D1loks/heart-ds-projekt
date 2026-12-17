# `pipeline.py` – orkiestracja etapów

**Cel.** Każdy etap projektu to osobna funkcja; `uruchom_wszystko` je łączy. Moduł nie zawiera logiki
analitycznej – tylko wywołuje inne moduły, loguje postęp i zapisuje wyniki w `outputs/results.json`,
jedynym źródle liczb dla dokumentacji. Długość pliku: 147 linii.

## Przepływ danych
```
etap_przygotowanie ──► df ──► etap_eksploracja ──► corr ──► etap_wizualizacja
                         │
                         ├──► etap_sql
                         ├──► etap_ml
                         └──► etap_bigdata
zadanie2(), zadanie3(), zadanie5() i laboratorium6()  nie zależą od ramki danych Cleveland
```

## Opis linia po linii

| Linie | Kod | Co robi |
|---|---|---|
| 1–4 | docstring | Rola modułu. |
| 8–14 | importy | `time`, `pandas`, wszystkie moduły etapów, `config`, `get_logger`, `load_json`, `save_json`, `setup_style`. |
| 16 | `log = get_logger()` | Logger modułu. |
| 19–23 | `_zapisz(wyniki)` | **Scala** nowe wyniki z istniejącym `results.json` (`dict.update`) – dzięki temu można uruchomić jeden etap bez kasowania pozostałych. |
| 26–36 | `etap_przygotowanie` | Etapy 1–2. Tworzy foldery, wczytuje surowy plik, `przygotuj_cleveland`, zapisuje `heart_raw.csv`/`heart_clean.csv`, dodaje profil datasetu, loguje, zapisuje wyniki. Zwraca `(raw, df, raport)`. |
| 39–45 | `etap_eksploracja(df)` | Etap 3: `eda.przeprowadz_eda`, zapis tabeli płeć × wiek do CSV, zapis wyników. Zwraca wyniki i macierz korelacji. |
| 48–53 | `etap_wizualizacja(df, corr, show)` | Etap 4: siedem wykresów; zapisuje dane wykresów 3 i 4. |
| 56–64 | `etap_sql(df)` | Etap 5: buduje bazę, liczy wiersze, sprawdza klucze obce, wykonuje 13 zapytań, **zamyka połączenie**. |
| 67–73 | `etap_ml(df, show)` | Etap 6: klasyfikacja; loguje najlepszy model. |
| 76–81 | `etap_bigdata(df, mnozniki)` | Etap 7. |
| 84–91 | `zadanie2()` | Zadanie 2: wczytanie → czyszczenie → zapis CSV + raportu → zapis raportu w wynikach. |
| 94–103 | `zadanie3()` | Zadanie 3: wczytuje dane z czterech ośrodków, uruchamia `eda_osrodki`, zapisuje sześć tabel wyników jako CSV z separatorem `;`, zapisuje wyniki. |
| 106–113 | `zadanie5()` | Zadanie 5: `sklep.uruchom_sklep()` buduje bazę `sklep_internetowy`, wykonuje 13 zapytań, zapisuje plik `.sql` i ERD; zwrócony słownik (liczby wierszy, pierwsze wiersze każdego wyniku) trafia pod klucz `zadanie5`; loguje rozmiary tabel. |
| 116–124 | `laboratorium6()` | Laboratorium 6: `lab6.uruchom_lab6()` wykonuje sześć zadań (regresja na własnych danych, klasyfikacja Iris, walidacja krzyżowa, GridSearchCV, predykcje); zwrócony słownik trafia pod klucz `lab6`; loguje najlepszy regresor i parametry dostrojonego KNN. |
| 127–144 | `uruchom_wszystko` | Startuje stoper; **usuwa stary `results.json`** (131), by wyniki pochodziły tylko z tego uruchomienia; wykonuje zadanie 2, zadanie 3, zadanie 5, laboratorium 6, etapy 1–6 i (jeśli lista mnożników niepusta) etap 7; loguje łączny czas (≈ 22 s na Linuksie, ≈ 43 s na PC autora z Windows); zwraca zawartość JSON. |
| 147 | `setup_style()` | Jednorazowe zastosowanie stylu wykresów przy imporcie. |
