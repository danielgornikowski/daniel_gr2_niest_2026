import random
import pandas as pd

# Przykładowe towary odzieżowe — te same produkty w kilku wariantach kolorystycznych
PRZYKLADOWE_TOWARY: list[str] = [
    "Koszulka bawełniana - czarny",
    "Koszulka bawełniana - biały",
    "Koszulka bawełniana - granatowy",
    "Koszulka bawełniana - czerwony",
    "Bluza z kapturem - szary",
    "Bluza z kapturem - czarny",
    "Bluza z kapturem - zielony",
    "Spodnie jeansowe - niebieski",
    "Spodnie jeansowe - czarny",
    "Spodnie jeansowe - granatowy",
    "Kurtka przejściowa - zielony",
    "Kurtka przejściowa - beżowy",
    "Kurtka przejściowa - czarny",
    "Sweter wełniany - beżowy",
    "Sweter wełniany - szary",
    "Sweter wełniany - czerwony",
    "Czapka zimowa - czerwony",
    "Czapka zimowa - czarny",
    "Czapka zimowa - biały",
]


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Tworzy początkowy stan magazynu odzieży w sposób powtarzalny."""
    rng = random.Random(seed)
    wiersze = [
        {"nazwa": nazwa, "liczba": int(rng.randint(3, 25))}
        for nazwa in PRZYKLADOWE_TOWARY
    ]
    df = pd.DataFrame(wiersze, columns=["nazwa", "liczba"])
    df["nazwa"] = df["nazwa"].astype(str)
    df["liczba"] = df["liczba"].astype(int)
    return df


def przyjecie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Przyjmuje n sztuk towaru na stan (zwraca nowy DataFrame na kopii)."""
    nazwa_czyszczona = nazwa.strip()
    if not nazwa_czyszczona:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n < 1:
        raise ValueError("Ilość przyjęcia musi być większa lub równa 1.")

    nowy_df = df.copy()
    maska = nowy_df["nazwa"].str.casefold() == nazwa_czyszczona.casefold()

    if maska.any():
        # Bezpieczna aktualizacja bez przypisań łańcuchowych (zgodna z pandas 3.x)
        aktualny_stan = int(nowy_df.loc[maska, "liczba"].iloc[0])
        nowy_df.loc[maska, "liczba"] = aktualny_stan + int(n)
    else:
        nowy_wiersz = pd.DataFrame(
            [{"nazwa": nazwa_czyszczona, "liczba": int(n)}],
            columns=["nazwa", "liczba"],
        )
        nowy_df = pd.concat([nowy_df, nowy_wiersz], ignore_index=True)

    nowy_df["liczba"] = nowy_df["liczba"].astype(int)
    return nowy_df


def wydanie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Wydaje n sztuk towaru z magazynu (zwraca nowy DataFrame na kopii)."""
    nazwa_czyszczona = nazwa.strip()
    if not nazwa_czyszczona:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n < 1:
        raise ValueError("Ilość wydania musi być większa lub równa 1.")

    nowy_df = df.copy()
    maska = nowy_df["nazwa"].str.casefold() == nazwa_czyszczona.casefold()

    if not maska.any():
        raise ValueError(f"Towar '{nazwa_czyszczona}' nie istnieje w magazynie.")

    aktualny_stan = int(nowy_df.loc[maska, "liczba"].iloc[0])
    if int(n) > aktualny_stan:
        raise ValueError(
            f"Za mało towaru '{nazwa_czyszczona}': dostępnych {aktualny_stan} szt., "
            f"próba wydania {int(n)} szt."
        )

    # Przy stanie 0 wiersz pozostaje w tabeli
    nowy_df.loc[maska, "liczba"] = aktualny_stan - int(n)
    nowy_df["liczba"] = nowy_df["liczba"].astype(int)
    return nowy_df


def wyodrebnij_kolor(nazwa: str) -> str:
    """Zwraca kolor zapisany po ostatnim znaku '-' lub 'inny', jeśli brak."""
    if "-" not in nazwa:
        return "inny"
    kolor = nazwa.rsplit("-", maxsplit=1)[-1].strip().lower()
    return kolor if kolor else "inny"


def pobierz_kolory(df: pd.DataFrame) -> list[str]:
    """Zwraca posortowaną listę unikalnych kolorów występujących w tabeli."""
    if df.empty:
        return []
    kolory = {wyodrebnij_kolor(nazwa) for nazwa in df["nazwa"].astype(str)}
    return sorted(kolory)


def filtruj_po_kolorze(df: pd.DataFrame, kolor: str) -> pd.DataFrame:
    """Zwraca kopię DataFrame ograniczoną do towarów w podanym kolorze."""
    nowy_df = df.copy()
    kolor_czysty = kolor.strip().lower()
    if not kolor_czysty or kolor_czysty == "wszystkie":
        return nowy_df

    maska = nowy_df["nazwa"].astype(str).map(wyodrebnij_kolor) == kolor_czysty
    return nowy_df.loc[maska].reset_index(drop=True)
