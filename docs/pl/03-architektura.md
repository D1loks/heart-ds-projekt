# 3. Architektura

## Struktura folderów
```
projekt_choroby_serca/
├── main.py                 punkt wejścia (wiersz poleceń)
├── requirements.txt, pytest.ini, README.md
├── analiza_danych/         pakiet: cała logika
│   ├── config.py           ścieżki, stałe, paleta             (bez zależności)
│   ├── utils.py            zaokrąglanie, JSON, logi, zapis wykresów
│   ├── cleaning.py         uniwersalne czyszczenie danych
│   ├── sales.py            czyszczenie sprzedaży (używa cleaning)
│   ├── heart_data.py       wczytanie/przygotowanie danych o sercu (używa cleaning)
│   ├── profil.py           opis datasetu
│   ├── eda.py              statystyka, testy, NumPy
│   ├── visualization.py    7 wykresów
│   ├── database.py         SQLite + SQL
│   ├── sklep.py            baza sklep_internetowy + ERD + SQL (zadanie 5)
│   ├── lab6.py             regresja, klasyfikacja, CV, strojenie (laboratorium 6)
│   ├── modeling.py         Scikit-learn
│   ├── bigdata.py          pamięć i skalowanie
│   └── pipeline.py         wywołuje etapy po kolei
├── zadania/                samodzielne skrypty zadań 1–5 i Lab 6
├── tests/                  pytest
├── data/raw/               dane wejściowe (nigdy nie modyfikowane)
├── data/processed/         oczyszczone pliki CSV zapisywane przez kod
├── docs/                   sprawozdanie Word + ta dokumentacja
└── outputs/                wykresy, tabele, baza, skrypt SQL, results.json
```

## Warstwy
```
          main.py            zadania/*.py             tests/
              │                   │                     │
              └────────────┬──────┴─────────────────────┘
                           ▼
                      pipeline.py            ← orkiestracja
                           │
   ┌──────────┬────────────┼────────────┬────────────┬───────────┐
   ▼          ▼            ▼            ▼            ▼           ▼
heart_data   eda     visualization   database    modeling     bigdata     sales   sklep   lab6
  profil                                                                  (cleaning)
   └──────────┴────────────┴────────────┴────────────┴───────────┘
                           ▼
                  utils.py   config.py        ← wspólny fundament
```
Zasada: **niższa warstwa nigdy nie importuje wyższej.** `config` nie importuje niczego z projektu;
`utils` importuje tylko `config`; moduły analizy importują `config`/`utils`/`cleaning`; moduły analizy są importowane tylko przez `pipeline`.

## Przepływ danych głównego potoku
```
processed.cleveland.data ──► wczytaj_cleveland ──► przygotuj_cleveland ──► df (303 × 19)
                                                                           │
        ┌──────────────────────┬─────────────────────┬────────────────────┼───────────────┐
        ▼                      ▼                     ▼                    ▼               ▼
  przeprowadz_eda      generuj_wykresy       utworz_baze + SQL   uruchom_klasyfikacje  uruchom_bigdata
  (wyniki + corr)      (7 PNG)               (heart.db, 13 CSV)  (3 PNG + metryki)     (tabele)
        └──────────────────────┴─────────────────────┴────────────────────┴───────────────┘
                                         ▼
                              outputs/results.json

zadanie5 ──► sklep.uruchom_sklep ──► outputs/sklep_internetowy/ (.sql, .db, ERD, 13 CSV) + results.json
lab6     ──► lab6.uruchom_lab6   ──► outputs/lab6/ (6 PNG, 3 CSV) + results.json
```

## Decyzje projektowe
| Decyzja | Powód |
|---|---|
| Funkcje zwracają słowniki, zapisuje je `pipeline` | analiza da się testować bez plików |
| `results.json` jest scalany (`dict.update`), nie nadpisywany | można uruchomić pojedynczy etap |
| `round_half_up` zamiast `round` | Pandas i SQLite muszą dawać identyczne tabele (zob. `utils.md`) |
| Duplikaty po kluczu biznesowym | powtórzone zakupy różnią się `id` i datą; samo `duplicated()` nic nie znajduje |
| Odstające raportowane, nie usuwane | wartości skrajne (rower 4 500 zł, cholesterol 564) są prawdziwe |
| `Pipeline` + `ColumnTransformer` | skalowanie uczone tylko na zbiorze treningowym → brak wycieku danych |
| Baza zadania 5 powstaje z tekstowych skryptów SQL | ten sam tekst jest wykonywany w SQLite i zapisywany jako `sklep_internetowy.sql`, więc plik i wyniki nie mogą się rozjechać |
| Lab 6: imputacja, kodowanie i skalowanie w `Pipeline` | transformery uczą się tylko na danych treningowych (także w każdym foldzie CV) – brak wycieku |
| Model wybierany wg ROC AUC z CV | zbiór testowy ma tylko 61 wierszy – za szumny do wyboru |
| Big Data mierzone w osobnych procesach | szczytowa pamięć jednej metody nie może zawierać innej |
| Backend `Agg` tylko bez ekranu | działa na serwerze, a na pulpicie nadal pokazuje okna |
| Foldery tworzy `ensure_dirs()`, nie import | zaimportowanie modułu nie ma efektów ubocznych |
