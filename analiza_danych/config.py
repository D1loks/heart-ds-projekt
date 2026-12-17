"""Konfiguracja projektu: ścieżki, stałe, słowniki nazw i paleta kolorów.

Wszystkie moduły importują ustawienia stąd, dzięki czemu zmiana ścieżki, ziarna
losowości czy kolorów wymaga edycji tylko jednego pliku.
"""
from __future__ import annotations

from pathlib import Path

# ----------------------------------------------------------------------------- ścieżki
ROOT = Path(__file__).resolve().parents[1]
DATA_RAW = ROOT / "data" / "raw"
DATA_PROC = ROOT / "data" / "processed"
OUT = ROOT / "outputs"
FIG_HEART = OUT / "wykresy_heart"
TABLES = OUT / "tabele"
DB_DIR = OUT / "baza"
SQL_DIR = OUT / "sql"
ZADANIE2_DIR = OUT / "zadanie2"
ZADANIE3_DIR = OUT / "zadanie3"

CLEVELAND_RAW = DATA_RAW / "processed.cleveland.data"
OSRODKI_CSV = DATA_RAW / "heart_disease_4_osrodki_clean.csv"
SPRZEDAZ_SKLEPU_CSV = DATA_RAW / "sprzedaz_sklepu.csv"

DB_PATH = DB_DIR / "heart.db"
SQL_SCRIPT = SQL_DIR / "zapytania.sql"
RESULTS_JSON = OUT / "results.json"
BIG_TEST_CSV = OUT / "_big_test.csv"


def ensure_dirs() -> None:
    """Tworzy wszystkie katalogi wyjściowe (jeśli jeszcze nie istnieją)."""
    for d in (DATA_PROC, OUT, FIG_HEART, TABLES, DB_DIR, SQL_DIR, ZADANIE2_DIR, ZADANIE3_DIR):
        d.mkdir(parents=True, exist_ok=True)


# ----------------------------------------------------------------------------- dataset
SEED = 42

COLS_UCI = ["age", "sex", "cp", "trestbps", "chol", "fbs", "restecg", "thalach",
            "exang", "oldpeak", "slope", "ca", "thal", "num"]

NAZWY_PL = {"age": "wiek", "sex": "plec", "cp": "typ_bolu", "trestbps": "cisnienie_spocz",
            "chol": "cholesterol", "fbs": "cukier_na_czczo", "restecg": "ekg_spocz",
            "thalach": "tetno_max", "exang": "dlawica_wysilkowa", "oldpeak": "oldpeak",
            "slope": "nachylenie_st", "ca": "liczba_naczyn", "thal": "thal", "num": "num",
            "source": "osrodek", "target": "choroba"}

BINS_WIEKU = [0, 44, 54, 64, 120]
ETYKIETY_WIEKU = ["do 44", "45–54", "55–64", "65+"]

OPIS_PLEC = {0: "Kobieta", 1: "Mężczyzna"}
OPIS_BOLU = {1: "typowa dławica", 2: "nietypowa dławica", 3: "ból niedławicowy", 4: "bezobjawowy"}
OPIS_CHOROBY = {0: "Brak choroby", 1: "Choroba serca"}

KOLUMNY_LICZBOWE = ["wiek", "cisnienie_spocz", "cholesterol", "tetno_max", "oldpeak"]
KOLUMNY_KORELACJI = ["wiek", "cisnienie_spocz", "cholesterol", "tetno_max", "oldpeak", "liczba_naczyn",
                     "plec", "cukier_na_czczo", "dlawica_wysilkowa", "choroba"]

# ----------------------------------------------------------------------------- kolory
# Paleta sprawdzona walidatorem (rozróżnialna także przy zaburzeniach widzenia barw).
C_BRAK, C_CHORY = "#257de0", "#f47230"   # status: brak choroby / choroba serca
C_K, C_M = "#6a4ce2", "#00b894"          # płeć: kobiety / mężczyźni
TXT, GRID = "#191919", "#d9d9d9"
