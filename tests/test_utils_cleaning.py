import numpy as np
import pandas as pd

from analiza_danych import cleaning
from analiza_danych.utils import fmt_pl, pct1, round_half_up


def test_round_half_up_rozni_sie_od_pythona():
    assert round_half_up(2.5, 0) == 3.0          # round(2.5) == 2 (do parzystej)
    assert round_half_up(0.125, 2) == 0.13       # 0.125 ma dokładną reprezentację binarną
    assert round_half_up(129.25, 1) == 129.3


def test_pct1_i_fmt_pl():
    assert pct1(pd.Series([1, 0, 0, 1, 1, 0, 0, 0])) == 37.5
    assert fmt_pl(1234.5, 1) == "1\u00a0234,5"


def test_raport_brakow_liczy_braki_i_procenty():
    d = pd.DataFrame({"a": [1, np.nan, 3, np.nan], "b": [1, 2, 3, 4]})
    r = cleaning.raport_brakow(d)
    assert list(r.index) == ["a"] and r.loc["a", "braki"] == 2 and r.loc["a", "procent"] == 50.0


def test_uzupelnij_mediane_globalnie_i_grupowo():
    s = pd.Series([1.0, 3.0, np.nan, 10.0, np.nan])
    g = pd.Series(["x", "x", "x", "y", "y"])
    assert cleaning.uzupelnij_mediana(s).tolist() == [1.0, 3.0, 3.0, 10.0, 3.0]
    assert cleaning.uzupelnij_mediana(s, g).tolist() == [1.0, 3.0, 2.0, 10.0, 10.0]


def test_uzupelnij_moda():
    s, m = cleaning.uzupelnij_moda(pd.Series([3, 3, np.nan, 7]))
    assert m == 3 and s.isna().sum() == 0


def test_usun_duplikaty_z_subset():
    d = pd.DataFrame({"id": [1, 2, 3], "x": ["a", "a", "b"]})
    out, info = cleaning.usun_duplikaty(d, subset=["x"])
    assert info == {"przed": 3, "duplikaty": 1, "po": 2} and out["id"].tolist() == [1, 3]


def test_ujednolic_kategorie_laczy_warianty_i_wybiera_polskie_znaki():
    s = pd.Series(["Krakow", "Kraków", "kraków", "Lodz", "Łódź", "elektronika", "Elektronika", "odziez", "Odzież", None])
    w = cleaning.ujednolic_kategorie(s)
    assert set(w.dropna()) == {"Kraków", "Łódź", "Elektronika", "Odzież"}
    assert w.isna().sum() == 1


def test_maska_poza_zakresem_i_iqr():
    s = pd.Series([1, 2, 3, 4, 5, 6, 100], name="x")
    assert cleaning.maska_poza_zakresem(s, dolna=2, gorna=6).tolist() == [True, False, False, False, False, False, True]
    r = cleaning.odstajace_iqr(s)
    assert r["liczba_odstajacych"] == 1 and r["max_odstajacej"] == 100
