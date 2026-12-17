import numpy as np
import pandas as pd

from analiza_danych import database, eda


def test_filtry_i_testy(df):
    R, corr = eda.przeprowadz_eda(df)
    assert R["filtry"]["mezczyzni_55plus_chorzy"] == 72 and R["filtry"]["kobiety_60plus"] == 39
    assert R["testy_chi2"]["plec_x_choroba"]["p"] < 1e-5
    assert abs(R["kor_choroba"]["liczba_naczyn"] - 0.46) < 0.01
    assert corr.shape == (10, 10) and np.allclose(np.diag(corr), 1)


def test_tabele_grupowe_sumuja_sie_do_calosci(df):
    t = eda.tabele_grupowe(df)
    assert t["plec"]["liczba"].sum() == 303 and t["plec_wiek"]["chorzy"].sum() == 139


def test_eda_osrodki():
    from analiza_danych import heart_data
    R = eda.eda_osrodki(heart_data.wczytaj_osrodki())
    assert R["n"] == 899 and R["filtry"]["cp4"] == 485 and R["filtry"]["chol240_rr140"] == 86
    assert R["odsetek_chorych"] == 55.1 and R["chol_odstajace"]["liczba"] == 23


def test_baza_sql_spojna_z_pandas(df, tmp_path):
    con = database.utworz_baze(df, tmp_path / "t.db")
    try:
        assert database.liczba_wierszy(con)["pacjenci"] == 303 and database.sprawdz_klucze_obce(con) == []
        wyniki = database.wykonaj_zapytania(con, tmp_path / "csv", tmp_path / "z.sql")
        assert len(wyniki) == 13 and (tmp_path / "z.sql").exists()
        sql = pd.read_sql_query(database.SQL_LIST[3][1], con)           # płeć × grupa wiekowa
        pw = eda.tabele_grupowe(df)["plec_wiek"].reset_index()
        assert sql["liczba"].tolist() == pw["liczba"].tolist()
        assert sql["odsetek_chorych"].tolist() == pw["odsetek_chorych"].tolist()
        assert sql["sr_cholesterol"].tolist() == pw["sr_cholesterol"].tolist()
    finally:
        con.close()
