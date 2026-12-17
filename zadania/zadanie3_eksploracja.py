"""Zadanie 3 – eksploracja danych z Pandas i NumPy (zbiór Heart Disease z 4 ośrodków, 899 rekordów).

Uruchomienie z katalogu projektu:  python -m zadania.zadanie3_eksploracja
"""
import json

import pandas as pd

from analiza_danych import eda, heart_data

pd.set_option("display.width", 170)
pd.set_option("display.max_columns", 30)

d = heart_data.wczytaj_osrodki()
print("Wymiary:", d.shape)
print("Braki danych:\n", d.isna().sum())

R = eda.eda_osrodki(d)
print("\n1. FILTROWANIE:", json.dumps(R["filtry"], ensure_ascii=False))
print("\n2. SORTOWANIE (najstarsi pacjenci):")
print(pd.DataFrame(R["najstarsi"]))
print("\n3. AGREGACJA:")
print(pd.DataFrame(R["agregacja"]))
print("Liczba chorych:", R["liczba_chorych"], "| odsetek:", R["odsetek_chorych"], "%")
print("\n4. GROUPBY – wg płci:", R["wg_plci"])
print(pd.DataFrame(R["wg_bolu"]))
print(pd.DataFrame(R["wg_num"]))
print(pd.DataFrame(R["wg_osrodka"]))
print("\n5. STATYSTYKI OPISOWE:")
print(pd.DataFrame(R["describe"]).to_string(index=False))
print("Odstające wartości cholesterolu (IQR):", R["chol_odstajace"])
print("\n6. KORELACJE ze zmienną choroba:", R["kor_choroba"])
print("Najsilniejsze pary:", R["najsilniejsze_pary"])
print("\n7. NUMPY:", json.dumps(R["numpy"], ensure_ascii=False, indent=1))
