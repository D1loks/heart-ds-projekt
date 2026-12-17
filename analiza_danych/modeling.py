"""Klasyfikacja przypadków w Scikit-learn (Etap 6).

Zadanie: klasyfikacja binarna – czy pacjent ma chorobę serca (``choroba`` = 1). Model ma
charakter wyłącznie edukacyjny i nie jest narzędziem diagnostycznym.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib.colors import LinearSegmentedColormap
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score, precision_score,
                             recall_score, roc_auc_score, roc_curve)
from sklearn.model_selection import (GridSearchCV, StratifiedKFold, cross_val_predict,
                                     cross_validate, train_test_split)
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

from . import config as cfg
from .utils import save_fig

NUM_F = ["wiek", "cisnienie_spocz", "cholesterol", "tetno_max", "oldpeak", "liczba_naczyn"]
CAT_F = ["typ_bolu", "ekg_spocz", "nachylenie_st", "thal"]
BIN_F = ["plec", "cukier_na_czczo", "dlawica_wysilkowa"]


def przygotuj_dane(df: pd.DataFrame, test_size: float = 0.2, seed: int = cfg.SEED):
    """Dzieli dane na zbiór treningowy i testowy (stratyfikowany podział 80/20).

    Zwraca ``X, y, X_tr, X_te, y_tr, y_te``; ``X`` zawiera cechy z ``NUM_F + CAT_F + BIN_F``.
    """
    X = df[NUM_F + CAT_F + BIN_F]
    y = df["choroba"]
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=test_size, stratify=y, random_state=seed)
    return X, y, X_tr, X_te, y_tr, y_te


def preprocesor() -> ColumnTransformer:
    """Przetwarzanie cech: standaryzacja (liczbowe), one-hot (kategoryczne), bez zmian (binarne)."""
    return ColumnTransformer([("num", StandardScaler(), NUM_F),
                              ("cat", OneHotEncoder(handle_unknown="ignore"), CAT_F),
                              ("bin", "passthrough", BIN_F)])


def zbuduj_potoki(seed: int = cfg.SEED) -> dict[str, Pipeline]:
    """Zwraca cztery potoki (``Pipeline``): regresja logistyczna, drzewo, las losowy, kNN."""
    modele = {"Regresja logistyczna": LogisticRegression(max_iter=1000, random_state=seed),
              "Drzewo decyzyjne": DecisionTreeClassifier(max_depth=4, random_state=seed),
              "Las losowy": RandomForestClassifier(n_estimators=300, random_state=seed),
              "kNN (k=11)": KNeighborsClassifier(n_neighbors=11)}
    return {n: Pipeline([("prep", preprocesor()), ("clf", m)]) for n, m in modele.items()}


def porownaj_modele(potoki, X, y, X_tr, X_te, y_tr, y_te, seed: int = cfg.SEED) -> tuple[pd.DataFrame, str, StratifiedKFold]:
    """Trenuje modele, ocenia je na zbiorze testowym i walidacją krzyżową (5-fold).

    Zwraca ``(tabela_wyników, nazwa_najlepszego_wg_CV_ROC_AUC, obiekt_skf)``.
    """
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
    wiersze = []
    for n, p in potoki.items():
        p.fit(X_tr, y_tr)
        pred, proba = p.predict(X_te), p.predict_proba(X_te)[:, 1]
        cv = cross_validate(p, X, y, cv=skf, scoring=["accuracy", "roc_auc", "recall", "precision"])
        wiersze.append({"Model": n, "Accuracy (test)": accuracy_score(y_te, pred), "Precision": precision_score(y_te, pred),
                        "Recall": recall_score(y_te, pred), "F1": f1_score(y_te, pred), "ROC AUC": roc_auc_score(y_te, proba),
                        "CV accuracy (śr.)": cv["test_accuracy"].mean(), "CV accuracy (odch.)": cv["test_accuracy"].std(),
                        "CV ROC AUC (śr.)": cv["test_roc_auc"].mean()})
    wyniki = pd.DataFrame(wiersze).set_index("Model").round(3)
    return wyniki, wyniki["CV ROC AUC (śr.)"].idxmax(), skf


def stroj_las(X_tr, y_tr, X_te, y_te, seed: int = cfg.SEED):
    """Strojenie lasu losowego (``GridSearchCV``, 5-fold, ROC AUC) tylko na zbiorze treningowym.

    Zwraca ``(najlepszy_potok, słownik_wyników_na_zbiorze_testowym)``.
    """
    siatka = {"clf__n_estimators": [100, 300], "clf__max_depth": [3, 5, None], "clf__min_samples_leaf": [1, 3]}
    gs = GridSearchCV(Pipeline([("prep", preprocesor()), ("clf", RandomForestClassifier(random_state=seed))]),
                      siatka, cv=5, scoring="roc_auc", n_jobs=2)
    gs.fit(X_tr, y_tr)
    best = gs.best_estimator_
    pred, proba = best.predict(X_te), best.predict_proba(X_te)[:, 1]
    wynik = {"najlepsze_parametry": gs.best_params_, "cv_roc_auc_train": round(float(gs.best_score_), 3),
             "accuracy": round(accuracy_score(y_te, pred), 3), "precision": round(precision_score(y_te, pred), 3),
             "recall": round(recall_score(y_te, pred), 3), "f1": round(f1_score(y_te, pred), 3),
             "roc_auc": round(roc_auc_score(y_te, proba), 3)}
    return best, wynik


def wykres_macierz_pomylek(potok, nazwa, X_te, y_te, out: Path, show=False) -> tuple[Path, dict]:
    """Rysuje macierz pomyłek wybranego modelu (zbiór testowy); zwraca ścieżkę i TN/FP/FN/TP."""
    cmx = confusion_matrix(y_te, potok.predict(X_te))
    fig, ax = plt.subplots(figsize=(6.6, 4.8))
    seq = LinearSegmentedColormap.from_list("seq", ["#ffffff", cfg.C_BRAK])
    sns.heatmap(cmx, annot=True, fmt="d", cmap=seq, cbar=False, linewidths=2, linecolor="white", annot_kws={"size": 16},
                xticklabels=["Brak choroby", "Choroba"], yticklabels=["Brak choroby", "Choroba"], ax=ax)
    ax.set_title(f"Macierz pomyłek: {nazwa.lower()} (zbiór testowy)", fontsize=11.5)
    plt.setp(ax.get_yticklabels(), rotation=0, va="center")
    ax.set_xlabel("Klasa przewidziana")
    ax.set_ylabel("Klasa rzeczywista")
    wynik = {"model": nazwa, "TN": int(cmx[0, 0]), "FP": int(cmx[0, 1]), "FN": int(cmx[1, 0]), "TP": int(cmx[1, 1])}
    return save_fig(fig, Path(out) / "wykres_8_macierz_pomylek.png", show), wynik


def wykres_krzywe_roc(potoki, X_te, y_te, out: Path, show=False) -> Path:
    """Rysuje krzywe ROC wszystkich modeli (zbiór testowy) wraz z wartościami AUC."""
    fig, ax = plt.subplots(figsize=(7, 5.6))
    for (n, p), kol, ls in zip(potoki.items(), ["#257de0", "#f47230", "#00b894", "#f2a600"], ["-", "--", "-.", ":"]):
        proba = p.predict_proba(X_te)[:, 1]
        fpr, tpr, _ = roc_curve(y_te, proba)
        ax.plot(fpr, tpr, color=kol, ls=ls, lw=2.2, label=f"{n} (AUC = {roc_auc_score(y_te, proba):.2f})")
    ax.plot([0, 1], [0, 1], color="#999999", lw=1, ls=(0, (2, 3)), label="Losowy klasyfikator")
    ax.set_title("Krzywe ROC modeli klasyfikacyjnych (zbiór testowy)")
    ax.set_xlabel("Odsetek fałszywie dodatnich (1 – swoistość)")
    ax.set_ylabel("Czułość (recall)")
    ax.legend(frameon=False, loc="lower right", fontsize=9.5)
    return save_fig(fig, Path(out) / "wykres_9_krzywe_roc.png", show)


def wykres_waznosc_cech(rf_best, out: Path, show=False) -> tuple[Path, dict]:
    """Rysuje 10 najważniejszych cech lasu losowego (spadek nieczystości Giniego)."""
    nazwy = [n.split("__", 1)[1] for n in rf_best.named_steps["prep"].get_feature_names_out()]
    imp = pd.Series(rf_best.named_steps["clf"].feature_importances_, index=nazwy).sort_values(ascending=False).head(10)[::-1]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh(imp.index, imp.values, color=cfg.C_BRAK, edgecolor="white", linewidth=1.2, height=.7)
    for i, v in enumerate(imp.values):
        ax.text(v + .003, i, f"{v:.3f}", va="center", fontsize=9)
    ax.set_title("10 najważniejszych cech – las losowy (po strojeniu)")
    ax.set_xlabel("Ważność cechy (spadek nieczystości Giniego)")
    ax.set_ylabel("Cecha (po kodowaniu one-hot)")
    ax.grid(axis="y", visible=False)
    return save_fig(fig, Path(out) / "wykres_10_waznosc_cech.png", show), imp[::-1].round(4).to_dict()


def metryki_grupy(g: pd.DataFrame) -> pd.Series:
    """Accuracy, czułość i swoistość dla grupy z kolumnami ``y`` (prawda) i ``pred`` (predykcja)."""
    tp = ((g.y == 1) & (g.pred == 1)).sum()
    fn = ((g.y == 1) & (g.pred == 0)).sum()
    tn = ((g.y == 0) & (g.pred == 0)).sum()
    fp = ((g.y == 0) & (g.pred == 1)).sum()
    return pd.Series({"n": len(g), "chorzy": int(g.y.sum()), "accuracy": round((tp + tn) / len(g), 3),
                      "czułość": round(tp / (tp + fn), 3) if (tp + fn) else np.nan,
                      "swoistość": round(tn / (tn + fp), 3) if (tn + fp) else np.nan})


def analiza_podgrup(potok, df, X, y, skf) -> dict:
    """Jakość modelu w podgrupach płeć / wiek / płeć × wiek na predykcjach z walidacji krzyżowej."""
    oof = cross_val_predict(potok, X, y, cv=skf)
    ev = df[["plec_opis", "grupa_wiekowa"]].copy()
    ev["y"], ev["pred"] = y.values, oof
    pp = ev.groupby("plec_opis").apply(metryki_grupy, include_groups=False)
    pw = ev.groupby("grupa_wiekowa", observed=False).apply(metryki_grupy, include_groups=False)
    ppw = ev.groupby(["plec_opis", "grupa_wiekowa"], observed=False).apply(metryki_grupy, include_groups=False)
    return {"ml_podgrupy_plec": pp.reset_index().to_dict("records"),
            "ml_podgrupy_wiek": pw.reset_index().astype({"grupa_wiekowa": str}).to_dict("records"),
            "ml_podgrupy_plec_wiek": ppw.reset_index().astype({"grupa_wiekowa": str}).to_dict("records"),
            "ml_oof_accuracy": round(float((ev.y == ev.pred).mean()), 3)}


def uruchom_klasyfikacje(df: pd.DataFrame, out: Path | None = None, show: bool = False) -> dict:
    """Pełny Etap 6: podział, porównanie modeli, strojenie, wykresy i analiza podgrup.

    Zwraca słownik wyników (klucze ``ml_*``) gotowy do zapisu w ``results.json``.
    """
    out = Path(out or cfg.FIG_HEART)
    X, y, X_tr, X_te, y_tr, y_te = przygotuj_dane(df)
    R = {"ml_podzial": {"train": int(len(X_tr)), "test": int(len(X_te)), "cechy": NUM_F + CAT_F + BIN_F}}
    potoki = zbuduj_potoki()
    wyniki, najlepszy, skf = porownaj_modele(potoki, X, y, X_tr, X_te, y_tr, y_te)
    R["ml_wyniki"], R["ml_najlepszy_cv"] = wyniki.reset_index().to_dict("records"), najlepszy
    rf_best, R["ml_rf_tuned"] = stroj_las(X_tr, y_tr, X_te, y_te)
    _, R["ml_macierz_pomylek"] = wykres_macierz_pomylek(potoki[najlepszy], najlepszy, X_te, y_te, out, show)
    wykres_krzywe_roc(potoki, X_te, y_te, out, show)
    _, R["ml_waznosc_cech"] = wykres_waznosc_cech(rf_best, out, show)
    R.update(analiza_podgrup(potoki[najlepszy], df, X, y, skf))
    return R
