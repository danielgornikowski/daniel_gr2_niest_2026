import streamlit as st
from magazyn import (
    filtruj_towary,
    generuj_towary,
    pobierz_kolory,
    pobierz_niskie_stany,
    pobierz_produkty,
    podsumowanie_po_produktach,
    przyjecie,
    uzupelnij_braki,
    wydanie,
)

st.set_page_config(
    page_title="Świąteczny magazyn odzieży — Etap 1",
    page_icon="🎄",
    layout="centered",
)

# Świąteczny styl wizualny (jasny baner, akcenty bordowe i jodłowe)
st.markdown(
    """
    <style>
        .swiateczny-baner {
            background: linear-gradient(120deg, #fff8f6 0%, #f4faf6 100%);
            border: 1px solid #e6cfc9;
            border-left: 6px solid #b91c1c;
            border-radius: 12px;
            padding: 16px 20px;
            margin-bottom: 12px;
        }
        .swiateczny-tytul {
            color: #7f1d1d;
            font-size: 1.75rem;
            font-weight: 700;
            margin: 0 0 4px 0;
        }
        .swiateczny-podtytul {
            color: #14532d;
            font-size: 0.92rem;
            margin: 0;
        }
        div[data-testid="stMetric"] {
            background-color: #fffafa;
            border: 1px solid #f0deda;
            border-radius: 10px;
            padding: 10px 14px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

if "tryb_pracy" not in st.session_state:
    st.session_state["tryb_pracy"] = "Operacje magazynowe"

st.markdown(
    """
    <div class="swiateczny-baner">
        <p class="swiateczny-tytul">🎄 Świąteczny magazyn odzieży ✨</p>
        <p class="swiateczny-podtytul">
            Etap 1/3 · Sezonowa gospodarka magazynowa · Dane wyłącznie w pamięci sesji
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

df_stan = st.session_state["towary"]

df_niskie = pobierz_niskie_stany(df_stan, prog=10)
if not df_niskie.empty:
    lista_alertow = ", ".join(
        f"**{wiersz['nazwa']}** ({wiersz['liczba']} szt.)"
        for _, wiersz in df_niskie.iterrows()
    )
    st.warning(
        f"❄️ Uwaga — niski stan magazynowy (poniżej 10 szt.) dla {len(df_niskie)} pozycji: "
        f"{lista_alertow}."
    )

tryb = st.radio(
    "Tryb pracy",
    options=[
        "Operacje magazynowe",
        "Uzupełnianie braków",
        "Podsumowanie i analityka",
    ],
    key="tryb_pracy",
    horizontal=True,
)

dostepne_towary = df_stan["nazwa"].tolist()

if tryb == "Operacje magazynowe":
    with st.form("formularz_operacji", clear_on_submit=False):
        st.subheader("🎁 Rejestracja ruchu towaru")

        wybor_trybu = st.radio(
            "Sposób wskazania towaru",
            options=["Wybierz z listy", "Wpisz nazwę ręcznie"],
            horizontal=True,
        )

        if wybor_trybu == "Wybierz z listy" and dostepne_towary:
            towar = st.selectbox("Towar", options=dostepne_towary)
        else:
            towar = st.text_input(
                "Towar",
                placeholder="np. Sweter świąteczny - zielony",
            )

        ilosc = st.number_input("Ilość", min_value=1, step=1, value=1)
        operacja = st.selectbox("Przyjęcie / Wydanie", options=["Przyjęcie", "Wydanie"])

        zatwierdz = st.form_submit_button("Wykonaj operację")

    if zatwierdz:
        try:
            if operacja == "Przyjęcie":
                st.session_state["towary"] = przyjecie(
                    st.session_state["towary"], towar, int(ilosc)
                )
                st.success(f"🎄 Przyjęto {int(ilosc)} szt. towaru: {towar.strip()}.")
            else:
                st.session_state["towary"] = wydanie(
                    st.session_state["towary"], towar, int(ilosc)
                )
                st.success(f"🎁 Wydano {int(ilosc)} szt. towaru: {towar.strip()}.")
            st.rerun()
        except ValueError as blad:
            st.error(str(blad))

elif tryb == "Uzupełnianie braków":
    st.subheader("❄️ Świąteczne uzupełnianie niskich stanów")
    st.write(
        "Przygotuj zapas na szczyt sezonu. Wybierz próg niskiego stanu oraz docelowy "
        "zapas — zatwierdzenie uzupełni w pamięci sesji pozycje spełniające warunek."
    )

    with st.form("formularz_uzupelniania"):
        prog = st.number_input(
            "Uzupełnij towary, których stan jest mniejszy lub równy",
            min_value=0,
            step=1,
            value=9,
        )
        dopelnij_do = st.number_input(
            "Docelowy stan po uzupełnieniu (szt.)",
            min_value=1,
            step=1,
            value=15,
        )
        zatwierdz_uzup = st.form_submit_button("Uzupełnij zapas świąteczny")

    kandydaci = df_stan[df_stan["liczba"] <= int(prog)]
    st.caption(f"Pozycji kwalifikujących się do uzupełnienia: {len(kandydaci)}")
    if not kandydaci.empty:
        st.dataframe(kandydaci, width="stretch", hide_index=True)

    if zatwierdz_uzup:
        try:
            st.session_state["towary"] = uzupelnij_braki(
                st.session_state["towary"], int(prog), int(dopelnij_do)
            )
            st.success(
                f"🎄 Uzupełniono pozycje ze stanem <= {int(prog)} szt. do poziomu {int(dopelnij_do)} szt."
            )
            st.rerun()
        except ValueError as blad:
            st.error(str(blad))

else:
    st.subheader("✨ Świąteczne podsumowanie magazynu")
    lacznie_sztuk = int(df_stan["liczba"].sum()) if not df_stan.empty else 0
    liczba_pozycji = len(df_stan)
    pozycje_zero = int((df_stan["liczba"] == 0).sum()) if not df_stan.empty else 0

    kol1, kol2, kol3 = st.columns(3)
    kol1.metric("Łączna liczba sztuk", lacznie_sztuk)
    kol2.metric("Liczba pozycji (SKU)", liczba_pozycji)
    kol3.metric("Pozycje ze stanem 0", pozycje_zero)

    st.markdown("**Zestawienie według rodzaju produktu**")
    df_grupy = podsumowanie_po_produktach(df_stan)
    st.dataframe(df_grupy, width="stretch", hide_index=True)

st.divider()

st.subheader("🎄 Stan magazynu")

produkty = pobierz_produkty(st.session_state["towary"])
kolory = pobierz_kolory(st.session_state["towary"])

zakladka_kolor, zakladka_produkt, zakladka_laczony = st.tabs(
    ["🎨 Filtr po kolorze", "👕 Filtr po produkcie", "✨ Filtr łączny (produkt + kolor)"]
)

with zakladka_kolor:
    wybrany_kolor = st.selectbox(
        "Wybierz kolor",
        options=["Wszystkie"] + kolory,
        key="filtr_kolor_tab1",
    )
    df_wynik = filtruj_towary(st.session_state["towary"], kolor=wybrany_kolor)

with zakladka_produkt:
    wybrany_produkt = st.selectbox(
        "Wybierz produkt",
        options=["Wszystkie"] + produkty,
        key="filtr_produkt_tab2",
    )
    df_wynik = filtruj_towary(st.session_state["towary"], produkt=wybrany_produkt)

with zakladka_laczony:
    kol_p, kol_k = st.columns(2)
    with kol_p:
        wybrany_produkt_lacz = st.selectbox(
            "Produkt",
            options=["Wszystkie"] + produkty,
            key="filtr_produkt_tab3",
        )
    with kol_k:
        wybrany_kolor_lacz = st.selectbox(
            "Kolor",
            options=["Wszystkie"] + kolory,
            key="filtr_kolor_tab3",
        )
    df_wynik = filtruj_towary(
        st.session_state["towary"],
        produkt=wybrany_produkt_lacz,
        kolor=wybrany_kolor_lacz,
    )

st.dataframe(df_wynik, width="stretch", hide_index=True)
