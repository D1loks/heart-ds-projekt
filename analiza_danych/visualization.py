"""Wizualizacja danych o chorobach serca (Etap 4): 7 wykresów Matplotlib + Seaborn.

Każda funkcja ``wykres_N_*`` przyjmuje przygotowany DataFrame i katalog wyjściowy, zapisuje
plik PNG i zwraca ścieżkę (oraz ewentualnie dane pomocnicze do raportu). Kolory mają stałe
znaczenie: niebieski = brak choroby, pomarańczowy = choroba, fiolet = kobiety, zieleń = mężczyźni.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D

from . import config as cfg
from .utils import save_fig, setup_style

E = cfg.ETYKIETY_WIEKU


def _pl(v: float, n: int = 1) -> str:
    return f"{v:.{n}f}".replace(".", ",")


def wykres_1_slupkowy_plec_wiek(df: pd.DataFrame, out: Path, show: bool = False) -> Path:
    """Wykres słupkowy grupowany: odsetek chorych wg płci i grupy wiekowej (z liczebnościami n)."""
    tab = df.groupby(["grupa_wiekowa", "plec_opis"], observed=False).agg(
        n=("choroba", "size"), odsetek=("choroba", lambda s: 100 * s.mean())).reset_index()
    fig, ax = plt.subplots(figsize=(9.5, 5.3))
    x = np.arange(len(E))
    szer = 0.36
    for i, (pl, kol, nazwa) in enumerate([("Kobieta", cfg.C_K, "Kobiety"), ("Mężczyzna", cfg.C_M, "Mężczyźni")]):
        sub = tab[tab.plec_opis == pl].set_index("grupa_wiekowa").loc[E]
        xs = x + (i - 0.5) * (szer + 0.03)
        ax.bar(xs, sub["odsetek"], szer, color=kol, label=nazwa, edgecolor="white", linewidth=1.5)
        for xi, v, n in zip(xs, sub["odsetek"], sub["n"]):
            ax.text(xi, v + 1.5, f"{_pl(v)}%\n(n={n})", ha="center", va="bottom", fontsize=9)
    ax.set_xticks(x)
    ax.set_xticklabels(E)
    ax.set_ylim(0, 100)
    ax.set_title("Odsetek pacjentów z chorobą serca wg płci i grupy wiekowej")
    ax.set_xlabel("Grupa wiekowa [lata]")
    ax.set_ylabel("Odsetek pacjentów z chorobą serca [%]")
    ax.legend(title="Płeć", frameon=False, loc="upper left")
    ax.grid(axis="x", visible=False)
    return save_fig(fig, out / "wykres_1_slupkowy_plec_wiek.png", show)


def wykres_2_histogram_wiek(df: pd.DataFrame, out: Path, show: bool = False) -> Path:
    """Histogram skumulowany: rozkład wieku z podziałem na status choroby (przedziały 5-letnie)."""
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.histplot(data=df, x="wiek", hue="choroba_opis", hue_order=["Brak choroby", "Choroba serca"],
                 palette={"Brak choroby": cfg.C_BRAK, "Choroba serca": cfg.C_CHORY}, multiple="stack",
                 binwidth=5, binrange=(25, 80), edgecolor="white", linewidth=1.5, ax=ax)
    ax.set_title("Rozkład wieku pacjentów z podziałem na status choroby")
    ax.set_xlabel("Wiek [lata] (przedziały 5-letnie)")
    ax.set_ylabel("Liczba pacjentów")
    leg = ax.get_legend()
    leg.set_title("Status")
    leg.set_frame_on(False)
    ax.grid(axis="x", visible=False)
    return save_fig(fig, out / "wykres_2_histogram_wiek.png", show)


def wykres_3_liniowy_tetno_wiek(df: pd.DataFrame, out: Path, show: bool = False) -> tuple[Path, list[dict]]:
    """Wykres liniowy: średnie maksymalne tętno w 5-letnich przedziałach wieku (osobno chorzy i zdrowi).

    Przedziały z mniej niż 5 pacjentami są pomijane. Zwraca też punkty wykresu (do dokumentacji).
    """
    przedzial = pd.cut(df["wiek"], bins=np.arange(25, 85, 5), right=False)
    g = (df.groupby([przedzial, df["choroba_opis"]], observed=True)
           .agg(n=("tetno_max", "size"), sr=("tetno_max", "mean")).reset_index())
    g = g[g.n >= 5].copy()
    g["srodek"] = g["wiek"].apply(lambda iv: iv.left + 2.5)
    fig, ax = plt.subplots(figsize=(9, 5.2))
    for st, kol in [("Brak choroby", cfg.C_BRAK), ("Choroba serca", cfg.C_CHORY)]:
        s = g[g.choroba_opis == st]
        ax.plot(s["srodek"], s["sr"], color=kol, lw=2, marker="o", ms=8, markeredgecolor="white", markeredgewidth=1.5, label=st)
        ax.text(s["srodek"].iloc[0], s["sr"].iloc[0] + 2.6, st, color=cfg.TXT, ha="left", va="bottom", fontsize=10)
    ax.set_title("Średnie maksymalne tętno w teście wysiłkowym w zależności od wieku")
    ax.set_xlabel("Wiek – środek 5-letniego przedziału [lata]")
    ax.set_ylabel("Średnie maksymalne tętno [uderzenia/min]")
    ax.set_xlim(g["srodek"].min() - 2, g["srodek"].max() + 2)
    ax.set_ylim(130, 182)
    ax.legend(frameon=False, loc="upper right")
    ax.grid(axis="x", visible=False)
    ax.annotate("Przedziały z mniej niż 5 pacjentami pominięto", xy=(0.01, 0.02), xycoords="axes fraction", fontsize=8.5, color="#666666")
    punkty = g.assign(wiek=g["wiek"].astype(str)).round(1).to_dict("records")
    return save_fig(fig, out / "wykres_3_liniowy_tetno_wiek.png", show), punkty


def wykres_4_punktowy_wiek_tetno(df: pd.DataFrame, out: Path, show: bool = False) -> tuple[Path, dict]:
    """Wykres punktowy wiek–tętno max z liniami trendu (``np.polyfit``) dla chorych i zdrowych.

    Kolor = status choroby, kształt znacznika = płeć. Zwraca współczynniki trendów.
    """
    fig, ax = plt.subplots(figsize=(9, 5.4))
    znaczniki = {"Kobieta": "o", "Mężczyzna": "^"}
    trend: dict = {}
    for st, kol in [("Brak choroby", cfg.C_BRAK), ("Choroba serca", cfg.C_CHORY)]:
        for pl, mk in znaczniki.items():
            s = df[(df.choroba_opis == st) & (df.plec_opis == pl)]
            ax.scatter(s["wiek"], s["tetno_max"], c=kol, marker=mk, s=48, alpha=.8, edgecolor="white", linewidth=.8)
        s = df[df.choroba_opis == st]
        a_, b_ = np.polyfit(s["wiek"], s["tetno_max"], 1)
        xs = np.array([s["wiek"].min(), s["wiek"].max()])
        ax.plot(xs, a_ * xs + b_, color=kol, lw=2)
        trend[st] = {"nachylenie": round(float(a_), 2), "wyraz_wolny": round(float(b_), 1)}
    uchwyty = [Line2D([], [], marker="s", ls="", color=cfg.C_BRAK, label="Brak choroby"),
               Line2D([], [], marker="s", ls="", color=cfg.C_CHORY, label="Choroba serca"),
               Line2D([], [], marker="o", ls="", color="#777777", label="Kobieta (koło)"),
               Line2D([], [], marker="^", ls="", color="#777777", label="Mężczyzna (trójkąt)")]
    ax.legend(handles=uchwyty, frameon=False, ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.13))
    ax.set_title("Wiek a maksymalne tętno osiągnięte w teście wysiłkowym")
    ax.set_xlabel("Wiek [lata]")
    ax.set_ylabel("Maksymalne tętno [uderzenia/min]")
    return save_fig(fig, out / "wykres_4_punktowy_wiek_tetno.png", show), trend


def wykres_5_boxplot_chol_cisnienie(df: pd.DataFrame, out: Path, show: bool = False) -> Path:
    """Dwa boxploty obok siebie: cholesterol i ciśnienie wg statusu choroby i płci."""
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.2))
    pal = {"Kobieta": cfg.C_K, "Mężczyzna": cfg.C_M}
    for ax, kol, tyt, yl in [(axes[0], "cholesterol", "Cholesterol całkowity", "Cholesterol [mg/dl]"),
                             (axes[1], "cisnienie_spocz", "Ciśnienie spoczynkowe", "Ciśnienie spoczynkowe [mm Hg]")]:
        sns.boxplot(data=df, x="choroba_opis", y=kol, hue="plec_opis", order=["Brak choroby", "Choroba serca"],
                    hue_order=["Kobieta", "Mężczyzna"], palette=pal, width=.65, linewidth=1.3, fliersize=3.5, gap=.1, ax=ax)
        ax.set_title(tyt)
        ax.set_xlabel("Status pacjenta")
        ax.set_ylabel(yl)
        ax.grid(axis="x", visible=False)
        ax.get_legend().remove()
    fig.legend(handles=[Line2D([], [], marker="s", ls="", color=cfg.C_K, label="Kobieta"),
                        Line2D([], [], marker="s", ls="", color=cfg.C_M, label="Mężczyzna")],
               title="Płeć", loc="upper center", ncol=2, frameon=False, bbox_to_anchor=(0.5, 0.0))
    return save_fig(fig, out / "wykres_5_boxplot_chol_cisnienie.png", show)


ETYKIETY_KORELACJI = {"wiek": "Wiek", "cisnienie_spocz": "Ciśnienie spocz.", "cholesterol": "Cholesterol", "tetno_max": "Tętno max",
                      "oldpeak": "Oldpeak", "liczba_naczyn": "Liczba naczyń", "plec": "Płeć (1=M)", "cukier_na_czczo": "Cukier >120",
                      "dlawica_wysilkowa": "Dławica wysił.", "choroba": "Choroba serca"}


def wykres_6_heatmapa_korelacji(corr: pd.DataFrame, out: Path, show: bool = False) -> Path:
    """Heatmapa korelacji Pearsona (dolny trójkąt, paleta rozbieżna niebieski–szary–pomarańczowy)."""
    cm = corr.rename(index=ETYKIETY_KORELACJI, columns=ETYKIETY_KORELACJI)
    maska = np.triu(np.ones_like(cm, dtype=bool), k=1)
    div = LinearSegmentedColormap.from_list("div", [cfg.C_BRAK, "#f2f2f2", cfg.C_CHORY])
    fig, ax = plt.subplots(figsize=(9.5, 7.5))
    sns.heatmap(cm, mask=maska, annot=True, fmt=".2f", cmap=div, vmin=-1, vmax=1, linewidths=1.5, linecolor="white",
                annot_kws={"size": 9}, cbar_kws={"label": "Współczynnik korelacji Pearsona", "shrink": .8}, ax=ax)
    ax.set_title("Macierz korelacji zmiennych liczbowych i binarnych")
    ax.set_xlabel("")
    ax.set_ylabel("")
    ax.grid(False)
    plt.setp(ax.get_xticklabels(), rotation=40, ha="right")
    return save_fig(fig, out / "wykres_6_heatmapa_korelacji.png", show)


def wykres_7_slupkowy_typ_bolu(df: pd.DataFrame, out: Path, show: bool = False) -> Path:
    """Wykres słupkowy: odsetek chorych w czterech typach bólu w klatce piersiowej."""
    kolej = ["typowa dławica", "nietypowa dławica", "ból niedławicowy", "bezobjawowy"]
    t = df.groupby("typ_bolu_opis").agg(n=("choroba", "size"), odsetek=("choroba", lambda s: 100 * s.mean())).loc[kolej]
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar(t.index, t["odsetek"], color=cfg.C_CHORY, edgecolor="white", linewidth=1.5, width=.6)
    for i, (v, n) in enumerate(zip(t["odsetek"], t["n"])):
        ax.text(i, v + 1.5, f"{_pl(v)}%\n(n={n})", ha="center", fontsize=9.5)
    ax.set_ylim(0, 100)
    ax.set_title("Odsetek pacjentów z chorobą serca wg typu bólu w klatce piersiowej")
    ax.set_xlabel("Typ bólu w klatce piersiowej")
    ax.set_ylabel("Odsetek pacjentów z chorobą serca [%]")
    ax.grid(axis="x", visible=False)
    return save_fig(fig, out / "wykres_7_slupkowy_typ_bolu.png", show)


def generuj_wykresy(df: pd.DataFrame, corr: pd.DataFrame, out: Path | None = None, show: bool = False) -> dict:
    """Generuje wszystkie 7 wykresów Etapu 4; zwraca słownik z danymi pomocniczymi i listą plików."""
    setup_style()
    out = Path(out or cfg.FIG_HEART)
    pliki = [wykres_1_slupkowy_plec_wiek(df, out, show), wykres_2_histogram_wiek(df, out, show)]
    p3, punkty = wykres_3_liniowy_tetno_wiek(df, out, show)
    p4, trend = wykres_4_punktowy_wiek_tetno(df, out, show)
    pliki += [p3, p4, wykres_5_boxplot_chol_cisnienie(df, out, show),
              wykres_6_heatmapa_korelacji(corr, out, show), wykres_7_slupkowy_typ_bolu(df, out, show)]
    return {"wykres3_punkty": punkty, "wykres4_trend": trend, "pliki": [p.name for p in pliki]}
