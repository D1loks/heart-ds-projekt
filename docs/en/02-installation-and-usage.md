# 2. Installation and usage

## Requirements
- Python 3.10 or newer (developed on 3.13).
- Packages from `requirements.txt`: pandas, numpy, scipy, matplotlib, seaborn, scikit-learn, polars, dask, pytest.
  `polars` and `dask` are needed only for the Big Data comparison; without them that comparison reports an error for those two methods and the rest still works.

## Installation
```bash
cd projekt_choroby_serca
python -m venv .venv
.venv\Scripts\activate            # Windows        (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
```
In PyCharm: open the project folder, create the interpreter (venv), open `requirements.txt` and choose *Install requirements*.

## Running
```bash
python main.py                      # = python main.py wszystko : everything
python main.py wszystko --szybko    # without the 10 000x Big Data test (faster, less RAM)
python main.py przygotowanie        # stages 1-2
python main.py eksploracja          # stage 3
python main.py wykresy              # stage 4   (add --pokaz to open the windows)
python main.py sql                  # stage 5
python main.py ml                   # stage 6
python main.py bigdata              # stage 7
python main.py zadanie2             # task 2
python main.py zadanie3             # task 3
python main.py zadanie5             # task 5: sklep_internetowy database, ERD, 13 queries
python main.py lab6                 # laboratory 6: regression, Iris, CV, GridSearchCV
```
Stand-alone task scripts (run from the project folder):
```bash
python -m zadania.zadanie1_charakterystyka
python -m zadania.zadanie2_czyszczenie_danych
python -m zadania.zadanie3_eksploracja
python -m zadania.zadanie4_wizualizacja       # opens 6 chart windows one by one – close each to continue
python -m zadania.zadanie5_sklep_internetowy  # prints the schema script and the results of 13 queries
python -m zadania.lab6_analiza_zaawansowana   # prints the results of all six laboratory tasks
```
Tests: `python -m pytest -q` → `36 passed`.

## Timing and memory
A full run takes about 20 s on a fast Linux machine and about 45 s on a typical Windows PC. The
10 000× Big Data test writes a ≈ 75 MB temporary CSV and needs about 600 MB of RAM; use `--szybko` on a weak machine.

## Where the results go
See [Data → output files](04-data.md#output-files). After a run open `outputs/results.json` for all numbers and
`outputs/wykresy_heart/` for charts.

## Using the modules from your own code
```python
from analiza_danych import heart_data, eda
raw = heart_data.wczytaj_cleveland()
df, report = heart_data.przygotuj_cleveland(raw)
results, corr = eda.przeprowadz_eda(df)
print(results["testy_chi2"]["plec_x_choroba"])
```
