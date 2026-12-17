"""Laboratorium 6 – analiza zaawansowana: regresja, klasyfikacja, walidacja krzyżowa, GridSearchCV, predykcja.

Uruchomienie z katalogu projektu:  python -m zadania.lab6_analiza_zaawansowana
Wynik (outputs/lab6/): wykres_1…6_*.png oraz tabele CSV. Zadania 1–3: własny zbiór (899 pacjentów), Zadania 4–6: Iris.
"""
import numpy as np
import pandas as pd

from analiza_danych import lab6

pd.set_option("display.width", 170)
pd.set_option("display.max_columns", 20)

# ===== ZADANIE 1: przygotowanie zbioru danych (własny zbiór – 4 ośrodki)
surowe = lab6.wczytaj_dane()
print("=== ZADANIE 1 ===")
print(surowe.head(10).to_string(index=False))
print("Wymiar:", surowe.shape)
print("Typy:\n", surowe.dtypes)
print("Braki:\n", surowe.isna().sum())
d, raport = lab6.czyszczenie(surowe)
print(f"Duplikaty: {raport['duplikaty']} | brak zmiennej docelowej: {raport['braki_celu']} | po czyszczeniu: {d.shape}")
kor = lab6.macierz_korelacji(d)
print(kor[lab6.CEL].drop(lab6.CEL).sort_values(key=abs, ascending=False).round(3).to_string())
print("Mapa cieplna:", lab6.rysuj_mape_korelacji(kor, lab6.KATALOG / "wykres_1_mapa_korelacji.png"))

# ===== ZADANIE 2: regresja liniowa
print("\n=== ZADANIE 2 ===")
split = lab6.podziel(d)
X_train, X_test, y_train, y_test = split
potoki, tabela = lab6.modele_regresji(split)
pred = potoki["Regresja liniowa"].predict(X_test)
print("Trening:", len(X_train), "| Test:", len(X_test))
print(pd.Series(tabela["Regresja liniowa"]).round(3).to_string())
print(pd.DataFrame({"Rzeczywiste": y_test.head(5).to_numpy(), "Przewidywane": pred[:5].round(1)}).to_string(index=False))
lab6.rysuj_rzeczywiste_vs_przewidywane(y_test, pred, lab6.KATALOG / "wykres_2_regresja_rzeczywiste_vs_przewidywane.png")

# ===== ZADANIE 3: porównanie modeli regresyjnych
print("\n=== ZADANIE 3 ===")
print(pd.DataFrame(tabela).T.round(3).to_string())
print("Najniższy RMSE:", min(tabela, key=lambda n: tabela[n]["RMSE"]))
lab6.rysuj_porownanie_regresorow(tabela, lab6.KATALOG / "wykres_3_porownanie_regresorow.png")
print("Przeuczenie drzewa (głębokość: R² trening / test):",
      [(w["glebokosc"], round(w["R2_trening"], 2), round(w["R2_test"], 2)) for w in lab6.krzywa_przeuczenia(split)[::3]])

# ===== ZADANIE 4: klasyfikacja – Iris
print("\n=== ZADANIE 4 ===")
iris, (Xi_train, Xi_test, yi_train, yi_test) = lab6.podziel_iris()
print(iris.frame.head().to_string(index=False))
print("Wymiar:", iris.data.shape, "| klasy:", iris.target.value_counts().sort_index().to_dict())
print(iris.data.describe().round(2).to_string())
lab6.rysuj_rozklady_iris(iris, lab6.KATALOG / "wykres_4_iris_rozklady.png")
modele = lab6.klasyfikatory()
for m in modele.values():
    m.fit(Xi_train, yi_train)
print("Trening:", len(Xi_train), "| Test:", len(Xi_test), "| klasy w teście:", yi_test.value_counts().sort_index().to_dict())
print(pd.DataFrame({n: lab6.metryki_kl(yi_test, m.predict(Xi_test)) for n, m in modele.items()}).T.round(4).to_string())
lab6.rysuj_macierze_pomylek(modele, Xi_test, yi_test, iris.target_names, lab6.KATALOG / "wykres_5_iris_macierze_pomylek.png")

# ===== ZADANIE 5: walidacja krzyżowa i GridSearchCV (zbiór testowy tylko do oceny końcowej)
print("\n=== ZADANIE 5 ===")
opt, grid = lab6.optymalizacja(modele, Xi_train, yi_train)
print("Accuracy w 5 foldach:", np.round(opt["cv_foldy"], 3))
print(f"Średnia CV przed: {opt['cv_srednia_przed']:.4f} (SD {opt['cv_sd_przed']:.4f})")
print("Najlepsze hiperparametry:", opt["najlepsze_parametry"], f"| średnia CV po: {opt['cv_srednia_po']:.4f}")
print(pd.DataFrame([lab6.metryki_kl(yi_test, modele["KNN"].predict(Xi_test)), lab6.metryki_kl(yi_test, grid.predict(Xi_test))],
                   index=["KNN przed", "KNN po"]).round(4).to_string())

# ===== ZADANIE 6: predykcja nowych przypadków
print("\n=== ZADANIE 6 ===")
for c in lab6.PRZYPADKI_IRIS:
    print("Iris", c, "->", lab6.przewidz_gatunek(grid, iris, *c))
najlepszy = potoki[min(tabela, key=lambda n: tabela[n]["RMSE"])]
for c in lab6.PRZYPADKI_TETNO:
    print("Pacjent", c, "-> przewidywane tętno maks.:", round(lab6.przewidz_tetno(najlepszy, *c), 1))
