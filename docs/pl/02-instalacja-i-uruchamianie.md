# 2. Instalacja i uruchamianie

## Wymagania
- Python 3.10 lub nowszy (rozwijane na 3.13).
- Pakiety z `requirements.txt`: pandas, numpy, scipy, matplotlib, seaborn, scikit-learn, polars, dask, pytest.
  `polars` i `dask` są potrzebne tylko do porównania Big Data; bez nich te dwie metody zgłoszą błąd, a reszta działa.

## Instalacja
```bash
cd projekt_choroby_serca
python -m venv .venv
.venv\Scripts\activate            # Windows        (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
```
W PyCharmie: otwórz folder projektu, utwórz interpreter (venv), otwórz `requirements.txt` i wybierz *Install requirements*.

## Uruchamianie
```bash
python main.py                      # = python main.py wszystko : całość
python main.py wszystko --szybko    # bez testu Big Data 10 000x (szybciej, mniej RAM)
python main.py przygotowanie        # etapy 1-2
python main.py eksploracja          # etap 3
python main.py wykresy              # etap 4   (--pokaz otwiera okna)
python main.py sql                  # etap 5
python main.py ml                   # etap 6
python main.py bigdata              # etap 7
python main.py zadanie2             # zadanie 2
python main.py zadanie3             # zadanie 3
python main.py zadanie5             # zadanie 5: baza sklep_internetowy, ERD, 13 zapytań
python main.py lab6                 # laboratorium 6: regresja, Iris, CV, GridSearchCV
```
Samodzielne skrypty zadań (z katalogu projektu):
```bash
python -m zadania.zadanie1_charakterystyka
python -m zadania.zadanie2_czyszczenie_danych
python -m zadania.zadanie3_eksploracja
python -m zadania.zadanie4_wizualizacja       # otwiera kolejno 6 okien z wykresami – zamknij każde, by iść dalej
python -m zadania.zadanie5_sklep_internetowy  # wypisuje skrypt tworzący tabele i wyniki 13 zapytań
python -m zadania.lab6_analiza_zaawansowana   # wypisuje wyniki wszystkich sześciu zadań laboratorium
```
Testy: `python -m pytest -q` → `36 passed`.

## Czas i pamięć
Pełne uruchomienie trwa ok. 20 s na szybkim komputerze z Linuksem i ok. 45 s na typowym PC z Windows.
Test Big Data 10 000× zapisuje tymczasowy plik CSV ok. 75 MB i potrzebuje ok. 600 MB RAM; na słabym komputerze użyj `--szybko`.

## Gdzie trafiają wyniki
Zobacz [Dane → pliki wynikowe](04-dane.md#pliki-wynikowe). Po uruchomieniu otwórz `outputs/results.json` (wszystkie liczby)
i `outputs/wykresy_heart/` (wykresy).

## Użycie modułów we własnym kodzie
```python
from analiza_danych import heart_data, eda
raw = heart_data.wczytaj_cleveland()
df, raport = heart_data.przygotuj_cleveland(raw)
wyniki, corr = eda.przeprowadz_eda(df)
print(wyniki["testy_chi2"]["plec_x_choroba"])
```
