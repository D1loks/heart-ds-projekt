"""Zadanie 1 – charakterystyka datasetu Heart Disease (cel, źródło, opis, rekordy, kolumny, zmienne, pytania).

Uruchomienie z katalogu projektu:  python -m zadania.zadanie1_charakterystyka
"""
import pandas as pd

from analiza_danych import heart_data, profil

pd.set_option("display.width", 160)
pd.set_option("display.max_columns", 20)
pd.set_option("display.max_colwidth", 70)

raw = heart_data.wczytaj_cleveland()
df, _ = heart_data.przygotuj_cleveland(raw)
p = profil.profil_datasetu(raw, df)

print("1. CEL ANALIZY:", p["cel"])
print("\n2. ŹRÓDŁO DANYCH:")
for k, v in p["zrodlo"].items():
    print(f"   {k}: {v}")
print(f"\n4. LICZBA REKORDÓW: {p['rekordy']}   5. LICZBA KOLUMN: {p['kolumny_liczba']}")
print("   kolumny:", ", ".join(p["kolumny"]))
print("   rozkład zmiennej num:", p["rozklad_num"], "| płeć:", p["rozklad_plec"], "| wiek:", p["wiek"])
print("\n6. OPIS ZMIENNYCH:")
print(profil.tabela_opisu_zmiennych().to_string(index=False))
print("\nSTRUKTURA PRÓBY (płeć × grupa wiekowa):")
print(profil.tabela_plec_wiek(df).to_string(index=False))
print("\n8. PYTANIA BADAWCZE:")
for i, q in enumerate(p["pytania_badawcze"], 1):
    print(f"   {i}. {q}")
