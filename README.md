# Analiza czynników związanych z występowaniem chorób serca – projekt w Pythonie

Projekt zaliczeniowy z przedmiotu *Analiza zestawów danych* (WSPA Lublin, Informatyka, specjalność SI).
**Autor:** Danylo Chubatiuk, nr albumu 24132.

Projekt łączy w jedną aplikację zadania laboratoryjne (czyszczenie danych, eksploracja Pandas/NumPy, wizualizacja sprzedaży)
oraz wszystkie etapy projektu zaliczeniowego (dataset, przygotowanie danych, wizualizacja, SQL,
Scikit-learn, Big Data). Model klasyfikacyjny ma charakter **wyłącznie edukacyjny** i nie jest narzędziem diagnostycznym.

Dane: UCI Machine Learning Repository, *Heart Disease* (ID 45), https://archive.ics.uci.edu/dataset/45/heart+disease (CC BY 4.0).

## Struktura
```
projekt_choroby_serca/
├── main.py                    # punkt wejścia (wiersz poleceń)
├── requirements.txt, pytest.ini
├── analiza_danych/            # pakiet z logiką projektu
│   ├── config.py              # ścieżki, stałe, kolory
│   ├── utils.py               # zaokrąglanie, JSON, zapis wykresów, logowanie
│   ├── cleaning.py            # uniwersalne czyszczenie danych (Zadanie 2)
│   ├── sales.py               # czyszczenie danych o sprzedaży (Zadanie 2)
│   ├── heart_data.py          # wczytanie/przygotowanie danych o sercu (Etapy 1–2, Zadanie 3)
│   ├── profil.py              # charakterystyka datasetu (Zadanie 1)
│   ├── eda.py                 # Pandas + NumPy + testy (Zadanie 3, Etap 3)
│   ├── visualization.py       # 7 wykresów (Etap 4)
│   ├── database.py            # SQLite + 13 zapytań (Etap 5)
│   ├── sklep.py               # baza sklep_internetowy, ERD, 13 zapytań SQL (Zadanie 5)
│   ├── lab6.py                # regresja, klasyfikacja Iris, CV, GridSearchCV (Laboratorium 6)
│   ├── modeling.py            # Scikit-learn (Etap 6)
│   ├── bigdata.py             # skalowanie i pamięć (Etap 7)
│   └── pipeline.py            # uruchamianie etapów
├── zadania/                   # samodzielne skrypty zadań 1–5 i Lab 6
├── tests/                     # 36 testów pytest
├── data/raw/                  # dane źródłowe
├── data/processed/            # dane po czyszczeniu (tworzone przy uruchomieniu)
├── docs/                      # dokumentacja: sprawozdanie Word + docs/en, docs/pl (dokumentacja programistyczna)
└── outputs/                   # wyniki: wykresy, tabele, baza SQLite, results.json
```

## Instalacja i uruchomienie (Python 3.10+)
```
python -m venv .venv
.venv\Scripts\activate          # Windows   (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt

python main.py wszystko          # całość: Zadania 2–3 + Etapy 1–7 (ok. 1 minuta)
python main.py wszystko --szybko # bez najcięższego testu Big Data
python main.py przygotowanie     # tylko Etapy 1–2
python main.py eksploracja       # Etap 3
python main.py wykresy           # Etap 4
python main.py sql               # Etap 5
python main.py ml                # Etap 6
python main.py bigdata           # Etap 7
python main.py zadanie2          # czyszczenie danych sprzedaży
python main.py zadanie3          # eksploracja zbioru z 4 ośrodków
python main.py zadanie5          # baza sklep_internetowy: ERD, plik .sql, 13 zapytań -> outputs/sklep_internetowy/
python main.py lab6              # Laboratorium 6: regresja, Iris, CV, GridSearchCV -> outputs/lab6/

python -m zadania.zadanie1_charakterystyka   # samodzielne skrypty zadań
python -m zadania.zadanie2_czyszczenie_danych
python -m zadania.zadanie3_eksploracja
python -m zadania.zadanie4_wizualizacja      # 6 wykresów sprzedaży -> outputs/wykresy_sprzedaz/
python -m zadania.zadanie5_sklep_internetowy # baza danych sklepu + zapytania SQL (wynik w konsoli)
python -m zadania.lab6_analiza_zaawansowana  # Laboratorium 6 (wynik w konsoli)

python -m pytest                 # testy
```
Wszystkie komendy uruchamiaj z katalogu projektu. Wyniki liczbowe trafiają do `outputs/results.json`,
wykresy do `outputs/wykresy_heart/`, baza do `outputs/baza/heart.db`, skrypt SQL do `outputs/sql/zapytania.sql`.
Zadanie 5 (baza `sklep_internetowy`): plik `outputs/sklep_internetowy/sklep_internetowy.sql`, baza `.db`, diagram ERD i wyniki 13 zapytań.
Laboratorium 6: wykresy i tabele w `outputs/lab6/`.

## Dokumentacja
| Dokument | Gdzie |
|---|---|
| Sprawozdanie z projektu (Word) | `docs/Danylo_Chubatiuk_Heart_Disease_Python_Dokumentacja.docx` |
| Dokumentacja programistyczna – angielski (opis każdej linii kodu) | [`docs/en/README.md`](docs/en/README.md) |
| Dokumentacja programistyczna – polski | [`docs/pl/README.md`](docs/pl/README.md) |
