# -*- coding: utf-8 -*-
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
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

# Wizualne podsumowanie liczbowe
col1, col2 = st.columns(2)
with col1:
    st.metric("Łączna liczba sztuk", total_sztuk)
with col2:
    st.metric("Unikalne produkty", unikalne_pozycje)

# ==========================================
# 5. WYKRES ZAPASÓW NA MAGAZYNIE
# ==========================================
st.subheader("📈 Wykres ilości zapasów")

if not df_magazyn.empty:
    # Tworzenie wykresu słupkowego przy użyciu matplotlib
    fig, ax = plt.subplots(figsize=(10, 5))
    
    # Sortowanie danych do wykresu dla lepszej czytelności
    df_sorted = df_magazyn.sort_values(by="liczba", ascending=False)
    
    bars = ax.bar(
        df_sorted["nazwa"], 
        df_sorted["liczba"], 
        color="#4c8bf5", 
        edgecolor="black",
        linewidth=1
    )
    
    # Formatowanie wykresu
    ax.set_title("Ilość poszczególnych towarów w magazynie", fontsize=14, fontweight="bold", pad=15)
    ax.set_xlabel("Nazwa towaru", fontsize=11, labelpad=10)
    ax.set_ylabel("Liczba sztuk (szt.)", fontsize=11, labelpad=10)
    ax.grid(axis="y", linestyle="--", alpha=0.7)
    
    # Dodanie wartości liczbowych nad słupkami
    for bar in bars:
        yval = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width()/2, 
            yval + 0.5, 
            f"{int(yval)}", 
            ha="center", 
            va="bottom", 
            fontsize=9,
            fontweight="bold"
        )
    
    # Obrócenie podpisów osi X, aby się nie nakładały
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    
    # Wyświetlenie wykresu w aplikacji Streamlit
    st.pyplot(fig)
    plt.close(fig)
else:
    st.info("Magazyn jest pusty, brak danych do wyświetlenia na wykresie.")
