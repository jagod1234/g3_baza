# -*- coding: utf-8 -*-
import streamlit as st
import pandas as pd
import magazyn

# ==========================================
# 1. KONFIGURACJA STRONY
# ==========================================
st.set_page_config(
    page_title="System Zarządzania Magazynem",
    page_icon="📦",
    layout="centered"
)

st.title("📦 Prosty System Magazynowy")
st.markdown("### Etap 1: Praca w pamięci aplikacji (bez bazy danych)")

# ==========================================
# 2. INICJALIZACJA STANU SESJI (st.session_state)
# ==========================================
# Generujemy dane tylko raz na sesję
if "towary" not in st.session_state:
    st.session_state["towary"] = magazyn.generuj_towary(seed=42)

# Pobieramy aktualny DataFrame ze stanu sesji
df_magazyn = st.session_state["towary"]

# ==========================================
# 3. INTERFEJS UŻYTKOWNIKA - FORMULARZ OPERACJI
# ==========================================
st.subheader("🛠️ Dodaj lub wydaj towar")

with st.form(key="formularz_operacji"):
    # Pole wyboru/wpisania towaru
    # Podpowiadamy istniejące, ale umożliwiamy wpisanie nowego (np. przy przyjęciu)
    lista_istniejacych = sorted(df_magazyn["nazwa"].tolist())
    
    towar_wybrany = st.selectbox(
        "Wybierz istniejący towar:", 
        options=[""] + lista_istniejacych,
        help="Wybierz towar z listy lub wpisz nowy w polu poniżej"
    )
    
    towar_nowy = st.text_input(
        "Lub wpisz nazwę nowego towaru:", 
        placeholder="Wpisz nazwę..."
    )
    
    # Określamy ostateczną nazwę produktu
    finalny_towar = towar_nowy.strip() if towar_nowy.strip() else towar_wybrany
    
    # Wybór ilości (min. 1)
    ilosc = st.number_input("Ilość:", min_value=1, value=1, step=1)
    
    # Wybór operacji
    operacja = st.radio("Typ operacji:", options=["Przyjęcie", "Wydanie"])
    
    submit_button = st.form_submit_button(label="Wykonaj")

# Obsługa wysłania formularza
if submit_button:
    if not finalny_towar:
        st.error("Musisz wybrać lub podać nazwę towaru!")
    else:
        try:
            if operacja == "Przyjęcie":
                nowy_df = magazyn.przyjecie(df_magazyn, finalny_towar, ilosc)
                st.session_state["towary"] = nowy_df
                st.success(f"Pomyślnie przyjęto {ilosc} szt. towaru: '{finalny_towar}'!")
                # Odświeżenie danych w zmiennej lokalnej
                df_magazyn = nowy_df
            elif operacja == "Wydanie":
                nowy_df = magazyn.wydanie(df_magazyn, finalny_towar, ilosc)
                st.session_state["towary"] = nowy_df
                st.success(f"Pomyślnie wydano {ilosc} szt. towaru: '{finalny_towar}'!")
                df_magazyn = nowy_df
        except ValueError as e:
            st.error(str(e))

# ==========================================
# 4. TABELA I PODSUMOWANIE
# ==========================================
st.subheader("📊 Aktualny Stan Magazynu")
st.dataframe(df_magazyn, use_container_width=True)

# Wykorzystanie funkcji dodatkowej
total_sztuk, unikalne_pozycje = magazyn.podsumowanie_magazynu(df_magazyn)

# Wizualne podsumowanie
col1, col2 = st.columns(2)
with col1:
    st.metric("Łączna liczba sztuk", total_sztuk)
with col2:
    st.metric("Unikalne produkty", unikalne_pozycje)
