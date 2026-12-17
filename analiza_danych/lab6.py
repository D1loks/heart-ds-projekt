"""Laboratorium 6 – analiza zaawansowana: regresja, klasyfikacja, walidacja krzyżowa i strojenie modeli.

Zadania 1–3 (regresja) wykonano na własnym zbiorze danych projektu – 899 pacjentów z czterech ośrodków
(zgodnie z uwagą w poleceniu: „pracujemy na swoim Data SET”). Przewidywana jest zmienna ciągła
``tetno_max`` (maksymalne tętno osiągnięte w teście wysiłkowym), a zmiennymi niezależnymi są wiek, płeć,
typ bólu, ciśnienie, cholesterol, cukier, dławica wysiłkowa, ``oldpeak`` i ośrodek. Zmienne ``choroba``
i ``num`` (rozpoznanie) nie są używane jako cechy. Zadania 4–6 (klasyfikacja, optymalizacja i predykcja)
wykorzystują zbiór Iris z biblioteki scikit-learn, tak jak w poleceniu.

Cała obróbka danych (uzupełnianie braków, kodowanie kategorii, skalowanie) jest częścią obiektu
``Pipeline``, który dopasowuje się wyłącznie do danych treningowych – dzięki temu nie ma wycieku informacji.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.datasets import load_iris
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import (ConfusionMatrixDisplay, accuracy_score, confusion_matrix, f1_score, mean_absolute_error,
                             mean_squared_error, precision_score, r2_score, recall_score)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_score, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor

from . import config as cfg
from . import heart_data
from .utils import save_fig

KATALOG = cfg.OUT / "lab6"
SEED = cfg.SEED
CEL = "tetno_max"
CECHY_LICZBOWE = ["wiek", "cisnienie_spocz", "cholesterol", "oldpeak"]
CECHY_BINARNE = ["plec", "cukier_na_czczo", "dlawica_wysilkowa"]
CECHY_KATEGORII = ["osrodek", "typ_bolu"]
CECHY = CECHY_LICZBOWE + CECHY_BINARNE + CECHY_KATEGORII
KOLORY = [cfg.C_BRAK, cfg.C_CHORY, cfg.C_K, cfg.C_M]


# ----------------------------------------------------------------------------- Zadanie 1: dane
def wczytaj_dane() -> pd.DataFrame:
    """Własny zbiór projektu: 899 pacjentów z czterech ośrodków (kolumny cech i zmiennej docelowej)."""
    return heart_data.wczytaj_osrodki()[CECHY + [CEL]].copy()


def czyszczenie(d: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Usuwa duplikaty i wiersze bez zmiennej docelowej; zwraca dane (z brakami w cechach) i raport.

    Braki w *cechach* uzupełnia dopiero ``preprocessing()`` wewnątrz ``Pipeline`` (po podziale na zbiory).
    """
    raport = {"wiersze_przed": len(d), "kolumny": d.shape[1], "typy": {k: str(v) for k, v in d.dtypes.items()},
              "braki_przed": {k: int(v) for k, v in d.isna().sum().items()}, "duplikaty": int(d.duplicated().sum())}
    d = d.drop_duplicates()
    raport["braki_celu"] = int(d[CEL].isna().sum())
    d = d.dropna(subset=[CEL]).reset_index(drop=True)
    raport["wiersze_po"] = len(d)
    raport["braki_cech_po"] = int(d[CECHY].isna().sum().sum())
    return d, raport


def preprocessing() -> ColumnTransformer:
    """Uzupełnianie braków (mediana / dominanta) i kodowanie kategorii metodą one-hot."""
    return ColumnTransformer([
        ("num", SimpleImputer(strategy="median"), CECHY_LICZBOWE),
        ("bin", SimpleImputer(strategy="most_frequent"), CECHY_BINARNE),
        ("cat", Pipeline([("imputer", SimpleImputer(strategy="most_frequent")),
                          ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False))]), CECHY_KATEGORII),
    ], verbose_feature_names_out=False)


def macierz_korelacji(d: pd.DataFrame) -> pd.DataFrame:
    """Korelacje Pearsona wszystkich cech po przekształceniu (jak w poleceniu – do analizy, nie do modelu)."""
    prep = preprocessing()
    X = pd.DataFrame(prep.fit_transform(d[CECHY]), columns=prep.get_feature_names_out(), index=d.index)
    X[CEL] = d[CEL]
    return X.corr()


def rysuj_mape_korelacji(kor: pd.DataFrame, sciezka: Path) -> Path:
    fig, ax = plt.subplots(figsize=(9.5, 7.5))
    im = ax.imshow(kor, cmap="coolwarm", vmin=-1, vmax=1)
    ax.set_xticks(range(len(kor)), kor.columns, rotation=45, ha="right")
    ax.set_yticks(range(len(kor)), kor.index)
    for i in range(len(kor)):
        for j in range(len(kor)):
            ax.text(j, i, f"{kor.iloc[i, j]:.2f}".replace(".", ","), ha="center", va="center", fontsize=7.5,
                    color="white" if abs(kor.iloc[i, j]) > .65 else "black")
    fig.colorbar(im, ax=ax, label="Korelacja Pearsona")
    ax.set_title("Macierz korelacji – cechy po przekształceniu i tętno maksymalne")
    ax.grid(False)
    return save_fig(fig, sciezka)


# ----------------------------------------------------------------------------- Zadania 2–3: regresja
def podziel(d: pd.DataFrame):
    """X (cechy), y (tętno maksymalne), podział 80 % / 20 % z ustalonym ziarnem."""
    return train_test_split(d[CECHY], d[CEL], test_size=0.2, random_state=SEED)


def metryki_reg(y_true, y_pred) -> dict:
    mse = mean_squared_error(y_true, y_pred)
    return {"MAE": float(mean_absolute_error(y_true, y_pred)), "MSE": float(mse), "RMSE": float(np.sqrt(mse)),
            "R2": float(r2_score(y_true, y_pred))}


def rysuj_rzeczywiste_vs_przewidywane(y_test, pred, sciezka: Path) -> Path:
    fig, ax = plt.subplots(figsize=(6.2, 5.4))
    ax.scatter(y_test, pred, alpha=.7, color=KOLORY[0], label="Obserwacje testowe")
    lo, hi = min(y_test.min(), pred.min()), max(y_test.max(), pred.max())
    ax.plot([lo, hi], [lo, hi], "--", color=KOLORY[1], label="Idealna prognoza")
    ax.set(xlabel="Tętno maksymalne rzeczywiste [uderzenia/min]", ylabel="Tętno maksymalne przewidywane [uderzenia/min]",
           title="Regresja liniowa: wartości rzeczywiste a przewidywane")
    ax.legend()
    return save_fig(fig, sciezka)


def regresory() -> dict:
    return {"Regresja liniowa": LinearRegression(),
            "Drzewo decyzyjne": DecisionTreeRegressor(random_state=SEED),
            "Las losowy": RandomForestRegressor(n_estimators=100, random_state=SEED)}


def modele_regresji(split) -> tuple[dict, dict]:
    """Trenuje trzy modele na jednym podziale; zwraca potoki i tabelę metryk testowych."""
    X_train, X_test, y_train, y_test = split
    potoki, tabela = {}, {}
    for nazwa, model in regresory().items():
        p = Pipeline([("prep", preprocessing()), ("model", model)]).fit(X_train, y_train)
        potoki[nazwa] = p
        tabela[nazwa] = metryki_reg(y_test, p.predict(X_test))
    return potoki, tabela


def rysuj_porownanie_regresorow(tabela: dict, sciezka: Path) -> Path:
    nazwy = list(tabela)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.2))
    a1.bar(nazwy, [tabela[n]["RMSE"] for n in nazwy], color=KOLORY[:3])
    a1.set(ylabel="RMSE [uderzenia/min] – mniej = lepiej", title="Błąd RMSE")
    a2.bar(nazwy, [tabela[n]["R2"] for n in nazwy], color=KOLORY[:3])
    a2.set(ylabel="R² – więcej = lepiej", title="Współczynnik determinacji R²")
    for a in (a1, a2):
        a.tick_params(axis="x", rotation=12)
    fig.tight_layout()
    return save_fig(fig, sciezka)


def krzywa_przeuczenia(split, glebokosci=range(1, 16)) -> list[dict]:
    """R² drzewa decyzyjnego na treningu i teście w zależności od głębokości – ilustracja przeuczenia."""
    X_train, X_test, y_train, y_test = split
    wiersze = []
    for g in glebokosci:
        p = Pipeline([("prep", preprocessing()), ("model", DecisionTreeRegressor(max_depth=g, random_state=SEED))]).fit(X_train, y_train)
        wiersze.append({"glebokosc": g, "R2_trening": float(p.score(X_train, y_train)), "R2_test": float(p.score(X_test, y_test))})
    return wiersze


def rysuj_przeuczenie(wiersze: list[dict], sciezka: Path) -> Path:
    fig, ax = plt.subplots(figsize=(7, 4.4))
    g = [w["glebokosc"] for w in wiersze]
    ax.plot(g, [w["R2_trening"] for w in wiersze], marker="o", color=KOLORY[0], label="Zbiór treningowy")
    ax.plot(g, [w["R2_test"] for w in wiersze], marker="s", color=KOLORY[1], label="Zbiór testowy")
    ax.set(xlabel="Maksymalna głębokość drzewa", ylabel="R²", title="Przeuczenie drzewa decyzyjnego")
    ax.legend()
    return save_fig(fig, sciezka)


# ----------------------------------------------------------------------------- Zadanie 4: Iris
def metryki_kl(y_true, y_pred) -> dict:
    """Dokładność oraz precision, recall i F1 uśrednione makro (każda klasa ma ten sam wpływ)."""
    return {"Accuracy": float(accuracy_score(y_true, y_pred)),
            "Precision": float(precision_score(y_true, y_pred, average="macro", zero_division=0)),
            "Recall": float(recall_score(y_true, y_pred, average="macro", zero_division=0)),
            "F1": float(f1_score(y_true, y_pred, average="macro", zero_division=0))}


def klasyfikatory() -> dict:
    """Cztery klasyfikatory; skalowanie cech tylko tam, gdzie jest potrzebne (regresja logistyczna, KNN)."""
    return {"Regresja logistyczna": Pipeline([("scale", StandardScaler()), ("model", LogisticRegression(max_iter=1000))]),
            "KNN": Pipeline([("scale", StandardScaler()), ("model", KNeighborsClassifier())]),
            "Drzewo decyzyjne": DecisionTreeClassifier(random_state=SEED),
            "Las losowy": RandomForestClassifier(n_estimators=100, random_state=SEED)}


def podziel_iris():
    iris = load_iris(as_frame=True)
    Xi, yi = iris.data, iris.target
    return iris, train_test_split(Xi, yi, test_size=0.2, stratify=yi, random_state=SEED)


def rysuj_rozklady_iris(iris, sciezka: Path) -> Path:
    fig, axes = plt.subplots(2, 2, figsize=(10, 7))
    for cecha, ax in zip(iris.data.columns, axes.ravel()):
        for klasa, nazwa in enumerate(iris.target_names):
            ax.hist(iris.data.loc[iris.target == klasa, cecha], bins=12, alpha=.6, color=KOLORY[klasa], label=nazwa)
        ax.set_title(cecha)
        ax.set_ylabel("Liczebność")
    axes[0, 0].legend()
    fig.tight_layout()
    return save_fig(fig, sciezka)


def rysuj_macierze_pomylek(modele: dict, X_test, y_test, nazwy_klas, sciezka: Path) -> Path:
    fig, axes = plt.subplots(2, 2, figsize=(9.5, 8.2))
    for (nazwa, m), ax in zip(modele.items(), axes.ravel()):
        ConfusionMatrixDisplay.from_predictions(y_test, m.predict(X_test), labels=[0, 1, 2], display_labels=nazwy_klas,
                                                cmap="Blues", colorbar=False, ax=ax)
        ax.set_title(nazwa)
        ax.set_xlabel("Klasa przewidywana")
        ax.set_ylabel("Klasa rzeczywista")
        ax.grid(False)
    fig.tight_layout()
    return save_fig(fig, sciezka)


# ----------------------------------------------------------------------------- Zadanie 5: optymalizacja
def optymalizacja(modele: dict, X_train, y_train) -> tuple[dict, GridSearchCV]:
    """5-krotna walidacja krzyżowa KNN oraz GridSearchCV (wyłącznie na zbiorze treningowym)."""
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    wyniki_cv = cross_val_score(modele["KNN"], X_train, y_train, cv=cv, scoring="accuracy")
    siatka = {"model__n_neighbors": [3, 5, 7, 9, 11], "model__weights": ["uniform", "distance"], "model__p": [1, 2]}
    grid = GridSearchCV(modele["KNN"], siatka, cv=cv, scoring="accuracy", refit=True).fit(X_train, y_train)
    return {"cv_foldy": [float(x) for x in wyniki_cv], "cv_srednia_przed": float(wyniki_cv.mean()), "cv_sd_przed": float(wyniki_cv.std()),
            "najlepsze_parametry": {k.replace("model__", ""): v for k, v in grid.best_params_.items()},
            "cv_srednia_po": float(grid.best_score_), "liczba_kombinacji": len(grid.cv_results_["params"]),
            "accuracy_trening_po": float(grid.score(X_train, y_train))}, grid


# ----------------------------------------------------------------------------- Zadanie 6: predykcja
PRZYPADKI_IRIS = [(5.0, 3.4, 1.5, 0.2), (6.0, 2.8, 4.5, 1.3), (7.0, 3.0, 5.8, 2.2), (5.4, 3.8, 1.7, 0.4), (6.4, 2.9, 4.9, 1.6)]
PRZYPADKI_TETNO = [  # wiek, płeć (1 = M), typ bólu, ciśnienie, cholesterol, cukier, dławica, oldpeak, ośrodek
    (30, 1, 4, 120, 200, 0, 0, 0.0, "Cleveland"), (45, 0, 2, 130, 220, 0, 0, 0.5, "Cleveland"),
    (55, 1, 4, 140, 260, 0, 1, 1.5, "Hungarian"), (65, 0, 3, 150, 280, 1, 0, 1.0, "Cleveland"),
    (75, 1, 4, 160, 240, 1, 1, 2.5, "VA Long Beach")]


def przewidz_gatunek(model, iris, dlugosc_dzialki: float, szerokosc_dzialki: float, dlugosc_platka: float, szerokosc_platka: float) -> str:
    """Nazwa gatunku Iris przewidziana przez wytrenowany model (z jego własnym skalowaniem)."""
    wiersz = pd.DataFrame([[dlugosc_dzialki, szerokosc_dzialki, dlugosc_platka, szerokosc_platka]], columns=iris.data.columns)
    return str(iris.target_names[model.predict(wiersz)[0]])


def przewidz_tetno(model, wiek: float, plec: int, typ_bolu: int, cisnienie: float, cholesterol: float,
                   cukier: int, dlawica: int, oldpeak: float, osrodek: str) -> float:
    """Przewidywane maksymalne tętno [uderzenia/min] dla nowego pacjenta (wytrenowany potok regresji)."""
    wiersz = pd.DataFrame([[wiek, cisnienie, cholesterol, oldpeak, plec, cukier, dlawica, osrodek, typ_bolu]],
                          columns=CECHY_LICZBOWE + CECHY_BINARNE + CECHY_KATEGORII)
    return float(model.predict(wiersz[CECHY])[0])


# ----------------------------------------------------------------------------- całość
def uruchom_lab6(katalog: Path | str | None = None) -> dict:
    """Pełne Laboratorium 6: wykresy PNG i tabele CSV w ``outputs/lab6`` oraz słownik wyników do ``results.json``."""
    katalog = Path(katalog or KATALOG)
    katalog.mkdir(parents=True, exist_ok=True)
    W: dict = {}

    # Zadanie 1
    surowe = wczytaj_dane()
    d, W["czyszczenie"] = czyszczenie(surowe)
    W["pierwsze_10"] = {"kolumny": list(surowe.columns), "wiersze": surowe.head(10).astype(object).where(surowe.head(10).notna(), None).values.tolist()}
    kor = macierz_korelacji(d)
    W["korelacje_z_celem"] = {k: float(v) for k, v in kor[CEL].drop(CEL).sort_values(key=abs, ascending=False).items()}
    W["kolumny_po_kodowaniu"] = list(kor.columns[:-1])
    rysuj_mape_korelacji(kor, katalog / "wykres_1_mapa_korelacji.png")
    kor.round(4).to_csv(katalog / "macierz_korelacji.csv", encoding="utf-8-sig")

    # Zadania 2–3
    split = podziel(d)
    X_train, X_test, y_train, y_test = split
    potoki, tabela = modele_regresji(split)
    lin = potoki["Regresja liniowa"]
    pred = lin.predict(X_test)
    W["podzial"] = {"trening": len(X_train), "test": len(X_test)}
    W["regresja_liniowa"] = {**tabela["Regresja liniowa"], "przyklady": [[float(a), float(round(b, 1))] for a, b in zip(y_test.head(5), pred[:5])]}
    W["wspolczynniki"] = {k: float(v) for k, v in zip(lin.named_steps["prep"].get_feature_names_out(), lin.named_steps["model"].coef_)}
    W["porownanie_regresji"] = tabela
    W["najlepszy_regresor"] = min(tabela, key=lambda n: tabela[n]["RMSE"])
    W["przeuczenie_drzewa"] = krzywa_przeuczenia(split)
    rysuj_rzeczywiste_vs_przewidywane(y_test, pred, katalog / "wykres_2_regresja_rzeczywiste_vs_przewidywane.png")
    rysuj_porownanie_regresorow(tabela, katalog / "wykres_3_porownanie_regresorow.png")
    rysuj_przeuczenie(W["przeuczenie_drzewa"], katalog / "wykres_6_przeuczenie_drzewa.png")
    pd.DataFrame(tabela).T.round(4).to_csv(katalog / "porownanie_regresorow.csv", encoding="utf-8-sig")

    # Zadanie 4
    iris, (Xi_train, Xi_test, yi_train, yi_test) = podziel_iris()
    W["iris"] = {"wymiar": list(iris.data.shape), "liczebnosc_klas": {int(k): int(v) for k, v in iris.target.value_counts().sort_index().items()},
                 "opis": iris.data.describe().round(2).T.reset_index().values.tolist(),
                 "trening": len(Xi_train), "test": len(Xi_test),
                 "klasy_w_tescie": {int(k): int(v) for k, v in yi_test.value_counts().sort_index().items()}}
    rysuj_rozklady_iris(iris, katalog / "wykres_4_iris_rozklady.png")
    modele = klasyfikatory()
    for m in modele.values():
        m.fit(Xi_train, yi_train)
    W["klasyfikacja"] = {n: metryki_kl(yi_test, m.predict(Xi_test)) for n, m in modele.items()}
    rysuj_macierze_pomylek(modele, Xi_test, yi_test, iris.target_names, katalog / "wykres_5_iris_macierze_pomylek.png")
    W["macierze_pomylek"] = {n: confusion_matrix(yi_test, m.predict(Xi_test), labels=[0, 1, 2]).tolist() for n, m in modele.items()}
    pd.DataFrame(W["klasyfikacja"]).T.round(4).to_csv(katalog / "porownanie_klasyfikatorow.csv", encoding="utf-8-sig")

    # Zadanie 5
    W["optymalizacja"], grid = optymalizacja(modele, Xi_train, yi_train)
    przed, po = metryki_kl(yi_test, modele["KNN"].predict(Xi_test)), metryki_kl(yi_test, grid.predict(Xi_test))
    W["knn_przed_po"] = {"przed": przed, "po": po}

    # Zadanie 6
    W["predykcja_iris"] = [{"cechy": list(c), "gatunek": przewidz_gatunek(grid, iris, *c)} for c in PRZYPADKI_IRIS]
    najlepszy = potoki[W["najlepszy_regresor"]]
    W["predykcja_tetno"] = [{"cechy": list(c), "tetno": round(przewidz_tetno(najlepszy, *c), 1)} for c in PRZYPADKI_TETNO]
    return W
