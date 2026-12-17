"""Eksploracja danych: Pandas + NumPy + testy statystyczne (Zadanie 3, Etap 3).

Funkcje są wspólne dla obu zbiorów: ``przeprowadz_eda`` (Cleveland, 303 rekordy, pełna
analiza projektu) oraz ``eda_osrodki`` (899 rekordów z 4 ośrodków, analiza z Zadania 3).
Każda funkcja zwraca słownik wyników, który trafia do ``results.json``.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from . import config as cfg
from .utils import pct1, r_up


# ----------------------------------------------------------------------------- agregacje
def agreguj(g) -> pd.DataFrame:
    """Agreguje pogrupowane dane pacjentów: liczba, chorzy, odsetek chorych i średnie pomiarów.

    Przyjmuje obiekt ``groupby`` zbudowany na DataFrame z kolumnami ``choroba``, ``wiek``,
    ``cisnienie_spocz``, ``cholesterol`` i ``tetno_max``. Średnie zaokrągla "w górę" (spójnie z SQLite).
    """
    t = g.agg(liczba=("choroba", "size"), chorzy=("choroba", "sum"), odsetek_chorych=("choroba", pct1),
              sr_wiek=("wiek", "mean"), sr_cisnienie=("cisnienie_spocz", "mean"),
              sr_cholesterol=("cholesterol", "mean"), sr_tetno_max=("tetno_max", "mean"))
    for c in t.columns:
        if c.startswith("sr_"):
            t[c] = r_up(t[c])
    return t


def tabele_grupowe(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Zwraca tabele agregacji: wg płci, grupy wiekowej oraz płci × grupy wiekowej."""
    return {"plec": agreguj(df.groupby("plec_opis")),
            "wiek": agreguj(df.groupby("grupa_wiekowa", observed=False)),
            "plec_wiek": agreguj(df.groupby(["plec_opis", "grupa_wiekowa"], observed=False))}


# ----------------------------------------------------------------------------- testy
def test_chi2(a: pd.Series, b: pd.Series) -> dict:
    """Test χ² niezależności dla dwóch zmiennych kategorycznych (bez korekty Yatesa) + V Craméra."""
    ct = pd.crosstab(a, b)
    chi2, p, dof, _ = stats.chi2_contingency(ct, correction=False)
    v = float(np.sqrt(chi2 / (ct.values.sum() * (min(ct.shape) - 1))))
    return {"chi2": round(float(chi2), 2), "dof": int(dof), "p": float(p), "V_Cramera": round(v, 3)}


def testy_mann_whitney(df: pd.DataFrame, kolumny: list[str]) -> pd.DataFrame:
    """Test U Manna–Whitneya: porównanie rozkładów zmiennych liczbowych (chorzy vs zdrowi)."""
    wiersze = []
    for c in kolumny:
        x1, x0 = df.loc[df.choroba == 1, c].dropna(), df.loc[df.choroba == 0, c].dropna()
        u, p = stats.mannwhitneyu(x1, x0, alternative="two-sided")
        wiersze.append({"zmienna": c, "mediana_chorzy": float(x1.median()), "mediana_zdrowi": float(x0.median()),
                        "U": float(u), "p": float(p), "istotne_0.05": bool(p < 0.05)})
    return pd.DataFrame(wiersze)


# ----------------------------------------------------------------------------- NumPy
def operacje_numpy(df: pd.DataFrame) -> dict:
    """Statystyki na tablicach NumPy: średnia, percentyle, z-score, ``where``/``select``, dopasowanie prostej."""
    w = df["wiek"].to_numpy()
    ch = df["cholesterol"].to_numpy()
    rr = df["cisnienie_spocz"].to_numpy()
    hr = df["tetno_max"].to_numpy()
    r = np.corrcoef(w, hr)[0, 1]
    z = (ch - ch.mean()) / ch.std(ddof=1)
    ryzyko = np.where((rr >= 140) & (ch >= 240), "wysokie ciśnienie i cholesterol", "pozostali")
    kat_rr = np.select([rr < 120, rr < 140], ["prawidłowe", "podwyższone"], default="nadciśnienie")
    a, b = np.polyfit(w, hr, 1)
    return {"wiek_mean": float(np.mean(w)), "wiek_median": float(np.median(w)), "wiek_std": float(np.std(w, ddof=1)),
            "chol_percentyle_25_50_75_95": np.percentile(ch, [25, 50, 75, 95]).tolist(),
            "corr_wiek_tetno": float(r), "chol_z_gt_3": int((np.abs(z) > 3).sum()),
            "ryzyko": pd.Series(ryzyko).value_counts().to_dict(),
            "kat_cisnienia": pd.Series(kat_rr).value_counts().to_dict(),
            "polyfit_nachylenie": float(a), "polyfit_wyraz_wolny": float(b)}


# ----------------------------------------------------------------------------- pełna analiza Cleveland (Etap 3)
def przeprowadz_eda(df: pd.DataFrame) -> tuple[dict, pd.DataFrame]:
    """Pełna analiza Etapu 3 dla zbioru Cleveland.

    Zwraca ``(wyniki, macierz_korelacji)``. Wyniki obejmują: filtrowanie, sortowanie, agregacje,
    statystyki opisowe, korelacje, operacje NumPy oraz testy istotności.
    """
    num = cfg.KOLUMNY_LICZBOWE
    R: dict = {}

    # filtrowanie
    f1 = df[(df["plec"] == 1) & (df["wiek"] >= 55) & (df["choroba"] == 1)]
    f2 = df[(df["cholesterol"] > 240) & (df["cisnienie_spocz"] >= 140)]
    f3 = df.query("plec == 0 and wiek >= 60")
    f4 = df[df["typ_bolu_opis"].isin(["bezobjawowy"]) & (df["choroba"] == 1)]
    R["filtry"] = {"mezczyzni_55plus_chorzy": len(f1), "chol240_rr140": len(f2),
                   "kobiety_60plus": len(f3), "bezobjawowi_chorzy": len(f4)}

    # sortowanie
    top = df.sort_values("cholesterol", ascending=False)[["wiek", "plec_opis", "cholesterol", "cisnienie_spocz", "choroba_opis"]]
    mlodzi = df[df["choroba"] == 1].sort_values(["wiek", "cholesterol"], ascending=[True, False])[["wiek", "plec_opis", "cholesterol", "num"]]
    R["top_chol"] = top.head(5).to_dict("records")
    R["najmlodsi_chorzy"] = mlodzi.head(5).to_dict("records")

    # agregacje
    tab = tabele_grupowe(df)
    R["tab_plec"] = tab["plec"].reset_index().to_dict("records")
    R["tab_wiek"] = tab["wiek"].reset_index().astype({"grupa_wiekowa": str}).to_dict("records")
    R["tab_plec_wiek"] = tab["plec_wiek"].reset_index().astype({"grupa_wiekowa": str}).to_dict("records")

    # statystyki opisowe
    opis = r_up(df[num].agg(["mean", "median", "std", "min", "max", "sum"]).T, 2)
    R["opis_statystyczny"] = opis.reset_index().rename(columns={"index": "zmienna"}).to_dict("records")
    wg = r_up(df.groupby("choroba_opis")[num].agg(["mean", "median", "std"]))
    R["wg_choroby"] = {k: {c: {s: float(wg.loc[k, (c, s)]) for s in ["mean", "median", "std"]} for c in num} for k in wg.index}
    kat = {}
    for c in ["typ_bolu_opis", "nachylenie_st", "ekg_spocz", "dlawica_wysilkowa", "liczba_naczyn", "thal"]:
        t = df.groupby(c).agg(liczba=("choroba", "size"), odsetek_chorych=("choroba", pct1))
        kat[c] = t.reset_index().astype(str).to_dict("records")
    R["kategorie"] = kat

    # korelacje
    corr = df[cfg.KOLUMNY_KORELACJI].corr()
    kor = corr["choroba"].drop("choroba").sort_values(key=np.abs, ascending=False).round(3)
    sp = df[cfg.KOLUMNY_KORELACJI].corr(method="spearman")["choroba"].drop("choroba").round(3)
    R["kor_choroba"], R["kor_choroba_spearman"] = kor.to_dict(), sp.to_dict()
    R["kor_wiek_tetno"] = round(float(corr.loc["wiek", "tetno_max"]), 3)

    # NumPy i testy
    R["numpy"] = operacje_numpy(df)
    R["testy_chi2"] = {"plec_x_choroba": test_chi2(df["plec_opis"], df["choroba"]),
                       "grupa_wiekowa_x_choroba": test_chi2(df["grupa_wiekowa"], df["choroba"])}
    R["testy_mw"] = testy_mann_whitney(df, num + ["liczba_naczyn"]).to_dict("records")
    sp_plec = {}
    for pl in ["Kobieta", "Mężczyzna"]:
        s = df[df.plec_opis == pl]
        rho, p = stats.spearmanr(s["wiek"], s["choroba"])
        sp_plec[pl] = {"rho": round(float(rho), 3), "p": float(p), "n": int(len(s))}
    R["spearman_wiek_choroba_wg_plci"] = sp_plec
    return R, corr


# ----------------------------------------------------------------------------- analiza z Zadania 3 (4 ośrodki)
def eda_osrodki(df: pd.DataFrame) -> dict:
    """Analiza eksploracyjna zbioru z 4 ośrodków (Zadanie 3): filtrowanie, sortowanie, agregacja,
    ``groupby``, statystyki opisowe, korelacje i operacje NumPy na danych z brakami (``nan*``).
    """
    R: dict = {"n": int(len(df)), "n_kolumn": int(df.shape[1]), "braki": df.isna().sum().astype(int).to_dict()}

    # filtrowanie
    f2 = df.loc[df["typ_bolu"] == 4]
    f3 = df.loc[(df["cholesterol"] > 240) & (df["cisnienie_spocz"] > 140)]
    R["filtry"] = {"powyzej_60": int((df["wiek"] > 60).sum()), "cp4": len(f2), "cp4_odsetek_chorych": round(float(f2["choroba"].mean()), 3),
                   "chol240_rr140": len(f3), "chol240_rr140_odsetek_chorych": round(float(f3["choroba"].mean()), 3),
                   "kobiety_chore": int(((df["plec"] == 0) & (df["choroba"] == 1)).sum())}

    # sortowanie (NaN trafiają na koniec)
    R["najstarsi"] = df.sort_values("wiek", ascending=False)[["osrodek", "wiek", "plec", "typ_bolu", "cholesterol", "num"]].head(8).to_dict("records")

    # agregacja
    agg = df[["wiek", "cholesterol", "cisnienie_spocz", "tetno_max"]].agg(["mean", "median", "min", "max"]).round(2)
    R["agregacja"] = agg.reset_index().rename(columns={"index": "miara"}).to_dict("records")
    R["liczba_chorych"] = int(df["choroba"].sum())
    R["odsetek_chorych"] = round(float(df["choroba"].mean() * 100), 1)

    # groupby
    R["wg_plci"] = df.groupby("plec")["choroba"].mean().round(3).to_dict()
    R["wg_bolu"] = (df.groupby("typ_bolu").agg(liczba=("wiek", "count"), odsetek_chorych=("choroba", "mean"), sredni_wiek=("wiek", "mean"),
                                               srednie_tetno_max=("tetno_max", "mean"), sredni_cholesterol=("cholesterol", "mean"))
                    .round(2).reset_index().to_dict("records"))
    R["wg_num"] = (df.groupby("num").agg(liczba=("wiek", "count"), sredni_wiek=("wiek", "mean"), srednie_tetno_max=("tetno_max", "mean"),
                                         sredni_oldpeak=("oldpeak", "mean")).round(2).reset_index().to_dict("records"))
    R["wg_osrodka"] = df.groupby("osrodek").agg(liczba=("wiek", "count"), odsetek_chorych=("choroba", "mean")).round(3).reset_index().to_dict("records")

    # statystyki opisowe + IQR dla cholesterolu
    R["describe"] = df[["wiek", "plec", "typ_bolu", "cisnienie_spocz", "cholesterol", "cukier_na_czczo", "tetno_max",
                        "dlawica_wysilkowa", "oldpeak", "num", "choroba"]].describe().T.round(2).reset_index().rename(columns={"index": "zmienna"}).to_dict("records")
    q1, q3 = df["cholesterol"].quantile([0.25, 0.75])
    iqr = q3 - q1
    odst = df.loc[(df["cholesterol"] < q1 - 1.5 * iqr) | (df["cholesterol"] > q3 + 1.5 * iqr), "cholesterol"]
    R["chol_odstajace"] = {"liczba": int(len(odst)), "min": float(odst.min()), "max": float(odst.max())}

    # korelacje
    kol = ["wiek", "plec", "typ_bolu", "cisnienie_spocz", "cholesterol", "cukier_na_czczo", "tetno_max", "dlawica_wysilkowa", "oldpeak", "num", "choroba"]
    kor = df[kol].corr()
    R["kor_choroba"] = kor["choroba"].drop(["choroba", "num"]).sort_values(key=np.abs, ascending=False).round(3).to_dict()
    pary = kor.drop(index=["num", "choroba"], columns=["num", "choroba"])
    pary = pary.where(np.triu(np.ones(pary.shape), 1).astype(bool)).stack()
    R["najsilniejsze_pary"] = {f"{a}–{b}": round(float(v), 3) for (a, b), v in pary.reindex(pary.abs().sort_values(ascending=False).index).head(5).items()}

    # NumPy z obsługą NaN
    chol = df["cholesterol"].to_numpy(dtype=float)
    thalach = df["tetno_max"].to_numpy(dtype=float)
    age = df["wiek"].to_numpy(dtype=float)
    poziom = np.where(np.isnan(chol), "Brak", np.where(chol > 240, "Wysoki", "Norma"))
    tetno_proc = np.round(thalach / (220 - age) * 100, 1)
    chorzy = df["choroba"].to_numpy() == 1
    wys = df.assign(chol_poziom=poziom)
    R["numpy"] = {"chol_mean": float(np.nanmean(chol)), "chol_std_pop": float(np.nanstd(chol)), "chol_median": float(np.nanmedian(chol)),
                  "chol_p75": float(np.nanpercentile(chol, 75)), "chol_poziom": pd.Series(poziom).value_counts().to_dict(),
                  "tetno_proc_mean": float(np.nanmean(tetno_proc)),
                  "thalach_chorzy": float(np.nanmean(thalach[chorzy])), "thalach_zdrowi": float(np.nanmean(thalach[~chorzy])),
                  "chorzy_chol_wysoki": round(float(wys.loc[wys.chol_poziom == "Wysoki", "choroba"].mean()), 3),
                  "chorzy_chol_norma": round(float(wys.loc[wys.chol_poziom == "Norma", "choroba"].mean()), 3)}
    return R
