"""Uniwersalne funkcje czyszczenia danych (Zadanie 2).

Moduł nie zna konkretnego zbioru danych: działa na dowolnym ``DataFrame``. Używają go
zarówno dane o sprzedaży (``sales.py``), jak i dane o chorobach serca (``heart_data.py``).
"""
from __future__ import annotations

import unicodedata

import numpy as np
import pandas as pd

_PL_ASCII = str.maketrans("ąćęłńóśźż", "acelnoszz")
_OGONKI = set("ąćęłńóśźżĄĆĘŁŃÓŚŹŻ")


# ----------------------------------------------------------------------------- braki danych
def raport_brakow(df: pd.DataFrame) -> pd.DataFrame:
    """Zwraca tabelę kolumn z brakami: liczba i procent braków (malejąco)."""
    braki = df.isnull().sum()
    procent = (braki / len(df) * 100).round(2)
    r = pd.DataFrame({"braki": braki, "procent": procent})
    return r[r["braki"] > 0].sort_values("braki", ascending=False)


def zamien_wartosc_na_nan(df: pd.DataFrame, wartosc=-9, kolumny: list[str] | None = None) -> pd.DataFrame:
    """Zamienia kod braku danych (np. -9 w plikach UCI) na ``NaN``."""
    d = df.copy()
    kol = kolumny or list(d.columns)
    d[kol] = d[kol].replace(wartosc, np.nan)
    return d


def uzupelnij_mediana(s: pd.Series, grupy: pd.Series | None = None) -> pd.Series:
    """Uzupełnia braki medianą (globalną albo liczoną w grupach, gdy podano ``grupy``)."""
    if grupy is None:
        return s.fillna(s.median())
    med = s.groupby(grupy).transform("median")
    return s.fillna(med).fillna(s.median())          # gdy grupa nie ma żadnej wartości, mediana globalna


def uzupelnij_moda(s: pd.Series) -> tuple[pd.Series, object]:
    """Uzupełnia braki dominantą (wartością najczęstszą); zwraca serię i użytą wartość."""
    m = s.mode(dropna=True)[0]
    return s.fillna(m), m


# ----------------------------------------------------------------------------- duplikaty
def usun_duplikaty(df: pd.DataFrame, subset: list[str] | None = None) -> tuple[pd.DataFrame, dict]:
    """Usuwa duplikaty i zwraca (nowy DataFrame, statystyki: przed, duplikaty, po)."""
    przed = len(df)
    dup = int(df.duplicated(subset=subset).sum())
    out = df.drop_duplicates(subset=subset).reset_index(drop=True)
    return out, {"przed": przed, "duplikaty": dup, "po": len(out)}


# ----------------------------------------------------------------------------- tekst
def _klucz(tekst: str) -> str:
    """Klucz porównawczy: małe litery, bez polskich znaków i zbędnych spacji."""
    t = tekst.strip().casefold().translate(_PL_ASCII)
    return "".join(c for c in unicodedata.normalize("NFKD", t) if not unicodedata.combining(c))


def ujednolic_kategorie(serie: pd.Series, mapowanie: dict | None = None) -> pd.Series:
    """Ujednolica zapis tekstu (wielkość liter, polskie znaki) w kolumnie kategorycznej.

    Warianty zapisu tej samej wartości (``Krakow``/``Kraków``/``kraków``) łączy w jeden;
    za wzorzec przyjmuje wariant z polskimi znakami (a gdy go nie ma, najczęstszy),
    zapisany z wielkiej litery. Jawne ``mapowanie`` ma pierwszeństwo.
    """
    s = serie.astype("object").map(lambda v: v.strip() if isinstance(v, str) else v)
    if mapowanie:
        s = s.replace(mapowanie)
    wartosci = s.dropna()
    kanon: dict[str, str] = {}
    klucze = wartosci.map(_klucz)
    for klucz, grupa in wartosci.groupby(klucze):
        licznik = grupa.value_counts()
        wzorzec = sorted(licznik.index, key=lambda w: (not (set(w) & _OGONKI), -licznik[w], w))[0]
        kanon[klucz] = wzorzec[:1].upper() + wzorzec[1:]
    return s.map(lambda v: kanon.get(_klucz(v), v) if isinstance(v, str) else v)


# ----------------------------------------------------------------------------- wartości błędne i odstające
def maska_poza_zakresem(s: pd.Series, dolna=None, gorna=None) -> pd.Series:
    """Zwraca maskę wartości spoza przedziału [dolna, gorna] (granice mogą być ``None``)."""
    m = pd.Series(False, index=s.index)
    if dolna is not None:
        m |= s < dolna
    if gorna is not None:
        m |= s > gorna
    return m


def granice_iqr(s: pd.Series, k: float = 1.5) -> tuple[float, float]:
    """Granice wartości odstających metodą IQR: [Q1 − k·IQR, Q3 + k·IQR]."""
    q1, q3 = s.quantile([0.25, 0.75])
    iqr = q3 - q1
    return float(q1 - k * iqr), float(q3 + k * iqr)


def odstajace_iqr(s: pd.Series, k: float = 1.5) -> dict:
    """Opisuje wartości odstające w serii: granice, liczba, odsetek, min i max odstającej."""
    lo, hi = granice_iqr(s, k)
    m = (s < lo) | (s > hi)
    return {"zmienna": s.name, "dolna_granica": round(lo, 1), "gorna_granica": round(hi, 1),
            "liczba_odstajacych": int(m.sum()), "odsetek_%": round(100 * m.mean(), 1),
            "min_odstajacej": (s[m].min() if m.any() else None),
            "max_odstajacej": (s[m].max() if m.any() else None)}
