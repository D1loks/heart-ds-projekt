# `config.py` – konfiguracja projektu

**Cel.** Jedno miejsce na ścieżki, stałe, słowniki nazw kolumn i paletę kolorów. Każdy inny moduł
importuje go jako `from . import config as cfg`, więc zmiana ścieżki, ziarna losowości lub koloru
wymaga edycji tylko jednego pliku. Import modułu nie ma skutków ubocznych (nie tworzy folderów);
foldery tworzy `ensure_dirs()`.

Długość pliku: 65 linii. Zależności: tylko `pathlib`.

## Opis linia po linii

| Linie | Kod | Co robi |
|---|---|---|
| 1–5 | docstring modułu | Opisuje moduł (widoczny w `help(config)` i w IDE). |
| 6 | `from __future__ import annotations` | Pozwala używać nowoczesnej składni typów, np. `list[str] \| None`. |
| 8 | `from pathlib import Path` | Obiektowe ścieżki działające tak samo w Windows i Linuksie (`/` łączy fragmenty). |
| 11 | `ROOT = Path(__file__).resolve().parents[1]` | Katalog główny projektu. Plik to `analiza_danych/config.py`, więc `parents[0]` to `analiza_danych`, a `parents[1]` – folder projektu. Dzięki temu wszystkie ścieżki nie zależą od bieżącego katalogu. |
| 12–13 | `DATA_RAW`, `DATA_PROC` | `data/raw` (pliki wejściowe) i `data/processed` (oczyszczone CSV zapisywane przez kod). |
| 14 | `OUT = ROOT / "outputs"` | Korzeń wszystkich wyników. |
| 15–20 | `FIG_HEART`, `TABLES`, `DB_DIR`, `SQL_DIR`, `ZADANIE2_DIR`, `ZADANIE3_DIR` | Podfoldery `outputs/`: wykresy, tabele CSV, plik SQLite, skrypt SQL, wyniki zadań 2 i 3. |
| 22 | `CLEVELAND_RAW` | Surowy plik UCI `processed.cleveland.data` (bez nagłówka, 303 wiersze). |
| 23 | `OSRODKI_CSV` | Oczyszczony plik z czterech ośrodków używany w Zadaniu 3 (899 wierszy). |
| 24 | `SPRZEDAZ_SKLEPU_CSV` | Plik sprzedaży sklepu z Zadania 2 (20 wierszy, celowo „brudny”). |
| 26–29 | `DB_PATH`, `SQL_SCRIPT`, `RESULTS_JSON`, `BIG_TEST_CSV` | Pliki wynikowe: baza, wyeksportowany skrypt SQL, JSON ze wszystkimi liczbami oraz tymczasowy duży CSV z etapu Big Data (usuwany po użyciu). |
| 32–35 | `ensure_dirs()` | Tworzy wszystkie katalogi wyjściowe; `mkdir(parents=True, exist_ok=True)` tworzy brakujące katalogi nadrzędne i nie zgłasza błędu, gdy folder już istnieje. Wywoływana na początku każdego etapu. |
| 39 | `SEED = 42` | Ziarno losowości dla podziału train/test, modeli i walidacji krzyżowej – wyniki ML są powtarzalne. |
| 41–42 | `COLS_UCI` | 14 oryginalnych nazw kolumn UCI w kolejności z pliku (plik Cleveland nie ma nagłówka). |
| 44–48 | `NAZWY_PL` | Słownik zmiany nazw z angielskich nazw UCI na polskie nazwy projektu (`age → wiek`, `cp → typ_bolu` …). Dwa ostatnie wpisy (`source → osrodek`, `target → choroba`) są potrzebne tylko dla pliku z czterech ośrodków. |
| 50–51 | `BINS_WIEKU`, `ETYKIETY_WIEKU` | Granice grup wieku `[0, 44, 54, 64, 120]` i etykiety `do 44`, `45–54`, `55–64`, `65+` (dla `pd.cut`; prawa granica włączona, więc 44 należy do pierwszej grupy). |
| 53–55 | `OPIS_PLEC`, `OPIS_BOLU`, `OPIS_CHOROBY` | Słowniki kod → opis: płeć (0/1), typ bólu (1–4), status choroby (0/1). |
| 57 | `KOLUMNY_LICZBOWE` | Pięć kolumn liczbowych do statystyk opisowych i testów Manna–Whitneya. |
| 58–59 | `KOLUMNY_KORELACJI` | 10 kolumn macierzy korelacji (liczbowe + binarne + `choroba`). |
| 61–65 | `C_BRAK`, `C_CHORY`, `C_K`, `C_M`, `TXT`, `GRID` | Paleta: niebieski = brak choroby, pomarańczowy = choroba, fiolet = kobiety, zieleń = mężczyźni, plus kolory tekstu i siatki. |

## Jak coś zmienić
- Inne ziarno → linia 39.
- Nowy plik wejściowy → dodaj stałą ścieżki obok linii 22–24 i użyj jej w funkcji wczytującej.
- Inne grupy wieku → linie 50–51 **oraz** lista `zakresy` w `database.utworz_baze` (powtarza zakresy liczbowe).
