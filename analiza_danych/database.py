"""Baza danych SQLite i zapytania SQL (Etap 5).

Zbiór (jedna duża tabela) jest rozbity na prostą strukturę relacyjną: tabela pacjentów, trzy
tabele danych klinicznych (relacje 1:1) i trzy słowniki (relacje 1:N). ``id_pacjenta`` jest
kluczem zastępczym (numer wiersza), bo zbiór nie zawiera identyfikatorów.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

from . import config as cfg

TABELE = ["plec", "typy_bolu", "grupy_wiekowe", "pacjenci", "badania", "test_wysilkowy", "rozpoznanie"]

DDL = """
CREATE TABLE plec (kod INTEGER PRIMARY KEY, opis TEXT NOT NULL);
CREATE TABLE typy_bolu (kod INTEGER PRIMARY KEY, opis TEXT NOT NULL);
CREATE TABLE grupy_wiekowe (id_grupy INTEGER PRIMARY KEY, nazwa TEXT NOT NULL, wiek_od INTEGER NOT NULL, wiek_do INTEGER NOT NULL);
CREATE TABLE pacjenci (
    id_pacjenta INTEGER PRIMARY KEY,
    wiek        INTEGER NOT NULL,
    plec_kod    INTEGER NOT NULL REFERENCES plec(kod),
    id_grupy    INTEGER NOT NULL REFERENCES grupy_wiekowe(id_grupy));
CREATE TABLE badania (
    id_pacjenta     INTEGER PRIMARY KEY REFERENCES pacjenci(id_pacjenta),
    cisnienie_spocz INTEGER, cholesterol INTEGER, cukier_na_czczo INTEGER, ekg_spocz INTEGER);
CREATE TABLE test_wysilkowy (
    id_pacjenta INTEGER PRIMARY KEY REFERENCES pacjenci(id_pacjenta),
    tetno_max INTEGER, dlawica_wysilkowa INTEGER, oldpeak REAL, nachylenie_st INTEGER, liczba_naczyn INTEGER, thal INTEGER);
CREATE TABLE rozpoznanie (
    id_pacjenta  INTEGER PRIMARY KEY REFERENCES pacjenci(id_pacjenta),
    typ_bolu_kod INTEGER NOT NULL REFERENCES typy_bolu(kod),
    num INTEGER NOT NULL, choroba INTEGER NOT NULL CHECK (choroba IN (0, 1)));
"""

SQL_LIST = [
 ("Podstawowe statystyki wieku (COUNT, MIN, MAX, AVG)", "SELECT COUNT(*) AS liczba_pacjentow, MIN(wiek) AS wiek_min, MAX(wiek) AS wiek_max, ROUND(AVG(wiek), 1) AS wiek_sredni\nFROM pacjenci;"),
 ("Liczba i odsetek chorych wg płci (JOIN, GROUP BY, SUM, AVG, ORDER BY)", "SELECT pl.opis AS plec, COUNT(*) AS liczba, SUM(r.choroba) AS chorzy,\n       ROUND(100.0 * AVG(r.choroba), 1) AS odsetek_chorych\nFROM pacjenci p\nJOIN plec pl ON pl.kod = p.plec_kod\nJOIN rozpoznanie r ON r.id_pacjenta = p.id_pacjenta\nGROUP BY pl.opis\nORDER BY odsetek_chorych DESC;"),
 ("Mężczyźni 55+ z cholesterolem > 250 (WHERE, ORDER BY, LIMIT)", "SELECT p.id_pacjenta, p.wiek, b.cholesterol, b.cisnienie_spocz, r.choroba\nFROM pacjenci p\nJOIN badania b ON b.id_pacjenta = p.id_pacjenta\nJOIN rozpoznanie r ON r.id_pacjenta = p.id_pacjenta\nWHERE p.plec_kod = 1 AND p.wiek >= 55 AND b.cholesterol > 250\nORDER BY b.cholesterol DESC\nLIMIT 10;"),
 ("Płeć × grupa wiekowa: liczba, chorzy, odsetek, średni cholesterol i ciśnienie (JOIN 4 tabel, GROUP BY)", "SELECT pl.opis AS plec, g.nazwa AS grupa_wiekowa, COUNT(*) AS liczba, SUM(r.choroba) AS chorzy,\n       ROUND(100.0 * AVG(r.choroba), 1) AS odsetek_chorych,\n       ROUND(AVG(b.cholesterol), 1) AS sr_cholesterol, ROUND(AVG(b.cisnienie_spocz), 1) AS sr_cisnienie\nFROM pacjenci p\nJOIN plec pl ON pl.kod = p.plec_kod\nJOIN grupy_wiekowe g ON g.id_grupy = p.id_grupy\nJOIN rozpoznanie r ON r.id_pacjenta = p.id_pacjenta\nJOIN badania b ON b.id_pacjenta = p.id_pacjenta\nGROUP BY pl.opis, g.id_grupy\nORDER BY pl.opis, g.id_grupy;"),
 ("Grupy z co najmniej 20 pacjentami i odsetkiem chorych powyżej 50% (HAVING)", "SELECT pl.opis AS plec, g.nazwa AS grupa_wiekowa, COUNT(*) AS liczba,\n       ROUND(100.0 * AVG(r.choroba), 1) AS odsetek_chorych\nFROM pacjenci p\nJOIN plec pl ON pl.kod = p.plec_kod\nJOIN grupy_wiekowe g ON g.id_grupy = p.id_grupy\nJOIN rozpoznanie r ON r.id_pacjenta = p.id_pacjenta\nGROUP BY pl.opis, g.id_grupy\nHAVING COUNT(*) >= 20 AND AVG(r.choroba) > 0.5\nORDER BY odsetek_chorych DESC;"),
 ("Typ bólu w klatce: liczba, wiek (MIN/AVG/MAX) i odsetek chorych (JOIN, GROUP BY)", "SELECT tb.opis AS typ_bolu, COUNT(*) AS liczba, MIN(p.wiek) AS wiek_min, ROUND(AVG(p.wiek), 1) AS wiek_sr, MAX(p.wiek) AS wiek_max,\n       ROUND(100.0 * AVG(r.choroba), 1) AS odsetek_chorych\nFROM rozpoznanie r\nJOIN typy_bolu tb ON tb.kod = r.typ_bolu_kod\nJOIN pacjenci p ON p.id_pacjenta = r.id_pacjenta\nGROUP BY tb.opis\nORDER BY odsetek_chorych DESC;"),
 ("Średnie wartości pomiarów u chorych i zdrowych (JOIN 3 tabel, AVG)", "SELECT CASE r.choroba WHEN 1 THEN 'Choroba serca' ELSE 'Brak choroby' END AS status, COUNT(*) AS liczba,\n       ROUND(AVG(b.cisnienie_spocz), 1) AS sr_cisnienie, ROUND(AVG(b.cholesterol), 1) AS sr_cholesterol,\n       ROUND(AVG(t.tetno_max), 1) AS sr_tetno_max, ROUND(AVG(t.oldpeak), 2) AS sr_oldpeak\nFROM rozpoznanie r\nJOIN badania b ON b.id_pacjenta = r.id_pacjenta\nJOIN test_wysilkowy t ON t.id_pacjenta = r.id_pacjenta\nGROUP BY r.choroba;"),
 ("Dławica wysiłkowa wg płci i statusu (SUM, COUNT, GROUP BY)", "SELECT pl.opis AS plec, r.choroba, COUNT(*) AS liczba, SUM(t.dlawica_wysilkowa) AS z_dlawica_wysilkowa\nFROM pacjenci p\nJOIN plec pl ON pl.kod = p.plec_kod\nJOIN rozpoznanie r ON r.id_pacjenta = p.id_pacjenta\nJOIN test_wysilkowy t ON t.id_pacjenta = p.id_pacjenta\nGROUP BY pl.opis, r.choroba\nORDER BY pl.opis, r.choroba;"),
 ("10 pacjentów z największym obniżeniem odcinka ST – oldpeak (ORDER BY, LIMIT)", "SELECT p.id_pacjenta, p.wiek, pl.opis AS plec, t.oldpeak, t.tetno_max, r.num\nFROM pacjenci p\nJOIN plec pl ON pl.kod = p.plec_kod\nJOIN test_wysilkowy t ON t.id_pacjenta = p.id_pacjenta\nJOIN rozpoznanie r ON r.id_pacjenta = p.id_pacjenta\nORDER BY t.oldpeak DESC, p.wiek\nLIMIT 10;"),
 ("Pacjenci z cholesterolem powyżej średniej – podzapytanie (WHERE, COUNT, GROUP BY)", "SELECT pl.opis AS plec, COUNT(*) AS powyzej_sredniej_chol, ROUND(100.0 * AVG(r.choroba), 1) AS odsetek_chorych\nFROM badania b\nJOIN pacjenci p ON p.id_pacjenta = b.id_pacjenta\nJOIN plec pl ON pl.kod = p.plec_kod\nJOIN rozpoznanie r ON r.id_pacjenta = b.id_pacjenta\nWHERE b.cholesterol > (SELECT AVG(cholesterol) FROM badania)\nGROUP BY pl.opis;"),
 ("Kategorie ciśnienia spoczynkowego a choroba (CASE, GROUP BY, HAVING)", "SELECT CASE WHEN b.cisnienie_spocz < 120 THEN '1. prawidłowe (<120)'\n            WHEN b.cisnienie_spocz < 140 THEN '2. podwyższone (120–139)'\n            ELSE '3. nadciśnienie (>=140)' END AS kategoria_cisnienia,\n       COUNT(*) AS liczba, ROUND(100.0 * AVG(r.choroba), 1) AS odsetek_chorych\nFROM badania b\nJOIN rozpoznanie r ON r.id_pacjenta = b.id_pacjenta\nGROUP BY kategoria_cisnienia\nHAVING COUNT(*) >= 10\nORDER BY kategoria_cisnienia;"),
 ("Najmłodszy i najstarszy chory oraz średni wiek chorych wg płci (MIN, MAX, AVG, WHERE)", "SELECT pl.opis AS plec, COUNT(*) AS chorzy, MIN(p.wiek) AS najmlodszy, MAX(p.wiek) AS najstarszy, ROUND(AVG(p.wiek), 1) AS wiek_sredni\nFROM pacjenci p\nJOIN plec pl ON pl.kod = p.plec_kod\nJOIN rozpoznanie r ON r.id_pacjenta = p.id_pacjenta\nWHERE r.choroba = 1\nGROUP BY pl.opis;"),
 ("Odsetek chorych wg liczby zwężonych naczyń (GROUP BY, HAVING, COUNT, AVG)", "SELECT t.liczba_naczyn, COUNT(*) AS liczba, SUM(r.choroba) AS chorzy, ROUND(100.0 * AVG(r.choroba), 1) AS odsetek_chorych\nFROM test_wysilkowy t\nJOIN rozpoznanie r ON r.id_pacjenta = t.id_pacjenta\nGROUP BY t.liczba_naczyn\nHAVING COUNT(*) >= 5\nORDER BY t.liczba_naczyn;"),
]


def utworz_baze(df: pd.DataFrame, sciezka: Path | None = None) -> sqlite3.Connection:
    """Tworzy (od nowa) bazę SQLite z 7 tabelami i importuje dane z przygotowanego DataFrame.

    Włącza klucze obce (``PRAGMA foreign_keys``). Zwraca otwarte połączenie.
    """
    sciezka = Path(sciezka or cfg.DB_PATH)
    sciezka.parent.mkdir(parents=True, exist_ok=True)
    if sciezka.exists():
        sciezka.unlink()
    con = sqlite3.connect(sciezka)
    con.execute("PRAGMA foreign_keys = ON")
    con.executescript(DDL)
    con.executemany("INSERT INTO plec VALUES (?, ?)", list(cfg.OPIS_PLEC.items()))
    con.executemany("INSERT INTO typy_bolu VALUES (?, ?)", list(cfg.OPIS_BOLU.items()))
    zakresy = [(0, 44), (45, 54), (55, 64), (65, 120)]
    con.executemany("INSERT INTO grupy_wiekowe VALUES (?, ?, ?, ?)",
                    [(i + 1, n, a, b) for i, (n, (a, b)) in enumerate(zip(cfg.ETYKIETY_WIEKU, zakresy))])
    idg = {n: i + 1 for i, n in enumerate(cfg.ETYKIETY_WIEKU)}
    d = df.reset_index(drop=True)
    d["id"] = d.index + 1
    con.executemany("INSERT INTO pacjenci VALUES (?,?,?,?)",
                    [(int(r.id), int(r.wiek), int(r.plec), idg[str(r.grupa_wiekowa)]) for r in d.itertuples()])
    con.executemany("INSERT INTO badania VALUES (?,?,?,?,?)",
                    [(int(r.id), int(r.cisnienie_spocz), int(r.cholesterol), int(r.cukier_na_czczo), int(r.ekg_spocz)) for r in d.itertuples()])
    con.executemany("INSERT INTO test_wysilkowy VALUES (?,?,?,?,?,?,?)",
                    [(int(r.id), int(r.tetno_max), int(r.dlawica_wysilkowa), float(r.oldpeak), int(r.nachylenie_st),
                      int(r.liczba_naczyn), int(r.thal)) for r in d.itertuples()])
    con.executemany("INSERT INTO rozpoznanie VALUES (?,?,?,?)",
                    [(int(r.id), int(r.typ_bolu), int(r.num), int(r.choroba)) for r in d.itertuples()])
    con.commit()
    return con


def liczba_wierszy(con: sqlite3.Connection) -> dict[str, int]:
    """Zwraca liczbę wierszy w każdej tabeli bazy."""
    return {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in TABELE}


def sprawdz_klucze_obce(con: sqlite3.Connection) -> list:
    """Wykonuje ``PRAGMA foreign_key_check``; pusta lista oznacza brak naruszeń."""
    return con.execute("PRAGMA foreign_key_check").fetchall()


def wykonaj_zapytania(con: sqlite3.Connection, katalog_csv: Path | None = None,
                      sciezka_sql: Path | None = None) -> list[dict]:
    """Wykonuje wszystkie zapytania z ``SQL_LIST``; zapisuje wyniki do CSV i skrypt ``zapytania.sql``.

    Zwraca listę słowników: ``nr``, ``tytul``, ``sql``, ``wiersze`` i ``wynik`` (do 12 wierszy).
    """
    katalog_csv = Path(katalog_csv or cfg.TABLES)
    sciezka_sql = Path(sciezka_sql or cfg.SQL_SCRIPT)
    katalog_csv.mkdir(parents=True, exist_ok=True)
    sciezka_sql.parent.mkdir(parents=True, exist_ok=True)
    wyniki = []
    skrypt = ["-- Projekt: Analiza czynników związanych z występowaniem chorób serca (baza heart.db, SQLite)",
              "-- Autor: Danylo Chubatiuk, nr albumu 24132", "", "-- === STRUKTURA BAZY ===", DDL.strip(), ""]
    for i, (tytul, sql) in enumerate(SQL_LIST, 1):
        wynik = pd.read_sql_query(sql, con)
        wynik.to_csv(katalog_csv / f"sql_q{i:02d}.csv", index=False, encoding="utf-8-sig")
        wyniki.append({"nr": i, "tytul": tytul, "sql": sql, "wiersze": len(wynik), "wynik": wynik.head(12).to_dict("records")})
        skrypt += [f"-- Zapytanie {i}: {tytul}", sql, ""]
    sciezka_sql.write_text("\n".join(skrypt), encoding="utf-8")
    return wyniki
