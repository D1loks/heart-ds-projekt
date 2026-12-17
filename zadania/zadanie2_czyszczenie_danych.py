"""Zadanie 2 – czyszczenie i przygotowanie danych ze sprzedaży sklepu (Pandas).

Uruchomienie z katalogu projektu:  python -m zadania.zadanie2_czyszczenie_danych
Wynik: outputs/zadanie2/sprzedaz_sklepu_clean.csv oraz raport_czyszczenie.md (oryginał nie jest nadpisywany).
"""
import pandas as pd

from analiza_danych import cleaning, config as cfg, sales

pd.set_option("display.width", 160)
pd.set_option("display.max_columns", 20)

df = sales.wczytaj_sprzedaz_sklepu()
print(df.head())
print("shape:", df.shape, "| kolumny:", list(df.columns))
df.info()
print("\nBraki (isnull().sum()):\n", df.isnull().sum())
print("\nBraki w %:\n", (df.isnull().mean() * 100).round(1))
print("\nRaport braków:\n", cleaning.raport_brakow(df))
print("\nDuplikaty (pełne wiersze):", df.duplicated().sum())
print("Ilość < 0:\n", df[df["ilosc"] < 0])
print("Ocena poza 1–5:\n", df[(df["ocena"] < 1) | (df["ocena"] > 5)])

czysty, raport = sales.oczysc_sprzedaz(df)
plik = sales.zapisz_wyniki(czysty, raport)

print("\n--- PO CZYSZCZENIU ---")
print(czysty[["produkt", "cena", "ilosc", "wartosc_sprzedazy"]])
print("\nunikalne miasta:", sorted(czysty["miasto"].unique()))
print("typy:\n", czysty.dtypes)
print("\nśrednia cena:", round(czysty["cena"].mean(), 2), "| max:", czysty["cena"].max(), "| min:", czysty["cena"].min())
print("łączna wartość sprzedaży:", round(czysty["wartosc_sprzedazy"].sum(), 2))
print("\nLiczba produktów w kategoriach:\n", czysty["kategoria"].value_counts())
print("\nWartość sprzedaży wg kategorii:\n", czysty.groupby("kategoria")["wartosc_sprzedazy"].sum())
print("\nWartość sprzedaży wg miasta:\n", czysty.groupby("miasto")["wartosc_sprzedazy"].sum())
print("\nPORÓWNANIE przed/po (przed, po):")
for k, v in raport["porownanie"].items():
    print(f"  {k}: {v}")
print("\nZapisano:", plik)
print((cfg.ZADANIE2_DIR / "raport_czyszczenie.md").read_text(encoding="utf-8"))
