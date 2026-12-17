import numpy as np
import pandas as pd

from analiza_danych import heart_data


def test_wczytanie_cleveland(raw):
    assert raw.shape == (303, 14)
    assert raw["ca"].isna().sum() == 4 and raw["thal"].isna().sum() == 2


def test_przygotowanie_cleveland(przygotowane):
    df, r = przygotowane
    assert df.shape == (303, 19) and r["braki_po"] == 0 and r["duplikaty"] == 0
    assert r["imputacja"] == {"ca": 0, "thal": 3}
    assert int(df["choroba"].sum()) == 139 and r["rozklad_num"] == {0: 164, 1: 55, 2: 36, 3: 35, 4: 13}
    assert df["plec_opis"].value_counts().to_dict() == {"Mężczyzna": 206, "Kobieta": 97}
    assert str(df["grupa_wiekowa"].dtype) == "category" and df["wiek"].min() == 29


def test_zmienna_docelowa_binarna(df):
    assert set(df["choroba"].unique()) == {0, 1} and ((df["num"] > 0).astype(int) == df["choroba"]).all()


def test_osrodki_899_rekordow():
    d = heart_data.wczytaj_osrodki()
    assert len(d) == 899 and int(d["choroba"].sum()) == 495
    assert set(d["osrodek"]) == {"Cleveland", "Hungarian", "VA Long Beach", "Switzerland"}
    assert d["cholesterol"].isna().sum() == 202


def test_czysc_surowy_76_na_malej_probce():
    raw = pd.DataFrame({"source": ["A", "A", "B"], "age": [50, 60, 70], "sex": [1, 0, 1], "cp": [4, 3, 2],
                        "trestbps": [120, 0, -9], "chol": [0, 240, -9], "fbs": [0, 1, -9], "thalach": [150, 140, 130],
                        "exang": [0, 1, 0], "oldpeak": [1.0, 0.0, 2.5], "num": [0, 2, 1], "slope": [1, 2, -9], "junk": [0, 0, 0]})
    c = heart_data.czysc_surowy_76(raw)
    assert list(c.columns) == heart_data.KOLUMNY_KLINICZNE_76 + ["target"]
    assert c["chol"].isna().sum() == 2 and c["trestbps"].isna().sum() == 2 and c["fbs"].isna().sum() == 1
    assert c["target"].tolist() == [0, 1, 1]
