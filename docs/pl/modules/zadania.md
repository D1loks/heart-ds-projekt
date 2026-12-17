# `zadania/` – skrypty zadań 1–5 i Laboratorium 6

Każdy skrypt to **cienka nakładka**: wywołuje funkcje z `analiza_danych` i wypisuje odpowiedzi w formacie
polecenia. Uruchamiaj z folderu projektu jako moduły:
`python -m zadania.zadanie1_charakterystyka` (i tak dalej). `__init__.py` jest pusty i tylko czyni
folder pakietem.

## `zadanie1_charakterystyka.py` (30 linii)
| Linie | Co robi |
|---|---|
| 5–11 | importy; `pd.set_option` poszerza wyjście konsoli (szerokość 160, 20 kolumn, 70 znaków na komórkę). |
| 13–15 | wczytuje Cleveland, czyści, buduje słownik profilu (`profil_datasetu`). |
| 17–23 | wypisuje cel, źródło, liczbę wierszy/kolumn, nazwy kolumn, rozkład `num`, płci i wieku. |
| 24–27 | wypisuje tabelę opisu zmiennych i strukturę płeć × grupa wiekowa. |
| 28–30 | wypisuje pięć pytań badawczych. |

## `zadanie2_czyszczenie_danych.py` (40 linii)
| Linie | Co robi |
|---|---|
| 13–22 | wczytuje surowy CSV sprzedaży i go **bada**: `head`, `shape`, `info`, liczba i % braków, raport braków, duplikaty, ilość < 0, ocena poza 1–5. |
| 24–25 | uruchamia `sales.oczysc_sprzedaz` i zapisuje oczyszczony CSV + raport. |
| 27–35 | pokazuje oczyszczone dane: produkty, unikalne miasta, typy, średnia/max/min cena, łączna sprzedaż, liczby i sprzedaż wg kategorii i miasta. |
| 36–38 | wypisuje porównanie przed/po. |
| 39–40 | wypisuje ścieżkę i wygenerowany raport Markdown. |

## `zadanie3_eksploracja.py` (34 linie)
Wczytuje dane z czterech ośrodków (`wczytaj_osrodki`), uruchamia `eda.eda_osrodki` i wypisuje siedem wymaganych części:
(1) filtrowanie, (2) sortowanie, (3) agregacja, (4) `groupby`, (5) statystyki opisowe + odstające IQR,
(6) korelacje, (7) wyniki NumPy (`json.dumps(..., ensure_ascii=False)` zachowuje polskie litery).

## `zadanie4_wizualizacja.py` (109 linii) – **samodzielny**
To jedyny skrypt zadania, który nie używa pakietu. Jest napisany prostym stylem z zajęć.

| Linie | Kod | Co robi |
|---|---|---|
| 6–10 | importy | `Path`, `matplotlib.pyplot`, `pandas`, `seaborn`. |
| 13–15 | ścieżki + `read_csv` | Ścieżki wyliczane z położenia samego skryptu (`Path(__file__)`), więc skrypt działa z dowolnego folderu; czyta `data/raw/sprzedaz.csv` (`utf-8-sig` usuwa BOM). |
| 17–27 | inspekcja | `head(10)`, `shape`, `dtypes`, `isnull().sum()`. |
| 29 | `pd.to_datetime` | Tekst → data, potrzebne do grupowania po miesiącach. |
| 30 | `wartosc_sprzedazy` | Cena × ilość dla zamówienia. |
| 32–33 | styl + folder | Seaborn `whitegrid`; tworzy `outputs/wykresy_sprzedaz`. |
| 35–47 | **Wykres 1 – słupkowy** | `groupby("kategoria")` suma sprzedaży → `plot(kind="bar")`; tytuł, opisy osi, obrócone etykiety, `tight_layout`, `savefig`, `show`, `close`. |
| 49–63 | **Wykres 2 – liniowy** | `dt.to_period("M")` → miesiąc; suma miesięczna; linia z markerami (najlepszy miesiąc: maj, 61 165,28 zł). |
| 65–75 | **Wykres 3 – kołowy** | `value_counts()` metod płatności, `autopct="%1.1f%%"`, `startangle=90`, `axis("equal")` utrzymuje koło okrągłym. |
| 77–86 | **Wykres 4 – histogram** | `plt.hist(cena, bins=12, edgecolor="black")`. |
| 88–97 | **Wykres 5 – punktowy** | cena vs ilość, `alpha=0.7` pokazuje nakładające się punkty (r = 0,07: brak związku). |
| 99–109 | **Wykres 6 – pudełkowy** | `sns.boxplot` wartości sprzedaży wg kategorii. |

Każdy wykres kończy się tymi samymi czterema liniami: `savefig` (plik), `show` (okno), `close` (zwolnienie pamięci).
`plt.show()` blokuje skrypt do zamknięcia okna.

## `zadanie5_sklep_internetowy.py` (31 linii)
Cienka nakładka na `analiza_danych.sklep` (zob. [sklep](sklep.md)).

| Linie | Co robi |
|---|---|
| 1–5 | docstring: jak uruchomić (`python -m zadania.zadanie5_sklep_internetowy`) i jakie pliki powstają w `outputs/sklep_internetowy/`. |
| 6–12 | importy; `pd.set_option` poszerza konsolę (szerokość 170, 20 kolumn, 40 znaków na komórkę). |
| 14–19 | **Część I**: `sklep.utworz_baze()` buduje bazę; wypisuje liczbę wierszy w tabelach, wynik `PRAGMA foreign_key_check` (pusta lista = brak naruszeń) i skrypt tworzący tabele. |
| 21–26 | **Części II i III**: dla każdego z 13 zapytań wypisuje numer, polecenie SQL, zadanie, tekst SQL i wynik jako `DataFrame` bez indeksu; potem `con.close()`. |
| 28–31 | zapisuje `sklep_internetowy.sql` i rysuje ERD; wypisuje obie ścieżki. |

## `lab6_analiza_zaawansowana.py` (75 linii)
Cienka nakładka na `analiza_danych.lab6` (zob. [lab6](lab6.md)); wypisuje wszystkie sześć zadań Laboratorium 6.

| Linie | Co robi |
|---|---|
| 1–12 | docstring, importy (`numpy`, `pandas`, `lab6`), szerokość konsoli. |
| 14–26 | **Zadanie 1**: pierwsze 10 wierszy, wymiar, typy, braki; czyszczenie (duplikaty, wiersze bez celu); korelacje z celem; rysuje mapę cieplną. |
| 27–37 | **Zadanie 2**: podział 80/20, metryki regresji liniowej (MAE, MSE, RMSE, R²), pięć przykładowych prognoz, wykres punktowy. |
| 38–45 | **Zadanie 3**: tabela trzech regresorów, najniższe RMSE, wykres słupkowy i krzywa przeuczenia drzewa (co trzecia głębokość). |
| 46–59 | **Zadanie 4**: Iris – początek tabeli, wymiar, liczebność klas, `describe`, histogramy; dopasowuje cztery klasyfikatory, wypisuje accuracy / precision / recall / F1 i rysuje macierze pomyłek. |
| 60–68 | **Zadanie 5**: pięć dokładności CV, średnia przed, najlepsze hiperparametry, średnia po, metryki testowe KNN przed i po strojeniu. |
| 69–75 | **Zadanie 6**: pięć kwiatów Iris i pięciu pacjentów przekazanych do `przewidz_gatunek` i `przewidz_tetno`. |
