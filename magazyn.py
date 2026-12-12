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


def wyodrebnij_produkt(nazwa: str) -> str:
    """Zwraca nazwę produktu przed ostatnim znakiem '-' lub pełną nazwę."""
    if "-" not in nazwa:
        return nazwa.strip()
    produkt = nazwa.rsplit("-", maxsplit=1)[0].strip()
    return produkt if produkt else nazwa.strip()


def wyodrebnij_kolor(nazwa: str) -> str:
    """Zwraca kolor zapisany po ostatnim znaku '-' lub 'inny', jeśli brak."""
    if "-" not in nazwa:
        return "inny"
    kolor = nazwa.rsplit("-", maxsplit=1)[-1].strip().lower()
    return kolor if kolor else "inny"


def pobierz_produkty(df: pd.DataFrame) -> list[str]:
    """Zwraca posortowaną listę unikalnych produktów występujących w tabeli."""
    if df.empty:
        return []
    produkty = {wyodrebnij_produkt(nazwa) for nazwa in df["nazwa"].astype(str)}
    return sorted(produkty)


def pobierz_kolory(df: pd.DataFrame) -> list[str]:
    """Zwraca posortowaną listę unikalnych kolorów występujących w tabeli."""
    if df.empty:
        return []
    kolory = {wyodrebnij_kolor(nazwa) for nazwa in df["nazwa"].astype(str)}
    return sorted(kolory)


def filtruj_towary(
    df: pd.DataFrame,
    produkt: str = "Wszystkie",
    kolor: str = "Wszystkie",
    tylko_niezerowe: bool = False,
) -> pd.DataFrame:
    """Zwraca kopię DataFrame przefiltrowaną po produkcie, kolorze i stanie."""
    nowy_df = df.copy()

    produkt_czysty = produkt.strip()
    if produkt_czysty and produkt_czysty.lower() != "wszystkie":
        maska_produkt = (
            nowy_df["nazwa"].astype(str).map(wyodrebnij_produkt).str.casefold()
            == produkt_czysty.casefold()
        )
        nowy_df = nowy_df.loc[maska_produkt]

    kolor_czysty = kolor.strip().lower()
    if kolor_czysty and kolor_czysty != "wszystkie":
        maska_kolor = nowy_df["nazwa"].astype(str).map(wyodrebnij_kolor) == kolor_czysty
        nowy_df = nowy_df.loc[maska_kolor]

    if tylko_niezerowe:
        nowy_df = nowy_df.loc[nowy_df["liczba"] > 0]

    return nowy_df.reset_index(drop=True)


def pobierz_niskie_stany(df: pd.DataFrame, prog: int = 10) -> pd.DataFrame:
    """Zwraca kopię tabeli z towarami, których stan jest ściśle mniejszy niż prog."""
    nowy_df = df.copy()
    if nowy_df.empty:
        return nowy_df
    maska = nowy_df["liczba"] < int(prog)
    return nowy_df.loc[maska].sort_values(by="liczba", ascending=True).reset_index(drop=True)


def uzupelnij_braki(df: pd.DataFrame, prog: int, dopelnij_do: int) -> pd.DataFrame:
    """Dopełnia wszystkie towary ze stanem <= prog do wartości dopelnij_do."""
    if prog < 0:
        raise ValueError("Próg stanu minimalnego nie może być mniejszy niż 0.")
    if dopelnij_do < 1:
        raise ValueError("Docelowy stan po uzupełnieniu musi wynosić co najmniej 1.")
    if dopelnij_do <= prog:
        raise ValueError("Docelowy stan musi być większy niż próg stanu minimalnego.")

    nowy_df = df.copy()
    maska = nowy_df["liczba"] <= int(prog)
    nowy_df.loc[maska, "liczba"] = int(dopelnij_do)
    nowy_df["liczba"] = nowy_df["liczba"].astype(int)
    return nowy_df


def podsumowanie_po_produktach(df: pd.DataFrame) -> pd.DataFrame:
    """Zwraca zestawienie łącznej liczby sztuk i liczby wariantów dla każdego produktu."""
    if df.empty:
        return pd.DataFrame(columns=["produkt", "warianty", "suma_sztuk"])

    roboczy = df.copy()
    roboczy["produkt"] = roboczy["nazwa"].astype(str).map(wyodrebnij_produkt)

    podsumowanie = (
        roboczy.groupby("produkt", as_index=False)
        .agg(
            warianty=("nazwa", "count"),
            suma_sztuk=("liczba", "sum"),
        )
        .sort_values(by="suma_sztuk", ascending=False)
        .reset_index(drop=True)
    )
    podsumowanie["warianty"] = podsumowanie["warianty"].astype(int)
    podsumowanie["suma_sztuk"] = podsumowanie["suma_sztuk"].astype(int)
    return podsumowanie
