"""Wspólne fixtures testów: dane wczytywane raz na całą sesję."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from analiza_danych import heart_data, sales  # noqa: E402


@pytest.fixture(scope="session")
def raw():
    return heart_data.wczytaj_cleveland()


@pytest.fixture(scope="session")
def przygotowane(raw):
    return heart_data.przygotuj_cleveland(raw)


@pytest.fixture(scope="session")
def df(przygotowane):
    return przygotowane[0]


@pytest.fixture(scope="session")
def sprzedaz_surowa():
    return sales.wczytaj_sprzedaz_sklepu()
