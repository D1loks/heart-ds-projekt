import pandas as pd
import pytest

from analiza_danych import lab6


@pytest.fixture(scope="module")
def W(tmp_path_factory):
    return lab6.uruchom_lab6(tmp_path_factory.mktemp("lab6"))


@pytest.fixture(scope="module")
def dane():
    d, _ = lab6.czyszczenie(lab6.wczytaj_dane())
    return d


def test_czyszczenie_i_preprocessing(W, dane):
    c = W["czyszczenie"]
    assert (c["wiersze_przed"], c["duplikaty"], c["braki_celu"], c["wiersze_po"]) == (899, 4, 54, 841)
    assert dane[lab6.CEL].notna().all() and not dane.duplicated().any()
    assert c["braki_cech_po"] > 0                                   # braki w cechach uzupełnia dopiero Pipeline
    prep = lab6.preprocessing()
    Z = prep.fit_transform(dane[lab6.CECHY])
    assert not pd.DataFrame(Z).isna().any().any() and Z.shape[1] == 15
    assert len(W["kolumny_po_kodowaniu"]) == 15


def test_regresja_liniowa_i_podzial(W, dane):
    assert W["podzial"] == {"trening": 672, "test": 169}
    r = W["regresja_liniowa"]
    assert r["RMSE"] == pytest.approx(r["MSE"] ** 0.5) and 0 < r["R2"] < 1
    assert r["MAE"] <= r["RMSE"]
    X_train, X_test, y_train, y_test = lab6.podziel(dane)
    assert list(X_test.index) == list(lab6.podziel(dane)[1].index)  # ten sam podział przy tym samym ziarnie
    assert W["korelacje_z_celem"]["wiek"] < -0.3                      # starsi pacjenci mają niższe tętno maksymalne


def test_porownanie_modeli_i_przeuczenie(W):
    t = W["porownanie_regresji"]
    assert set(t) == {"Regresja liniowa", "Drzewo decyzyjne", "Las losowy"}
    assert W["najlepszy_regresor"] == min(t, key=lambda n: t[n]["RMSE"]) == "Regresja liniowa"
    assert t["Drzewo decyzyjne"]["R2"] < 0 < t["Las losowy"]["R2"]    # niestrojone drzewo jest gorsze niż średnia
    k = W["przeuczenie_drzewa"]
    assert k[-1]["R2_trening"] > 0.95 and k[-1]["R2_test"] < k[3]["R2_test"]


def test_iris_klasyfikacja_i_optymalizacja(W):
    assert W["iris"]["trening"] == 120 and W["iris"]["klasy_w_tescie"] == {0: 10, 1: 10, 2: 10}
    k = W["klasyfikacja"]
    assert [round(k[n]["Accuracy"], 4) for n in ("Regresja logistyczna", "KNN", "Drzewo decyzyjne", "Las losowy")] == [0.9333, 0.9333, 0.9333, 0.9]
    assert all(sum(map(sum, m)) == 30 for m in W["macierze_pomylek"].values())
    o = W["optymalizacja"]
    assert len(o["cv_foldy"]) == 5 and o["liczba_kombinacji"] == 20
    assert o["cv_srednia_po"] >= o["cv_srednia_przed"]                # siatka zawiera ustawienia domyślne
    assert o["najlepsze_parametry"]["n_neighbors"] in (3, 5, 7, 9, 11)
    assert W["knn_przed_po"]["po"]["Accuracy"] == pytest.approx(0.9333, abs=1e-4)


def test_predykcja_i_pliki(W, tmp_path_factory):
    assert [p["gatunek"] for p in W["predykcja_iris"]] == ["setosa", "versicolor", "virginica", "setosa", "virginica"]
    t = [p["tetno"] for p in W["predykcja_tetno"]]
    assert len(t) == 5 and t[0] > t[-1] and all(60 < x < 220 for x in t)   # młody pacjent ma wyższe tętno niż 75-latek
    iris, _ = lab6.podziel_iris()
    from sklearn.neighbors import KNeighborsClassifier
    assert lab6.przewidz_gatunek(KNeighborsClassifier().fit(iris.data, iris.target), iris, 5.0, 3.4, 1.5, 0.2) == "setosa"
    kat = tmp_path_factory.getbasetemp()
    pliki = {p.name for p in kat.rglob("wykres_*.png")}
    assert len(pliki) >= 6
