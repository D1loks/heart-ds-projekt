import sqlite3

import pandas as pd
import pytest

from analiza_danych import sklep
from analiza_danych.utils import round_half_up


@pytest.fixture(scope="module")
def con(tmp_path_factory):
    c = sklep.utworz_baze(tmp_path_factory.mktemp("sklep") / "t.db")
    yield c
    c.close()


def test_struktura_i_minimalna_liczba_danych(con):
    n = sklep.liczba_wierszy(con)
    assert n["Klienci"] >= 10 and n["Produkty"] >= 15 and n["Zamowienia"] >= 20
    assert set(n) == {"Klienci", "Produkty", "Zamowienia", "Szczegoly_Zamowienia", "Platnosci"}
    assert con.execute("PRAGMA foreign_key_check").fetchall() == []
    assert con.execute("PRAGMA foreign_keys").fetchone()[0] == 1
    fk = {r[2] for t in ("Zamowienia", "Szczegoly_Zamowienia", "Platnosci") for r in con.execute(f"PRAGMA foreign_key_list({t})")}
    assert fk == {"Klienci", "Zamowienia", "Produkty"}


def test_ograniczenia_blokuja_bledne_dane(con):
    with pytest.raises(sqlite3.IntegrityError):
        con.execute("INSERT INTO Zamowienia VALUES (999, 1, '2026-12-20', 'Nieznany')")
    with pytest.raises(sqlite3.IntegrityError):
        con.execute("INSERT INTO Zamowienia VALUES (999, 777, '2026-12-20', 'Nowe')")      # brak takiego klienta
    with pytest.raises(sqlite3.IntegrityError):
        con.execute("INSERT INTO Szczegoly_Zamowienia VALUES (999, 1, 1, 0, 10.0)")        # ilość musi być > 0
    con.rollback()


def test_platnosci_rowne_wartosci_zamowien(con):
    r = con.execute("""SELECT z.id_zamowienia, z.status, ROUND(SUM(s.ilosc * s.cena_sprzedazy), 2) AS wartosc,
                              (SELECT ROUND(SUM(kwota), 2) FROM Platnosci p WHERE p.id_zamowienia = z.id_zamowienia) AS wplata
                       FROM Zamowienia z JOIN Szczegoly_Zamowienia s ON s.id_zamowienia = z.id_zamowienia GROUP BY z.id_zamowienia""").fetchall()
    assert all((wplata is None) == (status == "Nowe") for _, status, _, wplata in r)
    assert all(wplata == wartosc for _, _, wartosc, wplata in r if wplata is not None)


def test_trzynascie_zapytan_zgodnych_z_pandas(con):
    w = {q["nr"]: q for q in sklep.wykonaj_zapytania(con)}
    assert len(w) == 13 and min(q["liczba_wierszy"] for q in w.values()) >= 1
    kl, pr, zam, szcz = (pd.read_sql_query(f"SELECT * FROM {t}", con) for t in ("Klienci", "Produkty", "Zamowienia", "Szczegoly_Zamowienia"))
    assert w[2]["liczba_wierszy"] == (pr["cena"] > 100).sum() and w[6]["wiersze"] == [[len(zam)]]
    assert w[7]["wiersze"][0][0] == round_half_up(pr["cena"].mean(), 2)          # SQLite zaokrągla połówki w górę
    assert w[8]["wiersze"][0][0] == round_half_up((szcz["ilosc"] * szcz["cena_sprzedazy"]).sum(), 2)
    assert [r[0] for r in w[5]["wiersze"]] == sorted(pr.groupby("kategoria").filter(lambda g: len(g) > 3)["kategoria"].unique())
    assert [r[1] for r in w[9]["wiersze"]] == [pr.loc[pr["cena"].idxmin(), "nazwa"], pr.loc[pr["cena"].idxmax(), "nazwa"]]
    assert w[10]["liczba_wierszy"] == len(zam)
    assert {r[0] for r in w[11]["wiersze"]} == set(zam["id_klienta"].value_counts().loc[lambda s: s > 2].index)
    sztuki = szcz.groupby("id_produktu")["ilosc"].sum().sort_values(ascending=False)
    assert sztuki.iloc[2] > sztuki.iloc[3]                              # trzecie miejsce bez remisu
    assert [r[0] for r in w[12]["wiersze"]] == list(sztuki.index[:3])
    wartosci = [r[2] for r in w[13]["wiersze"]]
    assert wartosci == sorted(wartosci, reverse=True) and w[13]["liczba_wierszy"] == zam["id_klienta"].nunique()


def test_plik_sql_tworzy_te_sama_baze(tmp_path):
    plik = tmp_path / "sklep_internetowy.sql"
    plik.write_text(sklep.skrypt_sql(), encoding="utf-8")
    c = sqlite3.connect(":memory:")
    c.executescript(plik.read_text(encoding="utf-8"))
    assert sklep.liczba_wierszy(c) == {"Klienci": 12, "Produkty": 16, "Zamowienia": 24, "Szczegoly_Zamowienia": 47, "Platnosci": 21}
    c.close()
