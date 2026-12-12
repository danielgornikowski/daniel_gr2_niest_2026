import streamlit as st
from magazyn import (
    filtruj_po_kolorze,
    generuj_towary,
    pobierz_kolory,
    przyjecie,
    wydanie,
)

st.set_page_config(page_title="Magazyn odzieży — Etap 1", layout="centered")

# Inicjalizacja stanu magazynowego tylko raz na sesję użytkownika
if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

st.title("Magazyn odzieży")
st.caption("Etap 1/3: dane przechowywane wyłącznie w pamięci bieżącej sesji.")

df_stan = st.session_state["towary"]
dostepne_towary = df_stan["nazwa"].tolist()

# Formularz operacji magazynowych (przyjęcie / wydanie)
with st.form("formularz_operacji", clear_on_submit=False):
    st.subheader("Rejestracja ruchu towaru")

    wybor_trybu = st.radio(
        "Towar — Przyjęcie / Wydanie",
        options=["Wskaż z listy", "Wpisz ręcznie (nowy towar)"],
        horizontal=True,
    )

    if wybor_trybu == "Wskaż z listy" and dostepne_towary:
        towar = st.selectbox("Towar", options=dostepne_towary)
    else:
        towar = st.text_input(
            "Towar",
            placeholder="np. Kurtka zimowa - czarny",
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
            st.success(f"Przyjęto {int(ilosc)} szt. towaru: {towar.strip()}.")
        else:
            st.session_state["towary"] = wydanie(
                st.session_state["towary"], towar, int(ilosc)
            )
            st.success(f"Wydano {int(ilosc)} szt. towaru: {towar.strip()}.")
        # Odświeżenie widoku, aby lista towarów i kolorów była aktualna
        st.rerun()
    except ValueError as blad:
        st.error(str(blad))

st.divider()

# Filtrowanie po kolorach nad tabelą wynikową
st.subheader("Stan magazynu")
kolory = pobierz_kolory(st.session_state["towary"])
opcje_kolorow = ["Wszystkie"] + kolory
wybrany_kolor = st.selectbox("Filtruj po kolorze", options=opcje_kolorow)

df_do_wyswietlenia = filtruj_po_kolorze(st.session_state["towary"], wybrany_kolor)
st.dataframe(df_do_wyswietlenia, use_container_width=True, hide_index=True)
