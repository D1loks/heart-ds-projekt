"""Wczytywanie i przygotowanie danych o chorobach serca (Zadania 1–3, Etapy 1–2).

Obsługiwane są dwa zbiory:

* **Cleveland** (303 rekordy, 14 kolumn) – dane do głównego projektu (``processed.cleveland.data``),
* **4 ośrodki** (899 rekordów) – już oczyszczony zbiór z Zadania 3 (Cleveland, Hungarian,
  VA Long Beach, Switzerland), a także funkcja ``czysc_surowy_76`` do oczyszczenia
  surowego pliku ``heart_disease_76_attributes_raw.csv``.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from . import cleaning
from . import config as cfg


# ----------------------------------------------------------------------------- Cleveland
def wczytaj_cleveland(sciezka: Path | str | None = None) -> pd.DataFrame:
    """Wczytuje surowy plik Cleveland (bez nagłówka, braki zapisane jako ``?``).

    Kolumny całkowitoliczbowe mają typ ``Int64`` (obsługuje braki); ``oldpeak`` jest liczbą
    rzeczywistą.
    """
    raw = pd.read_csv(sciezka or cfg.CLEVELAND_RAW, header=None, names=cfg.COLS_UCI, na_values="?")
    for c in cfg.COLS_UCI:
        if c != "oldpeak":
            raw[c] = raw[c].astype("Int64")
    return raw


def dodaj_cechy(df: pd.DataFrame) -> pd.DataFrame:
    """Dodaje zmienną ``choroba`` (num > 0), ``grupa_wiekowa`` i opisy tekstowe kategorii."""
    d = df.copy()
    d["choroba"] = (d["num"] > 0).astype("int64")
    d["grupa_wiekowa"] = pd.cut(d["wiek"], bins=cfg.BINS_WIEKU, labels=cfg.ETYKIETY_WIEKU)
    d["plec_opis"] = d["plec"].map(cfg.OPIS_PLEC)
    d["typ_bolu_opis"] = d["typ_bolu"].map(cfg.OPIS_BOLU)
    d["choroba_opis"] = d["choroba"].map(cfg.OPIS_CHOROBY)
    return d


def przygotuj_cleveland(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Czyści zbiór Cleveland i zwraca ``(df, raport)``.

    Kroki: inspekcja typów i braków → uzupełnienie braków dominantą (``ca``, ``thal``) →
    kontrola duplikatów → zmiana nazw kolumn → wykrycie wartości odstających (IQR, bez
    usuwania) → transformacje (``dodaj_cechy``).
    """
    r: dict = {"n_rekordow": int(raw.shape[0]), "n_kolumn": int(raw.shape[1])}
    typy = pd.DataFrame({"typ": raw.dtypes.astype(str), "unikalne": raw.nunique(), "braki": raw.isna().sum(),
                         "min": raw.min(), "max": raw.max()})
    r["typy"] = typy.reset_index().rename(columns={"index": "kolumna"}).astype(str).to_dict("records")
    braki = raw.isna().sum()
    r["braki"] = {k: int(v) for k, v in braki[braki > 0].items()}
    r["rekordy_z_brakami"] = int(raw.isna().any(axis=1).sum())

    df = raw.copy()
    r["imputacja"] = {}
    for c in ["ca", "thal"]:
        df[c], moda = cleaning.uzupelnij_moda(df[c])
        r["imputacja"][c] = int(moda)
    df = df.astype({c: "int64" for c in cfg.COLS_UCI if c != "oldpeak"})
    r["braki_po"] = int(df.isna().sum().sum())
    r["duplikaty"] = int(df.duplicated().sum())

    df = df.rename(columns=cfg.NAZWY_PL)
    r["odstajace"] = [cleaning.odstajace_iqr(df[c]) for c in cfg.KOLUMNY_LICZBOWE]
    df = dodaj_cechy(df)

    r["df_final_shape"] = list(df.shape)
    r["rozklad_num"] = {int(k): int(v) for k, v in df["num"].value_counts().sort_index().items()}
    r["rozklad_choroba"] = {int(k): int(v) for k, v in df["choroba"].value_counts().sort_index().items()}
    r["rozklad_plec"] = df["plec_opis"].value_counts().to_dict()
    r["wiek_min"], r["wiek_max"] = int(df["wiek"].min()), int(df["wiek"].max())
    return df, r


def zapisz_dane(raw: pd.DataFrame, df: pd.DataFrame) -> None:
    """Zapisuje ``heart_raw.csv`` i ``heart_clean.csv`` (separator ``;``, UTF-8 z BOM)."""
    cfg.DATA_PROC.mkdir(parents=True, exist_ok=True)
    raw.to_csv(cfg.DATA_PROC / "heart_raw.csv", sep=";", index=False, encoding="utf-8-sig")
    df.to_csv(cfg.DATA_PROC / "heart_clean.csv", sep=";", index=False, encoding="utf-8-sig")


# ----------------------------------------------------------------------------- 4 ośrodki (Zadanie 3)
def wczytaj_osrodki(sciezka: Path | str | None = None) -> pd.DataFrame:
    """Wczytuje oczyszczony zbiór z czterech ośrodków (899 rekordów) z Zadania 3.

    Kolumny są przemianowane na polskie nazwy (``wiek``, ``plec``, ``typ_bolu`` …,
    ``osrodek``) i uzupełnione o ``choroba``, ``grupa_wiekowa`` oraz opisy tekstowe.
    W tym zbiorze braki danych **nie są** uzupełniane (pozostają ``NaN``).
    """
    d = pd.read_csv(sciezka or cfg.OSRODKI_CSV, encoding="utf-8-sig")
    d = d.rename(columns=cfg.NAZWY_PL)
    d["choroba"] = (d["num"] > 0).astype("int64")
    d["grupa_wiekowa"] = pd.cut(d["wiek"], bins=cfg.BINS_WIEKU, labels=cfg.ETYKIETY_WIEKU)
    d["plec_opis"] = d["plec"].map(cfg.OPIS_PLEC)
    d["typ_bolu_opis"] = d["typ_bolu"].map(cfg.OPIS_BOLU)
    d["choroba_opis"] = d["choroba"].map(cfg.OPIS_CHOROBY)
    return d


KOLUMNY_KLINICZNE_76 = ["source", "age", "sex", "cp", "trestbps", "chol", "fbs", "thalach", "exang", "oldpeak", "num"]


def czysc_surowy_76(raw: pd.DataFrame) -> pd.DataFrame:
    """Czyści surowy plik UCI z 76 atrybutami (logika ze skryptu ``clean_data.py`` z Zadania 3).

    * zostawia 10 atrybutów klinicznych + ``source`` + ``num`` (pozostałe to pola techniczne;
      ``slope``, ``ca``, ``thal`` odrzucono, bo mają 34–68% braków),
    * zamienia kod braku ``-9`` na ``NaN``,
    * traktuje 0 w ``chol`` i ``trestbps`` jako brak pomiaru (wartość niemożliwa biologicznie),
    * dodaje zmienną docelową ``target`` (num > 0).
    """
    df = raw[KOLUMNY_KLINICZNE_76].copy()
    df = df.replace(-9, np.nan)
    df.loc[df["chol"] == 0, "chol"] = np.nan
    df.loc[df["trestbps"] == 0, "trestbps"] = np.nan
    df["target"] = (df["num"] > 0).astype(int)
    return df
