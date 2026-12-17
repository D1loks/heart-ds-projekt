# `profil.py` – charakterystyka datasetu (Zadanie 1 / Etap 1)

**Cel.** Zawiera tekstowy opis zbioru (źródło, zmienne, pytania badawcze) i buduje profil używany
w dokumentacji. Długość pliku: 65 linii. Zależy od `pandas`, `config`.

| Linie | Kod | Co robi |
|---|---|---|
| 8–15 | `ZRODLO` | Słownik ze źródłem: nazwa, ID repozytorium UCI 45, URL, autorzy, licencja (CC BY 4.0), nazwa pliku. |
| 17–33 | `OPIS_ZMIENNYCH` | Lista krotek: kolumna UCI, nazwa w projekcie, opis, typ, zakres wartości – 14 zmiennych. |
| 35–41 | `PYTANIA_BADAWCZE` | Pięć pytań badawczych (płeć/wiek, różnice w grupach wiekowych, ciśnienie/cholesterol, najsilniejsze zmienne, dokładność modelu). |
| 43–44 | `CEL_ANALIZY` | Jednozdaniowy cel analizy. |
| 47–49 | `tabela_opisu_zmiennych()` | Zamienia `OPIS_ZMIENNYCH` w DataFrame z nazwanymi kolumnami. |
| 52–56 | `tabela_plec_wiek(df)` | `groupby(["plec_opis", "grupa_wiekowa"])` → `liczba` (size) i `chorzy` (suma `choroba`); `odsetek_chorych` = udział × 100, zaokrąglony. `observed=False` zachowuje puste grupy. |
| 59–65 | `profil_datasetu(raw, df)` | Słownik ze źródłem, celem, liczbą wierszy/kolumn, nazwami kolumn, rozkładem `num` i płci, min/max/średnią wieku oraz pytaniami badawczymi. Używany przez skrypt Zadania 1 i zapisywany w `results.json`. |
