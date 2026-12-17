"""Projekt zaliczeniowy: Analiza czynników związanych z występowaniem chorób serca.

Autor: Danylo Chubatiuk (nr albumu 24132), WSPA Lublin, Informatyka (SI).

Moduły:

* ``config``        – ścieżki, stałe i paleta kolorów,
* ``utils``         – zaokrąglanie, zapis JSON, styl i zapis wykresów, logowanie,
* ``cleaning``      – uniwersalne funkcje czyszczenia danych (Zadanie 2),
* ``sales``         – czyszczenie danych o sprzedaży sklepu (Zadanie 2),
* ``heart_data``    – wczytanie i przygotowanie danych o chorobach serca (Etapy 1–2),
* ``profil``        – charakterystyka datasetu (Zadanie 1 / Etap 1),
* ``eda``           – eksploracja Pandas + NumPy + testy (Zadanie 3 / Etap 3),
* ``visualization`` – wykresy Matplotlib/Seaborn (Etap 4),
* ``database``      – SQLite i zapytania SQL (Etap 5),
* ``sklep``         – baza danych sklep_internetowy, ERD i zapytania SQL (Zadanie 5),
* ``lab6``          – regresja, klasyfikacja, walidacja krzyżowa i strojenie modeli (Laboratorium 6),
* ``modeling``      – klasyfikacja Scikit-learn (Etap 6),
* ``bigdata``       – skalowanie i optymalizacja pamięci (Etap 7),
* ``pipeline``      – uruchamianie etapów.

Model klasyfikacyjny ma charakter wyłącznie edukacyjny i nie jest narzędziem diagnostycznym.
"""
__version__ = "1.0.0"
