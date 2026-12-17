"""Orkiestracja etapów projektu: każdy etap to osobna funkcja, a ``uruchom_wszystko`` łączy je w całość.

Wyniki liczbowe wszystkich etapów trafiają do ``outputs/results.json`` (dokumentacja korzysta
z tego pliku jako jedynego źródła liczb).
"""
from __future__ import annotations

import time

import pandas as pd

from . import bigdata, database, eda, heart_data, lab6, modeling, profil, sales, sklep, visualization
from . import config as cfg
from .utils import get_logger, load_json, save_json, setup_style

log = get_logger()


def _zapisz(wyniki: dict) -> None:
    """Dołącza ``wyniki`` do istniejącego ``results.json`` (pozwala uruchamiać etapy osobno)."""
    istniejace = load_json() if cfg.RESULTS_JSON.exists() else {}
    istniejace.update(wyniki)
    save_json(istniejace)


def etap_przygotowanie() -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Etapy 1–2: wczytanie Cleveland, czyszczenie, transformacje; zapis ``heart_raw/clean.csv``."""
    cfg.ensure_dirs()
    log.info("Etap 1–2: wczytanie i przygotowanie danych (Cleveland)")
    raw = heart_data.wczytaj_cleveland()
    df, R = heart_data.przygotuj_cleveland(raw)
    heart_data.zapisz_dane(raw, df)
    R["profil"] = profil.profil_datasetu(raw, df)
    log.info("  rekordów: %d, kolumn po transformacji: %d, braki uzupełnione: %s", len(df), df.shape[1], R["imputacja"])
    _zapisz(R)
    return raw, df, R


def etap_eksploracja(df: pd.DataFrame) -> tuple[dict, pd.DataFrame]:
    """Etap 3: filtrowanie, agregacje, statystyki, korelacje, NumPy, testy istotności."""
    log.info("Etap 3: eksploracja (Pandas + NumPy + testy)")
    R, corr = eda.przeprowadz_eda(df)
    eda.tabele_grupowe(df)["plec_wiek"].to_csv(cfg.TABLES / "tab_plec_wiek.csv", encoding="utf-8-sig")
    _zapisz(R)
    return R, corr


def etap_wizualizacja(df: pd.DataFrame, corr: pd.DataFrame, show: bool = False) -> dict:
    """Etap 4: siedem wykresów (PNG w ``outputs/wykresy_heart``)."""
    log.info("Etap 4: wizualizacja")
    R = visualization.generuj_wykresy(df, corr, show=show)
    _zapisz({"wykres3_punkty": R["wykres3_punkty"], "wykres4_trend": R["wykres4_trend"]})
    return R


def etap_sql(df: pd.DataFrame) -> dict:
    """Etap 5: baza SQLite (7 tabel) i 13 zapytań SQL."""
    log.info("Etap 5: SQL")
    con = database.utworz_baze(df)
    R = {"sql_tabele": database.liczba_wierszy(con), "sql_fk_bledy": len(database.sprawdz_klucze_obce(con))}
    R["sql"] = database.wykonaj_zapytania(con)
    con.close()
    _zapisz(R)
    return R


def etap_ml(df: pd.DataFrame, show: bool = False) -> dict:
    """Etap 6: klasyfikacja w Scikit-learn (porównanie modeli, strojenie, wykresy, podgrupy)."""
    log.info("Etap 6: Scikit-learn")
    R = modeling.uruchom_klasyfikacje(df, show=show)
    _zapisz(R)
    log.info("  najlepszy model wg CV ROC AUC: %s", R["ml_najlepszy_cv"])
    return R


def etap_bigdata(df: pd.DataFrame, mnozniki=(1, 10, 100, 1000, 10000)) -> dict:
    """Etap 7: pamięć, optymalizacja typów, skalowanie i porównanie Pandas/Polars/Dask."""
    log.info("Etap 7: duże zbiory danych (mnożniki: %s)", list(mnozniki))
    R = bigdata.uruchom_bigdata(df, mnozniki)
    _zapisz(R)
    return R


def zadanie2() -> dict:
    """Zadanie 2: czyszczenie danych ze sprzedaży sklepu (plik ``sprzedaz_sklepu.csv``)."""
    cfg.ensure_dirs()
    log.info("Zadanie 2: czyszczenie danych (sprzedaż sklepu)")
    d, raport = sales.oczysc_sprzedaz(sales.wczytaj_sprzedaz_sklepu())
    sales.zapisz_wyniki(d, raport)
    _zapisz({"zadanie2": raport})
    return raport


def zadanie3() -> dict:
    """Zadanie 3: eksploracja zbioru z 4 ośrodków (899 rekordów) – Pandas i NumPy."""
    cfg.ensure_dirs()
    log.info("Zadanie 3: eksploracja danych (4 ośrodki)")
    d = heart_data.wczytaj_osrodki()
    R = eda.eda_osrodki(d)
    for nazwa in ("najstarsi", "agregacja", "wg_bolu", "wg_num", "wg_osrodka", "describe"):
        pd.DataFrame(R[nazwa]).to_csv(cfg.ZADANIE3_DIR / f"{nazwa}.csv", index=False, sep=";", encoding="utf-8-sig")
    _zapisz({"zadanie3": R})
    return R


def zadanie5() -> dict:
    """Zadanie 5: baza ``sklep_internetowy`` (5 tabel, ERD, 13 zapytań SQL, plik ``sklep_internetowy.sql``)."""
    cfg.ensure_dirs()
    log.info("Zadanie 5: baza danych sklep_internetowy")
    R = sklep.uruchom_sklep()
    _zapisz({"zadanie5": R})
    log.info("  tabele: %s, zapytań: %d, wyniki w %s", R["tabele"], len(R["zapytania"]), sklep.KATALOG)
    return R


def laboratorium6() -> dict:
    """Laboratorium 6: regresja (własny zbiór), klasyfikacja Iris, walidacja krzyżowa, GridSearchCV, predykcja."""
    cfg.ensure_dirs()
    log.info("Laboratorium 6: analiza zaawansowana (regresja i klasyfikacja)")
    R = lab6.uruchom_lab6()
    _zapisz({"lab6": R})
    log.info("  najlepszy regresor: %s (R2 = %.3f), KNN po strojeniu: %s", R["najlepszy_regresor"],
             R["porownanie_regresji"][R["najlepszy_regresor"]]["R2"], R["optymalizacja"]["najlepsze_parametry"])
    return R


def uruchom_wszystko(bigdata_mnozniki=(1, 10, 100, 1000, 10000), show: bool = False) -> dict:
    """Uruchamia całość: Zadania 2, 3 i 5, Laboratorium 6 oraz Etapy 1–7 projektu. Zwraca zawartość ``results.json``."""
    t0 = time.perf_counter()
    if cfg.RESULTS_JSON.exists():
        cfg.RESULTS_JSON.unlink()                      # zaczynamy od czystego pliku wyników
    zadanie2()
    zadanie3()
    zadanie5()
    laboratorium6()
    _, df, _ = etap_przygotowanie()
    _, corr = etap_eksploracja(df)
    etap_wizualizacja(df, corr, show)
    etap_sql(df)
    etap_ml(df, show)
    if bigdata_mnozniki:
        etap_bigdata(df, bigdata_mnozniki)
    log.info("Gotowe w %.1f s. Wyniki: %s", time.perf_counter() - t0, cfg.RESULTS_JSON)
    return load_json()


setup_style()
