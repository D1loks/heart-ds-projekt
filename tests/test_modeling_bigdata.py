from analiza_danych import bigdata, modeling


def test_podzial_stratyfikowany(df):
    X, y, X_tr, X_te, y_tr, y_te = modeling.przygotuj_dane(df)
    assert (len(X_tr), len(X_te)) == (242, 61) and abs(y_tr.mean() - y_te.mean()) < 0.02
    assert list(X.columns) == modeling.NUM_F + modeling.CAT_F + modeling.BIN_F


def test_regresja_logistyczna_daje_sensowny_wynik(df):
    from sklearn.metrics import roc_auc_score
    X, y, X_tr, X_te, y_tr, y_te = modeling.przygotuj_dane(df)
    p = modeling.zbuduj_potoki()["Regresja logistyczna"].fit(X_tr, y_tr)
    assert roc_auc_score(y_te, p.predict_proba(X_te)[:, 1]) > 0.85


def test_metryki_grupy():
    import pandas as pd
    g = pd.DataFrame({"y": [1, 1, 0, 0], "pred": [1, 0, 0, 1]})
    m = modeling.metryki_grupy(g)
    assert m["accuracy"] == 0.5 and m["czułość"] == 0.5 and m["swoistość"] == 0.5


def test_optymalizacja_pamieci_i_powielanie(df):
    dfo = bigdata.optymalizuj_typy(df)
    assert dfo.memory_usage(deep=True).sum() < 0.3 * df.memory_usage(deep=True).sum()
    assert len(bigdata.powiel(df, 10)) == 3030
    assert bigdata.uzycie_pamieci(df)["rekordy"] == 303
