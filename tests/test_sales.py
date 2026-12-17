from analiza_danych import sales


def test_charakterystyka_surowych_danych(sprzedaz_surowa):
    c = sales.charakterystyka(sprzedaz_surowa)
    assert c["rekordy"] == 20 and c["kolumny_liczba"] == 8
    assert c["braki"]["cena"] == 1 and c["braki"]["ilosc"] == 1 and c["braki"]["ocena"] == 1
    assert c["duplikaty_pelne"] == 0                   # id i data różnią się, więc pełnych duplikatów brak


def test_oczyszczanie_sprzedazy(sprzedaz_surowa):
    d, r = sales.oczysc_sprzedaz(sprzedaz_surowa)
    assert len(d) == 17 and r["duplikaty"]["duplikaty"] == 3
    assert d.isnull().sum().sum() == 0
    assert (d["ilosc"] > 0).all() and d["ocena"].between(1, 5).all()
    assert sorted(d["kategoria"].unique()) == ["Dom", "Elektronika", "Odzież", "Sport"]
    assert sorted(d["miasto"].unique()) == ["Gdańsk", "Kraków", "Poznań", "Warszawa", "Wrocław", "Łódź"]
    assert str(d["data"].dtype).startswith("datetime64")
    assert abs(d["wartosc_sprzedazy"].sum() - r["po"]["wartosc_sprzedazy"]) < 0.01


def test_odstajace_nie_sa_usuwane(sprzedaz_surowa):
    d, r = sales.oczysc_sprzedaz(sprzedaz_surowa)
    assert 4500.0 in d["cena"].values and any(o["produkt"] == "Rower" for o in r["odstajace_cena"]["rekordy"])


def test_oryginal_nie_jest_modyfikowany(sprzedaz_surowa):
    kopia = sprzedaz_surowa.copy()
    sales.oczysc_sprzedaz(sprzedaz_surowa)
    assert sprzedaz_surowa.equals(kopia)


def test_zapis_nie_nadpisuje_oryginalu(sprzedaz_surowa, tmp_path):
    d, r = sales.oczysc_sprzedaz(sprzedaz_surowa)
    plik = sales.zapisz_wyniki(d, r, tmp_path)
    assert plik.name == "sprzedaz_sklepu_clean.csv" and (tmp_path / "raport_czyszczenie.md").exists()
