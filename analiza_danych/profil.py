"""Charakterystyka datasetu (Zadanie 1 / Etap 1): źródło, opis zmiennych, rozkłady, pytania badawcze."""
from __future__ import annotations

import pandas as pd

from . import config as cfg

ZRODLO = {
    "nazwa": "Heart Disease (część Cleveland)",
    "repozytorium": "UCI Machine Learning Repository, ID 45",
    "url": "https://archive.ics.uci.edu/dataset/45/heart+disease",
    "autorzy": "Andras Janosi, William Steinbrunn, Matthias Pfisterer, Robert Detrano",
    "licencja": "CC BY 4.0",
    "plik": "processed.cleveland.data",
}

OPIS_ZMIENNYCH = [
    # kolumna UCI, nazwa w projekcie, opis, typ, wartości
    ("age", "wiek", "wiek pacjenta (lata)", "liczbowa", "29–77"),
    ("sex", "plec", "płeć", "kategoryczna", "1 = mężczyzna, 0 = kobieta"),
    ("cp", "typ_bolu", "typ bólu w klatce piersiowej", "kategoryczna", "1 typowa dławica, 2 nietypowa, 3 ból niedławicowy, 4 bezobjawowy"),
    ("trestbps", "cisnienie_spocz", "ciśnienie spoczynkowe (mm Hg)", "liczbowa", "94–200"),
    ("chol", "cholesterol", "cholesterol całkowity (mg/dl)", "liczbowa", "126–564"),
    ("fbs", "cukier_na_czczo", "cukier na czczo > 120 mg/dl", "binarna", "1 = tak, 0 = nie"),
    ("restecg", "ekg_spocz", "wynik spoczynkowego EKG", "kategoryczna", "0 prawidłowy, 1 zmiany ST-T, 2 przerost lewej komory"),
    ("thalach", "tetno_max", "maksymalne tętno w teście wysiłkowym", "liczbowa", "71–202"),
    ("exang", "dlawica_wysilkowa", "dławica wywołana wysiłkiem", "binarna", "1 = tak, 0 = nie"),
    ("oldpeak", "oldpeak", "obniżenie odcinka ST wywołane wysiłkiem", "liczbowa", "0,0–6,2"),
    ("slope", "nachylenie_st", "nachylenie odcinka ST w szczycie wysiłku", "kategoryczna", "1 wznoszące, 2 płaskie, 3 opadające"),
    ("ca", "liczba_naczyn", "liczba naczyń zabarwionych w fluoroskopii", "liczbowa (dyskretna)", "0–3"),
    ("thal", "thal", "wynik testu talowego", "kategoryczna", "3 norma, 6 ubytek stały, 7 ubytek odwracalny"),
    ("num", "num", "zmienna docelowa: obecność choroby serca", "kategoryczna", "0 brak choroby, 1–4 choroba o rosnącym nasileniu"),
]

PYTANIA_BADAWCZE = [
    "Czy płeć i wiek pacjenta wiążą się z częstszym występowaniem choroby serca?",
    "Czy różnica w częstości choroby między kobietami i mężczyznami utrzymuje się w każdej grupie wiekowej?",
    "Czy pacjenci z chorobą serca mają wyższe ciśnienie spoczynkowe i cholesterol niż pacjenci bez choroby?",
    "Które zmienne najsilniej wiążą się ze zmienną docelową?",
    "Z jaką dokładnością model uczenia maszynowego klasyfikuje przypadki?",
]

CEL_ANALIZY = ("Zbadanie czynników związanych z występowaniem choroby serca (ze szczególnym uwzględnieniem różnic między "
               "kobietami i mężczyznami w grupach wiekowych) oraz zbudowanie edukacyjnego modelu klasyfikacyjnego.")


def tabela_opisu_zmiennych() -> pd.DataFrame:
    """Zwraca opis zmiennych (kolumna UCI, nazwa projektowa, opis, typ, wartości) jako DataFrame."""
    return pd.DataFrame(OPIS_ZMIENNYCH, columns=["kolumna_UCI", "nazwa_w_projekcie", "opis", "typ", "wartosci"])


def tabela_plec_wiek(df: pd.DataFrame) -> pd.DataFrame:
    """Struktura próby: liczba pacjentów, chorzy i odsetek chorych wg płci i grupy wiekowej."""
    g = df.groupby(["plec_opis", "grupa_wiekowa"], observed=False)["choroba"].agg(liczba="size", chorzy="sum").reset_index()
    g["odsetek_chorych"] = (100 * g["chorzy"] / g["liczba"]).round(1)
    return g


def profil_datasetu(raw: pd.DataFrame, df: pd.DataFrame) -> dict:
    """Zbiera charakterystykę datasetu: źródło, wymiary, kolumny, rozkład zmiennej docelowej i płci."""
    return {"zrodlo": ZRODLO, "cel": CEL_ANALIZY, "rekordy": int(raw.shape[0]), "kolumny_liczba": int(raw.shape[1]),
            "kolumny": list(raw.columns), "rozklad_num": {int(k): int(v) for k, v in df["num"].value_counts().sort_index().items()},
            "rozklad_plec": df["plec_opis"].value_counts().to_dict(),
            "wiek": {"min": int(df["wiek"].min()), "max": int(df["wiek"].max()), "srednia": round(float(df["wiek"].mean()), 1)},
            "pytania_badawcze": PYTANIA_BADAWCZE}
