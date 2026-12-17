"""Zadanie 4 – wizualizacja danych sprzedażowych (Pandas, Matplotlib, Seaborn): 6 wykresów.

Uruchomienie z katalogu projektu:  python -m zadania.zadanie4_wizualizacja
Dane: data/raw/sprzedaz.csv, wykresy: outputs/wykresy_sprzedaz/wykres1.png ... wykres6.png
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# 1. WCZYTANIE DANYCH
ROOT = Path(__file__).resolve().parents[1]
WYKRESY = ROOT / "outputs" / "wykresy_sprzedaz"
df = pd.read_csv(ROOT / "data" / "raw" / "sprzedaz.csv", encoding="utf-8-sig")

print("PIERWSZE 10 REKORDÓW")
print(df.head(10))

print("\nWYMIARY ZBIORU")
print(df.shape)

print("\nTYPY DANYCH")
print(df.dtypes)

print("\nBRAKI DANYCH")
print(df.isnull().sum())

df["data"] = pd.to_datetime(df["data"])
df["wartosc_sprzedazy"] = df["cena"] * df["ilosc"]

sns.set_theme(style="whitegrid")
WYKRESY.mkdir(parents=True, exist_ok=True)

# 2. WYKRES SŁUPKOWY - wartość sprzedaży według kategorii
sprzedaz = df.groupby("kategoria")["wartosc_sprzedazy"].sum()

plt.figure(figsize=(10, 6))
sprzedaz.plot(kind="bar")
plt.title("Wartość sprzedaży według kategorii")
plt.xlabel("Kategoria produktu")
plt.ylabel("Wartość sprzedaży (zł)")
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig(WYKRESY / "wykres1.png")
plt.show()
plt.close()

# 3. WYKRES LINIOWY - sprzedaż w poszczególnych miesiącach
df["miesiac"] = df["data"].dt.to_period("M")
miesieczna = df.groupby("miesiac")["wartosc_sprzedazy"].sum()

plt.figure(figsize=(10, 6))
plt.plot(miesieczna.index.astype(str), miesieczna.values, marker="o", label="Sprzedaż")
plt.title("Miesięczna wartość sprzedaży")
plt.xlabel("Miesiąc")
plt.ylabel("Wartość sprzedaży (zł)")
plt.legend()
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(WYKRESY / "wykres2.png")
plt.show()
plt.close()

# 4. WYKRES KOŁOWY - udział metod płatności
platnosci = df["platnosc"].value_counts()

plt.figure(figsize=(8, 8))
plt.pie(platnosci, labels=platnosci.index, autopct="%1.1f%%", startangle=90)
plt.title("Udział metod płatności")
plt.axis("equal")
plt.tight_layout()
plt.savefig(WYKRESY / "wykres3.png")
plt.show()
plt.close()

# 5. HISTOGRAM - rozkład cen produktów
plt.figure(figsize=(10, 6))
plt.hist(df["cena"], bins=12, edgecolor="black")
plt.title("Rozkład cen produktów")
plt.xlabel("Cena produktu (zł)")
plt.ylabel("Liczba obserwacji")
plt.tight_layout()
plt.savefig(WYKRESY / "wykres4.png")
plt.show()
plt.close()

# 6. WYKRES PUNKTOWY - zależność ceny od liczby sprzedanych sztuk
plt.figure(figsize=(10, 6))
plt.scatter(df["cena"], df["ilosc"], alpha=0.7)
plt.title("Zależność ceny od liczby sprzedanych sztuk")
plt.xlabel("Cena produktu (zł)")
plt.ylabel("Liczba sprzedanych sztuk")
plt.tight_layout()
plt.savefig(WYKRESY / "wykres5.png")
plt.show()
plt.close()

# 7. WYKRES PUDEŁKOWY - rozkład wartości sprzedaży według kategorii
plt.figure(figsize=(10, 6))
sns.boxplot(data=df, x="kategoria", y="wartosc_sprzedazy")
plt.title("Rozkład wartości sprzedaży według kategorii")
plt.xlabel("Kategoria produktu")
plt.ylabel("Wartość sprzedaży (zł)")
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig(WYKRESY / "wykres6.png")
plt.show()
plt.close()
